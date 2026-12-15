"""Compare complete client-response loss with committed and uncommitted lab writes."""
from base64 import b64decode, b64encode, urlsafe_b64encode
from hashlib import md5, sha256
import json
from pathlib import Path
import re
import subprocess
import time
from urllib.parse import urlencode
from uuid import uuid4

from reverse_order_probe import BAO, GITEA, AUTH, GATE_KEY, call, save, sanitize, timestamp

ROOT = Path("evidence/dual-app/closed-reply")
COMPOSE = ["docker","compose","-f","compose.yaml","-f","conf/gitea-manifest-trust.yaml",
           "-f","conf/closed-reply-compose.yaml"]
SERVICE = "m606-closed-reply-gateway"
GATE = "dcl-m6-06-" + SERVICE + "-1"
PORTS = "{{json .NetworkSettings.Ports}}"
PHASE = "{{.State.Running}} {{.State.Paused}}"
TEMPLATE = "{{.Image}} {{.State.Running}} {{.HostConfig.Privileged}}"
IMAGE = "sha256:209331cfcaec00da781f5b8a38e0d1c0abd00cb2b51e6ad385a30abbbdb04e15"


def command(args, limit=18):
    return subprocess.run(args, capture_output=True, timeout=limit, check=True)


def record(out, name, args, limit=18):
    started = timestamp()
    result = subprocess.run(args, capture_output=True, timeout=limit)
    row = {"argv":args,"started_utc":started,"ended_utc":timestamp(),"exit":result.returncode,
           "stdout":sanitize(result.stdout.decode("utf-8","replace")),
           "stderr":sanitize(result.stderr.decode("utf-8","replace"))}
    save(out/(name+".json"),row)
    if result.returncode:
        raise RuntimeError(f"{name} failed with exit {result.returncode}")
    return row["stdout"].strip()


def inspect_value(name, fmt):
    return command(["docker","inspect",name,"--format",fmt]).stdout.decode().strip()


def endpoint(out, label):
    assert record(out,label+"-proxy-identity",["docker","inspect",GATE,"--format",TEMPLATE])==IMAGE+" true false"
    raw=record(out,label+"-ports",["docker","inspect",GATE,"--format",PORTS])
    assert set(json.loads(raw))=={"8080/tcp"}
    binding=json.loads(raw)["8080/tcp"]
    assert len(binding)==1 and binding[0]["HostIp"]=="127.0.0.1"
    return "http://127.0.0.1:"+binding[0]["HostPort"]


def send_without_response(out,label,origin,app,method,path,data,cutoff):
    route=f"/write/{app}"+path
    ticket=urlsafe_b64encode(md5(f"{cutoff}:{route}:".encode()+GATE_KEY).digest()).rstrip(b"=").decode()
    url=origin+route+"?"+urlencode({"md5":ticket,"expires":cutoff})
    call_id=str(uuid4())
    auth="X-Vault-Token: "+BAO["lab_only_root_token"] if app=="bao" else "Authorization: Basic "+AUTH
    options=[("url",url),("request",method),("header","Content-Type: application/json"),("header",auth),
             ("header","X-Lab-Lineage: "+out.name),("header","X-Lab-Call: "+call_id),
             ("data-binary",json.dumps(data,separators=(",",":"),sort_keys=True))]
    lines=("\n".join(f"{key} = {json.dumps(value)}" for key,value in options)+"\n").encode()
    cli=["curl.exe","--silent","--show-error","--noproxy","*","--max-time","2.5",
         "--write-out","\nDCL=%{http_code}:%{size_header}:%{size_download}:%{size_upload}","--config","-"]
    start=timestamp()
    result=subprocess.run(cli,input=lines,capture_output=True,timeout=8)
    body, sep, tail=result.stdout.rpartition(b"\nDCL=")
    assert sep and re.fullmatch(rb"[0-9]{3}(?::[0-9]+){3}",tail)
    status,headers,download,upload=map(int,tail.split(b":"))
    row={"lineage":out.name,"call_id":call_id,"path":path,"http_method":method,"payload":data,
         "deadline_epoch":cutoff,"argv":cli,"started_utc":start,"ended_utc":timestamp(),
         "curl_exit":result.returncode,"http_status":status,"received_header_bytes":headers,
         "received_body_bytes":download,"uploaded_body_bytes":upload,
         "stderr":sanitize(result.stderr.decode("utf-8","replace"),ticket)}
    save(out/(label+".json"),row)
    assert result.returncode==28 and status==headers==download==len(body)==0 and upload>0
    return row


