"""Reconcile V11 EOF source changes and one suspended-child pipe fixture."""
import ast
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parent
prior = root / "R56_W_BOOTSTRAP_READ_COUNTER_V2"
build = json.loads((here / "build_actual.json").read_text(encoding="utf-8"))
local = json.loads((here / "actual.json").read_text(encoding="utf-8"))
cross_dir = root / "R56_W_BOOTSTRAP_CROSS_PROCESS_V1"
cross_raw = (cross_dir / "actual.json").read_bytes()
cross = json.loads(cross_raw)
assert local["state"] == cross["state"] == "PASS_SCOPED_COMPONENT"
for name in ("root_provider.py", "trusted_h.py", "targeted_validator.py", "direct_loader.py"):
    raw, old = (here / name).read_bytes(), (prior / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == build["sources"][name]["sha256"]
    if name != "direct_loader.py":
        assert hashlib.sha256(old).hexdigest() == build["sources"][name]["input_sha256"]
    def funcs(data):
        return {n.name: ast.dump(n, include_attributes=False) for n in ast.parse(data).body
                if isinstance(n, (ast.FunctionDef, ast.ClassDef))}
    a, b = funcs(old), funcs(raw)
    if name == "targeted_validator.py":
        assert set(b) == set(a) | {"bootstrap_require_eof"}
        assert {key for key in a if a[key] != b[key]} == {"read_bootstrap"}
    else:
        assert a == b
tree = ast.parse((here / "targeted_validator.py").read_bytes())
fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "read_bootstrap")
eof = [n for n in ast.walk(fn) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "bootstrap_require_eof"]
packet = next(n for n in fn.body if isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "packet" for t in n.targets))
assert len(eof) == 1 and eof[0].lineno < packet.lineno
helper = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "bootstrap_require_eof")
statements = [ast.unparse(n) for n in helper.body]
assert next(i for i, x in enumerate(statements) if "PRE_IO['read_bytes'] += 1" in x) < next(i for i, x in enumerate(statements) if "io_call('bootstrap.eof'" in x)
assert "not ok and error == 109 and (returned.value == 0)" in ast.unparse(helper)
loader = ast.parse((here / "direct_loader.py").read_bytes())
gate = next(n.value for n in loader.body if isinstance(n, ast.Assign)
            and any(isinstance(t, ast.Name) and t.id == "_QUALIFIED_LOADER_READY" for t in n.targets))
assert isinstance(gate, ast.Constant) and gate.value is False
assert local["worker"]["real_cases"][0]["state"] == "EOF_OBSERVED"
assert local["worker"]["real_cases"][1]["state"] == "REFUSED"
assert local["worker"]["real_cases"][2]["waited_before_writer_close"] is True
assert local["worker"]["budget_refused_before_call"] is True

p = cross["parent"]
assert cross["parent_exit"] == p["child_exit"] == 0 and cross["parent_original_handle_closed"]
assert p["create_calls"] == p["write_calls"] == p["resume_calls"] == 1 and p["termination_calls"] == 0
journal = [json.loads(line) for line in (cross_dir / "journal.jsonl").read_bytes().splitlines()]
assert journal == p["events"]
create_event = next(event for event in journal if event["stage"] == "CREATE_INTENT")
assert create_event["flags"] & 0x4 and create_event["flags"] & 0x80000
assert create_event["child_sha256"] == hashlib.sha256((cross_dir / "child.py").read_bytes()).hexdigest()
stages = [event["stage"] for event in p["events"]]
assert stages.index("CREATED_SUSPENDED") < stages.index("WRITE_RETURNED") < stages.index("WRITER_CLOSED_BEFORE_RESUME")
assert stages.index("WRITER_CLOSED_BEFORE_RESUME") < stages.index("RESUME_RETURNED") < stages.index("ORIGINAL_PROCESS_TERMINAL")
created = next(event for event in p["events"] if event["stage"] == "CREATED_SUSPENDED")
assert created["inherited"] == {"in_r": True, "in_w": False, "out_r": False, "out_w": True, "err_r": False, "err_w": True}
assert p["write_returned"] == p["wire_bytes"] and p["resume_previous"] == 1
assert p["stdout_eof"] and p["stderr_eof"] and all(x["returned"] for x in p["close_results"])
child = p["child"]
assert child["identity"]["pid"] == p["child_identity"]["pid"]
assert child["identity"]["creation_ticks"] == p["child_identity"]["created"]
assert child["identity"]["image"] == p["child_identity"]["image"]
assert child["frame_body_bytes"] == p["packet_bytes"] == 306 and p["wire_bytes"] == 310
assert child["frame_sha256"] == p["packet_sha256"] and child["read_request_charge"] == 311
assert child["native_calls"]["ReadFile/0/work"] == 2 and child["native_calls"]["ReadFile/109/work"] == 1
assert child["stdin_closed"] and not child["failed_w_workload_rerun"]
assert json.loads((cross_dir / "child.stdout.raw").read_bytes()) == child
assert (cross_dir / "child.stderr.raw").read_bytes() == b""

wide_calls, wide_requests = 4097, 8374289
exact_calls, exact_requests = 323, 50732
assert wide_calls == 4 + 4092 + 1 and wide_requests == 10 + 4092 * 4093 // 2 + 1
assert exact_calls == 4 + 318 + 1 and exact_requests == 10 + 318 * 319 // 2 + 1
result = {"schema": "r56-w-bootstrap-eof-cross-process-audit/1", "state": "PASS_SCOPED_COMPONENTS",
          "cross_actual_sha256": hashlib.sha256(cross_raw).hexdigest(), "sample_packet_bytes": p["packet_bytes"],
          "sample_wire_bytes": p["wire_bytes"], "sample_read_request_charge": child["read_request_charge"],
          "sample_native_read_calls": 3, "local_real_cases": len(local["worker"]["real_cases"]),
          "local_fake_cases": len(local["worker"]["fake_cases"]),
          "conditional_wide_domain": {"calls": wide_calls, "requested_bytes": wide_requests, "difference_to_3942_slots": wide_calls - 3942},
          "conditional_exact_image": {"body_bytes": 318, "calls": exact_calls, "requested_bytes": exact_requests,
                                      "remaining_of_3942_before_other_calls": 3942 - exact_calls},
          "formal_native_starts": 0, "failed_w_workload_rerun": False,
          "scope_limit": "synthetic child and local pipes; exact image assumption, formal W Job, external timeout and complete joint costs remain unproved"}
with (here / "audit_v2_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "sample_read_charge": child["read_request_charge"],
                  "wide_conditional_gap": wide_calls - 3942, "exact_conditional_calls": exact_calls}))
