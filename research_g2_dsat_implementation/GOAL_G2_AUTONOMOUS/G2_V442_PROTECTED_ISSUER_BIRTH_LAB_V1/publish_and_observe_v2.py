"""Publish and observe one fixed protected issuer-birth laboratory case."""
import ctypes as c
from ctypes import wintypes as w
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import time
import traceback
import types

BASE = Path(__file__).resolve().parent
CODE = Path(r"D:\G2-CC02-FormalHostCode-V1")
HOST = r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"
HOST_PID = 30756
HOST_CREATED = "134406621264898708"
PARENT_ID = "ea66413a66410931fc8a1b00000002000000000000000000"
RUNTIME = CODE / "G2_PY312_MINZIP_V1"
PYTHON = Path(r"C:\Program Files\Python314\python.exe")
RECEIPT_CAP = 65536
SLOT = BASE / "protected_birth_lab.slot.json"
ACTUAL = BASE / "protected_birth_lab.actual.json"
SDK_SHA = "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d"
# Set from the already published SDK pin; this value is replaced before delivery.
MANIFEST_SHA = "1dbe42d0dcf425a1afaf3935a16096aaba925797ee6c207ffe61abb7dbd759fd"

def require(ok, label):
    if not ok:
        raise RuntimeError(label)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def seal(path, body):
    if not isinstance(body, bytes):
        body = (json.dumps(body, indent=2, ensure_ascii=True) + "\n").encode()
    require(len(body) <= RECEIPT_CAP, "SCOPED_RECEIPT_LIMIT")
    with path.open("xb", buffering=0) as stream:
        require(stream.write(body) == len(body), "SCOPED_RECEIPT_SHORT_WRITE")
        os.fsync(stream.fileno())
    return {"path": str(path), "bytes": len(body), "sha256": sha(body)}

def fixed_bytes(path, cap, digest):
    with path.open("rb", buffering=0) as handle:
        raw = handle.read(cap + 1)
    require(len(raw) <= cap and sha(raw) == digest, "FIXED_SOURCE_INTEGRITY")
    return raw

def initialize():
    require(os.getppid() == HOST_PID, "EXISTING_UNENCUMBERED_ADMIN_CONSOLE_REQUIRED")
    require(Path(sys.executable) == PYTHON and sys.flags.isolated and sys.flags.no_site
            and sys.dont_write_bytecode and sys.flags.utf8_mode, "PINNED_PYTHON_ARGUMENTS")
    plan = json.loads(fixed_bytes(BASE / "stage.json", 8192, MANIFEST_SHA))
    kinds = {"EntryLab": "g2_entry_birth_lab_v442.exe", "IssuerLab": "g2_issuer_birth_lab_v442.exe"}
    rows = plan["targets"]
    require(len(rows) == 2 and {row["role"] for row in rows} == set(kinds), "FIXED_LAB_ROLE_SET")
    for row in rows:
        require(Path(row["target"]) == CODE / kinds[row["role"]]
                and Path(row["source"]["path"]).parent == BASE
                and 0 < row["source"]["bytes"] <= 512 * 1024, "FIXED_LAB_PUBLICATION_SCOPE")
    sdk_path = CODE / "cc02_windows_host_1a8397bec67994ad.py"
    sdk_bytes = fixed_bytes(sdk_path, 262144, SDK_SHA)
    sdk = types.ModuleType("_g2_v442_fixed_observer_sdk")
    sdk.__file__ = str(sdk_path)
    sys.modules[sdk.__name__] = sdk
    exec(compile(sdk_bytes, str(sdk_path), "exec"), sdk.__dict__)
    limits = sdk.default_limits()
    limits["R2"].update(work_calls=640, tail_calls=128, work_read_bytes=4194304, tail_read_bytes=131072)
    limits["R3"].update(handles=20, named_bytes=2097152)
    limits["R4"]["files"] = 2
    payload = sum(row["source"]["bytes"] for row in rows)
    limits["R6"]["write_bytes"] = limits["R7"]["retained_bytes"] = payload
    api = sdk.Win32(sdk.new_budget(limits))
    own = sdk.verified_admin(api, job_free=True)
    api.budget.charge("open_live_bound_console_query_wait")
    console = sdk.OwnedHandle(api, api.OpenProcess(0x101000, False, HOST_PID), "admin_original_console_query_wait")
    try:
        facts = api.fingerprint(console, expected_pid=HOST_PID)
        require(facts["image"].casefold() == HOST.casefold() and str(facts["created"]) == HOST_CREATED
                and facts["exited"] == 0 and not facts["in_job"], "ORIGINAL_CONSOLE_CHANGED")
    finally:
        console.close()
    return rows, sdk, api, own, facts, payload

