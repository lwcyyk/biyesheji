"""Qualify two commitment limits on fixed ordinary child workloads."""

import ast
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "G2_JOB_COMMIT_COMPONENT_V2"
PYTHON = r"C:\Program Files\Python314\python.exe"
IMAGE_SHA = "467014615a5255aca450ae88100dd2caf887da87657f00e3c2171ec44a685aec"
DEFINITIONS_SHA = "3cc6c111b1593e4f3e1c020bd258b23611570020665f6177f507f1398ef2e95d"
MIB = 1 << 20
PER_PROCESS, TOTAL = 128 * MIB, 192 * MIB
FLAGS = 0x2308

WORKER = r'''import ctypes as c
import hashlib
import json
import os
import sys

role = sys.argv[1]
kernel = c.WinDLL("kernel32", use_last_error=True)
alloc = kernel.VirtualAlloc
alloc.restype, alloc.argtypes = c.c_void_p, [c.c_void_p, c.c_size_t, c.c_uint32, c.c_uint32]
free = kernel.VirtualFree
free.argtypes = [c.c_void_p, c.c_size_t, c.c_uint32]

def report(**fields):
    raw = (json.dumps(fields, separators=(",", ":")) + "\n").encode()
    assert len(raw) <= 1024
    sys.stdout.buffer.write(raw)
    sys.stdout.buffer.flush()

code = sys.orig_argv[sys.orig_argv.index("-c") + 1]
report(step="READY", pid=os.getpid(), code_sha256=hashlib.sha256(code.encode()).hexdigest())
plan = {"A": (("A96", 96), ("FREE", 0), ("EXIT", 0)),
        "B": (("B48", 48), ("JOINT", 56), ("AFTER", 56), ("SINGLE", 32), ("EXIT", 0))}
blocks = []
for step, mebibytes in plan[role]:
    assert sys.stdin.buffer.readline(64).strip() == step.encode()
    if step == "EXIT":
        break
    if step == "FREE":
        for block in blocks:
            assert free(block, 0, 0x8000) == 1
        blocks.clear()
        report(step=step, released=True)
        continue
    size = mebibytes << 20
    c.set_last_error(0)
    block = alloc(None, size, 0x3000, 4)
    error = c.get_last_error()
    if block:
        blocks.append(block)
        c.c_ubyte.from_address(block).value = 37
        c.c_ubyte.from_address(block + size - 1).value = 37
    report(step=step, requested=size, committed=bool(block), win32=error)
for block in blocks:
    assert free(block, 0, 0x8000) == 1
'''


def require(value, reason):
    if not value:
        raise RuntimeError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    return (json.dumps(value, ensure_ascii=True, indent=2) + "\n").encode()


def save(name, value):
    raw = value if isinstance(value, bytes) else encode(value)
    require(len(raw) <= 1048576, "RECORD_LENGTH")
    with (OUT / name).open("xb", buffering=0) as file:
        require(file.write(raw) == len(raw), "RECORD_SHORT_WRITE")
        os.fsync(file.fileno())


def release_parent_ends(child, close):
    """Remove each confirmed closed end from this child's ownership list."""
    ends = child["parent"]
    while ends:
        close(ends[0])
        del ends[0]