def paused_write(out,label,origin,app,method,path,data,cutoff,abort):
    cid="dcl-m6-06-"+app+"-1"
    assert record(out,label+"-provider-initial",["docker","inspect",cid,"--format",PHASE])=="true false"
    try:
        record(out,label+"-provider-pause",["docker","pause",cid])
        assert record(out,label+"-provider-paused",["docker","inspect",cid,"--format",PHASE])=="true true"
        result=send_without_response(out,label,origin,app,method,path,data,cutoff)
        assert inspect_value(cid,PHASE)=="true true"
        if abort:
            record(out,label+"-stop-proxy-with-provider-paused",COMPOSE+["stop","-t","2",SERVICE])
            assert record(out,label+"-proxy-not-running",["docker","inspect",GATE,"--format",PHASE])=="false false"
        return result
    finally:
        if inspect_value(cid,PHASE)=="true true":
            record(out,label+"-provider-unpause",["docker","unpause",cid])
        assert record(out,label+"-provider-resumed",["docker","inspect",cid,"--format",PHASE])=="true false"


def prepare(out,cutoff,prepare_B):
    ap="/v1/rotation/data/"+out.name
    bp=f"/api/v1/repos/{GITEA['user']}/{out.name}/contents/reference.json"
    call(out,"01-seed-A","bao","POST",ap,200,
         {"options":{"cas":0},"data":{"fixture":"closed-response-pre","lineage":out.name}},cutoff)
    seed=None
    if prepare_B:
        call(out,"02-gitea-fixture","gitea","POST","/api/v1/user/repos",201,
             {"name":out.name,"private":True,"auto_init":True,"default_branch":"main"},cutoff)
        seed,_=call(out,"03-seed-B","gitea","POST",bp,201,
                    {"content":b64encode(b'{"fixture":"closed-response-pre"}\n').decode(),"branch":"main",
                     "message":"M6-06 closed response seed"},cutoff)
    return ap,bp,seed


def write_a(out):
    return {"options":{"cas":1},"data":{"fixture":"closed-response-rotated","lineage":out.name}}


def write_b(out,seed,ref_id):
    reference=(json.dumps({"lineage":out.name,"openbao_request_id":ref_id,"kv_version":2},
                         sort_keys=True,separators=(",",":"))+"\n").encode()
    return {"content":b64encode(reference).decode(),"sha":seed["content"]["sha"],
            "branch":"main","message":"M6-06 no client response "+out.name}


def audit(out, label, req, expect_committed):
    cli=["docker","compose","exec","-T","bao","cat","/openbao/data/m606-audit.jsonl"]
    selected=[]
    for attempt in range(7 if expect_committed else 1):
        raw=command(cli).stdout
        selected=[line for line in raw.splitlines() if out.name.encode() in line and req["call_id"].encode() in line]
        if len(selected)>=2:
            break
        if expect_committed:
            time.sleep(0.35)
    assert all(sanitize(row.decode())==row.decode() for row in selected)
    rows=list(map(json.loads,selected))
    if expect_committed:
        assert len(rows)==2 and {r["type"] for r in rows}=={"request","response"}
        ids={r["request"]["id"] for r in rows if r["request"]["path"]=="rotation/data/"+out.name}
        assert len(ids)==1
    else:
        assert not rows
        ids={None}
    with (out/(label+".jsonl")).open("xb") as pub:
        for row in selected:
            pub.write(row+b"\n")
    save(out/(label+"-readback.json"),{"argv":cli,"matched_records":len(rows),"native_request_id":next(iter(ids))})
    return next(iter(ids))


def git_live(out,label,args):
    git_path=f"/data/git/repositories/{GITEA['user']}/{out.name}.git"
    return record(out,label,["docker","compose","exec","-T","-u","git","gitea","git","--git-dir="+git_path,*args])


def gateway_for(out, result):
    proc=command(["docker","logs",GATE])
    output=proc.stdout+proc.stderr
    events=[json.loads(line) for line in output.splitlines()
            if line.startswith(b"{") and result["call_id"].encode() in line]
    save(out/("proxy-event-"+result["call_id"]+".json"),{"events":events})
    assert len(events)==1 and events[0]["upstream_status"]=="200"


