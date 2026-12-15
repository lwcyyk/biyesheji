"""Exercise one retained short-write suffix after the protected R845 fixed model."""

from contextlib import contextmanager
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREVIOUS = Path('D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V1067_R47_R997_ORDINARY_NORMAL_AND_SHORT_WRITE_PAIR_V1\\normal\\check_current_model.py')
PREVIOUS_PIN = (13251, '84d912a4b10c1316721201294f14c65a8867297af3aab70cf7ed06d9178a4405')
SOURCE = HERE / "selected_sources.json"
POLICY = sha256(b"V1067 ordinary R997 fixed model first final short write").hexdigest()
WITNESS = HERE / "supervisor_writes" / "SUPERVISOR_WITNESS.jsonl"
SHORT_BYTES = 512


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def setup():
    with PREVIOUS.open("rb", buffering=0) as stream:
        old = stream.read(PREVIOUS_PIN[0] + 1)
    need(len(old) == PREVIOUS_PIN[0] and sha256(old).hexdigest() == PREVIOUS_PIN[1], "V857_PRIOR_PIN")
    original = {"__name__": "_v857_fixture_definitions", "__file__": str(PREVIOUS)}
    exec(compile(old, str(PREVIOUS), "exec"), original)
    original.update(HERE=HERE, __file__=str(Path(__file__).resolve()), SOURCE=SOURCE,
                    MODEL=HERE / "scoped_model.py", OUT=WITNESS.parent, T20=HERE / "phase_files" / "run", POLICY=POLICY)
    original["PINS"]["selected"] = (56474, '017bc0c9cb20e04bae7a899dd140b2ecc89b868ca245392ac677002911473d6e')
    inputs = json.loads(original["pinned"](SOURCE, "selected"))
    need(inputs["ordinary_only"] is True and inputs["model"]["path"] == str(original["MODEL"]), "V857_MODEL_SCOPE")
    model_path = ROOT / "G2_V834_R47_DETACHED_CONSOLE_JOB_CONTROL_V1" / "check_detached_job.py"
    model = original["defs"](model_path, original["pinned"](model_path, "V834"))
    guard_path = ROOT / "G2_V855_R47_NONINTRUSIVE_TOKEN_IMAGE_OBSERVATION_V1" / "guard_without_shell.py"
    guard = original["defs"](guard_path, original["pinned"](guard_path, "V855"))
    tools = model["collector"]()
    guard["check_ordinary_primary"](tools["RUNTIME"])
    _, kit = tools["definitions"]("process")
    return original, inputs, model, tools, kit


def instrument_writer(writer, trace):
    append = writer["OutputController"].append

    class LastWrite:
        def __init__(self, stream):
            self.stream = stream

        def __getattr__(self, name):
            return getattr(self.stream, name)

        def write(self, data):
            need("requested" not in trace and len(data) > SHORT_BYTES, "V857_SHORT_WRITE_SCOPE")
            part = memoryview(data)[:SHORT_BYTES]
            trace.update(requested=len(data), intended_prefix=SHORT_BYTES, prefix_sha256=sha256(part).hexdigest())
            accepted = self.stream.write(part)
            trace["accepted"] = accepted
            return accepted

    def append_with_one_short_write(control, stage, value, final=False, raw_frame=None):
        if stage != "FINAL_RECEIPT" or not final:
            return append(control, stage, value, final, raw_frame)
        need("control" not in trace and control.stream is not None, "V857_DUPLICATE_FINAL_SCOPE")
        stream = control.stream
        trace.update(control=control, confirmed=control.confirmed, final_pid=value["child_pid"],
                     final_created=value["child_creation_time"], model_exit=value["child_exit_code"])
        control.stream = LastWrite(stream)
        try:
            return append(control, stage, value, final, raw_frame)
        finally:
            control.stream = stream

    writer["OutputController"].append = append_with_one_short_write


def supervisor(original, inputs, model, tools, kit):
    trace = {}
    defs = original["defs"]
    selected = inputs["detached_candidate"]

    def bind(path, raw):
        module = defs(path, raw)
        if Path(path) == Path(selected["path"]):
            need(sha256(raw).hexdigest() == selected["sha256"], "V857_PROTECTED_WRITER_PIN")
            instrument_writer(module, trace)
        return module

    original["defs"] = bind
    code = original["supervisor_roster"](model, kit, inputs, int(sys.argv[2]), int(sys.argv[3]))
    control = trace.pop("control", None)
    if control is not None:
        trace.update(charged=control.charged, uncertain=control.io.uncertain_serialized,
                     poisoned=control.poisoned, witness_close_returned=control.file_close_returned,
                     writer_io=control.io.snapshot())
    tools["document"](HERE / "short_write.actual.json", {"trace": trace, "supervisor_exit": code, "formal_starts": 0})
    return code


