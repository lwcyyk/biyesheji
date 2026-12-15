"""Ordinary creator/Entry/Root-stub original-handle adoption control."""
from pathlib import Path
from hashlib import sha256
import ctypes
from ctypes import wintypes
import json
import subprocess
import threading

HERE=Path(__file__).resolve().parent
SDK=Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")

def need(ok):
    if not ok:raise ValueError("V554_CONTROL_SCOPE")

def save(path,body):
    with path.open("xb") as f:f.write(body)

def jsave(path,record):
    save(path,(json.dumps(record,ensure_ascii=True,indent=2)+"\n").encode())

def born(handle):
    k=ctypes.WinDLL("kernel32",use_last_error=True)
    get=k.GetProcessTimes
    get.argtypes=[wintypes.HANDLE,*([ctypes.POINTER(wintypes.FILETIME)]*4)]
    get.restype=wintypes.BOOL
    ft=[wintypes.FILETIME() for _ in range(4)]
    need(get(handle,*(ctypes.byref(f) for f in ft)))
    return [int(x.dwLowDateTime)|(int(x.dwHighDateTime)<<32) for x in ft[:2]]

def main():
    build=json.loads((HERE/"build.actual.json").read_bytes())
    for x in build.values():
        body=(HERE/x["image"]).read_bytes()
        need(len(body)==x["bytes"] and sha256(body).hexdigest()==x["sha256"])
    j={"attempts":1,"automatic_retries":0,"scope":"two controlled ordinary fixture children",
       "formal_native_starts":0,"protected_writes":0}
    jsave(HERE/"control.slot.json",j)
    native=ctypes.CDLL(str(HERE/"adopt_control.dll"))
    adopt=native.AdoptFixtureOffer
    adopt.argtypes=[wintypes.HANDLE,wintypes.DWORD,ctypes.c_uint64,
        ctypes.c_wchar_p,ctypes.c_wchar_p,ctypes.c_wchar_p,
        ctypes.c_char_p,ctypes.c_size_t,ctypes.c_void_p,ctypes.c_size_t]
    adopt.restype=ctypes.c_int
    verify_end=native.ObserveFixtureOfferEnd
    verify_end.argtypes=[ctypes.c_void_p,ctypes.c_size_t];verify_end.restype=ctypes.c_int
    entry,root,raw=(HERE/x for x in ("entry_fixture.exe","root_stub.exe","owned-entry-root-output.raw"))
    p=subprocess.Popen([str(entry),str(root),str(raw)],cwd=HERE,stdin=subprocess.PIPE,
                       stdout=subprocess.PIPE,stderr=subprocess.PIPE,close_fds=True,bufsize=0)
    h=int(p._handle)
    b,e=born(h)
    need(b and not e)
    message=p.stdout.readline(513)
    if not message or len(message)>512 or not message.endswith(b"\n"):
        jsave(HERE/"pending.json",{"state":"ENTRY_OFFER_MISSING_OR_UNKNOWN","entry_pid":p.pid,"entry_created":str(b)})
        threading.Event().wait()
    report=ctypes.create_string_buffer(2048)
    rv=adopt(h,p.pid,b,str(entry),str(root),str(raw),message,len(message),report,len(report))
    if rv!=0:
        jsave(HERE/"pending.json",{"state":"ADOPTION_UNCONFIRMED_ORIGINAL_HELD","entry_pid":p.pid,
                                 "entry_created":str(b),"control_code":rv})
        threading.Event().wait()
    adopted=json.loads(report.value)
    status=json.loads(message)
    need(adopted["root_pid"]==status["root_pid"] and adopted["root_created"]==status["root_created"]
         and adopted["raw_file_id"]==status["raw_file_id"] and adopted["raw_bytes"]==0)
    tail,stderr=p.communicate(input=b"F",timeout=8)
    b1,e1=born(h)
    need(b1==b and e1>=b and p.returncode==0 and not tail and not stderr)
    terminal=ctypes.create_string_buffer(2048)
    need(verify_end(terminal,len(terminal))==0)
    rv2=json.loads(terminal.value)
    need(rv2["root_pid"]==adopted["root_pid"] and rv2["root_exit"]==86
         and rv2["original_terminal"] and rv2["all_handles_closed"] and rv2["source_end_matches"])
    p._handle.Close()
    need(not (HERE/"ROOT_STUB_ENTERED.marker").exists())
    save(HERE/"entry.stdout.raw",message+tail)
    save(HERE/"entry.stderr.raw",stderr)
    final={**j,"state":"PASS_ORIGINAL_ENTRY_OFFER_AND_DERIVED_ROOT",
           "entry_original":{"pid":p.pid,"created":str(b),"exited":str(e1),"exit":p.returncode,"closed":True},
           "entry_stdout_eof":True,"entry_stderr_eof":True,"offer_raw_sha256":sha256(message).hexdigest(),
           "adopted":adopted,"derived_root_terminal":rv2,"root_stub_resumed":False}
    jsave(HERE/"control.actual.json",final)
    print(json.dumps(final,ensure_ascii=True))
if __name__=="__main__":
    main()
