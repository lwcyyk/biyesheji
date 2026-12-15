"""One OS-elevated, non-formal source-gate component with original-handle custody."""
import ctypes
import hashlib
import json
import os
import subprocess
import time
import winreg
from ctypes import wintypes as w
from pathlib import Path

here = Path(__file__).resolve().parent
probe = here / "probe.py"
python = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe")
journal, child_record, output = here / "outer.journal.jsonl", here / "actual.json", here / "outer.json"
for path in (journal, child_record, output):
    if path.exists():
        raise RuntimeError("SOURCE_GATE_COMPONENT_ALREADY_ATTEMPTED")
with probe.open("rb", buffering=0) as stream:
    probe_raw = stream.read(9132)
if len(probe_raw) != 9131 or hashlib.sha256(probe_raw).hexdigest() != "71e80ace202da3abcd59c278df78361182d18228cfdefdc1f296473d5fe6eebd":
    raise RuntimeError("SOURCE_GATE_COMPONENT_SHA")
if hashlib.sha256(python.read_bytes()).hexdigest() != "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869":
    raise RuntimeError("SOURCE_GATE_PYTHON_SHA")
with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System") as key:
    if winreg.QueryValueEx(key, "EnableLUA")[0] != 1 or winreg.QueryValueEx(key, "ConsentPromptBehaviorAdmin")[0] != 0:
        raise RuntimeError("SILENT_ELEVATION_UNAVAILABLE")
journal_stream = journal.open("xb", buffering=0)


def log(row):
    data = (json.dumps(row, separators=(",", ":")) + "\n").encode()
    if len(data) > 4096 or journal_stream.write(data) != len(data):
        raise RuntimeError("SOURCE_GATE_JOURNAL_PARTIAL")
    os.fsync(journal_stream.fileno())


class ShellExecuteInfo(ctypes.Structure):
    _fields_ = [("cbSize", w.DWORD), ("fMask", w.ULONG), ("hwnd", w.HWND),
                ("lpVerb", w.LPCWSTR), ("lpFile", w.LPCWSTR), ("lpParameters", w.LPCWSTR),
                ("lpDirectory", w.LPCWSTR), ("nShow", ctypes.c_int), ("hInstApp", w.HINSTANCE),
                ("lpIDList", ctypes.c_void_p), ("lpClass", w.LPCWSTR), ("hkeyClass", w.HANDLE),
                ("dwHotKey", w.DWORD), ("hIcon", w.HANDLE), ("hProcess", w.HANDLE)]


loader = ("import sys;from pathlib import Path;from _sha2 import sha256;"
          "p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read(9132);f.close();"
          "assert len(b)==9131 and sha256(b).hexdigest()=='71e80ace202da3abcd59c278df78361182d18228cfdefdc1f296473d5fe6eebd';"
          "exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})")
arguments = subprocess.list2cmdline(["-I", "-S", "-B", "-X", "utf8", "-c", loader, str(probe)])
shell = ctypes.WinDLL("shell32", use_last_error=True)
shell.ShellExecuteExW.argtypes, shell.ShellExecuteExW.restype = [ctypes.POINTER(ShellExecuteInfo)], w.BOOL
kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.GetProcessId.argtypes, kernel.GetProcessId.restype = [w.HANDLE], w.DWORD
kernel.GetProcessTimes.argtypes, kernel.GetProcessTimes.restype = [w.HANDLE] + [ctypes.POINTER(w.FILETIME)] * 4, w.BOOL
kernel.WaitForSingleObject.argtypes, kernel.WaitForSingleObject.restype = [w.HANDLE, w.DWORD], w.DWORD
kernel.GetExitCodeProcess.argtypes, kernel.GetExitCodeProcess.restype = [w.HANDLE, ctypes.POINTER(w.DWORD)], w.BOOL
kernel.CloseHandle.argtypes, kernel.CloseHandle.restype = [w.HANDLE], w.BOOL
info = ShellExecuteInfo()
info.cbSize, info.fMask, info.lpVerb = ctypes.sizeof(info), 0x40 | 0x100 | 0x400, "runas"
info.lpFile, info.lpParameters, info.lpDirectory, info.nShow = str(python), arguments, str(here), 0
log({"stage": "SINGLE_COMPONENT_INTENT", "formal_native_starts": 0})
ctypes.set_last_error(0)
ok = bool(shell.ShellExecuteExW(ctypes.byref(info)))
if not ok or not info.hProcess:
    log({"stage": "LAUNCH_UNKNOWN", "returned": ok, "winerror": ctypes.get_last_error()})
    raise RuntimeError("SOURCE_GATE_LAUNCH_UNKNOWN_NO_RETRY")
