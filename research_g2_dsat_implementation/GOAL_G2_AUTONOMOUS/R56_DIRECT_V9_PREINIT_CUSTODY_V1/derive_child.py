"""Add actual module-origin coverage to the prior V9 mapping child."""
import ast
import hashlib
from pathlib import Path

here = Path(__file__).resolve().parent
source = here.parent / "R56_DIRECT_V9_FOUR_ROLE_MAPPING_V1" / "child_loader.py"
raw = source.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "d1b236e62d845fba3eab79811f37121b5d63a5043cc3f0ab03814b07774f3a48"
text = raw.decode("utf-8")
old = 'sections = json.loads(wire)["sections"]\n'
new = '''manifest = json.loads(wire)
sections = manifest["sections"]
source_paths = {str(Path(value)).casefold() for value in manifest["source_paths"]}
'''
assert text.count(old) == 1
text = text.replace(old, new, 1)
old = 'assert negative == 0xC00000D4\nresult = {'
new = '''assert negative == 0xC00000D4
origins, frozen, relative, missing, existing_caches = [], [], [], [], []
for name, module in tuple(sys.modules.items()):
    if module is None:
        continue
    origin = getattr(module, "__file__", None)
    spec = getattr(module, "__spec__", None)
    kind = getattr(spec, "origin", None)
    if not isinstance(origin, str) or not origin:
        continue
    if kind in ("built-in", "frozen"):
        frozen.append({"module": name, "declared_file": origin, "origin_kind": kind})
        continue
    if not Path(origin).is_absolute():
        relative.append({"module": name, "path": origin})
        continue
    path = str(Path(origin))
    origins.append({"module": name, "path": path})
    if path.casefold() not in source_paths:
        missing.append({"module": name, "path": path})
    cache = getattr(module, "__cached__", None)
    if isinstance(cache, str) and Path(cache).is_absolute() and os.path.exists(cache):
        existing_caches.append({"module": name, "path": cache, "held": str(Path(cache)).casefold() in source_paths})
coverage = {"origins": origins, "frozen_or_builtin": frozen, "relative_origins": relative,
            "unheld_origins": missing, "existing_caches": existing_caches,
            "source_path_count": len(source_paths)}
print(json.dumps({"phase": "ORIGIN_COVERAGE", "coverage": coverage}, ensure_ascii=True), flush=True)
assert not missing and not relative and all(row["held"] for row in existing_caches)
result = {'''
assert text.count(old) == 1
text = text.replace(old, new, 1)
old = '          "ctypes_loaded": False, "formal_native_starts": 0,\n'
new = '          "module_source_coverage": coverage, "ctypes_loaded": False, "formal_native_starts": 0,\n'
assert text.count(old) == 1
text = text.replace(old, new, 1)
ast.parse(text)
with (here / "child_loader.py").open("x", encoding="utf-8", newline="\n") as fp:
    fp.write(text)
print("CHILD_DERIVED_AST_PASS")
