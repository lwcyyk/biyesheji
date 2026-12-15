"""Add compression imports and 19-section checks to the V308 source probe."""
import ast
import hashlib
from pathlib import Path

here = Path(__file__).resolve().parent
source = here.parent / "R56_DIRECT_V9_PREINIT_CUSTODY_V1" / "child_loader.py"
raw = source.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "e86756396c6891d50611618c6e1897f3cb8e3fe92127065029549189dd9de0ad"
text = raw.decode("utf-8")

def once(old, new):
    global text
    assert text.count(old) == 1, old[:100]
    text = text.replace(old, new, 1)

once('assert "ctypes" not in sys.modules\n\ndef call(op, *args):',
     'import shutil\nimport bz2\nimport lzma\nassert "ctypes" not in sys.modules\n\ndef call(op, *args):')
once('len(sections) == 17 and len({row["path"].casefold() for row in sections}) == 17',
     'len(sections) == 19 and len({row["path"].casefold() for row in sections}) == 19')
once('wire = sys.stdin.buffer.readline(32769)\n',
     'print(json.dumps({"phase": "IMAGE_CENSUS", "images": images}, ensure_ascii=True), flush=True)\nwire = sys.stdin.buffer.readline(32769)\n')
once('ordinary child; code initialization occurs before image comparison; full custody and work remain unproved',
     'import-only child with compression modules; no W workload or formal admission')
tree = ast.parse(text)
assert not any(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "exercise" for n in ast.walk(tree))
with (here / "child_loader.py").open("x", encoding="utf-8", newline="\n") as fp:
    fp.write(text)
print("EXPANDED_CHILD_DERIVED_AST_PASS")
