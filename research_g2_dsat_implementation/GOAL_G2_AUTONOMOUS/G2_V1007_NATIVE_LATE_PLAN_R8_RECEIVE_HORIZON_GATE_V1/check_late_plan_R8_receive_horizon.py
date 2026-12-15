"""Put receipt readiness coverage before native late-plan publication."""

import ast
from hashlib import sha256
import json
import os
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def pinned(path, wanted):
    raw = path.read_bytes()
    value = {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}
    assert value["sha256"] == wanted, path
    return raw, value


def create(path, raw):
    with path.open("xb") as output:
        output.write(raw)
        output.flush()
        os.fsync(output.fileno())
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def refuse(operation, reason):
    try:
        operation()
    except ValueError as error:
        assert str(error) == reason
        return str(error)
    raise AssertionError("admission did not refuse")


base = ROOT / "G2_V988_NATIVE_LATE_PLAN_R3_V971_WINDOW_GATE_V1" / "late_bound_manager_plan_v988.py"
original, base_ref = pinned(base, "a74d6d42b192b077cb632ae9e950ac9a05d8f1e3b73dd657bef1bb0014986828")
control_path = ROOT / "G2_V1006_NATIVE_CURRENT_R8_RECEIVE_WINDOW_COVERAGE_V1" / "receive_window_coverage.actual.json"
raw, ctrl_ref = pinned(control_path, "86a31e282076e152d9670396282b3512d81550752dbdf4ff325ddff7fe66bba0")
controls = json.loads(raw)
assert controls["manager_accepts_both_synthetic_clock_shapes"]
assert not controls["phase_window_predicates"]["short_horizon"]["commit"]["covered"]

guard = b'''

def require_native_receive_horizon(offsets, approved_r8):
    """Check the independently bounded receive-ready interval relative to the common epoch."""
    readiness = approved_r8.get("receive_ready_ms") if type(approved_r8) is dict else None
    phases = ("commit", "approval")
    require(type(offsets) is dict and type(readiness) is dict and set(readiness) == set(phases),
            "LATE_PLAN_R8_RECEIVE_WINDOW_REQUIRED")
    horizons = {}
    for phase in phases:
        interval = readiness[phase]
        require(type(interval) is dict and set(interval) == {"earliest", "latest"},
                "LATE_PLAN_R8_READY_SHAPE")
        earliest, latest = interval["earliest"], interval["latest"]
        cutoff = offsets.get(phase + "_until_ms")
        polls = offsets.get(phase + "_poll_cycles")
        cadence = offsets.get(phase + "_poll_interval_ms")
        require(all(type(value) is int for value in (earliest, latest, cutoff, polls, cadence)) and
                0 <= earliest <= latest < cutoff and 2 <= polls <= 128 and 1 <= cadence <= 1000,
                "LATE_PLAN_R8_RECEIVE_INTERVAL")
        span = (polls - 1) * cadence
        require(cutoff - earliest <= span, "LATE_PLAN_R8_RECEIVE_POLL_HORIZON")
        horizons[phase] = {"ready_earliest_ms": earliest, "ready_latest_ms": latest,
                           "cutoff_ms": cutoff, "poll_horizon_ms": span}
    return horizons
'''

before = b"\n\ndef bind_manager_plan("
assert original.count(before) == 1
source = original.replace(before, guard + before, 1)
after = b"    require_current_native_named_reservation(plan)\n"
assert source.count(after) == 1
source = source.replace(after, after + b'    require_native_receive_horizon(plan.get("r8_window_offsets_ms"), resources["R8"])\n', 1)
path = HERE / "late_bound_manager_plan_v1007.py"
ns = {"__name__": "_v1007_candidate_model", "__file__": str(path)}
exec(compile(source, str(path), "exec"), ns)
function, = (item for item in ast.parse(source).body if isinstance(item, ast.FunctionDef) and item.name == "bind_manager_plan")
positions = {}
for call in (item for item in ast.walk(function) if isinstance(item, ast.Call)):
    f = call.func
    label = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""
    if label in ("require_native_joint_bh","require_current_native_named_reservation","require_native_receive_horizon",
                 "verify_original","bounded_canonical"):
        assert label not in positions
        positions[label] = call.lineno
assert (positions["require_native_joint_bh"] < positions["require_current_native_named_reservation"] <
        positions["require_native_receive_horizon"] < positions["verify_original"] < positions["bounded_canonical"])

approval = {"receive_ready_ms": {"commit":{"earliest":6000,"latest":9500}, "approval":{"earliest":11000,"latest":19750}}}
actual_shape = {"commit_until_ms":10000,"commit_poll_cycles":17,"commit_poll_interval_ms":250,
                "approval_until_ms":20000,"approval_poll_cycles":37,"approval_poll_interval_ms":250}
test = ns["require_native_receive_horizon"]
get = approval["receive_ready_ms"]
example = {
    "boundary_covered": test(actual_shape,approval),
    "original_short_horizon": refuse(lambda:test({**actual_shape,"commit_poll_cycles":2,"commit_poll_interval_ms":1},approval),
                                     "LATE_PLAN_R8_RECEIVE_POLL_HORIZON"),
    "one_ms_before_covered_window": refuse(lambda:test(actual_shape,{"receive_ready_ms":{**get,"commit":{"earliest":5999,"latest":9500}}}),
                                          "LATE_PLAN_R8_RECEIVE_POLL_HORIZON"),
    "last_ready_at_cutoff": refuse(lambda:test(actual_shape,{"receive_ready_ms":{**get,"approval":{"earliest":11000,"latest":20000}}}),
                                  "LATE_PLAN_R8_RECEIVE_INTERVAL"),
    "missing_readiness_evidence": refuse(lambda:test(actual_shape,{}),"LATE_PLAN_R8_RECEIVE_WINDOW_REQUIRED"),
}
draft_path = ROOT / "G2_V939_CURRENT_WINDOWS_SOURCE_PROVENANCE_V1" / "UNAPPROVED_MANAGER_BASE_CURRENT_WINDOWS.json"
draft, draft_ref = pinned(draft_path, "a9e8bb4e793227c6a9da20406374ca0eddbbb30cdc942e6c242798f079070674")

class NoLiveCalls:
    def __getattr__(self, name):
        raise AssertionError(f"live call {name} is outside this model test")

closed = refuse(lambda:ns["bind_manager_plan"](*([NoLiveCalls()]*3), draft, draft_ref["sha256"], *([NoLiveCalls()]*4)),
                "LATE_PLAN_EXISTING_DISPATCH_SCOPE")
candidate = create(path,source)
result = {"schema":"g2-v1007-native-late-plan-R8-receive-horizon/1",
          "state":"WORKTREE_LATE_PLAN_PREPUBLICATION_RECEIVE_COVERAGE_CHECKED",
          "previous_late_plan":base_ref, "candidate":candidate, "current_receiver_evidence":ctrl_ref,"current_unapproved_plan":draft_ref,
          "gate_order":positions, "ordinary_controls":example, "existing_unapproved_refusal":closed,
          "formal_R8_approved":None, "formal_dispatch_allowed":False,
          "formal_native_starts":0,"formal_native_remaining":1,"role_starts":0,"protected_writes":0,
          "scope":"No supplied ready interval is treated as observed. Final current issuer, times, exact role costs and authorization remain required."}
create(HERE/"late_plan_receive_horizon_controls.actual.json",(json.dumps(result,ensure_ascii=False,indent=2)+"\n").encode("utf-8"))
print(json.dumps({"state":result["state"],"cases":len(example),"current_unapproved_refusal":closed}))
