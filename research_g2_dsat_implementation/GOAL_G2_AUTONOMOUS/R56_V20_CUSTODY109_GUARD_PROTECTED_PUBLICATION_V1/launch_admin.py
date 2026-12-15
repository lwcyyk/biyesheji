"""One OS-mediated elevation and original-handle custody for preparation."""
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
publisher = here / "publish.py"
plan = here / "plan.json"
python = Path(r"C:\Program Files\Python314\python.exe")
target = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_NATIVE_GUARD_V20_CUSTODY109_V1")
journal = here / "launch.journal.jsonl"
record = here / "launch.actual.json"
for path in (journal, record, here / "publication.journal.jsonl", here / "publication.actual.json", target):
    if path.exists():
        raise RuntimeError("PUBLICATION_ATTEMPT_ALREADY_PRESENT:" + path.name)


def bounded(path, size):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(size + 1)
    if len(raw) != size:
        raise RuntimeError("LAUNCH_INPUT_LENGTH:" + path.name)
    return raw


if hashlib.sha256(bounded(publisher, 12001)).hexdigest() != "4470895a18818f10b096c2eee4c490e79dbf0ee1cf71c149b4eef467618188aa":
    raise RuntimeError("LAUNCH_PUBLISHER_SHA")
if hashlib.sha256(bounded(plan, 1489)).hexdigest() != "51de891c410a2c5a8710dde7fbf57b643d9517a19324eb3830122648e66f3126":
    raise RuntimeError("LAUNCH_PLAN_SHA")
if hashlib.sha256(bounded(python, 106328)).hexdigest() != "467014615a5255aca450ae88100dd2caf887da87657f00e3c2171ec44a685aec":
    raise RuntimeError("LAUNCH_PYTHON_SHA")
with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System") as key:
    enabled = winreg.QueryValueEx(key, "EnableLUA")[0]
    consent = winreg.QueryValueEx(key, "ConsentPromptBehaviorAdmin")[0]
if enabled != 1 or consent != 0:
    raise RuntimeError("SILENT_OS_ELEVATION_CONFIGURATION_UNAVAILABLE")
journal_stream = journal.open("xb", buffering=0)


def log(value):
    raw = (json.dumps(value, separators=(",", ":"), ensure_ascii=True) + "\n").encode()
    if len(raw) > 4096:
        raise RuntimeError("LAUNCH_JOURNAL_LIMIT")
    if journal_stream.write(raw) != len(raw):
        raise RuntimeError("LAUNCH_JOURNAL_PARTIAL")
    os.fsync(journal_stream.fileno())


class ShellExecuteInfo(ctypes.Structure):
    _fields_ = [("cbSize", w.DWORD), ("fMask", w.ULONG), ("hwnd", w.HWND),
                ("lpVerb", w.LPCWSTR), ("lpFile", w.LPCWSTR), ("lpParameters", w.LPCWSTR),
                ("lpDirectory", w.LPCWSTR), ("nShow", ctypes.c_int), ("hInstApp", w.HINSTANCE),
                ("lpIDList", ctypes.c_void_p), ("lpClass", w.LPCWSTR), ("hkeyClass", w.HANDLE),
                ("dwHotKey", w.DWORD), ("hIcon", w.HANDLE), ("hProcess", w.HANDLE)]


shell = ctypes.WinDLL("shell32", use_last_error=True)
shell.ShellExecuteExW.argtypes = [ctypes.POINTER(ShellExecuteInfo)]
shell.ShellExecuteExW.restype = w.BOOL
kernel = ctypes.WinDLL("kernel32", use_last_error=True)
kernel.GetProcessId.argtypes, kernel.GetProcessId.restype = [w.HANDLE], w.DWORD
kernel.GetProcessTimes.argtypes = [w.HANDLE] + [ctypes.POINTER(w.FILETIME)] * 4
kernel.GetProcessTimes.restype = w.BOOL
kernel.WaitForSingleObject.argtypes, kernel.WaitForSingleObject.restype = [w.HANDLE, w.DWORD], w.DWORD
kernel.GetExitCodeProcess.argtypes = [w.HANDLE, ctypes.POINTER(w.DWORD)]
kernel.GetExitCodeProcess.restype = w.BOOL
kernel.CloseHandle.argtypes, kernel.CloseHandle.restype = [w.HANDLE], w.BOOL

