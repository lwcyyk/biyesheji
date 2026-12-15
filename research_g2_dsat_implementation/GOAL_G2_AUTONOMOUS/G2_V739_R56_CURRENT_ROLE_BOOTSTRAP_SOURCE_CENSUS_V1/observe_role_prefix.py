"""Observe exact V619 initialization while the original fixture process is live."""

import base64
from concurrent.futures import ThreadPoolExecutor
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
CODE = Path(r"D:\G2-CC02-FormalHostCode-V1")
PYTHON = CODE / "G2_R56_PY312_V2" / "python.exe"
LOADER = CODE / "G2_R56_DIRECT_SOURCE_V619" / "direct_loader.py"
LOADER_BYTES = 6342
LOADER_SHA = "7e256fc794d08beffdbd5b0208971a0808416348db00e5b7268519342608ea19"
PYTHON_SHA = "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
ROLES = ("ROOT", "H", "L", "W")
CAP = 65536

# Keep outer inventory imports out of the protected 3.12 process's footprint.
PREFIX = r"""
import sys
from _sha2 import sha256

role, loader_path, size, digest = sys.argv[1:]
opened = []
def readonly(event, args):
    if event in ('subprocess.Popen', 'os.system', 'os.remove', 'os.rename', 'os.mkdir', 'os.rmdir'):
        raise RuntimeError('PREFIX_OBSERVATION_SIDE_EFFECT')
    if event == 'open':
        path, mode, flags = args
        if type(flags) is int and flags & (3 | 256 | 512 | 1024):
            raise RuntimeError('PREFIX_OBSERVATION_OPEN_ACCESS')
        if type(path) is str and path.lower().endswith(('.py', '.pyc', '.pyd', '.dll', '._pth')):
            if len(opened) == 512:
                raise RuntimeError('PREFIX_OPEN_CAP')
            opened.append(path)

sys.addaudithook(readonly)
with open(loader_path, 'rb', buffering=0) as source:
    body = source.read(int(size) + 1)
if len(body) != int(size) or sha256(body).hexdigest() != digest:
    raise RuntimeError('PREFIX_ORIGINAL_LOADER_CHANGED')
globals_for_loader = {'__name__': '_r56_observed_loader', '__file__': loader_path}
exec(compile(body, loader_path, 'exec'), globals_for_loader)
if globals_for_loader['_QUALIFIED_LOADER_READY'] is not False:
    raise RuntimeError('PREFIX_EXPECTED_FORMAL_GATE_CLOSED')
target, charge = globals_for_loader['prepare'](role)
target.runtime()
if globals_for_loader['_QUALIFIED_LOADER_READY'] is not False:
    raise RuntimeError('PREFIX_FORMAL_GATE_CHANGED')
origins = []
for name, module in tuple(sys.modules.items()):
    path = getattr(module, '__file__', None)
    cache = getattr(module, '__cached__', None)
    if type(path) is str and target.os.path.isabs(path):
        origins.append({'module': name, 'path': path,
                        'existing_cache': cache if type(cache) is str and target.os.path.isfile(cache) else None})
payload = {'phase':'PREFIX_READY', 'role':role, 'formal_loader_enabled':False,
           'named_loader_charge':charge, 'origins':origins, 'explicit_or_audit_opens':opened,
           'physical_interpreter':sys.executable, 'role_path':target.__file__}
message = target.json.dumps(payload, ensure_ascii=True, separators=(',', ':')).encode('ascii') + b'\n'
if len(message) > 65536 or sys.stdout.buffer.write(message) != len(message):
    raise RuntimeError('PREFIX_REPORT_BOUND')
sys.stdout.buffer.flush()
if sys.stdin.buffer.read(1) != b'X':
    raise RuntimeError('PREFIX_RELEASE')
"""


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


DLL = ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll", use_last_error=True)
H = wintypes.HANDLE
D = wintypes.DWORD
P = ctypes.c_void_p


def bind(name, result, *args):
    method = getattr(DLL, name)
    method.restype, method.argtypes = result, args
    return method


get_pid = bind("GetProcessId", D, H)
get_times = bind("GetProcessTimes", wintypes.BOOL, H, P, P, P, P)
get_job = bind("IsProcessInJob", wintypes.BOOL, H, H, P)
wait = bind("WaitForSingleObject", D, H, D)
enum_modules = bind("K32EnumProcessModulesEx", wintypes.BOOL, H, P, D, P, D)
module_name = bind("K32GetModuleFileNameExW", D, H, H, P, D)


def native(ok, meaning):
    if not ok:
        raise ctypes.WinError(ctypes.get_last_error(), meaning)


def birth(original):
    created, ended, kernel, user = [ctypes.c_ulonglong() for _ in range(4)]
    native(get_times(original, *(ctypes.byref(item) for item in (created, ended, kernel, user))), "prefix times")
    pid = get_pid(original)
    native(pid, "prefix PID")
    return {"pid": pid, "created": str(created.value), "exited": str(ended.value)}


