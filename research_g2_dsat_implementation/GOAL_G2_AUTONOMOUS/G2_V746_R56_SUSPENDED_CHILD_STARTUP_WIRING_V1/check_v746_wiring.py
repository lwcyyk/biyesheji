"""Exercise the proposed edge contract and load all four exact staged prefixes."""

import ast
from hashlib import sha256
import json
from pathlib import Path
import runpy
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
STAGED = HERE / "STAGED"
V739 = ROOT / "G2_V739_R56_CURRENT_ROLE_BOOTSTRAP_SOURCE_CENSUS_V1" / "observe_role_prefix.py"
ATTEMPT = "e" * 64
IDENTITY = {"pid": 29000, "creation_ticks": 134411202490984880, "image": r"C:\candidate\python.exe"}
ALLOWED = {"offer_reader": "READ_ONLY_INHERITABLE", "grant_reader": "READ_ONLY_INHERITABLE"}


def refused(fn, issue):
    try:
        fn()
    except (ValueError, RuntimeError) as error:
        assert str(error) == issue, (str(error), issue)
    else:
        raise AssertionError(f"Expected {issue}")


class Controller:
    def __init__(self, case=None):
        self.case = case
        self.call_trace = []

    def prepare_edge(self, owner, parent, child):
        self.call_trace.append(("prepare", parent, child))
        offer = {"attempt": ATTEMPT, "offer_reader": 40, "grant_reader": 50}
        if self.case == "alias":
            offer["grant_reader"] = 40
        return offer

    def check_reader_modes(self, window):
        self.call_trace.append(("read_modes", window.copy()))
        if self.case == "mode":
            return {**ALLOWED, "grant_reader": "WRITABLE"}
        return ALLOWED

    def offer_suspended_original(self, parent, child, attempt, proc, birth, readers):
        self.call_trace.append(("offer_suspended", parent, child, proc, readers))
        return {"state": "ORIGINAL_AND_GRANT_BOUND", "role": child, "attempt": attempt, "pid": birth["pid"],
                "creation_ticks": birth["creation_ticks"] + (1 if self.case == "wrong_birth" else 0),
                "grant_sha256": "a" * 64}


def controls():
    abi = runpy.run_path(str(STAGED / "descendant_startup.py"))
    prepared = abi["PreparedDescendant"]
    stdio = (10, 20, 30)
    native = SimpleNamespace(handles={10, 20, 30, 40, 50})
    normals = {}
    for a,b in abi["EDGES"].items():
        ctrl = Controller()
        edge = prepared(ctrl, native, a, b, stdio)
        argv = ["python.exe", "-I", "direct_loader.py", "--r56-role", b, "--fixture-original-role-arg", "keep"]
        updated = edge.add_role_arguments(argv)
        window, tail = abi["split_child_arguments"](updated[5:])
        assert edge.inherited == stdio + (40, 50) and updated[:5] == argv[:5] and tail == argv[5:]
        assert window == {"attempt": ATTEMPT, "offer_reader": 40, "grant_reader": 50}
        receipt = edge.bind_suspended_original(60, IDENTITY)
        assert receipt["pid"] == IDENTITY["pid"] and edge.state == "READY_FOR_EXISTING_RESUME_PATH"
        refused(lambda: edge.bind_suspended_original(60, IDENTITY), "R56_DESCENDANT_HANDOFF_ALREADY_SPENT")
        normals[a+"->"+b] = {"original_stdio_preserved": True,"added_readers":2,"actual_callback_count":len(ctrl.call_trace)}

    caught = {}
    errors = (
        ("skip_direct_role", "R56_DESCENDANT_EDGE_OR_STDIO", lambda: prepared(Controller(), native, "ROOT", "L", stdio)),
        ("duplicate_original_stdio", "R56_DESCENDANT_EDGE_OR_STDIO", lambda: prepared(Controller(), native, "ROOT", "H", (10,10,30))),
        ("alias_grant", "R56_DESCENDANT_READER_OWNERSHIP", lambda: prepared(Controller("alias"), native, "ROOT", "H", stdio)),
        ("unowned_handle", "R56_DESCENDANT_READER_OWNERSHIP", lambda: prepared(Controller(), SimpleNamespace(handles={40}), "ROOT", "H", stdio)),
        ("writable_reader", "R56_DESCENDANT_READER_MODE", lambda: prepared(Controller("mode"), native, "ROOT", "H", stdio)),
        ("late_window_arg", "R56_DESCENDANT_ROLE_OPTION_POSITION", lambda: abi["split_child_arguments"](["old", abi["OPTION"]])),
        ("invalid_window_alias", "R56_DESCENDANT_ROLE_READER_ALIAS", lambda: abi["split_child_arguments"]([abi["OPTION"], ATTEMPT, "40", "40"])),
        ("reader_with_leading_zero", "R56_DESCENDANT_ROLE_READER", lambda: abi["split_child_arguments"]([abi["OPTION"], ATTEMPT, "040", "50"])),
    )
    for name, issue, run in errors:
        refused(run, issue)
        caught[name] = issue
    ctrl = Controller("wrong_birth")
    rejected = prepared(ctrl, native, "H", "L", stdio)
    refused(lambda: rejected.bind_suspended_original(60, IDENTITY), "R56_DESCENDANT_ORIGINAL_GRANT_UNCONFIRMED")
    assert rejected.state == "UNKNOWN_NO_RETRY" and len(ctrl.call_trace) == 3
    refused(lambda: rejected.bind_suspended_original(60, IDENTITY), "R56_DESCENDANT_HANDOFF_ALREADY_SPENT")
    caught["wrong_child_filetime"] = "R56_DESCENDANT_ORIGINAL_GRANT_UNCONFIRMED"
    return {"state": "PASS_DESCENDANT_CONTRACT_MODELS_ONLY", "edges": normals, "expected_refusals": caught}