def run(run_dir):
    record(run_dir,"fixture-up",COMPOSE+["up","-d","--no-deps","--pull","never",SERVICE])
    url=endpoint(run_dir,"first")
    positive=run_dir/("m606-closed-positive-"+uuid4().hex[:12])
    negative_a=run_dir/("m606-closed-negative-a-"+uuid4().hex[:12])
    negative_b=run_dir/("m606-closed-negative-b-"+uuid4().hex[:12])
    for folder in (positive, negative_a, negative_b):
        folder.mkdir(exist_ok=False)

    expires=int(time.time())+75
    ap,bp,seed=prepare(positive,expires,True)
    a=paused_write(positive,"05-A-no-client-reply",url,"bao","POST",ap,write_a(positive),expires,False)
    id_a=audit(positive,"06-A-native-audit",a,True)
    a_doc,_=call(positive,"07-A-persisted-version","bao","GET",ap+"?version=2",200)
    assert a_doc["data"]["metadata"]["version"]==2 and a_doc["request_id"]!=id_a
    data=write_b(positive,seed,id_a)
    b=paused_write(positive,"08-B-no-client-reply",url,"gitea","PUT",bp,data,expires,False)
    expected_blob=b64decode(data["content"])
    for attempt in range(7):
        head=git_live(positive,f"09-B-head-{attempt}",["rev-parse","refs/heads/main"])
        if head!=seed["commit"]["sha"]:
            break
        time.sleep(0.35)
    else:
        raise RuntimeError("B did not publish a new native ref")
    raw=git_live(positive,"10-B-native-blob",["cat-file","blob",head+":reference.json"])
    assert raw.encode()==expected_blob.rstrip(b"\n")
    assert git_live(positive,"11-B-exactly-one-new-commit",["rev-list","--count",seed["commit"]["sha"]+".."+head])=="1"
    gateway_for(positive,a)
    gateway_for(positive,b)
    save(positive/"RESULT.json",{"lineage":positive.name,"openbao_committed":True,"gitea_committed":True,
        "openbao_recovered_request_id":id_a,"gitea_recovered_commit":head,"gitea_blob_sha256":sha256(expected_blob).hexdigest(),
        "http_observations":[[28,0,0,0],[28,0,0,0]],"same_deadline":expires})

    expires=int(time.time())+75
    ap,_,_=prepare(negative_a,expires,False)
    na=paused_write(negative_a,"05-A-no-client-reply",url,"bao","POST",ap,write_a(negative_a),expires,True)
    actual,_=call(negative_a,"06-A-version-unchanged","bao","GET","/v1/rotation/metadata/"+negative_a.name,200)
    assert actual["data"]["current_version"]==1
    audit(negative_a,"07-A-audit-no-qualifying-write",na,False)
    save(negative_a/"RESULT.json",{"lineage":negative_a.name,"openbao_committed":False,
        "final_version":1,"http_observation":[28,0,0,0],"proxy_stopped_before_provider_resume":True})

    record(run_dir,"fixture-restart-for-B-control",COMPOSE+["start",SERVICE])
    url=endpoint(run_dir,"second")
    expires=int(time.time())+75
    ap,bp,seed=prepare(negative_b,expires,True)
    ordinary,_=call(negative_b,"04-A-normal-rotation","bao","POST",ap,200,write_a(negative_b),expires)
    assert ordinary["data"]["version"]==2
    data=write_b(negative_b,seed,ordinary["request_id"])
    paused_write(negative_b,"05-B-no-client-reply",url,"gitea","PUT",bp,data,expires,True)
    same=git_live(negative_b,"06-B-native-head-unchanged",["rev-parse","refs/heads/main"])
    assert same==seed["commit"]["sha"]
    b_after,_=call(negative_b,"07-B-visible-state-unchanged","gitea","GET",bp+"?ref=main",200)
    assert b_after["last_commit_sha"]==same and b_after["content"]==seed["content"]["content"]
    save(negative_b/"RESULT.json",{"lineage":negative_b.name,"gitea_committed":False,"final_head":same,
        "http_observation":[28,0,0,0],"proxy_stopped_before_provider_resume":True})
    save(run_dir/"RESULT.json",{"positive":positive.name,"a_no_commit_control":negative_a.name,"b_no_commit_control":negative_b.name,
         "client_projection_order":["curl_exit","http_status","http_header_bytes","http_body_bytes"],
         "all_four_client_observations_are":[28,0,0,0],
         "schedule_difference":"The proxy is allowed to finish its transaction in the positive case, or is stopped before the paused provider can process it.",
         "stock_fault_fixture_only":True,"whole_cross_domain_durable_commit_count":"UNKNOWN"})
    print(run_dir/"RESULT.json")


if __name__=="__main__":
    ROOT.mkdir(exist_ok=True)
    out=ROOT/("run-"+uuid4().hex[:10])
    out.mkdir(exist_ok=False)
    try:
        run(out)
    except Exception as error:
        save(out/"FAILURE.json",{"utc":timestamp(),"type":type(error).__name__,"message":sanitize(str(error))})
        raise
    finally:
        current=subprocess.run(["docker","inspect",GATE,"--format",PHASE],capture_output=True,timeout=12)
        if current.returncode==0 and current.stdout.decode().startswith("true"):
            record(out,"fixture-final-stop",COMPOSE+["stop","-t","2",SERVICE])
        final=record(out,"fixture-final-state",["docker","inspect",GATE,"--format",PHASE])
        assert final=="false false"
        for name in ("bao","gitea","gateway"):
            assert record(out,"final-native-"+name,["docker","inspect","dcl-m6-06-"+name+"-1","--format",PHASE])=="true false"