loader = (
    "import sys;from pathlib import Path;from _sha2 import sha256;"
    "p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read(12002);f.close();"
    "assert len(b)==12001 and sha256(b).hexdigest()=='4470895a18818f10b096c2eee4c490e79dbf0ee1cf71c149b4eef467618188aa';"
    "exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})"
)
arguments = subprocess.list2cmdline(["-I", "-S", "-B", "-X", "utf8", "-c", loader, str(publisher)])
info = ShellExecuteInfo()
info.cbSize, info.fMask, info.lpVerb = ctypes.sizeof(info), 0x40 | 0x100 | 0x400, "runas"
info.lpFile, info.lpParameters, info.lpDirectory, info.nShow = str(python), arguments, str(here), 0
log({"stage": "SHELL_EXECUTE_INTENT", "attempts": 1, "target": str(target), "formal_native_starts": 0})
ctypes.set_last_error(0)
ok = bool(shell.ShellExecuteExW(ctypes.byref(info)))
error = ctypes.get_last_error()
if not ok or not info.hProcess:
    log({"stage": "SHELL_EXECUTE_UNCONFIRMED", "returned": ok, "winerror": error,
         "process_handle_returned": bool(info.hProcess)})
    raise RuntimeError("PUBLICATION_LAUNCH_UNKNOWN_NO_RETRY")
handle = info.hProcess
pid = int(kernel.GetProcessId(handle))
stamps = [w.FILETIME() for _ in range(4)]
if not pid or not kernel.GetProcessTimes(handle, *(ctypes.byref(x) for x in stamps)):
    log({"stage": "PROCESS_IDENTITY_UNKNOWN_RETAINING_HANDLE", "pid": pid})
    while True:
        time.sleep(60)
born = str(stamps[0].dwLowDateTime | stamps[0].dwHighDateTime << 32)
log({"stage": "ORIGINAL_PROCESS_HELD", "pid": pid, "created": born})
waited = kernel.WaitForSingleObject(handle, 0xffffffff)
if waited != 0:
    log({"stage": "PROCESS_WAIT_UNKNOWN_RETAINING_HANDLE", "wait": int(waited),
         "winerror": ctypes.get_last_error()})
    while True:
        time.sleep(60)
if not kernel.GetProcessTimes(handle, *(ctypes.byref(x) for x in stamps)):
    log({"stage": "PROCESS_TERMINAL_TIMES_UNKNOWN_RETAINING_HANDLE"})
    while True:
        time.sleep(60)
end = str(stamps[1].dwLowDateTime | stamps[1].dwHighDateTime << 32)
code = w.DWORD()
if not kernel.GetExitCodeProcess(handle, ctypes.byref(code)):
    log({"stage": "PROCESS_EXIT_CODE_UNKNOWN_RETAINING_HANDLE"})
    while True:
        time.sleep(60)
summary = {"schema": "r56-runtime-publication-launch/1", "state": "UNKNOWN", "pid": pid,
           "created": born, "exited": end, "exit_code": int(code.value), "wait": int(waited),
           "stdout": "NOT_CAPTURED_SHELLEXECUTE", "stderr": "NOT_CAPTURED_SHELLEXECUTE",
           "formal_native_starts": 0, "automatic_reruns": 0}
actual_path = here / "publication.actual.json"
try:
    with actual_path.open("rb", buffering=0) as stream:
        raw = stream.read(262145)
    if len(raw) > 262144:
        raise RuntimeError("PUBLICATION_RECORD_OVERSIZE")
    actual = json.loads(raw)
    expected = json.loads(bounded(plan, 1489))
    rows = {row["relative"].casefold(): row for row in actual.get("files", [])}
    matches = (len(rows) == 1 and len(actual.get("directories", [])) == 1 and
               all(row["relative"].casefold() in rows and
                   rows[row["relative"].casefold()]["sha256"] == row["sha256"] and
                   rows[row["relative"].casefold()]["bytes"] == row["bytes"]
                   for row in expected["source_files"]))
    summary.update(publication_record_sha256=hashlib.sha256(raw).hexdigest(),
                   publication_record_bytes=len(raw), publication_state=actual.get("state"),
                   file_manifest_matches=matches, tracked_handles_after=actual.get("tracked_handles_after"),
                   retained_unknown_objects=actual.get("retained_unknown_objects"))
    if (code.value == 0 and actual.get("state") == "PREPARED_READONLY_RUNTIME_TREE" and matches
            and actual.get("plan_sha256") == "51de891c410a2c5a8710dde7fbf57b643d9517a19324eb3830122648e66f3126"
            and actual.get("tracked_handles_after") == actual.get("retained_unknown_objects") == 0):
        summary["state"] = "PREPARATION_REPORTED_PASS"
except BaseException as error:
    summary["issue"] = {"type": type(error).__name__, "message": str(error)[:1024]}
summary["original_process_handle_close_returned"] = bool(kernel.CloseHandle(handle))
if not summary["original_process_handle_close_returned"]:
    summary["state"] = "UNKNOWN_CLOSE"
with record.open("xb", buffering=0) as stream:
    raw = (json.dumps(summary, ensure_ascii=True, separators=(",", ":")) + "\n").encode()
    if stream.write(raw) != len(raw):
        raise RuntimeError("LAUNCH_RECORD_PARTIAL")
    os.fsync(stream.fileno())
log({"stage": "TERMINAL", "state": summary["state"], "exit_code": summary["exit_code"]})
journal_stream.close()
print(json.dumps(summary, separators=(",", ":")), flush=True)
