"""Run one stock A-to-B rotation while capping successful response bodies at one byte."""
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

ROOT = Path("evidence/dual-app/receipt-payload-recovery")
HOST = "http://127.0.0.1:18760"
COMPOSE = ["docker", "compose"]

def observed_command(out,label,command):
    started=timestamp()
    result=subprocess.run(command,capture_output=True,timeout=18)
    save(out/(label+".json"),{"argv":command,"started_utc":started,"ended_utc":timestamp(),
        "returncode":result.returncode,"stdout":sanitize(result.stdout.decode("utf-8","replace")),
        "stderr":sanitize(result.stderr.decode("utf-8","replace"))})
    if result.returncode:
        raise RuntimeError(f"{label} failed with exit code {result.returncode}")
    return result.stdout


def capped_write(out,label,app,method,path,data,deadline):
    route=f"/write/{app}"+path
    ticket=urlsafe_b64encode(md5(f"{deadline}:{route}:".encode()+GATE_KEY).digest()).rstrip(b"=").decode()
    url=HOST+route+"?"+urlencode({"md5":ticket,"expires":deadline})
    uid=str(uuid4())
    auth="X-Vault-Token: "+BAO["lab_only_root_token"] if app=="bao" else "Authorization: Basic "+AUTH
    payload=json.dumps(data,separators=(",",":"),sort_keys=True)
    values=[("url",url),("request",method),("header","Content-Type: application/json"),("header",auth),
            ("header","X-Lab-Lineage: "+out.name),("header","X-Lab-Call: "+uid),("data-binary",payload)]
    config="\n".join(f"{key} = {json.dumps(value)}" for key,value in values)+"\n"
    argv=["curl.exe","--noproxy","*","--silent","--show-error","--max-time","12",
          "--max-filesize","1","--write-out","\nDCL_RESULT=%{http_code}:%{size_download}","--config","-"]
    started=timestamp()
    proc=subprocess.run(argv,input=config.encode(),capture_output=True,timeout=16)
    body,sep,tail=proc.stdout.rpartition(b"\nDCL_RESULT=")
    assert sep and re.fullmatch(rb"[0-9]{3}:[0-9]+",tail)
    status,count=map(int,tail.split(b":"))
    row={"lineage":out.name,"call_id":uid,"path":path,"application":app,"method":method,
         "deadline_epoch":deadline,"payload":data,"argv":argv,"started_utc":started,
         "ended_utc":timestamp(),"curl_exit":proc.returncode,"response_headers_status":status,
         "response_body_received_bytes":count,"body_prefix_hex":body.hex(),
         "stderr":sanitize(proc.stderr.decode("utf-8","replace"),ticket)}
    save(out/(label+".json"),row)
    assert proc.returncode==63 and status==200 and count==len(body)<=1,row
    return row


def native_audit(out,call_id):
    result=subprocess.run(COMPOSE+["exec","-T","bao","cat","/openbao/data/m606-audit.jsonl"],
                          capture_output=True,timeout=16,check=True)
    records=[]
    for raw in result.stdout.splitlines():
        if call_id.encode() not in raw or out.name.encode() not in raw:
            continue
        text=raw.decode()
        assert text==sanitize(text)
        data=json.loads(text)
        records.append((raw,data))
    assert len(records)==2 and {json["type"] for _,json in records}=={"request","response"}
    assert len({r["request"]["id"] for _,r in records})==1
    request=records[0][1]["request"]
    assert request["path"]=="rotation/data/"+out.name
    with (out/"08-openbao-write-audit-by-client-call.jsonl").open("xb") as stream:
        for raw,_ in records:
            stream.write(raw+b"\n")
    return request["id"]


def git(out,label,repo,*args):
    return observed_command(out,label,COMPOSE+["exec","-T","-u","git","gitea","git",
                                 f"--git-dir=/data/git/repositories/{GITEA['user']}/{repo}.git",*args])


def gateway(out, app_writes):
    proc=subprocess.run(COMPOSE+["logs","--no-log-prefix","gateway"],capture_output=True,check=True,timeout=18)
    raw=[line for line in proc.stdout.splitlines() if line.startswith(b"{") and out.name.encode() in line]
    log={json.loads(line)["call"]:json.loads(line) for line in raw}
    for event in app_writes:
        match=log[event["call_id"]]
        assert match["status"]==200 and match["upstream_status"]=="200"
        assert float(match["epoch"]) < event["deadline_epoch"]
    with (out/"16-gateway-matching-records.jsonl").open("xb") as file:
        for line in raw:
            file.write(line+b"\n")


