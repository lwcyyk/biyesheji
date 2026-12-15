"""One synthetic suspended child with Job and inherited-pipe attributes."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import types

HERE = Path(__file__).resolve().parent
SOURCE = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_ROOT_SOURCE_V3\trusted_h.py")
ABI = HERE.parent / "R56_ABI_CREATEFILE_SDDL_COMPONENT_V1" / "build" / "g2_platform_abi.cp312-win_amd64.pyd"
assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == "46c5abc1d87bbeb897619d65077b6f4c421bef187c9c72202c465f172811dece"
assert hashlib.sha256(ABI.read_bytes()).hexdigest() == "d104522ffdd262ef27bbeb5fdf5d2374ae1ebe5e836256c80862cf9c23ec8ef0"
sys.path[:0] = [str(HERE), str(ABI.parent)]
import g2_platform_abi as abi
from r56_native_direct import install

module = types.ModuleType("_r56_job_fixture_host")
module.__file__ = str(SOURCE)
sys.modules[module.__name__] = module
exec(compile(SOURCE.read_bytes(), str(SOURCE), "exec"), module.__dict__)
module.os, module.time = os, time
module.IO_STATE = {"read_bytes": 0, "budget": None}


class Budget:
    def __init__(self):
        self.used = {"win32": 0, "read_bytes": 0, "pipe_hint": 0}
        self.limits = {"win32": 1024, "handles": 24, "raw_stream_bytes": 65536}
        self.hard_deadline = self.read_deadline = time.monotonic() + 30

    def admit(self):
        assert time.monotonic() < self.hard_deadline

    def take(self, name, amount=1):
        self.used[name] = self.used.get(name, 0) + amount


memory = install(module, abi, "H")
budget = Budget()
native = module.Native(budget, {"_capacity": {"successor_native_cleanup_reserve": 128}})
module.IO_STATE["budget"] = budget
data = {"state": "UNKNOWN", "steps": [], "create_calls": 0, "created": False,
        "terminal": False, "stdout_eof": False, "stderr_eof": False,
        "termination_calls": 0, "formal_native_starts": 0}
process_handle = None
attributes_initialized = False
stdout, stderr = bytearray(), bytearray()
try:
    current = native.good("GetCurrentProcess")
    outer = memory.c_int32()
    native.good("IsProcessInJob", current, None, memory.byref(outer))
    data["worker_in_existing_job"] = bool(outer.value)
    job = native.own(native.good("CreateJobObjectW", None, None))
    limits = native.EXT()
    limits.basic.flags, limits.basic.active = 0x2000 | 0x8, 2
    native.good("SetInformationJobObject", job, 9, memory.byref(limits), memory.sizeof(limits))
    stdin_r, stdin_w = native.pipe(4096, child_read=True)
    stdout_r, stdout_w = native.pipe(4096)
    stderr_r, stderr_w = native.pipe(4096)
    inherited = (memory.c_void_p * 3)(stdin_r, stdout_w, stderr_w)
    jobs = (memory.c_void_p * 1)(job)
    size = memory.c_size_t()
    ok, error = native.call("InitializeProcThreadAttributeList", None, 2, 0, memory.byref(size))
    assert not ok and error == 122 and 0 < size.value <= 65536
    storage = memory.create_string_buffer(size.value)
    native.good("InitializeProcThreadAttributeList", storage, 2, 0, memory.byref(size))
    attributes_initialized = True
    native.good("UpdateProcThreadAttribute", storage, 0, 0x20002, inherited, memory.sizeof(inherited), None, None)
    native.good("UpdateProcThreadAttribute", storage, 0, 0x2000D, jobs, memory.sizeof(jobs), None, None)
    startup, process = native.SIX(), native.PI()
    startup.base.cb, startup.base.flags = memory.sizeof(startup), 0x100
    startup.base.stdin, startup.base.stdout, startup.base.stderr = stdin_r, stdout_w, stderr_w
    startup.attributes = memory.cast(storage, memory.c_void_p)
    command = memory.create_unicode_buffer(subprocess.list2cmdline(
        [sys.executable, "-I", "-S", "-B", "-c",
         "import sys;sys.stdout.buffer.write(b'synthetic-ok\\n');sys.stderr.buffer.write(b'synthetic-note\\n')"]))
    environment = memory.create_unicode_buffer("SystemRoot=C:\\Windows\0WINDIR=C:\\Windows\0\0")
    data["create_calls"] = 1
    ok, error = native.call("CreateProcessW", sys.executable, command, None, None, True,
                            0x4 | 0x80000 | 0x400 | 0x08000000, environment, str(HERE),
                            memory.byref(startup), memory.byref(process))
    data["create_return"], data["create_error"] = bool(ok), error
    if not ok:
        raise RuntimeError("SYNTHETIC_CREATE_REFUSED")
    process_handle = native.own(process.process)
    thread = native.own(process.thread)
    data.update(created=True, child_pid=process.pid)
    assert native.good("GetProcessId", process_handle) == process.pid
    membership = memory.c_int32()
    native.good("IsProcessInJob", process_handle, job, memory.byref(membership))
    assert membership.value == 1
    data["job_membership"] = True
    for value in (stdin_r, stdin_w, stdout_w, stderr_w):
        native.close(value)
    previous, error = native.call("ResumeThread", thread)
    assert previous == 1 and error == 0
    native.close(thread)
    while not (native.stream_eof.get(stdout_r) and native.stream_eof.get(stderr_r)):
        assert time.monotonic() < budget.read_deadline
        native.drain(stdout_r, stdout)
        native.drain(stderr_r, stderr)
        time.sleep(0.005)
    data["stdout_eof"] = data["stderr_eof"] = True
    wait, _ = native.call("WaitForSingleObject", process_handle, 5000, cleanup=True)
    assert wait == 0
    code = memory.c_uint32()
    native.good("GetExitCodeProcess", process_handle, memory.byref(code), cleanup=True)
    data["terminal"], data["exit"] = True, code.value
    assert code.value == 0 and stdout == b"synthetic-ok\n" and stderr == b"synthetic-note\n"
    data["state"] = "PASS_SCOPED_COMPONENT"
except BaseException as error:
    data["issue"] = {"type": type(error).__name__, "message": str(error)}
finally:
    if process_handle and process_handle in native.handles and not data["terminal"]:
        try:
            data["termination_calls"] = 1
            native.good("TerminateProcess", process_handle, 1, cleanup=True)
            wait, _ = native.call("WaitForSingleObject", process_handle, 5000, cleanup=True)
            data["terminal"] = wait == 0
        except BaseException as error:
            data["cleanup_issue"] = {"type": type(error).__name__, "message": str(error)}
    if attributes_initialized:
        try:
            native.call("DeleteProcThreadAttributeList", storage, cleanup=True)
        except BaseException as error:
            data["attribute_cleanup_issue"] = type(error).__name__
    for value in tuple(native.handles):
        try:
            native.close(value)
        except BaseException as error:
            data.setdefault("close_issues", []).append(type(error).__name__)
    data["handles_remaining"] = len(native.handles)
    data["pending_slots"] = len(native.native_return_slots)
    data["ownership_unknown"] = native.ownership_unknown
    data["budget"] = budget.used
    data["clock_account_matches_native_calls"] = budget.used.get("clocks", 0) == budget.used["win32"]
    data["ctypes_loaded"] = "ctypes" in sys.modules

for name, raw in (("job_child.stdout.raw", bytes(stdout)), ("job_child.stderr.raw", bytes(stderr))):
    with (HERE / name).open("xb") as fp:
        fp.write(raw)
print(json.dumps(data), flush=True)
