"""One nonformal elevated guard with an ordinary read-only process-access peer."""
import ctypes
import datetime
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
import winreg
from ctypes import wintypes as w

HERE = Path(__file__).resolve().parent
STAGE = json.loads((HERE / "stage_actual.json").read_bytes())
SUPERVISOR = HERE / "supervisor.py"
PYTHON = Path(r"C:\Program Files\Python314\python.exe")
source = SUPERVISOR.read_bytes()
assert hashlib.sha256(source).hexdigest() == STAGE["supervisor_sha256"]
assert hashlib.sha256(PYTHON.read_bytes()).hexdigest() == "467014615a5255aca450ae88100dd2caf887da87657f00e3c2171ec44a685aec"
for name in ("launcher.slot", "launcher.actual.json", "ordinary_peer.pending.json", "ordinary_peer.actual.json", "launch.slot", "events.jsonl", "actual.json"):
    assert not (HERE / name).exists()
with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System") as key:
    assert winreg.QueryValueEx(key, "EnableLUA")[0] == 1 and winreg.QueryValueEx(key, "ConsentPromptBehaviorAdmin")[0] == 0


class ShellExecuteInfo(ctypes.Structure):
    _fields_ = [("cbSize", w.DWORD), ("fMask", w.ULONG), ("hwnd", w.HWND), ("lpVerb", w.LPCWSTR),
                ("lpFile", w.LPCWSTR), ("lpParameters", w.LPCWSTR), ("lpDirectory", w.LPCWSTR),
                ("nShow", ctypes.c_int), ("hInstApp", w.HINSTANCE), ("lpIDList", ctypes.c_void_p),
                ("lpClass", w.LPCWSTR), ("hkeyClass", w.HANDLE), ("dwHotKey", w.DWORD),
                ("hIcon", w.HANDLE), ("hProcess", w.HANDLE)]


shell = ctypes.WinDLL("shell32", use_last_error=True)
shell.ShellExecuteExW.argtypes = [ctypes.POINTER(ShellExecuteInfo)]
shell.ShellExecuteExW.restype = w.BOOL
kernel = ctypes.WinDLL("kernel32", use_last_error=True)
advapi = ctypes.WinDLL("advapi32", use_last_error=True)
kernel.GetCurrentProcess.restype = w.HANDLE
kernel.GetCurrentThread.restype = w.HANDLE
kernel.GetProcessId.argtypes = [w.HANDLE]
kernel.GetProcessId.restype = w.DWORD
kernel.OpenProcess.argtypes = [w.DWORD, w.BOOL, w.DWORD]
kernel.OpenProcess.restype = w.HANDLE
kernel.GetProcessTimes.argtypes = [w.HANDLE] + [ctypes.POINTER(w.FILETIME)] * 4
kernel.GetProcessTimes.restype = w.BOOL
kernel.QueryFullProcessImageNameW.argtypes = [w.HANDLE, w.DWORD, w.LPWSTR, ctypes.POINTER(w.DWORD)]
kernel.QueryFullProcessImageNameW.restype = w.BOOL
kernel.IsProcessInJob.argtypes = [w.HANDLE, w.HANDLE, ctypes.POINTER(w.BOOL)]
kernel.IsProcessInJob.restype = w.BOOL
kernel.WaitForSingleObject.argtypes = [w.HANDLE, w.DWORD]
kernel.WaitForSingleObject.restype = w.DWORD
kernel.GetExitCodeProcess.argtypes = [w.HANDLE, ctypes.POINTER(w.DWORD)]
kernel.GetExitCodeProcess.restype = w.BOOL
kernel.CloseHandle.argtypes = [w.HANDLE]
kernel.CloseHandle.restype = w.BOOL
kernel.LocalFree.argtypes = [ctypes.c_void_p]
kernel.LocalFree.restype = ctypes.c_void_p
advapi.OpenProcessToken.argtypes = [w.HANDLE, w.DWORD, ctypes.POINTER(w.HANDLE)]
advapi.OpenProcessToken.restype = w.BOOL
advapi.OpenThreadToken.argtypes = [w.HANDLE, w.DWORD, w.BOOL, ctypes.POINTER(w.HANDLE)]
advapi.OpenThreadToken.restype = w.BOOL
advapi.GetTokenInformation.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD, ctypes.POINTER(w.DWORD)]
advapi.GetTokenInformation.restype = w.BOOL
advapi.ConvertSidToStringSidW.argtypes = [ctypes.c_void_p, ctypes.POINTER(w.LPWSTR)]
advapi.ConvertSidToStringSidW.restype = w.BOOL


