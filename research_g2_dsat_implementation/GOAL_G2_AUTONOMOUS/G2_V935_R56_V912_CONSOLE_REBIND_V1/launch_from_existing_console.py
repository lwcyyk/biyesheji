"""One exact R56 V912 preparation from the already elevated, bound console."""
import ctypes as c
from ctypes import wintypes as w
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import threading

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
PARENT = 14520
PARENT_BORN = 134413599898703617
PARENT_EXE = Path(r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe")
OWNER = "S-1-5-21-3999791725-3004789629-844009965-1001"
HOME = HERE
PUBLISHER = HOME / "publish.py"
PLAN = HOME / "plan.json"
PREP_ACTUAL = HOME / "publication.actual.json"
TARGET = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V912")
PYTHON = Path(r"C:\Program Files\Python314\python.exe")
PYTHON_SHA = "467014615a5255aca450ae88100dd2caf887da87657f00e3c2171ec44a685aec"
PUBLISHER_SHA = "1bef5d2f61946f4e97faca348ff57d4397e25736c899175c19d88abb5e2f7773"
PLAN_SHA = "7005bb0ffe58dfdf8982add0c8298a005f1d48485874fa1071fa5f6f750b87bd"
RAW_CAP = 32768
CREATE_TIMEOUT_MS = 150000
CHILD_LOADER = (
    "import sys;from pathlib import Path;from _sha2 import sha256;"
    "p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read(12062);f.close();"
    "assert len(b)==12061 and sha256(b).hexdigest()=='" + PUBLISHER_SHA + "';"
    "exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})"
)

def digest(body):
    return hashlib.sha256(body).hexdigest()

def exact(path, size, expected):
    with path.open("rb", buffering=0) as stream:
        body = stream.read(size + 1)
    if len(body) != size or digest(body) != expected:
        raise ValueError("V935_INPUT_CHANGED")
    return body

def store(path, data, maximum):
    if len(data) > maximum:
        raise ValueError("V935_OUTPUT_CAP")
    with path.open("xb") as stream:
        if stream.write(data) != len(data):
            raise OSError("V935_SHORT_WRITE")
        stream.flush()
        os.fsync(stream.fileno())
    return {"path": str(path), "bytes": len(data), "sha256": digest(data)}

def save_json(path, value, maximum=65536):
    return store(path, (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode(), maximum)

class Win:
    def __init__(self):
        k = c.WinDLL("kernel32", use_last_error=True)
        a = c.WinDLL("advapi32", use_last_error=True)
        p = c.c_void_p
        self.current = self.bind(k,"GetCurrentProcess",w.HANDLE)
        self.open = self.bind(k,"OpenProcess",w.HANDLE,w.DWORD,w.BOOL,w.DWORD)
        self.close = self.bind(k,"CloseHandle",w.BOOL,w.HANDLE)
        self.wait = self.bind(k,"WaitForSingleObject",w.DWORD,w.HANDLE,w.DWORD)
        self.pid = self.bind(k,"GetProcessId",w.DWORD,w.HANDLE)
        self.times = self.bind(k,"GetProcessTimes",w.BOOL,w.HANDLE,*([c.POINTER(w.FILETIME)]*4))
        self.exit = self.bind(k,"GetExitCodeProcess",w.BOOL,w.HANDLE,c.POINTER(w.DWORD))
        self.image = self.bind(k,"QueryFullProcessImageNameW",w.BOOL,w.HANDLE,w.DWORD,w.LPWSTR,c.POINTER(w.DWORD))
        self.free = self.bind(k,"LocalFree",p,p)
        self.token = self.bind(a,"OpenProcessToken",w.BOOL,w.HANDLE,w.DWORD,c.POINTER(w.HANDLE))
        self.info = self.bind(a,"GetTokenInformation",w.BOOL,w.HANDLE,c.c_int,p,w.DWORD,c.POINTER(w.DWORD))
        self.sid_to_text = self.bind(a,"ConvertSidToStringSidW",w.BOOL,p,c.POINTER(p))

    @staticmethod
    def bind(library, name, result, *args):
        f = getattr(library,name)
        f.restype, f.argtypes = result, args
        return f

    @staticmethod
    def require(ok, action):
        if not ok:
            raise c.WinError(c.get_last_error(),action)

    def birth(self, handle):
        times = [w.FILETIME() for _ in range(4)]
        self.require(self.times(handle, *(c.byref(ft) for ft in times)),"process time")
        as_int = lambda v: v.dwLowDateTime | v.dwHighDateTime << 32
        return {"pid":self.pid(handle),"created":str(as_int(times[0])),"exited":str(as_int(times[1]))}

    def image_path(self, handle):
        data = c.create_unicode_buffer(1024)
        width = w.DWORD(len(data))
        self.require(self.image(handle,0,data,c.byref(width)) and width.value<len(data),"image path")
        return Path(data.value)

    def token_kind(self, process):
        identity = w.HANDLE()
        self.require(self.token(process,8,c.byref(identity)),"read process token")
        try:
            def named(kind, width):
                data = c.create_string_buffer(width)
                used = w.DWORD()
                self.require(self.info(identity,kind,data,width,c.byref(used)) and 0<used.value<=width,
                             "read process token field")
                return data
            user = named(1,512)
            text = c.c_void_p()
            self.require(self.sid_to_text(c.c_void_p.from_buffer(user),c.byref(text)),"SID association")
            try:
                owner = c.wstring_at(text)
            finally:
                self.free(text)
            return {"owner":owner,"type":int.from_bytes(named(8,4).raw,"little"),
                    "elevation":int.from_bytes(named(20,4).raw,"little"),
                    "appcontainer":int.from_bytes(named(29,4).raw,"little")}
        finally:
            self.require(self.close(identity),"close queried token")

def capture(stream, summary):
    prefix = bytearray()
    left = RAW_CAP + 1
    reads = 0
    try:
        while left:
            requested = min(left, 4096)
            left -= requested
            reads += 1
            chunk = stream.read(requested)
            if not chunk:
                summary["eof"] = True
                break
            if len(prefix) + len(chunk) > RAW_CAP:
                prefix.extend(chunk[:RAW_CAP-len(prefix)])
                summary["issue"] = "STREAM_CAP"
                break
            prefix.extend(chunk)
        if not summary["eof"] and summary["issue"] is None:
            summary["issue"] = "STREAM_REQUEST_CAP"
    except Exception as error:
        summary["issue"] = type(error).__name__
    finally:
        summary["raw"] = bytes(prefix)
        summary["read_requested"] = RAW_CAP + 1 - left
        summary["read_calls"] = reads
        try:
            stream.close()
        except OSError:
            summary["issue"] = "STREAM_CLOSE_UNCONFIRMED"

def publication_matches(plan, actual):
    expected = {row["relative"]: row for row in plan["source_files"]}
    observed = {row["relative"]: row for row in actual.get("files", [])}
    return (actual.get("state") == "PREPARED_READONLY_RUNTIME_TREE"
            and actual.get("plan_sha256") == PLAN_SHA
            and Path(actual.get("target_root","")) == TARGET
            and actual.get("tracked_handles_after") == actual.get("retained_unknown_objects") == 0
            and actual.get("cleanup_issues") == []
            and len(expected) == len(observed) == len(actual["files"]) == 22
            and len(actual.get("directories", [])) == 1
            and all(name in observed and observed[name].get("same_original_handle") is True
                    and observed[name].get("EOF") is True and observed[name].get("original_closed") is True and
                    (observed[name]["path"], observed[name]["bytes"], observed[name]["sha256"]) ==
                    (row["target"], row["bytes"], row["sha256"])
                    for name, row in expected.items()))

def main():
    if (os.getppid() != PARENT or Path(sys.executable) != PYTHON or not
            (sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode)):
        raise RuntimeError("V935_BOUND_ADMIN_CONSOLE_REQUIRED")
    exact(PYTHON, 106328, PYTHON_SHA)
    exact(PUBLISHER, 12061, PUBLISHER_SHA)
    plan = json.loads(exact(PLAN, 11136, PLAN_SHA))
    if Path(plan["target_root"]) != TARGET or plan["files"] != 22 or plan["payload_bytes"] != 370391:
        raise ValueError("V935_PLAN_SCOPE")
    if any(p.exists() for p in (HERE/"launch.slot.json", HERE/"launch.pending.json", HERE/"launch.actual.json",
                                HERE/"stdout.raw", HERE/"stderr.raw", TARGET, PREP_ACTUAL,
                                HOME/"publication.journal.jsonl")):
        raise RuntimeError("V935_ALREADY_ATTEMPTED")
    old_home = BASE / "G2_V935_R56_V912_PROTECTED_PUBLICATION_HANDOFF_V1"
    if any((old_home/name).exists() for name in ('launch.slot.json', 'launch.pending.json', 'launch.actual.json', 'stdout.raw', 'stderr.raw', 'publication.journal.jsonl', 'publication.actual.json', 'independent_readback.actual.json')):
        raise RuntimeError("V935_SUPERSEDED_ATTEMPT_ALREADY_RECORDED")
    win = Win()
    parent = win.open(0x101000,False,PARENT)
    win.require(parent,"open exact original console")
    try:
        expected_token = {"owner":OWNER,"type":1,"elevation":1,"appcontainer":0}
        console = win.birth(parent)
        if (console != {"pid":PARENT,"created":str(PARENT_BORN),"exited":"0"} or
            win.wait(parent,0) != 258 or win.image_path(parent) != PARENT_EXE or
            win.token_kind(parent) != expected_token or win.token_kind(win.current()) != expected_token):
            raise RuntimeError("V935_ORIGINAL_CONSOLE_AUTHORITY")
        slot = save_json(HERE/"launch.slot.json",{"state":"PREPARATION_CREATE_INTENT",
                        "console_identity":console,"target":str(TARGET),
                        "publisher_sha256":PUBLISHER_SHA,"plan_sha256":PLAN_SHA,"preparation_attempts_max":1},8192)
        args = [str(PYTHON),"-I","-S","-B","-X","utf8","-c",CHILD_LOADER,str(PUBLISHER)]
        try:
            child = subprocess.Popen(args,cwd=HOME,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,
                                     stderr=subprocess.PIPE,shell=False,bufsize=0)
        except OSError as error:
            save_json(HERE/"launch.actual.json",{"state":"UNKNOWN_CREATE_RETURN",
                      "slot":slot,"win32":getattr(error,"winerror",None),"automatic_retries":0})
            return 2
        original = child._handle
        result = {"state":"UNKNOWN","slot":slot,"formal_starts":0,"automatic_retries":0}
        drains = {"stdout":{"eof":False,"issue":None}, "stderr":{"eof":False,"issue":None}}
        threads = [threading.Thread(target=capture,args=(getattr(child,name),row))
                   for name,row in drains.items()]
        original_closed = False
        born = None
        try:
            for t in threads:
                t.start()
            born = win.birth(original)
            waited = win.wait(original,CREATE_TIMEOUT_MS)
            if waited == 258:
                save_json(HERE/"launch.pending.json",{"state":"ORIGINAL_HELD_PENDING_TERMINAL",
                          "slot":slot,"initial":born,"wait_return":waited,"automatic_retries":0},8192)
                waited = win.wait(original,0xffffffff)
            if waited != 0:
                raise OSError("ORIGINAL_PROCESS_WAIT_UNKNOWN", waited)
            ended = win.birth(original)
            value = w.DWORD()
            win.require(win.exit(original,c.byref(value)),"original exit")
            child.returncode = int(value.value)
            result.update(original_birth=born,original_terminal=ended,exit_code=child.returncode,
                          original_identity_confirmed=born["pid"]==ended["pid"]==child.pid
                          and born["created"]==ended["created"] and int(ended["exited"])>0)
            for t in threads:
                t.join(2)
            if any(t.is_alive() for t in threads):
                raise OSError("AFTER_TERMINAL_STREAMS_UNCONFIRMED")
            result["streams"] = {name:{**store(HERE/(name+".raw"),row["raw"],RAW_CAP),
                                      "EOF":row["eof"],"issue":row["issue"],
                                      "read_requested":row["read_requested"],"read_calls":row["read_calls"]}
                                for name,row in drains.items()}
            original.Close()
            original_closed = True
            result["original_handle_closed"] = True
            if PREP_ACTUAL.is_file():
                with PREP_ACTUAL.open("rb",buffering=0) as stream:
                    body = stream.read(262145)
                if len(body) <= 262144:
                    try:
                        part=json.loads(body)
                        result["publication_matched"] = publication_matches(plan,part)
                        result["publication"] = {"bytes":len(body),"sha256":digest(body)}
                    except (ValueError, KeyError, TypeError):
                        result["publication_matched"] = False
            if (not (HERE/"launch.pending.json").exists() and child.returncode==0 and
                result["original_identity_confirmed"] and result.get("publication_matched") is True and
                all(row["EOF"] and row["issue"] is None for row in result["streams"].values())):
                result["state"]="PREPARATION_PROCESS_TERMINAL_AND_PUBLICATION_MATCHED"
        except Exception as error:
            result["state"] = "UNKNOWN"
            result["issue"] = {"type":type(error).__name__,"detail":str(error)[:384]}
            result["initial_when_observed"] = born
            result["original_handle_closed"] = original_closed
            result["retained_in_operator_process"] = not original_closed
            try:
                save_json(HERE/"launch.actual.json",result)
            finally:
                # Keep the real handle in this live, already-authorized operator
                # process when terminal custody cannot be established.
                if not original_closed:
                    threading.Event().wait()
            return 3
        save_json(HERE/"launch.actual.json",result)
        return 0 if result["state"]=="PREPARATION_PROCESS_TERMINAL_AND_PUBLICATION_MATCHED" else 3
    finally:
        win.require(win.close(parent),"close original console query reference")

if __name__ == "__main__":
    raise SystemExit(main())
