"""One real synthetic cross-process transfer into V9 adoption code."""
import _sha2
import json
from pathlib import Path
import queue
import subprocess
import sys
import threading
import types

here = Path(__file__).resolve().parent
goal = here.parent
refs = {
    "ABI": (goal / "R56_ABI_IMAGE_BACKING_COMPONENT_V1/build/g2_platform_abi.cp312-win_amd64.pyd", "515adde06b61c0d7001c911a96c14f5b736480b4e4ffe9172cc58f56b68909eb"),
    "PARSER": (goal / "R56_DESCRIPTOR_PARSE_COMPONENT_V1/r56_descriptor.py", "95290cdefe2b8e1c0afb63248829ff27e69fc0767b119f9e7e8d77ce9a375aa9"),
    "FILE": (goal / "R56_DIRECT_FILE_FACADE_COMPONENT_V2/file_facade.py", "fcd8dda5b930d0112ccda586e148003020c8e859a11197372d1bd00f91e3c6f1"),
    "PROCESS": (goal / "R56_DIRECT_PROCESS_FACADE_COMPONENT_V2/process_facade.py", "56a1993721e5798059665d956266b1686e19e6e3572050a13c9728224519a479"),
    "SDK": (goal / "R56_DIRECT_SDK_COMPONENT_V9/direct_sdk.py", "89c95210adbf9e613bfd37622f1f9325e17b3e46d2fdc01ba81bec5c4a75f6bb"),
}
for path, digest in refs.values():
    assert _sha2.sha256(path.read_bytes()).hexdigest() == digest
sys.path[:0] = [str(refs[k][0].parent) for k in ("ABI", "PARSER", "FILE", "PROCESS", "SDK")]
import g2_platform_abi as abi
from direct_sdk import Win32

class Budget:
    def __init__(self):
        self.calls, self.read, self.live_handles, self.peak_handles = 0, 0, 0, 0
        self.retained, self._lock = [], threading.RLock()
    def charge(self, operation, *, calls=1, read=0, **kwargs):
        self.calls += calls
        self.read += read
    def hold(self):
        self.live_handles += 1
        self.peak_handles = max(self.peak_handles, self.live_handles)
    def released(self):
        assert self.live_handles > 0
        self.live_handles -= 1

budget, messages, errors, q = Budget(), [], [], queue.Queue()
api = Win32(budget, abi)
eof = {"stdout": False, "stderr": False}
threads, process, source, target = [], None, None, None
result = {"state": "UNKNOWN", "receiver_created": False, "receiver_terminal": False,
          "remote_duplicate_calls": 0, "termination_calls": 0, "formal_native_starts": 0}

def read_stdout(stream):
    try:
        while True:
            line = stream.readline()
            if not line:
                eof["stdout"] = True
                return
            messages.append(line)
            q.put(line)
    except BaseException as error:
        errors.append(("stdout:" + type(error).__name__).encode())

def read_stderr(stream):
    try:
        while True:
            block = stream.read(4096)
            if not block:
                eof["stderr"] = True
                return
            errors.append(block)
    except BaseException as error:
        errors.append(("stderr:" + type(error).__name__).encode())

try:
    source = api.open(here, 0x120081, directory=True, share=3)
    facts = api.identity(source, here, directory=True)
    process = subprocess.Popen([sys.executable, "-I", "-S", "-B", "-X", "utf8", str(here / "receiver.py")],
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    result["receiver_created"] = True
    for fn, stream in ((read_stdout, process.stdout), (read_stderr, process.stderr)):
        thread = threading.Thread(target=fn, args=(stream,), daemon=True)
        thread.start()
        threads.append(thread)
    ready = json.loads(q.get(timeout=15))
    original = types.SimpleNamespace(value=int(process._handle))
    original_facts = api.fingerprint(original, expected_pid=process.pid)
    target = api.open_process(0x1040, process.pid, operation="fixture_open_receiver")
    opened_facts = api.fingerprint(target, expected_pid=process.pid)
    assert original_facts == opened_facts and opened_facts["exited"] == 0
    expected_identity = {"pid": process.pid, "creation_ticks": opened_facts["created"], "image": opened_facts["image"]}
    assert ready == {"phase": "READY", "identity": expected_identity}
    assert Path(opened_facts["image"]) == Path(sys.executable)
    result["remote_duplicate_calls"] = 1
    remote_handle, remote_record = api.duplicate_remote(source, target, 0x120081)
    assert remote_record["state"] == "REMOTE_ISSUED_UNCONFIRMED"
    request = {"handle": remote_handle, "identity": facts["identity"],
               "ROOT_identity": expected_identity, "path": str(here)}
    process.stdin.write(json.dumps(request).encode("ascii") + b"\n")
    process.stdin.flush()
    process.stdin.close()
    reply = json.loads(q.get(timeout=15))
    assert reply["phase"] == "ADOPTED_IDENTITY_AND_CLOSED" and reply["identity"] == expected_identity
    assert reply["handle"] == remote_handle and reply["file_identity"] == facts["identity"]
    assert reply["closed"] is True and reply["after_live"] == reply["retained"] == 0
    assert reply["before_close"]["states"] == ["ADOPTED"] and not reply["ctypes_loaded"]
    assert process.wait(timeout=15) == 0
    result["receiver_terminal"], result["receiver_exit"] = True, process.returncode
    for thread in threads:
        thread.join(timeout=5)
    assert eof["stdout"] and eof["stderr"] and not errors
    result.update(state="PASS_SCOPED_COMPONENT", source_identity=facts["identity"],
                  original_and_reopened_process_equal=True, receiver_pid=process.pid,
                  receiver_identity=expected_identity, remote_record_state=remote_record["state"],
                  receiver_receipt=reply, stdout_eof=True, stderr_eof=True)
except BaseException as error:
    result["issue"] = {"type": type(error).__name__, "message": str(error)}
finally:
    if process is not None:
        if process.stdin is not None and not process.stdin.closed:
            process.stdin.close()
        if process.poll() is None:
            try:
                result["termination_calls"] = 1
                process.terminate()
                process.wait(timeout=5)
                result["receiver_terminal"], result["receiver_exit"] = True, process.returncode
            except BaseException as error:
                result["terminal_issue"] = type(error).__name__
        for thread in threads:
            thread.join(timeout=5)
        if process.poll() is not None:
            process._handle.Close()
            result["original_process_handle_closed"] = True
    for handle in (target, source):
        if handle is not None and not handle.closed and not handle.close_attempted:
            try:
                handle.close(tail=True)
            except BaseException as error:
                result.setdefault("close_issues", []).append(type(error).__name__)
    result.update(handles_after=budget.live_handles, retained=len(budget.retained), budget_calls=budget.calls,
                  budget_read=budget.read, peak_handles=budget.peak_handles, ctypes_loaded="ctypes" in sys.modules)
    if budget.live_handles or budget.retained or not result["receiver_terminal"] or errors:
        result["state"] = "UNKNOWN_OR_FAIL"
for name, data in (("receiver.stdout.raw", b"".join(messages)), ("receiver.stderr.raw", b"".join(errors))):
    with (here / name).open("xb") as fp:
        fp.write(data)
print(json.dumps(result, ensure_ascii=True), flush=True)
