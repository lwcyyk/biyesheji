"""One non-formal OS elevation probe; never opens the runtime target."""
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
python = Path(r"C:\Program Files\Python314\python.exe")
child_record = here / "elevation_probe.child.json"
result_path = here / "elevation_probe.actual.json"
journal = here / "elevation_probe.journal.jsonl"
for path in (child_record, result_path, journal):
    if path.exists():
        raise RuntimeError("ELEVATION_PROBE_ALREADY_ATTEMPTED")
if hashlib.sha256(python.read_bytes()).hexdigest() != "467014615a5255aca450ae88100dd2caf887da87657f00e3c2171ec44a685aec":
    raise RuntimeError("ELEVATION_PROBE_PYTHON_SHA")
with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System") as key:
    if winreg.QueryValueEx(key, "EnableLUA")[0] != 1 or winreg.QueryValueEx(key, "ConsentPromptBehaviorAdmin")[0] != 0:
        raise RuntimeError("SILENT_ELEVATION_UNAVAILABLE")
journal_stream = journal.open("xb", buffering=0)


def log(value):
    raw = (json.dumps(value, separators=(",", ":")) + "\n").encode()
    if journal_stream.write(raw) != len(raw):
        raise RuntimeError("ELEVATION_JOURNAL_PARTIAL")
    os.fsync(journal_stream.fileno())


class ShellExecuteInfo(ctypes.Structure):
    _fields_ = [("cbSize", w.DWORD), ("fMask", w.ULONG), ("hwnd", w.HWND),
                ("lpVerb", w.LPCWSTR), ("lpFile", w.LPCWSTR), ("lpParameters", w.LPCWSTR),
                ("lpDirectory", w.LPCWSTR), ("nShow", ctypes.c_int), ("hInstApp", w.HINSTANCE),
                ("lpIDList", ctypes.c_void_p), ("lpClass", w.LPCWSTR), ("hkeyClass", w.HANDLE),
                ("dwHotKey", w.DWORD), ("hIcon", w.HANDLE), ("hProcess", w.HANDLE)]


child = r'''import ctypes,json,os,sys
from ctypes import wintypes as w
from pathlib import Path
k=ctypes.WinDLL("kernel32",use_last_error=True);a=ctypes.WinDLL("advapi32",use_last_error=True)
k.GetCurrentProcess.restype=w.HANDLE
k.IsProcessInJob.argtypes=[w.HANDLE,w.HANDLE,ctypes.POINTER(w.BOOL)];k.IsProcessInJob.restype=w.BOOL
k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL
a.OpenProcessToken.argtypes=[w.HANDLE,w.DWORD,ctypes.POINTER(w.HANDLE)];a.OpenProcessToken.restype=w.BOOL
a.GetTokenInformation.argtypes=[w.HANDLE,ctypes.c_int,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD)];a.GetTokenInformation.restype=w.BOOL
p=k.GetCurrentProcess();t=w.HANDLE();assert a.OpenProcessToken(p,8,ctypes.byref(t));out={"pid":os.getpid(),"image":sys.executable}
try:
 for label,kind in (("type",8),("elevation",20),("appcontainer",29)):
  v=w.DWORD();n=w.DWORD();assert a.GetTokenInformation(t,kind,ctypes.byref(v),4,ctypes.byref(n)) and n.value==4;out[label]=int(v.value)
 j=w.BOOL();assert k.IsProcessInJob(p,None,ctypes.byref(j));out["in_job"]=bool(j.value)
finally:out["token_close_returned"]=bool(k.CloseHandle(t))
f=Path(sys.argv[1]).open("x",encoding="utf-8");json.dump(out,f,separators=(",",":"));f.flush();os.fsync(f.fileno());f.close()
'''
arguments = subprocess.list2cmdline(["-I", "-S", "-B", "-X", "utf8", "-c", child, str(child_record)])
shell = ctypes.WinDLL("shell32", use_last_error=True)
shell.ShellExecuteExW.argtypes, shell.ShellExecuteExW.restype = [ctypes.POINTER(ShellExecuteInfo)], w.BOOL
k = ctypes.WinDLL("kernel32", use_last_error=True)
k.GetProcessId.argtypes, k.GetProcessId.restype = [w.HANDLE], w.DWORD
k.GetProcessTimes.argtypes, k.GetProcessTimes.restype = [w.HANDLE] + [ctypes.POINTER(w.FILETIME)] * 4, w.BOOL
k.WaitForSingleObject.argtypes, k.WaitForSingleObject.restype = [w.HANDLE, w.DWORD], w.DWORD
k.GetExitCodeProcess.argtypes, k.GetExitCodeProcess.restype = [w.HANDLE, ctypes.POINTER(w.DWORD)], w.BOOL
k.CloseHandle.argtypes, k.CloseHandle.restype = [w.HANDLE], w.BOOL
info = ShellExecuteInfo()
info.cbSize, info.fMask, info.lpVerb = ctypes.sizeof(info), 0x40 | 0x100 | 0x400, "runas"
info.lpFile, info.lpParameters, info.lpDirectory, info.nShow = str(python), arguments, str(here), 0
log({"stage": "ONE_ELEVATION_PROBE_INTENT", "formal_native_starts": 0})
ctypes.set_last_error(0)
ok = bool(shell.ShellExecuteExW(ctypes.byref(info)))
error = ctypes.get_last_error()
if not ok or not info.hProcess:
    log({"stage": "SHELL_RESULT_UNKNOWN", "returned": ok, "winerror": error})
    raise RuntimeError("ELEVATION_PROBE_UNKNOWN_NO_RETRY")
