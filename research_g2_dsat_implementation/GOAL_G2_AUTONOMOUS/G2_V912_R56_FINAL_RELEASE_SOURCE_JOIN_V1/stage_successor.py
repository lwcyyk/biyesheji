"""Stage the already-tested final-release overlay over the closed V903 set."""

import ast
from hashlib import sha256
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
CODE = Path(r"D:\G2-CC02-FormalHostCode-V1")
OLD, NEW = "G2_R56_DIRECT_SOURCE_V903", "G2_R56_DIRECT_SOURCE_V912"
V903 = BASE / "G2_V903_R56_ROOT_RUNTIME_PIN_REUSE_V1/candidate_source_set.json"
V825 = BASE / "G2_V825_R56_CHAIN_ISSUER_ABI_REBIND_V1/fixture.dependencies.json"


def digest(data):
    return sha256(data).hexdigest()


def exact(path, checksum, maximum):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(maximum + 1)
    assert len(raw) <= maximum and digest(raw) == checksum, path
    return raw


def literal(raw, name):
    match = next(node for node in ast.parse(raw).body if isinstance(node, ast.Assign)
                 and any(isinstance(key, ast.Name) and key.id == name for key in node.targets))
    return ast.literal_eval(match.value)


def object_ref(path, data):
    return {"path": str(path), "bytes": len(data), "sha256": digest(data)}


def stage():
    base_raw = exact(V903, "8f1aec905029b2cabef18e258c491e509cbef39b21f352a22a0490bf1443810c", 16384)
    fixture_raw = exact(V825, "e07b07ac63075fa3680adc7853a37b0d2e6cba3d6ec286c8640912c00f73459d", 8192)
    original = json.loads(base_raw)
    assert original["formal_loader_enabled"] is False and original["formal_R56_starts"] == 0
    assert len(original["files"]) == 22
    old = {}
    for row in original["files"]:
        path, future = Path(row["path"]), Path(row["future_path"])
        assert path.parent == V903.parent / "STAGED" and future == CODE / OLD / path.name
        payload = exact(path, row["sha256"], row["bytes"])
        assert len(payload) == row["bytes"]
        old[path.name] = payload
    assert len(old) == len(original["files"]) and not (CODE / NEW).exists()

    next_files = {name: raw.replace(OLD.encode("ascii"), NEW.encode("ascii")) if name.endswith(".py") else raw
                  for name, raw in old.items()}
    overlay = json.loads(fixture_raw)["overlay"]
    assert set(overlay) == {"dual_origin_grant", "authenticated_serial_resolver", "shared_runtime_startup"}
    for tag, row in overlay.items():
        source = Path(row["path"])
        assert source.resolve(strict=True).is_relative_to(BASE) and source.name == tag + ".py"
        next_files[source.name] = exact(source, row["sha256"], row["bytes"])
        assert len(next_files[source.name]) == row["bytes"]

    earlier_validator = digest(old["targeted_validator.py"]).encode("ascii")
    assert next_files["trusted_h.py"].count(earlier_validator) == 1
    next_files["trusted_h.py"] = next_files["trusted_h.py"].replace(
        earlier_validator, digest(next_files["targeted_validator.py"]).encode("ascii"), 1)
    loader = next_files["direct_loader.py"]
    table = {key: (leaf, len(next_files[leaf]), digest(next_files[leaf]))
             for key, (leaf, _, _) in literal(loader, "_SPECS").items()}
    new_loader, count = re.subn(r"^_SPECS = .+$", "_SPECS = " + repr(table), loader.decode(), flags=re.M)
    assert count == 1 and literal(new_loader, "_SPECS") == table
    assert literal(new_loader, "_QUALIFIED_LOADER_READY") is False
    assert Path(literal(new_loader, "_ROOT")) == CODE / NEW
    next_files["direct_loader.py"] = new_loader.encode()

    changed = {name for name, raw in next_files.items() if raw != old[name]}
    assert changed == {"direct_loader.py", "root_provider.py", "targeted_validator.py", "trusted_h.py",
                       "dual_origin_grant.py", "authenticated_serial_resolver.py", "shared_runtime_startup.py"}
    for name, raw in next_files.items():
        if name.endswith(".py"):
            compile(raw, str(CODE / NEW / name), "exec", dont_inherit=True)
            assert OLD.encode() not in raw and all(digest(old[leaf]).encode() not in raw for leaf in changed)

    staged = HERE / "STAGED"
    staged.mkdir()
    rows = []
    for name, raw in sorted(next_files.items()):
        out = staged / name
        with out.open("xb") as stream:
            assert stream.write(raw) == len(raw)
        rows.append({**object_ref(out, raw), "future_path": str(CODE / NEW / name),
                     "ancestor_sha256": digest(old[name])})
    result = {"schema": "g2-v912-r56-final-release-staged/1", "state": "STAGED_CLOSED_SOURCE_SET_WITH_FINAL_RELEASE",
              "previous_candidate": object_ref(V903, base_raw), "overlay_provenance": object_ref(V825, fixture_raw),
              "overlay": overlay, "files": rows, "changed_files": sorted(changed),
              "formal_loader_enabled": False, "formal_R56_starts": 0, "protected_writes": 0}
    with (HERE / "candidate_source_set.json").open("x", encoding="utf-8", newline="\n") as output:
        json.dump(result, output, ensure_ascii=False, indent=2)
        output.write("\n")
    print(json.dumps({"state": result["state"], "files": len(rows), "body_bytes": sum(row["bytes"] for row in rows)}))


if __name__ == "__main__":
    stage()
