"""Exercise candidate protected gate and transfer with a synthetic receiver."""
import _sha2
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
paths = {
    "abi": GOAL / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd",
    "parser": GOAL / "R56_DESCRIPTOR_PARSE_COMPONENT_V1" / "r56_descriptor.py",
    "file": GOAL / "R56_DIRECT_FILE_FACADE_COMPONENT_V2" / "file_facade.py",
    "process": GOAL / "R56_DIRECT_PROCESS_FACADE_COMPONENT_V2" / "process_facade.py",
    "root": HERE / "root_provider_direct_candidate.py",
    "files": GOAL / "R56_FILE_RECOVERY_COMPONENT_V2" / "file_bridge_v2.py",
    "sdk": GOAL / "R56_DIRECT_SDK_COMPONENT_V9" / "direct_sdk.py",
}
expected = {"abi": "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0",
            "parser": "95290cdefe2b8e1c0afb63248829ff27e69fc0767b119f9e7e8d77ce9a375aa9",
            "file": "fcd8dda5b930d0112ccda586e148003020c8e859a11197372d1bd00f91e3c6f1",
            "process": "56a1993721e5798059665d956266b1686e19e6e3572050a13c9728224519a479",
            "root": "70e537c315f2b7acbb97b8399f900530ba9c029ce6e5627dba25b1410ecaae5f",
            "files": "6e84a71c177292e06ed4cbc9a2610158af597ae0cadc930c56396fa64d723454",
            "sdk": "89c95210adbf9e613bfd37622f1f9325e17b3e46d2fdc01ba81bec5c4a75f6bb"}
for key, path in paths.items():
    assert hashlib.sha256(path.read_bytes()).hexdigest() == expected[key]
sys.path[:0] = [str(paths[key].parent) for key in ("abi", "parser", "file", "process", "files", "sdk")]
import g2_platform_abi as abi
import direct_sdk as sdk
import file_bridge_v2 as files

root = types.ModuleType("_direct_root_protected_fixture")
root.__file__ = str(paths["root"])
sys.modules[root.__name__] = root
exec(compile(paths["root"].read_bytes(), str(paths["root"]), "exec"), root.__dict__)
root.threading, root.Path = threading, Path
root.hashlib = types.SimpleNamespace(sha256=_sha2.sha256)


class Budget:
    def __init__(self):
        self.used = {"io": 0, "win32": 0, "read_bytes": 0, "payload": 0, "directories": 0}

    def io_admit(self, _):
        pass

    def take(self, name, amount=1):
        self.used[name] = self.used.get(name, 0) + amount


class Native:
    handles = ()


budget, counter = Budget(), {"calls": 0, "read_bytes": 0}
ledger = root.Bridge(budget, counter, Native(), {"handles": 24})
api = sdk.Win32(ledger, abi)
protection = root.Protection.__new__(root.Protection)
protection.ledger, protection.sdk, protection.api = ledger, sdk, api
protection.pins, protection.records, protection.pending_creations, protection.pending_files = [], [], [], []
protection.exports, protection._direct_files = [], files
process = None
lines, errors, q = [], [], queue.Queue()
eof = {"stdout": False, "stderr": False}
threads = []
result = {"state": "UNKNOWN", "receiver_created": False, "receiver_terminal": False,
          "termination_calls": 0, "formal_native_starts": 0}


def stdout_reader(stream):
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


def stderr_reader(stream):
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
    current = types.SimpleNamespace(value=(1 << 64) - 1)
    token = api.token(current)
    assert token["type"] == 1 and token["elevated"] == 0 and not token["appcontainer"]
    ledger.charge("fixture_open_primary")
    primary = api._owned_native(28, (current.value, 0x0A, bytearray(8)), "fixture_primary")
    try:
        ledger.charge("fixture_identification_subject")
        protection.ordinary = api._owned_native(42, (primary.value,), "fixture_identification")
    finally:
        primary.close()
    path = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V3")
    with ledger._lock:
        ledger.admit_native(1)
        source = api.open(path, 0x120081, directory=True, share=3)
        protection.pins.append(source)
    facts = protection.protected(source, path, True)
    assert protection.records[-1]["owner"] == "S-1-5-32-544"
    process = subprocess.Popen([sys.executable, "-I", "-S", "-B", str(HERE / "receiver.py")],
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    result["receiver_created"] = True
    for function, stream in ((stdout_reader, process.stdout), (stderr_reader, process.stderr)):
        thread = threading.Thread(target=function, args=(stream,), daemon=True)
        thread.start()
        threads.append(thread)
    ready = json.loads(q.get(timeout=10))
    assert ready == {"phase": "READY", "pid": process.pid}
    original = types.SimpleNamespace(value=int(process._handle))
    original_facts = api.fingerprint(original, expected_pid=process.pid)
    protection.recipient = {"pid": process.pid, "creation_ticks": original_facts["created"],
                            "image": original_facts["image"]}
    protection.export_pin(source, path, facts)
    assert len(protection.exports) == 1
    row = protection.exports[0]
    process.stdin.write(json.dumps({"handle": row["handle"], "identity": facts["identity"]}).encode("ascii") + b"\n")
    process.stdin.flush()
    process.stdin.close()
    reply = json.loads(q.get(timeout=10))
    assert reply["phase"] == "VERIFIED_AND_CLOSED" and reply["pid"] == process.pid
    assert reply["identity"] == facts["identity"] and reply["closed"] and not reply["ctypes_loaded"]
    assert process.wait(timeout=10) == 0
    result["receiver_terminal"], result["receiver_exit"] = True, process.returncode
    for thread in threads:
        thread.join(timeout=5)
    assert eof["stdout"] and eof["stderr"] and not errors
    protection.close()
    resolution = protection.direct_local_resolution
    assert resolution == {"local": "RELEASED", "remote": "ROOT_CONFIRMATION_PENDING", "remote_count": 1}
    final = {"direct_local_resolution": resolution, "exported_directory_pins": protection.exports}
    root.validate_direct_final(final)
    try:
        root.validate_direct_final({"direct_local_resolution": dict(resolution, remote_count=0),
                                    "exported_directory_pins": protection.exports})
        raise AssertionError("invalid remote count accepted")
    except RuntimeError as error:
        assert str(error) == "DIRECT_FINAL_PENDING"
    result.update(state="PASS_SCOPED_COMPONENT", actual_protected_gate=True,
                  source_identity=facts["identity"], source_owner=protection.records[-1]["owner"],
                  ordinary_access=protection.records[-1]["ordinary_maximum"], receiver_pid=process.pid,
                  receiver_receipt=reply, stdout_eof=True, stderr_eof=True,
                  direct_local_resolution=resolution, invalid_final_count_refused=True)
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
    if result["state"] != "PASS_SCOPED_COMPONENT":
        try:
            if hasattr(protection, "ordinary"):
                protection.close()
        except BaseException as error:
            result["cleanup_issue"] = {"type": type(error).__name__, "message": str(error)}
    result.update(counter=counter, budget=budget.used, live_handles=ledger.live_handles,
                  retained=len(ledger.retained), ctypes_loaded="ctypes" in sys.modules)
    if ledger.live_handles or ledger.retained or not result["receiver_terminal"] or errors:
        result["state"] = "UNKNOWN_OR_FAIL"

for name, raw in (("receiver.stdout.raw", b"".join(lines)),
                  ("receiver.stderr.raw", b"".join(x if isinstance(x, bytes) else x.encode() for x in errors))):
    with (HERE / name).open("xb") as fp:
        fp.write(raw)
print(json.dumps(result, ensure_ascii=True), flush=True)
