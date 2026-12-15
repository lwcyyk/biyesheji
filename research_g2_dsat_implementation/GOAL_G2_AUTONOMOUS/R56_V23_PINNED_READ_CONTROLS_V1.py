"""Compare the two bounded read paths on one existing protected source."""

import ast
import ctypes
from ctypes import wintypes
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import types

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "R56_DIRECT_SOURCE_V23_PINNED_READ_STAGING_V1"
OLD = ROOT / "R56_DIRECT_SOURCE_V22_TERMINAL_STAGING_V1"
RUNTIME = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe")
V20 = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V20")
RUNTIME_SHA = "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
LOADER_SHA = "b3127bba5571e264232f4be45942507a54e0f8ae3b01b687eb489596418f678b"
BEFORE_SHA = "5dd97dd47be9cd21a0240b17cd258024ec8ef8b77789c658278772ac7d2d4ffb"
AFTER_SHA = "616eabceab4d69457de77b3a58ec0c1440ce3cb8cca083c254d24b62900bbd0a"
REFERENCE = {"path": str(V20 / "trusted_h.py"), "bytes": 62034,
             "sha256": "d393fab9feb91f1bedb36e45eb07257ee59551895079faf88e7c7d0cc0e4ff0b",
             "identity": "ea66413a66410931a0ff1b00000001000000000000000000"}


def need(value, error):
    if not value:
        raise RuntimeError(error)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def verified(path, digest, max_bytes):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(max_bytes + 1)
    need(len(raw) <= max_bytes and sha(raw) == digest, "FIXTURE_SOURCE_SHA:" + path.name)
    return raw


def write(name, raw):
    with (OUTPUT / name).open("xb", buffering=0) as output:
        need(output.write(raw) == len(raw), "FIXTURE_SEAL")
        os.fsync(output.fileno())


def encode(value):
    return (json.dumps(value, ensure_ascii=True, indent=2) + "\n").encode()


def method(path, digest, name):
    body = verified(path, digest, 65536)
    definition = next(node for node in ast.parse(body).body
                      if isinstance(node, ast.ClassDef) and node.name == "Protection")
    node = next(node for node in definition.body
                if isinstance(node, ast.FunctionDef) and node.name == name)
    g = {"Path": Path, "hashlib": hashlib, "need": need,
         "_EXACT_TWO_LINK_IMAGE": {"path": "C:\\Windows\\System32\\apphelp.dll"}}
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(path), "exec"), g)
    return g[name]


def boundary_controls(candidate):
    data = b"fixed body"
    ref = {"path": "fixed.json", "bytes": len(data), "sha256": sha(data), "identity": "original"}
    facts = {"identity": "original", "bytes": len(data)}
    tests = (
        ("authority", ref, [data, b""], facts, True, "AUTHORITY_REFUSAL", 0),
        ("length", {**ref, "bytes": len(data) + 1}, [data, b""], facts, False, "PINNED_BODY_LENGTH", 0),
        ("identity", {**ref, "identity": "other"}, [data, b""], facts, False, "PINNED_BODY_IDENTITY", 0),
        ("short", ref, [data[:-1]], facts, False, "PINNED_BODY_SHORT_READ", 1),
        ("EOF", ref, [data, b"x"], facts, False, "PINNED_BODY_EOF", 2),
        ("changed", ref, [data, b""], {**facts, "identity": "other"}, False, "PINNED_BODY_CHANGED", 2),
        ("digest", {**ref, "sha256": sha(b"wrong")}, [data, b""], facts, False, "PINNED_BODY_SHA", 2),
        ("matched", ref, [data, b""], facts, False, None, 2),
    )
    records = []
    for name, reference, returns, end, refused, expected, count in tests:
        handle = object()
        replies = iter(returns)
        requests = []

        def open_file(path, access, *, share):
            need(str(path) == "fixed.json" and access == 0x80020080 and share == 1, "OPEN_SCOPE")
            return handle

        def protected(pin, path):
            need(pin is handle and str(path) == "fixed.json", "TEST_PROTECTION_HANDLE")
            need(not refused, "AUTHORITY_REFUSAL")
            return facts

        def read(pin, size):
            need(pin is handle, "TEST_SAME_HANDLE")
            requests.append(size)
            return next(replies)

        def identity(pin, path):
            need(pin is handle and str(path) == "fixed.json", "TEST_FINAL_HANDLE")
            return end

        api = types.SimpleNamespace(open=open_file, read=read, identity=identity)
        owner = types.SimpleNamespace(api=api, pins=[], protected=protected)
        try:
            got = candidate(owner, reference)
        except RuntimeError as error:
            need(str(error) == expected, "WRONG_TEST_REFUSAL:" + str(error))
        else:
            need(expected is None and got == data, "TEST_WRONG_RESULT")
        need(len(requests) == count and owner.pins == [handle], "TEST_OWNERSHIP_OR_COUNT")
        records.append({"case": name, "requests": requests, "refusal": expected})
    return records


