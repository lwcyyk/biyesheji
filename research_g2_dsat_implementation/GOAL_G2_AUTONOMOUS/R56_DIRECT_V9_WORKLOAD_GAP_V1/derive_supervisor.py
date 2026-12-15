"""Prepare a non-executable supervisor successor that retains failure facts."""
import ast
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
prior = here.parent / "R56_DIRECT_V9_HELD_WORKLOAD_V1" / "parent.py"
raw = prior.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "225b3fdfe400df7be52dd5bebfe5da9340227282e5a5079e458310cea598d839"
text = raw.decode("utf-8")

def once(old, new):
    global text
    assert text.count(old) == 1, old[:100]
    text = text.replace(old, new, 1)

old = '''            original = types.SimpleNamespace(value=int(process._handle))
            original_facts = api.fingerprint(original, expected_pid=process.pid)
            assert original_facts["pid"] == process.pid and original_facts["exited"] == 0
'''
new = '''            children[role] = {"pid": process.pid, "state": "CREATED", "exit": None,
                              "communicate_completed": False, "original_handle_closed": False}
            original = types.SimpleNamespace(value=int(process._handle))
            original_facts = api.fingerprint(original, expected_pid=process.pid)
            children[role]["original_fingerprint"] = original_facts
            assert original_facts["pid"] == process.pid and original_facts["exited"] == 0
'''
once(old, new)
old = '''            for suffix, raw in (("stdout.raw", stdout), ("stderr.raw", stderr)):
                with (HERE / (role + "." + suffix)).open("xb") as fp:
                    fp.write(raw)
            messages = [json.loads(line) for line in stdout.splitlines()]
'''
new = '''            children[role].update(exit=process.returncode, timeout=timed_out,
                                  communicate_completed=True, stdout_bytes=len(stdout), stderr_bytes=len(stderr),
                                  state="TERMINAL_CAPTURED" if type(process.returncode) is int else "UNKNOWN_RETURN_CODE")
            for suffix, raw in (("stdout.raw", stdout), ("stderr.raw", stderr)):
                with (HERE / (role + "." + suffix)).open("xb") as fp:
                    fp.write(raw)
            messages = [json.loads(line) for line in stdout.splitlines()]
'''
once(old, new)
old = '''            children[role] = {"pid": process.pid, "exit": process.returncode, "timeout": timed_out,
                              "communicate_completed": True,
                              "stdout_bytes": len(stdout), "stderr_bytes": len(stderr), "original_fingerprint": original_facts,
                              "mapped_rows": mapped, "final": finals[0] if len(finals) == 1 else None}
'''
new = '''            children[role].update(mapped_rows=mapped, final=finals[0] if len(finals) == 1 else None)
'''
once(old, new)
old = '''            if process is not None and not original_handle_closed:
                process._handle.Close()
'''
new = '''            if process is not None and not original_handle_closed:
                process._handle.Close()
                original_handle_closed = True
                if role in children:
                    children[role]["original_handle_closed"] = True
'''
once(old, new)
old = '''finally:
    for handle in reversed(list(api.owned.values())):
'''
new = '''finally:
    result.update(sources=rows, additional_sources=extra_rows, children=children)
    for handle in reversed(list(api.owned.values())):
'''
once(old, new)
ast.parse(text)
output = here / "supervisor_candidate.py.txt"
with output.open("x", encoding="utf-8", newline="\n") as fp:
    fp.write(text)
record = {"schema": "r56-workload-supervisor-source-candidate/1", "state": "STATIC_DRAFT_NOT_EXECUTED",
          "prior_sha256": hashlib.sha256(raw).hexdigest(), "candidate_sha256": hashlib.sha256(text.encode()).hexdigest(),
          "candidate_bytes": len(text.encode()), "formal_native_starts": 0,
          "scope_limit": "future source draft only; no rebinding, publication or execution; prior unknown is not retried"}
with (here / "supervisor_candidate_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "bytes": record["candidate_bytes"], "sha256": record["candidate_sha256"]}))
