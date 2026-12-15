"""Borrow a verified parent's handle table to obtain a query-only child original."""

import _winapi as win
import ctypes
from ctypes import wintypes
from pathlib import Path


QUERY_WAIT = 0x101000
QUERY_WAIT_DUP_PARENT = QUERY_WAIT | 0x40
KERNEL = ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll", use_last_error=True)
NTDLL = ctypes.WinDLL(r"C:\Windows\System32\ntdll.dll")
H = wintypes.HANDLE
D = wintypes.DWORD
P = ctypes.c_void_p


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def bind(lib, name, result, *args):
    call = getattr(lib, name)
    call.restype, call.argtypes = result, args
    return call


get_pid = bind(KERNEL, "GetProcessId", D, H)
get_times = bind(KERNEL, "GetProcessTimes", wintypes.BOOL, H, P, P, P, P)
wait = bind(KERNEL, "WaitForSingleObject", D, H, D)
get_exit = bind(KERNEL, "GetExitCodeProcess", wintypes.BOOL, H, P)
get_image = bind(KERNEL, "QueryFullProcessImageNameW", wintypes.BOOL, H, D, P, P)
query_process = bind(NTDLL, "NtQueryInformationProcess", ctypes.c_long, H, D, P, D, P)
query_object = bind(NTDLL, "NtQueryObject", ctypes.c_long, H, D, P, D, P)


class BasicProcess(ctypes.Structure):
    _fields_ = [("exit_status", wintypes.LONG), ("peb", P), ("affinity", ctypes.c_size_t),
                ("base_priority", wintypes.LONG), ("pid", ctypes.c_size_t), ("parent_pid", ctypes.c_size_t)]


def snapshot(handle):
    times = [ctypes.c_ulonglong() for _ in range(4)]
    need(get_times(handle, *(ctypes.byref(slot) for slot in times)), "NESTED_ORIGINAL_TIMES")
    pid = get_pid(handle)
    need(pid > 0, "NESTED_ORIGINAL_PID")
    return {"pid": pid, "created": str(times[0].value), "exited": str(times[1].value)}


def live_birth(handle):
    value = snapshot(handle)
    need(value.pop("exited") == "0" and wait(handle, 0) == 258, "NESTED_ORIGINAL_NOT_LIVE")
    return value


def granted_access(handle):
    raw = (D * 14)()
    length = D()
    need(query_object(handle, 0, raw, ctypes.sizeof(raw), ctypes.byref(length)) == 0 and length.value >= 8,
         "NESTED_ORIGINAL_ACCESS_READBACK")
    return raw[1]


def parent_pid(handle, expected_pid):
    row = BasicProcess()
    length = D()
    status = query_process(handle, 0, ctypes.byref(row), ctypes.sizeof(row), ctypes.byref(length))
    need(status == 0 and length.value == ctypes.sizeof(row) and row.pid == expected_pid and row.parent_pid > 0,
         "NESTED_ORIGINAL_PARENT_READBACK")
    return row.parent_pid


def image(handle):
    raw = ctypes.create_unicode_buffer(512)
    count = D(len(raw))
    need(get_image(handle, 0, raw, ctypes.byref(count)) and 0 < count.value < len(raw), "NESTED_ORIGINAL_IMAGE")
    return Path(raw.value)


class OriginalPull:
    """One authenticated startup offer from the actual direct parent.

    Outer custody supplies the parent's original and the authenticated handle
    offer. The original query/wait copy remains live here until terminal.
    """

    def __init__(self, parent_original, expected_parent, expected_image):
        self.parent = parent_original
        self.parent_birth = expected_parent.copy()
        self.expected_image = Path(expected_image)
        self.child = None
        self.child_birth = None
        self.close_issued = False
        self.state = "CREATED"

    def pull(self, offered_handle, expected_child):
        need(self.state == "CREATED", "NESTED_HANDOFF_ALREADY_SPENT")
        self.state = "UNKNOWN_NO_RETRY"
        need(type(offered_handle) is int and 0 < offered_handle < 2**64, "NESTED_OFFER_HANDLE_SCOPE")
        need(live_birth(self.parent) == self.parent_birth and granted_access(self.parent) == QUERY_WAIT_DUP_PARENT,
             "NESTED_PARENT_ORIGINAL_SCOPE")
        self.child = win.DuplicateHandle(self.parent, offered_handle, win.GetCurrentProcess(), QUERY_WAIT, False, 0)
        try:
            actual = live_birth(self.child)
            need(actual == expected_child and actual["pid"] != self.parent_birth["pid"], "NESTED_CHILD_ORIGINAL_BIRTH")
            parent = parent_pid(self.child, actual["pid"])
            need(parent == self.parent_birth["pid"] and image(self.child) == self.expected_image
                 and granted_access(self.child) == QUERY_WAIT and live_birth(self.parent) == self.parent_birth,
                 "NESTED_CHILD_PARENT_IMAGE_OR_PERMISSIONS")
        except Exception:
            self.close_once()
            raise
        self.child_birth = actual
        self.state = "ACCEPTED_QUERY_WAIT_ORIGINAL_HELD"
        return {"birth": actual, "direct_parent_pid": parent, "granted_access": QUERY_WAIT}

    def terminal_and_close(self, timeout_ms):
        need(self.state == "ACCEPTED_QUERY_WAIT_ORIGINAL_HELD" and type(timeout_ms) is int
             and 0 <= timeout_ms <= 600000, "NESTED_TERMINAL_SCOPE")
        waited = wait(self.child, timeout_ms)
        if waited == 258:
            return {"state": "ORIGINAL_STILL_LIVE", "original_closed": False}
        self.state = "UNKNOWN_NO_RETRY"
        need(waited == 0, "NESTED_TERMINAL_WAIT_UNCONFIRMED")
        actual = snapshot(self.child)
        code = D()
        need({key: actual[key] for key in ("pid", "created")} == self.child_birth
             and int(actual["exited"]) >= int(actual["created"]) and get_exit(self.child, ctypes.byref(code)),
             "NESTED_TERMINAL_ORIGINAL")
        self.close_once()
        self.state = "TERMINAL_ORIGINAL_CLOSED"
        return {"terminal": actual, "exit_code": code.value, "original_closed": True}

    def close_once(self):
        need(self.child is not None and not self.close_issued, "NESTED_CLOSE_ALREADY_SPENT")
        self.close_issued = True
        win.CloseHandle(self.child)
        self.child = None
