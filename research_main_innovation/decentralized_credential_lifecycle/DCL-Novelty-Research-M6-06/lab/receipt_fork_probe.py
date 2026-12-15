"""Verify whether a same-value native rewrite reproduces a historical provider receipt."""
from base64 import b64decode
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import re
import time

import native_restore_drill as restore
from reverse_order_probe import BAO, call, save, sanitize, timestamp

E = Path("evidence/dual-app/native-receipt-fork")
MIX = Path("evidence/dual-app/mixed-checkpoint")
SNAP = Path("private/m606-mixed-checkpoint/A-old/openbao-source.snap")
PROJECT = "dcl-m606-receipt-fork"
CLONE = PROJECT+"-bao-recovery-1"
CMD = ["docker","compose","-p",PROJECT,"-f","conf/mixed-checkpoint-compose.yaml",
       "--project-directory","."]
ENV = "M606_MIXED_SNAPSHOT"


def load(p):
    return json.loads(p.read_bytes())


def setup():
    j=load(MIX/"RESULT.json")
    assert sha256(SNAP.read_bytes()).hexdigest()==j["A_pre_archive_sha256"]
    assert ENV not in os.environ
    os.environ[ENV]=SNAP.resolve().as_posix()
    restore.ROOT,restore.PROJECT,restore.CLONE,restore.CMP=E,PROJECT,CLONE,CMD
    restore.TLS=CMD+["exec","-T","-e","BAO_ADDR=https://127.0.0.1:8200",
                     "-e","BAO_CACERT=/m606-tls/root.pem","bao-recovery"]
    return j


def start():
    volume=PROJECT+"_cold_data"
    assert not restore.read("PREEXISTING_CLONE_CHECK",["docker","ps","-aq","--filter","name=^/"+CLONE+"$"]).stdout.strip()
    assert not restore.read("PREEXISTING_VOLUME_CHECK",["docker","volume","ls","-q","--filter","name=^"+volume+"$"]).stdout.strip()
    restore.read("CREATE_FORK_VOLUME",["docker","volume","create","--label","com.docker.compose.project="+PROJECT,
                                     "--label","com.docker.compose.volume=cold_data",volume])
    restore.set_volume_owner()
    restore.read("START_FORK",CMD+["up","-d","--pull","never","bao-recovery"])
    checked=restore.read("FORK_RUNTIME_BOUNDARY",["docker","inspect",CLONE,"--format",
        '{{json .HostConfig.PortBindings}} {{range .Mounts}}{{if eq .Destination "/openbao/data"}}{{.Name}}{{end}}{{end}} {{json .NetworkSettings.Networks}}'])
    ports,name,network=checked.stdout.decode().strip().split(maxsplit=2)
    assert json.loads(ports) in ({},None)
    assert name==volume and set(json.loads(network))=={PROJECT+"_recovery_only"}
    return "https://127.0.0.1:8200"



def prepare():
    assert restore.wait_status("FRESH_PROVIDER")["initialized"] is False
    init=restore.read("FORK_INITIALIZE",restore.TLS+["bao","operator","init","-key-shares=1",
                          "-key-threshold=1","-format=json"],include_output=False)
    temp=json.loads(init.stdout)
    local_key,local_token=temp["unseal_keys_b64"][0],temp["root_token"]
    restore.private_tokens.extend([local_key,local_token])
    restore.unseal("FORK_UNSEAL_INITIAL",local_key)
    restore.auth_read("FORK_RESTORE_INDEX_130",local_token,"operator","raft","snapshot",
                      "restore","-force","/fixture/openbao-source.snap")


def await_current_credential(lineage):
    for i in range(14):
        time.sleep(0.4)
        native=restore.wait_status(f"STATUS-RESTORE-{i:02d}")
        if native["sealed"]:
            restore.unseal(f"UNSEAL-RECOVERED-{i:02d}",BAO["lab_only_unseal_key"])
        current=restore.auth_read(f"FORK_READ_V1-{i:02d}",BAO["lab_only_root_token"],
                                 "read","-format=json","rotation/data/"+lineage,allowed=(0,2))
        if current.returncode==0:
            data=json.loads(current.stdout)
            assert data["data"]["metadata"]["version"]==1
            return data
    raise RuntimeError("Restored fork does not have the expected v1 state")


def api(origin, label, method, path, body=None):
    script = r"""
IFS= read -r BAO_TOKEN
export SSL_CERT_FILE=/m606-tls/root.pem
if [ "$1" = "POST" ]; then
 IFS= read -r PAYLOAD
 exec wget -Y off -T 8 -S -O - --header "X-Vault-Token: $BAO_TOKEN" --header "Content-Type: application/json" --post-data "$PAYLOAD" "$2"
fi
exec wget -Y off -T 8 -S -O - --header "X-Vault-Token: $BAO_TOKEN" "$2"
"""
    lines=BAO["lab_only_root_token"]+"\n"
    if body is not None:
        lines+=json.dumps(body)+"\n"
    proc=restore.read(label+"-WIRE",restore.TLS+["sh","-c",script,"sh",method,origin+path],lines.encode())
    buf=proc.stdout.decode()
    stderr=proc.stderr.decode()
    assert sanitize(buf)==buf
    status_matches=re.findall(r"HTTP/\d(?:\.\d)?\s+(\d{3})",stderr)
    assert status_matches and status_matches[-1]=="200"
    save(E/(label+".json"),{"method":method,"path":path,"tls_container_loopback":origin,
                             "fixture_body":body,"http_status":int(status_matches[-1]),"response":buf,
                             "wire_evidence":label+"-WIRE.json"})
    return json.loads(buf)


