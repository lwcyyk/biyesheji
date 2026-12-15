"""Control the partial wait boundary and verify custody on a real local pending read."""

import ast
from hashlib import sha256
import json
from multiprocessing.connection import Pipe
from pathlib import Path
import time
from types import SimpleNamespace
import _winapi as win


HERE = Path(__file__).resolve().parent
BASE = HERE.parent


class Calls:
    def __init__(self, maximum):
        self.maximum = maximum
        self.charged = []

    def reserve(self, name):
        if len(self.charged) == self.maximum:
            return False
        self.charged.append(name)
        return True


def loads(path, checksum=None):
    raw = path.read_bytes()
    token = sha256(raw).hexdigest()
    assert checksum is None or token == checksum, path
    return raw, {"path": str(path), "bytes": len(raw), "sha256": token}


def old_wait():
    path = BASE / "G2_V931_R47_PENDING_READ_CUSTODY_V1/check_pending_read.py"
    raw, source = loads(path, "fea2a794d0c7bd31d13592a65678a5267009598864d8d1ec56ce0cb63ebfc7fb")
    function, = (node for node in ast.parse(raw).body
                 if isinstance(node, ast.FunctionDef) and node.name == "wait_at_deadline")
    context = {"win": SimpleNamespace(WaitForSingleObject=lambda _h, ms: fake_timeout(ms),
                   WAIT_OBJECT_0=0, WAIT_TIMEOUT=258)}
    exec(compile(ast.Module(body=[function], type_ignores=[]), str(path), "exec"), context)
    return context["wait_at_deadline"], source


def fake_timeout(milliseconds):
    assert milliseconds == 0
    return 258


def synthetic(candidate):
    reference_wait, prior = old_wait()
    hz, due = 10_000_000, 9990
    old_ticks = iter(range(due + 1))
    old = reference_wait(1, SimpleNamespace(counter=lambda: next(old_ticks)), due, hz)
    new_ticks = iter(range(due + 1))
    use = Calls(8)
    bounded = candidate(1, counter=lambda: next(new_ticks), wait=lambda _h, ms: fake_timeout(ms),
                        reserve=use.reserve, due_qpc=due, frequency_hz=hz)
    assert old["wait_calls"] == 4995
    assert bounded["wait_calls"] == 3 and len(use.charged) == 8
    assert bounded["reason"] == "R47_ARCHIVE_WAIT_CALL_BUDGET"
    assert not bounded["signaled_before_due"]
    exhausted = candidate(2, counter=lambda: next(new_ticks), wait=lambda _h, ms: fake_timeout(ms),
                          reserve=use.reserve, due_qpc=due, frequency_hz=hz)
    assert not exhausted["signaled_before_due"] and exhausted["wait_calls"] == 0 and len(use.charged) == 8

    def signal(budget, stamp):
        ticks = iter((100, stamp))
        return candidate(2, counter=lambda: next(ticks), wait=lambda _h, _ms: 0,
                         reserve=Calls(budget).reserve, due_qpc=200, frequency_hz=hz)

    timely, boundary, clock_missing = signal(3, 199), signal(3, 200), signal(2, 199)
    assert timely["signaled_before_due"]
    assert boundary["reason"] == "R47_ARCHIVE_WAIT_DEADLINE" and not boundary["signaled_before_due"]
    assert clock_missing["reason"] == "R47_ARCHIVE_WAIT_CALL_BUDGET" and not clock_missing["signaled_before_due"]
    return {"prior_source": prior, "baseline_wait_calls": old["wait_calls"],
            "bounded_wait_calls": bounded["wait_calls"], "shared_charge_log": use.charged,
            "second_event_after_exhaustion": exhausted, "signal_one_tick_early": timely,
            "signal_exactly_at_cutoff": boundary, "observed_event_with_no_completion_clock": clock_missing}


def real_pending(candidate):
    clock = time.perf_counter_ns
    hz = 1_000_000_000
    reader, writer = Pipe(duplex=False)
    with reader, writer:
        pending, submitted = win.ReadFile(reader.fileno(), 1, overlapped=True)
        assert submitted == win.ERROR_IO_PENDING
        work = Calls(2)
        due = clock() + 50_000_000
        first = candidate(pending.event, counter=clock, wait=win.WaitForSingleObject,
                          reserve=work.reserve, due_qpc=due, frequency_hz=hz)
        assert first["state"] == "UNKNOWN_NO_RETRY" and first["reason"] == "R47_ARCHIVE_WAIT_CALL_BUDGET"
        assert pending.GetOverlappedResult(False) == (0, 996)
        writer.send_bytes(b"x")
        tail = Calls(3)
        recovered = candidate(pending.event, counter=clock, wait=win.WaitForSingleObject,
                              reserve=tail.reserve, due_qpc=due+hz, frequency_hz=hz)
        assert recovered["signaled_before_due"] and pending.GetOverlappedResult(False) == (1, 0)
        assert pending.getbuffer() == b"x"
    return {"first":first,"initial_native_status":submitted,"pending_at_budget_exhaustion":True,
            "work_charges":work.charged,"late_observation":recovered,"tail_charges":tail.charged,
            "first_state":"UNKNOWN_NO_RETRY","read_reissued":False,"same_operation_bytes_recovered":1}


def main():
    source = HERE / "bounded_wait_candidate.py"
    raw, candidate_ref = loads(source)
    env = {"__name__":"_r47_wait_guard_control","__file__":str(source)}
    exec(compile(raw,str(source),"exec",dont_inherit=True),env)
    observe = env["observe_event"]
    report = {"schema":"g2-v952-r47-shared-wait-budget-controls/1",
              "state":"PENDING_OPERATION_RETAINED_AT_SHARED_CALL_LIMIT",
              "candidate":candidate_ref,"synthetic":synthetic(observe),"ordinary_pending_read":real_pending(observe),
              "proposed_formal_call_cap":None,"formal_R47":"NOT_RUN","formal_native_starts":0,
              "protected_writes":0,"new_role_starts":0}
    with (HERE/"wait_budget_controls.actual.json").open("x",encoding="utf-8",newline="\n") as out:
        json.dump(report,out,ensure_ascii=False,indent=2)
        out.write("\n")
    print(json.dumps({"state":report["state"],"old_waits":report["synthetic"]["baseline_wait_calls"],
                      "bounded_waits":report["synthetic"]["bounded_wait_calls"],
                      "same_pending_read_recovered":report["ordinary_pending_read"]["same_operation_bytes_recovered"]}))


if __name__=="__main__":
    main()
