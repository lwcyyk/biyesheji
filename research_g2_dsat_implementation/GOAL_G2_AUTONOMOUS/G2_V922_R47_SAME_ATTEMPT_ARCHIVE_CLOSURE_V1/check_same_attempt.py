"""Run the archive join over frozen records with labelled fixture clocks."""

from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
ARCHIVE = BASE / "G2_V884_R47_FAILURE_RECORD_CAP_BEFORE_ALLOCATION_V1"
CASES = {
    "V851": ("128dff37ef9cf9d40bf9e13c9873d6866d41ff2f2a32d7880a70cdc896cc8253",
             "original_terminal", "raw_stdout", "raw_stderr", "after_close_tail",None),
    "V856": ("f1bcc73018480f336354e357c0098dea2d8c8e69da1b74c934a51c8eb99f5e0a",
             "original_supervisor_terminal", "stdout", "stderr", "archive_tail","supervisor_witness"),
    "V857": ("286f08f94c79b27fecd1e0129e33c42fae067ba760c3b9df4c9b75e3c59ff671",
             "supervisor_terminal", "stdout", "stderr", "archive_tail","physical_witness"),
}


def digest(raw):
    return sha256(raw).hexdigest()


def pin(path, expected, size=None):
    path=Path(path)
    assert path.resolve(strict=True).is_relative_to(BASE)
    with path.open("rb",buffering=0) as file:
        raw=file.read(262145)
    assert len(raw)<=262144 and (size is None or len(raw)==size) and digest(raw)==expected,path
    return raw,{"path":str(path),"bytes":len(raw),"sha256":expected}


def checked(row):
    return pin(row["path"],row["sha256"],row["bytes"])[0]


def defs(path, expected):
    raw, ref=pin(path,expected)
    env={"__file__":str(path),"__name__":"_v922_frozen_stage"}
    exec(compile(raw,str(path),"exec",dont_inherit=True),env)
    return SimpleNamespace(**env),ref


