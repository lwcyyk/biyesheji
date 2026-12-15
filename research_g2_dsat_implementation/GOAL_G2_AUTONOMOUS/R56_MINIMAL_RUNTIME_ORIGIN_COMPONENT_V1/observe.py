"""Run only the published H/L runtime import statements under isolated Python."""
import ast
import ctypes
import hashlib
import json
import os
import subprocess
from ctypes import wintypes as w
from pathlib import Path

here = Path(__file__).resolve().parent
python = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe")
root = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V3")
items = [("H", root / "trusted_h.py", "46c5abc1d87bbeb897619d65077b6f4c421bef187c9c72202c465f172811dece"),
         ("L", root / "targeted_validator.py", "49362c149d65b9c2179baa585b2af761b9c11e8e1791e99444eefd0acc5e0faf")]
journal, output = here / "outer.journal.jsonl", here / "outer.json"
assert not journal.exists() and not output.exists()
assert hashlib.sha256(python.read_bytes()).hexdigest() == "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
stream = journal.open("xb", buffering=0)


def log(row):
    raw = (json.dumps(row, separators=(",", ":")) + "\n").encode()
    assert stream.write(raw) == len(raw)
    os.fsync(stream.fileno())


kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.GetProcessTimes.argtypes = [w.HANDLE] + [ctypes.POINTER(w.FILETIME)] * 4
kernel.GetProcessTimes.restype = w.BOOL


def times(handle):
    values = [w.FILETIME() for _ in range(4)]
    if not kernel.GetProcessTimes(handle, *(ctypes.byref(item) for item in values)):
        raise ctypes.WinError(ctypes.get_last_error())
    return [str(item.dwLowDateTime | item.dwHighDateTime << 32) for item in values[:2]]


rows = []
for role, source, expected in items:
    raw = source.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected
    tree = ast.parse(raw)
    runtime = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "runtime")
    imports = [node for node in runtime.body if isinstance(node, (ast.Import, ast.ImportFrom))]
    assert imports
    code = ast.unparse(ast.Module(body=imports, type_ignores=[])) + "\n" + '''
rows=[]
for name,module in sorted(tuple(sys.modules.items())):
 path=getattr(module,"__file__",None)
 if isinstance(path,str) and os.path.isabs(path) and not os.path.exists(path):
  rows.append({"name":name,"file":path,"spec_origin":getattr(getattr(module,"__spec__",None),"origin",None)})
print(json.dumps({"state":"PASS_IMPORT_STATEMENTS","missing_file_origins":rows,"formal_native_starts":0},separators=(",",":")))
'''
    log({"stage": "CREATE_INTENT", "role": role})
    process = subprocess.Popen([str(python), "-I", "-S", "-B", "-X", "utf8", "-c", code],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=str(here))
    born, _ = times(process._handle)
    log({"stage": "ORIGINAL_HELD", "role": role, "pid": process.pid, "created": born})
    out, err = process.communicate()
    again, ended = times(process._handle)
    assert born == again and int(ended) >= int(born) > 0
    for suffix, data in (("stdout.raw", out), ("stderr.raw", err)):
        with (here / (role + "." + suffix)).open("xb", buffering=0) as file:
            file.write(data)
            os.fsync(file.fileno())
    row = {"role": role, "pid": process.pid, "created": born, "exited": ended, "exit_code": process.returncode,
           "stdout_sha256": hashlib.sha256(out).hexdigest(), "stderr_sha256": hashlib.sha256(err).hexdigest(),
           "stdout_eof": process.stdout.closed, "stderr_eof": process.stderr.closed}
    try:
        row["actual"] = json.loads(out)
    except (UnicodeError, json.JSONDecodeError):
        row["actual"] = {"state": "UNKNOWN"}
    row["state"] = "PASS" if process.returncode == 0 and not err and row["actual"].get("state") == "PASS_IMPORT_STATEMENTS" else "FAIL_OR_UNKNOWN"
    process._handle.Close()
    row["original_process_handle_close_returned"] = True
    rows.append(row)
    log({"stage": "TERMINAL", "role": role, "state": row["state"]})
    if row["state"] != "PASS":
        break
result = {"schema": "r56-minimal-runtime-origin/1", "state": "PASS" if len(rows) == 2 and all(x["state"] == "PASS" for x in rows) else "FAIL_OR_UNKNOWN",
          "rows": rows, "formal_native_starts": 0, "automatic_reruns": 0}
with output.open("xb", buffering=0) as file:
    file.write(json.dumps(result, indent=2).encode())
    os.fsync(file.fileno())
stream.close()
print(json.dumps({"state": result["state"], "rows": len(rows)}, separators=(",", ":")))
