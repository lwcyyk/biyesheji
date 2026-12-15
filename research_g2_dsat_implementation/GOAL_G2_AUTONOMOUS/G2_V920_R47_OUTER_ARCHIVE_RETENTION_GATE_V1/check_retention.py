"""Replay known archive files and check retention on a real short write."""

import ast
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
REPLAY = HERE / "archive_replays"
SOURCE = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\r47_code\run_dsat_poison28_supervisor_r845.py")
ANCHORS = {
    "V851": "128dff37ef9cf9d40bf9e13c9873d6866d41ff2f2a32d7880a70cdc896cc8253",
    "V856": "f1bcc73018480f336354e357c0098dea2d8c8e69da1b74c934a51c8eb99f5e0a",
    "V857": "286f08f94c79b27fecd1e0129e33c42fae067ba760c3b9df4c9b75e3c59ff671",
}
ROUTES = {
    "V851": ("intent","raw_stdout","raw_stderr","original_terminal","archive_summary","after_close_tail"),
    "V856": ("intent","stdout","stderr","original_supervisor_terminal","archive_summary","archive_tail"),
    "V857": ("startup_intent","stdout","stderr","supervisor_terminal","archive_summary","archive_tail"),
}
NORMAL = ("fixture.execution.intent.json","fixture.stdout.raw","fixture.stderr.raw","fixture.terminal.actual.json",
          "archive.summary.actual.json","archive.tail.actual.json")


def encode(value):
    return (json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=True)+"\n").encode()


def pin(path, checksum, width=None):
    with path.open("rb",buffering=0) as stream:
        raw=stream.read(262145)
    assert len(raw)<=262144 and (width is None or len(raw)==width) and sha256(raw).hexdigest()==checksum,path
    return raw,{"path":str(path),"bytes":len(raw),"sha256":checksum}


RETENTION_PATH = HERE / "retention.py"
retention_source, RETENTION_REF = pin(RETENTION_PATH,"0cc0bb9604271f4e44487dcd8312cdb8301b123e07af02664acdae1d768a6d75")
retention_scope = {"__file__":str(RETENTION_PATH),"__name__":"_v920_pinned_retention"}
exec(compile(retention_source,str(RETENTION_PATH),"exec",dont_inherit=True),retention_scope)
CAPS, Retention = retention_scope["CAPS"], retention_scope["Retention"]


def constant(tree, name):
    return ast.literal_eval(next(node.value for node in tree.body if isinstance(node,ast.Assign)
                                 and any(isinstance(key,ast.Name) and key.id==name for key in node.targets)))


def inputs(revision):
    path=BASE/f"G2_{revision}_PARTIAL_ACCEPTANCE_V1.json"
    raw, anchor=pin(path,ANCHORS[revision])
    report=json.loads(raw)
    assert report["formal_28_54"]=="NOT_RUN"
    selected={}
    for slot,key in zip(NORMAL,ROUTES[revision],strict=True):
        row=report["evidence"][key]
        file=Path(row["path"]).resolve(strict=True)
        assert file.is_relative_to(BASE)
        selected[slot]=pin(file,row["sha256"],row["bytes"])[0]
    return anchor,selected


def replay(revision, data, capacity):
    destination=REPLAY/revision
    destination.mkdir()
    archive=Retention(destination,capacity)
    for name,body in data.items():
        archive.write(name,body)
    # Reference-only independent readback does not copy witness bodies.
    observed=[]
    for name,row in archive.entries.items():
        item=destination/name
        checked,_=pin(item,row["sha256"],row["requested_bytes"])
        assert data[name]==checked
        observed.append({"leaf":name,"bytes":len(checked),"sha256":row["sha256"]})
    archive.write("archive.readback.actual.json",encode({"scope":"REPLAYED_ARCHIVE_BYTES_ONLY","original_case":revision,"rows":observed}))
    assert archive.charged_bytes==sum(path.stat().st_size for path in destination.iterdir())
    return {"observed_original_sidecar_bytes":sum(len(item) for item in data.values()),
            "replay_payload_bytes_with_recheck":archive.charged_bytes,"files":len(archive.entries)}


class ShortOutput:
    def __init__(self, stream):
        self.stream=stream

    def __enter__(self):
        return self

    def __exit__(self,*status):
        self.stream.close()

    def write(self, raw):
        return self.stream.write(raw[:-1])

    def fileno(self):
        return self.stream.fileno()


class FaultControlRetention(Retention):
    @staticmethod
    def _open(path):
        stream=Retention._open(path)
        return ShortOutput(stream) if path.name=="fixture.stdout.raw" else stream


def expect_failure(action, exception, issue):
    try:
        action()
    except exception as error:
        assert str(error)==issue
        return
    raise AssertionError(issue)


