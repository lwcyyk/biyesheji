"""Price the fixed R845 fallback frame using its actual serializer and pinned input domains."""

import ast
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace as Box


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SUPERVISOR = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\r47_code\run_dsat_poison28_supervisor_r845.py")
SUPERVISOR_SHA = "b154a69b7d104f9c2e216106ac5ea5e26f038a39342882c87b3bf548b2c95931"


def digest(body):
    return sha256(body).hexdigest()


def reference(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": digest(raw)}


def selected(body, cls, name):
    class_def, = (n for n in body if isinstance(n, ast.ClassDef) and n.name == cls)
    function, = (n for n in class_def.body if isinstance(n, ast.FunctionDef) and n.name == name)
    return function


def literal(tree, name):
    node, = (n for n in tree.body if isinstance(n, ast.Assign)
             and any(isinstance(t, ast.Name) and t.id == name for t in n.targets))
    return ast.literal_eval(node.value)


def insist(ok, issue):
    if not ok:
        raise ValueError(issue)


def main():
    raw = SUPERVISOR.read_bytes()
    assert digest(raw) == SUPERVISOR_SHA
    tree = ast.parse(raw)
    serializer, = (n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "canonical")
    emitter = selected(tree.body, "OutputController", "emit_failure_stdout")
    custody = selected(tree.body, "T20ReadbackBudget", "custody")
    file_read = selected(tree.body, "T20ReadbackBudget", "record_identity")
    phases, tags = literal(tree, "T20_TERMINAL_PHASES"), literal(tree, "T20_TERMINAL_TAGS")
    frame_cap = literal(tree, "FAILURE_STDOUT_CAP")
    witness_ceiling = literal(tree, "EVIDENCE_BYTES") - literal(tree, "CHILD_ARTIFACT_CAP_SUM") - frame_cap
    leaves = ("STATE_WITNESS.json", *(f"T20_{tag}_{phase}.json" for tag in tags for phase in phases))
    assert len(set(leaves)) == 9 and all(s.isascii() for s in leaves)
    max_leaf = max(leaves, key=len)
    assert witness_ceiling == 1162240 and len(max_leaf) == 21 and frame_cap == 1024

    u32, u64, u128 = (2**bits - 1 for bits in (32, 64, 128))
    returned = []
    def fake_io(site, operation, callback, fd, data, **kwargs):
        assert fd == 1
        if operation == "write":
            assert kwargs["requested"] == len(data)
            returned.append(data)
            return len(data)
        assert operation == "mode"

    globals_ = {"json": json, "require": insist, "HARD_SECONDS": 120, "FAILURE_STDOUT_CAP": frame_cap,
                "msvcrt": Box(setmode=lambda *_: None), "os": Box(O_BINARY=32768, getpid=lambda: u32, write=lambda *_: None)}
    exec(compile(ast.Module(body=[serializer, emitter, custody, file_read], type_ignores=[]), str(SUPERVISOR), "exec"), globals_)
    t20 = Box(live=True, identity=None, leaf=max_leaf, close_issued=False, close_returns=len(leaves))
    globals_["record_identity"](t20, Box(st_dev=u64, st_ino=u128))
    assert t20.identity == {"device": str(u64), "file_index": str(u128)}
    t20.custody = lambda: globals_["custody"](t20)
    witness_obj = t20.identity.copy()
    body = Box(failure_stdout_attempted=False, deadline=Box(admit=lambda due, cleanup: insist(due == 120 and cleanup, "TEST_DEADLINE")),
               policy={"_policy_sha256": "f" * 64, "evidence": {"failure_stdout_bytes": frame_cap}},
               witness_object=witness_obj, witness_prefix={"sequence": witness_ceiling, "bytes": witness_ceiling, "sha256": "e" * 64},
               charged=witness_ceiling, io=Box(uncertain_serialized=witness_ceiling, call=fake_io),
               file_close_returned=False, eof={"stdout": False, "stderr": False})
    globals_["emit_failure_stdout"](body, Box(parent_pid=u32, parent_creation=u64),
                                     Box(pid=u32, creation_time=u64, exited=False), t20, False)
    assert len(returned) == 1 and returned[0][-1:] == b"\n"
    upper = len(returned[0])
    emitted = json.loads(returned[0])
    assert emitted["t20_reader"]["pending"]["leaf"] == max_leaf
    assert emitted["witness_object"] == witness_obj and upper <= frame_cap

    v857 = ROOT / "G2_V857_PARTIAL_ACCEPTANCE_V1.json"
    old = json.loads(v857.read_bytes())
    fallback = Path(old["evidence"]["stdout"]["path"])
    assert reference(fallback) == old["evidence"]["stdout"]
    observed = fallback.read_bytes()
    assert len(observed) == 665 and len(observed) <= upper
    facts = {"schema": "g2-v882-r47-current-failure-stdout-upper/1", "state": "PASS_FIXED_R845_FAILURE_STDOUT_CAPACITY",
             "protected_R845": reference(SUPERVISOR), "selected_source_functions": {"canonical": serializer.lineno,
                 "emit_failure_stdout": emitter.lineno, "T20_custody": custody.lineno, "T20_id_domain": file_read.lineno},
             "selected_fields": {"max_pid_decimal_digits": len(str(u32)), "max_filetime_digits": len(str(u64)),
                                  "max_file_index_digits": len(str(u128)), "max_witness_count_decimal_digits": len(str(witness_ceiling)),
                                  "witness_ceiling": witness_ceiling, "fixed_t20_leaves": leaves, "longest_pending_leaf": max_leaf},
             "conservative_utf8_frame_upper": upper, "wire_capacity": frame_cap, "remaining_wire_bytes": frame_cap - upper,
             "sample_V857_fallback": reference(fallback), "max_projection_sha256": digest(returned[0]),
             "scope": "Fixed R845 field shapes and serializer, selected fallback stdout only. Does not bound other witness frames, allocations or outer archive copies.",
             "formal_R47_starts": 0, "formal_native_starts": 0}
    with (HERE / "failure_stdout_bound.actual.json").open("x", encoding="utf-8", newline="\n") as record:
        json.dump(facts, record, ensure_ascii=False, indent=2)
        record.write("\n")
    print(json.dumps({key: facts[key] for key in ("state", "conservative_utf8_frame_upper", "wire_capacity", "remaining_wire_bytes")}))


if __name__ == "__main__":
    main()
