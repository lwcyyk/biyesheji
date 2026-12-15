"""Ordinary roles for the direct-console creation and query-only handoff control."""

import ctypes
from ctypes import wintypes
import json
import os
from pathlib import Path
import subprocess
import sys


FRAME_CAP = 4096
QUERY_WAIT = 0x101000
KERNEL = ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll", use_last_error=True)
NTDLL = ctypes.WinDLL(r"C:\Windows\System32\ntdll.dll")


def require(condition, issue):
    if not condition:
        raise ValueError(issue)


def bind(library, name, result, *arguments):
    fn = getattr(library, name)
    fn.restype, fn.argtypes = result, arguments
    return fn


handle = wintypes.HANDLE
number = wintypes.DWORD
pointer = ctypes.c_void_p
get_pid = bind(KERNEL, "GetProcessId", number, handle)
get_self = bind(KERNEL, "GetCurrentProcess", handle)
get_times = bind(KERNEL, "GetProcessTimes", wintypes.BOOL, handle, *([pointer] * 4))
wait = bind(KERNEL, "WaitForSingleObject", number, handle, number)
get_code = bind(KERNEL, "GetExitCodeProcess", wintypes.BOOL, handle, pointer)
close = bind(KERNEL, "CloseHandle", wintypes.BOOL, handle)
query_object = bind(NTDLL, "NtQueryObject", ctypes.c_long, handle, number, pointer, number, pointer)
get_handle_info = bind(KERNEL, "GetHandleInformation", wintypes.BOOL, handle, pointer)


def observe(original):
    times = [ctypes.c_ulonglong() for _ in range(4)]
    require(get_times(original, *(ctypes.byref(slot) for slot in times)), "ROLE_TIMES")
    pid = get_pid(original)
    require(pid > 0, "ROLE_PID")
    return {"pid": pid, "created": str(times[0].value), "exited": str(times[1].value)}


def emit(value):
    body = json.dumps(value, ensure_ascii=True, separators=(",", ":")).encode("ascii") + b"\n"
    require(len(body) <= FRAME_CAP, "ROLE_OUTPUT_WIDTH")
    require(sys.stdout.buffer.write(body) == len(body), "ROLE_OUTPUT_SHORT")
    sys.stdout.buffer.flush()


def receive():
    body = sys.stdin.buffer.readline(FRAME_CAP + 1)
    require(0 < len(body) <= FRAME_CAP and body.endswith(b"\n"), "ROLE_INPUT_WIDTH_OR_EOF")
    return json.loads(body)


def probe_parent(expected):
    parent = os.getppid()
    emit({"phase": "PARENT_PROBE", "parent": parent, "bound_console": expected, "pass": parent == expected})
    return 0 if parent == expected else 2


def child_scope(expected, role):
    require(os.getppid() == expected, "DIRECT_CONSOLE_REQUIRED")
    emit({"phase": "READY", "role": role, "parent": os.getppid(), "birth": observe(get_self())})
    if role == "broker":
        args = [sys.executable, "-I", "-S", "-B", "-u", "-X", "utf8", str(Path(__file__)), "leaf", str(expected)]
        with subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, creationflags=8) as leaf:
            stdout, stderr = leaf.communicate(timeout=5)
            result = json.loads(stdout)
            leaf._handle.Close()
        require(leaf.returncode == 2 and not stderr and result["parent"] == os.getpid() != result["bound_console"],
                "DELEGATED_PARENT_CONTROL")
        emit({"phase": "DELEGATED_PARENT_REFUSED", "original_leaf_exit": leaf.returncode, "leaf": result})
        return
    if role != "coordinator":
        require(receive() == {"command": "release"}, "ROLE_RELEASE")
        return
    claims = receive()
    require(type(claims) is dict and set(claims) == {"manager", "authority"}, "COORDINATOR_INPUT")
    originals = {}
    admitted = {}
    terminals = {}
    try:
        for name, claim in claims.items():
            require(type(claim) is dict and set(claim) == {"handle", "pid", "created"}
                    and type(claim["handle"]) is int and 0 < claim["handle"] < 2**64
                    and claim["handle"] not in originals.values(), "COORDINATOR_OFFER")
            original = claim["handle"]
            originals[name] = original
            first = observe(original)
            require(first == {"pid": claim["pid"], "created": claim["created"], "exited": "0"}
                    and wait(original, 0) == 258, "COORDINATOR_ORIGINAL_BIRTH")
            access = (number * 14)()
            size, inheritance = number(), number()
            require(query_object(original, 0, access, ctypes.sizeof(access), ctypes.byref(size)) == 0
                    and size.value >= 8 and access[1] == QUERY_WAIT
                    and get_handle_info(original, ctypes.byref(inheritance)) and not inheritance.value & 1,
                    "COORDINATOR_QUERY_WAIT_ONLY")
            admitted[name] = {"birth": first, "query_wait_access": access[1], "inheritable": False}
        emit({"phase": "COPIES_BOUND", "roles": admitted})
        for name, original in originals.items():
            require(wait(original, 7000) == 0, "COORDINATOR_TERMINAL_WAIT")
            last = observe(original)
            first = admitted[name]["birth"]
            code = number()
            require(last["pid"] == first["pid"] and last["created"] == first["created"]
                    and int(last["exited"]) >= int(last["created"]) and get_code(original, ctypes.byref(code)),
                    "COORDINATOR_TERMINAL_IDENTITY")
            terminals[name] = {"terminal": last, "exit_code": code.value}
    finally:
        closed = {name: bool(close(value)) for name, value in originals.items()}
    require(len(closed) == 2 and all(closed.values()), "COORDINATOR_COPY_CLOSE")
    emit({"phase": "ORIGINAL_TERMINALS_CONFIRMED", "roles": terminals, "copies_closed": closed})


if __name__ == "__main__":
    mode, expected = sys.argv[1], int(sys.argv[2])
    if mode == "leaf":
        raise SystemExit(probe_parent(expected))
    require(mode in {"manager", "authority", "coordinator", "broker"}, "ROLE_SCOPE")
    child_scope(expected, mode)