def child():
    old = method(OLD / "fixture" / "root_provider.py", BEFORE_SHA, "pin_source")
    checked = method(OUTPUT / "fixture" / "root_provider.py", AFTER_SHA, "pin_read_source")
    controls = boundary_controls(checked)
    loader_path = V20 / "direct_loader.py"
    loader = types.ModuleType("_r56_v23_read_cost_control_loader")
    loader.__file__ = str(loader_path)
    exec(compile(verified(loader_path, LOADER_SHA, 8192), loader.__file__, "exec"), loader.__dict__)
    need(loader._QUALIFIED_LOADER_READY is False, "FORMAL_LOADER_GATE")
    current, loader_charge = loader.prepare("ROOT")
    current.runtime()
    result = {"state": "UNKNOWN", "controls": controls, "source": REFERENCE,
              "SDK": "published V20 read-only operations", "formal_role_main_calls": 0,
              "loader_charge": loader_charge, "candidate_source_sha256": AFTER_SHA, "tests": {}}
    limits = {k: 10000 for k in ("io", "read_bytes", "win32", "clocks", "control", "payload",
                                "directories", "pipe_hint")}
    limits.update(read_bytes=33554432, payload=2097152, handles=16)
    budget = current.RootBudget(limits, time.monotonic())
    counter = {"calls": 0, "read_bytes": 0}
    obj = current.Protection.__new__(current.Protection)
    obj.sdk = current._DIRECT_COMPONENTS["root"][3]
    obj.ledger = current.Bridge(budget, counter, types.SimpleNamespace(handles=set(), calls={}), {"handles": 16})
    obj.api = obj.sdk.Win32(obj.ledger, current._DIRECT_COMPONENTS["backend"])
    obj.pins, obj.records = [], []
    self_process = primary = ordinary = None
    try:
        self_process = obj.api.open_process(0x101000, os.getpid(), operation="read_only_current_process")
        result["self_process"] = obj.api.fingerprint(self_process, expected_pid=os.getpid())
        token = obj.api.token(self_process)
        need(token["type"] == 1 and token["elevated"] == 0 and token["appcontainer"] == 0
             and token["user_sid"] == obj.sdk.OWNER_SID, "ORDINARY_FIXTURE_TOKEN")
        obj.ledger.charge("readonly_open_own_primary_token", calls=2)
        primary = obj.api._owned_native(28, ((1 << 64) - 1, 10, bytearray(8)), "own_primary")
        obj.ledger.charge("readonly_duplicate_own_identification_token")
        ordinary = obj.api._owned_native(42, (primary.value,), "own_identification")
        stats, used = obj.api.process._token_info(ordinary.value, 10, 56)
        need(used == 56 and int.from_bytes(stats[24:28], "little") == 2
             and int.from_bytes(stats[28:32], "little") == 1, "IDENTIFICATION_LEVEL")
        obj.ordinary = ordinary
        fingerprints = []
        for mode in ("V22_DOUBLE_READ", "V23_PINNED_READ"):
            start = len(obj.ledger.events)
            if mode == "V22_DOUBLE_READ":
                pin = old(obj, REFERENCE)
                facts, raw = obj.api.file_bytes(Path(REFERENCE["path"]), REFERENCE["bytes"])
                need(pin["identity"] == facts["identity"], "BASELINE_ORIGINAL_BINDING")
            else:
                raw = checked(obj, REFERENCE)
            need(sha(raw) == REFERENCE["sha256"] and len(raw) == REFERENCE["bytes"], "BODY_BINDING")
            fact = obj.records[-1]
            need(fact["object"]["identity"] == REFERENCE["identity"], "PROTECTED_ORIGINAL_BINDING")
            fingerprints.append(fact)
            obj.pins[-1].close(tail=True)
            rows = obj.ledger.events[start:]
            result["tests"][mode] = {
                "explicit_calls": sum(row["calls"] for row in rows),
                "explicit_requests": sum(row["read"] for row in rows),
                "body_and_eof_requests": sum(row["read"] for row in rows if row["operation"] == "ReadFile"),
                "body_read_calls": sum(row["operation"] == "ReadFile" for row in rows),
                "body_sha256": sha(raw), "events": rows,
            }
            del raw
        need(fingerprints[0] == fingerprints[1], "PROTECTION_FACTS_DIVERGED")
        result["protected_identity_and_authority"] = fingerprints[0]
        before, after = result["tests"].values()
        need(before["body_and_eof_requests"] == 2 * (REFERENCE["bytes"] + 1)
             and after["body_and_eof_requests"] == REFERENCE["bytes"] + 1, "BODY_ACCOUNT")
        result["state"] = "PASS_SCOPED_SAME_OBJECT_READ_COMPARISON"
    except Exception as error:
        result["issue"] = {"type": type(error).__name__, "message": str(error)[:256]}
    finally:
        issues = []
        for handle in (*reversed(obj.pins), ordinary, primary, self_process):
            if handle is not None and not handle.closed:
                try:
                    handle.close(tail=True)
                except Exception as error:
                    issues.append(type(error).__name__)
        result.update(counter=counter, close_issues=issues, live_handles=obj.ledger.live_handles,
                      pending_frames=len(obj.api.files.pending))
        if issues or obj.ledger.live_handles or obj.api.files.pending:
            result["state"] = "UNKNOWN_CLEANUP"
        write("read_controls_actual.json", encode(result))
        if issues:
            while True:
                time.sleep(30)
    print(json.dumps({"state": result["state"], "logical_cases": len(controls)}), flush=True)
    return 0 if result["state"].startswith("PASS") else 2


