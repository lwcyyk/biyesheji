"""Record scoped SQLite change-counter observations for one stock two-app rotation."""
from base64 import b64decode, b64encode
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
import time
from uuid import uuid4

from reverse_order_probe import call, GITEA, sanitize, save, timestamp

ROOT = Path("evidence/dual-app/transaction-accounting")
SHELL = ["docker", "compose", "exec", "-T", "-u", "git", "gitea"]
STATUS = ["docker", "compose", "exec", "-T", "-e", "BAO_ADDR=https://127.0.0.1:8200",
          "-e", "BAO_CACERT=/m606-tls/root.pem", "bao", "bao", "status", "-format=json"]
DB = "/data/gitea/gitea.db"


def observe(out, label, argv, stdin=None):
    started = timestamp()
    proc = subprocess.run(argv, input=stdin.encode() if stdin else None, capture_output=True, timeout=20)
    record = {
        "argv": argv, "started_utc": started, "ended_utc": timestamp(), "exit_code": proc.returncode,
        "stdout": sanitize(proc.stdout.decode("utf-8", "replace")),
        "stderr": sanitize(proc.stderr.decode("utf-8", "replace")),
    }
    if stdin:
        record["stdin"] = stdin
    save(out / (label + ".json"), record)
    if proc.returncode:
        raise RuntimeError(f"{label} exited {proc.returncode}. See full readback.")
    return proc.stdout


def snapshot(out, label, path, projection):
    assert re.fullmatch(r"/(?:data/gitea/gitea\.db|tmp/m606-sqlite-calibration\.[A-Za-z0-9]+/control\.db)", path)
    sql = (".mode json\n.timeout 3000\n"
           "BEGIN;\nSELECT json_object('journal_mode',(SELECT * FROM pragma_journal_mode),"
           "'locking_mode',(SELECT * FROM pragma_locking_mode),'reader_sqlite_version',sqlite_version(),"
           "'projection',json((" + projection + "))) AS snapshot;\n"
           f".shell od -An -v -t x1 -N 100 {path}\nCOMMIT;\n")
    raw = observe(out, label + "-raw", SHELL + ["sqlite3", "-batch", "-bail", "-readonly", path], sql)
    msg, *hex_lines = raw.decode().splitlines()
    data = json.loads(json.loads(msg)[0]["snapshot"])
    body = bytes.fromhex(" ".join(hex_lines))
    assert len(body)==100 and body[:16]==b"SQLite format 3\0"
    u32 = lambda offset: int.from_bytes(body[offset:offset + 4], "big")
    data.update({"read_format": body[19], "write_format": body[18],
                 "counter_offset_24": u32(24), "version_valid_for_offset_92": u32(92),
                 "last_writer_sqlite_version_number": u32(96), "header_sha256": sha256(body).hexdigest()})
    assert data["journal_mode"]=="delete" and data["locking_mode"]=="normal"
    assert data["read_format"]==data["write_format"]==1
    assert data["counter_offset_24"]==data["version_valid_for_offset_92"]
    save(out / (label + ".json"), data)
    return data


def counter(doc):
    return doc["counter_offset_24"]


def calibrate(out):
    raw = observe(out, "00-calibration-path", SHELL + ["mktemp", "-d", "/tmp/m606-sqlite-calibration.XXXXXX"])
    directory=raw.decode().strip()
    path=directory+"/control.db"
    sql=SHELL+["sqlite3","-batch","-bail",path]
    observe(out,"00-calibration-init",sql,"PRAGMA journal_mode=DELETE;\nCREATE TABLE fixture(v INT);\nINSERT INTO fixture VALUES(0);\n")
    projection="SELECT json_array(v) FROM fixture"
    before=snapshot(out,"00-calibration-before",path,projection)
    observe(out,"00-calibration-two-statements-one-commit",sql,
            "BEGIN IMMEDIATE;\nUPDATE fixture SET v=1;\nUPDATE fixture SET v=2;\nCOMMIT;\n")
    after=snapshot(out,"00-calibration-after-one-commit",path,projection)
    observe(out,"00-calibration-rollback",sql,"BEGIN IMMEDIATE;\nUPDATE fixture SET v=8;\nROLLBACK;\n")
    rollback=snapshot(out,"00-calibration-after-rollback",path,projection)
    observe(out,"00-calibration-two-autocommits",sql,"UPDATE fixture SET v=3;\nUPDATE fixture SET v=4;\n")
    final=snapshot(out,"00-calibration-after-two-autocommits",path,projection)
    assert after["projection"]==rollback["projection"]==[2] and final["projection"]==[4]
    delta=[counter(after)-counter(before),counter(rollback)-counter(after),counter(final)-counter(rollback)]
    assert delta==[1,0,2]
    save(out/"00-calibration-result.json",{
        "two_updates_single_commit":delta[0],"rolled_back_update":delta[1],"two_autocommitted_updates":delta[2],
        "scratch_only":True,"distinct_process_and_sqlite_library_from_gitea":True,
    })


