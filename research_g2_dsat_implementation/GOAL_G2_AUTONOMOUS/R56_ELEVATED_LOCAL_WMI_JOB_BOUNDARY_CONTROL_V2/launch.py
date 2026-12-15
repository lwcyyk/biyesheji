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



with (HERE/'launcher.slot').open('xb') as f:f.write(b'ONE_DISPOSITION_HELPER\n');f.flush();os.fsync(f.fileno())
loader="import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);b=p.read_bytes();assert sha256(b).hexdigest()=="+repr(STAGE['supervisor_sha256'])+";exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})"
args=subprocess.list2cmdline(['-I','-S','-B','-X','utf8','-c',loader,str(SUPERVISOR)])
info=ShellExecuteInfo();info.cbSize=ctypes.sizeof(info);info.fMask=0x540;info.lpVerb='runas'
info.lpFile=str(PYTHON);info.lpParameters=args;info.lpDirectory=str(HERE);info.nShow=0
assert shell.ShellExecuteExW(ctypes.byref(info)) and info.hProcess
handle=info.hProcess;first=snapshot(handle)
if kernel.WaitForSingleObject(handle,20000)!=0:
    print('UNKNOWN_DISPOSITION_HELPER_RETAINED',flush=True)
    while kernel.WaitForSingleObject(handle,30000)!=0:pass
last=snapshot(handle);code=w.DWORD();assert kernel.GetExitCodeProcess(handle,ctypes.byref(code))
try:
    actual=json.loads((HERE/'supervisor.actual.json').read_bytes())
except BaseException as error:
    actual={'state':'UNKNOWN_NO_SUPERVISOR_RECEIPT','issue':{'type':type(error).__name__,'message':str(error)[:256]}}
result={'state':actual['state'],'first':first,'last':last,'exit':code.value,'pid':kernel.GetProcessId(handle)}
assert first['created']==last['created'] and last['exited']!='0' and code.value==0

close(handle)
with (HERE/'launcher.actual.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
print(json.dumps(result),flush=True)
