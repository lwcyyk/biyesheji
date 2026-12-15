"""Windows custody adapter for the two frozen CC02 early-refusal cases.

The coordinator authenticates its original child, issues an attempt-specific
Grant, and decides on the exact launch scope after a durable Commit.  The
adapter preserves the existing P and S wire formats.  Windows effects are
performed only through the qualified session and its bounded native facade.
"""
from __future__ import annotations

import ctypes
from ctypes import wintypes
import ast
import argparse
import hashlib
import importlib.util
import json
import os
import queue
from pathlib import Path
import re
import struct
import subprocess
import sys
import threading
import time
import traceback
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Callable, Mapping


PROJECT = Path(r"D:\毕业设计\auth-lifecycle")
RESEARCH = Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS")
ARCHIVE = Path(r"D:\G2-CC02-FormalRecovery-V2")
CODE_ROOT = Path(r"D:\G2-CC02-FormalHostCode-V1")
SOURCE_BASE = Path(r"D:\G2-CC02-FormalRecovery-V1\code\6e1f1a656d18e413c8f5c7e4560e03df")
PREPARED = RESEARCH / "CC02_EARLY_PRE_WRITER_V1"
INTERPRETER = Path(r"C:\Program Files\Python314\python.exe")
DRIVER_SHA = "708734e9457e37f32d35eefd4fb569a73d2319021c8c74c06ea676af8f64a786"
SUPERVISOR_SHA = "c14b42ec885ce32c8def1fc801f50b6a9715bd43e908eadb92fb2619b5340607"
PROFILE_SHA = "8a9b24926932669336e5a12f6c2e6886784842904646aaf4f7a72bc4ef5f4895"
OWNER_SID = "S-1-5-21-3999791725-3004789629-844009965-1001"
PACKAGE_NAME = "G2CC02EarlyWitness.20261118.V1"
PACKAGE_SID = "S-1-15-2-550381917-1337115431-2536847776-2253184265-2406605242-3556862236-3625130306"
NTDLL = Path(r"C:\Windows\System32\ntdll.dll")
NTDLL_SHA = "a0f81bf5c610c0ff0a550adc020a58446f214790c748057bb575042e972e6a34"
TRUSTED_INSTALLER_SID = "S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464"
INVALID_HANDLE = ctypes.c_void_p(-1).value
ERROR_BROKEN_PIPE = 109
ERROR_PIPE_CONNECTED = 535
WAIT_TIMEOUT = 258
CREATE_SUSPENDED = 4
CREATE_UNICODE_ENVIRONMENT = 0x400
EXTENDED_STARTUPINFO_PRESENT = 0x80000
CREATE_NO_WINDOW = 0x08000000
READ_CONTROL = 0x20000
FILE_ATTRIBUTE_NORMAL = 0x80
FILE_FLAG_OPEN_REPARSE_POINT = 0x200000
FILE_FLAG_BACKUP_SEMANTICS = 0x02000000
MAX_RECORD = 8192
SESSION_EVIDENCE_CAP = 128 << 10
CASE_EVIDENCE_CAP = 16 << 10
OBSERVER_EVIDENCE_CAP = 16 << 10
RUNTIME_EVIDENCE_RESERVE = 288 << 10
_CLOCK_READS = 0
_CLOCK_LOCK = threading.Lock()
PRIVATE_SD = "O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;RC;;;OW)"
CODE_SD = PRIVATE_SD + f"(A;;FR;;;{OWNER_SID})(A;;FR;;;{PACKAGE_SID})"
DIRECTORY_SD = PRIVATE_SD + f"(A;;FX;;;{OWNER_SID})(A;;FX;;;{PACKAGE_SID})"
RUNTIME_DIRECTORY_SD = PRIVATE_SD + f"(A;;FRFX;;;{OWNER_SID})(A;;FRFX;;;{PACKAGE_SID})"
POLICY_SD = PRIVATE_SD + f"(A;;FR;;;{PACKAGE_SID})"


def owner_reservations() -> dict:
    """Counts include all instances; P uses its frozen, separately joined tariff."""
    return {name: dict(zip(("instances", "work_calls", "tail_calls", "work_read_bytes",
                           "tail_read_bytes", "write_bytes", "starts"), values)) for name, values in {
        "manager": (1, 5050, 600, 20 << 20, 200 << 10, 1 << 20, 6),
        "case": (2, 700, 280, 4 << 20, 80 << 10, 256 << 10, 1),
        "writer": (2, 150, 64, 128 << 10, 16 << 10, 4 << 10, 0),
        "recovery": (2, 275, 64, 512 << 10, 16 << 10, 4 << 10, 0),
        "observer": (1, 600, 328, 2 << 20, 88 << 10, 256 << 10, 1),
        "P": (2, 50, 128, 64 << 10, 0, 8 << 10, 0),
    }.items()}


def default_limits() -> dict:
    return {
        "R1": {"process_starts": 10, "automatic_reruns": 0,
               "clock_reads_per_process": 40000, "clock_reads_total": 400000},
        "R2": {"work_calls": 8000, "tail_calls": 2000,
               "work_read_bytes": 33_030_144, "tail_read_bytes": 524_288,
               "owners": owner_reservations()},
        "R3": {"handles": 512, "named_bytes": 4_194_304},
        "R4": {"directories": 16, "files": 512},
        "R5": {"working_set": 536_870_912, "private_commit": 536_870_912},
        "R6": {"write_bytes": 2_097_152},
        "R7": {"retained_bytes": 2_097_152},
        "R8": {"work_seconds": 120, "tail_seconds": 30},
    }


def new_budget(limits: Mapping[str, object] | None = None, *, role: str = "preparation",
               shared: Mapping[str, str] | None = None) -> Budget:
    selected = default_limits() if limits is None else limits
    need(set(selected) == {f"R{i}" for i in range(1, 9)} and
         all(isinstance(row, dict) and row for row in selected.values()), "CC02_ALL_RESOURCES_REQUIRED")
    start = moment_ns()
    work = start + int(selected["R8"]["work_seconds"]) * 1_000_000_000
    tail = work + int(selected["R8"]["tail_seconds"]) * 1_000_000_000
    if shared is not None:
        work, tail = int(shared["--work-until"]), int(shared["--tail-until"])
        need(start < work and tail - work == int(selected["R8"]["tail_seconds"]) * 1_000_000_000 and
             tail <= start + 150_000_000_000, "CC02_SHARED_DEADLINE_WINDOW")
    need(role == "preparation" or role in selected["R2"]["owners"], "CC02_BUDGET_OWNER")
    return Budget(selected, work, tail, role=role)


def deadline_arguments(budget: Budget) -> tuple[str, ...]:
    return ("--work-until", str(budget.work_until_ns), "--tail-until", str(budget.tail_until_ns))


def reservation_proof(limits: dict) -> dict:
    owners = limits["R2"]["owners"]
    totals = {key: sum(row["instances"] * row[key] for row in owners.values())
              for key in ("work_calls", "tail_calls", "work_read_bytes", "tail_read_bytes", "write_bytes")}
    need(all(totals[key] <= limits["R2"][key] for key in totals if key != "write_bytes") and
         totals["write_bytes"] <= limits["R6"]["write_bytes"], "CC02_JOINT_RESERVATIONS")
    starts = 1 + sum(row["instances"] * row["starts"] for row in owners.values())
    need(starts <= limits["R1"]["process_starts"], "CC02_JOINT_PROCESS_RESERVATION")
    named = (1536 + 1024 + 640 + 512 + 128) << 10
    need(named <= limits["R3"]["named_bytes"], "CC02_JOINT_NAMED_DATA_ENVELOPE")
    return {"R2_R6": totals, "process_starts_including_console": starts,
        "named_data_concurrent_envelope": named, "named_data_bytes": {"manager": 1536 << 10,
        "case": 1024 << 10, "recovery": 640 << 10, "writer": 128 << 10, "observer": 512 << 10, "P": 64 << 10,
        "console": 128 << 10},
        "concurrency": "console + observer + manager + one case + max(writer, P, recovery)",
        "runtime_output_reserve": RUNTIME_EVIDENCE_RESERVE,
        "output_bound": "128KiB manager + 48KiB two case evidence/raw/meta + 48KiB last case failure + 40KiB observer final/failure/raw + 12KiB console + 4KiB claims <= 288KiB"}


USAGE_COLUMNS = ("actor", "pid", "created", "working_set", "private_commit", "calls", "tail_calls",
                 "read_requests", "tail_read_requests", "write_requests", "tail_write_requests",
                 "process_starts", "created_files", "created_directories", "clock_reads", "peak_handles")


def measured_usage(actor: str, original: dict, report: dict) -> list:
    need(original["terminal"] and original["handles_closed"] and original["stdout_eof"] and original["stderr_eof"],
         "CC02_USAGE_ORIGINAL_CLOSURE")
    counter = dict(report["counter_before_final_stdout"])
    counter["tail_calls"] += report["final_stdout_delta"]["calls"]
    counter["tail_write_requests"] += report["final_stdout_delta"]["write_bytes"]
    need(counter["live_handles"] == 0, "CC02_USAGE_ACTOR_HANDLES")
    values = {"actor": actor, "pid": original["pid"], "created": original["created"], **original["peak"], **counter}
    return [values[key] for key in USAGE_COLUMNS]


def descendant_usage(authority: DurableAuthority, results: list) -> dict:
    rows = []
    for result in results:
        rows.append(measured_usage("case:" + result["case"], result["service"], result["result"]))
        case = authority.case_by_name[result["case"]]
        recovery = case.recovery
        artifact = next(row for row in result["result"]["artifacts"] if row["path"].endswith("p.stderr.raw"))
        control_read = len(case.records["bootstrap"]["raw"]) + len(case.records["allow_parse"]["raw"]) + 9 + 2048
        values = {"actor": "P:" + result["case"], "pid": case.child_identity["pid"],
            "created": str(case.child_identity["created"]), **recovery["p_peak"], "calls": 24, "tail_calls": 0,
            "read_requests": control_read, "tail_read_requests": 0,
            "write_requests": len(case.records["read_ack_wire"]["raw"]), "tail_write_requests": artifact["bytes"],
            "process_starts": 0, "created_files": 0, "created_directories": 0, "clock_reads": 0, "peak_handles": 5}
        rows.append([values[key] for key in USAGE_COLUMNS])
    for index, original in enumerate(authority.all_writers):
        rows.append(measured_usage("writer:" + str(index), original, json.loads(bytes.fromhex(original["stdout_hex"])) ))
    for index, value in enumerate(authority.all_children):
        original = value["recovery_process"]
        rows.append(measured_usage("recovery:" + str(index), original, json.loads(bytes.fromhex(original["stdout_hex"])) ))
    return {"columns": list(USAGE_COLUMNS), "rows": rows,
        "P_basis": "Frozen P successful early-refusal path: 24 explicit requests, 2048-byte metadata tariff plus actual controls; interpreter implicit work R5, exact streams R6/R7"}


class HostRefusal(RuntimeError):
    """An independently checked requirement was disproved."""


class HostUnknown(RuntimeError):
    """An effect or its terminal observation remains unconfirmed."""


def need(condition: bool, reason: str) -> None:
    if not condition:
        raise HostRefusal(reason)


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"),
                      allow_nan=False).encode("ascii") + b"\n"


def bounded_canonical(value: object, maximum: int) -> bytes:
    result = bytearray()
    encoder = json.JSONEncoder(ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False)
    for part in encoder.iterencode(value):
        raw = part.encode("ascii")
        need(len(result) + len(raw) + 1 <= maximum, "CC02_COMPLETE_SERIALIZED_CAPACITY")
        result.extend(raw)
    result.append(10)
    return bytes(result)


def archive_inventory(api: Win32) -> dict:
    pending, directories, files, total = [ARCHIVE], 0, 0, 0
    while pending:
        directory = pending.pop()
        directories += 1
        need(directories <= 64, "CC02_ARCHIVE_DIRECTORY_CENSUS_BOUND")
        api.budget.charge("scandir_evidence_root", read=4096)
        with os.scandir(directory) as entries:
            for entry in entries:
                api.budget.charge("stat_evidence_root_entry", read=256)
                info = entry.stat(follow_symlinks=False)
                need(not info.st_file_attributes & 0x400, "CC02_ARCHIVE_REPARSE")
                if info.st_file_attributes & 0x10:
                    pending.append(Path(entry.path))
                else:
                    files += 1
                    total += info.st_size
                    need(files <= 512, "CC02_ARCHIVE_FILE_CENSUS_BOUND")
    return {"directories": directories, "files": files, "bytes": total}


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def host_leaf(sha256: str) -> str:
    need(re.fullmatch("[a-f0-9]{64}", sha256) is not None, "CC02_HOST_VERSION_DIGEST")
    return "cc02_windows_host_" + sha256[:16] + ".py"


def compact_records(records: list[dict]) -> dict:
    columns = sorted({key for row in records for key in row})
    return {"columns": columns, "present": [sum(1 << i for i, key in enumerate(columns) if key in row)
            for row in records], "rows": [[row.get(key) for key in columns] for row in records]}


def moment_ns() -> int:
    global _CLOCK_READS
    with _CLOCK_LOCK:
        _CLOCK_READS += 1
        need(_CLOCK_READS <= 40000, "CC02_CLOCK_READ_LIMIT")
    return time.perf_counter_ns()


def wire(value: object) -> bytes:
    body = canonical(value)
    return struct.pack("<I", len(body)) + body


def load_frozen_module(path: Path, expected_sha: str, name: str, api: Win32 | None = None):
    if api is None:
        raw = path.read_bytes()
    else:
        _, raw = api.file_bytes(path, 262144)
    need(digest(raw) == expected_sha, "CC02_SOURCE_DIGEST")
    spec = importlib.util.spec_from_loader(name, loader=None, origin=str(path))
    need(spec is not None, "CC02_MODULE_SPEC")
    module = importlib.util.module_from_spec(spec)
    module.__file__ = str(path)
    sys.modules[name] = module
    try:
        exec(compile(raw, str(path), "exec"), module.__dict__)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    return module


@dataclass
class Budget:
    """Charge issued requests before dispatch, including failed operations."""

    limits: Mapping[str, object]
    work_until_ns: int
    tail_until_ns: int
    role: str = "preparation"
    calls: int = 0
    read_requests: int = 0
    write_requests: int = 0
    tail_calls: int = 0
    tail_read_requests: int = 0
    tail_write_requests: int = 0
    live_handles: int = 0
    peak_handles: int = 0
    process_starts: int = 0
    created_files: int = 0
    created_directories: int = 0
    cleanup: bool = False
    retained: list[object] = field(default_factory=list)
    events: list[dict] = field(default_factory=list)
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def charge(self, operation: str, *, read: int = 0, write: int = 0,
               tail: bool = False, calls: int = 1) -> None:
        with self._lock:
            tail = tail or self.cleanup
            deadline = self.tail_until_ns if tail else self.work_until_ns
            need(moment_ns() < deadline, "CC02_DEADLINE")
            row = self.limits["R2"]
            row = row["owners"].get(self.role, row)
            if self.role == "observer":
                row = dict(row)
                for key, value in {"work_calls": 96, "tail_calls": 64,
                                   "work_read_bytes": 512 << 10, "tail_read_bytes": 18 << 10,
                                   "write_bytes": 16 << 10}.items():
                    row[key] -= value
            need(isinstance(row, dict), "CC02_R2_REQUIRED")
            need(type(calls) is int and calls > 0 and read >= 0 and write >= 0, "CC02_NONNEGATIVE_CHARGE")
            write_cap = row.get("write_bytes", self.limits["R6"]["write_bytes"])
            need(self.write_requests + self.tail_write_requests + write <= write_cap, "CC02_WRITE_LIMIT")
            if tail:
                need(self.tail_calls + calls <= row["tail_calls"] and
                     self.tail_read_requests + read <= row["tail_read_bytes"], "CC02_TAIL_READ_LIMIT")
                self.tail_calls += calls
                self.tail_read_requests += read
                self.tail_write_requests += write
            else:
                need(self.calls + calls <= row["work_calls"] and
                     self.read_requests + read <= row["work_read_bytes"], "CC02_WORK_READ_LIMIT")
                self.calls += calls
                self.read_requests += read
                self.write_requests += write
            self.events.append({"operation": operation, "read": read, "write": write,
                                "tail": tail, "calls": calls})

    def hold(self) -> None:
        with self._lock:
            need(self.live_handles + 1 <= self.limits["R3"]["handles"], "CC02_HANDLE_LIMIT")
            self.live_handles += 1
            self.peak_handles = max(self.peak_handles, self.live_handles)

    def released(self) -> None:
        with self._lock:
            need(self.live_handles > 0, "CC02_HANDLE_ACCOUNTING")
            self.live_handles -= 1

    def snapshot(self) -> dict:
        with self._lock:
            values = {name: getattr(self, name) for name in (
                "calls", "read_requests", "write_requests", "tail_calls", "tail_read_requests",
                "tail_write_requests", "live_handles", "peak_handles", "process_starts",
                "created_files", "created_directories")}
        values["clock_reads"] = _CLOCK_READS
        values["owner"] = self.role
        return values

    def creation(self, kind: str) -> None:
        with self._lock:
            field = "created_" + kind
            need(getattr(self, field) + 1 <= self.limits["R4"][kind], "CC02_CREATION_LIMIT")
            setattr(self, field, getattr(self, field) + 1)

    def start(self) -> None:
        with self._lock:
            row = self.limits["R2"]["owners"].get(self.role)
            cap = row["starts"] if row else self.limits["R1"]["process_starts"]
            need(self.process_starts + 1 <= cap, "CC02_PROCESS_CREATE_LIMIT")
            self.process_starts += 1

    def request_account(self) -> dict:
        with self._lock:
            totals = {}
            for row in self.events:
                operation = "CloseHandle" if row["operation"].startswith("CloseHandle:") else row["operation"]
                key = (operation, row["tail"])
                value = totals.setdefault(key, [0, 0, 0, 0])
                for index, field in enumerate(("calls", "read", "write")):
                    value[index] += row[field]
                value[3] += 1
            return {"columns": ["operation", "tail", "calls", "read", "write", "charges"],
                    "rows": [[*key, *value] for key, value in sorted(totals.items())],
                    "handle_identity_records": "source/ownership records and original object observations"}


class SecurityAttributes(ctypes.Structure):
    _fields_ = [("length", wintypes.DWORD), ("descriptor", ctypes.c_void_p),
                ("inherit", wintypes.BOOL)]


class StartupInfo(ctypes.Structure):
    _fields_ = [("size", wintypes.DWORD), ("reserved", wintypes.LPWSTR),
                ("desktop", wintypes.LPWSTR), ("title", wintypes.LPWSTR),
                ("x", wintypes.DWORD), ("y", wintypes.DWORD),
                ("x_size", wintypes.DWORD), ("y_size", wintypes.DWORD),
                ("x_chars", wintypes.DWORD), ("y_chars", wintypes.DWORD),
                ("fill", wintypes.DWORD), ("flags", wintypes.DWORD),
                ("show", wintypes.WORD), ("reserved_size", wintypes.WORD),
                ("reserved_bytes", ctypes.c_void_p), ("stdin", wintypes.HANDLE),
                ("stdout", wintypes.HANDLE), ("stderr", wintypes.HANDLE)]


class StartupInfoEx(ctypes.Structure):
    _fields_ = [("base", StartupInfo), ("attributes", ctypes.c_void_p)]


class ProcessInfo(ctypes.Structure):
    _fields_ = [("process", wintypes.HANDLE), ("thread", wintypes.HANDLE),
                ("pid", wintypes.DWORD), ("tid", wintypes.DWORD)]


class SecurityCapabilities(ctypes.Structure):
    _fields_ = [("appcontainer", ctypes.c_void_p), ("capabilities", ctypes.c_void_p),
                ("count", wintypes.DWORD), ("reserved", wintypes.DWORD)]


class FileStandardInfo(ctypes.Structure):
    _fields_ = [("allocation", ctypes.c_longlong), ("length", ctypes.c_longlong),
                ("links", wintypes.DWORD), ("pending_delete", ctypes.c_ubyte),
                ("directory", ctypes.c_ubyte)]


class ProcessBasicInfo(ctypes.Structure):
    _fields_ = [("exit_status", ctypes.c_long), ("peb", ctypes.c_void_p),
        ("affinity", ctypes.c_size_t), ("priority", ctypes.c_long),
        ("pid", ctypes.c_size_t), ("parent", ctypes.c_size_t)]


class MemoryCounters(ctypes.Structure):
    _fields_ = [("size", wintypes.DWORD), ("page_faults", wintypes.DWORD)] + [
        (name, ctypes.c_size_t) for name in (
            "peak_working", "working", "peak_paged", "paged", "peak_nonpaged", "nonpaged",
            "commit", "peak_commit", "private")]


class GenericMapping(ctypes.Structure):
    _fields_ = [(name, wintypes.DWORD) for name in ("read", "write", "execute", "all")]


class SidAttributes(ctypes.Structure):
    _fields_ = [("sid", ctypes.c_void_p), ("attributes", wintypes.DWORD)]


class OwnedHandle:
    def __init__(self, api: Win32, value: int, name: str):
        need(value not in (None, 0, INVALID_HANDLE), "CC02_HANDLE_REQUIRED")
        self.api, self.value, self.name = api, int(value), name
        self.closed = False
        try:
            api.budget.hold()
        except BaseException:
            with api.budget._lock:
                api.budget.live_handles += 1
                api.budget.peak_handles = max(api.budget.peak_handles, api.budget.live_handles)
                api.budget.retained.append(self)
            raise HostUnknown("CC02_NEW_HANDLE_OVER_LIMIT")

    def close(self, *, tail: bool = False) -> None:
        if self.closed:
            return
        self.api.budget.charge("CloseHandle:" + self.name, tail=tail)
        if not self.api.CloseHandle(self.value):
            self.api.budget.retained.append(self)
            raise HostUnknown("CC02_HANDLE_CLOSE_UNKNOWN")
        self.closed = True
        self.api.budget.released()

    def __enter__(self):
        return self

    def __exit__(self, kind, value, tb):
        self.close(tail=kind is not None)