def spec(owner, repo, git_id_pattern):
    assert re.fullmatch(r"[a-z0-9-]+",owner) and re.fullmatch(r"m606-txcounter-[a-f0-9]{16}",repo)
    assert re.fullmatch(r"[a-z0-9-]+",git_id_pattern)
    repo_id=f"(SELECT id FROM repository WHERE owner_name='{owner}' AND lower_name='{repo}')"
    return "SELECT json_object(" + ",".join([
        f"'repo',json((SELECT json_object('id',id,'size',size,'git_size',git_size,'updated_unix',updated_unix) FROM repository WHERE id={repo_id}))",
        f"'branch',json((SELECT json_object('id',id,'hash',commit_id,'time',commit_time) FROM branch WHERE repo_id={repo_id} AND name='main'))",
        f"'actions',(SELECT json_group_array(json_object('id',id,'type',op_type,'ref',ref_name,'time',created_unix)) FROM action WHERE repo_id={repo_id} AND instr(content,'{git_id_pattern}')>0)",
    ])+")"


def git_read(out,label,repo,*args):
    path=f"/data/git/repositories/{GITEA['user']}/{repo}.git"
    return observe(out,label,SHELL+["git","--git-dir="+path,*args])


def latest_counter(out,label,repo,marker):
    return snapshot(out,label,DB,spec(GITEA["user"],repo,marker))


def run(out):
    calibrate(out)
    lineage=out.name
    b_repo=f"/api/v1/repos/{GITEA['user']}/{lineage}"
    b_path=b_repo+"/contents/reference.json"
    a_path="/v1/rotation/data/"+lineage
    call(out,"01-gitea-private-fixture","gitea","POST","/api/v1/user/repos",201,
         {"name":lineage,"private":True,"auto_init":True,"default_branch":"main"},int(time.time())+45)
    old_a,_=call(out,"02-seed-bao","bao","POST",a_path,200,
                 {"options":{"cas":0},"data":{"fixture":"synthetic-existing","lineage":lineage}},int(time.time())+45)
    assert old_a["data"]["version"]==1
    b_seed,_=call(out,"03-seed-gitea","gitea","POST",b_path,201,
          {"content":b64encode(b'{"fixture":"preexisting"}\n').decode(),"branch":"main",
           "message":"M6-06 accounting control seed"},int(time.time())+45)
    before_ref=b_seed["commit"]["sha"]
    time.sleep(1.1)
    stable=[]
    for i in range(6):
        stable.append(latest_counter(out,f"04-baseline-sqlite-{i}",lineage,before_ref))
        if (len(stable)>=2 and counter(stable[-1])==counter(stable[-2]) and
                stable[-1]["projection"]["branch"]["hash"]==before_ref and stable[-1]["projection"]["actions"]):
            break
        time.sleep(0.5)
    assert len(stable)>=2 and counter(stable[-1])==counter(stable[-2])
    base=stable[-1]
    assert base["projection"]["branch"]["hash"]==before_ref
    assert git_read(out,"04-baseline-native-ref",lineage,"rev-parse","refs/heads/main").decode().strip()==before_ref

    deadline=int(time.time())+45
    raft_before=json.loads(observe(out,"05-openbao-before",STATUS))
    a,a_call_id=call(out,"06-bao-rotate","bao","POST",a_path,200,
             {"options":{"cas":1},"data":{"fixture":"synthetic-rotated","lineage":lineage}},deadline)
    raft_after=json.loads(observe(out,"07-openbao-after",STATUS))
    a_id=a["request_id"]
    assert a["data"]["version"]==2
    a_delta={k:raft_after[k]-raft_before[k] for k in ("raft_committed_index","raft_applied_index")}
    assert list(a_delta.values())==[1,1]

    pre_b=latest_counter(out,"08-sqlite-immediately-before-b",lineage,before_ref)
    assert pre_b["projection"]["branch"]["hash"]==before_ref
    finish_b(out,b_seed,a,a_call_id,raft_before,raft_after,deadline,pre_b,
             counter(pre_b)-counter(base),resumed=False)