def observed_prefix(original, joined, frame, source, trace):
    confirmed = joined["confirmed_prefix_bytes"]
    accepted = trace["accepted"]
    requested = trace["requested"]
    need(confirmed == trace["confirmed"] and len(source) == confirmed + accepted
         and accepted == SHORT_BYTES < requested and sha256(source[confirmed:]).hexdigest() == trace["prefix_sha256"],
         "V857_SAME_RETAINED_SHORT_BYTES")
    need(joined["disposition"] == "UNKNOWN_NO_RETRY" and joined["witness_close_returned"]
         and joined["charged_bytes"] == trace["charged"] == confirmed + requested
         and joined["uncertain_requested_bytes"] == trace["uncertain"] == requested
         and joined["retained_unconfirmed_suffix_bytes"] == accepted
         and joined["charged_bytes_absent_from_file"] == requested - accepted
         and trace["poisoned"] and trace["witness_close_returned"], "V857_UNCONFIRMED_SUFFIX")
    need(not frame["final_witness_committed"] and frame["child_terminal"] and trace["model_exit"] == 0
         and all(frame["child_stdio_eof"].values()) and frame["child_pid"] == trace["final_pid"]
         and frame["child_created"] == str(trace["final_created"]), "V857_CHILD_ORIGINAL")
    rows = [json.loads(line) for line in source[:confirmed].splitlines()]
    need(rows[-1]["stage"] == "T20_PHASE_READBACK" and all(row["stage"] != "FINAL_RECEIPT" for row in rows),
         "V857_NO_FINAL_COMMIT")
    stages = {row["stage"]: row["value"] for row in rows}
    return original["check_model"]({
        "child_suspended": stages["CHILD_SUSPENDED"], "child_terminal_and_job": stages["RESOURCE_AFTER_EXIT"],
        "T20": stages["T20_PHASE_READBACK"], "child_original": {"pid": trace["final_pid"], "created": trace["final_created"]},
        "all_continuous_job_samples": [{"stage": row["stage"], "aggregate": row["value"]["JOB_AGGREGATE_IO"]}
                                      for row in rows if "JOB_AGGREGATE_IO" in row["value"]]})


def parent(original, inputs, model, tools, kit, digest):
    capture = {}
    native_hold = kit["hold_read"]

    class WitnessTap:
        def __init__(self, file):
            self.file = file

        def fileno(self):
            return self.file.fileno()

        def read(self, size):
            raw = self.file.read(size)
            if raw:
                need("witness" not in capture, "V857_SECOND_WITNESS_BODY_READ")
                capture["witness"] = raw
            return raw

    @contextmanager
    def hold(path):
        with native_hold(path) as file:
            yield WitnessTap(file) if Path(path) == WITNESS else file

    kit["hold_read"] = hold
    collector_path = ROOT / "G2_V842_R47_LOCAL_ARCHIVE_PATH_CORRECTION_V1" / "check_committed_close.py"
    collector = original["defs"](collector_path, original["pinned"](collector_path, "V842"))
    prior = collector["load_previous"]()
    collector["HERE"] = HERE
    routing_path = ROOT / "G2_V850_R47_OUTER_TERMINAL_ARCHIVE_ROUTING_V1" / "terminal_archive.py"
    routing = original["defs"](routing_path, original["pinned"](routing_path, "V850"))
    need(original["observe"](model, collector, prior, tools, kit, routing, inputs, digest) == 1,
         "V857_EXPECTED_SUPERVISOR_FAILURE")
    tail = json.loads((HERE / "archive.tail.actual.json").read_bytes())
    summary = json.loads(Path(tail["archive_summary"]["path"]).read_bytes())
    terminal = json.loads(Path(summary["terminal"]["path"]).read_bytes())
    frame = json.loads((HERE / "fixture.stdout.raw").read_bytes())
    short = json.loads((HERE / "short_write.actual.json").read_bytes())
    need(tail["state"] == "UNKNOWN_NO_RETRY" and short["supervisor_exit"] == terminal["exit_code"] == 1
         and terminal["original_close_returned"] and terminal["stdout_EOF"] and terminal["stderr_EOF"]
         and "witness" in capture, "V857_ORIGINAL_AND_ARCHIVE")
    verified_model = observed_prefix(original, summary["receipt"], frame, capture["witness"], short["trace"])
    elapsed = (int(tail["after_archive_close_qpc"]) - int(tail["start_qpc"])) / tail["frequency_hz"]
    state = "PASS_R47_FIXED_MODEL_FINAL_SHORT_WRITE_CUSTODY" if elapsed < original["WINDOW"] else "UNKNOWN_NO_RETRY"
    tools["document"](HERE / "short_write.joined.actual.json", {
        "state": state, "archived_disposition": "UNKNOWN_NO_RETRY", "model": verified_model,
        "archive_summary": tail["archive_summary"], "elapsed_through_archive_close_seconds": elapsed,
        "ordinary_supervisor_starts": 1, "ordinary_model_starts": 1, "ordinary_remaining": 0,
        "formal_starts": 0, "automatic_retries": 0})
    print(state)
    return int(state == "UNKNOWN_NO_RETRY")


if __name__ == "__main__":
    scope, inputs, model, tools, kit = setup()
    if len(sys.argv) == 4 and sys.argv[1] == "--supervisor":
        raise SystemExit(supervisor(scope, inputs, model, tools, kit))
    need(len(sys.argv) == 3 and sys.argv[1] == "--one-ordinary-fixture", "V857_ARGUMENTS")
    raise SystemExit(parent(scope, inputs, model, tools, kit, sys.argv[2]))
