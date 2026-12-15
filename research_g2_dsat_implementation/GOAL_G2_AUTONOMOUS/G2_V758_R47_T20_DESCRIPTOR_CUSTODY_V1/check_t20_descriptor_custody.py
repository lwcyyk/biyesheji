"""Test the T20 readback and receipt with real fixture files and modeled supervisor roles."""

from hashlib import sha256
import json
import os
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace as Box
import weakref

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BASELINE = ROOT / "G2_V702_R47_T20_TERMINAL_ADMISSION_V1/run_dsat_poison28_supervisor_r702.py"
CANDIDATE = HERE / "run_dsat_poison28_supervisor_r758.py"
LIMITS = {"calls": 330, "read_requested_bytes": 131081}
CLOSE_SITE = "QPC_SCOPED_COST/t20.file.close"
READ_SITE = "QPC_SCOPED_COST/t20.file.body"


class FixtureOS:
    def __init__(self, mode):
        self.mode = mode
        self.close_calls = 0
        self.failed_fd = None

    def __getattr__(self, name):
        return getattr(os, name)

    def read(self, fd, count):
        if self.mode == "read_and_close_fail":
            raise OSError("FIXTURE_READ_FAILURE")
        return os.read(fd, count)

    def close(self, fd):
        self.close_calls += 1
        if self.mode == "read_and_close_fail" or (self.close_calls == 9 and self.mode.startswith("last_close_")):
            self.failed_fd = fd
            if self.mode == "last_close_after_effect":
                os.close(fd)
            raise OSError("FIXTURE_CLOSE_RESULT_REFUSED")
        os.close(fd)


def compare_r702(base, directory):
    class Refusal(base["ExplicitIO"]):
        def call(self, site, operation, action, *args, **kwargs):
            if operation == "close":
                def refused(*unused):
                    raise OSError("FIXTURE_CLOSE_RESULT_REFUSED")
                return super().call(site, operation, refused, *args, **kwargs)
            result = super().call(site, operation, action, *args, **kwargs)
            if operation == "open":
                self.weak = weakref.ref(result)
                self.fd = result.fileno()
            return result

    io = Refusal()
    io.phase = "QPC_SCOPED_COST"
    meter = base["T20ReadbackBudget"](io, lambda: None, LIMITS)
    try:
        base["t20_readback_file"](directory / "STATE_WITNESS.json", 131072, meter)
    except OSError as error:
        assert str(error) == "FIXTURE_CLOSE_RESULT_REFUSED"
    else:
        raise AssertionError("Baseline failed-close control should stop")
    assert meter.live and io.weak() is None
    try:
        os.fstat(io.fd)
    except OSError as error:
        assert error.errno == 9
    else:
        raise AssertionError("Baseline still owns the old descriptor")
    normal_io = base["ExplicitIO"]()
    normal_meter = base["T20ReadbackBudget"](normal_io, lambda: None, LIMITS)
    normal = base["read_t20_terminal_evidence"](directory, normal_meter)
    return normal, {"meter_live": meter.live, "original_object_lost": io.weak() is None,
                    "descriptor_unavailable_after_scope": True, "close_row": io.rows[CLOSE_SITE]}


