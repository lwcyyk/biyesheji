"""Archive native A/B state and recover it in a disposable, isolated lab environment."""
from base64 import b64decode
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
import tarfile
import time
from urllib.request import ProxyHandler, Request, build_opener

from reverse_order_probe import BAO, GITEA, call, save, sanitize, timestamp

ROOT = Path("evidence/dual-app/native-restore-drill")
PRIVATE = Path("private/m606-restore-checkpoint")
LINEAGE = "m606-txcounter-7c6a5d83bc3746e9"
ORIGINAL = Path("evidence/dual-app/native-sql-trace") / LINEAGE
PROJECT = "dcl-m606-recovery"
CMP = ["docker","compose","-p",PROJECT,"-f","conf/restore-drill-compose.yaml","--project-directory","."]
SVC = "bao-recovery"
CLONE = PROJECT+"-bao-recovery-1"
TLS = CMP + ["exec","-T","-e","BAO_ADDR=https://127.0.0.1:8200",
             "-e","BAO_CACERT=/m606-tls/root.pem",SVC]
SOURCE_GIT = ["docker","compose","exec","-T","-u","git","gitea"]
private_tokens = []


def clean(raw):
    text = sanitize(raw.decode("utf-8","replace"))
    for secret in private_tokens:
        text = text.replace(secret, "[temporary synthetic token omitted]")
    return text


def read(name, args, stdin=None, allowed=(0,), include_output=True, timeout=22):
    started = timestamp()
    proc = subprocess.run(args, input=stdin, capture_output=True, timeout=timeout)
    row = {"argv":args,"started_utc":started,"ended_utc":timestamp(),"exit_code":proc.returncode,
           "stdout_bytes":len(proc.stdout),"stdout_sha256":sha256(proc.stdout).hexdigest()}
    if include_output:
        row.update({"stdout":clean(proc.stdout),"stderr":clean(proc.stderr)})
    save(ROOT/(name+".json"),row)
    if proc.returncode not in allowed:
        raise RuntimeError(f"{name} exited {proc.returncode}")
    return proc


def new_bytes(path, data):
    with path.open("xb") as stream:
        stream.write(data)


def bao_snapshot():
    url="http://127.0.0.1:18760/read/bao/v1/sys/storage/raft/snapshot"
    client=build_opener(ProxyHandler({}))
    request=Request(url,headers={"X-Vault-Token":BAO["lab_only_root_token"]})
    with client.open(request,timeout=20) as response:
        status=response.code
        data=response.read(128*1024*1024+1)
    assert status==200 and 0<len(data)<=128*1024*1024
    new_bytes(PRIVATE/"openbao-source.snap",data)
    with tarfile.open(fileobj=BytesIO(data),mode="r:gz") as archive:
        files={entry.name:archive.extractfile(entry).read() for entry in archive if entry.isfile()}
    assert {"meta.json","state.bin","SHA256SUMS","SHA256SUMS.sealed"}<=files.keys()
    checked=[]
    for row in files["SHA256SUMS"].decode().splitlines():
        digest,name=row.split(maxsplit=1)
        name=name.strip().lstrip("*")
        assert name in files and digest==sha256(files[name]).hexdigest()
        checked.append(name)
    assert {"meta.json","state.bin"}<=set(checked)
    meta=json.loads(files["meta.json"])
    save(ROOT/"BAO_SNAPSHOT_SOURCE.json",{"endpoint":url,"http_status":status,"length":len(data),
       "snapshot_sha256":sha256(data).hexdigest(),"verified_plain_hash_members":checked,
       "meta":meta,"archive_member_names":sorted(files),"separate_audit_file_in_archive":False})
    return meta


