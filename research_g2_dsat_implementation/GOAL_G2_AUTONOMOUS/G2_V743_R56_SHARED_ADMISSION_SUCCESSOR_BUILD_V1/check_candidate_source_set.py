"""Check the exact staged loader on ordinary Windows without entering role main."""

import ast
from hashlib import sha256
import json
from pathlib import Path
import runpy
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PREFIX_OBSERVER = ROOT / "G2_V739_R56_CURRENT_ROLE_BOOTSTRAP_SOURCE_CENSUS_V1" / "observe_role_prefix.py"


def require(condition, issue):
    if not condition:
        raise ValueError(issue)


def check_semantics(directory, declaration):
    refs = {Path(row["path"]).name: row for row in declaration["leaves"]}
    require(len(refs) == 19, "V743_SOURCE_COUNT")
    for file, row in refs.items():
        raw = (directory / file).read_bytes()
        require(len(raw) == row["bytes"] and sha256(raw).hexdigest() == row["sha256"], "V743_EXACT_FILE")
        if file.endswith(".py"):
            compile(raw, str(directory / file), "exec")
    loader = directory / "direct_loader.py"
    tree = ast.parse(loader.read_bytes())
    nodes = {node.targets[0].id: node.value for node in tree.body
             if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)}
    definitions = ast.literal_eval(nodes["_SPECS"])
    require(len(definitions) == 18 and ast.literal_eval(nodes["_QUALIFIED_LOADER_READY"]) is False,
            "V743_LOADER_SCOPE")
    for name, byte_count, sha in definitions.values():
        require((refs[name]["bytes"], refs[name]["sha256"]) == (byte_count, sha), "V743_ROLE_SPEC_DIGEST")
    scope = runpy.run_path(str(loader))
    try:
        scope["main"](["--r56-role", "ROOT"], shared_binding=object())
    except RuntimeError as error:
        require(str(error) == "QUALIFIED_LOADER_UNAVAILABLE", "V743_FORMAL_GATE_ISSUE")
    else:
        raise ValueError("V743_FORMAL_GATE_ACCEPTED")
    return refs[loader.name]


def reserve_control(directory):
    startup = runpy.run_path(str(directory / "shared_runtime_startup.py"))
    catalogue = runpy.run_path(str(directory / "shared_runtime_catalogue.py"))
    path = r"D:\G2-CC02-FormalHostCode-V1\INERT_V743_MAP_FIXTURE.dll"
    selected = {"path": path, "bytes": 8, "identity": "a" * 48, "sha256": "b" * 64}
    certificate = {"path": path + ".json", "bytes": 16, "sha256": "c" * 64}
    holder = {"pid": 12, "created": "134411190043070420"}
    recipient = {"pid": 14, "created": "134411190043070421"}
    attempt = "d" * 64
    grant = {"schema": "r56-shared-runtime-images/1", "role": "H", "attempt": attempt, "certificate": certificate,
             "holder": holder, "recipient": recipient, "files": [selected]}
    offered = json.dumps(grant).encode("ascii")
    issued = []

    def info():
        return {"holder": holder.copy(), "recipient": recipient.copy()}

    def verify(_abi, _path, file_handles):
        require(issued == [(13, 8292)] and file_handles == [{**selected, "handle": 71}], "V743_PREDEBIT_ORDER")
        issued.append("backing_test")
        return {"matched": [{"path": path, "identity": selected["identity"], "status": 0}],
                "explicit_full_body_read_requests": 0}

    def binding(reserve):
        return {"attempt": attempt, "role": "H", "offer_bytes": offered,
                "approved_offer_sha256": sha256(offered).hexdigest(), "source_handles": [{**selected, "handle": 71}],
                "observe_originals": info, "reserve_mapping": reserve}

    def install(reserve):
        return startup["install"]("H", binding(reserve), None, SimpleNamespace(**catalogue),
                                  SimpleNamespace(observe_shared_images=verify))

    def reserve(calls, read_bytes):
        issued.append((calls, read_bytes))
        return True

    allowed = install(reserve)
    allowed.read_catalogue("H", certificate, [selected], lambda row: require(False, "V743_SELECTED_FULL_READ"))
    require(issued[-1] == "backing_test", "V743_MODEL_NO_MAPPING_CALL")
    denied = install(lambda calls, read_bytes: False)
    try:
        denied.read_catalogue("H", certificate, [selected], lambda row: require(False, "V743_SELECTED_FULL_READ"))
    except ValueError as error:
        require(str(error) == "R56_SHARED_STARTUP_MAPPING_BUDGET" and issued == [(13, 8292), "backing_test"],
                "V743_MODEL_BUDGET_REFUSAL")
    else:
        raise ValueError("V743_MODEL_BUDGET_OVERRUN")
    return {"state": "PASS_AUTHORIZED_MAPPING_PREDEBIT_MODEL_ONLY", "issued_upper_calls": 13,
            "issued_upper_metadata_bytes": 8292, "denied_mapping_calls": 0}


def probe_roles(directory, loader):
    original = PREFIX_OBSERVER.read_bytes()
    require(sha256(original).hexdigest() == "c06ab14fb2bc6c7e2cf3b006b07aa343f4cb510d4e4f24376156d9f0f7cdfdba",
            "V743_OBSERVER_PIN")
    reused = runpy.run_path(str(PREFIX_OBSERVER))
    observer = reused["probe"]
    scoped = observer.__globals__
    scoped.update(LOADER=directory / "direct_loader.py", LOADER_BYTES=loader["bytes"], LOADER_SHA=loader["sha256"])
    marker = "target, charge = globals_for_loader['prepare'](role)"
    prefix = scoped["PREFIX"]
    require(prefix.count(marker) == 1, "V743_ORDINARY_PREFIX_ANCHOR")
    scoped["PREFIX"] = prefix.replace(marker, "globals_for_loader['_ROOT'] = loader_path.rsplit('\\\\', 1)[0]\n" + marker)
    rows = [observer(role) for role in ("ROOT", "H", "L", "W")]
    return rows


if __name__ == "__main__":
    directory = HERE / "STAGED"
    result = HERE / "ordinary_candidate_prefix.actual.json"
    require(not result.exists(), "V743_FIXTURE_ALREADY_RECORDED")
    declaration = json.loads((HERE / "candidate_source_set.json").read_bytes())
    require(declaration["formal_loader_enabled"] is False and not Path(declaration["future_root"]).exists(), "V743_EXPECTED_STAGE_ONLY")
    loader = check_semantics(directory, declaration)
    budget = reserve_control(directory)
    rows = probe_roles(directory, loader)
    passed = all(row["state"] == "PASS_FROZEN_PREFIX_ONLY" for row in rows)
    payload = {"state": "PASS_EXACT_ORDINARY_SUCCESSOR_PREFIX_ONLY" if passed else "UNKNOWN_NO_RETRY",
               "scope": "Exact staged bytes, ordinary prefix tests with _ROOT pointed at staging. No role main or formal binding was performed.",
               "formal_gate": "QUALIFIED_LOADER_UNAVAILABLE", "budget_control": budget,
               "roles": rows, "formal_R56_starts": 0, "protected_writes": 0}
    with result.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps({"state": payload["state"], "statuses": {r["role"]: r["state"] for r in rows}}, ensure_ascii=False))
    if not passed:
        raise SystemExit(2)
