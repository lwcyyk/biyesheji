"""One suspended harmless child with a closed-before-resume bootstrap pipe."""
import _sha2
import _winapi
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import time
import types

here = Path(__file__).resolve().parent
child_path = here / "child.py"
python = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe")
assert Path(sys.executable) == python
assert _sha2.sha256(python.read_bytes()).hexdigest() == "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
v9 = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V9")
refs = {"g2_platform_abi.cp312-win_amd64.pyd": "515adde06b61c0d7001c911a96c14f5b736480b4e4ffe9172cc58f56b68909eb",
        "r56_descriptor.py": "95290cdefe2b8e1c0afb63248829ff27e69fc0767b119f9e7e8d77ce9a375aa9",
        "file_facade.py": "fcd8dda5b930d0112ccda586e148003020c8e859a11197372d1bd00f91e3c6f1",
        "process_facade.py": "56a1993721e5798059665d956266b1686e19e6e3572050a13c9728224519a479",
        "direct_sdk.py": "89c95210adbf9e613bfd37622f1f9325e17b3e46d2fdc01ba81bec5c4a75f6bb"}
for leaf, digest in refs.items():
    assert _sha2.sha256((v9 / leaf).read_bytes()).hexdigest() == digest
sys.path.insert(0, str(v9))
import g2_platform_abi as abi
import direct_sdk as sdk

class Budget:
    def __init__(self):
        self.calls, self.read_bytes, self.live_handles, self.retained = 0, 0, 0, []
        self._lock = threading.RLock()
    def charge(self, operation, *, calls=1, read=0, **kwargs):
        self.calls += calls
        self.read_bytes += read
    def hold(self):
        self.live_handles += 1
    def released(self):
        self.live_handles -= 1

budget = Budget()
api = sdk.Win32(budget, abi)
journal = (here / "journal.jsonl").open("xb", buffering=0)
handles, close_results, child_result = {}, [], None
terminal = False
result = {"schema": "r56-v11-cross-process-frame/1", "state": "UNKNOWN", "formal_native_starts": 0,
          "failed_w_workload_rerun": False, "create_calls": 0, "write_calls": 0, "resume_calls": 0,
          "termination_calls": 0, "events": []}

def log(stage, **values):
    row = {"stage": stage, **values}
    data = (json.dumps(row, ensure_ascii=True, separators=(",", ":")) + "\n").encode()
    assert len(data) <= 4096 and journal.write(data) == len(data)
    os.fsync(journal.fileno())
    result["events"].append(row)

def close(name):
    handle = handles.pop(name, None)
    if handle is None:
        return
    try:
        _winapi.CloseHandle(handle)
        close_results.append({"name": name, "returned": True})
    except BaseException as error:
        close_results.append({"name": name, "returned": False, "issue": type(error).__name__})
        raise

def drain(name):
    data = bytearray()
    requests = 0
    while True:
        requests += 1
        try:
            part, error = _winapi.ReadFile(handles[name], 4096, False)
        except BrokenPipeError as exc:
            assert exc.winerror == 109
            return bytes(data), requests, True
        assert error == 0 and part
        data.extend(part)
        assert len(data) <= 8192

