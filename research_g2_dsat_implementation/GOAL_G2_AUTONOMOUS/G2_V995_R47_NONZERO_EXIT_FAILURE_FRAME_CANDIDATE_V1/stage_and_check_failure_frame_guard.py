"""Stage the existing R47 failure frame for every unsuccessful supervisor exit."""

import ast
from hashlib import sha256
import json
import os
from pathlib import Path
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def exact(path, digest):
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == digest
    return raw, {"path": str(path), "bytes": len(raw), "sha256": digest}


def save(path, raw):
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


source_path = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\r47_code\run_dsat_poison28_supervisor_r957.py")
raw, published = exact(source_path, "58c270928f05632c1ec98010de4ed0d2dd994f7c8394162fc6507a25f30bc16d")
cutoff_path = ROOT / "G2_V994_R47_R957_LONG_WINDOW_OUTER_POLL_CONTROL_V1" / "live_work_cutoff.actual.json"
cutoff_raw, cutoff_ref = exact(cutoff_path, "50e49498710a9498074f4bb8da2ab3caf4c9216e636292e69a2268cbf21ae985")
cutoff = json.loads(cutoff_raw)
assert cutoff["archive_tail"]["issue"] == "NONZERO_EXIT_WITH_COMMITTED_WITNESS_AND_NO_STANDALONE_FAILURE_STDOUT"

source = raw.decode("utf-8").replace("\r\n", "\n")
old_return_prefix = "    return 0 if (primary is None"
begin = source.index(old_return_prefix)
end = source.index(" else 1", begin)
condition = source[begin + len("    return 0 if ("):end - 1]
assert condition.startswith("primary is None") and condition.endswith("not output.handles")
source = source[:begin] + "    return 0 if completed_successfully else 1" + source[end + len(" else 1"):]
old_finalize = "            output.close_file()\n            if not final_receipt_committed or not output.file_close_returned:"
assert source.count(old_finalize) == 1
clauses = [line.strip() for line in condition.splitlines()]
decision_block = (
    "            output.close_file()\n"
    "            completed_successfully = (\n"
    + "\n".join("                " + item for item in clauses)
    + "\n            )\n"
    "            if not completed_successfully:"
)
source = source.replace(old_finalize, decision_block, 1)

candidate = HERE / "run_dsat_poison28_supervisor_r995.py"
value = source.encode("utf-8")
compile(value, str(candidate), "exec")


def function(tree, name):
    return next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == name)


ob = ast.parse(raw, str(source_path))
nb = ast.parse(value, str(candidate))
old_function = function(ob, "supervise")
new_function = function(nb, "supervise")
old_return = old_function.body[-1]
assert isinstance(old_return, ast.Return) and isinstance(old_return.value, ast.IfExp)
updated_tail, = (node.finalbody for node in ast.walk(new_function) if isinstance(node, ast.Try) and any(
    isinstance(item, ast.Assign) and isinstance(item.targets[0], ast.Name) and item.targets[0].id == "completed_successfully"
    for item in node.finalbody))
assignment = updated_tail[1]
assert ast.dump(assignment.value) == ast.dump(old_return.value.test)
assert isinstance(new_function.body[-1].value.test, ast.Name) and new_function.body[-1].value.test.id == "completed_successfully"


def release_writer(tree):
    output = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "OutputController")
    return next(item for item in output.body if isinstance(item, ast.FunctionDef) and item.name == "emit_failure_stdout")


assert ast.dump(release_writer(ob)) == ast.dump(release_writer(nb))
fragment = compile(ast.Module(body=updated_tail, type_ignores=[]), str(candidate), "exec")


def control(exit_code=0, stopped=False, committed=True, close_ok=True, t20_ready=True):
    requests = []
    output = SimpleNamespace(file_close_returned=False, close_errors=[], stream=SimpleNamespace(closed=False),
                             poisoned=False, witness_object=object(), eof={"stdout": True, "stderr": True}, handles=[])

    def close():
        output.file_close_returned = close_ok
        output.stream.closed = close_ok

    output.close_file = close
    output.emit_failure_stdout = lambda observer, child, t20_meter, final_committed: requests.append(final_committed)
    ns = {"output": output, "primary": None, "child": SimpleNamespace(exited=True, exit_code=exit_code, process=None, thread=None),
          "job": SimpleNamespace(termination_requested=stopped, closed_confirmed=True), "cleanup_errors": [], "receipt": {},
          "final_receipt_committed": committed, "terminal_memory_committed": True,
          "t20_readback": {} if t20_ready else None, "t20_meter": SimpleNamespace(live=[]), "observer": object()}
    exec(fragment, ns)
    return {"exit": 0 if ns["completed_successfully"] else 1, "failure_frame_calls": len(requests),
            "frame_committed_value": requests[0] if requests else None}


cases = {"normal": control(), "committed_timeout": control(exit_code=1, stopped=True, t20_ready=False),
         "short_write": control(committed=False), "unconfirmed_close": control(close_ok=False)}
assert cases["normal"] == {"exit": 0, "failure_frame_calls": 0, "frame_committed_value": None}
assert cases["committed_timeout"] == {"exit": 1, "failure_frame_calls": 1, "frame_committed_value": True}
assert cases["short_write"] == {"exit": 1, "failure_frame_calls": 1, "frame_committed_value": False}
assert cases["unconfirmed_close"]["exit"] == cases["unconfirmed_close"]["failure_frame_calls"] == 1
new = save(candidate, value)
result = {
    "schema": "g2-v995-r47-nonzero-exit-failure-frame/1",
    "state": "UNRELEASED_FAILURE_FRAME_GUARD_MATCHES_SUPERVISOR_EXIT",
    "base_protected_supervisor": published, "actual_current_cutoff": cutoff_ref, "candidate": new,
    "pure_state_controls": cases, "unchanged_failure_emitter_ast": True,
    "scope": "No new worker launch, role launch, or protected source modification. Actual fixed-path readback remains needed.",
    "formal_R47_starts": 0, "formal_native_starts": 0, "formal_native_remaining": 1, "protected_writes": 0,
}
save(HERE / "failure_frame_guard.controls.actual.json", (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
print(json.dumps({"state": result["state"], "controls": cases}, ensure_ascii=False))
