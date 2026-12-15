"""Use three owned subprocesses to exercise original-handle registration."""

import argparse
from contextlib import ExitStack
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
import msvcrt
from pathlib import Path
import subprocess
import sys
import time
from types import ModuleType, SimpleNamespace
import _winapi


HERE = Path(__file__).resolve().parent
SDK = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")


def load(path, expected, name):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError("FIXTURE_SOURCE_CHANGED:" + path.name)
    module = ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


def rights(original):
    basic = (wintypes.ULONG * 14)()
    returned = wintypes.ULONG()
    query = ctypes.WinDLL(r"C:\Windows\System32\ntdll.dll").NtQueryObject
    query.argtypes = (wintypes.HANDLE, wintypes.ULONG, ctypes.c_void_p, wintypes.ULONG, ctypes.POINTER(wintypes.ULONG))
    query.restype = wintypes.LONG
    status = query(original.value, 0, ctypes.byref(basic), ctypes.sizeof(basic), ctypes.byref(returned))
    if status != 0 or not 8 <= returned.value <= ctypes.sizeof(basic):
        raise ValueError("FIXTURE_GRANTED_ACCESS_QUERY")
    return basic[1]


def delta(before, after):
    return {key: after[key] - before[key] for key in
            ("calls", "read_requests", "tail_calls", "tail_read_requests", "live_handles")}


def directed_adoptions(sdk, module, payload):
    api = sdk.Win32(sdk.new_budget(sdk.default_limits()))
    open_by_pid = []

    def reject_pid_open(*args):
        open_by_pid.append(1)
        raise ValueError("FIXTURE_OPEN_BY_PID")

    api.OpenProcess = reject_pid_open
    results = []
    with sdk.OwnedHandle(api, payload["manager_copy"], "fixture_manager_original") as manager:
        module.verify_original(api, manager, payload["manager_birth"])
        for kind, birth in (("matched", payload["observer_a"]), ("mismatched_original", payload["observer_b"]),
                            ("mismatched_time", payload["observer_a"] | {"created": payload["observer_a"]["created"] - 1})):
            before = api.budget.snapshot()
            issue = None
            granted = None
            with ExitStack() as held:
                try:
                    original = module.adopt_observer_original(sdk, api, held, manager, payload["offered"], birth)
                except ValueError as error:
                    issue = str(error)
                after = api.budget.snapshot()
                if issue is None:
                    granted = rights(original)
                    module.require(kind == "matched" and granted == module.QUERY_WAIT,
                                   "FIXTURE_WRONG_ADOPTION_OR_EXCESS_ACCESS")
                    original.close(tail=True)
                else:
                    expected = ("REGISTRATION_ORIGINAL_PID_MISMATCH" if kind == "mismatched_original"
                                else "REGISTRATION_ORIGINAL_BIRTH_MISMATCH")
                    module.require(kind != "matched" and issue == expected, "FIXTURE_ADOPTION_REFUSAL")
            module.require(api.budget.live_handles==1 and not api.budget.retained,
                           "FIXTURE_REGISTRATION_CLOSE_UNCONFIRMED")
            results.append({"case":kind,"issue":issue,"granted_access":granted,"adopt_meter":delta(before,after)})
    module.require(not api.budget.live_handles and not open_by_pid,"FIXTURE_RETENTION_OR_PID_OPEN")
    print(json.dumps({"cases":results,"open_process_calls":len(open_by_pid),"all_handles_closed":True},
                     separators=(",",":")),flush=True)


def ready(module, proc, role, stages):
    runtime=ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll",use_last_error=True)
    peek=runtime.PeekNamedPipe
    peek.argtypes=(wintypes.HANDLE,ctypes.c_void_p,wintypes.DWORD,ctypes.c_void_p,
                   ctypes.POINTER(wintypes.DWORD),ctypes.c_void_p)
    peek.restype=wintypes.BOOL
    output_handle=msvcrt.get_osfhandle(proc.stdout.fileno())
    cutoff=time.monotonic()+5
    while time.monotonic()<cutoff:
        available=wintypes.DWORD()
        module.require(peek(output_handle,None,0,None,ctypes.byref(available),None),
                       "FIXTURE_READY_PIPE_UNAVAILABLE:"+role)
        if available.value>=6:
            module.require(proc.stdout.read(6)==b"READY\n","FIXTURE_READY_FRAME:"+role)
            stages.append({"role":role,"pid":proc.pid,"state":"READY_FRAME"})
            return
        module.require(proc.poll() is None,"FIXTURE_EARLY_EXIT:"+role)
        time.sleep(0.01)
    raise TimeoutError("FIXTURE_READY_DEADLINE:"+role)


def emit_ready():
    sys.stdout.buffer.write(b"READY\n")
    sys.stdout.buffer.flush()


def fingerprint(api, proc):
    return api.fingerprint(SimpleNamespace(value=int(proc._handle)),expected_pid=proc.pid)