def run(out):
    lineage=out.name
    ap="/v1/rotation/data/"+lineage
    bp=f"/api/v1/repos/{GITEA['user']}/{lineage}/contents/reference.json"
    cutoff=int(time.time())+50
    call(out,"01-create-gitea-repo","gitea","POST","/api/v1/user/repos",201,
         {"name":lineage,"private":True,"auto_init":True,"default_branch":"main"},cutoff)
    call(out,"02-seed-openbao","bao","POST",ap,200,
         {"options":{"cas":0},"data":{"fixture":"prior","lineage":lineage}},cutoff)
    initial,_=call(out,"03-seed-gitea","gitea","POST",bp,201,
         {"content":b64encode(b'{"fixture":"initial"}\n').decode(),"branch":"main","message":"M6-06 receipt probe seed"},cutoff)
    before=initial["commit"]["sha"]
    payload_a={"options":{"cas":1},"data":{"fixture":"responsive-state-with-capped-receipt","lineage":lineage}}
    a=capped_write(out,"05-openbao-capped-response","bao","POST",ap,payload_a,cutoff)
    a_read,_=call(out,"06-openbao-read-after-capped-write","bao","GET",ap+"?version=2",200)
    assert a_read["data"]["metadata"]["version"]==2 and a_read["data"]["data"]["lineage"]==lineage
    a_id=native_audit(out,a["call_id"])
    assert a_read["request_id"]!=a_id
    receipt=(json.dumps({"lineage":lineage,"openbao_request_id":a_id,"openbao_version":2},
                         sort_keys=True,separators=(",",":"))+"\n").encode()
    payload_b={"content":b64encode(receipt).decode(),"sha":initial["content"]["sha"],
               "message":"M6-06 body recovery "+lineage,"branch":"main"}
    b=capped_write(out,"09-gitea-capped-response","gitea","PUT",bp,payload_b,cutoff)
    b_doc,_=call(out,"10-gitea-read-after-capped-write","gitea","GET",bp+"?ref=main",200)
    assert b64decode(b_doc["content"])==receipt
    head=git(out,"11-gitea-recovered-head",lineage,"rev-parse","refs/heads/main").decode().strip()
    assert head==b_doc["last_commit_sha"] and head!=before
    blob=git(out,"12-gitea-recovered-blob",lineage,"cat-file","blob",head+":reference.json")
    assert blob==receipt
    count=git(out,"13-gitea-single-new-ref-step",lineage,"rev-list","--count",before+".."+head)
    assert count.decode().strip()=="1"
    call(out,"14-openbao-old-cas-replay","bao","POST",ap,400,payload_a,cutoff)
    call(out,"15-gitea-old-sha-replay","gitea","PUT",bp,422,payload_b,cutoff)
    after,_=call(out,"17-final-openbao-metadata","bao","GET","/v1/rotation/metadata/"+lineage,200)
    assert after["data"]["current_version"]==2
    assert git(out,"18-final-gitea-native-head",lineage,"rev-parse","refs/heads/main").decode().strip()==head
    gateway(out,[a,b])
    save(out/"RESULT.json",{
        "scope":"Real app HTTP response headers observed; native response JSON intentionally not received via stock client size limit.",
        "lineage":lineage,"gateway_admission_deadline_epoch":cutoff,
        "caps":{"A_body_bytes":a["response_body_received_bytes"],"B_body_bytes":b["response_body_received_bytes"],
                "A_http_status":a["response_headers_status"],"B_http_status":b["response_headers_status"]},
        "openbao_recovered_write_id":a_id,"openbao_fresh_read_request_id":a_read["request_id"],
        "openbao_original_id_source":"native audit request+response matched by prechosen client call ID",
        "gitea_recovered_git_commit":head,"gitea_native_blob_sha256":sha256(blob).hexdigest(),
        "same_lineage_and_A_original_id_in_B_blob":True,
        "old_preconditions_rejected_without_duplicate_effects":True,
        "fully_lost_http_headers_exercised":False,"additional_recovery_cost_not_measured":True,
    })
    print(out/"RESULT.json")


if __name__=="__main__":
    out=ROOT/("m606-receipts-"+uuid4().hex[:16])
    out.mkdir(parents=True,exist_ok=False)
    try:
        run(out)
    except Exception as e:
        save(out/"FAILURE.json",{"type":type(e).__name__,"message":sanitize(str(e)),"utc":timestamp()})
        print(out/"FAILURE.json")
        raise

