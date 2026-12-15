"""Use the frozen collector's lane archive function with the bounded writer."""

import ast
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
REPLAY = HERE / "fixture"
CAPACITY = 637952
V920 = BASE / "G2_V920_R47_OUTER_ARCHIVE_RETENTION_GATE_V1"
ANCHORS = {"V856":"f1bcc73018480f336354e357c0098dea2d8c8e69da1b74c934a51c8eb99f5e0a",
           "V857":"286f08f94c79b27fecd1e0129e33c42fae067ba760c3b9df4c9b75e3c59ff671"}


def pin(path, checksum, width=None):
    with path.open("rb",buffering=0) as stream:
        raw=stream.read(262145)
    assert len(raw)<=262144 and (width is None or len(raw)==width) and sha256(raw).hexdigest()==checksum,path
    return raw,{"path":str(path),"bytes":len(raw),"sha256":checksum}


def read_end(revision):
    path=BASE/f"G2_{revision}_PARTIAL_ACCEPTANCE_V1.json"
    raw, basis=pin(path,ANCHORS[revision])
    recorded=json.loads(raw)
    assert recorded["formal_28_54"]=="NOT_RUN"
    returns={}
    for lane in ("stdout","stderr"):
        row=recorded["evidence"][lane]
        source=Path(row["path"]).resolve(strict=True)
        assert source.is_relative_to(BASE)
        returns[lane]=pin(source,row["sha256"],row["bytes"])[0],source
    return basis,returns


def archive_function(body,path):
    tree=ast.parse(body)
    function=next(node for node in tree.body if isinstance(node,ast.FunctionDef) and node.name=="archive_lanes")
    scope={"__name__":"_v921_frozen_collector_function"}
    exec(compile(ast.Module(body=[function],type_ignores=[]),str(path),"exec"),scope)
    return scope["archive_lanes"]


def exact_refusal(action, kind, expected):
    try:
        action()
    except kind as error:
        assert str(error)==expected
        return
    raise AssertionError(expected)


def replay(collector, bindings, sink, routes, *, fault):
    api=bindings(sink)
    helpers={"record":api.record,"document":api.document}
    original={name:body for name,(body,_) in routes.items()}
    lanes={name:{"raw":bytearray(body),"EOF":True} for name,body in original.items()}
    with ExitStack() as readers:
        proc=SimpleNamespace(**{name:readers.enter_context(path.open("rb",buffering=0))
                               for name,(_,path) in routes.items()})
        if fault:
            exact_refusal(lambda: collector(helpers,proc,lanes,sink.directory,"fixture"),
                          OSError,"OUTER_ARCHIVE_SHORT_WRITE")
            assert all(bytes(lanes[name]["raw"])==body and not getattr(proc,name).closed for name,body in original.items())
            saved=helpers["document"](sink.directory/"fixture.unknown.actual.json",{
                "state":"UNKNOWN_NO_RETRY",
                "raw_at_stop":{name:helpers["record"](sink.directory/f"unknown.{name}.prefix.raw",bytes(lane["raw"]))
                               for name,lane in lanes.items()}})
            assert saved["bytes"]==sink.entries["fixture.unknown.actual.json"]["requested_bytes"]
            stem="unknown.final"
        else:
            stem="fixture"
        raw,refs=collector(helpers,proc,lanes,sink.directory,stem)
        assert raw==original and all(getattr(proc,lane).closed and "raw" not in lanes[lane] for lane in original)
        for lane,body in original.items():
            generated=refs[lane]
            assert refs[lane+"_EOF"] is True and generated["bytes"]==len(body)
            assert (sink.directory/f"{stem}.{lane}.raw").read_bytes()==body and generated["sha256"]==sha256(body).hexdigest()
    outside=REPLAY/"outside-slot.raw"
    exact_refusal(lambda:api.record(outside,b"outside"),ValueError,"OUTER_ARCHIVE_PATH_OUTSIDE_BOUND_DIRECTORY")
    assert not outside.exists()
    physical=sum(path.stat().st_size for path in sink.directory.iterdir())
    assert physical==sink.charged_bytes-int(fault)
    return {"fault_control":fault,"lanes_closed":True,"eof":{lane:refs[lane+"_EOF"] for lane in original},
            "both_raw_prefixes_available_after_initial_short_write":bool(fault),
            "all_written_slots":len(sink.entries),"physically_retained_bytes":physical,"charged_bytes":sink.charged_bytes}


def main():
    collector_path=BASE/"G2_V842_R47_LOCAL_ARCHIVE_PATH_CORRECTION_V1/check_committed_close.py"
    frozen,collector_ref=pin(collector_path,"d4fb62a5af7226da1679c95b15cdfee6217adde755920328f0e3a784a7e98283")
    retention_source,retention_ref=pin(V920/"check_retention.py","315ec6e5f0ebeeb75c9d68a68c9ce852e83c0fff2e5108c257b49b0ae4206ce4")
    previous={"__file__":retention_ref["path"],"__name__":"_v921_reused_fixture_definitions"}
    exec(compile(retention_source,retention_ref["path"],"exec",dont_inherit=True),previous)
    adapter_source,adapter_ref=pin(HERE/"archive_helpers.py","f920b10ba8a8c463fad4d8dd537ea27af5e64e7b8b52c96ece889aa9ac198b5c")
    adapter={"__file__":adapter_ref["path"],"__name__":"_v921_bound_archive_catalogue"}
    exec(compile(adapter_source,adapter_ref["path"],"exec",dont_inherit=True),adapter)
    collector=archive_function(frozen,collector_path)
    assert sum(previous["CAPS"].values())==194560
    REPLAY.mkdir()
    cases={}
    anchors={}
    for revision,fault in (("V856",False),("V857",True)):
        anchors[revision],routes=read_end(revision)
        target=REPLAY/revision
        target.mkdir()
        construct=previous["FaultControlRetention"] if fault else previous["Retention"]
        cases[revision]=replay(collector,adapter["ArchiveHelpers"],construct(target,CAPACITY),routes,fault=fault)
    output={"schema":"g2-v921-r47-collector-retention-join/1","state":"FROZEN_COLLECTOR_BOUNDED_WRITER_JOIN_PASS",
            "frozen_collector":collector_ref,"frozen_retention_fixture":retention_ref,"adapter":adapter_ref,"origins":anchors,"cases":cases,
            "outer_slot_reservation":194560,"new_role_starts":0,"protected_writes":0,"formal_R47_approved":False,
            "scope":"Original archive_lanes function on archived bytes and ordinary file descriptors. No process startup, real-time observer, or historical close is inferred."}
    with (HERE/"collector_retention_controls.actual.json").open("x",encoding="utf-8",newline="\n") as result:
        json.dump(output,result,ensure_ascii=False,indent=2)
        result.write("\n")
    print(json.dumps({k:output[k] for k in ("state","cases")}))


if __name__=="__main__":
    main()