def finish(module, api, proc, born, *, idle):
    stdout,stderr = proc.communicate(input=b"X",timeout=7)
    ended=api.terminal_fingerprint(SimpleNamespace(value=int(proc._handle)),born)
    ended["image_and_job_observed"]="VERIFIED_LIVE_AFTER_READY_BEFORE_WORK_RELEASE"
    module.require(ended["created"]==born["created"] and ended["exited"]>0
                   and api.GetProcessId(int(proc._handle))==proc.pid and proc.returncode==0
                   and not stderr and len(stdout)<=4096, "FIXTURE_ORIGINAL_TERMINAL")
    if idle:
        module.require(not stdout, "FIXTURE_IDLE_OUTPUT")
    return stdout, ended | {"exit":proc.returncode,"stdout_eof":True,"stderr_eof":True,
                           "post_ready_stdout_sha256":sha256(stdout).hexdigest(),"post_ready_stdout_bytes":len(stdout)}


def spawn(command, copies=()):
    startup = subprocess.STARTUPINFO(lpAttributeList={"handle_list": list(copies)}) if copies else None
    return subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                            startupinfo=startup, close_fds=True, creationflags=8)


def test(sdk, module, module_sha, stages):
    api=sdk.Win32(sdk.new_budget(sdk.default_limits()))
    command=[sys.executable,"-I","-S","-B","-X","utf8",str(Path(__file__)),module_sha]
    processes=[]
    try:
        a=spawn(command+["--idle"])
        processes.append(a)
        b=spawn(command+["--idle"])
        processes.append(b)
        ready(module,a,"observer_a",stages)
        ready(module,b,"observer_b",stages)
        birth_a,birth_b=fingerprint(api,a),fingerprint(api,b)
        stages.append({"state":"TWO_OBSERVERS_FINGERPRINTED_LIVE","births":[birth_a,birth_b]})
        module.require(a.pid!=b.pid and birth_a["image"]==birth_b["image"]
                       and not birth_a["exited"] and not birth_b["exited"],"FIXTURE_DISTINCT_LIVE_SAME_IMAGE")
        own=_winapi.GetCurrentProcess()
        manager_birth=api.fingerprint(SimpleNamespace(value=own),expected_pid=api.GetProcessId(own))
        monitor=_winapi.DuplicateHandle(own,own,own,module.QUERY_WAIT|0x40,True,0)
        try:
            payload={"manager_copy":int(monitor),"manager_birth":manager_birth,"offered":int(a._handle),
                     "observer_a":birth_a,"observer_b":birth_b}
            authority=spawn(command+["--adopt",json.dumps(payload,separators=(",",":"))],(monitor,))
            processes.append(authority)
        finally:
            _winapi.CloseHandle(monitor)
        ready(module,authority,"authority",stages)
        authority_birth=fingerprint(api,authority)
        module.require(authority_birth["exited"]==0,"FIXTURE_AUTHORITY_LIVE")
        stages.append({"state":"AUTHORITY_FINGERPRINTED_LIVE","birth":authority_birth})
        stdout,authority_result=finish(module,api,authority,authority_birth,idle=False)
        result=json.loads(stdout)
        stages.append({"state":"AUTHORITY_TRUE_TERMINAL","terminal":authority_result,"return":result})
        module.require(len(result["cases"])==3 and result["open_process_calls"]==0,"FIXTURE_REGISTRATION_REPORT")
        _,terminal_a=finish(module,api,a,birth_a,idle=True)
        _,terminal_b=finish(module,api,b,birth_b,idle=True)
        return result | {"originals_verified_terminal":{"observer_a":terminal_a,"observer_b":terminal_b,
                                                        "authority":authority_result},
                        "source_observers_live_when_offered":[birth_a,birth_b]}
    finally:
        for process in reversed(processes):
            if process.poll() is None:
                process.kill()
                process.communicate(timeout=5)
            process._handle.Close()


def save(name, value):
    with (HERE / name).open("x",encoding="utf-8",newline="\n") as handle:
        json.dump(value,handle,ensure_ascii=False,indent=2)
        handle.write("\n")


def main():
    parser=argparse.ArgumentParser(add_help=False)
    parser.add_argument("module_sha")
    parser.add_argument("--idle",action="store_true")
    parser.add_argument("--adopt")
    args=parser.parse_args()
    if args.idle:
        emit_ready()
        return 0 if sys.stdin.buffer.read(1)==b"X" else 2
    sdk=load(SDK,"1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d","_v672_sdk")
    module=load(HERE.parent/"G2_V672_NATIVE_AUTHORITY_ORIGINAL_REGISTRATION_V1"/"authority_observer_registration.py",
                args.module_sha,"_v672_registration")
    if args.adopt:
        emit_ready()
        module.require(sys.stdin.buffer.read(1)==b"X","FIXTURE_AUTHORITY_RELEASE_BYTE")
        directed_adoptions(sdk,module,json.loads(args.adopt))
        return 0
    save("probe.intent.json",{"module_sha256":args.module_sha,"allowed_owned_children":3,"formal_native_starts":0})
    record={"state":"UNKNOWN_NO_RETRY","formal_native_starts":0,"formal_native_remaining":1,
            "module_sha256":args.module_sha,"phases":[],"prior_attempt":"V672_UNKNOWN_NO_RETRY"}
    try:
        record["observed"]=test(sdk,module,args.module_sha,record["phases"])
        record["state"]="RETAINED_ORIGINAL_ADOPTED_AND_BOTH_MISMATCHES_REFUSED"
    except Exception as err:
        record["issue"]={"type":type(err).__name__,"message":str(err)[:256]}
    save("probe.actual.json",record)
    print(json.dumps({"state":record["state"]}))
    return 2 if record["state"]=="UNKNOWN_NO_RETRY" else 0


if __name__=="__main__":
    raise SystemExit(main())
