"""One synthetic remote directory-handle transfer with an observed receiver."""
import hashlib
import json
from pathlib import Path
import queue
import subprocess
import sys
import threading
import types

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
ABI = GOAL / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
PARSER = GOAL / "R56_DESCRIPTOR_PARSE_COMPONENT_V1" / "r56_descriptor.py"
FILE = GOAL / "R56_DIRECT_FILE_FACADE_COMPONENT_V2" / "file_facade.py"
PROCESS = GOAL / "R56_DIRECT_PROCESS_FACADE_COMPONENT_V2" / "process_facade.py"
SDK = HERE / "direct_sdk.py"
expected = {ABI: "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0",
            PARSER: "95290cdefe2b8e1c0afb63248829ff27e69fc0767b119f9e7e8d77ce9a375aa9",
            FILE: "fcd8dda5b930d0112ccda586e148003020c8e859a11197372d1bd00f91e3c6f1",
            PROCESS: "56a1993721e5798059665d956266b1686e19e6e3572050a13c9728224519a479",
            SDK: "89c95210adbf9e613bfd37622f1f9325e17b3e46d2fdc01ba81bec5c4a75f6bb"}
for path, digest in expected.items():
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
sys.path[:0] = [str(HERE), str(ABI.parent), str(PARSER.parent), str(FILE.parent), str(PROCESS.parent)]
import g2_platform_abi as abi
from direct_sdk import Win32, DirectSDKError


class Budget:
    def __init__(self):
        self.calls, self.read, self.live_handles, self.peak_handles = 0, 0, 0, 0
        self.retained, self._lock = [], threading.RLock()

    def charge(self, _, *, calls=1, read=0, **unused):
        self.calls += calls
        self.read += read

    def hold(self):
        self.live_handles += 1
        self.peak_handles = max(self.peak_handles, self.live_handles)

    def released(self):
        assert self.live_handles > 0
        self.live_handles -= 1


budget = Budget()
api = Win32(budget, abi)
process = source = target = None
lines, errors, q = [], [], queue.Queue()
eof = {"stdout": False, "stderr": False}
threads = []
result = {"state": "UNKNOWN", "remote_duplicate_calls": 0, "receiver_created": False,
          "receiver_terminal": False, "termination_calls": 0, "formal_native_starts": 0}


def read_stdout(stream):
    try:
        while True:
            line = stream.readline()
            if not line:
                eof["stdout"] = True
                return
            lines.append(line)
            q.put(line)
    except BaseException as error:
        errors.append("stdout:" + type(error).__name__)


def read_stderr(stream):
    try:
        while True:
            block = stream.read(4096)
            if not block:
                eof["stderr"] = True
                return
            errors.append(block)
    except BaseException as error:
        errors.append("stderr:" + type(error).__name__)


try:
    source = api.open(HERE, 0x120081, directory=True, share=3)
    facts = api.identity(source, HERE, directory=True)
    process = subprocess.Popen([sys.executable, "-I", "-S", "-B", str(HERE / "receiver.py")],
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    result["receiver_created"] = True
    for fn, stream in ((read_stdout, process.stdout), (read_stderr, process.stderr)):
        thread = threading.Thread(target=fn, args=(stream,), daemon=True)
        thread.start()
        threads.append(thread)
    ready = json.loads(q.get(timeout=10))
    assert ready == {"phase": "READY", "pid": process.pid}
    original = types.SimpleNamespace(value=int(process._handle))
    original_facts = api.fingerprint(original, expected_pid=process.pid)
    target = api.open_process(0x1040, process.pid, operation="fixture_open_receiver")
    opened_facts = api.fingerprint(target, expected_pid=process.pid)
    assert original_facts == opened_facts and opened_facts["exited"] == 0
    assert Path(opened_facts["image"]) == Path(sys.executable)
    before = budget.calls
    try:
        api.duplicate_remote(source, target, 0xDEAD)
        raise AssertionError("invalid remote access accepted")
    except DirectSDKError as error:
        assert error.reason == "REMOTE_DUPLICATE_SCOPE"
    assert budget.calls == before and not api.remote_attempts
    result["remote_duplicate_calls"] = 1
    remote_handle, remote_record = api.duplicate_remote(source, target, 0x120081)
    assert remote_record["state"] == "REMOTE_ISSUED_UNCONFIRMED"
    request = {"handle": remote_handle, "identity": facts["identity"]}
    process.stdin.write(json.dumps(request).encode("ascii") + b"\n")
    process.stdin.flush()
    process.stdin.close()
    reply = json.loads(q.get(timeout=10))
    assert reply["phase"] == "VERIFIED_AND_CLOSED" and reply["pid"] == process.pid
    assert reply["handle"] == remote_handle and reply["identity"] == facts["identity"]
    assert reply["closed"] and not reply["inheritable"] and not reply["ctypes_loaded"]
    assert process.wait(timeout=10) == 0
    result["receiver_terminal"], result["receiver_exit"] = True, process.returncode
    for thread in threads:
        thread.join(timeout=5)
    assert eof["stdout"] and eof["stderr"] and not errors
    try:
        api.duplicate_remote(source, target, 0x120081)
        raise AssertionError("remote retry accepted")
    except DirectSDKError as error:
        assert error.reason == "REMOTE_DUPLICATE_NO_RETRY"
    result.update(state="PASS_SCOPED_COMPONENT", source_identity=facts["identity"],
                  original_and_reopened_process_equal=True, receiver_pid=process.pid,
                  receiver_identity=opened_facts, remote_record_state=remote_record["state"],
                  remote_slot_effect=remote_record["saved"]["effect"], receiver_receipt=reply,
                  repeated_dispatch_prevented=True, stdout_eof=True, stderr_eof=True)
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
                result["receiver_terminal"] = True
                result["receiver_exit"] = process.returncode
            except BaseException as error:
                result["terminal_issue"] = type(error).__name__
        for thread in threads:
            thread.join(timeout=5)
        if process.poll() is not None:
            process._handle.Close()
            result["original_process_handle_closed"] = True
    for handle in (target, source):
        if handle is not None and not handle.closed:
            try:
                handle.close(tail=True)
            except BaseException as error:
                result.setdefault("close_issues", []).append(type(error).__name__)
    result["handles_after"] = budget.live_handles
    result["retained"] = len(budget.retained)
    result["budget_calls"] = budget.calls
    result["budget_read"] = budget.read
    result["peak_handles"] = budget.peak_handles
    result["ctypes_loaded"] = "ctypes" in sys.modules
    if result["state"] == "PASS_SCOPED_COMPONENT":
        try:
            api.local_resolution([])
            raise AssertionError("unreported remote accepted")
        except DirectSDKError as error:
            assert error.reason == "DIRECT_REMOTE_REPORT_UNKNOWN"
        result["local_resolution"] = api.local_resolution([{"handle": result["receiver_receipt"]["handle"]}])
        assert result["local_resolution"] == {"local": "RELEASED", "remote": "ROOT_CONFIRMATION_PENDING", "remote_count": 1}
    if budget.live_handles or budget.retained or not result["receiver_terminal"] or errors:
        result["state"] = "UNKNOWN_OR_FAIL"

with (HERE / "receiver.stdout.raw").open("xb") as fp:
    fp.write(b"".join(lines))
with (HERE / "receiver.stderr.raw").open("xb") as fp:
    fp.write(b"".join(value if isinstance(value, bytes) else value.encode("utf-8") for value in errors))
print(json.dumps(result, ensure_ascii=True), flush=True)