def run(p,resume=False):
    lineage=p["lineage"]
    path="/v1/rotation/data/"+lineage
    original=load(MIX/"live/A-rotate-v2.json")
    origin_receipt=json.loads(original["response_body"])
    assert original["path"]==path and original["method"]=="POST"
    body=original["request_body"]
    assert body["options"]["cas"]==1
    ap="/v1/rotation/data/"+lineage+"?version=2"
    old,_=call(E,"LIVE_A_V2_READ","bao","GET",ap,200)
    assert old["data"]["data"]==body["data"] and old["data"]["metadata"]["version"]==2
    if resume:
        volume=PROJECT+"_cold_data"
        previous=restore.read("FORK_STOPPED_VOLUME_BEFORE_RETRY",["docker","inspect",CLONE,"--format",
              '{{.State.Running}} {{range .Mounts}}{{if eq .Destination "/openbao/data"}}{{.Name}}{{end}}{{end}}'])
        assert previous.stdout.decode().strip()=="false "+volume
        restore.read("FORK_EXISTING_STATE_START",CMD+["start","bao-recovery"])
        origin="https://127.0.0.1:8200"
    else:
        origin=start()
        prepare()
    await_current_credential(lineage)
    repeat=api(origin,"FORK_ACTUAL_V2_WRITE","POST",path,body)
    verify=api(origin,"FORK_ACTUAL_V2_READ","GET",ap)
    assert repeat["data"]["version"]==2
    assert verify["data"]["data"]==old["data"]["data"]
    assert verify["data"]["metadata"]["version"]==old["data"]["metadata"]["version"]==2
    assert repeat["request_id"]!=origin_receipt["request_id"]==p["A_original_committed_v2_request_id"]
    old_B=load(MIX/"B-post-checkpoint/GITEA_RESTORED_BLOB.json")["stdout"].encode()
    old_B_doc=json.loads(old_B)
    assert sha256(old_B).hexdigest()==p["same_B_recovered_blob_sha256"]
    assert old_B_doc["openbao_request_id"]==origin_receipt["request_id"]
    assert old_B_doc["openbao_request_id"]!=repeat["request_id"]
    save(E/"RESULT.json",{
        "lineage":lineage,"starting_checkpoint_index":p["A_pre_raft_snapshot_index"],
        "identical_application_post_path_and_cas_payload_confirmed":True,
        "observed_equal_projection":["lineage","KV_version","application_value"],
        "whole_response_byte_equality_claimed":False,
        "original_read_record_created_time":old["data"]["metadata"]["created_time"],
        "fork_read_record_created_time":verify["data"]["metadata"]["created_time"],
        "original_native_write_id":origin_receipt["request_id"],
        "fork_native_write_id":repeat["request_id"],
        "original_B_git_commit":p["B_committed_git_sha"],"original_B_receipt_mismatches_fork":True,
        "same_provider_implementation":True,"native_contract_needs_real_A_receipt_before_B_publication":True,
    })
    print(E/"RESULT.json")


if __name__=="__main__":
    resume=sys.argv[1:]==["--resume-authenticated-internal-fork"]
    if sys.argv[1:]==["--internal-https-after-port-check"] or resume:
        assert (E/"FAILURE.json").is_file()
        if resume:
            prior=load(E/"internal-https/FORK_ACTUAL_V2_WRITE-WIRE.json")
            assert prior["exit_code"]!=0 and prior["stdout_bytes"]==0
            E=E/"internal-https-complete"
        else:
            E=E/"internal-https"
        PROJECT="dcl-m606-receipt-fork-internal"
        CLONE=PROJECT+"-bao-recovery-1"
        CMD[3]=PROJECT
    elif sys.argv[1:]:
        raise SystemExit("Unexpected receipt fork arguments")
    E.mkdir(exist_ok=False)
    try:
        run(setup(),resume=resume)
    except Exception as error:
        save(E/"FAILURE.json",{"utc":timestamp(),"type":type(error).__name__,"message":sanitize(str(error))})
        raise
    finally:
        check=subprocess.run(["docker","inspect",CLONE,"--format","{{.State.Running}}"],capture_output=True,timeout=12)
        if check.returncode==0:
            if check.stdout.strip()==b"true":
                restore.read("FORK_STOP",CMD+["stop","-t","5","bao-recovery"])
            stop=restore.read("FORK_FINAL",["docker","inspect",CLONE,"--format","{{.State.Running}}"])
            assert stop.stdout.strip()==b"false"
        os.environ.pop(ENV,None)

