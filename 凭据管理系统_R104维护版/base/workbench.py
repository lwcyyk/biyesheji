"""UI bridge for existing local synthetic fixtures. No solver, policy or recovery logic."""
from pathlib import Path
import argparse, collections, datetime, hashlib, json, os, secrets, subprocess, sys
import tempfile, threading, time, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import cryptography

ROOT = Path(__file__).resolve().parent
CORE = ROOT / "core"
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
sys.dont_write_bytecode = True
for name, checksum in json.loads((ROOT / "core.sha256.json").read_text()).items():
    if hashlib.sha256((CORE/name).read_bytes()).hexdigest() != checksum:
        raise SystemExit("Core checksum mismatch: " + name)
sys.path.insert(0, str(CORE/"src"))
from auth_lifecycle.online_state.lab import Laboratory, approval, request_for
from auth_lifecycle.online_state.acceptance import SCENARIOS, run_trace

def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))

def stamp():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")

def offline(script, *args):
    result = subprocess.run([sys.executable, "-B", str(CORE/"scripts"/script), *map(str,args)],
        encoding="utf-8", env={**os.environ,"PYTHONIOENCODING":"utf-8"},
        cwd=CORE, timeout=40, capture_output=True,
        creationflags=subprocess.CREATE_NO_WINDOW if os.name=="nt" else 0)
    if result.returncode not in (0,1) or not result.stdout.strip():
        raise RuntimeError("EXISTING_CLI_FAILED")
    return json.loads(result.stdout)

FILES = {p.stem:p for p in (CORE/"examples").glob("*/*.json")}
def model(name):
    src=FILES[name]
    rows=[]
    if src.parent.name=="a_ab":
        for method in ("A1","B-A","AB1","B-AB","R-J"):
            x=offline("a_cli.py","solve",src,"--method",method)
            e=x["evaluation"]
            rows.append(dict(method=method,status=e["status"],G=e.get("max_G"),Q=e.get("C_Q"),
               check=e.get("policy_check"),unresolved=e.get("unresolved_obligations"),
               traces=e.get("trace_count"),steps=[dict(world=v['initial_world'],charges=v.get('approval_charges'),
                   path=v.get("configuration"),costs=[[s["action"],s["requests_charged"]] for s in v["history"] if "action" in s])
                   for v in e.get("traces",[])],counterexamples=len(e.get("safety_counterexamples",[]))))
    else:
        for method in ("B","B-B","reference"):
            x=offline("b_cli.py","solve",src,"--engine",method)
            e=x.get("metrics") or {}
            rows.append(dict(method=method,status=x["status"],G=e.get("G"),Q=e.get("worst_lifecycle_requests"),
                setup=e.get("setup_requests"),configuration=x.get("configuration"),optimal=x.get("optimal")))
    return dict(name=name,kind=src.parent.name,rows=rows,at=stamp(),
        input_sha256=hashlib.sha256(src.read_bytes()).hexdigest())

def provider_log(folder):
    lines=(folder/"controller/events.jsonl").read_text(encoding="utf-8").splitlines()
    return [{k:r.get(k) for k in ("operation","status")} for r in map(json.loads,lines)
            if r.get("event")=="rpc" and r.get("operation") in ("perform","lookup")]

def trace(scenario):
    if scenario not in SCENARIOS: raise ValueError("bad case")
    with tempfile.TemporaryDirectory(prefix="cred-proof-") as d:
        base=Path(d)/"run"
        result=run_trace(base, scenario)
        if result["status"]!="OBSERVED":raise RuntimeError("TRACE_NOT_OBSERVED")
        offline("score_online_state.py","--root",base)
        proof=read(base/"scorer/result.json")
        return dict(name=scenario,at=stamp(),verdict=proof["status"],checks=proof["checks"],
           effects=proof["metrics"]["provider_effects"],unresolved=proof["final_obligations"],
           steps={name:result[name].get("status") for name in ("A_result","interrupted_A","interrupted_revoke",
           "revoke_ack","outage_B","recovered","post_ack_A","repeat_unknown_A","B_result","late_result") if name in result},
           requests=[dict(id=r["rid"],phase=r["phase"]) for r in result["final_visible_state"]["requests"]],
           service=provider_log(base),native=proof["native_requests"])

