"""Derive isolated ROOT/H/L candidates for one future protected namespace."""
import ast
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
TARGET = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V1"
old_target = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V3"
assert not Path(TARGET).exists()
sources = {
    "root_provider.py": (GOAL / "R56_DIRECT_ROOT_COMPONENT_V5" / "root_provider_direct_candidate.py", "537e2b7e3ea67e0b91655c34b858df9fda055c5b583eb5a96848f7be2b95502f"),
    "trusted_h.py": (GOAL / "R56_DIRECT_HL_CANDIDATES_V2" / "h_direct_candidate.py", "d26941ac3aeafedd4dab08c3fa73a04dc715dad540a48698bc0f8fed7072dff8"),
    "targeted_validator.py": (GOAL / "R56_DIRECT_HL_CANDIDATES_V2" / "l_direct_candidate.py", "7bf8c6c5d365dd5d2b5a49a226f806dfdeb4facc3ba2014ee90ee8cd7e32fe1c"),
}
raw = {}
for name, (path, expected) in sources.items():
    raw[name] = path.read_bytes()
    assert hashlib.sha256(raw[name]).hexdigest() == expected
    assert raw[name].count(old_target.encode("utf-8")) == 1
old_leaf_sha = "49362c149d65b9c2179baa585b2af761b9c11e8e1791e99444eefd0acc5e0faf"
result = {}
for name in ("targeted_validator.py", "trusted_h.py", "root_provider.py"):
    new = raw[name].replace(old_target.encode("utf-8"), TARGET.encode("utf-8"), 1)
    if name == "trusted_h.py":
        assert new.count(old_leaf_sha.encode("ascii")) == 1
        new = new.replace(old_leaf_sha.encode("ascii"), result["targeted_validator.py"]["sha256"].encode("ascii"), 1)
    ast.parse(new)
    with (HERE / name).open("xb") as fp:
        fp.write(new)
    result[name] = {"bytes": len(new), "sha256": hashlib.sha256(new).hexdigest(),
                    "future_path": TARGET + "\\" + name,
                    "source_sha256": sources[name][1]}
record = {"schema": "r56-direct-rebind-candidate/1", "state": "CANDIDATE_ONLY",
          "target_namespace": TARGET, "target_absent_at_build": True,
          "sources": result, "formal_native_starts": 0,
          "scope_limit": "isolated candidate; no protected publication, trusted loader or formal run"}
with (HERE / "build_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps(record, ensure_ascii=True))
