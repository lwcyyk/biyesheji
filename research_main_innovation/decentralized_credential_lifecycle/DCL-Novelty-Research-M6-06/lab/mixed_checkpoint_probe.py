"""Recover a consistent and an inconsistent pair from stock app backups of one lab rotation."""
from base64 import b64encode
from contextlib import contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import time
from uuid import uuid4

import native_restore_drill as restore
from reverse_order_probe import BAO, GITEA, call, save, sanitize, timestamp

E = Path("evidence/dual-app/mixed-checkpoint")
P = Path("private/m606-mixed-checkpoint")
SOURCE_GIT = ["docker","compose","exec","-T","-u","git","gitea"]
ROOT_LABEL = "M606_MIXED_SNAPSHOT"


def reset_lab_view(root, private):
    restore.ROOT, restore.PRIVATE = root, private
    root.mkdir(exist_ok=False)
    private.mkdir(exist_ok=False)


def binding(lineage, request, version):
    return (json.dumps({"lineage":lineage,"openbao_request_id":request,"openbao_version":version},
                      sort_keys=True,separators=(",",":"))+"\n").encode()


def one_snapshot(out, path):
    reset_lab_view(out,path)
    meta=restore.bao_snapshot()
    return meta["Index"], sha256((path/"openbao-source.snap").read_bytes()).hexdigest()


def wait_b_outcome(out, commit, lineage):
    where=f"repo_id=(SELECT id FROM repository WHERE owner_name='{GITEA['user']}' AND lower_name='{lineage}')"
    query=("SELECT (SELECT commit_sha FROM repo_indexer_status WHERE "+where+" AND indexer_type=1) AS idx, "
           "(SELECT count(*) FROM action WHERE "+where+f" AND instr(content,'{commit}')>0) AS acts;")
    cli=SOURCE_GIT+["sqlite3","-readonly","-json","/data/gitea/gitea.db",query]
    for i in range(10):
        check=restore.read(f"B-PROJECTION-BEFORE-BACKUP-{i:02d}",cli)
        state=json.loads(check.stdout)[0]
        if state["idx"]==commit and state["acts"]>0:
            return
        time.sleep(0.4)
    raise RuntimeError("B index and activity did not reach the selected commit")


@contextmanager
def recovery_target(label, out, snapshot_file):
    assert label in ("old","new")
    project="dcl-m606-mixed-"+label
    clone=project+"-bao-recovery-1"
    command=["docker","compose","-p",project,"-f","conf/mixed-checkpoint-compose.yaml","--project-directory","."]
    restore.ROOT=out
    restore.PROJECT,restore.CLONE,restore.CMP=project,clone,command
    restore.TLS=command+["exec","-T","-e","BAO_ADDR=https://127.0.0.1:8200",
                         "-e","BAO_CACERT=/m606-tls/root.pem","bao-recovery"]
    assert ROOT_LABEL not in os.environ
    assert snapshot_file.resolve().is_relative_to((Path.cwd()/P).resolve())
    os.environ[ROOT_LABEL]=snapshot_file.resolve().as_posix()
    try:
        pre=restore.read("EMPTY_RECOVERY_NAME_CHECK",["docker","ps","-aq","--filter","name=^/"+clone+"$"])
        assert not pre.stdout.strip()
        volume=project+"_cold_data"
        check=restore.read("EMPTY_RECOVERY_VOLUME_CHECK",["docker","volume","ls","-q","--filter","name=^"+volume+"$"])
        assert not check.stdout.strip()
        restore.read("CREATE_RECOVERY_VOLUME",["docker","volume","create","--label",
                  "com.docker.compose.project="+project,"--label","com.docker.compose.volume=cold_data",volume])
        restore.set_volume_owner()
        restore.read("START_RECOVERY",command+["up","-d","--pull","never","bao-recovery"])
        raw=restore.read("ISOLATION",["docker","inspect",clone,"--format",
             '{{json .HostConfig.PortBindings}} {{range .Mounts}}{{if eq .Destination "/openbao/data"}}{{.Name}}{{end}}{{end}} {{json .NetworkSettings.Networks}}'])
        ports, at, networks=raw.stdout.decode().strip().split(maxsplit=2)
        assert json.loads(ports) in ({},None) and at==volume
        assert set(json.loads(networks))=={project+"_recovery_only"}
        yield
    finally:
        got=subprocess.run(["docker","inspect",clone,"--format","{{.State.Running}}"],capture_output=True,timeout=10)
        if got.returncode==0 and got.stdout.strip()==b"true":
            restore.read("STOP_RECOVERY",command+["stop","-t","5","bao-recovery"])
        if got.returncode==0:
            state=restore.read("FINAL_STOP_STATE",["docker","inspect",clone,"--format","{{.State.Running}}"])
            assert state.stdout.strip()==b"false"
        del os.environ[ROOT_LABEL]