def check_all():
    report={"python":sys.version.split()[0],"cryptography":cryptography.__version__,"started":stamp(),
            "traces":{},"models":{}}
    for name in SCENARIOS:
        item=trace(name)
        report["traces"][name]=item
        print(name,item["verdict"],len(item["checks"]),len(item["service"]),flush=True)
    for name in sorted(FILES):
        report["models"][name]=model(name)
        print(name,[(r["method"],r["status"],r["Q"],r["G"]) for r in report["models"][name]["rows"]],flush=True)
    report["finished"]=stamp()
    return report

class Console:
    """Only accept fixed fixture commands. Do not return materials, tokens or handles."""
    def __init__(self):
        self.env=None
        self.grants={}
        self.events=[]
        self.seq=collections.Counter()
        self.temp=None
    def close(self):
        if self.env:
            self.env.close()
            self.env=None
        if self.temp:
            self.temp.cleanup()
            self.temp=None
    def start(self):
        self.close()
        self.grants.clear()
        self.events.clear()
        self.seq.clear()
        self.temp=tempfile.TemporaryDirectory(prefix="cred-demo-")
        try:
            self.env=Laboratory(Path(self.temp.name)/"isolated")
            self.env.start_all()
        except BaseException:
            self.close()
            raise
    def state(self):
        if not self.env:return dict(running=False,grants=[],requests=[],events=[],unresolved=[],service=[])
        z=self.env.client().call("status",{})
        if z["status"]!="RECOVERED":raise RuntimeError("STATE_UNAVAILABLE")
        return dict(running=True,version=z["version"],unresolved=z["obligations"],events=self.events,
               grants=[{k:g[k] for k in ("task","generation","spent","limit","active","reserved")} for g in z["approvals"]],
               requests=[dict(id=r["rid"],phase=r["phase"],task=r["origin"]["task"]) for r in z["requests"]],
               service=provider_log(self.env.root))
    def do(self,action):
        if action=="state":return self.state()
        if action=="reset":
            self.start()
            return self.state()
        if action not in ("approveA","approveB","callA","callB","holdA","revokeA","revokeB","restart","deliver"):
            raise ValueError("unknown command")
        if self.env is None:self.start()
        lab=self.env
        user=lab.client()
        rid=None
        if action=="restart":
            lab.restart_controller()
            z=lab.client().call("recover",{})
        elif action=="deliver":
            rid="A1"
            z=user.call("deliver",{"rid":rid})
        else:
            task=action[-1]
            generation={"A":"g0","B":"g1"}[task]
            if action.startswith("approve"):
                z=user.call("grant",approval(task,generation))
                if z["status"]=="GRANTED": self.grants[task]=z
            elif task not in self.grants:raise ValueError("approve first")
            elif action.startswith("revoke"):
                z=user.call("revoke",{"revoke_op":"revoke_"+task+"_"+generation,
                                    "grant_id":self.grants[task]["grant_id"]})
            else:
                if action=="holdA" and self.seq["A"]: raise ValueError("A1 already used")
                self.seq[task]+=1
                rid=task+str(self.seq[task])
                req=request_for(self.grants[task]["handle"],task,generation,rid)
                if action=="holdA":
                    fixture=lab.client("fixture","provider")
                    if fixture.call("hold",{"enabled":True})["status"]!="CONFIGURED":raise RuntimeError("FIXTURE")
                    try:z=lab.client("agentA").call("call",req)
                    finally:
                        if fixture.call("hold",{"enabled":False})["status"]!="CONFIGURED":raise RuntimeError("FIXTURE")
                else:
                    z=lab.client("agent"+task).call("call",req)
        self.events.append(dict(at=stamp(),action=action,rid=rid,status=z.get("status"),reason=z.get("reason")))
        return self.state()