def main(expected):
    require(sha(Path(__file__).read_bytes()) == expected, "FIXTURE_SHA")
    require(not OUT.exists(), "CONTROL_ALREADY_DISPATCHED")
    source = (ROOT / "R5_HARD_WORKING_SET_COMPONENT_V1.py.txt").read_bytes()
    require(sha(source) == DEFINITIONS_SHA, "DEFINITIONS_SHA")
    sdk = {}
    prefix = source.decode().split("def child():", 1)[0]
    exec(compile(prefix, "<frozen Win32 definitions>", "exec"), sdk)
    ast.parse(WORKER)
    c, H, D, I, S = (sdk[name] for name in ("c", "H", "D", "I", "S"))

    class Metered(sdk["Api"]):
        def __init__(self):
            super().__init__()
            self.requested = 0

        def call(self, name, *args, read=0):
            require(self.requested + read <= 524288 - (0 if self.cleanup else 65536),
                    "CONTROL_READ_BYTES")
            self.requested += read
            count, limit = (("tail_calls", 128) if self.cleanup else ("work_calls", 3000))
            issued = getattr(self, count)
            require(issued < limit, "CONTROL_PHASE_CALLS")
            setattr(self, count, issued + 1)
            event = {"api": name, "read_requested": read, "tail": self.cleanup, "returned": "UNKNOWN"}
            self.events.append(event)
            c.set_last_error(0)
            returned = getattr(self.k, name)(*args)
            error = c.get_last_error()
            event.update(returned=returned, error=error)
            return returned, error

    api = Metered()
    for name, returned, args in (
        ("CreateFileW", H, [c.c_wchar_p, D, D, H, D, D, H]),
        ("GetFileInformationByHandleEx", I, [H, I, H, D]),
        ("WriteFile", I, [H, H, D, H, H]),
    ):
        function = getattr(api.k, name)
        function.restype, function.argtypes = returned, args

    OUT.mkdir()
    start_ns = time.monotonic_ns()
    save("admission.json", {"fixture_sha256": expected, "python": PYTHON, "image_sha256": IMAGE_SHA,
        "child_source_sha256": sha(WORKER.encode()), "child_starts_max": 2, "active_private_slots": 2,
        "new_jobs_max": 1, "per_process_commit_bytes": PER_PROCESS, "job_commit_bytes": TOTAL,
        "largest_single_request": 96 * MIB, "flags": FLAGS, "native_work_calls": 3000,
        "native_tail_calls": 128, "explicit_parent_read_requests": 524288, "capture_bytes_per_stream": 8192,
        "automatic_retries": 0, "formal_native_starts": 0, "V3_replays": 0})
    save("worker.py.txt", WORKER.encode())
    state = {"state": "UNKNOWN", "children": {}, "allocations": [], "job_snapshots": [],
             "create_calls": 0, "job_create_calls": 0, "formal_native_starts": 0, "V3_replays": 0}
    children = {}
    image_pin = job = None
    close_attempts = set()
    pipe_records = []

    def close(handle):
        if handle in api.owned:
            require(handle not in close_attempts, "PRIOR_CLOSE_UNKNOWN")
            close_attempts.add(handle)
            api.close(handle)
            close_attempts.remove(handle)

    def metadata(handle):
        result = []
        for kind, length in ((18, 24), (1, 24), (9, 8)):
            buffer = c.create_string_buffer(length)
            api.good("GetFileInformationByHandleEx", handle, kind, buffer, length, read=length)
            result.append(buffer.raw)
        return result

    def job_snapshot(phase, handle):
        info, returned = sdk["Extended"](), D()
        api.good("QueryInformationJobObject", handle, 9, c.byref(info), c.sizeof(info),
                 c.byref(returned), read=144)
        need = {"phase": phase, "bytes": returned.value, "flags": info.basic.flags,
                "active_limit": info.basic.active, "process_limit": info.process_memory,
                "job_limit": info.job_memory, "peak_process_commit": info.peak_process,
                "peak_job_commit": info.peak_job}
        state["job_snapshots"].append(need)
        require((returned.value, info.basic.flags, info.basic.active, info.process_memory, info.job_memory)
                == (144, FLAGS, 2, PER_PROCESS, TOTAL), "JOB_CONFIGURATION")
        return need

    def member(process, expected):
        value = I()
        api.good("IsProcessInJob", process, job, c.byref(value), read=4)
        require(bool(value.value) is expected, "JOB_MEMBERSHIP")

    def dispatch(role):
        child = children[role] = {"role": role, "process": None, "thread": None,
            "streams": [{"raw": bytearray(), "eof": False}, {"raw": bytearray(), "eof": False}],
            "decoded": 0}
        row = state["children"][role] = {"role": role}
        rc, wp = api.pipe(True)
        ro, wo = api.pipe()
        re, we = api.pipe()
        child.update(stdin=wp, read=(ro, re), parent=[rc, wo, we])
        size = S()
        ok, err = api.call("InitializeProcThreadAttributeList", None, 2, 0, c.byref(size), read=8)
        require(not ok and err == 122 and 0 < size.value <= 65536, "PROC_ATTRIBUTES")
        storage, live = c.create_string_buffer(size.value), False
        inherited, jobs = (H * 3)(rc, wo, we), (H * 1)(job)
        try:
            api.good("InitializeProcThreadAttributeList", storage, 2, 0, c.byref(size))
            live = True
            api.good("UpdateProcThreadAttribute", storage, 0, 0x20002, inherited, c.sizeof(inherited), None, None)
            api.good("UpdateProcThreadAttribute", storage, 0, 0x2000D, jobs, c.sizeof(jobs), None, None)
            startup, info = sdk["SIX"](), sdk["PI"]()
            startup.base.cb, startup.base.flags = c.sizeof(startup), 0x100
            startup.base.stdin, startup.base.stdout, startup.base.stderr = rc, wo, we
            startup.attributes = c.cast(storage, H)
            args = [PYTHON, "-I", "-S", "-B", "-u", "-X", "utf8", "-c", WORKER, role]
            command = c.create_unicode_buffer(subprocess.list2cmdline(args))
            save(role + ".slot", b"ONE_PRIVATE_JOB_CHILD_NO_RETRY\n")
            state["create_calls"] += 1
            api.good("CreateProcessW", PYTHON, command, None, None, True, 0x08080004, None, str(ROOT),
                     c.byref(startup), c.byref(info))
            child["process"], child["thread"] = api.own(info.process), api.own(info.thread)
            row["initial"] = api.identity(child["process"])
            require(row["initial"]["pid"] == info.pid and row["initial"]["image"].casefold() == PYTHON.casefold()
                    and row["initial"]["exited"] == "0", "CREATION_IDENTITY")
            member(child["process"], True)
            require(api.call("WaitForSingleObject", child["process"], 0)[0] == 258, "CHILD_NOT_LIVE")
            row["member_before_resume"] = True
            release_parent_ends(child, close)
            row["previous_suspend_count"] = api.call("ResumeThread", child["thread"])[0]
            require(row["previous_suspend_count"] == 1, "FIRST_RESUME")
            close(child["thread"])
        finally:
            if live:
                api.call("DeleteProcThreadAttributeList", storage)

    def capture(child):
        for pipe, stream in zip(child.get("read", ()), child["streams"]):
            if pipe in api.owned:
                api.drain(pipe, stream)

    def reply(role, phase):
        child = children[role]
        deadline = time.monotonic() + 4
        for _ in range(400):
            if time.monotonic() >= deadline:
                break
            capture(child)
            raw = child["streams"][0]["raw"]
            end = raw.find(b"\n", child["decoded"])
            if end >= 0:
                result = json.loads(raw[child["decoded"]:end])
                child["decoded"] = end + 1
                require(result["step"] == phase, "OBSERVATION_SEQUENCE")
                return result
            if child["streams"][0]["eof"]:
                break
            time.sleep(.01)
        raise RuntimeError("CONTROL_REPLY_MISSING:" + role + ":" + phase)

    def command(role, step, respond=True):
        raw = (step + "\n").encode()
        buffer, sent = c.create_string_buffer(raw), D()
        api.good("WriteFile", children[role]["stdin"], buffer, len(raw), c.byref(sent), None)
        require(sent.value == len(raw), "COMMAND_SHORT_WRITE")
        pipe_records.append({"role": role, "step": step, "bytes": sent.value})
        if respond:
            result = reply(role, step)
            state["allocations"].append({"role": role, **result})
            job_snapshot(step, job)
            return result

    issue = None
    custody = None
    try:
        image_pin = api.own(api.good("CreateFileW", PYTHON, 0x80020080, 1, None, 3, 0x00200000, None))
        first = metadata(image_pin)
        q = int.from_bytes(first[1][8:16], "little", signed=True)
        require(q == 106328 and int.from_bytes(first[1][16:20], "little") == 1
                and not any(first[1][20:22]) and not int.from_bytes(first[2][:4], "little") & 0x400,
                "IMAGE_SHAPE")
        checks = []
        while q:
            count = min(q, 65536)
            buffer, received = c.create_string_buffer(count), D()
            api.good("ReadFile", image_pin, buffer, count, c.byref(received), None, read=count)
            require(received.value == count, "PINNED_IMAGE_SHORT_READ")
            checks.append(buffer.raw)
            q -= count
        buffer, received = c.create_string_buffer(1), D()
        api.good("ReadFile", image_pin, buffer, 1, c.byref(received), None, read=1)
        require(received.value == 0 and sha(b"".join(checks)) == IMAGE_SHA, "IMAGE_DIGEST_EOF")
        del checks
        state["image_file_id"] = first[0].hex()
        save("job.slot", b"ONE_PRIVATE_COMPONENT_JOB\n")
        state["job_create_calls"] = 1
        job = api.own(api.good("CreateJobObjectW", None, None))
        member(api.good("GetCurrentProcess"), False)
        configured = sdk["Extended"]()
        configured.basic.flags, configured.basic.active = FLAGS, 2
        configured.process_memory, configured.job_memory = PER_PROCESS, TOTAL
        api.good("SetInformationJobObject", job, 9, c.byref(configured), c.sizeof(configured))
        job_snapshot("EMPTY_CONFIGURED", job)
        for role in ("A", "B"):
            dispatch(role)
            ready = reply(role, "READY")
            require(ready["pid"] == state["children"][role]["initial"]["pid"]
                    and ready["code_sha256"] == sha(WORKER.encode()), "WORKER_CODE_BINDING")
            state["children"][role]["baseline"] = api.memory(children[role]["process"])

        require(command("A", "A96")["committed"] and command("B", "B48")["committed"], "HOLD_SETUP")
        p = children["B"]["process"]
        state["B_before_joint_probe"] = api.memory(p)
        require(state["B_before_joint_probe"]["private"] + 56 * MIB < PER_PROCESS, "JOINT_ISOLATION")
        denied = command("B", "JOINT")
        require(not denied["committed"] and denied["win32"] != 0, "JOINT_LIMIT_DID_NOT_REFUSE")
        require(command("A", "FREE")["released"], "OTHER_PROCESS_RELEASE")
        allowed = command("B", "AFTER")
        require(allowed["committed"] and allowed["requested"] == denied["requested"], "MATCHED_POSITIVE_CONTROL")
        state["before_process_probe"] = {role: api.memory(children[role]["process"]) for role in ("A", "B")}
        require(sum(report["private"] for report in state["before_process_probe"].values()) + 32 * MIB < TOTAL,
                "PER_PROCESS_ISOLATION")
        denied = command("B", "SINGLE")
        require(not denied["committed"] and denied["win32"] != 0, "PROCESS_LIMIT_DID_NOT_REFUSE")
        command("B", "EXIT", respond=False)
        command("A", "EXIT", respond=False)
        for child in children.values():
            close(child["stdin"])
            require(api.call("WaitForSingleObject", child["process"], 3000)[0] == 0, "NORMAL_TERMINAL_SIGNAL")
            child["terminal"] = True
        job_snapshot("AFTER_TERMINAL", job)
        require(metadata(image_pin) == first, "IMAGE_CONTINUITY")
        state["image_first_final_equal"] = True
    except Exception as error:
        issue = {"type": type(error).__name__, "message": str(error)[:256]}

    api.cleanup = True
    try:
        if issue and job in api.owned:
            require(api.call("TerminateJobObject", job, 0xCC025506)[0], "PRIVATE_JOB_STOP_UNKNOWN")
        for role, child in children.items():
            process = child["process"]
            row = state["children"][role]
            if not process:
                continue
            require(child.get("terminal") or api.call("WaitForSingleObject", process, 4000)[0] == 0,
                    "ORIGINAL_WAIT_UNKNOWN")
            terminal = api.identity(process, False)
            code = D()
            api.good("GetExitCodeProcess", process, c.byref(code), read=4)
            require(int(terminal["exited"]) > int(terminal["created"]) > 0, "ORIGINAL_TERMINAL_TIME")
            if "initial" in row:
                require(terminal["created"] == row["initial"]["created"] and terminal["pid"] == row["initial"]["pid"],
                        "ORIGINAL_TERMINAL_IDENTITY")
            row.update(terminal=terminal, exit=code.value, terminal_memory=api.memory(process))
            release_parent_ends(child, close)
            for _ in range(6):
                capture(child)
                if all(stream["eof"] for stream in child["streams"]):
                    break
            require(all(stream["eof"] for stream in child["streams"]), "BOTH_STREAM_EOF_UNKNOWN")
        for handle in tuple(api.owned):
            close(handle)
    except Exception as error:
        custody = {"type": type(error).__name__, "message": str(error)[:256]}
    for role, child in children.items():
        row = state["children"][role]
        for name, stream in zip(("stdout", "stderr"), child["streams"]):
            raw = bytes(stream["raw"])
            save(role + "." + name + ".raw", raw)
            row[name] = {"bytes": len(raw), "eof": stream["eof"], "sha256": sha(raw)}
        row["original_released"] = child["process"] is not None and child["process"] not in api.owned
    success = (issue is None and custody is None and all(row.get("exit") == 0 and row["stderr"]["bytes"] == 0
                                                        for row in state["children"].values()))
    state.update(state="PASS_SCOPED" if success else "UNKNOWN_NO_RETRY", issue=issue, custody=custody,
        owned_live=len(api.owned), native_work_calls=api.work_calls, native_tail_calls=api.tail_calls,
        native_requested_read_bytes=api.requested, writes=pipe_records, elapsed_before_final_seal_ns=time.monotonic_ns()-start_ns)
    save("native.calls.json", api.events)
    save("actual.json", state)
    print(json.dumps({"state": state["state"], "child_starts": state["create_calls"], "issue": issue,
                      "custody": custody, "owned_live": state["owned_live"]}), flush=True)
    if custody:
        while True:
            time.sleep(30)
    return 0 if success else 2


if __name__ == "__main__":
    require(len(sys.argv) == 2, "CONTROL_ARGUMENTS")
    sys.exit(main(sys.argv[1]))