def parent(expected):
    need(len(expected) == 64, "EXPECTED_CONTROL_SHA")
    verified(Path(__file__), expected, 32768)
    verified(RUNTIME, RUNTIME_SHA, 131072)
    need(not (OUTPUT / "read_controls.slot").exists(), "CONTROL_ALREADY_DISPATCHED")
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.GetProcessTimes.argtypes = [wintypes.HANDLE] + [ctypes.POINTER(wintypes.FILETIME)] * 4
    k.GetProcessTimes.restype = wintypes.BOOL
    k.IsProcessInJob.argtypes = [wintypes.HANDLE, wintypes.HANDLE, ctypes.POINTER(wintypes.BOOL)]
    k.IsProcessInJob.restype = wintypes.BOOL

    def observe(handle):
        values = [wintypes.FILETIME() for _ in range(4)]
        need(k.GetProcessTimes(handle, *map(ctypes.byref, values)), "ORIGINAL_TIMES")
        job = wintypes.BOOL()
        need(k.IsProcessInJob(handle, None, ctypes.byref(job)), "ORIGINAL_JOB")
        return {"created": str(values[0].dwLowDateTime + (values[0].dwHighDateTime << 32)),
                "exited": str(values[1].dwLowDateTime + (values[1].dwHighDateTime << 32)),
                "existing_job": bool(job.value)}

    write("read_controls.slot", b"ONE_READ_ONLY_COMPONENT_CHILD_NO_RETRY\n")
    start = time.monotonic_ns()
    process = subprocess.Popen(
        [str(RUNTIME), "-I", "-S", "-B", "-u", "-X", "utf8", str(Path(__file__).resolve()), "--child"],
        stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    original = process._handle
    before = observe(original)
    late = False
    while True:
        try:
            stdout, stderr = process.communicate(timeout=15)
            break
        except subprocess.TimeoutExpired:
            late = True
            print("ORIGINAL_READ_CONTROL_STILL_LIVE_NO_RETRY", flush=True)
    after = observe(original)
    write("read_controls.stdout.raw", stdout)
    write("read_controls.stderr.raw", stderr)
    original.Close()
    state = "PASS_SCOPED" if (before["created"] == after["created"] and
                             int(after["exited"]) > int(after["created"]) and
                             before["existing_job"] and after["existing_job"] and
                             process.returncode == 0 and not stderr and not late) else "UNKNOWN_NO_RETRY"
    receipt = {"state": state, "pid": process.pid, "before": before, "after": after,
               "exit": process.returncode, "stdout_eof": True, "stderr_eof": True,
               "stdout_sha256": sha(stdout), "stderr_sha256": sha(stderr),
               "original_closed": True, "start_to_close_ns": time.monotonic_ns() - start,
               "child_starts": 1, "formal_native_starts": 0, "V3_replays": 0,
               "fixture_source_sha256": expected}
    write("read_controls_launch_actual.json", encode(receipt))
    print(json.dumps({"state": state, "pid": process.pid, "exit": process.returncode,
                      "child_stdout": stdout.decode("ascii", errors="backslashreplace")[:512]}))
    return 0 if state == "PASS_SCOPED" else 2


if __name__ == "__main__":
    need(len(sys.argv) == 2, "CONTROL_MODE")
    sys.exit(child() if sys.argv[1] == "--child" else parent(sys.argv[1]))
