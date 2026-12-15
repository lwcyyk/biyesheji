"""Assemble a new immutable source set from the physical V619 receipts."""

import ast
from hashlib import sha256
import json
from pathlib import Path
import re
import runpy


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ANCESTOR = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V619")
SUCCESSOR = ANCESTOR.with_name("G2_R56_DIRECT_SOURCE_V743")
V620 = ROOT / "G2_V620_R56_V619_PUBLICATION_HANDOFF_V1" / "independent_readback.actual.json"
V740 = ROOT / "G2_V740_R56_SHARED_LIVE_IMAGE_CUSTODY_V1"
V741 = ROOT / "G2_V741_R56_SHARED_IMAGE_CERTIFICATE_JOIN_V1"
HELPERS = ("held_image_consumer.py", "shared_runtime_catalogue.py", "shared_runtime_startup.py")


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def digest(raw):
    return sha256(raw).hexdigest()


def exact(path, expected, size=None):
    body = path.read_bytes()
    require(digest(body) == expected and (size is None or size == len(body)), "V743_FROZEN_INPUT_CHANGED:" + path.name)
    return body


def replace_one(raw, before, after):
    require(raw.count(before) == 1, "V743_EXPECTED_SINGLE_ANCHOR")
    return raw.replace(before, after, 1)


def old_specs(body):
    tree = ast.parse(body)
    statement = next(node for node in tree.body if isinstance(node, ast.Assign)
                     and any(isinstance(target, ast.Name) and target.id == "_SPECS" for target in node.targets))
    return ast.literal_eval(statement.value)


def render_loader(old, staged):
    initial = old_specs(old)
    specs = {label: (leaf, len(staged[leaf]), digest(staged[leaf])) for label, (leaf, _, _) in initial.items()}
    for leaf in HELPERS:
        specs[leaf.removesuffix(".py")] = (leaf, len(staged[leaf]), digest(staged[leaf]))
    script = old.replace(ANCESTOR.name.encode("ascii"), SUCCESSOR.name.encode("ascii"))
    script, matched = re.subn(rb"^_SPECS = .*$", b"_SPECS = " + repr(specs).encode("ascii"), script, count=1, flags=re.M)
    require(matched == 1, "V743_SPECS_ANCHOR")
    script = replace_one(script, b"def prepare(role):", b"def prepare(role, *, shared_binding=None):")
    script = replace_one(script,
        b'    target = _load_code("_r56_target_" + role, _ROLE_SOURCE[role], charge)\n',
        b'''    mapper = _load_code("held_image_consumer", "held_image_consumer", charge)
    catalogue = _load_code("shared_runtime_catalogue", "shared_runtime_catalogue", charge)
    startup = _load_code("shared_runtime_startup", "shared_runtime_startup", charge)
    target = _load_code("_r56_target_" + role, _ROLE_SOURCE[role], charge)
''')
    script = replace_one(script, b'    return target, dict(charge)\n', b'''    if shared_binding is not None:
        target._DIRECT_COMPONENTS["shared_runtime_catalogue"] = startup.install(
            role, shared_binding, abi, catalogue, mapper,
        )
    return target, dict(charge)
''')
    script = replace_one(script, b"def main(argv):", b"def main(argv, *, shared_binding=None):")
    script = replace_one(script, b"    target, _charge = prepare(argv[1])\n", b'''    if shared_binding is None:
        raise RuntimeError("R56_PROTECTED_SHARED_STARTUP_REQUIRED")
    target, _charge = prepare(argv[1], shared_binding=shared_binding)
''')
    require(b"_QUALIFIED_LOADER_READY = False" in script and old_specs(script) == specs, "V743_FORMAL_GATE_OR_SPECS")
    return script


def main():
    receipt = json.loads(V620.read_bytes())
    require(receipt["state"] == "PASS_SCOPED_ORDINARY_PHYSICAL_READBACK" and receipt["formal_R56_starts"] == 0,
            "V743_V620_RECEIPT")
    old_files = receipt["objects"]["files"]
    require(len(old_files) == 16 and all(row["EOF"] and Path(row["path"]).parent == ANCESTOR for row in old_files),
            "V743_ANCESTOR_SHAPE")
    staged = {Path(row["path"]).name: exact(Path(row["path"]), row["sha256"], row["bytes"]) for row in old_files}
    previous = {leaf: digest(raw) for leaf, raw in staged.items()}
    catalogue_wire = runpy.run_path(str(V741 / "stage_role_wiring.py"))
    for name in catalogue_wire["DIGESTS"]:
        raw, patch = catalogue_wire["source_pair"](name)
        require(raw.encode("utf-8") == staged[name], "V743_PATCH_ANCESTOR")
        patch = patch.replace(ANCESTOR.name, SUCCESSOR.name)
        if name != "root_provider.py":
            literal = re.search(r"^(DIRECT_COMPONENT_PATHS = .*\))$", patch, flags=re.M)
            require(literal is not None, "V743_ALLOWED_COMPONENT_SET")
            suffix = " | frozenset(R56_ROOT + '\\\\' + leaf for leaf in " + repr(HELPERS) + ")"
            patch = patch[:literal.end()] + suffix + patch[literal.end():]
        staged[name] = patch.encode("utf-8")
    validator = digest(staged["targeted_validator.py"])
    staged["trusted_h.py"] = replace_one(staged["trusted_h.py"], previous["targeted_validator.py"].encode("ascii"),
                                           validator.encode("ascii"))
    staged[HELPERS[0]] = exact(V740 / HELPERS[0], "6f100e13acede1446f735fad510270344037ac9283126affeda4dd51e0cf4c3a")
    staged[HELPERS[1]] = exact(V741 / HELPERS[1], "221e0bc436d4dcfe6b35aa064ba033caf7792d4fdec1d44337989c7cb07534d0")
    staged[HELPERS[2]] = (HERE / HELPERS[2]).read_bytes()
    staged["direct_loader.py"] = render_loader(staged["direct_loader.py"], staged)
    output = HERE / "STAGED"
    output.mkdir(exist_ok=False)
    leaves = []
    for leaf, body in sorted(staged.items()):
        if leaf.endswith(".py"):
            compile(body, str(output / leaf), "exec")
            require(ANCESTOR.name.encode("ascii") not in body, "V743_OLD_DIRECT_PATH")
        path = output / leaf
        with path.open("xb") as out:
            require(out.write(body) == len(body), "V743_STAGE_WRITE")
        leaves.append({"path": str(path), "protected_target": str(SUCCESSOR / leaf), "bytes": len(body),
                       "sha256": digest(body), "ancestor_sha256": previous.get(leaf)})
    with (HERE / "candidate_source_set.json").open("x", encoding="utf-8", newline="\n") as out:
        json.dump({"state": "V743_EXACT_CANDIDATE_SOURCE_SET_ONLY", "ancestor": str(ANCESTOR),
                   "future_root": str(SUCCESSOR), "leaves": leaves, "formal_loader_enabled": False,
                   "protected_writes": 0, "formal_R56_starts": 0}, out, ensure_ascii=False, indent=2)
        out.write("\n")
    print(json.dumps({"source_count": len(leaves), "body_bytes": sum(row["bytes"] for row in leaves),
                      "unchanged": sum(row["sha256"] == row["ancestor_sha256"] for row in leaves)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