handle = info.hProcess
pid = int(k.GetProcessId(handle))
stamps = [w.FILETIME() for _ in range(4)]
if not pid or not k.GetProcessTimes(handle, *(ctypes.byref(x) for x in stamps)):
    log({"stage": "IDENTITY_UNKNOWN_RETAINING_HANDLE", "pid": pid})
    while True:
        time.sleep(60)
born = str(stamps[0].dwLowDateTime | stamps[0].dwHighDateTime << 32)
log({"stage": "ORIGINAL_PROCESS_HELD", "pid": pid, "created": born})
waited = k.WaitForSingleObject(handle, 0xffffffff)
if waited != 0 or not k.GetProcessTimes(handle, *(ctypes.byref(x) for x in stamps)):
    log({"stage": "TERMINAL_UNKNOWN_RETAINING_HANDLE", "wait": int(waited)})
    while True:
        time.sleep(60)
code = w.DWORD()
if not k.GetExitCodeProcess(handle, ctypes.byref(code)):
    log({"stage": "EXIT_UNKNOWN_RETAINING_HANDLE"})
    while True:
        time.sleep(60)
end = str(stamps[1].dwLowDateTime | stamps[1].dwHighDateTime << 32)
result = {"schema": "r56-elevation-probe/1", "state": "UNKNOWN", "pid": pid, "created": born,
          "exited": end, "exit_code": int(code.value), "stdout": "NOT_CAPTURED_SHELLEXECUTE",
          "stderr": "NOT_CAPTURED_SHELLEXECUTE", "formal_native_starts": 0, "automatic_reruns": 0}
try:
    with child_record.open("rb", buffering=0) as stream:
        raw = stream.read(8193)
    if len(raw) > 8192:
        raise RuntimeError("ELEVATION_RECORD_OVERSIZE")
    actual = json.loads(raw)
    result["child"] = actual
    if (code.value == 0 and actual["pid"] == pid and Path(actual["image"]) == python
            and actual["type"] == 1 and actual["elevation"] == 1 and actual["appcontainer"] == 0
            and actual["token_close_returned"]):
        result["state"] = "PASS"
except BaseException as exception:
    result["issue"] = {"type": type(exception).__name__, "message": str(exception)[:1024]}
result["original_handle_close_returned"] = bool(k.CloseHandle(handle))
if not result["original_handle_close_returned"]:
    result["state"] = "UNKNOWN_CLOSE"
with result_path.open("x", encoding="utf-8", newline="\n") as stream:
    json.dump(result, stream, indent=2)
    stream.flush()
    os.fsync(stream.fileno())
log({"stage": "TERMINAL", "state": result["state"]})
journal_stream.close()
print(json.dumps(result, separators=(",", ":")))