def launch(silent=False):
    ui=Console()
    secret=secrets.token_urlsafe(32)
    lock=threading.RLock()
    class Web(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def reply(self,code,content,mime="application/json"):
            self.send_response(code)
            self.send_header("Content-Type",mime+"; charset=utf-8")
            self.send_header("Content-Length",str(len(content)))
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Cache-Control","no-store")
            self.send_header("Referrer-Policy","no-referrer")
            self.send_header("Content-Security-Policy","default-src 'none'; connect-src 'self'; img-src data:; script-src 'unsafe-inline'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
            self.end_headers()
            self.wfile.write(content)
        def do_GET(self):
            if self.headers.get("Host")!=address or self.path!="/":
                return self.reply(404,b"{}")
            self.reply(200,(ROOT/"工作台.html").read_bytes(),"text/html")
        def do_POST(self):
            if self.headers.get("Host")!=address or self.headers.get("Origin")!="http://"+address or self.path!="/demo" or not secrets.compare_digest(self.headers.get("X-Local-Session",""),secret):
                return self.reply(403,b"{}")
            try:
                size=int(self.headers.get("Content-Length","0"))
                if not 0<size<=180:raise ValueError()
                cmd=json.loads(self.rfile.read(size))["cmd"]
                with lock:
                    server.touched=time.monotonic()
                    if cmd=="quit":
                        ui.close()
                        answer={"closed":True}
                        threading.Thread(target=server.shutdown,daemon=True).start()
                    elif cmd.startswith("trace/"):answer=trace(cmd.split("/")[1])
                    elif cmd.startswith("proof/"):
                        pid=cmd.split("/")[1]
                        if pid not in read(ROOT/"evidence"/"G2核验.json"):raise ValueError()
                        file=CORE/"proofs"/(pid+".json")
                        d=read(file)["digests"]
                        answer=offline("check_dsat_certificate.py",file,"--expected-math-digest",d["math_input_digest"],
                             "--expected-scope-digest",d["scope_digest"],"--expected-dependency-digest",d["dependency_digest"])
                    elif cmd.startswith("model/"):answer=model(cmd.split("/")[1])
                    else:answer=ui.do(cmd)
                    server.touched=time.monotonic()
            except (KeyError,ValueError,TypeError,AttributeError):
                return self.reply(400,b'{"error":"INVALID_ACTION"}')
            except Exception as error:
                print("Local demo error:",type(error).__name__,flush=True)
                return self.reply(500,b'{"error":"FIXTURE_ERROR"}')
            self.reply(200,json.dumps(answer).encode("utf8"))
    server=ThreadingHTTPServer(("127.0.0.1",0),Web)
    address="127.0.0.1:"+str(server.server_port)
    url="http://"+address+"/#"+secret
    server.touched=time.monotonic()
    def idle():
        while True:
            time.sleep(30)
            with lock:
                if time.monotonic()-server.touched>1800:
                    server.shutdown()
                    return
    threading.Thread(target=idle,daemon=True).start()
    try:
        print(url,flush=True)
        if not silent: webbrowser.open(url)
        server.serve_forever(poll_interval=0.2)
    except KeyboardInterrupt:pass
    finally:
        server.server_close()
        with lock:ui.close()

if __name__=="__main__":
    args=argparse.ArgumentParser()
    args.add_argument("--no-browser",action="store_true")
    args.add_argument("--verify",action="store_true")
    cfg=args.parse_args()
    if cfg.verify:
        data=check_all()
        filename=ROOT/("rerun-"+str(time.time_ns())+".json")
        filename.write_text(json.dumps(data,indent=2,ensure_ascii=False),encoding="utf-8")
        print(filename)
        if any(row["verdict"]!="PASS" for row in data["traces"].values()):sys.exit(1)
    else:launch(cfg.no_browser)