def win32():
    lib = c.WinDLL("kernel32", use_last_error=True)
    lib.SetDllDirectoryW.argtypes, lib.SetDllDirectoryW.restype = [w.LPCWSTR], w.BOOL
    lib.GetDllDirectoryW.argtypes, lib.GetDllDirectoryW.restype = [w.DWORD, w.LPWSTR], w.DWORD
    lib.GetCurrentProcess.argtypes, lib.GetCurrentProcess.restype = [], w.HANDLE
    lib.GetProcessTimes.argtypes = [w.HANDLE] + [c.POINTER(w.FILETIME)]*4
    lib.GetProcessTimes.restype = w.BOOL
    lib.GetProcessId.argtypes, lib.GetProcessId.restype = [w.HANDLE], w.DWORD
    lib.IsProcessInJob.argtypes, lib.IsProcessInJob.restype = [w.HANDLE,w.HANDLE,w.LPBOOL],w.BOOL
    lib.DuplicateHandle.argtypes = [w.HANDLE,w.HANDLE,w.HANDLE,w.LPHANDLE,w.DWORD,w.BOOL,w.DWORD]
    lib.DuplicateHandle.restype = w.BOOL
    lib.CloseHandle.argtypes, lib.CloseHandle.restype = [w.HANDLE], w.BOOL
    lib.WaitForSingleObject.argtypes, lib.WaitForSingleObject.restype = [w.HANDLE,w.DWORD], w.DWORD
    lib.QueryFullProcessImageNameW.argtypes = [w.HANDLE,w.DWORD,w.LPWSTR,c.POINTER(w.DWORD)]
    lib.QueryFullProcessImageNameW.restype = w.BOOL
    return lib

def process_facts(lib, handle, cost):
    values = [w.FILETIME() for _ in range(4)]
    image = c.create_unicode_buffer(1024)
    length = w.DWORD(len(image))
    in_job = w.BOOL()
    cost["calls"] += 4
    cost["output_buffer_bytes"] += 32+4+4+len(image)*2
    require(lib.GetProcessTimes(handle, *[c.byref(t) for t in values]) and
            lib.QueryFullProcessImageNameW(handle, 0, image, c.byref(length)) and
            lib.IsProcessInJob(handle, None, c.byref(in_job)), "ORIGINAL_PROCESS_OBSERVATION_FAILED")
    pid = lib.GetProcessId(handle)
    require(pid != 0, "ORIGINAL_PROCESS_ID_FAILED")
    ticks = [str(v.dwLowDateTime + (v.dwHighDateTime << 32)) for v in values[:2]]
    return {"pid": pid,"created":ticks[0],"exited":ticks[1],"image":image.value,"in_job":bool(in_job.value)}

def process_terminal(lib, handle, cost):
    values = [w.FILETIME() for _ in range(4)]
    cost["calls"] += 2
    cost["output_buffer_bytes"] += 36
    require(lib.GetProcessTimes(handle, *[c.byref(t) for t in values]), "ORIGINAL_TERMINAL_TIMES")
    pid = lib.GetProcessId(handle)
    times = [str(v.dwLowDateTime + (v.dwHighDateTime << 32)) for v in values[:2]]
    require(pid and int(times[1]) >= int(times[0]) > 0, "ORIGINAL_TERMINAL_IDENTITY")
    return {"pid":pid,"created":times[0],"exited":times[1]}

def active_directory(lib, cost):
    b = c.create_unicode_buffer(1024)
    c.set_last_error(0)
    cost["calls"] += 1
    cost["output_buffer_bytes"] += 2*len(b)
    n = lib.GetDllDirectoryW(len(b), b)
    require(n < len(b) and c.get_last_error() == 0, "DLL_SEARCH_DIRECTORY_READBACK")
    return b.value

