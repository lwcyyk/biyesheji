"""Exercise the frozen ordinary controller's read-only holder without launching roles."""
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import os
import sys

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
V943=BASE/"G2_V943_R56_V941_CURRENT_SAME_W_ORDINARY_CHAIN_V1"


def exact(path,checksum):
    raw=path.read_bytes()
    assert sha256(raw).hexdigest()==checksum,path
    return raw,{"path":str(path),"bytes":len(raw),"sha256":checksum}


def main():
    manifest, frozen=exact(V943/"fixture.frozen.json","e754fd605cc5821e8563147fbf63f0f482caccb3015d4a3e673058153eb403b8")
    freeze=json.loads(manifest)
    assert (V943/"fixture.intent.json").is_file() and not (V943/"nested_chain.actual.json").exists()
    marker=(V943/"fixture.stopped.actual.json").read_bytes()
    prior=json.loads(marker)
    assert prior["state"]=="UNKNOWN_NO_RETRY" and prior["type"]=="ModuleNotFoundError"
    deps=freeze["dependencies"]
    exact(Path(deps["path"]),deps["sha256"])
    cat=freeze["runtime_catalogue"]
    exact(Path(cat["path"]),cat["sha256"])
    orchestrator=freeze["sources"]["check_full_chain.py"]
    raw,src=exact(Path(orchestrator["path"]),orchestrator["sha256"])
    ns={"__file__":src["path"],"__name__":"_v944_ordinary_controller_only"}
    exec(compile(raw,src["path"],"exec",dont_inherit=True),ns)
    with ExitStack() as stack:
        _, shared, width, identity, t01, all_originals, requests=ns["hold_W_sources"](stack)
        assert len(all_originals)==106 and len(shared)==17 and len(t01)==6 and width==24265598
        for fd,original,record in all_originals.values():
            stamp=os.fstat(fd)
            assert identity(original)==record["identity"] and stamp.st_nlink==record["links"]
    assert not (V943/"nested_chain.actual.json").exists()
    assert (V943/"fixture.stopped.actual.json").read_bytes()==marker
    report={"schema":"g2-v944-r56-current-holder-only/1","state":"CP314_ORDINARY_CONTROLLER_SOURCE_HOLDERS_PASS",
            "CP314":sys.executable,"prior_frozen":frozen,"tested_controller":src,"prior_stop_sha256":sha256(marker).hexdigest(),
            "distinct_originals":106,"shared_images":17,"T01_originals":6,"body_and_EOF_read_requests":width,
            "read_calls":requests,"all_closed":True,"prior_attempt_retried":False,"ordinary_role_starts":0,
            "formal_R56_starts":0,"formal_native_starts":0,"protected_writes":0}
    with (HERE/"controller_preflight.actual.json").open("x",encoding="utf-8",newline="\n") as out:
        json.dump(report,out,ensure_ascii=False,indent=2)
        out.write("\n")
    print(json.dumps({k:report[k] for k in ("state","distinct_originals","shared_images","T01_originals","read_calls","ordinary_role_starts")}))


if __name__=="__main__":
    main()
