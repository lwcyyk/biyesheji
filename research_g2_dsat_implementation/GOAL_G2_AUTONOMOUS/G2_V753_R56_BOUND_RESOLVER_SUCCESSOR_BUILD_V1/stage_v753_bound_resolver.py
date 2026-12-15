"""Bind the exercised resolver into the successor loader's fixed source catalogue."""

import ast
from hashlib import sha256
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CODE = Path(r"D:\G2-CC02-FormalHostCode-V1")
OLD = "G2_R56_DIRECT_SOURCE_V749"
NEW = "G2_R56_DIRECT_SOURCE_V753"
HELPERS = {
    "dual_origin_grant.py": ("G2_V750_R56_DUAL_ORIGIN_GRANT_RESOLVER_V1", "dual_origin_grant.py",
                            "G2_V750_R56_DUAL_ORIGIN_GRANT_RESOLVER_ACTUAL_V1.json", "resolver"),
    "authenticated_serial_resolver.py": ("G2_V752_R56_AUTHENTICATED_SERIAL_CUSTODY_FIX_V1", "authenticated_serial_resolver.py",
                                        "G2_V752_R56_AUTHENTICATED_SERIAL_RESOLVER_ACTUAL_V1.json", "resolver"),
}


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def digest(raw):
    return sha256(raw).hexdigest()


def exact(row):
    raw = Path(row["path"]).read_bytes()
    require((len(raw), digest(raw)) == (row["bytes"], row["sha256"]), "V753_SOURCE_INPUT_CHANGED")
    return raw


def replace_once(body, old, new):
    require(body.count(old) == 1, "V753_EXPECTED_SOURCE_ANCHOR")
    return body.replace(old, new, 1)


def patch_loader(loader, files):
    tree = ast.parse(loader)
    table = next(node for node in tree.body if isinstance(node, ast.Assign)
                 and any(isinstance(tag, ast.Name) and tag.id == "_SPECS" for tag in node.targets))
    specs = {key: (leaf, len(files[leaf]), digest(files[leaf]))
             for key, (leaf, _width, _hash) in ast.literal_eval(table.value).items()}
    for leaf in HELPERS:
        specs[leaf.removesuffix(".py")] = (leaf, len(files[leaf]), digest(files[leaf]))
    loader, count = re.subn(r"^_SPECS = .*$", "_SPECS = " + repr(specs), loader, flags=re.M)
    require(count == 1 and loader.count("resolve_shared_edge") == 6, "V753_RESOLVER_SOURCE_SCOPE")
    loader = replace_once(loader,
        '    descendant = _load_code("descendant_startup", "descendant_startup", charge)\n',
        '    descendant = _load_code("descendant_startup", "descendant_startup", charge)\n'
        '    grant_reader = _load_code("dual_origin_grant", "dual_origin_grant", charge)\n'
        '    auth = _load_code("authenticated_serial_resolver", "authenticated_serial_resolver", charge)\n')
    loader = replace_once(loader, '''            if shared_binding is not None or descendant_control is not None or not callable(resolve_shared_edge):
                raise RuntimeError("R56_DESCENDANT_RESOLVER_REQUIRED")
            shared_binding, descendant_control = resolve_shared_edge(role, window, abi)
''', '''            if shared_binding is not None or descendant_control is not None or type(authenticated_edge) is not dict:
                raise RuntimeError("R56_DESCENDANT_AUTHENTICATED_CONTEXT_REQUIRED")
            if set(authenticated_edge) != {"expected_window", "reader_arguments", "serial_routes", "descendant_control"}:
                raise RuntimeError("R56_DESCENDANT_AUTHENTICATED_CONTEXT_SCOPE")
            resolver = auth.AuthenticatedSerialResolver(role=role, reader_type=grant_reader.GrantReader, **authenticated_edge)
            shared_binding, descendant_control = resolver(role, window, abi)
''')
    loader = loader.replace("resolve_shared_edge=None", "authenticated_edge=None")
    loader = replace_once(loader, "resolve_shared_edge=resolve_shared_edge", "authenticated_edge=authenticated_edge")
    require("_QUALIFIED_LOADER_READY = False" in loader and "resolve_shared_edge" not in loader, "V753_FORMAL_GATE")
    return loader.encode("utf-8")


def main():
    baseline = ROOT / "G2_V749_R56_SERIAL_ADMISSION_SUCCESSOR_BUILD_V1/candidate_source_set.json"
    evidence = json.loads((ROOT / "G2_V749_R56_SERIAL_ADMISSION_SUCCESSOR_ACTUAL_V1.json").read_bytes())
    plan_ref = evidence["source_and_evidence"]["candidate_source_set.json"]
    require(Path(plan_ref["path"]) == baseline, "V753_BASIS_PATH")
    plan = json.loads(exact(plan_ref))
    require(plan["state"] == "V749_SERIAL_BINDING_STAGED_ONLY" and not plan["formal_loader_enabled"], "V753_BASIS_SCOPE")
    files, ancestors = {}, {}
    for row in plan["files"]:
        leaf = Path(row["path"]).name
        raw = exact(row)
        ancestors[leaf] = digest(raw)
        if leaf.endswith(".py"):
            raw = raw.replace(OLD.encode("ascii"), NEW.encode("ascii"))
        files[leaf] = raw
    for leaf, (directory, source, evidence, key) in HELPERS.items():
        report = json.loads((ROOT / evidence).read_bytes())
        provided = report[key]
        require(Path(provided["path"]) == ROOT / directory / source, "V753_HELPER_PATH")
        files[leaf] = exact(provided)
    for leaf in ("trusted_h.py", "targeted_validator.py"):
        raw = files[leaf].decode("utf-8")
        line = re.search(r"^DIRECT_COMPONENT_PATHS = .+", raw, re.M)
        require(line is not None, "V753_CURRENT_COMPONENT_PATHS")
        allowed = " | frozenset(R56_ROOT + '\\\\' + leaf for leaf in " + repr(tuple(HELPERS)) + ")"
        files[leaf] = (raw[:line.end()] + allowed + raw[line.end():]).encode("utf-8")
    old_validator = ancestors["targeted_validator.py"].encode("ascii")
    require(files["trusted_h.py"].count(old_validator) == 1, "V753_TRUSTED_H_LEAF_LINK")
    files["trusted_h.py"] = files["trusted_h.py"].replace(old_validator, digest(files["targeted_validator.py"]).encode("ascii"))
    files["direct_loader.py"] = patch_loader(files["direct_loader.py"].decode("utf-8"), files)

    out = HERE / "STAGED"
    out.mkdir()
    rows = []
    for leaf, raw in sorted(files.items()):
        path = out / leaf
        if leaf.endswith(".py"):
            compile(raw, str(path), "exec")
            require(OLD.encode("ascii") not in raw, "V753_STALE_PROTECTED_PATH")
        with path.open("xb") as f:
            require(f.write(raw) == len(raw), "V753_STAGE_SHORT_WRITE")
        rows.append({"path": str(path), "future_path": str(CODE / NEW / leaf), "bytes": len(raw),
                     "sha256": digest(raw), "ancestor_sha256": ancestors.get(leaf)})
    with (HERE / "candidate_source_set.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump({"state": "V753_BOUND_RESOLVER_STAGED_ONLY", "files": rows,
                   "formal_loader_enabled": False, "formal_R56_starts": 0, "protected_writes": 0},
                  f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({"objects": len(rows), "body_bytes": sum(row["bytes"] for row in rows)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
