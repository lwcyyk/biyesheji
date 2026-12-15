"""Read existing T20 inputs and exercise the actual witness writer under fixed CP312."""

from hashlib import sha256
import json
import os
from pathlib import Path
import sys
from types import SimpleNamespace as Box

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RUNTIME = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1")
V758 = ROOT / "G2_V758_R47_T20_DESCRIPTOR_CUSTODY_V1"
SUPERVISOR = V758 / "run_dsat_poison28_supervisor_r758.py"
WITNESS_CAP = 131072


def need(value, issue):
    if not value:
        raise RuntimeError(issue)


def locked(path, digest, cap):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(cap + 1)
    need(len(raw) <= cap and sha256(raw).hexdigest() == digest, "V764_PIN:" + path.name)
    return raw


class FileLane:
    def __init__(self, stream, mode):
        self.stream, self.mode, self.count = stream, mode, 0

    def __getattr__(self, name):
        return getattr(self.stream, name)

    def write(self, body):
        self.count += 1
        if self.mode == "short_write" and self.count == 2:
            need(len(body) > 137, "V764_SHORT_WRITE_SETUP")
            return self.stream.write(body[:137])
        return self.stream.write(body)


def verify_physical_prefix(path, output, canonical):
    with path.open("rb", buffering=0) as stream:
        before = os.fstat(stream.fileno())
        data = stream.read(WITNESS_CAP + 1)
        after = os.fstat(stream.fileno())
    identity = lambda row: (row.st_dev, row.st_ino, row.st_size, row.st_mtime_ns, row.st_nlink)
    need(identity(before) == identity(after) and len(data) == before.st_size <= WITNESS_CAP,
         "V764_FILE_READBACK_IDENTITY")
    prefix = data[:output.confirmed]
    previous, end, stages = "0" * 64, 0, []
    for n, line in enumerate(prefix.splitlines(keepends=True), 1):
        row = json.loads(line)
        digest = row.pop("sha256")
        need(row["seq"] == n and row["previous_sha256"] == previous and
             sha256(canonical(row)).hexdigest() == digest and canonical({**row, "sha256": digest}) + b"\n" == line,
             "V764_CONFIRMED_PREFIX_CHAIN")
        previous, end = digest, end + len(line)
        stages.append(row["stage"])
    need(previous == output.head and end == output.confirmed and len(stages) == output.sequence,
         "V764_CONFIRMED_PREFIX_MARKER")
    tail = data[end:]
    structural_tail = False
    if tail.endswith(b"\n"):
        row = json.loads(tail)
        digest = row.pop("sha256")
        structural_tail = row["seq"] == output.sequence + 1 and row["previous_sha256"] == output.head and (
            sha256(canonical(row)).hexdigest() == digest and canonical({**row, "sha256": digest}) + b"\n" == tail)
    return {"path":str(path), "file_index":str(before.st_ino), "bytes":len(data), "sha256":sha256(data).hexdigest(),
            "read_requested":WITNESS_CAP+1, "published_prefix_stages":stages, "published_prefix_bytes":end,
            "tail_readback_bytes":len(tail), "tail_structurally_valid_next_event":structural_tail}