def short_write_control(data, capacity):
    destination=REPLAY/"short-write-control"
    destination.mkdir()
    archive=FaultControlRetention(destination,capacity)
    archive.write("fixture.execution.intent.json",data["fixture.execution.intent.json"])
    raw=data["fixture.stdout.raw"]
    assert len(raw)==665
    expect_failure(lambda: archive.write("fixture.stdout.raw",raw),OSError,"OUTER_ARCHIVE_SHORT_WRITE")
    partial=(destination/"fixture.stdout.raw").read_bytes()
    assert partial==raw[:-1]
    expect_failure(lambda: archive.write("fixture.stdout.raw",raw),ValueError,"OUTER_ARCHIVE_SLOT_ALREADY_SPENT")
    expect_failure(lambda: archive.write("fixture.stderr.raw",b"0"*(CAPS["fixture.stderr.raw"]+1)),
                   ValueError,"OUTER_ARCHIVE_RECORD_WIDTH")
    assert not (destination/"fixture.stderr.raw").exists() and "fixture.stderr.raw" not in archive.entries
    assert (destination/"fixture.stdout.raw").read_bytes()==partial
    archived={"unknown.stdout.prefix.raw":partial,"unknown.stderr.prefix.raw":b"",
              "unknown.final.stdout.raw":raw,"unknown.final.stderr.raw":data["fixture.stderr.raw"],
              "fixture.unknown.actual.json":encode({"state":"UNKNOWN_NO_RETRY","fault":"CONTROLLED_SHORT_WRITE"}),
              "fixture.unknown_terminal.actual.json":data["fixture.terminal.actual.json"]}
    for name,body in archived.items():
        archive.write(name,body)
    charged, retained=archive.charged_bytes,sum(path.stat().st_size for path in destination.iterdir())
    assert charged-retained==1 and charged<=sum(CAPS.values())
    return {"initial_slot":archive.entries["fixture.stdout.raw"],"coexisting_unknown_slots":len(archived),
            "all_charged_bytes":charged,"physically_retained_bytes":retained,"same_slot_retry_refused":True,
            "over_limit_checked_before_create":True}


def main():
    supervisor, supervisor_ref=pin(SOURCE,"b154a69b7d104f9c2e216106ac5ea5e26f038a39342882c87b3bf548b2c95931")
    tree=ast.parse(supervisor)
    total=constant(tree,"EVIDENCE_BYTES")
    child=constant(tree,"CHILD_ARTIFACT_CAP_SUM")
    failure=constant(tree,"FAILURE_STDOUT_CAP")
    r919, r919_ref=pin(BASE/"G2_V919_R47_FINAL_RECEIPT_ENVELOPE_V1/final_receipt_envelope.unapproved.json",
                       "237790c0ddef3182964ffaa2a2731a4c8270bcb5c9edc6e62e3d8cccbfa2bd74")
    inner=json.loads(r919)
    witness_cap=524288
    assert inner["conditional_inner_witness_upper_bytes"]<witness_cap
    assert total==2097152 and failure==1024 and CAPS["fixture.stdout.raw"]==failure
    available=total-child-failure-witness_cap
    assert available==637952 and sum(CAPS.values())==194560
    REPLAY.mkdir()
    sources,outcomes={},{}
    for revision in ROUTES:
        sources[revision],original=inputs(revision)
        outcomes[revision]=replay(revision,original,available)
    _,example=inputs("V857")
    controlled_short=short_write_control(example,available)
    result={"schema":"g2-v920-r47-outer-retention-slot-fixture/1","state":"BOUNDED_OUTER_REPLAY_WRITES_AND_SHORT_WRITE_CONTROL_PASS",
            "source_supervisor":supervisor_ref,"inner_envelope":r919_ref,"retention_writer":RETENTION_REF,"archived_bases":sources,
            "fixed_archive_slots":CAPS,"all_outer_slots_reserved_bytes":sum(CAPS.values()),
            "conditional_total_joint_R7_bytes":child+failure+witness_cap+sum(CAPS.values()),
            "conditional_R7_remaining_bytes":available-sum(CAPS.values()),"replays":outcomes,
            "short_write_control":controlled_short,"formal_R7_approved":False,"new_role_starts":0,
            "scope":"Local replay writer only. No protected writes or original runner replay. Production outer authority, live capture and same-attempt tail remain open."}
    path=HERE/"retention_controls.actual.json"
    with path.open("xb") as file:
        file.write(encode(result))
    print(json.dumps({key:result[key] for key in ("state","all_outer_slots_reserved_bytes","conditional_total_joint_R7_bytes",
                                                "conditional_R7_remaining_bytes","short_write_control")}))


if __name__=="__main__":
    main()