def source_check():
    package = json.loads((HERE / "candidate_source_set.json").read_bytes())
    refs = {Path(row["path"]).name: row for row in package["files"]}
    assert len(refs) == 20 and not package["formal_loader_enabled"]
    for name, item in refs.items():
        body = (STAGED / name).read_bytes()
        assert len(body) == item["bytes"] and sha256(body).hexdigest() == item["sha256"]
        assert not Path(item["future_path"]).exists()
    loader_path = STAGED / "direct_loader.py"
    tree = ast.parse(loader_path.read_bytes())
    spec_node = next(row for row in tree.body if isinstance(row, ast.Assign)
                     and any(isinstance(v, ast.Name) and v.id == "_SPECS" for v in row.targets))
    for name, size, digest in ast.literal_eval(spec_node.value).values():
        assert refs[name]["bytes"] == size and refs[name]["sha256"] == digest
    for name in ("root_provider.py", "trusted_h.py", "targeted_validator.py"):
        text = (STAGED / name).read_text(encoding="utf-8")
        formed = text.index("handle_vector = original_stdio if edge is None else edge.inherited")
        scope = text[formed:]
        assert scope.index("edge.add_role_arguments") < scope.index("create_guarded_child(") < scope.index("edge.bind_suspended_original(")
        assert scope.index("edge.bind_suspended_original(") < scope.index("native.close(reader)")
        assert "startup.base.stdin, startup.base.stdout, startup.base.stderr" in scope[:scope.index("create_guarded_child(")]
    namespace = runpy.run_path(str(loader_path))
    refused(lambda: namespace["main"](["--r56-role", "ROOT"], shared_binding={}), "QUALIFIED_LOADER_UNAVAILABLE")
    return refs["direct_loader.py"]


def probe(loader):
    assert sha256(V739.read_bytes()).hexdigest() == "c06ab14fb2bc6c7e2cf3b006b07aa343f4cb510d4e4f24376156d9f0f7cdfdba"
    probe_part = runpy.run_path(str(V739))["probe"]
    globals_in_probe = probe_part.__globals__
    globals_in_probe.update(LOADER=Path(loader["path"]), LOADER_BYTES=loader["bytes"], LOADER_SHA=loader["sha256"])
    fnd = "target, charge = globals_for_loader['prepare'](role)"
    original = globals_in_probe["PREFIX"]
    assert original.count(fnd) == 1
    globals_in_probe["PREFIX"] = original.replace(fnd, "globals_for_loader['_ROOT'] = loader_path.rsplit('\\\\', 1)[0]\n" + fnd)
    return [probe_part(role) for role in ("ROOT", "H", "L", "W")]


if __name__ == "__main__":
    output = HERE / "candidate_wiring_controls.actual.json"
    assert not output.exists()
    proof = controls()
    loader = source_check()
    rows = probe(loader)
    passed = all(row["state"] == "PASS_FROZEN_PREFIX_ONLY" for row in rows)
    report = {"state": "PASS_DISABLED_SUCCESSOR_WIRING_AND_ORDINARY_PREFIXES" if passed else "UNKNOWN_NO_RETRY",
              "formal_R56_starts": 0, "formal_main_gate": "QUALIFIED_LOADER_UNAVAILABLE", "protected_writes": 0,
              "contract_controls": proof, "roles": rows}
    with output.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps({"state": report["state"], "ordinary_roles": len(rows),
                      "model_refusals": len(proof["expected_refusals"])}, ensure_ascii=False))
    if not passed:
        raise SystemExit(2)