def verify_A_cut(label, out, path, lineage, want_version, expected_payload, original_id):
    out.mkdir(exist_ok=False)
    with recovery_target(label,out,path/"openbao-source.snap"):
        assert restore.wait_status("FRESH_PROVIDER")["initialized"] is False
        init=restore.read("INITIALIZE_SYNTHETIC",restore.TLS+["bao","operator","init","-key-shares=1",
                          "-key-threshold=1","-format=json"],include_output=False)
        fresh=json.loads(init.stdout)
        local_key,local_token=fresh["unseal_keys_b64"][0],fresh["root_token"]
        restore.private_tokens.extend([local_key,local_token])
        restore.unseal("UNSEAL_TEMPORARY_INITIAL_STATE",local_key)
        restore.auth_read("RESTORE_PINNED_ARCHIVE",local_token,"operator","raft","snapshot",
                          "restore","-force","/fixture/openbao-source.snap")
        for attempt in range(16):
            time.sleep(0.45)
            status=restore.wait_status(f"STATE_AFTER_RESTORE-{attempt:02d}")
            if status["sealed"]:
                restore.unseal(f"UNSEAL_RESTORED_STATE-{attempt:02d}",BAO["lab_only_unseal_key"])
            answer=restore.auth_read(f"A_RESTORED_VALUE-{attempt:02d}",BAO["lab_only_root_token"],
                         "read","-format=json","rotation/data/"+lineage,allowed=(0,2))
            if answer.returncode==0:
                view=json.loads(answer.stdout)
                assert view["data"]["metadata"]["version"]==want_version
                assert view["data"]["data"]==expected_payload and view["request_id"]!=original_id
                break
        else:
            raise RuntimeError("Could not read authenticated recovered KV state")
        meta=restore.auth_read("A_RESTORED_VERSION_INDEX",BAO["lab_only_root_token"],
                        "read","-format=json","rotation/metadata/"+lineage)
        versions=json.loads(meta.stdout)["data"]
        assert versions["current_version"]==want_version
        assert ("2" in versions["versions"])==(want_version==2)
        save(out/"RESULT.json",{
            "restore_version":want_version,"KV_version_2_in_native_restored_index":want_version==2,
            "expected_payload_matched":True,"original_write_id_not_inferred_from_restore_read":True,
            "isolated_stock_node":True,
        })


def run():
    lineage="m606-checkpoint-"+uuid4().hex[:16]
    live=E/"live"
    live.mkdir()
    a_path="/v1/rotation/data/"+lineage
    b_path=f"/api/v1/repos/{GITEA['user']}/{lineage}/contents/reference.json"
    deadline=int(time.time())+65
    p1={"fixture":"before-mixed-checkpoint","lineage":lineage}
    p2={"fixture":"after-mixed-checkpoint","lineage":lineage}
    base,_=call(live,"A-create-v1","bao","POST",a_path,200,{"options":{"cas":0},"data":p1},deadline)
    assert base["data"]["version"]==1
    call(live,"B-isolated-repository","gitea","POST","/api/v1/user/repos",201,
         {"name":lineage,"private":True,"auto_init":True,"default_branch":"main"},deadline)
    prior=binding(lineage,base["request_id"],1)
    b1,_=call(live,"B-initial-reference","gitea","POST",b_path,201,
              {"content":b64encode(prior).decode(),"branch":"main","message":"M6-06 checkpoint fixture before"},deadline)
    before_idx,before_hash=one_snapshot(E/"A-old-source",P/"A-old")
    a2,_=call(live,"A-rotate-v2","bao","POST",a_path,200,{"options":{"cas":1},"data":p2},deadline)
    assert a2["data"]["version"]==2
    blob=binding(lineage,a2["request_id"],2)
    b2,_=call(live,"B-reference-commit","gitea","PUT",b_path,200,
              {"content":b64encode(blob).decode(),"sha":b1["content"]["sha"],"branch":"main",
               "message":"M6-06 checkpoint fixture after "+lineage},deadline)
    head=b2["commit"]["sha"]
    after_idx,after_hash=one_snapshot(E/"A-new-source",P/"A-new")
    assert after_idx>before_idx and before_hash!=after_hash

    reset_lab_view(E/"B-post-checkpoint",P/"B-post")
    restore.LINEAGE=lineage
    wait_b_outcome(restore.ROOT,head,lineage)
    restore.gitea_restore(head,blob)
    verify_A_cut("old",E/"restored-A-old",P/"A-old",lineage,1,p1,a2["request_id"])
    verify_A_cut("new",E/"restored-A-new",P/"A-new",lineage,2,p2,a2["request_id"])
    assert sha256((P/"A-old/openbao-source.snap").read_bytes()).hexdigest()==before_hash
    assert sha256((P/"A-new/openbao-source.snap").read_bytes()).hexdigest()==after_hash
    save(E/"RESULT.json",{
        "lineage":lineage,"A_original_committed_v2_request_id":a2["request_id"],"B_committed_git_sha":head,
        "same_B_recovered_blob_sha256":sha256(blob).hexdigest(),
        "A_pre_raft_snapshot_index":before_idx,"A_post_raft_snapshot_index":after_idx,
        "A_pre_archive_sha256":before_hash,"A_post_archive_sha256":after_hash,
        "mixed_cut":{"restored_A_version":1,"B_reference_requires_version":2,"binding_resolves":False},
        "aligned_control":{"restored_A_version":2,"same_B_reference_requires_version":2,"binding_resolves":True},
        "individually_verified_native_backups":True,"both_isolated_recovery_nodes_stopped":True,
        "physical_independent_failure_qualified":False,"new_candidate_implementation":False,
    })
    print(E/"RESULT.json")


if __name__=="__main__":
    E.mkdir(exist_ok=False)
    P.mkdir(exist_ok=False)
    try:
        run()
    except Exception as error:
        save(E/"FAILURE.json",{"utc":timestamp(),"type":type(error).__name__,"message":sanitize(str(error))})
        raise