def close(handle):
    if not kernel.CloseHandle(handle):
        raise OSError(ctypes.get_last_error(), "CLOSE_UNKNOWN")


def snapshot(handle):
    values = [w.FILETIME() for _ in range(4)]
    if not kernel.GetProcessTimes(handle, *map(ctypes.byref, values)):
        raise OSError(ctypes.get_last_error(), "PROCESS_TIMES")
    number = lambda x: str((x.dwHighDateTime << 32) | x.dwLowDateTime)
    return {"created": number(values[0]), "exited": number(values[1])}


def token_facts(process):
    token = w.HANDLE()
    if not advapi.OpenProcessToken(process, 8, ctypes.byref(token)):
        raise OSError(ctypes.get_last_error(), "OPEN_TOKEN")
    try:
        needed = w.DWORD()
        advapi.GetTokenInformation(token, 1, None, 0, ctypes.byref(needed))
        if not 0 < needed.value <= 4096:
            raise RuntimeError("TOKEN_USER_LENGTH")
        buffer = ctypes.create_string_buffer(needed.value)
        if not advapi.GetTokenInformation(token, 1, buffer, needed.value, ctypes.byref(needed)):
            raise OSError(ctypes.get_last_error(), "TOKEN_USER")
        sid = ctypes.cast(buffer, ctypes.POINTER(ctypes.c_void_p))[0]
        text = w.LPWSTR()
        if not advapi.ConvertSidToStringSidW(sid, ctypes.byref(text)):
            raise OSError(ctypes.get_last_error(), "SID_STRING")
        try:
            user = text.value
        finally:
            kernel.LocalFree(text)
        values = {}
        for kind, name in ((8, "type"), (20, "elevated"), (29, "appcontainer")):
            value, size = w.DWORD(), w.DWORD()
            if not advapi.GetTokenInformation(token, kind, ctypes.byref(value), 4, ctypes.byref(size)):
                raise OSError(ctypes.get_last_error(), "TOKEN_FIELD")
            values[name] = value.value
        return {"sid": user, **values}
    finally:
        close(token)