def lab_birth_streams(proc, lib, observations):
    buffers, errors = {}, {}
    marker_ready = threading.Event()
    def drain(name, stream):
        try:
            first = b""
            if name == "stdout":
                first = stream.readline(1025)
                buffers["marker"] = first
                marker_ready.set()
            remaining = stream.read(RECEIPT_CAP - len(first) + 1)
            raw = first + remaining
            require(len(raw) <= RECEIPT_CAP, "RAW_LAB_FLOW_LIMIT")
            require(stream.read(1) == b"", "RAW_LAB_FLOW_EOF")
            buffers[name] = raw
        except BaseException as error:
            errors[name] = str(error)
            marker_ready.set()
    threads = [threading.Thread(target=drain,args=(name,getattr(proc,name)))
               for name in ("stdout","stderr")]
    for t in threads:
        t.start()
    return buffers, errors, marker_ready, threads

def main():
    rows, sdk, api, own, host, payload = initialize()
    require(not SLOT.exists() and not ACTUAL.exists(), "LAB_ONCE_ALREADY_USED")
    for row in rows:
        require(not api.exists(Path(row["target"])), "PROTECTED_TARGET_MUST_BE_NEW")
    for name in ("good-entry-stdout.raw","good-entry-stderr.raw"):
        require(not (BASE / name).exists(), "SCOPED_ENTRY_LANE_ALREADY_EXISTS")
    result = {"state":"UNKNOWN_NO_RETRY","host":host,"observer":own,"protected_targets":[],
              "publication_target_tries":0,"lab_issuer_starts":0,
              "formal_native_starts":0,"formal_issuer_qualified":False}
    guards = []
    proc = None
    copied_child = w.HANDLE()
    completed = False
    direct = {"calls":0,"output_buffer_bytes":0}
    try:
        with api.open(CODE, 0x120081, directory=True, share=3) as parent:
            parent_id = api.identity(parent, CODE, directory=True)["identity"]
            descriptor = api.descriptor(parent)
            require(parent_id == PARENT_ID and descriptor["owner"] == "S-1-5-32-544" and descriptor["protected"],
                    "PHYSICAL_CODE_PARENT")
            with api.linked_ordinary_token() as ordinary:
                require(not api.allowed_mask(descriptor["raw"], ordinary) & 0xD0156, "ORDINARY_CODE_PARENT_MUTABLE")
            bodies = []
            for row in rows:
                ref = row["source"]
                _, raw = api.file_bytes(Path(ref["path"]), ref["bytes"])
                require(len(raw) == ref["bytes"] and sha(raw) == ref["sha256"], "FIXED_LAB_BODY")
                bodies.append(raw)
            seal(SLOT, {"scope":"publish two new diagnostic images and observe one protected issuer and one diagnostic Entry",
                        "protected_targets":[row["target"] for row in rows],"protected_write_bytes_max":payload,
                        "formal_starts_max":0,"source_preflight_quota_consumed":0})
            sd = "O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;RC;;;OW)(A;;FRFX;;;" + sdk.OWNER_SID + ")"
            for row, raw in zip(rows,bodies,strict=True):
                target = Path(row["target"])
                result["publication_target_tries"] += 1
                with api.open(target, 0xC0020080, create=True, sddl=sd, share=1) as fresh:
                    origin = api.identity(fresh, target)
                    require(origin["bytes"] == 0, "NEW_TARGET_MUST_BE_EMPTY")
                    for offset in range(0,len(raw),8192):
                        api.write(fresh, raw[offset:offset+8192])
                    api.flush(fresh)
                guard, observed = sdk.hash_and_pin(api, target, row["source"]["sha256"])
                protection = api.descriptor(guard)
                guards.append((guard,target,observed,protection["sha256"]))
                with api.linked_ordinary_token() as ordinary:
                    mask = api.allowed_mask(protection["raw"], ordinary)
                    require(protection["owner"] == "S-1-5-32-544" and protection["protected"]
                            and mask & 0x21 == 0x21 and not mask & 0xD0116,
                            "PUBLISHED_TARGET_AUTHORITY")
                require(observed["identity"]==origin["identity"] and observed["bytes"]==len(raw),
                        "PUBLISHED_BODY_OR_OBJECT_CHANGED")
                result["protected_targets"].append({"role":row["role"],"path":str(target),
                        "identity":observed["identity"],"sha256":row["source"]["sha256"],"bytes":len(raw)})
            require(api.identity(parent,CODE,directory=True)["identity"]==parent_id,
                    "PUBLICATION_PARENT_CHANGED")
        target = {row["role"]:row for row in result["protected_targets"]}
        lib = win32()
        require(active_directory(lib,direct)=="","UNEXPECTED_OBSERVER_DLL_SEARCH")
        direct["calls"] += 1
        require(lib.SetDllDirectoryW(str(RUNTIME)),"PINNED_DLL_PATH")
        try:
            require(active_directory(lib,direct)==str(RUNTIME),"PINNED_DLL_PATH_READBACK")
            result["lab_issuer_starts"] = 1
            proc = subprocess.Popen([target["IssuerLab"]["path"],"--issuer-birth-lab",
                    target["IssuerLab"]["sha256"],target["EntryLab"]["sha256"]],cwd=BASE,
                    stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        finally:
            direct["calls"] += 1
            require(lib.SetDllDirectoryW(None),"OBSERVER_DLL_RESET")
        require(active_directory(lib,direct)=="","OBSERVER_DLL_RESET_READBACK")
        buffers, errs, ready, threads = lab_birth_streams(proc,lib,result)
        original = proc._handle
        issue = None
        try:
            issuer = process_facts(lib,int(original),direct)
            require(ready.wait(15),"ISSUER_BIRTH_MARKER_DEADLINE")
            raw = buffers.get("marker",b"")
            require(0 < len(raw) <= 1024 and raw.endswith(b"\n"),"ISSUER_BIRTH_MARKER_WIDTH")
            marker = json.loads(raw)
            require(marker.get("phase")=="ISSUER_BIRTH_PENDING_OBSERVER" and marker["formal_starts"]==0
                    and marker["issuer_pid"]==issuer["pid"]==proc.pid and marker["issuer_created"]==issuer["created"]
                    and issuer["exited"]=="0" and not issuer["in_job"]
                    and Path(issuer["image"])==Path(target["IssuerLab"]["path"])
                    and marker["source_guards"]==11, "ORIGINAL_ISSUER_BIRTH_DISAGREES")
            direct["calls"] += 2
            require(lib.DuplicateHandle(int(original),int(marker["entry_query_original"]),
                        lib.GetCurrentProcess(),c.byref(copied_child),0x101000,False,0),
                    "DUPLICATE_ENTRY_ORIGINAL_QUERY_WAIT")
            child_initial=process_facts(lib,copied_child,direct)
            require(child_initial["pid"]==marker["entry_pid"] and child_initial["created"]==marker["entry_created"]
                    and child_initial["exited"]=="0" and not child_initial["in_job"]
                    and Path(child_initial["image"])==Path(target["EntryLab"]["path"]),
                    "OBSERVER_ENTRY_ORIGINAL_DISAGREES")
            result["independent_birth"] = {"issuer":issuer,"entry":child_initial,
                        "marker":seal(BASE/"birth_observed.raw",raw),"observer_pid":os.getpid()}
            require(proc.stdin.write(b"R")==1,"BIRTH_ACK_SHORT_WRITE")
            proc.stdin.flush()
            result["ack_count"]=1
        except Exception as error:
            issue={"type":type(error).__name__,"message":str(error)}
        finally:
            proc.stdin.close()
        until=time.monotonic()+35
        while proc.poll() is None and time.monotonic()<until:
            time.sleep(.025)
        if proc.poll() is None:
            seal(BASE/"birth_timeout.json",{"state":"ORIGINALS_RETAINED_UNKNOWN",
                    "issuer_pid":proc.pid,"ack_count":result.get("ack_count",0),"automatic_retries":0})
            while proc.poll() is None:
                time.sleep(1)
        for t in threads:
            t.join(5)
        require(all(not t.is_alive() for t in threads),"BOTH_RAW_FLOWS_NOT_CLOSED")
        result["outer_exit"]=proc.returncode
        result["raw_streams"]={name:seal(BASE/("issuer_"+name+".raw"),buffers.get(name,b""))
                               for name in ("stdout","stderr")}
        result["independent_issuer_terminal"]=process_terminal(lib,int(original),direct)
        if copied_child.value:
            result["independent_entry_terminal"]=process_terminal(lib,copied_child,direct)
        require(issue is None and not errs and proc.returncode==0 and not buffers.get("stderr")
                and not (BASE/"birth_timeout.json").exists(), str(issue or errs))
        require(result["independent_issuer_terminal"]["created"]==issuer["created"]
                and int(result["independent_issuer_terminal"]["exited"])>=int(issuer["created"])
                and result["independent_entry_terminal"]["created"]==child_initial["created"]
                and int(result["independent_entry_terminal"]["exited"])>=int(child_initial["created"]),
                "MATCHED_ORIGINAL_TERMINAL")
        summaries=[json.loads(line) for line in buffers["stdout"].splitlines()]
        require(len(summaries)==2 and summaries[0]==marker,"BIRTH_AND_FINAL_RAW_ORDER")
        f=summaries[1]
        require(f["state"]=="PASS_COMPONENT" and f["self_backing"] and f["no_job"] and f["finals"]
                and f["entry_starts"]==1 and f["formal_starts"]==0 and f["entry_exit"]==0 and f["entry_terminal"]
                and f["stdout_eof"] and f["stderr_eof"] and f["entry_launch_copies_closed"],"LAB_RECEIPT_SCOPE")
        for guard,path,observed,desc in guards:
            require(api.identity(guard,path)["identity"]==observed["identity"]
                    and api.descriptor(guard)["sha256"]==desc,"PROTECTED_IMAGES_CHANGED_WHILE_HELD")
        for suffix,n in (("stdout","stdout"),("stderr","stderr")):
            leaf=BASE/("good-entry-"+suffix+".raw")
            raw=fixed_bytes(leaf,RECEIPT_CAP,f[n+"_sha"])
            require(len(raw)==f[n+"_bytes"],"ENTRY_RAW_BODY_WIDTH")
        result["keeper_final"]=f
        result["protected_pins_held_through_children_terminal"]=True
        completed=True
    except Exception as error:
        result["issue"]={"type":type(error).__name__,"message":str(error),"traceback":traceback.format_exc()[:5000]}
    finally:
        # Never abandon an original on a failed observation while it is still running.
        if proc and proc.poll() is None:
            if proc.stdin and not proc.stdin.closed:
                proc.stdin.close()
            seal(BASE/"birth_cleanup_pending.json",{"state":"ORIGINAL_ISSUER_RETAINED","pid":proc.pid,
                                                    "automatic_retries":0})
            while proc.poll() is None:
                time.sleep(1)
        cleanup_issues=[]
        if copied_child.value:
            try:
                direct["calls"] += 1
                status = lib.WaitForSingleObject(copied_child,0)
                if status != 0:
                    seal(BASE/"entry_original_pending.json", {"state":"ENTRY_ORIGINAL_HELD",
                          "actual_wait_status":status, "automatic_retries":0})
                    while status == 258:
                        time.sleep(1)
                        direct["calls"] += 1
                        status=lib.WaitForSingleObject(copied_child,0)
                    require(status==0,"ENTRY_TERMINAL_UNCONFIRMED")
                direct["calls"] += 1
                require(lib.CloseHandle(copied_child),"OBSERVER_ENTRY_COPY_CLOSE_UNKNOWN")
                result["entry_observer_copy_closed"]=True
            except Exception as error:
                cleanup_issues.append(str(error))
        if proc:
            try:
                proc._handle.Close()
                result["issuer_observer_original_closed"]=True
            except Exception as error:
                cleanup_issues.append(str(error))
        for guard,_,_,_ in reversed(guards):
            try:
                guard.close()
            except Exception as error:
                cleanup_issues.append(str(error))
        if cleanup_issues:
            completed=False
            result["cleanup_issues"]=cleanup_issues
        result["observer_win32_metadata"]=direct
        result["sdk_observed_budget"]=api.budget.snapshot()
        result["scope"]="protected publisher plus independently observed one diagnostic birth; formal role switches untouched"
        if completed:
            result["state"]="PASS_PROTECTED_ISSUER_ENTRY_BIRTH_LAB"
        if SLOT.exists():
            seal(ACTUAL,result)
        print(json.dumps({"state":result["state"],"issue":result.get("issue"),"formal_native_starts":0}))
    return 0 if completed else 2

if __name__ == "__main__":
    raise SystemExit(main())
