"""Stage a distinct read-only access probe against the actual nonformal guard."""
import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OLD = ROOT / "R56_NATIVE_GUARD_V19_GUARDED_BOUNDED_WRITE_V1"
NEW = ROOT / "R56_GUARD_LIVE_ACCESS_CONTROL_V1"
PROBE = ROOT / "R56_PROCESS_ACCESS_COMPARISON_V1" / "probe.py"
assert not NEW.exists()
locked = json.loads((ROOT / "R56_RECEIPT_BOUNDED_WRITER_LEDGER_V1.json").read_bytes())
for path in (OLD / "supervisor.py", OLD / "guard_fixture.exe", OLD / "build_actual.json",
             OLD / "child_payload.py.txt", OLD / "held_rows.json"):
    expected = next(row for row in locked["items"] if row["path"].casefold() == str(path).casefold())
    data = path.read_bytes()
    assert len(data) == expected["bytes"] and hashlib.sha256(data).hexdigest() == expected["sha256"]
probe_static = json.loads((PROBE.parent / "static_actual.json").read_bytes())
assert hashlib.sha256(PROBE.read_bytes()).hexdigest() == probe_static["source_sha256"]


def once(text, before, after):
    assert text.count(before) == 1, (before[:100], text.count(before))
    return text.replace(before, after, 1)


source = (OLD / "supervisor.py").read_text(encoding="utf-8")
probe_source = PROBE.read_text(encoding="utf-8")
tree = ast.parse(probe_source)
token_node = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "token_facts")
token_source = ast.get_source_segment(probe_source, token_node)
assert token_source
source = once(source, 'GUARD = HERE / "guard_fixture.exe"', 'GUARD = GOAL / "R56_NATIVE_GUARD_V19_GUARDED_BOUNDED_WRITE_V1" / "guard_fixture.exe"')
source = once(source, 'PAYLOAD = HERE / "child_payload.py.txt"', 'PAYLOAD = GOAL / "R56_NATIVE_GUARD_V19_GUARDED_BOUNDED_WRITE_V1" / "child_payload.py.txt"')
source = once(source, 'HELD_ROWS = HERE / "held_rows.json"', 'HELD_ROWS = GOAL / "R56_NATIVE_GUARD_V19_GUARDED_BOUNDED_WRITE_V1" / "held_rows.json"')
source = once(source, 'build = json.loads((HERE / "build_actual.json").read_text(encoding="utf-8"))',
              'build = json.loads((GOAL / "R56_NATIVE_GUARD_V19_GUARDED_BOUNDED_WRITE_V1" / "build_actual.json").read_text(encoding="utf-8"))')
source = once(source, 'r56-native-guard-v19-bounded-writer/1', 'r56-live-guard-access-control/1')
bindings = '''
kernel = k
advapi = ctypes.WinDLL("advapi32", use_last_error=True)
kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
kernel.OpenProcess.restype = wintypes.HANDLE
kernel.GetCurrentThread.restype = wintypes.HANDLE
kernel.LocalFree.argtypes = [ctypes.c_void_p]
kernel.LocalFree.restype = ctypes.c_void_p
advapi.OpenProcessToken.argtypes = [wintypes.HANDLE, wintypes.DWORD, ctypes.POINTER(wintypes.HANDLE)]
advapi.OpenProcessToken.restype = wintypes.BOOL
advapi.OpenThreadToken.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.BOOL, ctypes.POINTER(wintypes.HANDLE)]
advapi.OpenThreadToken.restype = wintypes.BOOL
advapi.GetTokenInformation.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD, ctypes.POINTER(wintypes.DWORD)]
advapi.GetTokenInformation.restype = wintypes.BOOL
advapi.ConvertSidToStringSidW.argtypes = [ctypes.c_void_p, ctypes.POINTER(wintypes.LPWSTR)]
advapi.ConvertSidToStringSidW.restype = wintypes.BOOL

def checked_close(handle):
    if not kernel.CloseHandle(handle):
        raise OSError(ctypes.get_last_error(), "ACCESS_PROBE_CLOSE_UNKNOWN")

''' + token_source + '''

def guard_access(pid, guard_handle):
    own = token_facts(kernel.GetCurrentProcess())
    other = token_facts(int(guard_handle))
    thread_token = wintypes.HANDLE()
    ctypes.set_last_error(0)
    has_thread_token = bool(advapi.OpenThreadToken(kernel.GetCurrentThread(), 8, True, ctypes.byref(thread_token)))
    thread_error = 0 if has_thread_token else ctypes.get_last_error()
    if has_thread_token:
        checked_close(thread_token)
    if has_thread_token or thread_error != 1008:
        raise RuntimeError("THREAD_IMPERSONATION_UNKNOWN")
    if own["sid"] != other["sid"] or own["type"] != 1 or other["type"] != 1 or own["elevated"] != 0 or other["elevated"] != 0:
        raise RuntimeError("ORDINARY_SAME_USER_REQUIRED")
    checks = []
    for name, mask in (("query_limited", 0x1000), ("duplicate_handle", 0x40),
                       ("vm_write_operation", 0x28), ("write_dacl", 0x40000)):
        ctypes.set_last_error(0)
        handle = kernel.OpenProcess(mask, False, pid)
        error = 0 if handle else ctypes.get_last_error()
        closed = None
        if handle:
            checked_close(handle)
            closed = True
        checks.append({"name": name, "mask": mask, "opened": bool(handle), "error": error, "closed": closed})
    return {"caller": own, "guard": other, "checks": checks, "thread_impersonation_token": False,
            "handles_duplicated": 0, "memory_writes": 0, "dacl_changes": 0}

'''
source = once(source, 'exec(compile(ast.fix_missing_locations(ast.Module(body=[snapshot_node], type_ignores=[])), "<v2-snapshot>", "exec"))',
              bindings + 'exec(compile(ast.fix_missing_locations(ast.Module(body=[snapshot_node], type_ignores=[])), "<v2-snapshot>", "exec"))')
