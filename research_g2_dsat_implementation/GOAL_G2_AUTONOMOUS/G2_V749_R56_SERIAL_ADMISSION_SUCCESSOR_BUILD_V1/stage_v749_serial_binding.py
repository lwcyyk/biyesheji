"""Rebind V746's staged build to the measured V748 serial consumer."""

import ast
from hashlib import sha256
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PAST = ROOT / "G2_V746_R56_SUSPENDED_CHILD_STARTUP_WIRING_V1"
SERIAL = ROOT / "G2_V748_R56_SERIAL_IMAGE_FIXED_ACCESS_ABI_V1" / "serial_image_consumer.py"
CODE = Path(r"D:\G2-CC02-FormalHostCode-V1")
OLD = "G2_R56_DIRECT_SOURCE_V746"
NEW = "G2_R56_DIRECT_SOURCE_V749"


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def digest(raw):
    return sha256(raw).hexdigest()


def main():
    plan_raw = (PAST / "candidate_source_set.json").read_bytes()
    need(digest(plan_raw) == "a3379256a19608bf3f297a5bb42f991e5a47c45944a5892f89e59aadcb662d8b", "V749_ANCESTOR_PLAN")
    plan = json.loads(plan_raw)
    need(plan["state"] == "V746_SUSPENDED_DESCENDANT_STAGED_ONLY" and not plan["formal_loader_enabled"],
         "V749_ANCESTOR_SCOPE")
    files, old_digests = {}, {}
    for row in plan["files"]:
        path = Path(row["path"])
        raw = path.read_bytes()
        need((len(raw), digest(raw)) == (row["bytes"], row["sha256"]), "V749_ANCESTOR_BYTES")
        old_digests[path.name] = row["sha256"]
        if path.suffix == ".py":
            raw = raw.replace(OLD.encode("ascii"), NEW.encode("ascii"))
        files[path.name] = raw
    for leaf in ("trusted_h.py", "targeted_validator.py"):
        raw = files[leaf]
        need(raw.count(b"'held_image_consumer.py'") == 1, "V749_COMPONENT_PATH")
        files[leaf] = raw.replace(b"'held_image_consumer.py'", b"'serial_image_consumer.py'")
    old_validator = old_digests["targeted_validator.py"].encode("ascii")
    need(files["trusted_h.py"].count(old_validator) == 1, "V749_H_VALIDATOR_BOUND")
    files["trusted_h.py"] = files["trusted_h.py"].replace(old_validator, digest(files["targeted_validator.py"]).encode("ascii"))
    removed = files.pop("held_image_consumer.py")
    need(bool(removed), "V749_PREVIOUS_MAPPER")
    files["serial_image_consumer.py"] = SERIAL.read_bytes()
    need(digest(files["serial_image_consumer.py"]) == "e1f143c0961a0ee1f4e63889990e6b51a3a26743508c86730aa5b88bc1108ebf",
         "V749_V748_SERIAL_BYTES")
    files["shared_runtime_startup.py"] = (HERE / "shared_runtime_startup.py").read_bytes()

    loader = files["direct_loader.py"].decode("utf-8")
    node = next(item for item in ast.parse(loader).body if isinstance(item, ast.Assign)
                and any(isinstance(ref, ast.Name) and ref.id == "_SPECS" for ref in item.targets))
    prior_specs = ast.literal_eval(node.value)
    new_specs = {}
    for key, (leaf, _size, _hash) in prior_specs.items():
        if leaf == "held_image_consumer.py":
            key, leaf = "serial_image_consumer", "serial_image_consumer.py"
        new_specs[key] = (leaf, len(files[leaf]), digest(files[leaf]))
    loader, changed = re.subn(r"^_SPECS = .*$", "_SPECS = " + repr(new_specs), loader, flags=re.M)
    need(changed == 1 and loader.count('mapper = _load_code("held_image_consumer", "held_image_consumer", charge)') == 1,
         "V749_LOADER_CHANGE_SCOPE")
    loader = loader.replace('mapper = _load_code("held_image_consumer", "held_image_consumer", charge)',
                            'mapper = _load_code("serial_image_consumer", "serial_image_consumer", charge)')
    need("_QUALIFIED_LOADER_READY = False" in loader and "held_image_consumer" not in loader, "V749_FORMAL_GATE")
    files["direct_loader.py"] = loader.encode("utf-8")
    out = HERE / "STAGED"
    out.mkdir()
    records = []
    for leaf, raw in sorted(files.items()):
        path = out / leaf
        if leaf.endswith(".py"):
            compile(raw, str(path), "exec")
            need(OLD.encode("ascii") not in raw, "V749_OLD_PROTECTED_PATH")
        with path.open("xb") as f:
            need(f.write(raw) == len(raw), "V749_STAGE_WRITE")
        records.append({"path": str(path), "future_path": str(CODE / NEW / leaf), "bytes": len(raw), "sha256": digest(raw)})
    with (HERE / "candidate_source_set.json").open("x", encoding="utf-8", newline="\n") as f:
        json.dump({"state": "V749_SERIAL_BINDING_STAGED_ONLY", "files": records,
                   "formal_loader_enabled": False, "formal_R56_starts": 0, "protected_writes": 0}, f,
                  ensure_ascii=False, indent=2)
        f.write("\n")
    print(json.dumps({"files": len(records), "bytes": sum(row["bytes"] for row in records)}))


if __name__ == "__main__":
    main()
