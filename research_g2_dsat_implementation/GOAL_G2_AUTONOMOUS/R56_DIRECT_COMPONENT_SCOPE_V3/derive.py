"""Build isolated exact-path admission candidates; publication stays separate."""
import ast
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
goal = here.parent
source = goal / "R56_DIRECT_REBIND_COMPONENT_V2"
expected = {
    "root_provider.py": "82c9d064306f85fcf6af8761ca764e54b154f4cb607e06e51192a275c4f6cdd8",
    "trusted_h.py": "a0dc2ea1324026b1a2c8358cc411ce00b4282cc1866777aa11ffad896c82c17e",
    "targeted_validator.py": "249deed5d325acf40d5ea464001c1fdb11e5af03afb88bf7ae910bd864fca64e",
}
old_root = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V2"
new_root = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V3"
assert not Path(new_root).exists()
leaves = ("direct_loader.py", "g2_platform_abi.cp312-win_amd64.pyd", "r56_direct_memory.py",
          "r56_descriptor.py", "file_facade.py", "process_facade.py", "r56_native_direct.py",
          "h_bootstrap_direct.py", "root_bootstrap_direct.py", "directory_recovery.py",
          "file_bridge_v2.py", "direct_sdk.py", "driver_import_guard.py")
assert len(leaves) == len(set(leaves)) == 13

def replace_once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new, 1)

def write(name, data):
    with (here / name).open("xb") as fp:
        fp.write(data)

results = {}
for name in ("targeted_validator.py", "trusted_h.py", "root_provider.py"):
    raw = (source / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected[name]
    text = raw.decode("utf-8").replace("\r\n", "\n")
    text = replace_once(text, old_root, new_root)
    if name in ("targeted_validator.py", "trusted_h.py"):
        insert = "DIRECT_COMPONENT_PATHS = frozenset(R56_ROOT + '\\\\' + leaf for leaf in " + repr(leaves) + ")\n"
        text = replace_once(text, 'ROOT_PROVIDER_PATH = R56_ROOT + r"\\root_provider.py"\n',
                            'ROOT_PROVIDER_PATH = R56_ROOT + r"\\root_provider.py"\n' + insert)
    if name == "targeted_validator.py":
        old = "fixed = str(path) in (SELF, DRIVER, RUNNER, SUPERVISOR, PYTHON, PROTECTION_SDK, ROOT_PROVIDER_PATH)"
        text = replace_once(text, old, old + " or str(path) in DIRECT_COMPONENT_PATHS")
    elif name == "trusted_h.py":
        old = 'require(anchor is not None or str(path) in (SELF, VALIDATOR, DRIVER, RUNNER, SUPERVISOR, PYTHON, PROTECTION_SDK, ROOT_PROVIDER_PATH),'
        new = 'require(anchor is not None or str(path) in (SELF, VALIDATOR, DRIVER, RUNNER, SUPERVISOR, PYTHON, PROTECTION_SDK, ROOT_PROVIDER_PATH) or str(path) in DIRECT_COMPONENT_PATHS,'
        text = replace_once(text, old, new)
        text = replace_once(text, expected["targeted_validator.py"], results["targeted_validator.py"]["sha256"])
    ast.parse(text)
    data = text.encode("utf-8")
    write(name, data)
    results[name] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
                     "input_sha256": expected[name], "future_path": new_root + "\\" + name}

record = {"schema": "r56-direct-component-scope-candidate/1", "state": "CANDIDATE_ONLY",
          "future_namespace_absent_at_build": True, "future_namespace": new_root,
          "component_leaves": list(leaves), "sources": results, "formal_native_starts": 0,
          "scope_limit": "exact path eligibility only; content pinning and protected custody remain required; child commands still require loader integration"}
write("build_actual.json", (json.dumps(record, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
print(json.dumps({"state": record["state"], "sources": results}, ensure_ascii=True))
