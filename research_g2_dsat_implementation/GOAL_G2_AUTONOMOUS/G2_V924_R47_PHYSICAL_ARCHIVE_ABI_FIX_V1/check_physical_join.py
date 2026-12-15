"""Join fresh physical archive fixtures without crediting historical clocks."""

from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V922 = BASE / "G2_V922_R47_SAME_ATTEMPT_ARCHIVE_CLOSURE_V1"
V920 = BASE / "G2_V920_R47_OUTER_ARCHIVE_RETENTION_GATE_V1"
ARCHIVE = BASE / "G2_V884_R47_FAILURE_RECORD_CAP_BEFORE_ALLOCATION_V1"
REPLAYS = HERE / "fixture"


def definitions(path, expected=None):
    raw = path.read_bytes()
    checksum = sha256(raw).hexdigest()
    assert expected is None or expected == checksum, path
    scope = {"__file__":str(path),"__name__":"_v923_pinned_archive_component"}
    exec(compile(raw,str(path),"exec",dont_inherit=True),scope)
    return SimpleNamespace(**scope), {"path":str(path),"bytes":len(raw),"sha256":checksum}


def encode(value):
    return (json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode("ascii")


def make_writer(retention, physical):
    class OriginalWriter(retention.Retention):
        def __init__(self, directory):
            super().__init__(directory,637952)
            self.original_ids = {}

        def _open(self, path):
            stream = super()._open(path)
            try:
                self.original_ids[path.name] = physical.file_id(stream)
                return stream
            except BaseException:
                stream.close()
                raise

        def reference(self):
            return {name:{"identity":self.original_ids[name],"bytes":row["requested_bytes"],"sha256":row["sha256"]}
                    for name,row in self.entries.items()}

    return OriginalWriter


def create_case(revision, data, writer_type, physical, gate):
    binding, routed, terminal, streams, _ = data
    directory = REPLAYS / revision
    directory.mkdir()
    writer = writer_type(directory)
    binding = {**binding,"attempt":sha256(("V924 archive fixture "+revision).encode("ascii")).hexdigest(),
               "start_qpc":physical.counter(),"frequency_hz":physical.query_counter("QueryPerformanceFrequency")}
    writer.write("fixture.terminal.actual.json",terminal)
    for lane in ("stdout","stderr"):
        writer.write(f"fixture.{lane}.raw",streams[lane])
    raw_closed = physical.counter()
    summary = encode({"attempt":binding["attempt"],"terminal_sha256":sha256(terminal).hexdigest(),"route":routed})
    writer.write("archive.summary.actual.json",summary)
    summary_closed = physical.counter()
    marker = {"attempt":binding["attempt"],"start_qpc":binding["start_qpc"],"frequency_hz":binding["frequency_hz"],
              "after_raw_archive_qpc":raw_closed,"after_summary_close_qpc":summary_closed,
              "summary_sha256":sha256(summary).hexdigest()}
    writer.write(physical.MARKER,encode(marker))
    references = writer.reference()
    observed = physical.assess_files(directory,binding,routed,references,gate.assess)
    assert observed["verdict"]["formal_acceptance"] is False and observed["verdict"]["on_time"] is True
    assert observed["all_reader_handles_closed"] and observed["requested_body_and_eof_bytes"] == writer.charged_bytes+5
    return directory,binding,routed,references,observed


def refuse_clone(clean, writer_type, physical, gate):
    original,binding,routed,expected,_ = clean
    directory = REPLAYS / "same-bytes-other-object"
    directory.mkdir()
    copied = writer_type(directory)
    for name in physical.SLOTS:
        copied.write(name,(original/name).read_bytes())
    references = copied.reference()
    marker = physical.MARKER
    assert references[marker]["identity"] != expected[marker]["identity"]
    assert references[marker]["bytes"] == expected[marker]["bytes"]
    assert references[marker]["sha256"] == expected[marker]["sha256"]
    try:
        physical.assess_files(directory,binding,routed,{**references,marker:expected[marker]},gate.assess)
    except ValueError as error:
        assert str(error) == "R47_ARCHIVE_PHYSICAL_FILE_ID"
        return {"state":str(error),"same_bytes_and_digest":True,"different_file_id":True}
    raise AssertionError("same bytes on a different file object were accepted")


def main():
    physical, reader_ref = definitions(HERE/"archive_files.py")
    gate, gate_ref = definitions(V922/"same_attempt.py","a0282c4b7ff6851027fc5f4e9d483acf4103787bdb92baa8338c0f229526b5fa")
    fixtures, fixture_ref = definitions(V922/"check_same_attempt.py","c852740bb78202ba47ba4d3466d775de5461afa8d224c6c10ed26972baa95f44")
    retention, retention_ref = definitions(V920/"retention.py","0cc0bb9604271f4e44487dcd8312cdb8301b123e07af02664acdae1d768a6d75")
    archive, archive_ref = definitions(ARCHIVE/"archive_receipt_r884.py","fa787e683fe553ef3c700ea3f06dd3b8fc097f5fa5eb60ab653b4a077b0428cf")
    router, router_ref = definitions(ARCHIVE/"terminal_archive_v884.py","fca8be11653ffda12e24be9ba7c02d483640addb527dd921bfa2f83c463b749e")
    assert all(retention.CAPS[name] == width for name,width in physical.SLOTS.items())
    REPLAYS.mkdir()
    writer = make_writer(retention,physical)
    results, bases = {}, {}
    for revision, expected in (("V856",gate.PASS),("V857",gate.UNKNOWN)):
        basis,data,_,_ = fixtures.fixture(revision,archive,router)
        observed = create_case(revision,data,writer,physical,gate)
        assert observed[-1]["verdict"]["disposition"] == expected
        results[revision] = observed
        bases[revision] = basis
    negative = refuse_clone(results["V856"],writer,physical,gate)
    report = {"schema":"g2-v924-r47-physical-archive-join-controls/1","state":"FRESH_PHYSICAL_ARCHIVE_AND_WRONG_ORIGINAL_CONTROL_PASS",
              "refs":{"reader":reader_ref,"gate":gate_ref,"fixture":fixture_ref,"retention":retention_ref,
                      "archive":archive_ref,"router":router_ref,"historical_input":bases},
              "cases":{name:value[-1] for name,value in results.items()},"negative":negative,
              "fresh_fixture_clock_only":True,"historical_marker_close_retroactively_verified":False,
              "formal_R47_starts":0,"new_role_starts":0,"protected_writes":0,"formal_outer_qualified":False}
    with (HERE/"physical_archive_controls.actual.json").open("xb") as out:
        raw = encode(report)
        assert out.write(raw) == len(raw)
    print(json.dumps({"state":report["state"],"case_dispositions":{name:case["verdict"]["disposition"] for name,case in report["cases"].items()},
                      "negative":negative}))


if __name__ == "__main__":
    main()
