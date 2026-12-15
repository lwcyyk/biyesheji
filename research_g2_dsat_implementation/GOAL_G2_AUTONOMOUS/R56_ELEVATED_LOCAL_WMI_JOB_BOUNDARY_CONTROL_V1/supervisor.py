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




assert token_facts(kernel.GetCurrentProcess())['elevated']==1
in_job=w.BOOL();assert kernel.IsProcessInJob(kernel.GetCurrentProcess(),None,ctypes.byref(in_job))
result={'schema':'r56-elevated-caller-local-wmi-control/1','state':'UNKNOWN',
        'carrier_in_job':bool(in_job.value),'carrier_token':token_facts(kernel.GetCurrentProcess()),
        'formal_native_starts':0,'credential_reads':0,'protected_writes':0,'service_changes':0}
with (HERE/'admin.slot').open('xb') as f:f.write(b'ONE_ELEVATED_CALLER_ONE_WMI_CREATE\n');f.flush();os.fsync(f.fileno())
worker=HERE/'wmi.ps1';assert hashlib.sha256(worker.read_bytes()).hexdigest()=='3799c4265edbfb41b147ebe87f5cb1ab980c9679e90ac42332f1a0bf3d71e779'
ps=Path(r'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe')
process=subprocess.Popen([str(ps),'-NoProfile','-NonInteractive','-File',str(worker)],
    stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
result['worker_pid']=process.pid;result['worker_initial']=snapshot(process._handle)
out,err=process.communicate(timeout=35)
result['worker_terminal']=snapshot(process._handle)
result['worker_exit']=process.returncode
result['worker_both_streams_eof_via_communicate']=True
for name,raw in [('worker.stdout.raw',out),('worker.stderr.raw',err)]:
    with (HERE/name).open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    result[name]={'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
assert result['worker_initial']['created']==result['worker_terminal']['created']
assert result['worker_terminal']['exited']!='0' and process.returncode==0
process._handle.Close();result['worker_original_handle_released']=True
a=json.loads((HERE/'actual.json').read_bytes());result['WMI_actual']=a
if (a['state']=='PASS_SCOPED_LOCAL_CREATION_SAMPLE' and a['child']['in_job'] is False
    and a['child']['token']=={'type':1,'elevated':1,'appcontainer':0} and a['exit']==0
    and a['handle_closed_after_terminal']):
    result['state']='PASS_SCOPED_ELEVATED_WMI_CHILD_OUTSIDE_JOB'
with (HERE/'supervisor.actual.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
