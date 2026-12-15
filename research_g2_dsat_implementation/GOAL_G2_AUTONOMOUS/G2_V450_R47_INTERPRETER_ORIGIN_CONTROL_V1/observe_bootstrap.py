"""One R47 interpreter-origin bootstrap control. No project imports or child starts."""
import sys

startup = {name: getattr(module, "__file__", None)
           for name,module in tuple(sys.modules.items()) if module is not None}
paths = list(sys.path)
import ctypes as c
from ctypes import wintypes as W
import hashlib
import json
import os
from pathlib import Path

HOME=Path(__file__).resolve().parent
EXPECTED=Path(r"C:\Users\a1887\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe")
EXPECTED_SHA="50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
def seal(file,value):
    raw=(json.dumps(value,ensure_ascii=False,indent=2)+"\n").encode()
    with (HOME/file).open("xb",buffering=0) as f:
        assert f.write(raw)==len(raw)
        os.fsync(f.fileno())

assert Path(sys.executable)==EXPECTED and sys.flags.isolated==1 and sys.dont_write_bytecode and sys.flags.utf8_mode
with EXPECTED.open("rb",buffering=0) as f:
    body=f.read(107313)
    assert len(body)==107312 and hashlib.sha256(body).hexdigest()==EXPECTED_SHA
seal("probe.slot.json",{"once":1,"project_entry_starts_max":0,"new_jobs_max":0,
                       "self_windows_module_slots_max":128})
k=c.WinDLL("kernel32",use_last_error=True)
k.GetCurrentProcess.argtypes=[];k.GetCurrentProcess.restype=W.HANDLE
k.K32EnumProcessModulesEx.argtypes=[W.HANDLE,c.POINTER(W.HMODULE),W.DWORD,c.POINTER(W.DWORD),W.DWORD]
k.K32EnumProcessModulesEx.restype=W.BOOL
k.K32GetModuleFileNameExW.argtypes=[W.HANDLE,W.HMODULE,W.LPWSTR,W.DWORD]
k.K32GetModuleFileNameExW.restype=W.DWORD
p=k.GetCurrentProcess()
modules=(W.HMODULE*128)()
width=W.DWORD()
assert k.K32EnumProcessModulesEx(p,modules,c.sizeof(modules),c.byref(width),3)
assert width.value % c.sizeof(W.HMODULE)==0 and 0<width.value<=c.sizeof(modules)
windowsroot=Path(r"C:\Windows")
observations=[]
for h in modules[:width.value//c.sizeof(W.HMODULE)]:
    buffer=c.create_unicode_buffer(1024)
    size=k.K32GetModuleFileNameExW(p,h,buffer,len(buffer))
    assert 0<size<len(buffer)
    path=Path(buffer.value)
    if path.is_relative_to(windowsroot) or path.is_relative_to(EXPECTED.parent):
        observed=path.stat()
        observations.append(dict(path=str(path),bytes=observed.st_size,nlink=observed.st_nlink))
    else:
        observations.append(dict(path=str(path),note="outside named runtime and Windows roots; no file opened"))
special=EXPECTED.parent/"Lib"/"site-packages"/"distutils-precedence.pth"
report={"state":"PASS_CURRENT_FIXED_INTERPRETER_ORIGINS_AND_LINK_METADATA_SCOPED",
    "interpreter_path":str(EXPECTED),"interpreter_sha256":EXPECTED_SHA,
    "same_flags_as_r47_child":{"isolated":bool(sys.flags.isolated),"no_site":bool(sys.flags.no_site),
         "dont_write_bytecode":bool(sys.dont_write_bytecode),"utf8_mode":bool(sys.flags.utf8_mode)},
    "observed_bootstrap_modules_before_probe_imports":startup,"startup_import_search":paths,
    "loaded_images_after_probe_imports":observations,
    "distutils_pth_exists":special.is_file(),
    "distutils_hook_in_startup":"_distutils_hack" in startup,
    "scope":"live interpreter only; native image snapshot follows probe imports; module/file association background before this snapshot unqualified",
    "formal_R47_starts":0,"formal_native_starts":0,"fixture_remaining":0}
seal("probe.actual.json",report)
print(json.dumps({"state":report["state"],"before_probe_modules":len(startup),"dll_count":len(observations),
    "multiple_link_loaded":sum(r.get("nlink",0)>1 for r in observations),
    "distutils_hook_in_startup":report["distutils_hook_in_startup"]}))