try:
    parent_facts = api.fingerprint(types.SimpleNamespace(value=(1 << 64) - 1), expected_pid=os.getpid())
    assert parent_facts["exited"] == 0 and Path(parent_facts["image"]) == python
    parent_identity = {"pid": parent_facts["pid"], "creation_ticks": parent_facts["created"], "image": parent_facts["image"]}
    for prefix in ("in", "out", "err"):
        handles[prefix + "_r"], handles[prefix + "_w"] = _winapi.CreatePipe(None, 0)
    for name in ("in_r", "out_w", "err_w"):
        os.set_handle_inheritable(handles[name], True)
    for name in ("in_w", "out_r", "err_r"):
        os.set_handle_inheritable(handles[name], False)
    inherit_flags = {name: os.get_handle_inheritable(handle) for name, handle in handles.items()}
    assert inherit_flags == {"in_r": True, "in_w": False, "out_r": False, "out_w": True, "err_r": False, "err_w": True}
    startup = subprocess.STARTUPINFO()
    startup.dwFlags |= _winapi.STARTF_USESTDHANDLES
    startup.hStdInput, startup.hStdOutput, startup.hStdError = handles["in_r"], handles["out_w"], handles["err_w"]
    startup.lpAttributeList = {"handle_list": [handles["in_r"], handles["out_w"], handles["err_w"]]}
    child_stdin = handles["in_r"]
    argv = [str(python), "-I", "-S", "-B", "-X", "utf8", str(child_path), str(child_stdin)]
    flags = 0x00000004 | 0x00080000 | 0x08000000 | 0x00000400
    log("CREATE_INTENT", child_sha256=_sha2.sha256(child_path.read_bytes()).hexdigest(), flags=flags)
    result["create_calls"] = 1
    hp, ht, pid, tid = _winapi.CreateProcess(str(python), subprocess.list2cmdline(argv), None, None, True, flags,
                                            {"SystemRoot": r"C:\Windows", "WINDIR": r"C:\Windows"}, str(here), startup)
    handles["process"], handles["thread"] = hp, ht
    child_facts = api.fingerprint(types.SimpleNamespace(value=hp), expected_pid=pid)
    assert child_facts["exited"] == 0 and Path(child_facts["image"]) == python
    log("CREATED_SUSPENDED", pid=pid, tid=tid, created=str(child_facts["created"]), inherited=inherit_flags)
    for name in ("in_r", "out_w", "err_w"):
        close(name)
    packet = {"nonce": bytes(range(32)).hex(), "policy_sha256": "a" * 64, "parent": parent_identity, "child_pid": pid}
    body = (json.dumps(packet, ensure_ascii=True, sort_keys=True, separators=(",", ":")) + "\n").encode()
    wire = len(body).to_bytes(4, "little") + body
    assert len(wire) <= 4096
    log("WRITE_INTENT", requested=len(wire))
    result["write_calls"] = 1
    written, write_error = _winapi.WriteFile(handles["in_w"], wire, False)
    assert written == len(wire) and write_error == 0
    log("WRITE_RETURNED", written=written)
    close("in_w")
    log("WRITER_CLOSED_BEFORE_RESUME")
    log("RESUME_INTENT")
    result["resume_calls"] = 1
    frame = abi.Frame()
    abi.invoke(frame, list(abi.API_NAMES).index("ResumeThread"), (ht,))
    resumed = frame.snapshot()
    assert resumed["stage"] == 2 and resumed["raw_return"] == 1
    frame.ack()
    log("RESUME_RETURNED", previous_count=resumed["raw_return"])
    close("thread")
    waited = _winapi.WaitForSingleObject(hp, 15000)
    assert waited == 0
    terminal = True
    exit_code = _winapi.GetExitCodeProcess(hp)
    log("ORIGINAL_PROCESS_TERMINAL", exit_code=exit_code)
    stdout, stdout_requests, stdout_eof = drain("out_r")
    stderr, stderr_requests, stderr_eof = drain("err_r")
    for name, data in (("child.stdout.raw", stdout), ("child.stderr.raw", stderr)):
        with (here / name).open("xb", buffering=0) as stream:
            assert stream.write(data) == len(data)
            os.fsync(stream.fileno())
    log("STREAMS_CAPTURED", stdout_bytes=len(stdout), stderr_bytes=len(stderr), stdout_eof=stdout_eof, stderr_eof=stderr_eof)
    child_result = json.loads(stdout)
    assert exit_code == 0 and not stderr and child_result["state"] == "PASS_SCOPED_COMPONENT"
    assert child_result["identity"] == {"pid": pid, "creation_ticks": child_facts["created"], "image": child_facts["image"]}
    assert child_result["parent"] == parent_identity and child_result["frame_sha256"] == _sha2.sha256(body).hexdigest()
    assert child_result["frame_body_bytes"] == len(body) and child_result["stdin_closed"]
    result.update(state="PASS_SCOPED_COMPONENT", parent_identity=parent_identity, child_identity=child_facts,
                  inherited_handle=child_stdin, packet_bytes=len(body), wire_bytes=len(wire),
                  packet_sha256=_sha2.sha256(body).hexdigest(), write_returned=written, resume_previous=resumed["raw_return"],
                  child_exit=exit_code, child=child_result, stdout_eof=stdout_eof, stderr_eof=stderr_eof,
                  stdout_read_requests=stdout_requests, stderr_read_requests=stderr_requests)
except BaseException as error:
    result["issue"] = {"type": type(error).__name__, "message": str(error)[:512]}
    log("FAILED_OR_UNKNOWN", error_type=type(error).__name__)
finally:
    if "process" in handles and not terminal:
        try:
            result["termination_calls"] = 1
            _winapi.TerminateProcess(handles["process"], 1)
        except BaseException as error:
            log("TERMINATION_CALL_UNCERTAIN", error_type=type(error).__name__)
        while True:
            waited = _winapi.WaitForSingleObject(handles["process"], 10000)
            if waited == 0:
                terminal = True
                log("TERMINAL_AFTER_FAILURE", exit_code=_winapi.GetExitCodeProcess(handles["process"]))
                break
            log("TERMINAL_UNKNOWN_HOLDING_HANDLE", wait=int(waited))
    for name in tuple(handles):
        try:
            close(name)
        except BaseException:
            result["state"] = "UNKNOWN_CLOSE"
    result["close_results"] = close_results
    result["fingerprint_calls"] = budget.calls
    result["fingerprint_read_bytes"] = budget.read_bytes
    if not terminal and result["create_calls"]:
        result["state"] = "UNKNOWN_TERMINAL"
    log("FINAL", state=result["state"])
    journal.close()
with (here / "parent.actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
    fp.flush()
    os.fsync(fp.fileno())
print(json.dumps({"state": result["state"], "child_exit": result.get("child_exit"), "issue": result.get("issue")}))