def finish_b(out,b_seed,a,a_call_id,raft_before,raft_after,deadline,pre_b,control_variation,resumed):
    lineage=out.name
    a_path="/v1/rotation/data/"+lineage
    b_path=f"/api/v1/repos/{GITEA['user']}/{lineage}/contents/reference.json"
    a_id=a["request_id"]
    before_ref=b_seed["commit"]["sha"]
    a_delta={k:raft_after[k]-raft_before[k] for k in ("raft_committed_index","raft_applied_index")}
    assert list(a_delta.values())==[1,1]
    payload=(json.dumps({"openbao_request_id":a_id,"api_path":a_path,"kv_version":2,
                         "lineage":lineage},sort_keys=True)+"\n").encode()
    b,b_call_id=call(out,"09-gitea-commit-linked-reference","gitea","PUT",b_path,200,
             {"sha":b_seed["content"]["sha"],"content":b64encode(payload).decode(),
              "branch":"main","message":"M6-06 SQLite transaction accounting "+lineage},deadline)
    b_head=b["commit"]["sha"]
    assert b["commit"]["parents"][0]["sha"]==before_ref
    head=git_read(out,"10-gitea-native-path",lineage,"rev-parse","refs/heads/main")
    assert head.decode().strip()==b_head
    blob=git_read(out,"11-gitea-native-blob",lineage,"cat-file","blob",b_head+":reference.json")
    assert blob==payload
    read,_=call(out,"12-gitea-contents-readback","gitea","GET",b_path+"?ref=main",200)
    assert b64decode(read["content"])==payload

    after=[]
    for i in range(6):
        row=latest_counter(out,f"13-post-write-sqlite-{i}",lineage,b_head)
        after.append(row)
        if (len(after)>=2 and counter(after[-1])==counter(after[-2]) and row["projection"]["actions"]
                and row["projection"]["branch"]["hash"]==b_head):
            break
        time.sleep(0.45)
    assert len(after)>=2 and counter(after[-1])==counter(after[-2])
    final=after[-1]
    assert final["projection"]["branch"]["hash"]==b_head
    assert any(row["type"]==5 for row in final["projection"]["actions"])
    delta=counter(final)-counter(pre_b)
    assert delta>=2

    audit=subprocess.run(["docker","compose","exec","-T","bao","cat","/openbao/data/m606-audit.jsonl"],
                         capture_output=True,timeout=18,check=True)
    matched=[line for line in audit.stdout.splitlines() if a_id.encode() in line and lineage.encode() in line]
    assert {json.loads(line)["type"] for line in matched}=={"request","response"}
    assert all(sanitize(line.decode())==line.decode() for line in matched)
    with (out/"14-bao-request-response-audit.jsonl").open("xb") as f:
        for line in matched:
            f.write(line+b"\n")
    save(out/"RESULT.json",{
        "scope":"One real A then B synthetic rotation; aggregate Gitea main-database window only",
        "lineage":lineage,"openbao_request_id":a_id,"a_call_id":a_call_id,"b_call_id":b_call_id,
        "git_ref_before":before_ref,"git_ref_after":b_head,"git_blob_sha256":sha256(blob).hexdigest(),
        "raft_index_before":{k:raft_before[k] for k in a_delta},
        "raft_index_after":{k:raft_after[k] for k in a_delta},"raft_index_delta":a_delta,
        "target_git_ref_advances":1,"sqlite_file_change_counter_before_B":counter(pre_b),
        "sqlite_file_change_counter_after_B":counter(final),"sqlite_file_change_counter_delta":delta,
        "control_sqlite_counter_change_without_B_business_write":control_variation,
        "late_continuation_with_new_admission_expiry":resumed,
        "sqlite_post_intervention_idle_counter_delta":0,
        "sqlite_branch_and_activity_bind_same_git_commit":True,
        "sqlite_published_write_cycles_per_lineage_exact":"UNKNOWN",
        "full_cross_domain_commit_count":"UNKNOWN","physical_barriers_measured":False,
    })
    print(out/"RESULT.json")