source = once(source, '    event("NATIVE_ROLE_CONTROL_READY")',
              '    result["live_guard_access"] = guard_access(guard.pid, guard_handle)\n    event("LIVE_GUARD_ACCESS_PROBED")')
source = once(source, 'event("GUARD_RELEASE_ISSUED")', 'event("CONTROLLED_NEGATIVE_RELEASE_ISSUED")')
source = once(source, 'remaining, err = guard.communicate(b"G", timeout=35)', 'remaining, err = guard.communicate(b"X", timeout=35)')
first = source.index('            ordered_receipts = [m for m in messages')
last = source.index('            if len(native_final) != 1 or len(native_roles) > 4:', first)
source = source[:first] + source[last:]
first = source.index('    if (not result["issues"] and len(result["roles"]) == 4')
last = source.index('    event("SUPERVISION_TERMINAL"', first)
source = source[:first] + '''    access = result.get("live_guard_access", {})
    checks = {item["name"]: item for item in access.get("checks", [])}
    if (not result["issues"] and len(result["roles"]) == 0 and result.get("guard_exit") == 1
            and result.get("guard_same_original_identity") and result.get("guard_both_streams_eof")
            and result.get("guard_original_handle_closed") and final.get("state") == "UNKNOWN_OR_FAIL"
            and final.get("stage") == "RELEASE_BARRIER" and final.get("error") == 13
            and final.get("verified") == final.get("closed") == 108
            and final.get("sections_opened") == final.get("sections_closed") == 19
            and final.get("role_process_starts") == final.get("role_results") == 0
            and result.get("guard_source_section_closed") and result.get("guard_source_file_closed")
            and set(checks) == {"query_limited", "duplicate_handle", "vm_write_operation", "write_dacl"}):
        result["state"] = "PASS_SCOPED_EXPECTED_GUARD_REFUSAL"
    else:
        result["state"] = "UNKNOWN_OR_FAIL"
''' + source[last:]
ast.parse(source)
NEW.mkdir()
with (NEW / "supervisor.py").open("xb") as stream:
    stream.write(source.encode("utf-8"))
stage = {"schema": "r56-live-guard-access-stage/1", "state": "STAGED_NOT_EXECUTED",
         "guard_binary_sha256": json.loads((OLD / "build_actual.json").read_bytes())["binary_sha256"],
         "supervisor_sha256": hashlib.sha256(source.encode()).hexdigest(),
         "token_function_source_sha256": hashlib.sha256(PROBE.read_bytes()).hexdigest(),
         "control": "read-only OpenProcess access requests on same-user ordinary guard, then deliberate X rejection",
         "memory_writes": 0, "handles_duplicated_by_probe": 0, "dacl_changes": 0,
         "formal_native_starts": 0, "prior_unknown_retried": False}
with (NEW / "stage_actual.json").open("x", encoding="utf-8") as stream:
    json.dump(stage, stream, indent=2)
    stream.write("\n")
print(json.dumps({"state": stage["state"], "supervisor_sha256": stage["supervisor_sha256"]}))