handle = info.hProcess
pid = int(kernel.GetProcessId(handle))
stamps = [w.FILETIME() for _ in range(4)]
if not pid or not kernel.GetProcessTimes(handle, *(ctypes.byref(x) for x in stamps)):
    log({"stage": "IDENTITY_UNKNOWN_RETAINING_HANDLE", "pid": pid})
    while True:
        time.sleep(60)
born = str(stamps[0].dwLowDateTime | stamps[0].dwHighDateTime << 32)
log({"stage": "ORIGINAL_PROCESS_HELD", "pid": pid, "created": born})
waited = kernel.WaitForSingleObject(handle, 0xffffffff)
if waited != 0 or not kernel.GetProcessTimes(handle, *(ctypes.byref(x) for x in stamps)):
    log({"stage": "TERMINAL_UNKNOWN_RETAINING_HANDLE", "wait": int(waited)})
    while True:
        time.sleep(60)
code = w.DWORD()
if not kernel.GetExitCodeProcess(handle, ctypes.byref(code)):
    log({"stage": "EXIT_UNKNOWN_RETAINING_HANDLE"})
    while True:
        time.sleep(60)
ended = str(stamps[1].dwLowDateTime | stamps[1].dwHighDateTime << 32)
result = {"schema": "r56-elevated-source-gate-outer/1", "state": "UNKNOWN", "pid": pid,
          "created": born, "exited": ended, "exit_code": int(code.value),
          "stdout": "NOT_CAPTURED_SHELLEXECUTE", "stderr": "NOT_CAPTURED_SHELLEXECUTE",
          "formal_native_starts": 0, "automatic_reruns": 0}
try:
    with child_record.open("rb", buffering=0) as stream:
        raw = stream.read(262145)
    if len(raw) > 262144:
        raise RuntimeError("SOURCE_GATE_RECORD_OVERSIZE")
    actual = json.loads(raw)
    result.update(child_sha256=hashlib.sha256(raw).hexdigest(), child_bytes=len(raw), child_state=actual["state"])
    if (code.value == 0 and actual["pid"] == pid and actual["state"] == "PASS_COMPONENT" and
            len(actual["sources"]) == 8 and len(actual["runtime_sources"]) == 88 and
            len(actual["synthetic_standins"]) == 6 and actual["synthetic_remote_slots_reserved"] == 4 and
            actual["joint_handles_and_reservations"] == 110 and
            actual["cap118_refusal"] == "ROOT_JOINT_NATIVE_SLOTS" and actual["cap119_accepted"] is True and
            actual["synthetic_remote_slots_released_without_dispatch"] == 4 and
            actual["tracked_handles_after"] == 0 and actual["retained_unknown_objects"] == 0):
        result["state"] = "PASS_COMPONENT_REPORTED"
except BaseException as error:
    result["issue"] = {"type": type(error).__name__, "message": str(error)[:1024]}
result["original_process_handle_close_returned"] = bool(kernel.CloseHandle(handle))
if not result["original_process_handle_close_returned"]:
    result["state"] = "UNKNOWN_CLOSE"
with output.open("x", encoding="utf-8", newline="\n") as stream:
    json.dump(result, stream, indent=2)
    stream.flush()
    os.fsync(stream.fileno())
log({"stage": "TERMINAL", "state": result["state"], "exit_code": result["exit_code"]})
journal_stream.close()
print(json.dumps(result, separators=(",", ":")))