def exercise(mode, directory):
    candidate = runpy.run_path(str(CANDIDATE))
    scope = candidate["supervise"].__globals__
    fixture_os = FixtureOS(mode)
    events, meters = {}, []
    io = candidate["ExplicitIO"]()
    io.phase = "QPC_SCOPED_COST"
    observed = {"memory": {"PeakWorkingSetSize": 1}}
    sample = {"CHILD_PROCESS_IO": observed, "SUPERVISOR_PROCESS_IO": observed, "JOB_AGGREGATE_IO": {}}
    api = Box(counts={}, max_calls=4096, check=lambda *args: None)
    deadline = Box(start=0, frequency=1, now=lambda **kw: 1, admit=lambda: None, elapsed=lambda **kw: 0)
    job = Box(handle=1, created=True, termination_requested=False, closed_confirmed=False,
              close_attempted=False, create=lambda *args: None, accounting=lambda: {})
    job.close = lambda: setattr(job, "closed_confirmed", True)
    child = Box(process=1, thread=2, pid=101, creation_time="fixture", exited=True, member=True,
                exit_code=0, fallback_termination_requested=False, creation_attempted=False,
                close_attempted=set(), cleanup_errors=[], create=lambda *args: None, resume=lambda: None)
    def close_child():
        child.process = child.thread = None
    child.close = close_child
    output = Box(open=lambda: None, io=io, append=lambda stage, value, **kw: events.update({stage: value}),
                 drain_terminal_once=lambda *args: None, close_pipes=lambda: None, stream=Box(closed=False),
                 charged=0, confirmed=0, raw_counts={}, eof={"stdout": True, "stderr": True},
                 handles={}, poisoned=False, close_errors=[], close_attempted=set(), file_close_attempted=False,
                 sequence=0, pre_qpc_ref="fixture", prefix_snapshot=lambda: {},
                 witness_prefix={"sequence": 0, "bytes": 0, "sha256": "0" * 64})
    output.close_file = lambda: setattr(output.stream, "closed", True)
    observer = Box(parent=1, parent_pid=102, parent_creation="fixture", first=sample, last=sample,
                   last_good_memory={}, sample=lambda *args, **kw: sample)

    class ObservedBudget(candidate["T20ReadbackBudget"]):
        def __init__(self, *args):
            super().__init__(*args)
            meters.append(self)

    scope.update(os=fixture_os, WindowsApi=lambda *args: api, DeadlineController=lambda *args: deadline,
                 JobController=lambda *args: job, OutputController=lambda *args: output,
                 ChildProcessController=lambda *args: child, ResourceObserver=lambda *args: observer,
                 T20ReadbackBudget=ObservedBudget)
    policy = {"observer": {"max_api_calls": 4096}, "_windows_build": sys.getwindowsversion().build,
              "_source_lock_sha256": "1" * 64, "_policy_sha256": "2" * 64, "_validated_reads": 0,
              "_pre_qpc_cost": {}, "_source_read_records": [], "job": {}, "child_argv": [],
              "_explicit_io": io, "_t20_driver_output_root": str(directory), "t20_parent_readback_limits": LIMITS}
    try:
        status = candidate["supervise"](policy)
        meter, = meters
        final = events["FINAL_RECEIPT"]
        custody = final["owned_handle_cleanup"]["t20_reader"]
        assert custody == meter.custody()
        close_count = io.rows[CLOSE_SITE]
        summary = events.get("T20_PHASE_READBACK")
        if mode == "normal":
            assert status == 0 and summary and final["primary_error"] is None
            assert custody == {"close_returns": 9, "pending": None}
            assert fixture_os.close_calls == close_count["attempts"] == close_count["successes"] == 9
            assert final["owned_api_cleanup_status"] == "CLEANUP_CONFIRMED"
            descriptor_at_fixture_observation = None
        else:
            pending = custody["pending"]
            assert status == 1 and summary is None and pending["close_issued"]
            assert meter.fd == fixture_os.failed_fd and final["owned_api_cleanup_status"] == "CLEANUP_UNCONFIRMED"
            assert close_count["failures"] == 1 and close_count["unknown_read_returns"] == 0
            assert fixture_os.close_calls == close_count["attempts"] == custody["close_returns"] + 1
            expected_leaf = "STATE_WITNESS.json" if mode == "read_and_close_fail" else "T20_V02_CLEANUP.json"
            assert pending["leaf"] == expected_leaf
            expected_id = (directory / expected_leaf).stat()
            assert pending["identity"] == {"device": str(expected_id.st_dev), "file_index": str(expected_id.st_ino)}
            expected_primary = "FIXTURE_READ_FAILURE" if mode == "read_and_close_fail" else "FIXTURE_CLOSE_RESULT_REFUSED"
            assert final["primary_error"]["message"] == expected_primary
            try:
                info = os.fstat(fixture_os.failed_fd)
            except OSError as error:
                assert error.errno == 9
                descriptor_at_fixture_observation = "UNAVAILABLE"
            else:
                assert info.st_ino == expected_id.st_ino and info.st_dev == expected_id.st_dev
                descriptor_at_fixture_observation = "SAME_OBJECT_OPEN"
            assert (descriptor_at_fixture_observation == "UNAVAILABLE") == (mode == "last_close_after_effect")
        return {"mode": mode, "supervise_model_exit": status, "primary": final["primary_error"],
                "reader_custody": custody, "owned_api_cleanup_status": final["owned_api_cleanup_status"],
                "close_meter": close_count, "read_meter": io.rows[READ_SITE],
                "candidate_close_entries": fixture_os.close_calls, "reader_calls": meter.calls,
                "read_requested_bytes": meter.requested, "normal_summary": summary,
                "descriptor_at_fixture_observation": descriptor_at_fixture_observation}
    finally:
        # The oracle knows whether its refusal occurred before closing the fixture fd.
        # It disposes only that test fd after the candidate returned and was observed.
        if fixture_os.failed_fd is not None and mode != "last_close_after_effect":
            os.close(fixture_os.failed_fd)