class Win32:
    """Typed Win32 operations reused from the verified custody interfaces."""

    def __init__(self, budget: Budget):
        need(os.name == "nt" and ctypes.sizeof(ctypes.c_void_p) == 8, "CC02_WINDOWS_X64")
        self.budget = budget
        kernel = ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll", use_last_error=True)
        advapi = ctypes.WinDLL(r"C:\Windows\System32\advapi32.dll", use_last_error=True)
        userenv = ctypes.WinDLL(r"C:\Windows\System32\userenv.dll", use_last_error=True)
        user32 = ctypes.WinDLL(r"C:\Windows\System32\user32.dll", use_last_error=True)
        ntdll = ctypes.WinDLL(r"C:\Windows\System32\ntdll.dll", use_last_error=True)
        pointer = ctypes.c_void_p
        handle = wintypes.HANDLE
        dword = wintypes.DWORD
        boolean = wintypes.BOOL

        def bind(library, name, result, *arguments):
            function = getattr(library, name)
            function.restype, function.argtypes = result, arguments
            setattr(self, name, function)

        bind(kernel, "CreateFileW", handle, wintypes.LPCWSTR, dword, dword, pointer,
             dword, dword, handle)
        bind(kernel, "CreateDirectoryW", boolean, wintypes.LPCWSTR, pointer)
        bind(kernel, "ReadFile", boolean, handle, pointer, dword, pointer, pointer)
        bind(kernel, "ReadProcessMemory", boolean, handle, pointer, pointer, ctypes.c_size_t, pointer)
        bind(kernel, "WriteProcessMemory", boolean, handle, pointer, pointer, ctypes.c_size_t, pointer)
        bind(kernel, "WriteFile", boolean, handle, pointer, dword, pointer, pointer)
        bind(kernel, "FlushFileBuffers", boolean, handle)
        bind(kernel, "CloseHandle", boolean, handle)
        bind(kernel, "GetFileInformationByHandleEx", boolean, handle, ctypes.c_int, pointer, dword)
        bind(kernel, "GetFinalPathNameByHandleW", dword, handle, wintypes.LPWSTR, dword, dword)
        bind(kernel, "MoveFileExW", boolean, wintypes.LPCWSTR, wintypes.LPCWSTR, dword)
        bind(kernel, "CreatePipe", boolean, pointer, pointer, pointer, dword)
        bind(kernel, "SetHandleInformation", boolean, handle, dword, dword)
        bind(kernel, "CreateNamedPipeW", handle, wintypes.LPCWSTR, dword, dword, dword,
             dword, dword, dword, pointer)
        bind(kernel, "ConnectNamedPipe", boolean, handle, pointer)
        bind(kernel, "PeekNamedPipe", boolean, handle, pointer, dword, pointer, pointer, pointer)
        bind(kernel, "SetNamedPipeHandleState", boolean, handle, pointer, pointer, pointer)
        bind(kernel, "GetNamedPipeServerProcessId", boolean, handle, pointer)
        bind(kernel, "GetNamedPipeClientProcessId", boolean, handle, pointer)
        bind(kernel, "CreateProcessW", boolean, wintypes.LPCWSTR, wintypes.LPWSTR,
             pointer, pointer, boolean, dword, pointer, wintypes.LPCWSTR, pointer, pointer)
        bind(advapi, "CreateProcessAsUserW", boolean, handle, wintypes.LPCWSTR, wintypes.LPWSTR,
             pointer, pointer, boolean, dword, pointer, wintypes.LPCWSTR, pointer, pointer)
        bind(kernel, "InitializeProcThreadAttributeList", boolean, pointer, dword, dword, pointer)
        bind(kernel, "UpdateProcThreadAttribute", boolean, pointer, dword, ctypes.c_size_t,
             pointer, ctypes.c_size_t, pointer, pointer)
        bind(kernel, "DeleteProcThreadAttributeList", None, pointer)
        bind(kernel, "ResumeThread", dword, handle)
        bind(kernel, "GetThreadId", dword, handle)
        bind(ntdll, "NtGetNextThread", ctypes.c_long, handle, handle, dword, dword, dword, pointer)
        bind(ntdll, "NtQueryInformationProcess", ctypes.c_long, handle, ctypes.c_int, pointer, dword, pointer)
        bind(kernel, "WaitForSingleObject", dword, handle, dword)
        bind(kernel, "GetProcessTimes", boolean, handle, pointer, pointer, pointer, pointer)
        bind(kernel, "GetExitCodeProcess", boolean, handle, pointer)
        bind(kernel, "QueryFullProcessImageNameW", boolean, handle, dword, wintypes.LPWSTR, pointer)
        bind(kernel, "IsProcessInJob", boolean, handle, handle, pointer)
        bind(kernel, "TerminateProcess", boolean, handle, dword)
        bind(kernel, "OpenProcess", handle, dword, boolean, dword)
        bind(kernel, "GetCurrentProcess", handle)
        bind(kernel, "GetProcessId", dword, handle)
        bind(kernel, "GetStdHandle", handle, ctypes.c_int)
        bind(kernel, "DuplicateHandle", boolean, handle, handle, handle, pointer,
             dword, boolean, dword)
        bind(kernel, "K32GetProcessMemoryInfo", boolean, handle, pointer, dword)
        bind(kernel, "K32EnumProcessModulesEx", boolean, handle, pointer, dword, pointer, dword)
        bind(kernel, "K32GetModuleFileNameExW", dword, handle, handle, wintypes.LPWSTR, dword)
        bind(advapi, "OpenProcessToken", boolean, handle, dword, pointer)
        bind(advapi, "GetTokenInformation", boolean, handle, ctypes.c_int, pointer, dword, pointer)
        bind(advapi, "SetTokenInformation", boolean, handle, ctypes.c_int, pointer, dword)
        bind(advapi, "ConvertSidToStringSidW", boolean, pointer, pointer)
        bind(advapi, "ConvertStringSecurityDescriptorToSecurityDescriptorW", boolean,
             wintypes.LPCWSTR, dword, pointer, pointer)
        bind(advapi, "GetKernelObjectSecurity", boolean, handle, dword, pointer, dword, pointer)
        bind(advapi, "SetKernelObjectSecurity", boolean, handle, dword, pointer)
        bind(advapi, "GetSecurityDescriptorOwner", boolean, pointer, pointer, pointer)
        bind(advapi, "GetSecurityDescriptorControl", boolean, pointer, pointer, pointer)
        bind(advapi, "GetSecurityDescriptorDacl", boolean, pointer, pointer, pointer, pointer)
        bind(advapi, "GetAclInformation", boolean, pointer, pointer, dword, ctypes.c_int)
        bind(advapi, "GetAce", boolean, pointer, dword, pointer)
        bind(advapi, "DuplicateTokenEx", boolean, handle, dword, pointer, ctypes.c_int,
             ctypes.c_int, pointer)
        bind(advapi, "CreateRestrictedToken", boolean, handle, dword, dword, pointer,
             dword, pointer, dword, pointer, pointer)
        bind(advapi, "ConvertStringSidToSidW", boolean, wintypes.LPCWSTR, pointer)
        bind(advapi, "LookupPrivilegeValueW", boolean, wintypes.LPCWSTR, wintypes.LPCWSTR, pointer)
        bind(advapi, "AccessCheck", boolean, pointer, handle, dword, pointer, pointer,
             pointer, pointer, pointer)
        bind(kernel, "LocalFree", pointer, pointer)
        bind(userenv, "DeriveAppContainerSidFromAppContainerName", ctypes.c_long,
             wintypes.LPCWSTR, pointer)
        bind(userenv, "CreateEnvironmentBlock", boolean, pointer, handle, boolean)
        bind(userenv, "DestroyEnvironmentBlock", boolean, pointer)
        bind(advapi, "FreeSid", pointer, pointer)
        bind(user32, "GetShellWindow", handle)
        bind(user32, "GetWindowThreadProcessId", dword, handle, pointer)

    @staticmethod
    def win(ok: object, operation: str) -> None:
        if not ok:
            raise ctypes.WinError(ctypes.get_last_error(), operation)

    def open(self, path: Path, access: int, *, directory: bool = False,
             share: int = 1, create: bool = False, sddl: str | None = None,
             inherit: bool = False) -> OwnedHandle:
        descriptor = ctypes.c_void_p()
        attributes = None
        if sddl is not None:
            self.budget.charge("decode_create_descriptor_and_release", calls=2)
            self.win(self.ConvertStringSecurityDescriptorToSecurityDescriptorW(
                sddl, 1, ctypes.byref(descriptor), None), "decode create descriptor")
            attributes = SecurityAttributes(ctypes.sizeof(SecurityAttributes), descriptor, inherit)
        try:
            flags = FILE_FLAG_OPEN_REPARSE_POINT | (FILE_FLAG_BACKUP_SEMANTICS if directory else 0)
            if create:
                self.budget.creation("files")
            self.budget.charge("CreateFileW")
            value = self.CreateFileW(str(path), access, share,
                                     ctypes.byref(attributes) if attributes else None,
                                     1 if create else 3, flags, None)
            if value == INVALID_HANDLE:
                raise ctypes.WinError(ctypes.get_last_error(), "open " + path.name)
            return OwnedHandle(self, value, str(path))
        finally:
            if descriptor.value:
                self.LocalFree(descriptor)

    def exists(self, path: Path) -> bool:
        self.budget.charge("Path.exists", read=256)
        return path.exists()

    def is_file(self, path: Path) -> bool:
        self.budget.charge("Path.is_file", read=256)
        return path.is_file()

    def identity(self, handle: OwnedHandle, path: Path, *, directory: bool = False,
                 require_unique_link: bool = True) -> dict:
        serial = ctypes.create_string_buffer(24)
        self.budget.charge("file_identity", read=24)
        self.win(self.GetFileInformationByHandleEx(handle.value, 18, serial, 24), "File ID")
        standard = FileStandardInfo()
        self.budget.charge("file_standard", read=ctypes.sizeof(standard))
        self.win(self.GetFileInformationByHandleEx(handle.value, 1, ctypes.byref(standard),
                                                  ctypes.sizeof(standard)), "file standard")
        tag = ctypes.create_string_buffer(8)
        self.budget.charge("file_attributes", read=8)
        self.win(self.GetFileInformationByHandleEx(handle.value, 9, tag, 8), "file attributes")
        resolved = ctypes.create_unicode_buffer(512)
        self.budget.charge("file_final_path", read=1024)
        count = self.GetFinalPathNameByHandleW(handle.value, resolved, 512, 0)
        need(0 < count < 512 and resolved.value.casefold() == ("\\\\?\\" + str(path)).casefold(),
             "CC02_FINAL_PATH")
        need(not int.from_bytes(tag.raw[:4], "little") & 0x400 and
             bool(standard.directory) is directory and not standard.pending_delete and
             (directory or not require_unique_link or standard.links == 1), "CC02_OBJECT_SHAPE")
        raw = serial.raw
        identity = f"{int.from_bytes(raw[:8], 'little'):016x}" + raw[8:].hex()
        return {"identity": identity, "bytes": int(standard.length), "directory": directory}

    def read(self, handle: OwnedHandle, maximum: int, *, tail: bool = False) -> bytes:
        need(0 < maximum <= 1024 * 1024, "CC02_READ_REQUEST")
        raw = ctypes.create_string_buffer(maximum)
        returned = wintypes.DWORD()
        self.budget.charge("ReadFile", read=maximum, tail=tail)
        ok = self.ReadFile(handle.value, raw, maximum, ctypes.byref(returned), None)
        error = ctypes.get_last_error()
        if not ok and error == ERROR_BROKEN_PIPE:
            return b""
        if not ok:
            raise ctypes.WinError(error, "ReadFile")
        need(returned.value <= maximum, "CC02_READ_RETURN_WIDTH")
        return raw.raw[:returned.value]

    def source_end_identity(self, handle: OwnedHandle, original: dict) -> None:
        serial, standard = ctypes.create_string_buffer(24), FileStandardInfo()
        self.budget.charge("source_end_file_id", read=24)
        self.win(self.GetFileInformationByHandleEx(handle.value, 18, serial, 24), "pinned source end ID")
        self.budget.charge("source_end_file_standard", read=ctypes.sizeof(standard))
        self.win(self.GetFileInformationByHandleEx(handle.value, 1, ctypes.byref(standard), ctypes.sizeof(standard)),
                 "pinned source end size")
        raw = serial.raw
        identity = f"{int.from_bytes(raw[:8], 'little'):016x}" + raw[8:].hex()
        need(identity == original["identity"] and standard.length == original["bytes"] and
             not standard.pending_delete and not standard.directory, "CC02_PINNED_SOURCE_CHANGED")

    def write(self, handle: OwnedHandle, raw: bytes, *, tail: bool = False) -> None:
        need(type(raw) is bytes and 0 < len(raw) <= MAX_RECORD, "CC02_WRITE_REQUEST")
        body = ctypes.create_string_buffer(raw)
        written = wintypes.DWORD()
        self.budget.charge("WriteFile", write=len(raw), tail=tail)
        ok = self.WriteFile(handle.value, body, len(raw), ctypes.byref(written), None)
        if not ok or written.value != len(raw):
            raise HostUnknown("CC02_WRITE_EFFECT_UNKNOWN")

    def pipe_read(self, handle: OwnedHandle, maximum: int) -> bytes:
        """Keep protocol waits within the live work deadline, preserving any prefix."""
        while True:
            available = wintypes.DWORD()
            self.budget.charge("PeekNamedPipe_protocol", read=4)
            ok = self.PeekNamedPipe(handle.value, None, 0, None, ctypes.byref(available), None)
            if not ok:
                if ctypes.get_last_error() == ERROR_BROKEN_PIPE:
                    return b""
                self.win(ok, "bounded protocol pipe")
            if available.value:
                return self.read(handle, min(maximum, available.value))
            time.sleep(min(0.025, remaining_seconds(self.budget)))

    def flush(self, handle: OwnedHandle) -> None:
        self.budget.charge("FlushFileBuffers")
        self.win(self.FlushFileBuffers(handle.value), "FlushFileBuffers")

    def descriptor(self, handle: OwnedHandle) -> dict:
        body = ctypes.create_string_buffer(4096)
        used = wintypes.DWORD()
        self.budget.charge("descriptor_owner_control_sid_and_release", read=len(body), calls=5)
        self.win(self.GetKernelObjectSecurity(handle.value, 7, body, len(body), ctypes.byref(used)),
                 "GetKernelObjectSecurity")
        need(20 <= used.value <= len(body), "CC02_DESCRIPTOR_SIZE")
        owner = ctypes.c_void_p()
        defaulted = wintypes.BOOL()
        control, revision = wintypes.WORD(), wintypes.DWORD()
        self.win(self.GetSecurityDescriptorOwner(body, ctypes.byref(owner), ctypes.byref(defaulted)),
                 "descriptor owner")
        self.win(self.GetSecurityDescriptorControl(body, ctypes.byref(control), ctypes.byref(revision)),
                 "descriptor control")
        return {"raw": body.raw[:used.value], "sha256": digest(body.raw[:used.value]),
                "owner": self.sid_text(owner), "protected": bool(control.value & 0x1000)}

    def sid_text(self, sid) -> str:
        result = ctypes.c_void_p()
        self.win(self.ConvertSidToStringSidW(sid, ctypes.byref(result)), "SID text")
        try:
            return ctypes.wstring_at(result)
        finally:
            self.LocalFree(result)

    def pipe(self, *, child_reads: bool) -> tuple[OwnedHandle, OwnedHandle]:
        read, write = wintypes.HANDLE(), wintypes.HANDLE()
        attributes = SecurityAttributes(ctypes.sizeof(SecurityAttributes), None, True)
        self.budget.charge("CreatePipe")
        self.win(self.CreatePipe(ctypes.byref(read), ctypes.byref(write), ctypes.byref(attributes), 4096),
                 "CreatePipe")
        reader = OwnedHandle(self, read.value, "pipe_read")
        writer = OwnedHandle(self, write.value, "pipe_write")
        try:
            self.budget.charge("pipe_parent_not_inherited")
            parent = writer if child_reads else reader
            self.win(self.SetHandleInformation(parent.value, 1, 0), "parent pipe inheritance")
            return reader, writer
        except BaseException:
            reader.close(tail=True)
            writer.close(tail=True)
            raise

    def fingerprint(self, process: OwnedHandle, *, expected_pid: int | None = None) -> dict:
        born, ended, kernel, user = (ctypes.c_ulonglong() for _ in range(4))
        self.budget.charge("GetProcessTimes", read=32)
        self.win(self.GetProcessTimes(process.value, ctypes.byref(born), ctypes.byref(ended),
                                      ctypes.byref(kernel), ctypes.byref(user)), "process times")
        image = ctypes.create_unicode_buffer(512)
        size = wintypes.DWORD(512)
        self.budget.charge("QueryFullProcessImageNameW", read=1024)
        self.win(self.QueryFullProcessImageNameW(process.value, 0, image, ctypes.byref(size)),
                 "process image")
        in_job = wintypes.BOOL()
        self.budget.charge("IsProcessInJob", read=4)
        self.win(self.IsProcessInJob(process.value, None, ctypes.byref(in_job)), "process Job state")
        result = {"created": born.value, "exited": ended.value, "image": image.value,
                  "in_job": bool(in_job.value)}
        if expected_pid is not None:
            result["pid"] = expected_pid
        return result

    def token(self, process: OwnedHandle) -> dict:
        value = wintypes.HANDLE()
        self.budget.charge("OpenProcessToken_and_user_sid_conversion", calls=3)
        self.win(self.OpenProcessToken(process.value, 8, ctypes.byref(value)), "process token")
        with OwnedHandle(self, value.value, "query_token") as token:
            def info(kind: int, maximum: int):
                raw = ctypes.create_string_buffer(maximum)
                used = wintypes.DWORD()
                self.budget.charge("GetTokenInformation:" + str(kind), read=maximum)
                self.win(self.GetTokenInformation(token.value, kind, raw, maximum, ctypes.byref(used)),
                         "token information")
                need(0 < used.value <= maximum, "CC02_TOKEN_INFORMATION_WIDTH")
                return raw

            owner = info(1, 512)
            owner_sid = self.sid_text(ctypes.c_void_p.from_buffer(owner))
            kind = int.from_bytes(info(8, 4).raw, "little")
            elevated = int.from_bytes(info(20, 4).raw, "little")
            app = int.from_bytes(info(29, 4).raw, "little")
            package = info(31, 64)
            package_pointer = ctypes.c_void_p.from_buffer(package)
            capabilities = info(30, 1024)
            count = int.from_bytes(capabilities.raw[:4], "little")
            if package_pointer.value:
                self.budget.charge("package_sid_conversion_and_release", calls=2)
            return {"user_sid": owner_sid, "type": kind, "elevated": elevated,
                    "appcontainer": bool(app), "package_sid": self.sid_text(package_pointer)
                    if package_pointer.value else None, "capability_count": count}

    def terminal_fingerprint(self, process: OwnedHandle, original: Mapping[str, object]) -> dict:
        """Join terminal times to the retained object and its verified live image."""
        born, ended, kernel, user = (ctypes.c_ulonglong() for _ in range(4))
        self.budget.charge("GetProcessTimes_original_terminal", read=32, tail=True)
        self.win(self.GetProcessTimes(process.value, ctypes.byref(born), ctypes.byref(ended),
                                      ctypes.byref(kernel), ctypes.byref(user)), "original terminal times")
        self.budget.charge("GetProcessId_original_terminal", read=4, tail=True)
        pid = self.GetProcessId(process.value)
        need(pid == original["pid"] and born.value == original["created"] and ended.value >= born.value,
             "CC02_SAME_RETAINED_TERMINAL_PROCESS")
        return {"pid": pid, "created": born.value, "exited": ended.value,
                "image": original["image"], "in_job": original["in_job"],
                "image_and_job_observed": "VERIFIED_LIVE_BEFORE_RESUME", "same_original_handle": True}

    def verify_private_p_threads(self, process: OwnedHandle, main_id: int,
                                 descriptor_sha256: str, observed: list | None = None) -> list:
        """Check the original main thread and bounded native runtime threads."""
        rows = [] if observed is None else observed
        previous = None
        subjects = []
        try:
            with self.ordinary_desktop_primary() as ordinary:
                duplicate = wintypes.HANDLE()
                self.budget.charge("duplicate_ordinary_thread_access_subject")
                self.win(self.DuplicateTokenEx(ordinary.value, 8, None, 1, 2, ctypes.byref(duplicate)),
                         "ordinary thread access subject")
                subjects.append(OwnedHandle(self, duplicate.value, "ordinary_thread_access_subject"))
            primary = wintypes.HANDLE()
            self.budget.charge("open_P_thread_access_subject")
            self.win(self.OpenProcessToken(process.value, 0x0a, ctypes.byref(primary)), "P access subject")
            with OwnedHandle(self, primary.value, "P_access_primary") as token:
                duplicate = wintypes.HANDLE()
                self.budget.charge("duplicate_P_thread_access_subject")
                self.win(self.DuplicateTokenEx(token.value, 8, None, 1, 2, ctypes.byref(duplicate)),
                         "P thread access subject")
                subjects.append(OwnedHandle(self, duplicate.value, "P_package_thread_access_subject"))
            thread_mapping = GenericMapping(0x20048, 0x20033, 0x120000, 0x1fffff)
            main_seen = False
            for index in range(9):
                returned = wintypes.HANDLE()
                self.budget.charge("NtGetNextThread_P", read=ctypes.sizeof(returned))
                status = self.NtGetNextThread(process.value, previous.value if previous else None,
                    0x20800, 0, 0, ctypes.byref(returned))
                if status & 0xffffffff == 0x8000001a:
                    need(not returned.value and 1 <= len(rows) <= 8 and main_seen,
                         "CC02_P_THREAD_COUNT")
                    return rows
                if status != 0:
                    if returned.value:
                        self.budget.retained.append({"thread_handle": returned.value, "status": status})
                    raise HostUnknown("CC02_P_THREAD_ENUMERATION_UNKNOWN")
                current = OwnedHandle(self, returned.value, "P_thread_readonly_observation")
                if previous is not None:
                    previous.close(tail=True)
                previous = current
                self.budget.charge("GetThreadId_P_observation", read=4)
                tid = self.GetThreadId(current.value)
                descriptor = self.descriptor(current)
                masks = [self.allowed_mask(descriptor["raw"], subject, mapping=thread_mapping)
                         for subject in subjects]
                rows.append({"thread_id": tid, "owner": descriptor["owner"],
                    "protected": descriptor["protected"], "descriptor_sha256": descriptor["sha256"],
                    "ordinary_maximum_access": masks[0], "package_maximum_access": masks[1],
                    "original_main": tid == main_id})
                need(index < 8 and all(mask & 0x000d07b0 == 0 for mask in masks),
                     "CC02_P_THREAD_CONTEXT_OR_TOKEN_WRITE_RIGHTS")
                if tid == main_id:
                    need(not main_seen and descriptor["owner"] == OWNER_SID and descriptor["protected"] and
                         descriptor["sha256"] == descriptor_sha256, "CC02_P_ORIGINAL_MAIN_THREAD_DACL")
                    main_seen = True
            raise HostUnknown("CC02_P_THREAD_ENUMERATION_BOUND")
        finally:
            if previous is not None:
                previous.close(tail=True)
            for subject in reversed(subjects):
                subject.close(tail=True)

    def peak(self, process: OwnedHandle) -> dict:
        memory = MemoryCounters()
        memory.size = ctypes.sizeof(memory)
        self.budget.charge("K32GetProcessMemoryInfo", read=ctypes.sizeof(memory), tail=True)
        self.win(self.K32GetProcessMemoryInfo(process.value, ctypes.byref(memory), memory.size),
                 "original process peak memory")
        return {"working_set": int(memory.peak_working), "private_commit": int(memory.peak_commit)}

    def module_paths(self, process: OwnedHandle) -> list[Path]:
        modules = (wintypes.HANDLE * 96)()
        needed = wintypes.DWORD()
        self.budget.charge("K32EnumProcessModulesEx", read=ctypes.sizeof(modules))
        self.win(self.K32EnumProcessModulesEx(process.value, modules, ctypes.sizeof(modules),
            ctypes.byref(needed), 3), "actual mapped module inventory")
        need(0 < needed.value <= ctypes.sizeof(modules) and needed.value % 8 == 0,
             "CC02_MAPPED_MODULE_BOUND")
        paths = []
        for value in modules[:needed.value // 8]:
            text = ctypes.create_unicode_buffer(512)
            self.budget.charge("K32GetModuleFileNameExW", read=1024)
            count = self.K32GetModuleFileNameExW(process.value, value, text, len(text))
            need(0 < count < len(text) and Path(text.value).is_absolute(), "CC02_MAPPED_MODULE_PATH")
            paths.append(Path(text.value))
        return sorted(set(paths))

    def wait(self, process: OwnedHandle, maximum_ms: int, *, tail: bool = False) -> bool:
        self.budget.charge("WaitForSingleObject", tail=tail)
        answer = self.WaitForSingleObject(process.value, maximum_ms)
        need(answer in (0, WAIT_TIMEOUT), "CC02_PROCESS_WAIT_FAILED")
        return answer == 0

    def exit_code(self, process: OwnedHandle) -> int:
        code = wintypes.DWORD()
        self.budget.charge("GetExitCodeProcess", read=4, tail=True)
        self.win(self.GetExitCodeProcess(process.value, ctypes.byref(code)), "process exit code")
        return int(code.value)

    def inherited(self, handle: OwnedHandle) -> None:
        self.budget.charge("set_exact_inherited_handle")
        self.win(self.SetHandleInformation(handle.value, 1, 1), "handle inheritance")

    def linked_ordinary_token(self) -> OwnedHandle:
        primary = wintypes.HANDLE()
        self.budget.charge("open_source_primary_token", calls=2)
        self.win(self.OpenProcessToken(self.GetCurrentProcess(), 8, ctypes.byref(primary)), "source token")
        with OwnedHandle(self, primary.value, "source_primary_token") as source:
            raw = ctypes.create_string_buffer(ctypes.sizeof(ctypes.c_void_p))
            used = wintypes.DWORD()
            self.budget.charge("linked_ordinary_token", read=len(raw))
            self.win(self.GetTokenInformation(source.value, 19, raw, len(raw), ctypes.byref(used)),
                     "actual linked ordinary token")
            linked_value = ctypes.c_void_p.from_buffer(raw).value
            with OwnedHandle(self, linked_value, "linked_ordinary_primary") as linked:
                duplicate = wintypes.HANDLE()
                self.budget.charge("duplicate_ordinary_identification_token")
                self.win(self.DuplicateTokenEx(linked.value, 8, None, 1, 2, ctypes.byref(duplicate)),
                         "ordinary identification token")
                return OwnedHandle(self, duplicate.value, "ordinary_access_check_token")

    def ordinary_desktop_primary(self) -> OwnedHandle:
        """Bind the real owner's existing ordinary desktop token; read no credentials."""
        self.budget.charge("GetShellWindow")
        window = self.GetShellWindow()
        need(window, "CC02_EXISTING_DESKTOP_REQUIRED")
        pid = wintypes.DWORD()
        self.budget.charge("GetWindowThreadProcessId", read=4)
        need(self.GetWindowThreadProcessId(window, ctypes.byref(pid)) and pid.value,
             "CC02_DESKTOP_PROCESS_REQUIRED")
        self.budget.charge("open_actual_ordinary_desktop")
        with OwnedHandle(self, self.OpenProcess(0x1000, False, pid.value), "ordinary_desktop") as process:
            facts = self.fingerprint(process, expected_pid=pid.value)
            token = self.token(process)
            self.ordinary_primary_origin = {"process": facts, "token": token,
                "source": "GetShellWindow/GetWindowThreadProcessId; actual process handle"}
            need(not facts["exited"] and not facts["in_job"] and
                 Path(facts["image"]) == Path(r"C:\Windows\explorer.exe") and
                 token == {"user_sid": OWNER_SID, "type": 1, "elevated": 0,
                           "appcontainer": False, "package_sid": None, "capability_count": 0},
                 "CC02_ACTUAL_ORDINARY_DESKTOP_TOKEN")
            source_token = wintypes.HANDLE()
            self.budget.charge("open_ordinary_desktop_duplicate_token")
            self.win(self.OpenProcessToken(process.value, 0x0a, ctypes.byref(source_token)),
                     "ordinary desktop primary source")
            with OwnedHandle(self, source_token.value, "ordinary_primary_source") as source:
                duplicate = wintypes.HANDLE()
                self.budget.charge("DuplicateTokenEx_ordinary_creation_primary")
                self.win(self.DuplicateTokenEx(source.value, 0x0b, None, 2, 1, ctypes.byref(duplicate)),
                         "ordinary desktop primary duplication")
                linked = OwnedHandle(self, duplicate.value, "ordinary_creation_primary")
        try:
            self.linked_primary_evidence = {}
            for kind, expected in ((8, 1), (20, 0)):
                value = wintypes.DWORD()
                used = wintypes.DWORD()
                self.budget.charge("verify_linked_primary_type_or_elevation", read=4)
                self.win(self.GetTokenInformation(linked.value, kind, ctypes.byref(value), 4,
                                                  ctypes.byref(used)), "linked primary facts")
                self.linked_primary_evidence[str(kind)] = int(value.value)
                need(value.value == expected, "CC02_LINKED_ORDINARY_PRIMARY_REQUIRED")
            return linked
        except BaseException:
            linked.close(tail=True)
            raise

    def caller_lua_primary(self) -> OwnedHandle:
        """Create an elevation-zero restricted version of the actual caller token."""
        source_value = wintypes.HANDLE()
        self.budget.charge("open_own_restriction_source", calls=2)
        self.win(self.OpenProcessToken(self.GetCurrentProcess(), 0x0a, ctypes.byref(source_value)),
                 "own restriction source")
        admin_sid = ctypes.c_void_p()
        restricted = None
        try:
            with OwnedHandle(self, source_value.value, "own_restriction_source") as source:
                self.budget.charge("parse_disabled_admin_sid_and_release", calls=2)
                self.win(self.ConvertStringSidToSidW("S-1-5-32-544", ctypes.byref(admin_sid)),
                         "disabled administrator SID")
                disabled = SidAttributes(admin_sid, 0)
                value = wintypes.HANDLE()
                self.budget.charge("CreateRestrictedToken_disable_max_and_LUA")
                self.win(self.CreateRestrictedToken(source.value, 5, 1, ctypes.byref(disabled),
                    0, None, 0, None, ctypes.byref(value)), "own LUA restricted primary")
                with OwnedHandle(self, value.value, "own_LUA_filter_result") as filtered:
                    primary = wintypes.HANDLE()
                    self.budget.charge("duplicate_LUA_creation_and_default_access")
                    self.win(self.DuplicateTokenEx(filtered.value, 0xf01ff, None, 2, 1,
                        ctypes.byref(primary)), "owned LUA creation primary access")
                    restricted = OwnedHandle(self, primary.value, "own_LUA_creation_primary")

            def info(kind, maximum):
                raw = ctypes.create_string_buffer(maximum)
                used = wintypes.DWORD()
                self.budget.charge("verify_LUA_token_class_" + str(kind), read=maximum)
                self.win(self.GetTokenInformation(restricted.value, kind, raw, maximum, ctypes.byref(used)),
                         "LUA token class")
                need(0 < used.value <= maximum, "CC02_LUA_INFORMATION_WIDTH")
                return raw, used.value

            for kind, expected in ((8, 1), (20, 0), (21, 1), (29, 0)):
                raw, _ = info(kind, 4)
                need(int.from_bytes(raw.raw, "little") == expected, "CC02_LUA_PRIMARY_REQUIRED")
            user, _ = info(1, 512)
            self.budget.charge("verify_LUA_user_sid_and_release", calls=2)
            need(self.sid_text(ctypes.c_void_p.from_buffer(user)) == OWNER_SID, "CC02_LUA_OWNER")
            groups, used = info(2, 4096)
            count = int.from_bytes(groups.raw[:4], "little")
            need(count <= 128 and 8 + count * ctypes.sizeof(SidAttributes) <= used,
                 "CC02_LUA_GROUPS_BOUND")
            administrators = None
            for index in range(count):
                group = SidAttributes.from_buffer(groups, 8 + index * ctypes.sizeof(SidAttributes))
                self.budget.charge("LUA_group_sid_and_release", calls=2)
                if self.sid_text(group.sid) == "S-1-5-32-544":
                    administrators = int(group.attributes)
            need(administrators is not None and administrators & 16 and not administrators & 4,
                 "CC02_LUA_ADMINISTRATORS_DENY_ONLY")
            privileges, used = info(3, 256)
            luid = ctypes.c_ulonglong()
            self.budget.charge("LookupPrivilegeValueW_change_notify", read=8)
            self.win(self.LookupPrivilegeValueW(None, "SeChangeNotifyPrivilege", ctypes.byref(luid)),
                     "change-notify privilege identifier")
            need(used >= 16 and int.from_bytes(privileges.raw[:4], "little") == 1 and
                 int.from_bytes(privileges.raw[4:12], "little") == luid.value and
                 int.from_bytes(privileges.raw[12:16], "little") & 2,
                 "CC02_LUA_PRIVILEGE_EXCLUSION")
            integrity, _ = info(25, 256)
            self.budget.charge("LUA_integrity_sid_and_release", calls=2)
            integrity_sid = self.sid_text(ctypes.c_void_p.from_buffer(integrity))
            logon, used = info(28, 1024)
            need(int.from_bytes(logon.raw[:4], "little") == 1 and used >= 24,
                 "CC02_LUA_LOGON_SID_BOUND")
            self.budget.charge("LUA_logon_sid_and_release", calls=2)
            logon_sid = self.sid_text(SidAttributes.from_buffer(logon, 8).sid)
            default_descriptor = ctypes.c_void_p()
            try:
                # The measured ordinary runtime default is qualified together
                # with the actual post-load thread access decisions below.
                text = f"D:(A;;GA;;;{OWNER_SID})(A;;GA;;;SY)(A;;GRGX;;;{logon_sid})"
                self.budget.charge("parse_LUA_runtime_default_and_release", calls=2)
                self.win(self.ConvertStringSecurityDescriptorToSecurityDescriptorW(
                    text, 1, ctypes.byref(default_descriptor), None), "LUA runtime object default")
                present, defaulted, acl = wintypes.BOOL(), wintypes.BOOL(), ctypes.c_void_p()
                self.budget.charge("get_LUA_runtime_default_ACL")
                self.win(self.GetSecurityDescriptorDacl(default_descriptor, ctypes.byref(present),
                    ctypes.byref(acl), ctypes.byref(defaulted)), "LUA runtime default ACL")
                need(present.value and acl.value, "CC02_LUA_RUNTIME_DEFAULT_REQUIRED")
                length = int.from_bytes(ctypes.string_at(acl.value + 2, 2), "little")
                need(8 <= length <= 256, "CC02_LUA_RUNTIME_DEFAULT_BOUND")
                expected_default = ctypes.string_at(acl.value, length)
                value = ctypes.c_void_p(acl.value)
                self.budget.charge("set_new_LUA_token_runtime_default")
                self.win(self.SetTokenInformation(restricted.value, 6, ctypes.byref(value),
                    ctypes.sizeof(value)), "new LUA token object default")
                readback, _ = info(6, 1024)
                returned_acl = ctypes.c_void_p.from_buffer(readback).value
                need(returned_acl and int.from_bytes(ctypes.string_at(returned_acl + 2, 2), "little") == length
                     and ctypes.string_at(returned_acl, length) == expected_default,
                     "CC02_LUA_RUNTIME_DEFAULT_READBACK")
            finally:
                if default_descriptor.value:
                    self.LocalFree(default_descriptor)
            self.creator_restriction_evidence = {"source": "actual caller primary/CreateRestrictedToken",
                "flags": 5, "type": 1, "elevation": 0, "has_restrictions": True,
                "owned_token_access": 0xf01ff,
                "administrators_attributes": administrators, "privileges": ["SeChangeNotifyPrivilege"],
                "integrity_sid": integrity_sid, "logon_sid": logon_sid,
                "runtime_default_dacl_sha256": digest(expected_default),
                "process_and_main_thread_private_SD": True,
                "existing_token_modified": False, "credentials_read": 0}
            return restricted
        except BaseException:
            if restricted is not None:
                restricted.close(tail=True)
            raise
        finally:
            if admin_sid.value:
                self.LocalFree(admin_sid)

    def allowed_mask(self, raw_descriptor: bytes, token: OwnedHandle, *,
                     mapping: GenericMapping | None = None) -> int:
        raw = ctypes.create_string_buffer(raw_descriptor)
        mapping = mapping or GenericMapping(0x120089, 0x120116, 0x1200a0, 0x1f01ff)
        privileges = ctypes.create_string_buffer(1024)
        size = wintypes.DWORD(len(privileges))
        granted = wintypes.DWORD()
        status = wintypes.BOOL()
        self.budget.charge("AccessCheck_maximum", read=len(privileges))
        self.win(self.AccessCheck(raw, token.value, 0x02000000, ctypes.byref(mapping), privileges,
                                 ctypes.byref(size), ctypes.byref(granted), ctypes.byref(status)),
                 "actual ordinary maximum access")
        return int(granted.value) if status.value else 0

    def create_directory(self, path: Path, sddl: str) -> None:
        descriptor = ctypes.c_void_p()
        self.budget.charge("decode_directory_descriptor_and_release", calls=2)
        self.win(self.ConvertStringSecurityDescriptorToSecurityDescriptorW(
            sddl, 1, ctypes.byref(descriptor), None), "directory descriptor")
        try:
            attributes = SecurityAttributes(ctypes.sizeof(SecurityAttributes), descriptor, False)
            self.budget.creation("directories")
            self.budget.charge("CreateDirectoryW")
            self.win(self.CreateDirectoryW(str(path), ctypes.byref(attributes)), "exclusive directory")
        finally:
            self.LocalFree(descriptor)

    def sync_directory(self, path: Path) -> None:
        with self.open(path, 0x40020080, directory=True, share=3) as directory:
            self.identity(directory, path, directory=True)
            self.flush(directory)

    def file_bytes(self, path: Path, maximum: int, *, expected_id: str | None = None) -> tuple[dict, bytes]:
        with self.open(path, 0x80020080, share=1) as handle:
            facts = self.identity(handle, path)
            need(0 <= facts["bytes"] <= maximum and
                 (expected_id is None or facts["identity"] == expected_id), "CC02_FILE_READ_SCOPE")
            pieces = []
            remaining = facts["bytes"]
            while remaining:
                requested = min(65536, remaining)
                part = self.read(handle, requested)
                need(len(part) == requested, "CC02_FILE_SHORT_READ")
                pieces.append(part)
                remaining -= len(part)
            need(self.read(handle, 1) == b"" and self.identity(handle, path) == facts,
                 "CC02_FILE_CHANGED_DURING_READ")
        return facts, b"".join(pieces)

    def persist(self, path: Path, raw: bytes, sddl: str) -> dict:
        with self.open(path, 0xc0020080, create=True, sddl=sddl, share=1) as handle:
            before = self.identity(handle, path)
            need(before["bytes"] == 0, "CC02_NEW_RECORD_NOT_EMPTY")
            if raw:
                self.write(handle, raw)
            self.flush(handle)
        self.sync_directory(path.parent)
        after, readback = self.file_bytes(path, len(raw), expected_id=before["identity"])
        need(readback == raw and after["bytes"] == len(raw), "CC02_RECORD_READBACK")
        return {"identity": after["identity"], "raw": raw,
                "confirmed_ns": moment_ns(), "exclusive": True, "synced": True}

    def standard_environment(self):
        """Reuse the twelve-name, non-inherited Windows environment qualification."""
        names = ("ALLUSERSPROFILE", "APPDATA", "HOMEDRIVE", "HOMEPATH", "LOCALAPPDATA",
                 "ProgramData", "SystemDrive", "SystemRoot", "TEMP", "TMP", "USERPROFILE", "WINDIR")
        allowed = {name.casefold(): name for name in names}
        token = wintypes.HANDLE()
        self.budget.charge("open_standard_environment_source_token", calls=2)
        self.win(self.OpenProcessToken(self.GetCurrentProcess(), 10, ctypes.byref(token)), "environment owner token")
        environment = ctypes.c_void_p()
        selected = {}
        with OwnedHandle(self, token.value, "environment_source_token") as owner:
            elevation, used_elevation = wintypes.DWORD(), wintypes.DWORD()
            self.budget.charge("environment_source_elevation", read=4)
            self.win(self.GetTokenInformation(owner.value, 20, ctypes.byref(elevation), 4,
                                              ctypes.byref(used_elevation)), "source elevation")
            need(elevation.value in (0, 1), "CC02_CREATION_SOURCE_ELEVATION")
            self.creator_elevation = int(elevation.value)
            self.budget.charge("CreateEnvironmentBlock_no_inheritance", read=65534)
            self.win(self.CreateEnvironmentBlock(ctypes.byref(environment), owner.value, False),
                     "standard Windows environment")
            try:
                used = 0
                while used < 32767:
                    row = ctypes.wstring_at(environment.value + 2 * used)
                    used += len(row.encode("utf-16-le", "surrogatepass")) // 2 + 1
                    need(used <= 32767, "CC02_STANDARD_ENVIRONMENT_BOUND")
                    if not row:
                        break
                    key, separator, value = row.partition("=")
                    match = allowed.get(key.casefold())
                    if match is not None and separator:
                        need(match not in selected and value and "\0" not in value,
                             "CC02_STANDARD_ENVIRONMENT_VALUE")
                        if match.upper() in ("HOMEDRIVE", "SYSTEMDRIVE"):
                            need(re.fullmatch("[A-Za-z]:", value) is not None, "CC02_ENVIRONMENT_DRIVE")
                        elif match.upper() == "HOMEPATH":
                            need(value.startswith("\\") and not value.startswith("\\\\") and
                                 not Path(value).drive, "CC02_ENVIRONMENT_HOME_SUFFIX")
                        else:
                            need(Path(value).is_absolute() and len(Path(value).drive) == 2 and
                                 not value.startswith("\\\\"), "CC02_ENVIRONMENT_LOCAL_PATH")
                        selected[match] = value
                need(not row and set(selected) == set(names), "CC02_STANDARD_ENVIRONMENT_NAMES")
            finally:
                self.budget.charge("DestroyEnvironmentBlock")
                self.win(self.DestroyEnvironmentBlock(environment), "release standard environment")
        text = "\0".join(key + "=" + selected[key] for key in sorted(selected, key=str.upper)) + "\0\0"
        need(len(text.encode("utf-16-le")) // 2 + 1 <= 32767, "CC02_CHILD_ENVIRONMENT_BOUND")
        self.environment_evidence = {"source": "CreateEnvironmentBlock on actual owner; bInherit=False",
            "names": sorted(selected, key=str.upper), "values_recorded": 0,
            "terminated_utf16_units": len(text.encode("utf-16-le")) // 2 + 1}
        return ctypes.create_unicode_buffer(text)

    def configure_owned_loader(self, process: OwnedHandle, pid: int) -> None:
        """Apply the measured serial-loader setting before this owned P resumes.

        The offsets and type sizes come from matching Microsoft public symbols
        for the exact pinned ntdll image. A different OS/image or parameter
        shape stops before the single four-byte configuration write.
        """
        need(sys.getwindowsversion().build == 26300 and ctypes.sizeof(ProcessBasicInfo) == 48,
             "CC02_LOADER_NATIVE_BUILD_ABI")
        original = self.fingerprint(process, expected_pid=pid)
        token = self.token(process)
        need(not original["exited"] and Path(original["image"]) == INTERPRETER and
             token == {"user_sid": OWNER_SID, "type": 1, "elevated": 0,
                       "appcontainer": True, "package_sid": PACKAGE_SID, "capability_count": 0},
             "CC02_LOADER_OWNED_SUSPENDED_IDENTITY")
        pin, source = hash_and_pin(self, NTDLL, NTDLL_SHA, require_unique_link=False)
        with pin:
            need(source["bytes"] == 2575008, "CC02_LOADER_NTDLL_SIZE")
            descriptor = self.descriptor(pin)
            need(descriptor["owner"] in ("S-1-5-18", "S-1-5-32-544", TRUSTED_INSTALLER_SID),
                 "CC02_LOADER_NTDLL_OWNER")
            with self.ordinary_desktop_primary() as ordinary:
                value = wintypes.HANDLE()
                self.budget.charge("duplicate_loader_source_access_subject")
                self.win(self.DuplicateTokenEx(ordinary.value, 8, None, 1, 2, ctypes.byref(value)),
                         "loader source access subject")
                with OwnedHandle(self, value.value, "loader_source_access_subject") as subject:
                    granted = self.allowed_mask(descriptor["raw"], subject)
            need(granted & 0x000d0116 == 0, "CC02_LOADER_NTDLL_ORDINARY_WRITE")
            basic = ProcessBasicInfo()
            used = wintypes.DWORD()
            self.budget.charge("NtQueryInformationProcess_owned_loader", read=ctypes.sizeof(basic))
            status = self.NtQueryInformationProcess(process.value, 0, ctypes.byref(basic),
                ctypes.sizeof(basic), ctypes.byref(used))
            need(status == 0 and basic.pid == pid and basic.peb, "CC02_LOADER_ORIGINAL_PROCESS_BASIC")

            def memory(address: int, count: int) -> bytes:
                need(0x10000 <= address < (1 << 47) and 0 < count <= 64, "CC02_LOADER_PARAMETER_READ_BOUND")
                body = ctypes.create_string_buffer(count)
                returned = ctypes.c_size_t()
                self.budget.charge("ReadProcessMemory_owned_loader", read=count)
                self.win(self.ReadProcessMemory(process.value, address, body, count,
                    ctypes.byref(returned)), "owned loader parameter read")
                need(returned.value == count, "CC02_LOADER_PARAMETER_EXACT_READ")
                return body.raw

            parameters = int.from_bytes(memory(basic.peb + 32, 8), "little")
            header = memory(parameters, 12)
            maximum, length, flags = (int.from_bytes(header[i:i + 4], "little") for i in (0, 4, 8))
            need(1104 <= length <= maximum <= 262144 and flags & 1, "CC02_LOADER_PARAMETER_HEADER_ABI")
            address = parameters + 1036
            need(memory(address, 4) == b"\0\0\0\0", "CC02_LOADER_PARAMETER_INITIAL")
            selected, written = wintypes.DWORD(1), ctypes.c_size_t()
            self.budget.charge("WriteProcessMemory_owned_loader_once", write=4)
            ok = self.WriteProcessMemory(process.value, address, ctypes.byref(selected), 4,
                                         ctypes.byref(written))
            if not ok or written.value != 4:
                raise HostUnknown("CC02_LOADER_PARAMETER_WRITE_UNKNOWN")
            need(memory(address, 4) == b"\1\0\0\0" and memory(parameters, 12) == header and
                 int.from_bytes(memory(basic.peb + 32, 8), "little") == parameters,
                 "CC02_LOADER_PARAMETER_READBACK")
            self.loader_configuration = {"pid": pid, "created_filetime": str(original["created"]),
                "native_os_build": 26300, "ntdll": source, "source_owner": descriptor["owner"],
                "source_ordinary_maximum_access": granted, "matching_pdb_guid": "44294cbd-55e8-cd67-b3d5-6b689f03152d",
                "pdb_age": 1, "parameter_offset": 1036, "before": 0, "after": 1,
                "write_calls": 1, "write_bytes": 4, "same_parameter_pointer_and_header": True,
                "before_first_resume": True}

    def create_process(self, image: Path, arguments: tuple[str, ...], inherited: list[OwnedHandle],
                       stdin: OwnedHandle, stdout: OwnedHandle, stderr: OwnedHandle,
                       *, appcontainer: bool) -> tuple[OwnedHandle, OwnedHandle, int]:
        need(all(not item.closed for item in inherited) and len({h.value for h in inherited}) == len(inherited),
             "CC02_EXACT_INHERITED_HANDLES")
        command = subprocess.list2cmdline((str(image),) + arguments)
        need(len(command.encode("utf-16-le")) // 2 + 1 <= 32767, "CC02_COMMAND_WIDTH")
        block = self.standard_environment()
        count = 2 if appcontainer else 1
        size = ctypes.c_size_t()
        self.budget.charge("attribute_list_size", read=ctypes.sizeof(size))
        sized = self.InitializeProcThreadAttributeList(None, count, 0, ctypes.byref(size))
        need(not sized and ctypes.get_last_error() == 122 and 0 < size.value <= 65536,
             "CC02_ATTRIBUTE_LIST_SIZE")
        attributes = ctypes.create_string_buffer(size.value)
        handles = (wintypes.HANDLE * len(inherited))(*(h.value for h in inherited))
        package = ctypes.c_void_p()
        descriptor = ctypes.c_void_p()
        initialized = False
        info = ProcessInfo()
        created = False
        ordinary = None
        try:
            self.budget.charge("initialize_attributes")
            self.win(self.InitializeProcThreadAttributeList(attributes, count, 0, ctypes.byref(size)),
                     "initialize attributes")
            initialized = True
            self.budget.charge("explicit_handle_allowlist")
            self.win(self.UpdateProcThreadAttribute(attributes, 0, 0x20002, handles,
                                                    ctypes.sizeof(handles), None, None), "inherit allowlist")
            if appcontainer:
                self.budget.charge("derive_retained_appcontainer_and_release", calls=4)
                status = self.DeriveAppContainerSidFromAppContainerName(PACKAGE_NAME, ctypes.byref(package))
                need(status == 0 and package.value and self.sid_text(package) == PACKAGE_SID,
                     "CC02_RETAINED_PACKAGE_ID")
                capabilities = SecurityCapabilities(package, None, 0, 0)
                self.budget.charge("restricted_security_capabilities")
                self.win(self.UpdateProcThreadAttribute(attributes, 0, 0x20009, ctypes.byref(capabilities),
                    ctypes.sizeof(capabilities), None, None), "restricted capabilities")
            # Process rights use PROCESS_ALL_ACCESS, whose mask differs from
            # FILE_ALL_ACCESS used by the separate file/directory descriptors.
            owner = OWNER_SID if appcontainer or not self.creator_elevation else "BA"
            process_sddl = (f"O:{owner}G:{owner}D:P(A;;0x001fffff;;;SY)"
                            "(A;;0x001fffff;;;BA)(A;;RC;;;OW)")
            self.budget.charge("decode_process_descriptor_and_release", calls=2)
            self.win(self.ConvertStringSecurityDescriptorToSecurityDescriptorW(
                process_sddl, 1, ctypes.byref(descriptor), None), "process descriptor")
            security = SecurityAttributes(ctypes.sizeof(SecurityAttributes), descriptor, False)
            startup = StartupInfoEx()
            startup.base.size = ctypes.sizeof(startup)
            startup.base.flags = 0x100
            startup.base.stdin, startup.base.stdout, startup.base.stderr = stdin.value, stdout.value, stderr.value
            startup.attributes = ctypes.cast(attributes, ctypes.c_void_p)
            if appcontainer and self.creator_elevation:
                ordinary = self.caller_lua_primary()
            self.budget.charge("CreateProcessAsUserW_suspended" if ordinary is not None else "CreateProcessW_suspended")
            self.budget.start()
            creation_arguments = (str(image), ctypes.create_unicode_buffer(command), ctypes.byref(security),
                ctypes.byref(security), True, CREATE_SUSPENDED | CREATE_UNICODE_ENVIRONMENT |
                EXTENDED_STARTUPINFO_PRESENT | CREATE_NO_WINDOW, block, str(image.parent),
                ctypes.byref(startup), ctypes.byref(info))
            created = bool(self.CreateProcessAsUserW(ordinary.value, *creation_arguments) if ordinary is not None
                           else self.CreateProcessW(*creation_arguments))
            error = ctypes.get_last_error()
            if not created:
                if info.process or info.thread:
                    self.budget.retained.append(info)
                    raise HostUnknown("CC02_PARTIAL_CREATION_REFERENCE")
                raise ctypes.WinError(error, "CreateProcessW suspended")
            need(info.process and info.thread and info.pid, "CC02_CREATED_REFERENCES")
            process = OwnedHandle(self, info.process, "original_process")
            thread = None
            try:
                thread = OwnedHandle(self, info.thread, "original_thread")
                if appcontainer:
                    self.configure_owned_loader(process, int(info.pid))
                return process, thread, int(info.pid)
            except BaseException:
                if not self.wait(process, 0, tail=True):
                    self.budget.charge("terminate_owned_creation_before_resume", tail=True)
                    self.win(self.TerminateProcess(process.value, 254), "owned pre-resume stop")
                    if not self.wait(process, 5000, tail=True):
                        self.budget.retained.extend((process, thread))
                        raise HostUnknown("CC02_OWNED_CREATION_STOP_UNKNOWN")
                if thread is not None:
                    thread.close(tail=True)
                process.close(tail=True)
                raise
        finally:
            if ordinary is not None:
                ordinary.close(tail=not created)
            if initialized:
                self.budget.charge("delete_attributes", tail=not created)
                self.DeleteProcThreadAttributeList(attributes)
            if package.value:
                self.FreeSid(package)
            if descriptor.value:
                self.LocalFree(descriptor)


class PipeCapture:
    """One bounded original stream, with EOF independent of process exit."""

    def __init__(self, api: Win32, handle: OwnedHandle, maximum: int):
        self.api, self.handle, self.maximum = api, handle, maximum
        self.raw = bytearray()
        self.eof = False
        self.issue: str | None = None
        self.done = threading.Event()
        self.thread = threading.Thread(target=self._drain, daemon=True)

    def start(self) -> None:
        self.thread.start()

    def _drain(self) -> None:
        requested = 0
        available = 0
        try:
            while requested < self.maximum + 1:
                count = min(available if available else 1, 512, self.maximum + 1 - requested)
                requested += count
                body = self.api.read(self.handle, count, tail=True)
                if not body:
                    self.eof = True
                    return
                self.raw.extend(body)
                if len(self.raw) > self.maximum:
                    self.issue = "CC02_STREAM_CAPACITY"
                    return
                time.sleep(0.01)
                pending = wintypes.DWORD()
                self.api.budget.charge("PeekNamedPipe_original_stream", read=4, tail=True)
                ok = self.api.PeekNamedPipe(self.handle.value, None, 0, None, ctypes.byref(pending), None)
                if not ok and ctypes.get_last_error() == ERROR_BROKEN_PIPE:
                    self.eof = True
                    return
                self.api.win(ok, "peek original stream")
                available = pending.value
            self.issue = "CC02_STREAM_EOF_UNCONFIRMED"
        except BaseException as error:
            self.issue = type(error).__name__
        finally:
            self.done.set()

    def confirmed(self, timeout: float) -> bytes:
        if not self.done.wait(timeout) or not self.eof or self.issue is not None:
            raise HostUnknown("CC02_ORIGINAL_STREAM_OR_EOF_UNKNOWN")
        return bytes(self.raw)


@dataclass(frozen=True)
class QualifiedSources:
    """A trusted caller supplies these after protecting and pinning the sources."""

    host_path: Path
    host_sha256: str
    supervisor_path: Path
    driver_path: Path
    interpreter_path: Path
    interpreter_identity: str
    archive_identity: str
    authority_pid: int
    authority_created: int
    authority_image: str
    authority_message_sha256: str
    clock_domain: str
    contract_sha256: str
    audit_directory: Path | None = None


def source_binding_bytes(sources: QualifiedSources) -> bytes:
    return canonical([DRIVER_SHA, SUPERVISOR_SHA, sources.host_sha256,
        sources.interpreter_identity, OWNER_SID, sources.authority_pid,
        str(sources.authority_created)])


def metadata_capacity_bound(source_bindings: bytes, maximum_clock_ns: int) -> dict:
    """Bound the unchanged frozen S wire shapes before issuing a Grant.

    PID uses UINT32_MAX, FILETIME uses UINT64_MAX, IDs/hashes keep their exact
    protocol widths, and each QPC field uses the largest admitted clock width.
    The constants are tied to the frozen supervisor digest and both 7-byte cases.
    """
    need(type(source_bindings) is bytes and len(source_bindings) <= 384 and
         type(maximum_clock_ns) is int and 0 <= maximum_clock_ns <= 0xffffffffffffffff,
         "CC02_METADATA_BOUND_INPUT")
    width = len(str(maximum_clock_ns))
    records = {"source_bindings": len(source_bindings), "grant": 626 + 2 * width,
        "manifest": 377 + width, "commit": 258, "launch_approval": 160 + 2 * width,
        "launch_handoff": 381, "launch_ack": 289, "bootstrap": 841,
        "read_ack_wire": 507, "allow_parse": 251}
    return {"supervisor_sha256": SUPERVISOR_SHA, "clock_decimal_width": width,
            "pid_decimal_width": 10, "filetime_decimal_width": 20,
            "records": records, "bytes": sum(records.values()), "cap": 4096}


class AuthorityChannel:
    """An authenticated live management process supplies real Grant and L events."""

    def __init__(self, api: Win32, handle: OwnedHandle, sources: QualifiedSources):
        self.api, self.handle, self.sources = api, handle, sources
        peer = wintypes.DWORD()
        api.budget.charge("GetNamedPipeServerProcessId", read=4)
        api.win(api.GetNamedPipeServerProcessId(handle.value, ctypes.byref(peer)), "authority peer")
        need(peer.value == sources.authority_pid, "CC02_AUTHORITY_PEER_PID")
        api.budget.charge("open_authority_query")
        raw = api.OpenProcess(0x1000, False, peer.value)
        with OwnedHandle(api, raw, "authority_query") as process:
            fingerprint = api.fingerprint(process, expected_pid=peer.value)
            token = api.token(process)
        need(fingerprint["created"] == sources.authority_created and not fingerprint["exited"] and
             not fingerprint["in_job"] and Path(fingerprint["image"]) == Path(sources.authority_image) and
             token["user_sid"] == OWNER_SID and token["type"] == 1 and token["elevated"] == 1 and
             not token["appcontainer"], "CC02_AUTHORITY_ACTUAL_IDENTITY")
        self.sequence = 0

    def request(self, action: str, value: dict, maximum: int = MAX_RECORD) -> dict:
        self.sequence += 1
        request = {"sequence": self.sequence, "action": action, "value": value}
        self.api.write(self.handle, wire(request))
        header = self.api.pipe_read(self.handle, 4)
        need(len(header) == 4, "CC02_AUTHORITY_FRAME_HEADER")
        size = int.from_bytes(header, "little")
        need(0 < size <= maximum, "CC02_AUTHORITY_FRAME_BOUND")
        raw = self.api.pipe_read(self.handle, size)
        need(len(raw) == size, "CC02_AUTHORITY_SHORT_FRAME")
        answer = json.loads(raw)
        need(canonical(answer) == raw and answer.get("sequence") == self.sequence and
             answer.get("action") == action and answer.get("status") == "CONFIRMED",
             "CC02_AUTHORITY_DECISION")
        return answer["value"]


class ChildChannelOwner:
    def __init__(self, host: WindowsApprovedHost, target):
        self.host, self.api, self.target = host, host.api, target
        self.owned: list[OwnedHandle] = []
        try:
            self.policy = self.add(self.api.open(host.records["published_path"], 0x80020080, share=1))
            details = self.api.identity(self.policy, host.records["published_path"])
            need(details["identity"] == target.file_identity and details["bytes"] == 7,
                 "CC02_CHILD_POLICY_OBJECT")
            self.api.inherited(self.policy)
            self.control_read, self.control_write = self.make_pipe(child_reads=True)
            self.report_read, self.report_write = self.make_pipe(child_reads=False)
            self.stdout_read, self.stdout_write = self.make_pipe(child_reads=False)
            self.stderr_read, self.stderr_write = self.make_pipe(child_reads=False)
        except BaseException:
            self.close()
            raise

    def add(self, handle: OwnedHandle):
        self.owned.append(handle)
        return handle

    def make_pipe(self, *, child_reads: bool):
        reader, writer = self.api.pipe(child_reads=child_reads)
        return self.add(reader), self.add(writer)

    def close_child_ends(self) -> None:
        for handle in (self.policy, self.control_read, self.report_write, self.stdout_write, self.stderr_write):
            handle.close()

    def close(self) -> None:
        failures = []
        for handle in reversed(self.owned):
            try:
                handle.close(tail=True)
            except BaseException as error:
                failures.append(error)
        if failures:
            raise HostUnknown("CC02_CHANNEL_CLOSE_UNKNOWN") from failures[0]


class WindowsRunningChild:
    def __init__(self, host: WindowsApprovedHost, channels: ChildChannelOwner,
                 arguments: tuple[str, ...]):
        self.host, self.api, self.channels = host, host.api, channels
        host.running_child = self
        self.process = self.thread = None
        self.pid = 0
        self.created = 0
        self.main_thread_id = 0
        self.resumed = False
        self.terminal = False
        self.control_writes = 0
        self.report_prefix = b""
        self.report_eof = False
        self.out = PipeCapture(self.api, channels.stdout_read, 4096)
        self.err = PipeCapture(self.api, channels.stderr_read, 4096)
        self.closed = False
        self.result = None
        try:
            inherited = [channels.policy, channels.control_read, channels.report_write,
                         channels.stdout_write, channels.stderr_write]
            self.process, self.thread, self.pid = self.api.create_process(
                host.sources.interpreter_path,
                ("-I", "-S", "-B", "-u", "-X", "utf8", str(host.sources.driver_path)) + arguments,
                inherited, channels.control_read, channels.stdout_write, channels.stderr_write,
                appcontainer=True)
            self.created = self.api.fingerprint(self.process)["created"]
            channels.close_child_ends()
            self.out.start()
            self.err.start()
        except BaseException:
            self.close()
            raise

    def verify_before_resume(self):
        need(self.process is not None and self.thread is not None and not self.resumed,
             "CC02_SUSPENDED_CHILD_REQUIRED")
        fingerprint = self.api.fingerprint(self.process, expected_pid=self.pid)
        token = self.api.token(self.process)
        need(fingerprint["created"] == self.created and not fingerprint["exited"] and
             not fingerprint["in_job"] and
             Path(fingerprint["image"]) == self.host.sources.interpreter_path and
             token == {"user_sid": OWNER_SID, "type": 1, "elevated": 0,
                       "appcontainer": True, "package_sid": PACKAGE_SID, "capability_count": 0},
             "CC02_ACTUAL_P_IDENTITY")
        need(not self.api.wait(self.process, 0), "CC02_SUSPENDED_P_ALREADY_EXITED")
        descriptor = self.api.descriptor(self.process)
        need(descriptor["protected"] and descriptor["owner"] == OWNER_SID,
             "CC02_PROCESS_DACL_PROTECTION")
        self.api.budget.charge("GetThreadId_original_P", read=4)
        self.main_thread_id = self.api.GetThreadId(self.thread.value)
        thread_descriptor = self.api.descriptor(self.thread)
        need(self.main_thread_id and thread_descriptor["protected"] and
             thread_descriptor["owner"] == OWNER_SID, "CC02_P_MAIN_THREAD_CREATION_DACL")
        self.main_thread_descriptor_sha256 = thread_descriptor["sha256"]
        self.host.records["p_before_resume"] = {"fingerprint": fingerprint, "token": token,
            "descriptor_sha256": descriptor["sha256"],
            "creation_token": getattr(self.api, "creator_restriction_evidence", None),
            "loader_configuration": getattr(self.api, "loader_configuration", None),
            "main_thread_id": self.main_thread_id,
            "main_thread_descriptor_sha256": self.main_thread_descriptor_sha256}
        self.host.authority.request("adopt_p", {"attempt_id": self.host.attempt.attempt_id,
            "pid": self.pid, "created_filetime": str(self.created),
            "original_process_handle": self.process.value})
        return self.host.protocol.ChildIdentity(self.pid, self.created,
            self.host.sources.interpreter_identity, DRIVER_SHA)

    def resume_once(self) -> None:
        need(not self.resumed and self.thread is not None, "CC02_RESUME_ALREADY_ATTEMPTED")
        self.resumed = True
        self.api.budget.charge("ResumeThread_P")
        self.api.win(self.api.ResumeThread(self.thread.value) == 1, "P original suspend count")
        self.thread.close()
        self.thread = None

    def send_control_once(self, framed: bytes, *, close: bool) -> None:
        need(self.resumed and self.control_writes in (0, 1) and
             close is (self.control_writes == 1), "CC02_CONTROL_WRITE_ORDER")
        self.api.write(self.channels.control_write, framed)
        self.control_writes += 1
        if close:
            self.channels.control_write.close()

    def receive_read_ack(self, maximum_wire_bytes: int):
        need(self.control_writes == 1 and not self.report_prefix and maximum_wire_bytes == 508,
             "CC02_READ_ACK_SCOPE")
        header = self.api.pipe_read(self.channels.report_read, 4)
        self.report_prefix = header
        need(len(header) == 4, "CC02_READ_ACK_HEADER")
        length = int.from_bytes(header, "little")
        need(0 < length <= 503, "CC02_READ_ACK_BODY_LIMIT")
        body = self.api.pipe_read(self.channels.report_read, length)
        self.report_prefix += body
        need(len(body) == length, "CC02_READ_ACK_SHORT_BODY")
        tail = self.api.pipe_read(self.channels.report_read, 1)
        self.report_prefix += tail
        self.report_eof = tail == b""
        need(self.report_eof, "CC02_READ_ACK_TRAILING_BYTES")
        self.channels.report_read.close()
        threads = self.host.records.setdefault("p_waiting_thread_observations", [])
        self.api.verify_private_p_threads(self.process, self.main_thread_id,
                                          self.main_thread_descriptor_sha256, threads)
        return self.host.protocol.ReadChannel(header + body, True)

    def collect_result(self):
        need(self.resumed and self.control_writes == 2 and self.report_eof,
             "CC02_P_PROTOCOL_INCOMPLETE")
        remaining = max(0, self.api.budget.work_until_ns - moment_ns())
        if not self.api.wait(self.process, min(120000, remaining // 1_000_000), tail=True):
            raise HostUnknown("CC02_P_TERMINAL_TIMEOUT")
        self.terminal = True
        fingerprint = self.api.terminal_fingerprint(
            self.process, self.host.records["p_before_resume"]["fingerprint"])
        need(fingerprint["created"] == self.created and fingerprint["exited"] >= self.created,
             "CC02_P_TERMINAL_EPOCH")
        exit_code = self.api.exit_code(self.process)
        stdout, stderr = self.out.confirmed(5), self.err.confirmed(5)
        peak = self.api.peak(self.process)
        self.host.records["p_terminal"] = {"fingerprint": fingerprint, "exit_code": exit_code,
            "stdout_hex": stdout.hex(), "stderr_hex": stderr.hex(), "stdout_eof": True,
            "stderr_eof": True, "peak": peak}
        need(exit_code == 1 and stdout == b"", "CC02_P_EXPECTED_EXIT")
        text = stderr.decode("utf-8", "strict")
        frames = re.findall(r'File "([^"\r\n]+)", line (\d+), in admit', text)
        need(len(frames) == 1 and Path(frames[0][0]) == self.host.sources.driver_path and
             int(frames[0][1]) == 316 and "RESOURCE_LIMIT_NOT_APPROVED" in text,
             "CC02_ORIGINAL_RESOURCE_REFUSAL_LOCATION")
        states = re.findall(r"CC01_INPUT_EVIDENCE', (\{[^\r\n]+\})", text)
        need(len(states) == 1, "CC02_INPUT_EVIDENCE_ORACLE")
        state = ast.literal_eval(states[0])
        need(state.get("stage") == "PRE_WRITER_REJECTED" and state.get("policy_raw") == "RAW_CAPTURED" and
             state.get("policy_observed_bytes") == 7 and state.get("approval_raw") == "UNREAD" and
             state.get("approval_observed_bytes") is None and state.get("writer_received") is False,
             "CC02_APPROVAL_UNREAD_AND_PREWRITER_STATE")
        self.host.records["p_original_refusal"] = {"derived_line": 316, "baseline_line": 191,
            "refusal": "RESOURCE_LIMIT_NOT_APPROVED", "input_state": state}
        self.process.close(tail=True)
        self.process = None
        self.channels.close()
        self.result = self.host.protocol.ChildResult(stdout, stderr, exit_code, True,
            True, True, True, 191, "RESOURCE_LIMIT_NOT_APPROVED", "UNREAD", False, False)
        return self.result

    def close(self) -> None:
        if self.closed:
            return
        if self.process is not None and not self.process.closed:
            if not self.api.wait(self.process, 0, tail=True):
                self.api.budget.charge("TerminateProcess_scoped_P", tail=True)
                self.api.win(self.api.TerminateProcess(self.process.value, 254), "stop scoped P")
                if not self.api.wait(self.process, 5000, tail=True):
                    self.api.budget.retained.append(self)
                    raise HostUnknown("CC02_P_STOP_UNKNOWN")
            self.terminal = True
        for stream in (self.out, self.err):
            if stream.thread.ident is not None and not stream.done.wait(5):
                self.api.budget.retained.append(self)
                raise HostUnknown("CC02_P_READER_OWNERSHIP_UNKNOWN")
        if self.thread is not None:
            self.thread.close(tail=True)
            self.thread = None
        if self.process is not None:
            self.process.close(tail=True)
            self.process = None
        self.closed = True

    def failure_evidence(self) -> dict:
        return {"pid": self.pid, "created": str(self.created), "resumed": self.resumed,
            "terminal": self.terminal, "stdout_hex": bytes(self.out.raw).hex(),
            "stderr_hex": bytes(self.err.raw).hex(), "stdout_eof": self.out.eof,
            "stderr_eof": self.err.eof, "stdout_issue": self.out.issue, "stderr_issue": self.err.issue,
            "report_prefix_hex": self.report_prefix.hex(), "report_eof": self.report_eof,
            "process_reference_closed": self.process is None}


class WindowsApprovedHost:
    """Actual ApprovedHost operations for one independently authorized attempt."""

    def __init__(self, protocol, api: Win32, sources: QualifiedSources, authority: AuthorityChannel):
        self.protocol, self.api = protocol, api
        self.sources, self.authority = sources, authority
        self.attempt = None
        self.paths: dict[str, Path] = {}
        self.records: dict[str, object] = {}
        self.source_pins: list[OwnedHandle] = []
        self._channels = None
        self._created = False
        self.stage_receipt = None
        self.running_child = None
        need(re.fullmatch("[a-f0-9]{48}", sources.archive_identity) is not None, "CC02_ARCHIVE_SCOPE")

    def authorize_attempt(self, case):
        need(self.attempt is None and case.name in self.protocol.CASES, "CC02_ATTEMPT_ALREADY_SELECTED")
        raw = source_binding_bytes(self.sources)
        reply = self.authority.request("grant", {"case": case.name,
            "source_bindings_hex": raw.hex(), "contract_sha256": self.sources.contract_sha256})
        grant = bytes.fromhex(reply["grant_hex"])
        plan = self.protocol.ApprovedAttempt(
            case.name, reply["attempt_id"], grant, self.sources.contract_sha256, DRIVER_SHA,
            SUPERVISOR_SHA, self.sources.interpreter_identity, self.sources.clock_domain,
            self.api.budget.limits, len(raw), self.sources.archive_identity)
        need(reply["source_bindings_hex"] == raw.hex() and len(raw) <= 384 and
             digest(grant) == reply["grant_sha256"], "CC02_AUTHORITY_GRANT_BYTES")
        self.attempt = plan
        self.paths = {"authority": ARCHIVE / "authority" / plan.attempt_id,
                      "published": ARCHIVE / "published" / plan.attempt_id,
                      "staging": ARCHIVE / "staging" / (plan.attempt_id + ".raw")}
        self.records["grant"] = grant
        return plan

    @contextmanager
    def hold_attempt(self, attempt):
        need(attempt is self.attempt, "CC02_ATTEMPT_OWNER")
        pin = self.api.open(self.paths["authority"], 0x20080, directory=True, share=3)
        try:
            details = self.api.identity(pin, self.paths["authority"], directory=True)
            descriptor = self.api.descriptor(pin)
            need(descriptor["owner"] == "S-1-5-32-544" and descriptor["protected"],
                 "CC02_ATTEMPT_DIRECTORY_PROTECTION")
            self.records["authority_identity"] = details["identity"]
            yield
        finally:
            pin.close(tail=True)

    def admit(self, attempt, action: str, *, requested_bytes: int = 0) -> int:
        need(attempt is self.attempt and type(requested_bytes) is int and requested_bytes >= 0,
             "CC02_ADMISSION_SCOPE")
        now = moment_ns()
        need(now < self.api.budget.work_until_ns, "CC02_ATTEMPT_DEADLINE")
        self.records.setdefault("admission_actions", []).append(
            {"action": action, "requested_bytes": requested_bytes, "selected_ns": str(now)})
        return now

    def _read_policy(self, path: Path, identity: str, limit: int):
        need(limit == 8, "CC02_POLICY_READ_SCOPE")
        selected = moment_ns()
        with self.api.open(path, 0x80020080, share=1) as handle:
            facts = self.api.identity(handle, path)
            need(facts["identity"] == identity and facts["bytes"] == 7, "CC02_POLICY_PHYSICAL_ID")
            raw = self.api.read(handle, limit)
            after = self.api.identity(handle, path)
            need(after == facts and len(raw) == 7, "CC02_POLICY_READBACK")
        return self.protocol.PhysicalRead(identity, raw, selected, True)

    def capture_policy(self, attempt, case, limit: int):
        need(attempt is self.attempt, "CC02_CAPTURE_OWNER")
        return self._read_policy(PREPARED / case.policy_path, case.source_identity, limit)

    def stage_policy(self, attempt, raw: bytes):
        need(attempt is self.attempt and len(raw) == 7, "CC02_STAGE_SCOPE")
        reply = self.authority.request("stage", {"attempt_id": attempt.attempt_id,
                                                "raw_hex": raw.hex()})
        self.stage_receipt = reply
        need(reply["writer_terminal"] and reply["writer_exit"] == 0 and reply["writer_stdout_eof"] and
             reply["writer_stderr_eof"] and reply["writer_handles_closed"], "CC02_ACTUAL_WRITER_TERMINAL")
        return self.protocol.StagedPolicy(reply["file_identity"], reply["durable"], True, True)

    def publish_policy(self, attempt, source):
        need(attempt is self.attempt and self.stage_receipt is not None, "CC02_PUBLICATION_OWNER")
        reply = self.authority.request("publish", {"attempt_id": attempt.attempt_id,
                                                   "file_identity": source.file_identity})
        target = self.paths["published"] / "policy.raw"
        self.records["published_path"] = target
        need(reply["file_identity"] == source.file_identity, "CC02_PUBLICATION_OBJECT_CHANGED")
        return self.protocol.PublishedPolicy(source.file_identity, reply["source_absent"],
            reply["not_replaced"], reply["directories_synced"], reply["retention_protected"])

    def read_publication(self, attempt, target, limit: int):
        need(attempt is self.attempt, "CC02_PUBLICATION_READ_OWNER")
        return self._read_policy(self.records["published_path"], target.file_identity, limit)

    def persist_once(self, attempt, name: str, raw: bytes):
        need(attempt is self.attempt and name in (
            "manifest", "commit", "launch_handoff", "launch_ack", "bootstrap", "read_ack_wire", "allow_parse"),
            "CC02_PERSISTENT_RECORD_SCOPE")
        reply = self.authority.request("persist", {"attempt_id": attempt.attempt_id,
            "name": name, "raw_hex": raw.hex()})
        returned = bytes.fromhex(reply["readback_hex"])
        need(returned == raw and name not in self.records, "CC02_PERSISTENT_RECORD_CHANGED")
        self.records[name] = raw
        return self.protocol.DurableRecord(returned, int(reply["confirmed_ns"]),
                                           reply["exclusive"], reply["synced"])

    def approve_launch(self, attempt, scope: bytes, maximum_bytes: int):
        need(attempt is self.attempt and "commit" in self.records, "CC02_POSTCOMMIT_SCOPE")
        reply = self.authority.request("post_commit_launch", {"attempt_id": attempt.attempt_id,
            "scope_hex": scope.hex(), "maximum_bytes": maximum_bytes})
        raw = bytes.fromhex(reply["raw_hex"])
        need(len(raw) <= maximum_bytes, "CC02_LAUNCH_ORIGINAL_LIMIT")
        return self.protocol.LaunchApproval(raw, reply["scope_sha256"], reply["approved"],
            reply["runs"], reply["automatic_reruns"], int(reply["received_ns"]),
            int(reply["until_ns"]), reply["clock_domain"])

    @contextmanager
    def child_channels(self, attempt, target):
        need(attempt is self.attempt and self._channels is None, "CC02_CHANNELS_ALREADY_CREATED")
        channels = ChildChannelOwner(self, target)
        self._channels = channels
        try:
            yield self.protocol.ChildChannels(target.file_identity, channels.policy.value,
                channels.control_read.value, channels.report_write.value)
        finally:
            channels.close()

    @contextmanager
    def create_suspended(self, attempt, channels, driver_args: tuple[str, ...]):
        need(attempt is self.attempt and not self._created and self._channels is not None,
             "CC02_ONE_CHILD_ATTEMPT")
        self._created = True
        child = WindowsRunningChild(self, self._channels, driver_args)
        try:
            yield child
        finally:
            child.close()

    def recover_original(self, attempt, target, limit: int):
        need(attempt is self.attempt and "read_ack_wire" in self.records and "commit" in self.records,
             "CC02_RECOVERY_CHAIN_REQUIRED")
        reply = self.authority.request("recover", {"attempt_id": attempt.attempt_id,
            "file_identity": target.file_identity, "read_limit": limit})
        raw = bytes.fromhex(reply["raw_hex"])
        need(len(raw) == 7, "CC02_RECOVERED_LENGTH")
        return self.protocol.PhysicalRead(reply["file_identity"], raw,
                                         int(reply["selected_ns"]), reply["reader_closed"])


def remaining_seconds(budget: Budget, *, tail: bool = False) -> float:
    limit = budget.tail_until_ns if tail else budget.work_until_ns
    return max(0.0, (limit - moment_ns()) / 1_000_000_000)


def verified_admin(api: Win32, *, job_free: bool) -> dict:
    api.budget.charge("open_actual_self_query")
    process = OwnedHandle(api, api.OpenProcess(0x1000, False, os.getpid()), "actual_self_query")
    try:
        facts = api.fingerprint(process, expected_pid=os.getpid())
        token = api.token(process)
        need(token["user_sid"] == OWNER_SID and token["type"] == 1 and token["elevated"] == 1 and
             not token["appcontainer"] and Path(facts["image"]) == INTERPRETER and
             (not job_free or not facts["in_job"]),
             "CC02_ACTUAL_ADMIN_HOST_REQUIRED")
        return {"process": facts, "token": token}
    finally:
        process.close()


def hash_and_pin(api: Win32, path: Path, expected: str | None = None, *,
                 require_unique_link: bool = True) -> tuple[OwnedHandle, dict]:
    handle = api.open(path, 0x80020080, share=1)
    try:
        before = api.identity(handle, path, require_unique_link=require_unique_link)
        checksum = hashlib.sha256()
        left = before["bytes"]
        while left:
            count = min(left, 65536)
            part = api.read(handle, count)
            need(len(part) == count, "CC02_SOURCE_SHORT_READ")
            checksum.update(part)
            left -= count
        need(api.read(handle, 1) == b"", "CC02_SOURCE_CHANGED")
        api.source_end_identity(handle, before)
        if expected is not None:
            need(checksum.hexdigest() == expected, "CC02_SOURCE_PIN_DIGEST")
        return handle, {"path": str(path), "identity": before["identity"],
                        "bytes": before["bytes"], "sha256": checksum.hexdigest()}
    except BaseException:
        handle.close(tail=True)
        raise


def copy_source_once(api: Win32, source: Path, target: Path, expected: str) -> dict:
    facts, raw = api.file_bytes(source, 262144)
    need(digest(raw) == expected, "CC02_COPY_SOURCE_BINDING")
    with api.open(target, 0xc0020080, create=True, sddl=CODE_SD, share=1) as output:
        for offset in range(0, len(raw), 4096):
            api.write(output, raw[offset:offset + 4096])
        api.flush(output)
    actual, copied = api.file_bytes(target, len(raw))
    need(copied == raw and actual["bytes"] == facts["bytes"], "CC02_PROTECTED_SOURCE_COPY")
    return {"path": str(target), "identity": actual["identity"], "bytes": len(raw),
            "sha256": expected}


def receive_frame(api: Win32, pipe: OwnedHandle, maximum: int = MAX_RECORD - 4) -> dict:
    header = api.pipe_read(pipe, 4)
    need(len(header) == 4, "CC02_FRAME_HEADER")
    count = int.from_bytes(header, "little")
    need(0 < count <= maximum, "CC02_FRAME_CAPACITY")
    raw = api.pipe_read(pipe, count)
    need(len(raw) == count, "CC02_FRAME_BODY")
    value = json.loads(raw)
    need(type(value) is dict and canonical(value) == raw, "CC02_FRAME_CANONICAL")
    return value


def named_server(api: Win32, name: str) -> OwnedHandle:
    need(re.fullmatch(r"cc02-formal-[a-f0-9]{32}", name) is not None, "CC02_NAMED_CHANNEL_SCOPE")
    descriptor = ctypes.c_void_p()
    api.budget.charge("decode_authority_channel_descriptor_and_release", calls=2)
    api.win(api.ConvertStringSecurityDescriptorToSecurityDescriptorW(
        PRIVATE_SD, 1, ctypes.byref(descriptor), None), "authority channel descriptor")
    try:
        attributes = SecurityAttributes(ctypes.sizeof(SecurityAttributes), descriptor, False)
        api.budget.charge("CreateNamedPipeW_authority")
        raw = api.CreateNamedPipeW("\\\\.\\pipe\\" + name, 3, 9, 1, MAX_RECORD, MAX_RECORD,
                                   5000, ctypes.byref(attributes))
        return OwnedHandle(api, raw, "authority_server")
    finally:
        api.LocalFree(descriptor)


def named_client(api: Win32, name: str) -> OwnedHandle:
    need(re.fullmatch(r"cc02-formal-[a-f0-9]{32}", name) is not None, "CC02_NAMED_CHANNEL_SCOPE")
    api.budget.charge("open_exact_authority_channel")
    raw = api.CreateFileW("\\\\.\\pipe\\" + name, 0xc0000000, 0, None, 3, 0, None)
    return OwnedHandle(api, raw, "authority_client")


@dataclass
class DurableCase:
    case: object
    attempt_id: str
    grant: bytes
    source_bindings: bytes
    from_ns: int
    until_ns: int
    records: dict[str, dict] = field(default_factory=dict)
    metadata_used: int = 0
    staged: dict | None = None
    publication: dict | None = None
    launch: dict | None = None
    child: OwnedHandle | None = None
    child_identity: dict | None = None
    writer_result: dict | None = None
    recovery: dict | None = None
    metadata_envelope: dict | None = None
    native_modules: list[dict] = field(default_factory=list)

    @property
    def authority_dir(self) -> Path:
        return ARCHIVE / "authority" / self.attempt_id

    @property
    def publication_dir(self) -> Path:
        return ARCHIVE / "published" / self.attempt_id

    @property
    def publication_path(self) -> Path:
        return self.publication_dir / "policy.raw"

    @property
    def stage_path(self) -> Path:
        return ARCHIVE / "staging" / (self.attempt_id + ".raw")


class OriginalProcess:
    """One original process and its independent standard stream observations."""

    def __init__(self, api: Win32, image: Path, arguments: tuple[str, ...], *,
                 appcontainer: bool = False, additional_inherited: tuple[OwnedHandle, ...] = (),
                 require_job_free: bool = True):
        self.api, self.image = api, image
        self.handles: list[OwnedHandle] = []
        self.process = self.thread = None
        self.pid = 0
        self.created = 0
        self.terminal = False
        self.initial_identity = None
        self.terminal_observation = None
        self.resumed = False
        self.owner_terminated = False
        try:
            self.input_read, self.input_write = self.pipe(child_reads=True)
            self.output_read, self.output_write = self.pipe(child_reads=False)
            self.error_read, self.error_write = self.pipe(child_reads=False)
            self.process, self.thread, self.pid = api.create_process(image, arguments,
                [self.input_read, self.output_write, self.error_write, *additional_inherited], self.input_read,
                self.output_write, self.error_write, appcontainer=appcontainer)
            facts = api.fingerprint(self.process, expected_pid=self.pid)
            token = api.token(self.process)
            self.qualification_observation = {"fingerprint": facts, "token": token,
                                              "resume_issued": False}
            self.created, self.initial_identity, self.actual_token = facts["created"], facts, token
            need((not require_job_free or not facts["in_job"]) and not facts["exited"] and
                 Path(facts["image"]) == image and
                 token["user_sid"] == OWNER_SID and token["type"] == 1 and
                 token["elevated"] == (0 if appcontainer else 1) and
                 token["appcontainer"] is appcontainer and
                 (not appcontainer or (token["package_sid"] == PACKAGE_SID and token["capability_count"] == 0)),
                 "CC02_SUPERVISED_CHILD_QUALIFICATION")
            self.input_read.close(); self.output_write.close(); self.error_write.close()
            self.stdout = PipeCapture(api, self.output_read, 4096)
            self.stderr = PipeCapture(api, self.error_read, 4096)
            self.stdout.start(); self.stderr.start()
        except BaseException as error:
            self.close()
            error.__dict__["cc02_original_process_observation"] = {
                **getattr(self, "qualification_observation", {}), "terminal": self.terminal,
                "owned_handles_closed": all(handle.closed for handle in self.handles),
                "pid": self.pid, "process_reference_closed": self.process is None}
            raise

    def pipe(self, *, child_reads: bool):
        pair = self.api.pipe(child_reads=child_reads)
        self.handles.extend(pair)
        return pair

    def resume(self) -> None:
        need(self.thread is not None, "CC02_CHILD_RESUME_ONCE")
        self.api.budget.charge("ResumeThread_supervised_child")
        self.api.win(self.api.ResumeThread(self.thread.value) == 1, "original suspend count")
        self.resumed = True
        self.thread.close()
        self.thread = None

    def finish(self, maximum_wait_ms: int | None = None) -> dict:
        need(self.process is not None, "CC02_ORIGINAL_PROCESS_REQUIRED")
        milliseconds = min(120000, int(remaining_seconds(self.api.budget, tail=True) * 1000))
        if maximum_wait_ms is not None:
            milliseconds = min(milliseconds, maximum_wait_ms)
        if not self.api.wait(self.process, milliseconds, tail=True):
            raise HostUnknown("CC02_SUPERVISED_CHILD_TIMEOUT")
        self.terminal = True
        self.capture_terminal()
        stdout, stderr = self.stdout.confirmed(5), self.stderr.confirmed(5)
        result = {**self.terminal_observation,
                  "stdout_hex": stdout.hex(), "stderr_hex": stderr.hex(),
                  "stdout_eof": True, "stderr_eof": True}
        self.close()
        result["handles_closed"] = True
        return result

    def capture_terminal(self) -> None:
        if self.terminal_observation is not None:
            return
        after = (self.api.terminal_fingerprint(self.process, self.initial_identity)
                 if self.initial_identity is not None else None)
        self.terminal_observation = {"pid": self.pid, "created": str(self.created),
            "exited": str(after["exited"]) if after else None, "exit": self.api.exit_code(self.process),
            "terminal": True, "peak": self.api.peak(self.process), "original_identity": after,
            "resumed": self.resumed, "owner_terminated": self.owner_terminated}

    def failure_evidence(self) -> dict:
        result = dict(self.terminal_observation or {"pid": self.pid, "created": str(self.created),
                                                  "terminal": self.terminal})
        for name in ("stdout", "stderr"):
            capture = getattr(self, name, None)
            result[name + "_hex"] = bytes(capture.raw).hex() if capture else ""
            result[name + "_eof"] = bool(capture and capture.eof)
            result[name + "_issue"] = capture.issue if capture else "CAPTURE_NOT_STARTED"
        result["handles_closed"] = (self.process is None and self.thread is None and
                                      all(handle.closed for handle in self.handles))
        return result

    def close(self) -> None:
        if self.process is not None and not self.process.closed:
            if not self.terminal and not self.api.wait(self.process, 0, tail=True):
                self.api.budget.charge("terminate_exact_supervised_child", tail=True)
                self.api.win(self.api.TerminateProcess(self.process.value, 254), "stop exact child")
                self.owner_terminated = True
                if not self.api.wait(self.process, 5000, tail=True):
                    self.api.budget.retained.append(self)
                    raise HostUnknown("CC02_SUPERVISED_CHILD_STOP_UNKNOWN")
            self.terminal = True
            self.capture_terminal()
        for name in ("stdout", "stderr"):
            stream = getattr(self, name, None)
            if stream is not None and not stream.done.wait(5):
                self.api.budget.retained.append(self)
                raise HostUnknown("CC02_SUPERVISED_STREAM_PENDING")
        for handle in reversed(self.handles):
            handle.close(tail=True)
        if self.thread is not None:
            self.thread.close(tail=True)
            self.thread = None
        if self.process is not None:
            self.process.close(tail=True)
            self.process = None


def qualify_adapter_sources(api: Win32, sources: QualifiedSources) -> list[OwnedHandle]:
    directory = sources.driver_path.parent
    need(sources.driver_path == directory / "test_cc02_pre_writer_recovery_driver.py" and
         sources.supervisor_path == directory / "run_cc02_pre_writer_recovery.py" and
         directory == SOURCE_BASE and
         sources.host_path == CODE_ROOT / host_leaf(sources.host_sha256) and
         sources.interpreter_path == INTERPRETER, "CC02_FIXED_SOURCE_PATHS")
    held = []
    try:
        for path, expected in (
            (sources.driver_path, DRIVER_SHA), (sources.supervisor_path, SUPERVISOR_SHA),
            (sources.host_path, sources.host_sha256), (sources.interpreter_path, None),
        ):
            handle, facts = hash_and_pin(api, path, expected)
            held.append(handle)
            descriptor = api.descriptor(handle)
            if path != sources.interpreter_path:
                need(descriptor["owner"] == "S-1-5-32-544" and descriptor["protected"],
                     "CC02_QUALIFIED_SOURCE_PROTECTION")
            else:
                need(descriptor["owner"] == "S-1-5-18", "CC02_SYSTEM_INTERPRETER_OWNER")
            if path == sources.interpreter_path:
                need(facts["identity"] == sources.interpreter_identity, "CC02_INTERPRETER_FILE_ID")
        root = api.open(ARCHIVE, 0x20080, directory=True, share=3)
        held.append(root)
        facts = api.identity(root, ARCHIVE, directory=True)
        descriptor = api.descriptor(root)
        need(facts["identity"] == sources.archive_identity and descriptor["owner"] == "S-1-5-32-544" and
             descriptor["protected"], "CC02_ARCHIVE_ACTUAL_QUALIFICATION")
        return held
    except BaseException:
        for handle in reversed(held):
            handle.close(tail=True)
        raise


def run_authorized_case(case_name: str, *, api: Win32, sources: QualifiedSources,
                        authority_handle: OwnedHandle):
    """The existing S entry point, supplied with qualified Windows capabilities."""
    verified_admin(api, job_free=True)
    pins = qualify_adapter_sources(api, sources)
    authority = None
    host = None
    try:
        protocol = load_frozen_module(sources.supervisor_path, SUPERVISOR_SHA, "_cc02_protocol", api)
        authority = AuthorityChannel(api, authority_handle, sources)
        host = WindowsApprovedHost(protocol, api, sources, authority)
        host.source_pins = pins
        result = protocol.run_case(case_name, host=host)
        return result, host
    except BaseException as error:
        if host is not None:
            error.__dict__["cc02_host"] = host
        raise
    finally:
        for handle in reversed(pins):
            handle.close(tail=True)


class DurableAuthority:
    """The separate management process owns Grant, Commit, L and consumption."""

    def __init__(self, api: Win32, sources: QualifiedSources, protocol, census: list | None = None,
                 pins: list | None = None):
        self.api, self.sources, self.protocol = api, sources, protocol
        self.cases: dict[str, DurableCase] = {}
        self.case_by_name: dict[str, DurableCase] = {}
        self.active_service: OriginalProcess | None = None
        self.active_case: str | None = None
        self.all_writers: list[dict] = []
        self.all_children: list[dict] = []
        self.failed_services: list[dict] = []
        self.source_census = {row["path"].casefold(): row for row in (census or [])}
        self.source_handles = {handle.name.casefold(): handle for handle in (pins or [])
                               if handle.name.casefold() in self.source_census}
        self.additional_source_pins = []

    def select(self, value: dict) -> DurableCase:
        attempt = value.get("attempt_id")
        need(type(attempt) is str and attempt in self.cases, "CC02_AUTHORITY_ATTEMPT")
        selected = self.cases[attempt]
        need(selected.case.name == self.active_case and moment_ns() < selected.until_ns,
             "CC02_AUTHORITY_ACTIVE_WINDOW")
        return selected

    def record(self, case: DurableCase, name: str, raw: bytes) -> dict:
        need(name not in case.records and case.metadata_used + len(raw) <= 4096,
             "CC02_EXCLUSIVE_METADATA_CAPACITY")
        receipt = self.api.persist(case.authority_dir / name, raw, PRIVATE_SD)
        case.records[name] = receipt
        case.metadata_used += len(raw)
        return receipt

    def check_records(self, case: DurableCase, names: tuple[str, ...]) -> None:
        for name in names:
            need(name in case.records, "CC02_REQUIRED_DURABLE_PREFIX")
            reference = case.records[name]
            _, raw = self.api.file_bytes(case.authority_dir / name, len(reference["raw"]),
                                         expected_id=reference["identity"])
            need(raw == reference["raw"], "CC02_DURABLE_PREFIX_CHANGED")

    def grant(self, value: dict) -> dict:
        name = value.get("case")
        need(name in self.protocol.CASES and name == self.active_case and name not in self.case_by_name,
             "CC02_ONE_GRANT_PER_SELECTED_CASE")
        source_bindings = source_binding_bytes(self.sources)
        need(value.get("source_bindings_hex") == source_bindings.hex() and
             value.get("contract_sha256") == self.sources.contract_sha256, "CC02_GRANT_SOURCE_BINDINGS")
        start = moment_ns()
        until = min(start + 120_000_000_000, self.api.budget.work_until_ns)
        need(until > start + 10_000_000_000, "CC02_GRANT_REMAINING_WINDOW")
        envelope = metadata_capacity_bound(source_bindings, until)
        need(envelope["bytes"] <= 4096, "CC02_METADATA_ENVELOPE_BEFORE_GRANT_AND_CAPTURE")
        attempt_id = os.urandom(16).hex()
        actor = self.sources.clock_domain
        case = self.protocol.CASES[name]
        raw = canonical({"record": "bootstrap_grant_v1", "attempt_id": attempt_id,
            "issuer": actor, "custodian": actor, "launcher": actor,
            "directory_file_identity": self.sources.archive_identity, "source_sha256": DRIVER_SHA,
            "profile_sha256": PROFILE_SHA, "policy_path": case.policy_path, "approval_path": None,
            "from_ns": str(start), "until_ns": str(until), "access": "POLICY_ONLY",
            "raw_limit": 7, "metadata_limit": 4096, "launch_authority": False})
        need(len(raw) <= 1066, "CC02_GRANT_BOUND")
        selected = DurableCase(case, attempt_id, raw, source_bindings, start, until)
        selected.metadata_envelope = envelope
        self.api.create_directory(selected.authority_dir, PRIVATE_SD)
        self.api.create_directory(selected.publication_dir, DIRECTORY_SD)
        self.api.sync_directory(ARCHIVE / "authority")
        self.api.sync_directory(ARCHIVE / "published")
        self.cases[attempt_id] = selected
        self.case_by_name[name] = selected
        self.record(selected, "source_bindings", source_bindings)
        self.record(selected, "grant", raw)
        return {"attempt_id": attempt_id, "grant_hex": raw.hex(), "grant_sha256": digest(raw),
                "source_bindings_hex": source_bindings.hex()}

    def stage(self, value: dict) -> dict:
        case = self.select(value)
        raw = bytes.fromhex(value["raw_hex"])
        need(case.staged is None and len(raw) == 7 and digest(raw) == case.case.policy_sha256,
             "CC02_WRITER_SOURCE_SCOPE")
        child = OriginalProcess(self.api, Path(sys.executable),
            ("-I", "-S", "-B", "-u", "-X", "utf8", str(self.sources.host_path),
             "--internal-writer", case.attempt_id, "--case", case.case.name,
             "--manager-pid", str(os.getpid()), "--manager-created", str(self.sources.authority_created)) +
            deadline_arguments(self.api.budget))
        try:
            child.resume()
            self.api.write(child.input_write, raw)
            child.input_write.close()
            result = child.finish()
        finally:
            child.close()
        self.all_writers.append(result)
        need(result["terminal"] and result["handles_closed"] and result["exit"] == 0 and
             result["stdout_eof"] and result["stderr_eof"] and not result["stderr_hex"],
             "CC02_STAGING_WRITER_TERMINAL")
        witness = json.loads(bytes.fromhex(result["stdout_hex"]))
        need(witness["attempt_id"] == case.attempt_id and witness["case"] == case.case.name and
             witness["bytes"] == 7 and witness["sha256"] == case.case.policy_sha256 and
             witness["flushed"] is True and witness["write_closed"] is True, "CC02_WRITER_REPORT")
        facts, readback = self.api.file_bytes(case.stage_path, 7, expected_id=witness["file_identity"])
        need(readback == raw, "CC02_STAGING_EXACT_READBACK")
        case.staged = facts
        case.writer_result = result
        return {"file_identity": facts["identity"], "durable": True, "writer_terminal": True,
                "writer_exit": 0, "writer_stdout_eof": True, "writer_stderr_eof": True,
                "writer_handles_closed": True}

    def publish(self, value: dict) -> dict:
        case = self.select(value)
        need(case.staged is not None and case.publication is None and
             value["file_identity"] == case.staged["identity"], "CC02_PUBLISH_ONCE")
        self.api.budget.charge("MoveFileExW_no_replace")
        self.api.win(self.api.MoveFileExW(str(case.stage_path), str(case.publication_path), 8),
                     "same-volume no-replace publication")
        self.api.sync_directory(ARCHIVE / "staging")
        self.api.sync_directory(case.publication_dir)
        try:
            unexpected = self.api.open(case.stage_path, 0x80, share=7)
        except OSError as error:
            need(error.winerror == 2, "CC02_STAGE_ABSENCE_UNKNOWN")
        else:
            unexpected.close()
            raise HostRefusal("CC02_STAGE_STILL_PRESENT")
        facts, raw = self.api.file_bytes(case.publication_path, 7, expected_id=case.staged["identity"])
        with self.api.open(case.publication_path, 0x20080, share=1) as handle:
            descriptor = self.api.descriptor(handle)
        need(digest(raw) == case.case.policy_sha256 and descriptor["owner"] == "S-1-5-32-544" and
             descriptor["protected"], "CC02_PUBLICATION_RETENTION")
        case.publication = facts
        return {"file_identity": facts["identity"], "source_absent": True,
                "not_replaced": True, "directories_synced": True, "retention_protected": True}

    def persist(self, value: dict) -> dict:
        case = self.select(value)
        name = value.get("name")
        raw = bytes.fromhex(value["raw_hex"])
        allowed = ("manifest", "commit", "launch_handoff", "launch_ack", "bootstrap",
                   "read_ack_wire", "allow_parse")
        need(name in allowed and case.publication is not None and len(raw) <= 1066,
             "CC02_RECORD_STAGE_AND_BOUND")
        prior = {"commit": "manifest", "launch_handoff": "commit", "launch_ack": "launch_handoff",
                 "bootstrap": "launch_ack", "read_ack_wire": "bootstrap", "allow_parse": "read_ack_wire"}
        need(name not in prior or prior[name] in case.records, "CC02_RECORD_ORDER")
        need(name != "launch_handoff" or case.launch is not None, "CC02_L_REQUIRED_BEFORE_HANDOFF")
        need(name != "launch_ack" or case.child is not None, "CC02_ACTUAL_CHILD_BEFORE_ACK")
        if name == "manifest":
            manifest = json.loads(raw)
            need(manifest["attempt_id"] == case.attempt_id and manifest["source_file_identity"] == case.case.source_identity and
                 manifest["archive_file_identity"] == case.publication["identity"] and manifest["bytes"] == 7 and
                 manifest["exact_sha256"] == case.case.policy_sha256, "CC02_ACTUAL_MANIFEST")
        if name == "commit":
            commit = json.loads(raw)
            need(commit["attempt_id"] == case.attempt_id and commit["grant_sha256"] == digest(case.grant) and
                 commit["manifest_sha256"] == digest(case.records["manifest"]["raw"]), "CC02_ACTUAL_COMMIT")
        if name == "read_ack_wire":
            self.observe_p_modules(case)
        need(name != "allow_parse" or case.native_modules, "CC02_LOADING_PROOF_BEFORE_PARSE")
        receipt = self.record(case, name, raw)
        return {"readback_hex": raw.hex(), "confirmed_ns": str(receipt["confirmed_ns"]),
                "exclusive": receipt["exclusive"], "synced": receipt["synced"]}

    def observe_p_modules(self, case: DurableCase) -> None:
        need(case.child is not None and not self.api.wait(case.child, 0), "CC02_LIVE_P_MODULE_OBSERVATION")
        observed = case.native_modules
        with self.api.linked_ordinary_token() as ordinary:
            for path in self.api.module_paths(case.child):
                python = path.is_relative_to(INTERPRETER.parent)
                need(python or path.is_relative_to(Path(r"C:\Windows")), "CC02_P_NATIVE_MODULE_PROVIDER")
                known = self.source_census.get(str(path).casefold())
                need(not python or known is not None and "sha256" in known,
                     "CC02_P_UNPINNED_PYTHON_BINARY:" + str(path))
                pinned = self.source_handles.get(str(path).casefold())
                if known is not None and pinned is not None:
                    self.api.source_end_identity(pinned, known)
                    observed.append({"path": str(path), "identity": known["identity"],
                        "sha256": known.get("sha256"), "basis": "SAME_LIVE_READONLY_SOURCE_PIN"})
                    continue
                handle = self.api.open(path, 0x20080, share=1)
                self.additional_source_pins.append(handle)
                facts = self.api.identity(handle, path, require_unique_link=python)
                descriptor = self.api.descriptor(handle)
                granted = self.api.allowed_mask(descriptor["raw"], ordinary)
                need(descriptor["owner"] in ("S-1-5-18", "S-1-5-32-544", TRUSTED_INSTALLER_SID) and
                     granted & 0x000d0116 == 0 and
                     (known is None or facts["identity"] == known["identity"] and facts["bytes"] == known["bytes"]),
                     "CC02_P_MAPPED_SOURCE_IDENTITY")
                observed.append({"path": str(path), "identity": facts["identity"],
                    "sha256": known.get("sha256") if known else None,
                    "basis": "PINNED_PYTHON_BINARY" if python else "TRUSTED_OS_METADATA_PIN"})
        case.native_modules = observed

    def post_commit_launch(self, value: dict) -> dict:
        case = self.select(value)
        need(case.launch is None and "commit" in case.records, "CC02_INDEPENDENT_L_ONCE")
        self.check_records(case, ("source_bindings", "grant", "manifest", "commit"))
        scope = bytes.fromhex(value["scope_hex"])
        committed = case.records["commit"]
        expected = canonical({"record": "cc02_post_commit_launch_scope_v1", "case": case.case.name,
            "attempt_id": case.attempt_id, "contract_sha256": self.sources.contract_sha256,
            "grant_sha256": digest(case.grant), "policy_commit_sha256": digest(committed["raw"]),
            "commit_confirmed_ns": str(committed["confirmed_ns"]), "run_id": None,
            "runs": 1, "automatic_reruns": 0})
        need(scope == expected, "CC02_EXACT_POSTCOMMIT_L_SCOPE")
        received = moment_ns()
        need(committed["confirmed_ns"] < received < case.until_ns, "CC02_REAL_POSTCOMMIT_L_TIME")
        raw = canonical({"record": "L1", "scope_sha256": digest(scope),
            "commit_ns": str(committed["confirmed_ns"]), "received_ns": str(received),
            "runs": 1, "automatic_reruns": 0})
        need(len(raw) <= value["maximum_bytes"] and case.metadata_used + len(raw) <= 4096,
             "CC02_L_ORIGINAL_METADATA_CAPACITY")
        self.record(case, "launch_approval", raw)
        case.launch = {"raw_hex": raw.hex(), "scope_sha256": digest(scope), "approved": True,
            "runs": 1, "automatic_reruns": 0, "received_ns": str(received),
            "until_ns": str(case.until_ns), "clock_domain": self.sources.clock_domain}
        return case.launch

    def adopt_p(self, value: dict) -> dict:
        case = self.select(value)
        need(case.child is None and "launch_handoff" in case.records and self.active_service is not None,
             "CC02_DURABLE_HANDOFF_BEFORE_ADOPTION")
        self.check_records(case, ("commit", "launch_approval", "launch_handoff"))
        duplicate = wintypes.HANDLE()
        self.api.budget.charge("duplicate_original_P_query_wait_terminate", calls=2)
        self.api.win(self.api.DuplicateHandle(self.active_service.process.value,
            int(value["original_process_handle"]), self.api.GetCurrentProcess(), ctypes.byref(duplicate),
            0x101411, False, 0), "adopt original P handle")
        original = OwnedHandle(self.api, duplicate.value, "independent_original_P")
        try:
            self.api.budget.charge("GetProcessId_original_P", read=4)
            pid = self.api.GetProcessId(original.value)
            facts = self.api.fingerprint(original, expected_pid=pid)
            token = self.api.token(original)
            need(pid == value["pid"] and facts["created"] == int(value["created_filetime"]) and
                 not facts["exited"] and not facts["in_job"] and
                 Path(facts["image"]) == self.sources.interpreter_path and token["appcontainer"] and
                 token["package_sid"] == PACKAGE_SID and token["capability_count"] == 0,
                 "CC02_INDEPENDENT_P_IDENTITY")
            case.child = original
            case.child_identity = facts
            return {"original_identity_verified": True}
        except BaseException:
            original.close(tail=True)
            raise

    def recover(self, value: dict) -> dict:
        case = self.select(value)
        need(case.child is not None and value["read_limit"] == 8 and
             value["file_identity"] == case.publication["identity"], "CC02_RECOVERY_ACTUAL_CHILD_CHAIN")
        need(self.api.wait(case.child, 0, tail=True) and self.api.exit_code(case.child) == 1,
             "CC02_INDEPENDENT_P_TERMINAL")
        final_identity = self.api.terminal_fingerprint(case.child, case.child_identity)
        need(final_identity["created"] == case.child_identity["created"] and
             final_identity["exited"] >= final_identity["created"], "CC02_RECOVERY_CHILD_EPOCH")
        child = OriginalProcess(self.api, Path(sys.executable),
            ("-I", "-S", "-B", "-u", "-X", "utf8", str(self.sources.host_path),
             "--internal-recovery", case.attempt_id, "--case", case.case.name,
             "--manager-pid", str(os.getpid()), "--manager-created", str(self.sources.authority_created),
             "--contract-sha256", self.sources.contract_sha256) + deadline_arguments(self.api.budget))
        try:
            child.input_write.close()
            child.resume()
            recovered = child.finish()
        finally:
            child.close()
        need(recovered["exit"] == 0 and recovered["stdout_eof"] and recovered["stderr_eof"] and
             not recovered["stderr_hex"] and recovered["handles_closed"], "CC02_REBUILT_RECOVERY_TERMINAL")
        witness = json.loads(bytes.fromhex(recovered["stdout_hex"]))
        need(witness["attempt_id"] == case.attempt_id and witness["case"] == case.case.name and
             witness["file_identity"] == case.publication["identity"] and witness["reader_closed"] is True and
             digest(bytes.fromhex(witness["raw_hex"])) == case.case.policy_sha256,
             "CC02_REBUILT_ORIGINAL_BYTES")
        case.recovery = witness | {"p_original_terminal": final_identity,
                                    "p_peak": self.api.peak(case.child), "recovery_process": recovered}
        self.all_children.append(case.recovery)
        case.child.close(tail=True)
        case.child = None
        return {key: case.recovery[key] for key in ("file_identity", "raw_hex", "selected_ns", "reader_closed")}


def parse_internal_arguments(argv: list[str]) -> dict:
    need(len(argv) % 2 == 0, "CC02_INTERNAL_ARGUMENT_PAIRS")
    allowed = {"--internal-writer", "--internal-recovery", "--internal-case", "--case",
               "--manager-pid", "--manager-created", "--pipe", "--manifest", "--manifest-sha256",
               "--contract-sha256", "--prepare-session", "--authority-sha256",
               "--run-session", "--observe-session", "--work-until", "--tail-until"}
    pairs = dict(zip(argv[::2], argv[1::2]))
    need(len(pairs) * 2 == len(argv) and set(pairs) <= allowed, "CC02_INTERNAL_ARGUMENT_KEYS")
    return pairs


def verify_manager(api: Win32, values: Mapping[str, str]) -> dict:
    pid = int(values["--manager-pid"])
    created = int(values["--manager-created"])
    api.budget.charge("open_original_manager_identity")
    with OwnedHandle(api, api.OpenProcess(0x1000, False, pid), "manager_identity") as process:
        facts = api.fingerprint(process, expected_pid=pid)
        token = api.token(process)
    need(facts["created"] == created and not facts["exited"] and not facts["in_job"] and
         Path(facts["image"]) == Path(sys.executable) and token["elevated"] == 1 and
         token["user_sid"] == OWNER_SID and not token["appcontainer"], "CC02_ACTUAL_MANAGEMENT_ORIGIN")
    return facts


def verify_console(api: Win32, values: Mapping[str, str]) -> dict:
    pid = int(values["--manager-pid"])
    api.budget.charge("open_original_console_parent")
    with OwnedHandle(api, api.OpenProcess(0x1000, False, pid), "original_console_parent") as process:
        facts, token = api.fingerprint(process, expected_pid=pid), api.token(process)
    need(os.getppid() == pid and facts["created"] == int(values["--manager-created"]) and
         not facts["exited"] and not facts["in_job"] and
         Path(facts["image"]) == Path(r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe") and
         token["user_sid"] == OWNER_SID and token["elevated"] == 1 and token["type"] == 1,
         "CC02_ORIGINAL_CONSOLE_IDENTITY")
    return facts


def clock_domain_for(process: Mapping[str, object]) -> str:
    return digest(canonical([process["pid"], str(process["created"]),
                             str(process["image"]), "QPC_NS"]))[:32]


def read_record(api: Win32, directory: Path, name: str) -> tuple[dict, bytes, dict]:
    need(name in ("source_bindings", "grant", "manifest", "commit", "launch_approval", "launch_handoff",
                  "launch_ack", "bootstrap", "read_ack_wire", "allow_parse"), "CC02_REBUILD_RECORD_NAME")
    path = directory / name
    with api.open(path, 0x80020080, share=1) as handle:
        facts = api.identity(handle, path)
        descriptor = api.descriptor(handle)
        need(descriptor["owner"] == "S-1-5-32-544" and descriptor["protected"] and
             0 < facts["bytes"] <= 1066, "CC02_REBUILD_RECORD_PROTECTION")
        raw = api.read(handle, facts["bytes"] + 1)
        need(len(raw) == facts["bytes"] and api.identity(handle, path) == facts,
             "CC02_REBUILD_RECORD_EXACT_BYTES")
    if name in ("bootstrap", "read_ack_wire", "allow_parse"):
        need(len(raw) >= 4 and int.from_bytes(raw[:4], "little") == len(raw) - 4,
             "CC02_REBUILD_WIRE_FRAME")
        body = raw[4:]
    else:
        body = raw
    value = json.loads(body)
    need(canonical(value) == body, "CC02_REBUILD_CANONICAL_RECORD")
    return facts, raw, value


def internal_writer(values: Mapping[str, str]) -> int:
    attempt = values["--internal-writer"]
    need(re.fullmatch("[a-f0-9]{32}", attempt) is not None, "CC02_WRITER_ATTEMPT_NAME")
    api = Win32(new_budget(role="writer", shared=values))
    verified_admin(api, job_free=True)
    verify_manager(api, values)
    protocol = load_frozen_module(SOURCE_BASE / "run_cc02_pre_writer_recovery.py",
                                  SUPERVISOR_SHA, "_cc02_writer_protocol", api)
    case = protocol.CASES[values["--case"]]
    _, grant_raw, grant = read_record(api, ARCHIVE / "authority" / attempt, "grant")
    need(grant["attempt_id"] == attempt and grant["policy_path"] == case.policy_path and
         grant["profile_sha256"] == PROFILE_SHA and grant["access"] == "POLICY_ONLY" and
         int(grant["from_ns"]) <= moment_ns() < int(grant["until_ns"]), "CC02_WRITER_GRANT")
    api.budget.charge("writer_read_fixed_input", read=8)
    raw = os.read(0, 8)
    api.budget.charge("writer_input_eof", read=1)
    need(len(raw) == 7 and os.read(0, 1) == b"" and digest(raw) == case.policy_sha256,
         "CC02_WRITER_RAW_BINDING")
    path = ARCHIVE / "staging" / (attempt + ".raw")
    with api.open(path, 0x40020080, share=0, create=True, sddl=POLICY_SD) as output:
        before = api.identity(output, path)
        need(before["bytes"] == 0 and before["identity"][:16] == grant["directory_file_identity"][:16],
             "CC02_WRITER_NEW_SAME_VOLUME_OBJECT")
        api.write(output, raw)
        api.flush(output)
        after = api.identity(output, path)
        need(after["identity"] == before["identity"] and after["bytes"] == 7,
             "CC02_WRITER_EFFECT_READBACK")
    stdout_summary(api, {"case": case.name, "attempt_id": attempt,
        "file_identity": after["identity"], "bytes": 7, "sha256": digest(raw),
        "grant_sha256": digest(grant_raw), "flushed": True, "write_closed": True}, maximum=1024)
    return 0


def internal_recovery(values: Mapping[str, str]) -> int:
    attempt = values["--internal-recovery"]
    need(re.fullmatch("[a-f0-9]{32}", attempt) is not None, "CC02_RECOVERY_ATTEMPT_NAME")
    api = Win32(new_budget(role="recovery", shared=values))
    verified_admin(api, job_free=True)
    manager = verify_manager(api, values)
    protocol = load_frozen_module(SOURCE_BASE / "run_cc02_pre_writer_recovery.py",
                                  SUPERVISOR_SHA, "_cc02_recovery_protocol", api)
    case = protocol.CASES[values["--case"]]
    directory = ARCHIVE / "authority" / attempt
    names = ("source_bindings", "grant", "manifest", "commit", "launch_approval", "launch_handoff",
             "launch_ack", "bootstrap", "read_ack_wire", "allow_parse")
    recovered = {name: read_record(api, directory, name) for name in names}
    bindings = recovered["source_bindings"][2]
    _, host_raw = api.file_bytes(Path(__file__), 262144)
    with api.open(INTERPRETER, 0x20080, share=1) as interpreter:
        interpreter_id = api.identity(interpreter, INTERPRETER)["identity"]
    need(bindings == [DRIVER_SHA, SUPERVISOR_SHA, digest(host_raw), interpreter_id,
                      OWNER_SID, manager["pid"], str(manager["created"])],
         "CC02_REBUILT_HOST_AND_AUTHORITY_BINDINGS")
    _, grant_raw, grant = recovered["grant"]
    _, manifest_raw, manifest = recovered["manifest"]
    _, commit_raw, commit = recovered["commit"]
    _, launch_raw, launch = recovered["launch_approval"]
    _, handoff_raw, handoff = recovered["launch_handoff"]
    _, ack_raw, ack = recovered["launch_ack"]
    _, bootstrap_raw, bootstrap = recovered["bootstrap"]
    _, read_ack_raw, read_ack = recovered["read_ack_wire"]
    _, _, permit = recovered["allow_parse"]
    with api.open(ARCHIVE, 0x20080, directory=True, share=3) as archive:
        archive_id = api.identity(archive, ARCHIVE, directory=True)["identity"]
    need(grant["record"] == "bootstrap_grant_v1" and grant["attempt_id"] == attempt and
         grant["directory_file_identity"] == archive_id and grant["source_sha256"] == DRIVER_SHA and
         grant["profile_sha256"] == PROFILE_SHA and grant["policy_path"] == case.policy_path and
         grant["approval_path"] is None and grant["launch_authority"] is False,
         "CC02_RECOVERY_ORIGINAL_GRANT")
    need(grant["issuer"] == clock_domain_for(manager) and
         int(grant["from_ns"]) <= moment_ns() < int(grant["until_ns"]),
         "CC02_RECOVERY_LIVE_AUTHORITY_AND_WINDOW")
    need(manifest["attempt_id"] == attempt and manifest["source_file_identity"] == case.source_identity and
         manifest["exact_sha256"] == case.policy_sha256 and manifest["bytes"] == 7 and
         commit["grant_sha256"] == digest(grant_raw) and commit["manifest_sha256"] == digest(manifest_raw),
         "CC02_RECOVERY_MANIFEST_COMMIT")
    need(handoff["one_use_consumed"] is True and handoff["policy_commit_sha256"] == digest(commit_raw) and
         handoff["launch_approval_sha256"] == digest(launch_raw) and handoff["grant_sha256"] == digest(grant_raw) and
         ack["handoff_sha256"] == digest(handoff_raw) and bootstrap["launch_ack_sha256"] == digest(ack_raw),
         "CC02_RECOVERY_DURABLE_ONE_USE_CHAIN")
    need(read_ack["attempt_id"] == attempt and read_ack["policy_commit_sha256"] == digest(commit_raw) and
         read_ack["pid"] == ack["pid"] and read_ack["created_filetime"] == int(ack["creation_ticks"]) and
         read_ack["challenge"] == bootstrap["challenge"] and permit["decision"] == "ALLOW_PARSE" and
         permit["read_frame_sha256"] == digest(read_ack_raw), "CC02_RECOVERY_REAL_READ_AND_PERMIT")
    scope = canonical({"record": "cc02_post_commit_launch_scope_v1", "case": case.name,
        "attempt_id": attempt, "contract_sha256": values.get("--contract-sha256", ""),
        "grant_sha256": digest(grant_raw), "policy_commit_sha256": digest(commit_raw),
        "commit_confirmed_ns": launch["commit_ns"], "run_id": None, "runs": 1, "automatic_reruns": 0})
    need(launch["runs"] == 1 and launch["automatic_reruns"] == 0 and
         launch["scope_sha256"] == bootstrap["scope_sha256"] == digest(scope) and
         int(launch["commit_ns"]) < int(launch["received_ns"]) < int(grant["until_ns"]),
         "CC02_RECOVERY_L_BINDING")
    selected = moment_ns()
    facts, raw = api.file_bytes(ARCHIVE / "published" / attempt / "policy.raw", 7,
                                 expected_id=manifest["archive_file_identity"])
    need(len(raw) == 7 and raw.hex() == read_ack["raw_hex"] and digest(raw) == case.policy_sha256 and
         read_ack["raw_sha256"] == case.policy_sha256 and bootstrap["policy_sha256"] == case.policy_sha256,
         "CC02_RECOVERY_SAME_ACTUAL_BYTES")
    stdout_summary(api, {"case": case.name, "attempt_id": attempt,
        "file_identity": facts["identity"], "raw_hex": raw.hex(), "selected_ns": str(selected),
        "reader_closed": True, "durable_records_verified": len(names)}, maximum=1024)
    return 0


def source_context_dict(sources: QualifiedSources) -> dict:
    return {name: str(getattr(sources, name)) if isinstance(getattr(sources, name), Path)
            else getattr(sources, name) for name in sources.__dataclass_fields__}


def source_context(value: dict) -> QualifiedSources:
    need(set(value) == set(QualifiedSources.__dataclass_fields__), "CC02_SOURCE_CONTEXT_FIELDS")
    arguments = dict(value)
    for name in ("host_path", "supervisor_path", "driver_path", "interpreter_path"):
        arguments[name] = Path(arguments[name])
    if arguments["audit_directory"] is not None:
        arguments["audit_directory"] = Path(arguments["audit_directory"])
    return QualifiedSources(**arguments)


def write_artifact(api: Win32, path: Path, raw: bytes, *, maximum: int = SESSION_EVIDENCE_CAP) -> dict:
    need(path.is_relative_to(ARCHIVE) and len(raw) <= maximum, "CC02_EVIDENCE_ARTIFACT_SCOPE")
    with api.open(path, 0xc0020080, create=True, sddl=PRIVATE_SD, share=1) as handle:
        facts = api.identity(handle, path)
        for offset in range(0, len(raw), 4096):
            api.write(handle, raw[offset:offset + 4096])
        api.flush(handle)
    after, returned = api.file_bytes(path, len(raw), expected_id=facts["identity"])
    need(returned == raw, "CC02_ARTIFACT_READBACK")
    return {"path": str(path), "identity": after["identity"], "bytes": len(raw), "sha256": digest(raw)}


def stdout_summary(api: Win32, value: dict, *, maximum: int = 4096) -> None:
    before = api.budget.snapshot()
    result = value | {"counter_before_final_stdout": before,
                      "final_stdout_delta": {"calls": 1, "write_bytes": 0}}
    for _ in range(4):
        raw = canonical(result)
        if result["final_stdout_delta"]["write_bytes"] == len(raw):
            break
        result["final_stdout_delta"]["write_bytes"] = len(raw)
    raw = canonical(result)
    need(len(raw) <= maximum and len(raw) == result["final_stdout_delta"]["write_bytes"],
         "CC02_FINAL_SUMMARY_BOUND")
    api.budget.charge("final_original_stdout", write=len(raw), tail=True)
    need(os.write(1, raw) == len(raw), "CC02_FINAL_STDOUT_EFFECT")


def internal_case(values: Mapping[str, str]) -> int:
    api = Win32(new_budget(role="case", shared=values))
    verified_admin(api, job_free=True)
    manager = verify_manager(api, values)
    case_name = values["--internal-case"]
    need(case_name in ("CASE_A", "CASE_B"), "CC02_SELECTED_CASE")
    channel = named_client(api, values["--pipe"])
    host = None
    outcome = None
    artifacts = []
    sources = None
    try:
        api.budget.charge("open_service_hello_identity")
        with OwnedHandle(api, api.OpenProcess(0x1000, False, os.getpid()), "hello_self") as actual_self:
            hello_created = api.fingerprint(actual_self)["created"]
        api.write(channel, wire({"sequence": 0, "action": "hello", "value": {
            "case": case_name, "pid": os.getpid(), "created": str(hello_created)}}))
        hello = receive_frame(api, channel)
        need(hello.get("sequence") == 0 and hello.get("action") == "hello" and
             hello.get("status") == "CONFIRMED", "CC02_AUTHORITY_HELLO")
        sources = source_context(hello["value"]["sources"])
        need(sources.authority_pid == manager["pid"] and sources.authority_created == manager["created"] and
             sources.clock_domain == clock_domain_for(manager) and Path(__file__) == sources.host_path,
             "CC02_CURRENT_HOST_SOURCE_CONTEXT")
        result, host = run_authorized_case(case_name, api=api, sources=sources, authority_handle=channel)
        need(result.child.exit_code == 1 and result.child.approval_state == "UNREAD" and
             result.confirmed_stages[-1] == "independent_recovery_confirmed", "CC02_CASE_ACCEPTANCE")
        output = result.child.stdout
        error = result.child.stderr
        artifacts.append(write_artifact(api, host.paths["authority"] / "p.stdout.raw", output))
        artifacts.append(write_artifact(api, host.paths["authority"] / "p.stderr.raw", error))
        terminal = {key: value for key, value in host.records["p_terminal"].items()
                    if key not in ("stdout_hex", "stderr_hex")}
        terminal["streams"] = list(artifacts)
        actions = host.records["admission_actions"]
        evidence = {"case": case_name, "attempt_id": result.attempt_id,
            "archive_identity": result.archive_identity, "original_hex": result.original.hex(),
            "stages": result.confirmed_stages, "p_identity_and_terminal": terminal,
            "p_before_resume": host.records["p_before_resume"],
            "p_waiting_threads": host.records["p_waiting_thread_observations"],
            "refusal": host.records["p_original_refusal"],
            "admission_actions": {"columns": ["action", "requested_bytes", "selected_ns"],
                "rows": [[row[key] for key in ("action", "requested_bytes", "selected_ns")] for row in actions]},
            "counter_before_evidence": api.budget.snapshot(), "request_account_before_evidence": api.budget.request_account()}
        artifacts.append(write_artifact(api, host.paths["authority"] / "s.case_evidence.json",
            bounded_canonical(evidence, CASE_EVIDENCE_CAP), maximum=CASE_EVIDENCE_CAP))
        outcome = {"state": "PASS", "case": case_name, "attempt_id": result.attempt_id,
                   "archive_identity": result.archive_identity, "original_hex": result.original.hex(),
                   "stages": result.confirmed_stages, "artifacts": artifacts}
        host.authority.request("complete", {"attempt_id": result.attempt_id,
            "original_hex": result.original.hex(), "stages": list(result.confirmed_stages),
            "artifacts": artifacts})
    except BaseException as error:
        api.budget.cleanup = True
        host = host or getattr(error, "cc02_host", None)
        failure = traceback.format_exc().encode("utf-8")
        directory = host.paths.get("authority") if host is not None else None
        if directory is None and sources is not None:
            directory = sources.audit_directory
        if directory is not None:
            artifacts.append(write_artifact(api, directory / (case_name + ".s.failure.raw"), failure, maximum=16 << 10))
            if host is not None and host.running_child is not None:
                observed = {key: value for key, value in host.records.items()
                            if key.startswith("p_") or key == "admission_actions"}
                detail = {"child": host.running_child.failure_evidence(), "observed": observed,
                          "counter": api.budget.snapshot(), "request_account": api.budget.request_account()}
                artifacts.append(write_artifact(api, directory / (case_name + ".s.failure.json"),
                    bounded_canonical(detail, 32 << 10), maximum=32 << 10))
        outcome = {"state": "UNKNOWN", "case": case_name, "issue": type(error).__name__,
                   "artifacts": artifacts}
    finally:
        channel.close(tail=True)
    need(api.budget.live_handles == 0 and not api.budget.retained, "CC02_SERVICE_RESOURCE_RELEASE")
    stdout_summary(api, outcome)
    return 0 if outcome["state"] == "PASS" else 2


def pin_parent_chain(api: Win32, path: Path) -> list[OwnedHandle]:
    need(path.is_absolute(), "CC02_ABSOLUTE_SOURCE_CHAIN")
    held = []
    try:
        for directory in reversed(path.parents):
            handle = api.open(directory, 0x20080, directory=True, share=3)
            held.append(handle)
            api.identity(handle, directory, directory=True)
        return held
    except BaseException:
        for handle in reversed(held):
            handle.close(tail=True)
        raise


def ordinary_access_evidence(api: Win32, path: Path, ordinary: OwnedHandle, *, directory: bool,
                             expected_identity: str | None = None) -> dict:
    with api.open(path, 0x20080, directory=directory, share=3) as handle:
        facts = api.identity(handle, path, directory=directory)
        descriptor = api.descriptor(handle)
        granted = api.allowed_mask(descriptor["raw"], ordinary)
    if expected_identity is not None:
        need(facts["identity"] == expected_identity, "CC02_STORAGE_IDENTITY")
    forbidden = 0x000d0116 | (0x40 if directory else 0)
    need(granted & forbidden == 0, "CC02_ORDINARY_WRITER_NOT_EXCLUDED")
    return {"path": str(path), "identity": facts["identity"], "ordinary_maximum_access": granted,
            "owner": descriptor["owner"], "protected": descriptor["protected"],
            "descriptor_sha256": descriptor["sha256"]}


def establish_formal_root(api: Win32, creator: dict) -> tuple[str, list[dict]]:
    observations = []
    with api.linked_ordinary_token() as ordinary:
        with api.open(ARCHIVE.parent, 0x20080, directory=True, share=3) as drive:
            parent_descriptor = api.descriptor(drive)
            parent_mask = api.allowed_mask(parent_descriptor["raw"], ordinary)
            need(parent_mask & (0x40 | 0x40000 | 0x80000) == 0 and
                 parent_descriptor["owner"] in ("S-1-5-18", "S-1-5-32-544"),
                 "CC02_FORMAL_PARENT_RETENTION")
        if not api.exists(ARCHIVE):
            api.create_directory(ARCHIVE, DIRECTORY_SD)
            with api.open(ARCHIVE, 0x20080, directory=True, share=3) as root_handle:
                facts = api.identity(root_handle, ARCHIVE, directory=True)
                descriptor = api.descriptor(root_handle)
                need(descriptor["owner"] == "S-1-5-32-544" and descriptor["protected"],
                     "CC02_FORMAL_ROOT_CREATED_PROTECTED")
            foundation = {"schema": "cc02-protected-foundation-v1", "root_identity": facts["identity"],
                          "created_protected": True, "creator": creator,
                          "initial_descriptor_sha256": descriptor["sha256"]}
            api.persist(ARCHIVE / "foundation.json", canonical(foundation), PRIVATE_SD)
        else:
            _, foundation_raw = api.file_bytes(ARCHIVE / "foundation.json", 4096)
            foundation = json.loads(foundation_raw)
            need(foundation.get("schema") == "cc02-protected-foundation-v1" and
                 foundation.get("created_protected") is True, "CC02_EXISTING_FOUNDATION_UNQUALIFIED")
        archive_id = foundation["root_identity"]
        root_observation = ordinary_access_evidence(api, ARCHIVE, ordinary, directory=True,
                                                    expected_identity=archive_id)
        need(root_observation["owner"] == "S-1-5-32-544" and root_observation["protected"],
             "CC02_FORMAL_ROOT_RETENTION")
        observations.append(root_observation)
        for name in ("authority", "published", "staging", "code", "audit"):
            path = ARCHIVE / name
            if not api.exists(path):
                api.create_directory(path, RUNTIME_DIRECTORY_SD if name == "code" else DIRECTORY_SD)
            observations.append(ordinary_access_evidence(api, path, ordinary, directory=True))
    return archive_id, observations


def establish_code_root(api: Win32, creator: dict) -> dict:
    with api.linked_ordinary_token() as ordinary:
        with api.open(CODE_ROOT.parent, 0x20080, directory=True, share=3) as parent:
            descriptor = api.descriptor(parent)
            need(api.allowed_mask(descriptor["raw"], ordinary) & 0xc0040 == 0 and
                 descriptor["owner"] in ("S-1-5-18", "S-1-5-32-544"), "CC02_CODE_PARENT_RETENTION")
        if not api.exists(CODE_ROOT):
            api.create_directory(CODE_ROOT, RUNTIME_DIRECTORY_SD)
            with api.open(CODE_ROOT, 0x20080, directory=True, share=3) as root:
                facts = api.identity(root, CODE_ROOT, directory=True)
            foundation = {"schema": "cc02-protected-code-foundation-v1", "identity": facts["identity"],
                          "created_protected": True, "creator": creator}
            api.persist(CODE_ROOT / "foundation.json", canonical(foundation), PRIVATE_SD)
        else:
            _, raw = api.file_bytes(CODE_ROOT / "foundation.json", 4096)
            foundation = json.loads(raw)
            need(foundation["schema"] == "cc02-protected-code-foundation-v1" and
                 foundation["created_protected"] is True, "CC02_EXISTING_CODE_FOUNDATION")
        observation = ordinary_access_evidence(api, CODE_ROOT, ordinary, directory=True,
                                                expected_identity=foundation["identity"])
        need(observation["owner"] == "S-1-5-32-544" and observation["protected"], "CC02_CODE_ROOT_OWNER")
        return observation


def prepare_frozen_session(provenance_path: Path, expected_sha: str) -> dict:
    """Prepare a concrete source bundle under the delegated administrator role."""
    api = Win32(new_budget())
    identity = verified_admin(api, job_free=False)
    need(provenance_path.is_relative_to(RESEARCH), "CC02_RESEARCH_AUTHORITY_ORIGIN")
    _, provenance = api.file_bytes(provenance_path, 8192)
    need(digest(provenance) == expected_sha, "CC02_DELEGATION_ORIGINAL_DIGEST")
    delegation = json.loads(provenance)
    need(delegation.get("schema") == "cc02-formal-session-delegation-v1" and
         delegation.get("account_sid") == OWNER_SID and delegation.get("cases") == ["CASE_A", "CASE_B"] and
         delegation.get("standing_authorization") is True, "CC02_DELEGATED_SESSION_SCOPE")
    api.budget.charge("resolve_preparation_source_path", calls=8, read=2048)
    original_host = Path(__file__).resolve(strict=True)
    _, host_raw = api.file_bytes(original_host, 262144)
    host_sha = digest(host_raw)
    need(delegation.get("host_sha256") == host_sha and
         delegation.get("driver_sha256") == DRIVER_SHA and
         delegation.get("supervisor_sha256") == SUPERVISOR_SHA,
         "CC02_DELEGATED_EXACT_SOURCE_SCOPE")
    contract = {"protocol": "CC02-POLICY-ONLY-A-B-v1", "profile_sha256": PROFILE_SHA,
                "driver_sha256": DRIVER_SHA, "supervisor_sha256": SUPERVISOR_SHA,
                "host_sha256": host_sha, "resources": default_limits(), "authority_sha256": expected_sha}
    contract_sha = digest(canonical(contract))
    directory = Path(delegation.get("reuse_source_directory", str(SOURCE_BASE)))
    need(directory == SOURCE_BASE,
         "CC02_IMMUTABLE_SOURCE_DIRECTORY")
    need(not api.exists(ARCHIVE), "CC02_NEW_SESSION_ROOT_MUST_BE_ABSENT")
    archive_id, protections = establish_formal_root(api, identity)
    code_protection = establish_code_root(api, identity)
    source_specs = ((PROJECT / "tests" / "test_cc02_pre_writer_recovery_driver.py", DRIVER_SHA),
                    (PROJECT / "scripts" / "run_cc02_pre_writer_recovery.py", SUPERVISOR_SHA),
                    (original_host, host_sha))
    if not api.exists(directory):
        api.create_directory(directory, RUNTIME_DIRECTORY_SD)
    source_rows = []
    for original, expected in source_specs:
        target = CODE_ROOT / host_leaf(host_sha) if original == original_host else directory / original.name
        if api.exists(target):
            pin, row = hash_and_pin(api, target, expected)
            descriptor = api.descriptor(pin)
            need(descriptor["owner"] == "S-1-5-32-544" and descriptor["protected"],
                 "CC02_REUSED_IMMUTABLE_SOURCE")
            pin.close()
            source_rows.append(row)
        else:
            source_rows.append(copy_source_once(api, original, target, expected))
    if not api.exists(ARCHIVE / "audit" / contract_sha[:32]):
        api.create_directory(ARCHIVE / "audit" / contract_sha[:32], PRIVATE_SD)
    session_id = os.urandom(16).hex()
    audit_directory = ARCHIVE / "audit" / contract_sha[:32] / session_id
    api.create_directory(audit_directory, PRIVATE_SD)
    interpreter_sources = []
    for source in (INTERPRETER, INTERPRETER.with_name("python314.dll")):
        pin, row = hash_and_pin(api, source)
        descriptor = api.descriptor(pin)
        need(descriptor["owner"] == "S-1-5-18", "CC02_PREPARED_SYSTEM_INTERPRETER_OWNER")
        pin.close()
        interpreter_sources.append(row)
    manifest = {"schema": "cc02-formal-session-manifest-v1", "contract": contract,
                "contract_sha256": contract_sha, "source_directory": str(directory), "code_input_root": str(CODE_ROOT),
                "sources": source_rows, "authority_provenance": delegation,
                "authority_sha256": expected_sha, "prepared_by": identity,
                "archive_identity": archive_id, "interpreter": str(INTERPRETER),
                "interpreter_sources": interpreter_sources,
                "session_id": session_id, "audit_directory": str(audit_directory),
                "prepared_ns": str(moment_ns()), "resources": default_limits()}
    path = CODE_ROOT / ("session_" + session_id + ".json")
    receipt = api.persist(path, canonical(manifest), CODE_SD)
    artifact = write_artifact(api, audit_directory / "preparation.json",
        canonical({"manifest_path": str(path), "manifest_sha256": digest(canonical(manifest)),
                   "protections": protections, "code_input_protection": code_protection,
                   "counter_before_artifact": api.budget.snapshot()}))
    need(api.budget.live_handles == 0, "CC02_PREPARATION_HANDLE_RELEASE")
    return {"manifest": str(path), "manifest_sha256": digest(canonical(manifest)),
            "manifest_identity": receipt["identity"], "host": str(CODE_ROOT / host_leaf(host_sha)),
            "host_sha256": host_sha, "contract_sha256": contract_sha, "preparation": artifact,
            "counter": api.budget.snapshot()}


def frozen_sources(api: Win32, manifest: dict, actual_self: dict) -> tuple[QualifiedSources, list[OwnedHandle], list[dict]]:
    contract = manifest["contract"]
    directory = Path(manifest["source_directory"])
    contract_sha = digest(canonical(contract))
    need(contract_sha == manifest["contract_sha256"] and directory == SOURCE_BASE and
         Path(manifest["code_input_root"]) == CODE_ROOT and
         contract["driver_sha256"] == DRIVER_SHA and contract["supervisor_sha256"] == SUPERVISOR_SHA and
         contract["profile_sha256"] == PROFILE_SHA, "CC02_FROZEN_SESSION_CONTRACT")
    wanted = {str(directory / "test_cc02_pre_writer_recovery_driver.py"): DRIVER_SHA,
              str(directory / "run_cc02_pre_writer_recovery.py"): SUPERVISOR_SHA,
              str(CODE_ROOT / host_leaf(contract["host_sha256"])): contract["host_sha256"]}
    need(len(manifest["sources"]) == 3 and {row["path"]: row["sha256"] for row in manifest["sources"]} == wanted,
         "CC02_EXACT_FROZEN_SOURCE_SET")
    held = pin_parent_chain(api, CODE_ROOT / host_leaf(contract["host_sha256"]))
    held.extend(pin_parent_chain(api, SOURCE_BASE / "test_cc02_pre_writer_recovery_driver.py"))
    census = []
    try:
        for row in manifest["sources"]:
            pin, facts = hash_and_pin(api, Path(row["path"]), row["sha256"])
            held.append(pin)
            need(facts["identity"] == row["identity"] and facts["bytes"] == row["bytes"],
                 "CC02_FROZEN_SOURCE_OBJECT")
            descriptor = api.descriptor(pin)
            need(descriptor["owner"] == "S-1-5-32-544" and descriptor["protected"],
                 "CC02_FROZEN_SOURCE_DACL")
            with api.linked_ordinary_token() as subject:
                access = api.allowed_mask(descriptor["raw"], subject)
            need(access & 0x000d0116 == 0, "CC02_CODE_INPUT_ORDINARY_WRITE")
            facts.update(owner=descriptor["owner"], ordinary_maximum_access=access)
            census.append(facts)
        driver = load_frozen_module(SOURCE_BASE / "test_cc02_pre_writer_recovery_driver.py",
                                    DRIVER_SHA, "_cc02_source_import_preflight", api)
        driver.runtime()
        driver.parser()
        runtime_paths = {INTERPRETER, INTERPRETER.with_name("python314.dll")}
        expected_runtime = {row["path"]: row for row in manifest["interpreter_sources"]}
        need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode and
             all(Path(name).is_absolute() and Path(name).is_relative_to(INTERPRETER.parent) for name in sys.path),
             "CC02_ISOLATED_RUNTIME_SEARCH_PATH")
        api.budget.charge("open_actual_runtime_module_inventory")
        with OwnedHandle(api, api.OpenProcess(0x410, False, os.getpid()), "actual_runtime_modules") as process:
            native_paths = api.module_paths(process)
        for path in native_paths:
            need(path.is_relative_to(INTERPRETER.parent) or path.is_relative_to(Path(r"C:\Windows")),
                 "CC02_NATIVE_MODULE_PROVIDER")
            if path.is_relative_to(INTERPRETER.parent):
                runtime_paths.add(path)
        for module in tuple(sys.modules.values()):
            origin = getattr(module, "__file__", None)
            cached = getattr(module, "__cached__", None)
            for name in (origin, cached):
                if name is not None:
                    path = Path(name)
                    if path.is_absolute() and path.is_relative_to(INTERPRETER.parent) and api.is_file(path):
                        runtime_paths.add(path)
        with api.linked_ordinary_token() as ordinary:
            for path in sorted(runtime_paths):
                pin, facts = hash_and_pin(api, path)
                held.append(pin)
                if str(path) in expected_runtime:
                    expected = expected_runtime[str(path)]
                    need(all(facts[key] == expected[key] for key in ("identity", "bytes", "sha256")),
                         "CC02_RUNTIME_PREPARATION_CONTINUITY")
                descriptor = api.descriptor(pin)
                granted = api.allowed_mask(descriptor["raw"], ordinary)
                need(descriptor["owner"] in ("S-1-5-18", "S-1-5-32-544") and
                     granted & 0x000d0116 == 0, "CC02_SYSTEM_RUNTIME_SOURCE_RIGHTS")
                facts["ordinary_maximum_access"] = granted
                facts["owner"] = descriptor["owner"]
                census.append(facts)
            for path in native_paths:
                if path.is_relative_to(INTERPRETER.parent):
                    continue
                handle = api.open(path, 0x20080, share=1)
                held.append(handle)
                facts = api.identity(handle, path, require_unique_link=False)
                descriptor = api.descriptor(handle)
                granted = api.allowed_mask(descriptor["raw"], ordinary)
                need(descriptor["owner"] in ("S-1-5-18", "S-1-5-32-544", TRUSTED_INSTALLER_SID) and
                     granted & 0x000d0116 == 0, "CC02_OS_MODULE_PROVIDER_RIGHTS")
                census.append({"path": str(path), **facts, "owner": descriptor["owner"],
                    "ordinary_maximum_access": granted, "source_kind": "TRUSTED_OS_METADATA_PIN"})
            root_observation = ordinary_access_evidence(api, ARCHIVE, ordinary, directory=True,
                                                        expected_identity=manifest["archive_identity"])
        need(root_observation["owner"] == "S-1-5-32-544" and root_observation["protected"],
             "CC02_FROZEN_ROOT_OWNER")
        interpreter = next(row for row in census if Path(row["path"]) == INTERPRETER)
        process = actual_self["process"]
        sources = QualifiedSources(CODE_ROOT / host_leaf(contract["host_sha256"]), contract["host_sha256"],
            directory / "run_cc02_pre_writer_recovery.py", directory / "test_cc02_pre_writer_recovery_driver.py",
            INTERPRETER, interpreter["identity"], manifest["archive_identity"],
            os.getpid(), process["created"], process["image"], manifest["authority_sha256"],
            clock_domain_for(process), contract_sha, Path(manifest["audit_directory"]))
        return sources, held, census
    except BaseException:
        for handle in reversed(held):
            handle.close(tail=True)
        raise


def supervise_case(authority: DurableAuthority, case_name: str) -> dict:
    api = authority.api
    authority.active_case = case_name
    name = "cc02-formal-" + os.urandom(16).hex()
    server = named_server(api, name)
    service = None
    frames = []
    sequence = 0
    completed = False
    try:
        sources = authority.sources
        service = OriginalProcess(api, Path(sys.executable),
            ("-I", "-S", "-B", "-u", "-X", "utf8", str(sources.host_path),
             "--internal-case", case_name, "--pipe", name,
             "--manager-pid", str(os.getpid()), "--manager-created", str(sources.authority_created)) +
            deadline_arguments(api.budget))
        authority.active_service = service
        service.input_write.close()
        service.resume()
        while True:
            api.budget.charge("ConnectNamedPipe_actual_service")
            connected = api.ConnectNamedPipe(server.value, None)
            error = ctypes.get_last_error()
            if connected or error == ERROR_PIPE_CONNECTED:
                break
            need(error == 536 and not api.wait(service.process, 0), "CC02_SERVICE_PIPE_CONNECTION")
            time.sleep(min(0.025, remaining_seconds(api.budget)))
        pipe_mode = wintypes.DWORD(0)
        api.budget.charge("SetNamedPipeHandleState_connected_byte_wait")
        api.win(api.SetNamedPipeHandleState(server.value, ctypes.byref(pipe_mode), None, None),
                "connected byte wait mode")
        client_pid = wintypes.DWORD()
        api.budget.charge("GetNamedPipeClientProcessId", read=4)
        api.win(api.GetNamedPipeClientProcessId(server.value, ctypes.byref(client_pid)), "actual service pipe peer")
        need(client_pid.value == service.pid, "CC02_SERVICE_ORIGINAL_PEER")
        hello = receive_frame(api, server)
        need(hello.get("sequence") == 0 and hello.get("action") == "hello" and
             hello["value"]["case"] == case_name and hello["value"]["pid"] == service.pid and
             int(hello["value"]["created"]) == service.created, "CC02_LIVE_SERVICE_HELLO")
        api.write(server, wire({"sequence": 0, "action": "hello", "status": "CONFIRMED",
            "value": {"sources": source_context_dict(sources)}}))
        while not completed:
            request = receive_frame(api, server)
            sequence += 1
            need(request.get("sequence") == sequence and type(request.get("value")) is dict,
                 "CC02_AUTHORITY_REQUEST_SEQUENCE")
            action, value = request.get("action"), request["value"]
            frame = {"request": request, "response": None}
            frames.append(frame)
            if action == "complete":
                selected = authority.select(value)
                need(selected.recovery is not None and value["original_hex"] == selected.recovery["raw_hex"] and
                     value["stages"][-1] == "independent_recovery_confirmed" and
                     selected.metadata_envelope is not None and
                     selected.metadata_used <= selected.metadata_envelope["bytes"] <= 4096,
                     "CC02_REAL_CASE_COMPLETION")
                answer = {"accepted": True}
                completed = True
            else:
                need(action in ("grant", "stage", "publish", "persist", "post_commit_launch", "adopt_p", "recover"),
                     "CC02_AUTHORITY_ACTION_ALLOWLIST")
                answer = getattr(authority, action)(value)
            response = {"sequence": sequence, "action": action, "status": "CONFIRMED", "value": answer}
            frame["response"] = response
            api.write(server, wire(response))
        server.close(tail=True)
        result = service.finish()
        need(result["exit"] == 0 and not result["stderr_hex"] and result["handles_closed"],
             "CC02_ORIGINAL_SERVICE_TERMINAL")
        report = json.loads(bytes.fromhex(result["stdout_hex"]))
        need(report["state"] == "PASS" and report["case"] == case_name and
             report["counter_before_final_stdout"]["live_handles"] == 0,
             "CC02_ORIGINAL_SERVICE_ACCEPTANCE")
        return {"case": case_name, "result": report, "service": result,
                "attempt_id": report["attempt_id"], "authority_frames": frames}
    except BaseException:
        server.close(tail=True)
        if service is not None:
            try:
                service.finish(maximum_wait_ms=3000)
            except BaseException:
                pass
            service.close()
            authority.failed_services.append({"case": case_name, "service": service.failure_evidence(),
                                               "authority_frames": frames})
        raise
    finally:
        server.close(tail=True)
        if service is not None:
            service.close()
        authority.active_service = None


def run_frozen_session(manifest_path: Path, expected_sha: str, parent: Mapping[str, str]) -> int:
    api = Win32(new_budget(role="manager", shared=parent))
    actual = verified_admin(api, job_free=True)
    observer = verify_manager(api, parent)
    need(manifest_path.is_relative_to(CODE_ROOT), "CC02_FROZEN_MANIFEST_LOCATION")
    _, raw = api.file_bytes(manifest_path, 8192)
    need(digest(raw) == expected_sha, "CC02_FROZEN_MANIFEST_DIGEST")
    manifest = json.loads(raw)
    need(manifest["schema"] == "cc02-formal-session-manifest-v1" and
         canonical(manifest["resources"]) == canonical(default_limits()), "CC02_FROZEN_LIMITS")
    sources, held, census = frozen_sources(api, manifest, actual)
    need(Path(__file__) == sources.host_path and re.fullmatch("[a-f0-9]{32}", manifest["session_id"]) is not None,
         "CC02_ACTUAL_FROZEN_HOST_ENTRY")
    authority = None
    results = []
    issues = []
    audit_dir = ARCHIVE / "audit" / sources.contract_sha256[:32] / manifest["session_id"]
    need(Path(manifest["audit_directory"]) == audit_dir and not api.exists(audit_dir / "formal_session.json"),
         "CC02_DURABLE_SESSION_NOT_REPLAYED")
    _, epoch_raw = api.file_bytes(audit_dir / "observer.consumed", 4096)
    epoch = json.loads(epoch_raw)
    need(epoch["manifest_sha256"] == expected_sha and epoch["observer"]["pid"] == observer["pid"] and
         epoch["observer"]["created"] == observer["created"] and
         epoch["work_until_ns"] == str(api.budget.work_until_ns) and
         epoch["tail_until_ns"] == str(api.budget.tail_until_ns), "CC02_INDEPENDENT_OBSERVER_EPOCH")
    try:
        # An uncertain prior call leaves this durable name occupied, even if the
        # process dies before formal_session.json can be written.
        api.persist(audit_dir / "session.consumed", canonical({
            "schema": "cc02-formal-session-one-use-v1", "manifest_sha256": expected_sha,
            "session_id": manifest["session_id"], "manager": actual,
            "consumed_before_grant_ns": str(moment_ns()), "automatic_reruns": 0}), PRIVATE_SD)
        protocol = load_frozen_module(sources.supervisor_path, SUPERVISOR_SHA, "_cc02_authority_protocol", api)
        authority = DurableAuthority(api, sources, protocol, census, held)
        for name in ("CASE_A", "CASE_B"):
            results.append(supervise_case(authority, name))
        need(len(results) == 2 and all(row["result"]["state"] == "PASS" for row in results),
             "CC02_BOTH_REAL_CASES_REQUIRED")
    except BaseException as error:
        api.budget.cleanup = True
        issues.append({"kind": type(error).__name__, "traceback": traceback.format_exc()})
    finally:
        if authority is not None:
            for selected in authority.cases.values():
                if selected.child is not None and not selected.child.closed:
                    if not api.wait(selected.child, 0, tail=True):
                        api.budget.charge("stop_exact_adopted_P", tail=True)
                        api.win(api.TerminateProcess(selected.child.value, 254), "stop adopted original")
                        need(api.wait(selected.child, 5000, tail=True), "CC02_ADOPTED_P_STOP_UNKNOWN")
                    selected.child.close(tail=True)
            for handle in reversed(authority.additional_source_pins):
                handle.close(tail=True)
        for handle in reversed(held):
            handle.close(tail=True)
    complete = len(results) == 2 and not issues and not api.budget.retained
    usage = descendant_usage(authority, results) if complete else {"columns": list(USAGE_COLUMNS), "rows": []}
    evidence = {"schema": "cc02-formal-two-case-session-evidence-v2", "state": "CASES_COMPLETE" if complete else "UNKNOWN",
        "sources": source_context_dict(sources), "observer": observer,
        "source_census": compact_records(census), "cases": results, "issues": issues,
        "writer_processes": authority.all_writers if authority else [],
        "p_and_recovery_processes": authority.all_children if authority else [],
        "failed_services": authority.failed_services if authority else [],
        "metadata_bytes": {name: row.metadata_used for name, row in authority.case_by_name.items()} if authority else {},
        "metadata_envelopes": {name: row.metadata_envelope for name, row in authority.case_by_name.items()} if authority else {},
        "actual_p_module_sources": {name: row.native_modules for name, row in authority.case_by_name.items()} if authority else {},
        "descendant_usage": usage,
        "counter_before_evidence": api.budget.snapshot(), "request_account_before_evidence": api.budget.request_account()}
    final_evidence = bounded_canonical(evidence, SESSION_EVIDENCE_CAP)
    final_limits = api.budget.limits["R2"]["owners"]["manager"]
    # All case work and original-source releases precede this final report.
    # Reserve the complete write/readback/close and bounded final stdout before
    # creating its first byte; keep the shared tail deadline and owner limits.
    need(api.budget.tail_calls + 64 <= final_limits["tail_calls"] and
         api.budget.tail_read_requests + len(final_evidence) + 8192 <= final_limits["tail_read_bytes"] and
         api.budget.write_requests + api.budget.tail_write_requests + len(final_evidence) + 4096 <=
         final_limits["write_bytes"], "CC02_FINAL_REPORT_TAIL_RESERVATION")
    api.budget.cleanup = True
    artifact = write_artifact(api, audit_dir / "formal_session.json", final_evidence)
    need(api.budget.live_handles == 0 and not api.budget.retained, "CC02_ROOT_RESOURCE_RELEASE")
    stdout_summary(api, {"schema": "cc02-formal-two-case-session-result-v1",
        "state": "CASES_COMPLETE" if complete else "UNKNOWN", "cases": [row["result"]["case"] for row in results],
        "evidence": artifact, "metadata_bytes": evidence["metadata_bytes"],
        "descendant_usage": usage,
        "automatic_reruns": 0, "native_job_calls": 0})
    return 0 if complete else 2


def observe_frozen_session(manifest_path: Path, expected_sha: str, parent: Mapping[str, str]) -> int:
    """Independent owner of the original manager, its streams and terminal peak."""
    api = Win32(new_budget(role="observer", shared=parent))
    actual = verified_admin(api, job_free=True)
    console = verify_console(api, parent)
    need(manifest_path.parent == CODE_ROOT, "CC02_OBSERVER_MANIFEST_LOCATION")
    _, raw = api.file_bytes(manifest_path, 16384)
    need(digest(raw) == expected_sha, "CC02_OBSERVER_MANIFEST_SHA")
    manifest = json.loads(raw)
    contract = manifest["contract"]
    need(digest(canonical(contract)) == manifest["contract_sha256"] and
         canonical(manifest["resources"]) == canonical(default_limits()), "CC02_OBSERVER_RESOURCE_CONTRACT")
    proof = reservation_proof(default_limits())
    path = CODE_ROOT / host_leaf(contract["host_sha256"])
    need(Path(__file__) == path, "CC02_PROTECTED_OBSERVER_CODE")
    audit = Path(manifest["audit_directory"])
    need(audit == ARCHIVE / "audit" / manifest["contract_sha256"][:32] / manifest["session_id"],
         "CC02_OBSERVER_AUDIT_DIRECTORY")
    held, manager, result, summary, artifacts = [], None, None, None, []
    issues = []
    before = None
    try:
        pin, source = hash_and_pin(api, path, contract["host_sha256"])
        held.append(pin)
        descriptor = api.descriptor(pin)
        need(descriptor["owner"] == "S-1-5-32-544" and descriptor["protected"], "CC02_OBSERVER_SOURCE_PROTECTION")
        expected_runtime = {row["path"]: row for row in manifest["interpreter_sources"]}
        pin, executable = hash_and_pin(api, INTERPRETER, expected_runtime[str(INTERPRETER)]["sha256"])
        held.append(pin)
        need(executable["identity"] == expected_runtime[str(INTERPRETER)]["identity"], "CC02_OBSERVER_INTERPRETER_OBJECT")
        dll = INTERPRETER.with_name("python314.dll")
        pin = api.open(dll, 0x20080, share=1)
        held.append(pin)
        need(api.identity(pin, dll)["identity"] == expected_runtime[str(dll)]["identity"], "CC02_OBSERVER_RUNTIME_OBJECT")
        before = archive_inventory(api)
        need(before["bytes"] + RUNTIME_EVIDENCE_RESERVE <= api.budget.limits["R7"]["retained_bytes"],
             "CC02_COMPLETE_EVIDENCE_RESERVATION")
        epoch = {"schema": "cc02-independent-observer-epoch-v1", "observer": actual["process"],
            "manifest_sha256": expected_sha, "archive_before": before, "reservation": proof,
            "work_until_ns": str(api.budget.work_until_ns), "tail_until_ns": str(api.budget.tail_until_ns)}
        api.persist(audit / "observer.consumed", bounded_canonical(epoch, 4096), PRIVATE_SD)
        manager = OriginalProcess(api, INTERPRETER,
            ("-I", "-S", "-B", "-u", "-X", "utf8", str(path), "--run-session", str(manifest_path),
             "--manifest-sha256", expected_sha, "--manager-pid", str(os.getpid()),
             "--manager-created", str(actual["process"]["created"])) + deadline_arguments(api.budget))
        manager.input_write.close()
        manager.resume()
        result = manager.finish()
        need(result["exit"] == 0 and not result["stderr_hex"], "CC02_MANAGER_SUCCESSFUL_TERMINAL")
        summary = json.loads(bytes.fromhex(result["stdout_hex"]))
        need(summary["state"] == "CASES_COMPLETE" and summary["cases"] == ["CASE_A", "CASE_B"] and
             len(summary["descendant_usage"]["rows"]) == 8, "CC02_TWO_CASE_SOURCE_AND_USAGE")
    except BaseException:
        api.budget.cleanup = True
        issues.append(traceback.format_exc())
    finally:
        if manager is not None:
            manager.close()
            result = result or manager.failure_evidence()
        for pin in reversed(held):
            pin.close(tail=True)
    if result is not None:
        for lane in ("stdout", "stderr"):
            artifacts.append(write_artifact(api, audit / ("manager." + lane + ".raw"),
                bytes.fromhex(result[lane + "_hex"]), maximum=4096))
    clean = not issues and result is not None and not api.budget.retained and api.budget.live_handles == 0
    usage = measured_usage("manager", result, summary) if clean else None
    observed = {"schema": "cc02-independent-manager-terminal-observation-v1",
        "state": "CASES_COMPLETE_FINAL_ACCOUNT_PENDING" if clean else "UNKNOWN",
        "observer": actual, "console": console, "manager": {key: value for key, value in (result or {}).items()
                                      if key not in ("stdout_hex", "stderr_hex")},
        "manager_streams": artifacts, "manager_summary": summary, "manager_usage": usage,
        "reservation_proof": proof, "issues": issues, "counter_before_evidence": api.budget.snapshot(),
        "request_account_before_evidence": api.budget.request_account(),
        "top_console_terminal_and_peak": "REQUIRED_BEFORE_FINAL_ACCEPTANCE"}
    artifact = write_artifact(api, audit / "observer.json", bounded_canonical(observed, OBSERVER_EVIDENCE_CAP),
                              maximum=OBSERVER_EVIDENCE_CAP)
    if api.budget.cleanup:
        inventory = {"bytes_upper_bound": before["bytes"] + RUNTIME_EVIDENCE_RESERVE if before else None,
                     "basis": "PREPAID_COMPLETE_OUTPUT_ENVELOPE; exact failed-run census is post-run audit"}
        need(inventory["bytes_upper_bound"] is None or
             inventory["bytes_upper_bound"] <= api.budget.limits["R7"]["retained_bytes"],
             "CC02_FAILED_OUTPUT_ENVELOPE")
    else:
        inventory = archive_inventory(api)
        need(inventory["bytes"] + 12288 <= api.budget.limits["R7"]["retained_bytes"], "CC02_FINAL_CONSOLE_STORAGE_RESERVE")
    need(api.budget.live_handles == 0 and not api.budget.retained, "CC02_OBSERVER_RESOURCE_RELEASE")
    stdout_summary(api, {"schema": observed["schema"], "state": observed["state"], "evidence": artifact,
        "archive_after_observer": inventory, "console_tail_reserve": {"calls": 64, "read": 18 << 10, "write": 16 << 10}})
    return 0 if clean else 2




def main(argv: list[str] | None = None) -> int:
    values = parse_internal_arguments(list(sys.argv[1:] if argv is None else argv))
    modes = set(values) & {"--prepare-session", "--run-session", "--observe-session",
                          "--internal-writer", "--internal-recovery", "--internal-case"}
    need(len(modes) == 1, "CC02_SINGLE_ENTRY_MODE")
    if "--prepare-session" in modes:
        need(set(values) == {"--prepare-session", "--authority-sha256"}, "CC02_PREPARATION_ARGUMENTS")
        result = prepare_frozen_session(Path(values["--prepare-session"]), values["--authority-sha256"])
        raw = canonical({"schema": "cc02-formal-preparation-result-v1", "state": "PREPARED", **result})
        need(len(raw) <= 4096 and os.write(1, raw) == len(raw), "CC02_PREPARATION_STDOUT")
        return 0
    if "--run-session" in modes:
        need(set(values) == {"--run-session", "--manifest-sha256", "--manager-pid", "--manager-created",
                             "--work-until", "--tail-until"}, "CC02_SESSION_ARGUMENTS")
        return run_frozen_session(Path(values["--run-session"]), values["--manifest-sha256"], values)
    if "--observe-session" in modes:
        need(set(values) == {"--observe-session", "--manifest-sha256", "--manager-pid", "--manager-created",
                             "--work-until", "--tail-until"}, "CC02_OBSERVER_ARGUMENTS")
        return observe_frozen_session(Path(values["--observe-session"]), values["--manifest-sha256"], values)
    if "--internal-writer" in values:
        return internal_writer(values)
    if "--internal-recovery" in values:
        return internal_recovery(values)
    if "--internal-case" in values:
        return internal_case(values)
    raise HostRefusal("CC02_QUALIFIED_IN_PROCESS_OR_FROZEN_SESSION_ENTRY_REQUIRED")


if __name__ == "__main__":
    raise SystemExit(main())