def gitea_restore(head, blob):
    scratch=read("GITEA_TMP_DIRECTORY",SOURCE_GIT+["mktemp","-d","/tmp/m606-checkpoint.XXXXXX"]).stdout.decode().strip()
    assert re.fullmatch(r"/tmp/m606-checkpoint\.[A-Za-z0-9]+",scratch)
    repo=f"/data/git/repositories/{GITEA['user']}/{LINEAGE}.git"
    read("GITEA_BUNDLE",SOURCE_GIT+["git","--git-dir="+repo,"bundle","create",scratch+"/reference.bundle","refs/heads/main"])
    read("GITEA_SQLITE_BACKUP",SOURCE_GIT+["sqlite3","-readonly","/data/gitea/gitea.db"],
         (f'.timeout 5000\n.backup {scratch}/state.db\n').encode())
    found={}
    for name in ("reference.bundle","state.db"):
        data=read("GITEA_PRIVATE_EXPORT_"+name.split(".")[0],SOURCE_GIT+["cat",scratch+"/"+name],
                  include_output=False).stdout
        assert data
        new_bytes(PRIVATE/name,data)
        found[name]={"bytes":len(data),"sha256":sha256(data).hexdigest()}
    detached=PRIVATE/"detached-repository.git"
    read("GITEA_RESTORE_LOCAL_BARE_COPY",["git","clone","--bare",str((PRIVATE/"reference.bundle").resolve()),str(detached)])
    base=["git","--git-dir="+str(detached)]
    recovered=read("GITEA_RESTORED_HEAD",base+["rev-parse","refs/heads/main"]).stdout.decode().strip()
    restored_blob=read("GITEA_RESTORED_BLOB",base+["cat-file","blob",head+":reference.json"]).stdout
    assert recovered==head and restored_blob==blob
    value=(PRIVATE/"state.db").resolve().as_uri()+"?mode=ro"
    with sqlite3.connect(value,uri=True) as db:
        assert db.execute("PRAGMA integrity_check").fetchone()==("ok",)
        repo_id=db.execute("SELECT id FROM repository WHERE owner_name=? AND lower_name=?",
                           (GITEA["user"],LINEAGE)).fetchone()[0]
        branch=db.execute("SELECT commit_id FROM branch WHERE repo_id=? AND name='main'",(repo_id,)).fetchone()[0]
        index=db.execute("SELECT commit_sha FROM repo_indexer_status WHERE repo_id=? AND indexer_type=1",
                         (repo_id,)).fetchone()[0]
        activity=db.execute("SELECT count(*) FROM action WHERE repo_id=? AND instr(content,?)>0",
                            (repo_id,head)).fetchone()[0]
    assert branch==index==head and activity>=1
    save(ROOT/"GITEA_DETACHED_READBACK.json",{
        "artifacts":found,"detached_git_branch_sha":recovered,"detached_exact_blob_verified":True,
        "copied_sqlite_integrity_check":"ok","restored_branch_commit_id":branch,
        "restored_indexer_commit_id":index,"matching_activity_rows":activity,
    })


def wait_status(label):
    for i in range(12):
        p=read(f"{label}-{i:02d}", TLS+["bao","status","-format=json"], allowed=(0,1,2))
        try:
            answer=json.loads(p.stdout)
        except json.JSONDecodeError:
            time.sleep(0.45)
            continue
        if "initialized" in answer:
            return answer
    raise RuntimeError("Disposable restore node did not expose native status")


def unseal(label,key):
    proc=read(label,TLS+["bao","write","-format=json","sys/unseal","key=-"],(key+"\n").encode(),
              allowed=(0,2))
    assert proc.returncode==0
    body=json.loads(proc.stdout)
    assert body.get("data",body)["sealed"] is False


def auth_read(label,token,*args,allowed=(0,)):
    shell="IFS= read -r BAO_TOKEN; export BAO_TOKEN; exec bao \"$@\""
    return read(label,TLS+["sh","-c",shell,"bao",*args],(token+"\n").encode(),allowed=allowed)


def set_volume_owner():
    volume=PROJECT+"_cold_data"
    permission_script='id openbao && chown 100:1000 /openbao/data && chmod 0700 /openbao/data && stat -c "%u %g %a" /openbao/data'
    read("RECOVERY_FIX_ONLY_DISPOSABLE_VOLUME",["docker","run","--pull","never","--network","none",
         "--name",PROJECT+"-volume-owner","--user","0:0","--mount",
         "type=volume,source="+volume+",target=/openbao/data",
         "--entrypoint","sh","dcl-m606-local/openbao:amd64-01bdba09","-c",permission_script])