def main():
    old = BASELINE.read_bytes()
    assert sha256(old).hexdigest() == "0139646f9aad7de97bfb311f092311437cfd27e6ac0945ad1414c799d34e1fb4"
    proof = json.loads((ROOT / "G2_V719_R47_R702_REBOOT_CONSOLE_HANDOFF_V1/independent_readback.actual.json").read_bytes())
    assert Path(proof["target"]["path"]).read_bytes() == old
    v446 = json.loads((ROOT / "G2_V446_R47_CHECKPOINT_PREDEBIT_GUARD_V1/fixture.actual.json").read_bytes())
    witness = Path(v446["full_witness"]["path"])
    assert sha256(witness.read_bytes()).hexdigest() == v446["full_witness"]["sha256"]
    base = runpy.run_path(str(BASELINE))
    baseline, counterexample = compare_r702(base, witness.parent)
    modes = ("normal", "last_close_before_effect", "last_close_after_effect", "read_and_close_fail")
    controls = [exercise(mode, witness.parent) for mode in modes]
    normal = controls[0]
    assert normal["normal_summary"] == baseline
    assert all(row["reader_calls"] == normal["reader_calls"] for row in controls[1:3])
    assert all(row["read_requested_bytes"] == normal["read_requested_bytes"] for row in controls[1:3])
    assert controls[3]["read_meter"]["unknown_read_returns"] == 1
    longest = max(baseline["files"], key=len)
    assert len(longest) >= len(witness.name)
    old_fields = {"owned_api_cleanup_status": "CLEANUP_CONFIRMED", "owned_handle_cleanup": {"job_closed": True}}
    worst_pending = {"close_returns": 8, "pending": {"leaf": longest, "close_issued": False,
                      "identity": {"device": str((1 << 64) - 1), "file_index": str((1 << 128) - 1)}}}
    new_fields = {"owned_api_cleanup_status": "CLEANUP_UNCONFIRMED",
                  "owned_handle_cleanup": {"job_closed": True, "t20_reader": worst_pending}}
    delta = len(base["canonical"](new_fields)) - len(base["canonical"](old_fields))
    result = {"state": "PASS_T20_DESCRIPTOR_CUSTODY_AND_FINAL_RECEIPT_CONTROLS",
              "baseline_close_refusal": counterexample, "controls": controls,
              "normal_delta": {"explicit_calls": 0, "read_requested_bytes": 0},
              "final_receipt_schema_delta_upper": delta,
              "scope": "Real Windows CRT open, read and successful closes on existing inert fixture files. "
                       "Close errors and supervisor, Job, deadline and final persistence paths are modeled.",
              "formal_28_54_starts": 0, "formal_native_starts": 0, "protected_writes": 0, "credential_reads": 0}
    with (HERE / "descriptor_custody.controls.actual.json").open("x", encoding="utf-8", newline="\n") as out:
        json.dump(result, out, indent=2)
        out.write("\n")
    print(result["state"])


if __name__ == "__main__":
    main()