def access_probe(pid, expected_created):
    anchor = kernel.OpenProcess(0x1000, False, pid)
    if not anchor:
        raise OSError(ctypes.get_last_error(), "GUARD_QUERY_OPEN")
    try:
        before = snapshot(anchor)
        guard_token = token_facts(anchor)
        ordinary = token_facts(kernel.GetCurrentProcess())
        thread_token = w.HANDLE()
        ctypes.set_last_error(0)
        has_thread_token = bool(advapi.OpenThreadToken(kernel.GetCurrentThread(), 8, True, ctypes.byref(thread_token)))
        thread_error = 0 if has_thread_token else ctypes.get_last_error()
        if has_thread_token:
            close(thread_token)
        image_buffer, image_length = ctypes.create_unicode_buffer(512), w.DWORD(512)
        if not kernel.QueryFullProcessImageNameW(anchor, 0, image_buffer, ctypes.byref(image_length)):
            raise OSError(ctypes.get_last_error(), "GUARD_IMAGE")
        job = w.BOOL()
        if not kernel.IsProcessInJob(anchor, None, ctypes.byref(job)):
            raise OSError(ctypes.get_last_error(), "GUARD_JOB")
        checks = []
        for name, mask in (("query_limited", 0x1000), ("duplicate_handle", 0x40),
                           ("vm_write_operation", 0x28), ("write_dacl", 0x40000)):
            ctypes.set_last_error(0)
            handle = kernel.OpenProcess(mask, False, pid)
            error = 0 if handle else ctypes.get_last_error()
            closed = None
            if handle:
                close(handle)
                closed = True
            checks.append({"name": name, "mask": mask, "opened": bool(handle), "error": error, "closed": closed})
        after = snapshot(anchor)
        by_name = {row["name"]: row for row in checks}
        expected_image = json.loads((HERE / "build_actual.json").read_bytes())["protected_binary_path"]
        passed = (before == after and before["created"] == expected_created and before["exited"] == "0"
                  and ordinary["type"] == 1 and ordinary["elevated"] == 0 and ordinary["appcontainer"] == 0
                  and not has_thread_token and thread_error == 1008 and guard_token["sid"] == ordinary["sid"]
                  and guard_token["type"] == 1 and guard_token["elevated"] == 1 and guard_token["appcontainer"] == 0
                  and image_buffer.value.casefold() == expected_image.casefold()
                  and by_name["query_limited"]["opened"]
                  and all(not by_name[name]["opened"] and by_name[name]["error"] == 5
                          for name in ("duplicate_handle", "vm_write_operation", "write_dacl")))
        return {"state": "PASS_SCOPED_ACCESS" if passed else "FAIL_OR_UNKNOWN", "pid": pid,
                "created": before["created"], "before": before, "after": after,
                "image": image_buffer.value, "in_job": bool(job.value), "caller": ordinary,
                "guard_token": guard_token, "checks": checks, "thread_impersonation_token": has_thread_token,
                "handles_duplicated": 0, "memory_writes": 0, "dacl_changes": 0}
    finally:
        close(anchor)


with (HERE / "launcher.slot").open("xb") as stream:
    stream.write(b"ONE_ELEVATED_GUARD_AND_ORDINARY_ACCESS_DIAGNOSTIC\n")
    stream.flush()
    os.fsync(stream.fileno())
loader = ("import sys;from pathlib import Path;from _sha2 import sha256;"
          "p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read(" + str(len(source) + 1) + ");f.close();"
          "assert len(b)==" + str(len(source)) + " and sha256(b).hexdigest()==" + repr(STAGE["supervisor_sha256"]) + ";"
          "exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})")
arguments = subprocess.list2cmdline(["-I", "-S", "-B", "-X", "utf8", "-c", loader, str(SUPERVISOR)])
info = ShellExecuteInfo()
info.cbSize, info.fMask, info.lpVerb = ctypes.sizeof(info), 0x40 | 0x100 | 0x400, "runas"
info.lpFile, info.lpParameters, info.lpDirectory, info.nShow = str(PYTHON), arguments, str(HERE), 0
result = {"schema": "r56-elevated-guard-live-launch/1", "at": datetime.datetime.now().astimezone().isoformat(),
          "state": "UNKNOWN", "formal_native_starts": 0, "prior_unknown_retried": False,
          "stdout": "NOT_CAPTURED_SHELLEXECUTE", "stderr": "NOT_CAPTURED_SHELLEXECUTE",
          "event_poll_calls": 0, "event_read_requests": 0}
ctypes.set_last_error(0)
ok = bool(shell.ShellExecuteExW(ctypes.byref(info)))
if not ok or not info.hProcess:
    result.update(state="UNKNOWN_LAUNCH", winerror=ctypes.get_last_error(), process_handle_returned=bool(info.hProcess))
    with (HERE / "launcher.actual.json").open("x", encoding="utf-8") as stream:
        json.dump(result, stream, indent=2)
    raise RuntimeError("ELEVATED_LAUNCH_UNKNOWN_NO_RETRY")