def output_control(summary, mode, load_supervisor):
    module = load_supervisor(SUPERVISOR)
    output_type, canonical = module["OutputController"], module["canonical"]
    io = module["ExplicitIO"]()
    deadline = Box(admit=lambda *args, **kwargs: None)
    policy = {"_explicit_io":io, "evidence":{"witness_bytes":WITNESS_CAP, "max_record_bytes":8192,
                                            "failure_reserve_bytes":16384}}
    output = output_type(None, deadline, policy)
    path = HERE / (mode + ".witness.jsonl")
    count_fsync = 0

    def sync(fd):
        nonlocal count_fsync
        count_fsync += 1
        if mode == "fsync_refused" and count_fsync == 2:
            raise OSError("V764_FIXTURE_FSYNC_REFUSED")
        os.fsync(fd)

    # The real writer and close code run unchanged. Only the selected fsync result is injected.
    output_type.append.__globals__["os"] = Box(fsync=sync)
    lane = FileLane(path.open("xb", buffering=0), mode)
    output.stream = lane
    issue = final_issue = None
    before_final = after_final = None
    try:
        output.append("ADMITTED", {"PRE_QPC_COST":{"scope":"ordinary fixture"}})
        try:
            output.append("T20_PHASE_READBACK", summary)
        except (module["AdmissionError"], OSError) as error:
            issue = str(error)
        before_final = output.charged
        writes_before = lane.count
        try:
            output.append("FINAL_RECEIPT", {"scope":"ordinary writer fixture", "t20_status":issue or "PASS"},
                          final=True)
        except module["AdmissionError"] as error:
            final_issue = str(error)
        after_final = output.charged
    finally:
        output.close_file()
        need(lane.closed and output.file_close_attempted and not output.close_errors, "V764_OUTPUT_CLOSE")
    physical = verify_physical_prefix(path, output, canonical)
    meter = io.snapshot()
    row = meter["callsites"]["QPC_SCOPED_COST/witness.write"]
    need(row["write_accepted"] == physical["bytes"] and row["write_requested"] == after_final,
         "V764_ACTUAL_BYTES_ACCOUNT")
    if mode == "normal":
        need(issue is None and final_issue is None and not output.poisoned and
             physical["published_prefix_stages"] == ["ADMITTED","T20_PHASE_READBACK","FINAL_RECEIPT"] and
             physical["tail_readback_bytes"] == 0 and lane.count == 3 and count_fsync == 3,
             "V764_NORMAL_PERSISTED")
    else:
        expected = "WITNESS_SHORT_WRITE" if mode == "short_write" else "V764_FIXTURE_FSYNC_REFUSED"
        need(issue == expected and final_issue == "WITNESS_UNAVAILABLE" and output.poisoned and
             lane.count == writes_before == 2 and before_final == after_final and
             physical["published_prefix_stages"] == ["ADMITTED"] and
             io.uncertain_serialized == after_final - output.confirmed,
             "V764_POISONED_WITNESS_ACCOUNT")
        if mode == "short_write":
            need(physical["tail_readback_bytes"] == 137 and not physical["tail_structurally_valid_next_event"] and
                 count_fsync == 1, "V764_PARTIAL_EFFECT")
        else:
            need(physical["tail_readback_bytes"] == io.uncertain_serialized and
                 physical["tail_structurally_valid_next_event"] and count_fsync == 2, "V764_FULL_UNCONFIRMED_EFFECT")
    return {"mode":mode, "fault":issue, "final_refusal":final_issue,
            "whole_witness_cap":WITNESS_CAP, "failure_reserve":policy["evidence"]["failure_reserve_bytes"],
            "before_final_charged":before_final, "after_final_charged":after_final,
            "writes_for_final":lane.count-writes_before, "fsync_enters_including_injected":count_fsync,
            "uncertain_request_bytes":io.uncertain_serialized, "physical_readback":physical,
            "close_returned":lane.closed, "explicit_writer":row}


def main():
    need(Path(sys.executable)==RUNTIME/"python.exe" and sys.version_info[:2]==(3,12)
         and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode
         and tuple(map(Path,sys.path))==(RUNTIME/'DLLs',RUNTIME/'Lib',RUNTIME),
         "V764_EXACT_CP312")
    need(sys.stdin.buffer.read(1)==b"X" and sys.stdin.buffer.read(1)==b"", "V764_ORIGINAL_START_BARRIER")
    result = HERE / "cp312_output_failure.actual.json"
    need(not result.exists(), "V764_ALREADY_EXECUTED")
    supervisor_raw = locked(SUPERVISOR, "c2a1d5c4388988dfcf98638d2c3e19bc13d6527868f215db2b1338acfe40d590", 98469)

    def load_supervisor(path):
        need(Path(path) == SUPERVISOR, "V764_FIXED_DEFINITION_PATH")
        module = {"__name__":"_v764_current_supervisor_definitions", "__file__":str(SUPERVISOR)}
        exec(compile(supervisor_raw, str(SUPERVISOR), "exec", dont_inherit=True), module)
        return module

    fixture = V758 / "check_t20_descriptor_custody.py"
    check = locked(fixture, "993ca083dafd37612a75d6e172e69f3649cd77dd4fac82b9486e05a4f9472a5a", 11635)
    import_line = b"import runpy"
    need(check.count(import_line) == 1, "V764_OLD_HELPER_IMPORT_SITE")
    # Supply only the fixed definitions loader used by the existing exercise function.
    inherited = {"__name__":"_v764_checked_v758_fixture", "__file__":str(fixture),
                 "runpy":Box(run_path=load_supervisor)}
    exec(compile(check.replace(import_line,b"# source-only fixture loader",1),
                 str(fixture),"exec",dont_inherit=True), inherited)
    directory = ROOT / "G2_V446_R47_CHECKPOINT_PREDEBIT_GUARD_V1/phase_files/run"
    normal = inherited["exercise"]("normal", directory)
    close = inherited["exercise"]("last_close_before_effect", directory)
    need(normal["reader_calls"] == close["reader_calls"] == 297 and
         normal["read_requested_bytes"] == close["read_requested_bytes"] == 72757,
         "V764_CP312_T20_CALL_SHAPE")
    controls = [output_control(normal["normal_summary"], mode, load_supervisor)
                for mode in ("normal", "short_write", "fsync_refused")]
    data = {"state":"PASS_PINNED_CP312_T20_AND_R7_FAILURE_CONTROLS","runtime_version":sys.version.split()[0],
            "runtime_paths":sys.path,"fixed_bytes_loader":True,"ordinary_full_t20":normal,"ordinary_t20_close_refusal":close,
            "r7_controls":controls,"formal_28_54_starts":0,"formal_native_starts":0,"protected_writes":0,
            "scope":"Actual fixture files and CP312 CRT. First-failure syscall refusal and full supervisor roles are modeled."}
    with result.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(data,out,indent=2)
        out.write("\n")
    print(data["state"])


if __name__ == "__main__":
    main()
