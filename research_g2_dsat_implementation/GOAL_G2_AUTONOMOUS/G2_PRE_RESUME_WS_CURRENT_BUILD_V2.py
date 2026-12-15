"""Normal exit and planned-stop control for documented per-process WS settings."""

import ast
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "G2_PRE_RESUME_WS_CURRENT_BUILD_V2"
PYTHON = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe"
ABI_ROOT = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V20"
ABI_NAME = "g2_platform_abi.cp312-win_amd64.pyd"
ABI_BYTES = 34304
ABI_SHA = "b8c121c53019212a930ab6cd27a16ebc50e51b8223bf296613f7025b54ce348f"
CATALOG_SHA = "0ef482ab48ebb2c80b16bb96556bc93771f3eaafa272be54917687b98943a722"
DEFINITIONS_SHA = "3cc6c111b1593e4f3e1c020bd258b23611570020665f6177f507f1398ef2e95d"
MINIMUM, MAXIMUM, ALLOCATION = 204800, 32 << 20, 48 << 20
NORMAL, STOP = "NORMAL_EXIT", "PLANNED_STOP"
STOP_CODE, CLEANUP_CODE = 0xCC025503, 0xCC025504
CALL_LIMIT, TAIL_LIMIT, REQUEST_LIMIT = 4096, 128, 32 << 20
READ_RESERVE, STREAM_LIMIT, OUTPUT_LIMIT = 65536, 8192, 1048576

CHILD = r'''import _sha2, json, msvcrt, os, sys, time

case, root, name, size_text, expected_hash = sys.argv[1:]
size = int(size_text)
with open(os.path.join(root, name), "rb", buffering=0) as source:
    raw = source.read(size + 1)
assert len(raw) == size and _sha2.sha256(raw).hexdigest() == expected_hash
del raw
sys.path.insert(0, root)
import g2_platform_abi as abi

def invoke(operation, *args):
    frame = abi.Frame()
    abi.invoke(frame, operation, args)
    result = frame.snapshot()
    frame.ack()
    return result["raw_return"]

def working_set(handle):
    buffers = (bytearray(8), bytearray(8), bytearray(4))
    assert invoke(33, handle, *buffers) == 1
    return dict(zip(("minimum", "maximum", "flags"),
                    (int.from_bytes(value, "little") for value in buffers)))

handle = invoke(11)
initial = working_set(handle)
assert initial["minimum"] == 204800 and initial["maximum"] == 33554432
assert initial["flags"] & 4 and not initial["flags"] & 8
allocation = bytearray(50331648)
for offset in range(0, len(allocation), 4096):
    allocation[offset] = 65
memory = bytearray(80)
memory[:4] = (80).to_bytes(4, "little")
assert invoke(32, handle, memory, 80) == 1
after_touch = working_set(handle)
origins = sorted({module.__file__ for module in tuple(sys.modules.values())
                  if getattr(module, "__file__", None) and not module.__file__.startswith("<")})
code = sys.orig_argv[sys.orig_argv.index("-c") + 1]
report = {
    "case": case, "pid": os.getpid(), "allocation": len(allocation),
    "initial": initial, "after_touch": after_touch,
    "memory": {key: int.from_bytes(memory[pos:pos+8], "little")
               for key, pos in (("peak_working", 8), ("working", 16),
                                ("peak_pagefile", 64), ("private", 72))},
    "abi_explicit_read": {"calls": 1, "requested": size + 1, "returned": size},
    "code_sha256": _sha2.sha256(code.encode()).hexdigest(),
    "origins": origins,
}
msvcrt.setmode(1, os.O_BINARY)
msvcrt.setmode(2, os.O_BINARY)
marker = ("fixed-working-set:" + case + "\n").encode()
assert os.write(2, marker) == len(marker)
payload = (json.dumps(report, separators=(",", ":")) + "\n").encode()
assert len(payload) <= 8192 and os.write(1, payload) == len(payload)
if case == "PLANNED_STOP":
    time.sleep(30)
'''


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encode(value):
    return (json.dumps(value, ensure_ascii=True, separators=(",", ":")) + "\n").encode()


def bounded_read(path, limit):
    with path.open("rb", buffering=0) as source:
        data = source.read(limit + 1)
    require(len(data) <= limit, "INPUT_LENGTH")
    return data


