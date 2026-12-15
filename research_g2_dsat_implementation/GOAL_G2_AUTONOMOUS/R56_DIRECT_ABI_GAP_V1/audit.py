"""Static lower-bound inventory of R56 API names absent from existing ABI."""
import ast
import hashlib
import json
import os
import re
from pathlib import Path

here = Path(__file__).resolve().parent
root = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V3")
sdk_path = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
abi_path = Path(r"D:\毕业设计\auth-lifecycle\native\g2_platform_abi.c")
expected = {"root_provider.py": "e8de7eb6b18f6123715f3e5a06dd9a04ddbea99794fd79797b9e51f9dc15cff2",
            "trusted_h.py": "46c5abc1d87bbeb897619d65077b6f4c421bef187c9c72202c465f172811dece",
            "targeted_validator.py": "49362c149d65b9c2179baa585b2af761b9c11e8e1791e99444eefd0acc5e0faf"}
trees = {}
for name, digest in expected.items():
    raw = (root / name).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == digest
    trees[name] = ast.parse(raw)
sdk_raw = sdk_path.read_bytes()
assert hashlib.sha256(sdk_raw).hexdigest() == "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d"
sdk_tree = ast.parse(sdk_raw)
abi_raw = abi_path.read_bytes()
match = re.search(rb"static const char \*names\[API_COUNT\] = \{(.*?)\};", abi_raw, re.S)
assert match
abi = {name.decode() for name in re.findall(rb'"([A-Za-z0-9_]+)"', match.group(1))}
assert len(abi) == 41

native_rows = []
for name in ("trusted_h.py", "targeted_validator.py"):
    cls = next(node for node in trees[name].body if isinstance(node, ast.ClassDef) and node.name == "Native")
    init = next(node for node in cls.body if isinstance(node, ast.FunctionDef) and node.name == "__init__")
    signatures = next(node.value for node in ast.walk(init) if isinstance(node, ast.Assign) and
                      any(isinstance(target, ast.Name) and target.id == "signatures" for target in node.targets))
    names = {key.value for key in signatures.keys if isinstance(key, ast.Constant)}
    native_rows.append({"source": name, "declared_names": sorted(names), "count": len(names),
                        "missing_by_name": sorted(names - abi)})
    assert len(names) == 25 and not names - abi

protection = next(node for node in trees["root_provider.py"].body
                  if isinstance(node, ast.ClassDef) and node.name == "Protection")
direct = {node.attr for node in ast.walk(protection) if isinstance(node, ast.Attribute) and
          isinstance(node.value, ast.Attribute) and isinstance(node.value.value, ast.Name) and
          node.value.value.id == "self" and node.value.attr == "api"}
win32 = next(node for node in sdk_tree.body if isinstance(node, ast.ClassDef) and node.name == "Win32")
methods = {node.name: node for node in win32.body if isinstance(node, ast.FunctionDef)}
pending = list(direct & methods.keys()) + ["source_end_identity"]
visited, native = set(), set()
while pending:
    name = pending.pop()
    if name in visited:
        continue
    visited.add(name)
    for node in ast.walk(methods[name]):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and
                isinstance(node.func.value, ast.Name) and node.func.value.id == "self"):
            target = node.func.attr
            if target in methods and target not in visited:
                pending.append(target)
            elif target not in methods:
                native.add(target)
native |= {name for name in direct if name in abi}
missing = sorted(native - abi)
expected_missing = sorted(("AccessCheck", "ConvertSidToStringSidW", "ConvertStringSecurityDescriptorToSecurityDescriptorW",
                           "DuplicateTokenEx", "FlushFileBuffers", "GetSecurityDescriptorControl",
                           "GetSecurityDescriptorOwner", "LocalFree"))
assert missing == expected_missing
direct_extra = ["NtCreateFile", "NtQueryObject", "SetFilePointerEx"]
root_text = (root / "root_provider.py").read_text(encoding="utf-8")
assert all(name in root_text and name not in abi for name in direct_extra)
result = {"schema": "r56-existing-abi-gap/1", "state": "STATIC_NAMED_LOWER_BOUND",
          "abi_names": 41, "abi_source_sha256": hashlib.sha256(abi_raw).hexdigest(),
          "native_signature_rows": native_rows, "protection_direct_attributes": sorted(direct),
          "sdk_methods_traversed": sorted(visited), "sdk_native_calls_found": sorted(native),
          "missing_sdk_native_names": missing, "missing_direct_root_names": direct_extra,
          "distinct_missing_named_lower_bound": len(set(missing + direct_extra)),
          "limitations": ["name presence does not prove ABI, output-buffer, error or ownership equivalence",
                          "static traversal may miss dynamic calls and other SDK or branch requirements",
                          "ctypes structures, native DLL dependencies, R1-R8 and timing remain unresolved"],
          "formal_native_starts": 0}
with (here / "actual.json").open("x", encoding="utf-8", newline="\n") as stream:
    json.dump(result, stream, indent=2)
    stream.flush()
    os.fsync(stream.fileno())
print(json.dumps({"state": result["state"], "abi_names": len(abi), "H_L_native_names": 25,
                  "missing_sdk": missing, "missing_direct": direct_extra,
                  "missing_lower_bound": result["distinct_missing_named_lower_bound"]}, separators=(",", ":")))