handle = info.hProcess
result["pid"] = int(kernel.GetProcessId(handle))
result["initial"] = snapshot(handle)
marker_written = False
deadline = time.monotonic() + 22
try:
    while time.monotonic() < deadline:
        if kernel.WaitForSingleObject(handle, 0) == 0:
            break
        events_path = HERE / "events.jsonl"
        result["event_poll_calls"] += 1
        if events_path.exists():
            size = events_path.stat().st_size
            if size > 8192:
                raise RuntimeError("EVENTS_OVERSIZE")
            request = size + 1
            result["event_read_requests"] += request
            with events_path.open("rb", buffering=0) as stream:
                raw = stream.read(request)
            events = []
            for line in raw.splitlines(keepends=True):
                if line.endswith(b"\n"):
                    events.append(json.loads(line))
            ready = [row for row in events if row.get("stage") == "ORDINARY_PEER_REQUIRED"]
            if ready:
                if len(ready) != 1:
                    raise RuntimeError("PEER_READY_COUNT")
                peer = access_probe(int(ready[0]["pid"]), ready[0]["created"])
                pending = HERE / "ordinary_peer.pending.json"
                with pending.open("x", encoding="utf-8", newline="\n") as stream:
                    json.dump(peer, stream, ensure_ascii=True, separators=(",", ":"))
                    stream.write("\n")
                    stream.flush()
                    os.fsync(stream.fileno())
                os.rename(pending, HERE / "ordinary_peer.actual.json")
                marker_written = True
                result["peer_state"] = peer["state"]
                break
        time.sleep(0.05)
except BaseException as error:
    result["peer_issue"] = {"type": type(error).__name__, "message": str(error)[:512]}
result["marker_written"] = marker_written
waited = kernel.WaitForSingleObject(handle, 30000)
if waited != 0:
    result["wait_unknown"] = int(waited)
    print("UNKNOWN_ELEVATED_SUPERVISOR_RETAINED", flush=True)
    while kernel.WaitForSingleObject(handle, 30000) != 0:
        pass
result["terminal"] = snapshot(handle)
code = w.DWORD()
if not kernel.GetExitCodeProcess(handle, ctypes.byref(code)):
    print("UNKNOWN_ELEVATED_EXIT_RETAINED", flush=True)
    while True:
        time.sleep(30)
result["exit"] = code.value
try:
    raw = (HERE / "actual.json").read_bytes()
    actual = json.loads(raw)
    result["supervisor_actual_sha256"] = hashlib.sha256(raw).hexdigest()
    result["supervisor_state"] = actual["state"]
    same = result["initial"]["created"] == result["terminal"]["created"] and result["terminal"]["exited"] != "0"
    result["same_original_supervisor"] = same
    if (not result.get("wait_unknown") and marker_written and result.get("peer_state") == "PASS_SCOPED_ACCESS"
            and same and code.value == 0 and actual["state"] == "PASS_SCOPED_109_SOURCE_KEEPER_TERMINATION"
            and actual.get("guard_G_sent") is False and actual.get("keeper_termination_calls") == 1
            and actual.get("leaf_exit") == 0 and actual.get("source_custody", {}).get("live_handles") == 0):
        result["state"] = "PASS_SCOPED_ELEVATED_GUARD"
    else:
        result["state"] = "UNKNOWN_OR_FAIL"
except BaseException as error:
    result["readback_issue"] = {"type": type(error).__name__, "message": str(error)[:512]}
close(handle)
result["original_supervisor_handle_closed"] = True
with (HERE / "launcher.actual.json").open("x", encoding="utf-8", newline="\n") as stream:
    json.dump(result, stream, ensure_ascii=True, indent=2)
    stream.write("\n")
    stream.flush()
    os.fsync(stream.fileno())
print(json.dumps({"state": result["state"], "pid": result["pid"], "exit": result.get("exit")}))