def prepare():
    inputs = (
        (Path(__file__), 32768, sys.argv[1]),
        (ROOT / "R5_HARD_WORKING_SET_COMPONENT_V1.py.txt", 32768, DEFINITIONS_SHA),
        (ROOT / "R56_NAMED_RECEIPT_ISSUER_CANDIDATE_V3" / "held_rows.json", 65536, CATALOG_SHA),
    )
    data = []
    for path, limit, expected in inputs:
        body = bounded_read(path, limit)
        require(sha(body) == expected, "INPUT_SHA:" + path.name)
        data.append(body)
    catalog = json.loads(data[2])
    names = {row["path"].casefold(): row for row in catalog}
    require(len(catalog) == len(names) == 109, "SOURCE_COUNT")
    require(names[PYTHON.casefold()]["sha256"] ==
            "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869",
            "PYTHON_PIN")
    abi = names[os.path.join(ABI_ROOT, ABI_NAME).casefold()]
    require((abi["bytes"], abi["sha256"]) == (ABI_BYTES, ABI_SHA), "ABI_PIN")
    source_requests = sum(row["bytes"] + 113 for row in catalog)
    source_calls = sum(8 + (row["bytes"] + 65535) // 65536 for row in catalog)
    input_requests = sum(limit + 1 for _, limit, _ in inputs)
    child_abi_reserve = 2 * (ABI_BYTES + 1)
    require(source_requests + input_requests + child_abi_reserve + READ_RESERVE < REQUEST_LIMIT,
            "SOURCE_REQUEST_RESERVATION")
    require(source_calls < CALL_LIMIT, "SOURCE_CALL_RESERVATION")
    ast.parse(CHILD)
    # Load the already used definitions in their own namespace.
    definitions = {}
    prefix = data[1].decode().split("def child():", 1)[0]
    exec(compile(prefix, "<pinned Win32 SDK definitions>", "exec"), definitions)
    return catalog, names, definitions, {
        "source_requests_reserved": source_requests,
        "source_calls_including_close_reserved": source_calls + len(catalog),
        "parent_python_read_requests": input_requests,
        "parent_python_read_returned": sum(map(len, data)),
        "child_abi_read_requests_reserved": child_abi_reserve,
        "parent_python_input_operations": 3 * len(inputs),
        "input_pins": [{"path": str(path), "sha256": digest, "bytes": len(body)}
                       for (path, _, digest), body in zip(inputs, data)],
    }


def main():
    require(len(sys.argv) == 2 and len(sys.argv[1]) == 64, "EXPECTED_SOURCE_SHA")
    require(not RESULTS.exists(), "EXISTING_ATTEMPT")
    catalog, names, sdk, admission = prepare()
    c = sdk["c"]
    H, DWORD, SIZE, INT, U64 = (sdk[key] for key in ("H", "D", "S", "I", "Q"))

    class MeteredApi(sdk["Api"]):
        def __init__(self):
            super().__init__()
            self.requested = 0
            self.close_unknown = set()

        def close(self, handle):
            require(handle not in self.close_unknown, "CLOSE_UNKNOWN_NO_RETRY")
            try:
                super().close(handle)
            except Exception:
                self.close_unknown.add(handle)
                raise

        def call(self, name, *args, read=0):
            limit = TAIL_LIMIT if self.cleanup else CALL_LIMIT
            count = self.tail_calls if self.cleanup else self.work_calls
            require(count < limit, "NATIVE_CALL_LIMIT")
            require(self.requested + read <=
                    REQUEST_LIMIT - admission["parent_python_read_requests"]
                    - admission["child_abi_read_requests_reserved"]
                    - (0 if self.cleanup else READ_RESERVE), "NATIVE_READ_LIMIT")
            self.requested += read
            if self.cleanup:
                self.tail_calls += 1
            else:
                self.work_calls += 1
            event = {"api": name, "read_requested": read, "tail": self.cleanup,
                     "returned": "UNKNOWN"}
            self.events.append(event)
            c.set_last_error(0)
            value = getattr(self.k, name)(*args)
            error = c.get_last_error()
            event.update(returned=value, error=error)
            return value, error

    api = MeteredApi()
    for name, result, args in (
        ("CreateFileW", H, [c.c_wchar_p, DWORD, DWORD, H, DWORD, DWORD, H]),
        ("GetFileInformationByHandleEx", INT, [H, INT, H, DWORD]),
        ("TerminateProcess", INT, [H, DWORD]),
    ):
        function = getattr(api.k, name)
        function.restype, function.argtypes = result, args

    RESULTS.mkdir()
    began = time.monotonic_ns()
    files = {}
    issued = {NORMAL: 0, STOP: 0}
    cases, first, pins = [], [], []
    current = None
    output_bytes = 0
    output_operations = 1  # mkdir

    def seal(name, value):
        nonlocal output_bytes, output_operations
        data = value if isinstance(value, bytes) else encode(value)
        require(len(data) <= OUTPUT_LIMIT and output_bytes + len(data) <= 2 * OUTPUT_LIMIT,
                "EVIDENCE_LENGTH")
        output_bytes += len(data)
        output_operations += 1
        receipt = (RESULTS / name).open("xb", buffering=0)
        try:
            output_operations += 1
            require(receipt.write(data) == len(data), "EVIDENCE_SHORT_WRITE")
            output_operations += 1
            os.fsync(receipt.fileno())
        finally:
            output_operations += 1
            receipt.close()
        files[name] = {"bytes": len(data), "sha256": sha(data)}

    def file_meta(handle):
        values = []
        for kind, size in ((18, 24), (1, 24), (9, 8)):
            buffer = c.create_string_buffer(size)
            api.good("GetFileInformationByHandleEx", handle, kind, buffer, size, read=size)
            values.append(buffer.raw)
        identity, standard, tag = values
        return {
            "identity": f"{int.from_bytes(identity[:8], 'little'):016x}" + identity[8:].hex(),
            "bytes": int.from_bytes(standard[8:16], "little", signed=True),
            "links": int.from_bytes(standard[16:20], "little"),
            "pending": bool(standard[20]),
            "directory": bool(standard[21]),
            "reparse": bool(int.from_bytes(tag[:4], "little") & 0x400),
        }

    def pin(row):
        handle = api.own(api.good("CreateFileW", row["path"], 0x80020080, 1, None, 3, 0x00200000, None))
        pins.append(handle)
        before = file_meta(handle)
        require(before["identity"] == row["identity"] and before["bytes"] == row["bytes"]
                and before["links"] >= 1, "SOURCE_ID")
        require(not (before["pending"] or before["directory"] or before["reparse"]), "SOURCE_SHAPE")
        digest = hashlib.sha256()
        remaining = before["bytes"]
        while remaining:
            size = min(65536, remaining)
            buffer, got = c.create_string_buffer(size), DWORD()
            api.good("ReadFile", handle, buffer, size, c.byref(got), None, read=size)
            require(got.value == size, "SOURCE_SHORT_READ")
            digest.update(buffer.raw)
            remaining -= size
        probe, got = c.create_string_buffer(1), DWORD()
        api.good("ReadFile", handle, probe, 1, c.byref(got), None, read=1)
        require(got.value == 0 and digest.hexdigest() == row["sha256"], "SOURCE_HASH_EOF")
        first.append(before)

    def close_if_owned(handle):
        if handle in api.owned:
            api.close(handle)

    def wait_for(handle, milliseconds):
        value, _ = api.call("WaitForSingleObject", handle, milliseconds)
        require(value in (0, 258), "WAIT_RESULT")
        return value == 0

    def terminalize(case, forced_code=None):
        handle = case["process"]
        if not case["terminal_signaled"]:
            case["terminal_signaled"] = wait_for(handle, 0)
        if not case["terminal_signaled"]:
            require(forced_code is not None, "PROCESS_NOT_TERMINAL")
            if not case.get("stop_called"):
                case["stop_called"] = True
                stop_ok, stop_error = api.call("TerminateProcess", handle, forced_code)
                case["stop_return"] = {"succeeded": bool(stop_ok), "win32": stop_error}
            require(wait_for(handle, 5000), "TERMINAL_SIGNAL_UNKNOWN")
            case["terminal_signaled"] = True
        # Stable PID comes from the original creation return, followed by the
        # same original handle's creation time, exit time and exit code.
        times = [U64() for _ in range(4)]
        api.good("GetProcessTimes", handle, *(c.byref(value) for value in times), read=32)
        created, exited = (str(value.value) for value in times[:2])
        require(int(exited) > int(created) > 0, "TERMINAL_TIME")
        if "initial" in case:
            require(created == case["initial"]["created"], "ORIGINAL_CREATION_MISMATCH")
        code = DWORD()
        api.good("GetExitCodeProcess", handle, c.byref(code), read=4)
        case["terminal"] = {"pid": case["pid"], "created": created, "exited": exited, "exit": code.value}
        case["terminal_memory"] = api.memory(handle)

    def drain_terminal(pipe, stream):
        # Child and parent write ends are closed before synchronous reads.
        for _ in range(2):
            if stream["eof"]:
                return
            size = STREAM_LIMIT + 1 - len(stream["raw"])
            buffer, got = c.create_string_buffer(size), DWORD()
            ok, error = api.call("ReadFile", pipe, buffer, size, c.byref(got), None, read=size)
            if (not ok and error == 109) or (ok and got.value == 0):
                stream["eof"] = True
                return
            require(ok and got.value <= size, "TERMINAL_STREAM_READ")
            stream["raw"].extend(buffer.raw[:got.value])
            require(len(stream["raw"]) <= STREAM_LIMIT, "STREAM_LENGTH")
        require(stream["eof"], "STREAM_EOF_UNKNOWN")

    def save_streams(case):
        for label, stream in case["streams"].items():
            name = case["name"] + "." + label + ".raw"
            if name not in files:
                seal(name, bytes(stream["raw"]))

    def public_case(case):
        output = {key: val for key, val in case.items()
                  if key not in {"process", "thread", "parent", "pipes", "storage", "streams"}}
        output["streams"] = {key: {"bytes": len(value["raw"]), "eof": value["eof"]}
                             for key, value in case["streams"].items()}
        output["original_process_released"] = (
            bool(case.get("process")) and case["process"] not in api.owned)
        return output

    def finish_streams(case):
        for parent_copy in case["parent"]:
            close_if_owned(parent_copy)
        errors = []
        for label, pipe in case["pipes"].items():
            try:
                drain_terminal(pipe, case["streams"][label])
            except Exception as error:
                errors.append(label + ":" + str(error)[:128])
        require(not errors, "STREAM_COLLECTION:" + ",".join(errors))
        save_streams(case)
        case["terminal_and_eof_ns"] = time.monotonic_ns()

    def retire(case):
        if case["attributes"]:
            api.call("DeleteProcThreadAttributeList", case["storage"])
            case["attributes"] = False
        for handle in (*case["pipes"].values(), case.get("thread"), case.get("process")):
            close_if_owned(handle)

    def run(case):
        # Capture every created handle in api.owned, including partial pipe setup.
        security = sdk["SA"](c.sizeof(sdk["SA"]), None, 1)
        nul = api.own(api.good("CreateFileW", "NUL", 0x80000000, 3,
                               c.byref(security), 3, 0, None))
        case["parent"].append(nul)
        for label in ("stdout", "stderr"):
            reader, writer = api.pipe()
            case["pipes"][label] = reader
            case["parent"].append(writer)
        size = SIZE()
        value, error = api.call("InitializeProcThreadAttributeList", None, 1, 0, c.byref(size), read=8)
        require(not value and error == 122 and 0 < size.value <= 65536, "ATTRIBUTE_SIZE")
        storage = case["storage"] = c.create_string_buffer(size.value)
        api.good("InitializeProcThreadAttributeList", storage, 1, 0, c.byref(size))
        case["attributes"] = True
        inherited = (H * 3)(*case["parent"])
        api.good("UpdateProcThreadAttribute", storage, 0, 0x20002, inherited, c.sizeof(inherited), None, None)
        startup, info = sdk["SIX"](), sdk["PI"]()
        startup.base.cb, startup.base.flags = c.sizeof(startup), 0x100
        startup.base.stdin, startup.base.stdout, startup.base.stderr = case["parent"]
        startup.attributes = c.cast(storage, H)
        argv = [PYTHON, "-I", "-S", "-B", "-u", "-X", "utf8", "-c", CHILD,
                case["name"], ABI_ROOT, ABI_NAME, str(ABI_BYTES), ABI_SHA]
        command = c.create_unicode_buffer(subprocess.list2cmdline(argv))
        seal(case["name"] + ".slot", {"create_quota": 1, "no_retry": True})
        case["create_ns"] = time.monotonic_ns()
        issued[case["name"]] = 1
        api.good("CreateProcessW", PYTHON, command, None, None, True, 0x08080004,
                 None, str(ROOT), c.byref(startup), c.byref(info))
        case["pid"] = info.pid
        case["process"] = api.own(info.process)
        case["thread"] = api.own(info.thread)
        for handle in case["parent"]:
            close_if_owned(handle)
        process = case["process"]
        case["initial"] = api.identity(process)
        require(case["initial"]["pid"] == case["pid"] and case["initial"]["exited"] == "0"
                and case["initial"]["image"].casefold() == PYTHON.casefold(), "CREATED_IMAGE_IDENTITY")
        job = INT()
        api.good("IsProcessInJob", process, None, c.byref(job), read=4)
        case["in_inherited_job"] = bool(job.value)
        require(case["in_inherited_job"] and not wait_for(process, 0), "INHERITED_JOB_OR_SUSPENSION")
        case["pre_set_memory"] = api.memory(process)
        api.good("SetProcessWorkingSetSizeEx", process, MINIMUM, MAXIMUM, 6)
        case["pre_resume_limits"] = api.working(process)
        limits = case["pre_resume_limits"]
        require((limits["minimum"], limits["maximum"]) == (MINIMUM, MAXIMUM)
                and limits["flags"] & 4 and not limits["flags"] & 8, "PRE_RESUME_LIMIT")
        previous, _ = api.call("ResumeThread", case["thread"])
        require(previous == 1, "FIRST_RESUME_COUNT")
        case["resume_previous_count"] = previous
        close_if_owned(case["thread"])

        deadline = case["create_ns"] + 15_000_000_000
        while time.monotonic_ns() < deadline:
            for label, pipe in case["pipes"].items():
                api.drain(pipe, case["streams"][label])
            if case["name"] == STOP and b"\n" in case["streams"]["stdout"]["raw"]:
                case["planned_stop_trigger_ns"] = time.monotonic_ns()
                break
            if wait_for(process, 50):
                case["terminal_signaled"] = True
                break
        require(case["terminal_signaled"] or "planned_stop_trigger_ns" in case, "OBSERVATION_TIMEOUT")
        terminalize(case, STOP_CODE if case["name"] == STOP else None)
        finish_streams(case)
        report = json.loads(case["streams"]["stdout"]["raw"])
        require(report["pid"] == case["pid"] and report["case"] == case["name"]
                and report["code_sha256"] == sha(CHILD.encode()), "CHILD_REPORT_BINDING")
        require(report["abi_explicit_read"] == {"calls": 1, "requested": ABI_BYTES + 1,
                                                "returned": ABI_BYTES}, "ABI_READ_RECEIPT")
        require(report["initial"] == limits and report["after_touch"] == limits
                and report["allocation"] == ALLOCATION, "CHILD_LIMIT_OR_INPUT")
        require(all(name.casefold() in names for name in report["origins"])
                and os.path.join(ABI_ROOT, ABI_NAME).casefold() in
                {name.casefold() for name in report["origins"]}, "OBSERVED_IMPORT_SOURCE")
        require(bytes(case["streams"]["stderr"]["raw"]) ==
                ("fixed-working-set:" + case["name"] + "\n").encode(), "STDERR_MARKER")
        expected_exit = STOP_CODE if case["name"] == STOP else 0
        require(case["terminal"]["exit"] == expected_exit
                and (case["name"] != STOP or case.get("stop_return", {}).get("succeeded")),
                "EXIT_OR_STOP_MISMATCH")
        case["child"] = report
        case["peak_working_over_setting"] = max(0, case["terminal_memory"]["peak_working"] - MAXIMUM)
        retire(case)
        case["released_ns"] = time.monotonic_ns()
        case["state"] = "PASS_SCOPED"

    issue = None
    custody = None
    final_count = 0
    seal("admission.json", {**admission, "native_work_calls_max": CALL_LIMIT,
        "native_tail_calls_max": TAIL_LIMIT, "explicit_read_requests_max": REQUEST_LIMIT,
        "native_failure_tail_calls_bound": 127, "source_pins_max": 109,
        "budget_model": "explicit native and high-level charges, excluding implicit platform I/O",
        "cases": [NORMAL, STOP], "create_attempts_each": 1, "auto_retries": 0,
        "simultaneous_children": 1, "allocation": ALLOCATION, "new_jobs": 0,
        "maximum": MAXIMUM, "formal_native_starts": 0, "V3_replays": 0})
    seal("child.py.txt", CHILD.encode())
    try:
        for source in catalog:
            pin(source)
        for name in (NORMAL, STOP):
            current = {"name": name, "state": "UNKNOWN", "attributes": False, "parent": [],
                       "pipes": {}, "terminal_signaled": False,
                       "streams": {label: {"raw": bytearray(), "eof": False}
                                   for label in ("stdout", "stderr")}}
            run(current)
            cases.append(public_case(current))
            current = None
        final = [file_meta(handle) for handle in pins]
        require(first == final, "SOURCE_CONTINUITY")
        seal("sources.before_release.json", [
            {"path": row["path"], "sha256": row["sha256"], "first": start, "final": end}
            for row, start, end in zip(catalog, first, final)])
        final_count = len(final)
    except Exception as error:
        issue = {"type": type(error).__name__, "message": str(error)[:512]}

    api.cleanup = True
    try:
        if current is not None:
            if current.get("process") in api.owned:
                if "terminal" not in current:
                    terminalize(current, CLEANUP_CODE)
                finish_streams(current)
            retire(current)
        for handle in tuple(api.owned):
            api.close(handle)
    except Exception as error:
        custody = {"type": type(error).__name__, "message": str(error)[:512]}
        if current is not None:
            save_streams(current)
    if current is not None:
        cases.append(public_case(current))

    peak = None
    peak_issue = None
    if custody is None and api.tail_calls <= TAIL_LIMIT - 2:
        # Final metric is charged to the reserved tail after native release.
        try:
            peak = api.memory(api.good("GetCurrentProcess"))
        except Exception as error:
            peak_issue = str(error)[:128]
    seal("native.calls.json", api.events)
    state = "PASS_SCOPED_TWO_CASES" if not issue and not custody else "UNKNOWN_NO_RETRY"
    final_stdout = encode({"state": state, "evidence": str(RESULTS / "actual.json")})
    summary = {
        "schema": "g2-pre-resume-ws-control/2", "state": state, "issue": issue,
        "custody_issue": custody, "cases": cases, "creation_calls": issued,
        "source_first_count": len(first), "source_final_count": final_count,
        "source_live": sum(handle in api.owned for handle in pins), "owned_live": len(api.owned),
        "parent_memory_at_final_observation": peak, "parent_memory_issue": peak_issue,
        "new_jobs": 0, "formal_native_starts": 0,
        "V3_replays": 0, "files_before_final_receipt": files,
        "resources": {
            "native_work_calls": api.work_calls, "native_tail_calls": api.tail_calls,
            "native_read_requests": api.requested,
            "explicit_read_requests_with_reservations": api.requested
                + admission["parent_python_read_requests"] + admission["child_abi_read_requests_reserved"],
            "parent_python_input_operations": admission["parent_python_input_operations"],
            "child_explicit_abi_open_read_close_reserved": 3 * sum(issued.values()),
            "child_abi_native_calls_reserved": 4 * sum(issued.values()),
            "child_raw_writes_reserved": 2 * sum(issued.values()),
            "child_raw_write_bytes_reserved": 8256 * sum(issued.values()),
            "parent_output_operations_including_final_receipt_and_report": output_operations + 5,
            "parent_output_bytes_before_final_receipt": output_bytes,
            "final_receipt_requested_bytes": 0,
            "final_report_write_requests": 1, "final_report_requested_bytes": len(final_stdout),
            "elapsed_to_final_seal_request_ns": time.monotonic_ns() - began,
        },
    }
    body = encode(summary)
    while summary["resources"]["final_receipt_requested_bytes"] != len(body):
        summary["resources"]["final_receipt_requested_bytes"] = len(body)
        body = encode(summary)
    seal("actual.json", body)
    require(os.write(1, final_stdout) == len(final_stdout), "FINAL_REPORT_SHORT_WRITE")
    if custody is not None:
        while True:
            time.sleep(30)
    return 0 if state.startswith("PASS") else 2


if __name__ == "__main__":
    sys.exit(main())