def recovery(snapshot, original_payload, resume=False, fresh_target=False):
    if resume:
        expected="false dcl-m606-recovery_cold_data"
        read("RECOVERY_BOOT_FAILURE_LOG",["docker","logs","--tail","20",CLONE])
        before=read("RECOVERY_STOPPED_VOLUME_CHECK",["docker","inspect",CLONE,"--format",
             '{{.State.Running}} {{range .Mounts}}{{if eq .Destination "/openbao/data"}}{{.Name}}{{end}}{{end}}'])
        assert before.stdout.decode().strip()==expected
        set_volume_owner()
        read("RECOVERY_CONTAINER_START",CMP+["start",SVC])
    else:
        listed=read("RECOVERY_NEW_PROJECT_CHECK",["docker","ps","-aq","--filter","name=^/"+CLONE+"$"]).stdout
        assert not listed.strip()
        if fresh_target:
            volume=PROJECT+"_cold_data"
            existing=read("RECOVERY_NEW_VOLUME_CHECK",["docker","volume","ls","-q","--filter","name=^"+volume+"$"])
            assert not existing.stdout.strip()
            read("RECOVERY_CREATE_SCRATCH_VOLUME",["docker","volume","create","--label",
                "com.docker.compose.project="+PROJECT,"--label","com.docker.compose.volume=cold_data",volume])
            set_volume_owner()
        read("RECOVERY_CONTAINER_START",CMP+["up","-d","--pull","never",SVC])
    local=read("RECOVERY_CONTAINER_BOUNDARY",["docker","inspect",CLONE,"--format",
         '{{.Config.Labels}} {{json .HostConfig.PortBindings}} {{range .Mounts}}{{if .Name}}{{.Name}}:{{.Destination}} {{end}}{{end}}'])
    info=local.stdout.decode()
    assert PROJECT in info and PROJECT+"_cold_data:/openbao/data" in info
    assert "dcl-m6-06_bao_data" not in info
    ports=read("RECOVERY_PORTS",["docker","inspect",CLONE,"--format","{{json .HostConfig.PortBindings}}"])
    assert json.loads(ports.stdout) in ({},None)
    networks=read("RECOVERY_NETWORKS",["docker","inspect",CLONE,"--format","{{json .NetworkSettings.Networks}}"])
    assert set(json.loads(networks.stdout))=={PROJECT+"_recovery_only"}
    boot=wait_status("RECOVERY_INITIAL_STATUS")
    assert boot["initialized"] is False
    init=read("RECOVERY_INITIALIZATION",TLS+["bao","operator","init","-key-shares=1","-key-threshold=1","-format=json"], include_output=False)
    profile=json.loads(init.stdout)
    new_key=profile["unseal_keys_b64"][0]
    new_token=profile["root_token"]
    private_tokens.extend([new_key,new_token])
    unseal("RECOVERY_UNSEAL_FRESH_CLONE",new_key)
    auth_read("RECOVERY_STOCK_RESTORE",new_token,"operator","raft","snapshot","restore","-force","/fixture/openbao-source.snap")
    original_token=BAO["lab_only_root_token"]
    key=BAO["lab_only_unseal_key"]
    for i in range(16):
        time.sleep(0.4)
        status=wait_status(f"RECOVERY_POST_RESTORE_STATUS-{i:02d}")
        if status["sealed"]:
            unseal(f"RECOVERY_OPEN_RESTORED_SEAL-{i:02d}",key)
        result=auth_read(f"RECOVERY_NATIVE_READ-{i:02d}",original_token,
                         "read","-format=json","rotation/data/"+LINEAGE,allowed=(0,2))
        if result.returncode==0:
            recovered=json.loads(result.stdout)
            assert recovered["data"]["metadata"]["version"]==2
            assert recovered["data"]["data"]==original_payload
            save(ROOT/"BAO_DETACHED_READBACK.json",{
                "recovered_version":2,"recovered_exact_state":True,
                "new_read_id":recovered["request_id"],"snapshot_index":snapshot["Index"],
                "historical_audit_file_required_for_original_write_id":True,
            })
            return recovered
    raise RuntimeError("Restore did not expose the source KV state with source credentials")