def mapped(original):
    mods = (H * 256)()
    used = D()
    native(enum_modules(original, mods, ctypes.sizeof(mods), ctypes.byref(used), 3), "prefix module enumeration")
    width = ctypes.sizeof(H)
    need(0 < used.value <= ctypes.sizeof(mods) and used.value % width == 0, "PREFIX_MODULE_COUNT")
    rows = []
    for handle in mods[:used.value // width]:
        name = ctypes.create_unicode_buffer(1024)
        size = module_name(original, handle, name, len(name))
        native(size, "prefix image path")
        need(size < len(name) - 1, "PREFIX_IMAGE_PATH_TRUNCATED")
        rows.append(name.value)
    need(len(set(path.casefold() for path in rows)) == len(rows), "PREFIX_IMAGE_ALIAS")
    return rows


def peek_read(stream):
    out = stream.read(CAP + 1)
    need(len(out) <= CAP and stream.read(1) == b"", "PREFIX_STREAM_LIMIT")
    return out


def probe(role):
    args = [str(PYTHON), "-I", "-S", "-B", "-u", "-X", "utf8", "-c", PREFIX,
            role, str(LOADER), str(LOADER_BYTES), LOADER_SHA]
    p = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         creationflags=8, close_fds=True, cwd=str(PYTHON.parent))
    original = int(p._handle)
    started = birth(original)
    need(started["pid"] == p.pid and started["exited"] == "0", "PREFIX_START_ORIGINAL")
    first = b""
    row = {"role": role, "birth": started, "state": "UNKNOWN_NO_RETRY"}
    with ThreadPoolExecutor(max_workers=2) as pool:
        first_line = pool.submit(p.stdout.readline, CAP + 1)
        errors = pool.submit(peek_read, p.stderr)
        try:
            first = first_line.result(timeout=8)
            need(0 < len(first) <= CAP and first.endswith(b"\n"), "PREFIX_FRAME_EOF_OR_WIDTH")
            ready = json.loads(first)
            need(ready["phase"] == "PREFIX_READY" and ready["role"] == role and not ready["formal_loader_enabled"],
                 "PREFIX_READY_SCOPE")
            need(Path(ready["physical_interpreter"]) == PYTHON, "PREFIX_INTERPRETER")
            need(birth(original) == started and wait(original, 0) == 258, "PREFIX_LIVE_BEFORE_IMAGES")
            job = wintypes.BOOL()
            native(get_job(original, None, ctypes.byref(job)), "prefix Job membership")
            row["images"] = mapped(original)
            need(birth(original) == started and wait(original, 0) == 258, "PREFIX_LIVE_AFTER_IMAGES")
            row["in_Job_at_window"] = bool(job.value)
            row["prefix"] = ready
            need(p.stdin.write(b"X") == 1, "PREFIX_PARENT_RELEASE")
        except Exception as error:
            row["issue"] = type(error).__name__ + ":" + str(error)[:256]
        finally:
            p.stdin.close()
        p.wait(timeout=9)
        if not first:
            first = first_line.result(timeout=2)
        tail = peek_read(p.stdout)
        stderr = errors.result(timeout=2)
    stopped = birth(original)
    need(wait(original, 0) == 0 and stopped["created"] == started["created"] and stopped["pid"] == p.pid
         and int(stopped["exited"]) > int(started["created"]), "PREFIX_TRUE_TERMINAL")
    p.stdout.close()
    p.stderr.close()
    p._handle.Close()
    row.update(terminal=stopped, original_close_returned=True, exit_code=p.returncode,
               stdout_base64=base64.b64encode(first + tail).decode("ascii"),
               stderr_base64=base64.b64encode(stderr).decode("ascii"), stdout_EOF=True, stderr_EOF=True)
    if "issue" not in row and p.returncode == 0 and not tail and not stderr:
        row["state"] = "PASS_FROZEN_PREFIX_ONLY"
    return row


def create(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(value, out, ensure_ascii=False, indent=2)
        out.write("\n")


if __name__ == "__main__":
    need(sha256(PYTHON.read_bytes()).hexdigest() == PYTHON_SHA, "PREFIX_PYTHON_PIN")
    need(sha256(LOADER.read_bytes()).hexdigest() == LOADER_SHA, "PREFIX_LOADER_PIN")
    result_path = HERE / "role_prefixes.actual.json"
    need(not result_path.exists(), "PREFIX_EXISTING_RESULT")
    create(HERE / "fixture.intent.json", {"scope": "Four independent ordinary prefix probes", "roles": ROLES,
                                          "formal_role_starts": 0, "automatic_retries": 0})
    rows = [probe(role) for role in ROLES]
    passed = all(row["state"] == "PASS_FROZEN_PREFIX_ONLY" for row in rows)
    result = {"state": "PASS_CURRENT_V619_PREFIX_CENSUS_ONLY" if passed else "UNKNOWN_NO_RETRY",
              "scope": "At frozen prepare(runtime) before role main. Live image paths observed via the original process. No live image backing comparison was issued here.",
              "ordinary_prefix_processes": len(rows), "formal_R56_starts": 0, "protected_writes": 0,
              "basename_alias_policy": "Preserve literal observations, compare using normalized Windows path in analysis.",
              "rows": rows}
    create(result_path, result)
    print(json.dumps({"state": result["state"], "roles": {row["role"]: row["state"] for row in rows}}, ensure_ascii=False))
    if not passed:
        raise SystemExit(2)