def encode(data):
    return (json.dumps(data,ensure_ascii=True,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode("ascii")


def marker_evidence(marker, clock):
    raw=encode(marker)
    # A labelled model identity, not a claimed file-system observation.
    reference={"identity":"a"*48,"sha256":digest(raw),"bytes":len(raw)}
    observed={**reference,**clock,"eof":True,"close_returned":True}
    return raw,reference,observed


def fixture(revision, archive, router):
    expected, terminal_key, stdout_key, stderr_key, tail_key, witness_key=CASES[revision]
    raw,basis=pin(BASE/f"G2_{revision}_PARTIAL_ACCEPTANCE_V1.json",expected)
    stored=json.loads(raw)["evidence"]
    terminal_raw=checked(stored[terminal_key])
    terminal=json.loads(terminal_raw)
    summary=json.loads(checked(stored["archive_summary"]))
    tail=json.loads(checked(stored[tail_key]))
    streams={"stdout":checked(stored[stdout_key]),"stderr":checked(stored[stderr_key])}
    start,frequency,summary_closed=(int(tail[key]) for key in ("start_qpc","frequency_hz","after_archive_close_qpc"))
    if revision=="V851":
        raw_closed=int(summary["raw_clock"]["after_raw_archive_qpc"])
        policy="7c319682a647cb67eb079a725ae60945fb6662ade3308c4fe079e81a2fb7a63c"
        witness=BASE/"NO_WITNESS_FOR_PREFLIGHT_REFUSAL"
        def hold_read(_path):
            raise AssertionError("preflight refusal attempted to read witness")
    else:
        raw_closed=int(summary["raw_archive_qpc"])
        witness=Path(stored[witness_key]["path"])
        witness_raw=checked(stored[witness_key])
        policy=(json.loads(witness_raw.splitlines()[-1])["value"]["policy_digest"] if revision=="V856"
                else json.loads(streams["stdout"])["policy_sha256"])
        def hold_read(path):
            assert path == witness and path.resolve(strict=True).is_relative_to(BASE)
            return path.open("rb",buffering=0)
    routed=router.archive_original(archive,terminal,streams["stdout"],streams["stderr"],policy_sha256=policy,
            supervisor_sha256="b154a69b7d104f9c2e216106ac5ea5e26f038a39342882c87b3bf548b2c95931",
            witness_path=witness,witness_cap=524288,record_cap=98304,stderr_cap=1024,
            child_stream_caps={"stdout":16384,"stderr":8192},hold_read=hold_read,
            clock={"start_qpc":str(start),"frequency_hz":str(frequency),"after_raw_archive_qpc":str(raw_closed)})
    previous=summary["routing"] if revision=="V851" else summary["receipt"]
    assert all(previous[key]==value for key,value in routed.items())
    attempt=digest(("V922 archive projection "+revision).encode("ascii"))
    binding={"attempt":attempt,"start_qpc":start,"frequency_hz":frequency,
             "supervisor_pid":terminal["birth"]["pid"],"supervisor_created":terminal["birth"]["created"]}
    summary_raw=encode({"attempt":attempt,"terminal_sha256":digest(terminal_raw),"route":routed})
    marker={"attempt":attempt,"summary_sha256":digest(summary_raw),"start_qpc":start,"frequency_hz":frequency,
            "after_raw_archive_qpc":raw_closed,"after_summary_close_qpc":summary_closed}
    clock={"start_qpc":start,"frequency_hz":frequency,"independent_open_qpc":summary_closed+1,"independent_close_qpc":summary_closed+2}
    return basis,(binding,routed,terminal_raw,streams,summary_raw),marker,clock


def refused(action, expected):
    try:
        action()
    except ValueError as error:
        assert str(error)==expected,str(error)
        return expected
    raise AssertionError(expected)


def main():
    gate, gate_ref=defs(HERE/"same_attempt.py","a0282c4b7ff6851027fc5f4e9d483acf4103787bdb92baa8338c0f229526b5fa")
    archive, archive_ref=defs(ARCHIVE/"archive_receipt_r884.py","fa787e683fe553ef3c700ea3f06dd3b8fc097f5fa5eb60ab653b4a077b0428cf")
    router, router_ref=defs(ARCHIVE/"terminal_archive_v884.py","fca8be11653ffda12e24be9ba7c02d483640addb527dd921bfa2f83c463b749e")
    sources,cases,views={},{},{}
    for revision, expected in zip(CASES,(gate.REFUSAL,gate.PASS,gate.UNKNOWN),strict=True):
        sources[revision],args,marker,clock=fixture(revision,archive,router)
        observed=gate.assess(*args,*marker_evidence(marker,clock))
        assert observed["disposition"]==expected and observed["on_time"] and not observed["formal_acceptance"]
        cases[revision]=observed
        views[revision]=(args,marker,clock)

    args,marker,clock=views["V856"]
    replay_path=BASE/"G2_V899_R47_ROUTED_MARKER_ARCHIVE_GATE_V1/routed_archive.controls.actual.json"
    archived,sources["V899_replay_clock"]=pin(replay_path,"006778b29f7bf205ad6aceb3972ef09eaa9c4f5dcfcc9c25e2896558f3cb8b5f")
    replay=json.loads(archived)["cases"]["V856"]
    foreign={**marker,**replay["clock"]}
    foreign_clock={key:replay["inspect"][key] for key in clock}
    assert foreign["start_qpc"]!=marker["start_qpc"]
    controls={"other_archive_epoch":refused(lambda:gate.assess(*args,*marker_evidence(foreign,foreign_clock)),"R47_ARCHIVE_SHARED_EPOCH")}
    forged_args=(*args[:3], {**args[3],"stdout":views["V857"][0][3]["stdout"]}, args[4])
    controls["other_stdout"]=refused(lambda:gate.assess(*forged_args,*marker_evidence(marker,clock)),"R47_ARCHIVE_STREAM_ORIGINAL")
    other=marker_evidence(marker,clock)
    controls["other_original_marker"]=refused(lambda:gate.assess(*args,*other[:2],{**other[2],"identity":"b"*48}),"R47_ARCHIVE_MARKER_ORIGINAL")
    exactly_due=marker["start_qpc"]+120*marker["frequency_hz"]
    late=gate.assess(*args,*marker_evidence(marker,{**clock,"independent_close_qpc":exactly_due}))
    assert late["disposition"]==gate.UNKNOWN and not late["on_time"]
    controls["at_hard_cutoff"]=late["disposition"]
    report={"schema":"g2-v922-r47-same-attempt-closure-controls/1","state":"READONLY_ARCHIVE_JOIN_AND_SCOPE_CONTROLS_PASS",
            "gate":gate_ref,"archive":archive_ref,"router":router_ref,"sources":sources,"cases":cases,"controls":controls,
            "model_marker_clocks_and_identities_only":True,"historical_marker_closure_retroactively_verified":False,
            "new_role_starts":0,"formal_R47_starts":0,"formal_R7_approved":False}
    with (HERE/"same_attempt_controls.actual.json").open("xb") as out:
        raw=encode(report)
        assert out.write(raw)==len(raw)
    print(json.dumps({"state":report["state"],"cases":{name:item["disposition"] for name,item in cases.items()},"controls":controls}))


if __name__=="__main__":
    main()