def resume_existing(out):
    if not re.fullmatch(r"m606-txcounter-[a-f0-9]{16}",out.name):
        raise ValueError("Unexpected lineage")
    if not (out/"FAILURE.json").is_file() or (out/"09-gitea-commit-linked-reference.json").exists():
        raise RuntimeError("Resume requires the recorded pre-B stop and no prior B attempt")
    def record(name):
        return json.loads((out/(name+".json")).read_bytes())
    a_record=record("06-bao-rotate")
    a=json.loads(a_record["response_body"])
    b_seed=json.loads(record("03-seed-gitea")["response_body"])
    raft_before=json.loads(record("05-openbao-before")["stdout"])
    raft_after=json.loads(record("07-openbao-after")["stdout"])
    before_ref=b_seed["commit"]["sha"]
    control=record("08-sqlite-immediately-before-b")
    baseline=max(out.glob("04-baseline-sqlite-[0-9].json"))
    control_variation=counter(control)-counter(json.loads(baseline.read_bytes()))
    assert control_variation>0
    a_live,_=call(out,"08-resume-original-a-readback","bao","GET",
                  "/v1/rotation/data/"+out.name+"?version=2",200)
    assert a_live["data"]["metadata"]["version"]==2 and a_live["data"]["data"]["lineage"]==out.name
    ref=git_read(out,"08-resume-b-native-baseline",out.name,"rev-parse","refs/heads/main")
    assert ref.decode().strip()==before_ref
    pre_b=latest_counter(out,"08-resume-sqlite-before-b",out.name,before_ref)
    assert pre_b["projection"]["branch"]["hash"]==before_ref and pre_b["projection"]["actions"]
    deadline=int(time.time())+45
    save(out/"08-resume-window.json",{
        "scope":"Original successful A preserved; B receives its first attempt under a new admission expiry",
        "previous_Gitea_non_B_counter_change":control_variation,"shared_lineage":out.name,
        "original_A_expiry":a_record["nginx_admission_deadline_epoch"],"new_B_expiry":deadline,
    })
    finish_b(out,b_seed,a,a_record["call_id"],raft_before,raft_after,deadline,pre_b,control_variation,resumed=True)


if __name__=="__main__":
    if len(sys.argv)==3 and sys.argv[1]=="--resume":
        if not re.fullmatch(r"m606-txcounter-[a-f0-9]{16}",sys.argv[2]):
            raise SystemExit("Invalid lineage")
        out=ROOT/sys.argv[2]
        try:
            resume_existing(out)
        except Exception as error:
            save(out/"RESUME_FAILURE.json",{"type":type(error).__name__,"message":sanitize(str(error)),"time_utc":timestamp()})
            raise
    elif len(sys.argv)==1:
        out=ROOT/("m606-txcounter-"+uuid4().hex[:16])
        out.mkdir(parents=True,exist_ok=False)
        try:
            run(out)
        except Exception as error:
            save(out/"FAILURE.json",{"type":type(error).__name__,"message":sanitize(str(error)),"time_utc":timestamp()})
            print(out/"FAILURE.json")
            raise
    else:
        raise SystemExit("Usage: python -B transaction_accounting_probe.py [--resume lineage]")