def run(resume_from=None,fresh_target=False):
    r=json.loads((ORIGINAL/"RESULT.json").read_bytes())
    b=json.loads((ORIGINAL/"09-gitea-commit-linked-reference.json").read_bytes())
    source_dir=resume_from or ROOT
    saved_source=source_dir/"BAO_SRC_KV_READ.json"
    if saved_source.is_file():
        previous=json.loads(saved_source.read_bytes())
        assert previous["http_status"]==200
        source=json.loads(previous["response_body"])
    else:
        source,_=call(ROOT,"BAO_SRC_KV_READ","bao","GET","/v1/rotation/data/"+LINEAGE+"?version=2",200)
    assert source["data"]["metadata"]["version"]==2
    head=r["git_ref_after"]
    blob=b64decode(b["request_body"]["content"])
    link=json.loads(blob)
    assert link["openbao_request_id"]==r["openbao_request_id"]
    assert sha256(blob).hexdigest()==r["git_blob_sha256"]
    if resume_from:
        profile=json.loads((resume_from/"BAO_SNAPSHOT_SOURCE.json").read_bytes())
        assert sha256((PRIVATE/"openbao-source.snap").read_bytes()).hexdigest()==profile["snapshot_sha256"]
        snapshot=profile["meta"]
        git_copy=json.loads((resume_from/"GITEA_DETACHED_READBACK.json").read_bytes())
        assert git_copy["detached_git_branch_sha"]==head
        for name, pin in git_copy["artifacts"].items():
            assert sha256((PRIVATE/name).read_bytes()).hexdigest()==pin["sha256"]
    else:
        snapshot=bao_snapshot()
        gitea_restore(head,blob)
    recovered=recovery(snapshot,source["data"]["data"],resume=resume_from is not None and not fresh_target,fresh_target=fresh_target)
    assert recovered["request_id"]!=r["openbao_request_id"]
    save(ROOT/"RESULT.json",{
        "source_lineage":LINEAGE,"isolated_openbao_raft_restore_passed":True,
        "stock_git_bundle_and_sqlite_online_backup_readback_passed":True,"recovered_openbao_version":2,
        "recovered_gitea_commit":head,"retained_exact_reference_to_historical_audit_id":r["openbao_request_id"],
        "snapshot_does_not_carry_external_audit_file":True,
        "profile":"Different Docker project, private network, new volume; same host.",
        "independent_physical_drive_failure_qualified":False,"backup_creation_extra_writes_not_counted":True,
        "complete_cross_domain_durable_commit_count":"UNKNOWN",
    })
    print(ROOT/"RESULT.json")


if __name__=="__main__":
    ROOT.mkdir(exist_ok=True)
    PRIVATE.mkdir(exist_ok=True)
    resume_from=None
    fresh_target=False
    if sys.argv[1:]==["--fresh-target-with-verified-checkpoints"]:
        resume_from=ROOT
        first=(ROOT/"clone-after-volume-repair/FAILURE.json")
        assert first.is_file() and json.loads(first.read_bytes())["type"]=="KeyError"
        ROOT=ROOT/"fresh-target-after-clone-cli-fix"
        ROOT.mkdir(exist_ok=False)
        PROJECT="dcl-m606-recovery-verified"
        CMP[3]=PROJECT
        CLONE=PROJECT+"-bao-recovery-1"
        TLS=CMP+TLS[8:]
        fresh_target=True
    elif sys.argv[1:]==["--continue-after-volume-repair"]:
        resume_from=ROOT
        ROOT=ROOT/"clone-after-volume-repair"
        ROOT.mkdir(exist_ok=False)
    elif sys.argv[1:] or any(PRIVATE.iterdir()):
        raise SystemExit("Specify --continue-after-volume-repair only for recorded initialization failure")
    try:
        run(resume_from,fresh_target=fresh_target)
    except Exception as error:
        failure_name="LATER_FAILURE.json" if (ROOT/"FAILURE.json").exists() else "FAILURE.json"
        save(ROOT/failure_name,{"utc":timestamp(),"type":type(error).__name__,"message":clean(str(error).encode())})
        raise
    finally:
        check=subprocess.run(["docker","inspect",CLONE,"--format","{{.State.Running}}"],capture_output=True,timeout=10)
        if check.returncode==0:
            if check.stdout.strip()==b"true":
                read("RECOVERY_FINAL_STOP",CMP+["stop","-t","5",SVC])
            state=read("RECOVERY_FINAL_STATE",["docker","inspect",CLONE,"--format","{{.State.Running}}"])
            assert state.stdout.strip()==b"false"
        terminal="ORIGINAL_LAB_SERVICE_STATE_AFTER_RECOVERY" if (ROOT/"ORIGINAL_LAB_SERVICE_STATE.json").exists() else "ORIGINAL_LAB_SERVICE_STATE"
        read(terminal,["docker","compose","ps","-q","bao","gitea","gateway"])

