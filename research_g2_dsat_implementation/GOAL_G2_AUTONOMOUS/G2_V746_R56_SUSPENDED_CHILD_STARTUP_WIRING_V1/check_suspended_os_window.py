"""Exercise inherited readers and first-failure cleanup on owned fixture children."""

import _winapi as win
import base64
from contextlib import ExitStack
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
from pathlib import Path
import runpy
import subprocess
import sys
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
WIN_REFS = HERE.parent / "G2_V744_R56_NESTED_ORIGINAL_HANDOFF_V1/nested_original_pull.py"
assert sha256(WIN_REFS.read_bytes()).hexdigest() == "2da57b80082196888a32f57bd52745584668d222a3f7c29d6e3d5857b72c30fb"
API = runpy.run_path(str(WIN_REFS))
EDGE = runpy.run_path(str(HERE / "descendant_startup.py"))
H, D, P = API["H"], API["D"], API["P"]
flags = API["bind"](API["KERNEL"], "GetHandleInformation", wintypes.BOOL, H, P)
resume = API["bind"](API["KERNEL"], "ResumeThread", D, H)
CAP = 8192
MARKERS = (b"prior-role-input", b"fixture-offer", b"fixture-grant")
CHILD = r"""
import _winapi,sys
ordinal=sys.argv[1:]
original=sys.stdin.buffer.read(64)
offers=[_winapi.ReadFile(int(raw),64)[0] for raw in ordinal]
for h in ordinal: _winapi.CloseHandle(int(h))
if [original,*offers] != [b'prior-role-input',b'fixture-offer',b'fixture-grant']:
    raise RuntimeError('FIXTURE_ROLE_CHANNELS_DIFFERENT')
sys.stdout.buffer.write(b'ROLE_CHANNELS_DISTINCT\n')
sys.stdout.buffer.flush()
"""


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


class OrdinaryController:
    def __init__(self, readers, stale):
        self.readers, self.stale = readers, stale

    def prepare_edge(self, native, parent, child):
        need(parent == "L" and child == "W", "FIXTURE_WINDOW_EDGE")
        return {"attempt": "f" * 64, "offer_reader": self.readers[0], "grant_reader": self.readers[1]}

    def check_reader_modes(self, window):
        result = {}
        for key in ("offer_reader", "grant_reader"):
            current = D()
            reader = window[key]
            rights = API["granted_access"](reader)
            need(flags(reader, ctypes.byref(current)) and current.value & 1 and rights == 0x120089,
                 "FIXTURE_WINDOWS_READER_MODE")
            result[key] = "READ_ONLY_INHERITABLE"
        return result

    def offer_suspended_original(self, parent, child, attempt, process, identity, readers):
        need(readers == self.readers and API["live_birth"](process) == {"pid": identity["pid"],
             "created": str(identity["creation_ticks"])}, "FIXTURE_VALIDATED_ORIGINAL")
        return {"state": "ORIGINAL_AND_GRANT_BOUND", "role": child, "attempt": attempt, "pid": identity["pid"],
                "creation_ticks": identity["creation_ticks"] + int(self.stale), "grant_sha256": sha256(MARKERS[2]).hexdigest()}


def read_to_eof(value):
    out = bytearray()
    for _ in range(8):
        try:
            data,status = win.ReadFile(value, 1024)
        except OSError as error:
            need(error.winerror == 109, "FIXTURE_STREAM_READ_FAILURE")
            return bytes(out)
        if status == 109:
            return bytes(out)
        need(status == 0 and len(out)+len(data) <= CAP, "FIXTURE_STREAM_BOUND")
        if not data:
            return bytes(out)
        out.extend(data)
    raise ValueError("FIXTURE_STREAM_EOF_MISSING")


def trial(stale):
    own = win.GetCurrentProcess()
    with ExitStack() as finals, ExitStack() as launch, ExitStack() as inputs:
        # Child attachments: read stdin, write stdout/stderr, read offer/grant.
        parent_ends, attached = [], []
        for writable in (False, True, True, False, False):
            read, write = win.CreatePipe(None, 4096)
            if writable:
                finals.callback(win.CloseHandle, read)
                launch.callback(win.CloseHandle, write)
            else:
                launch.callback(win.CloseHandle, read)
                inputs.callback(win.CloseHandle, write)
            parent_ends.append(read if writable else write)
            copy = win.DuplicateHandle(own, write if writable else read, own, 0x120116 if writable else 0x120089, True, 0)
            launch.callback(win.CloseHandle, copy)
            attached.append(copy)
        edge = EDGE["PreparedDescendant"](OrdinaryController(tuple(attached[3:]), stale),
                                         SimpleNamespace(handles=set(attached)), "L", "W", tuple(attached[:3]))
        si = subprocess.STARTUPINFO(dwFlags=win.STARTF_USESTDHANDLES, hStdInput=attached[0],
                                    hStdOutput=attached[1], hStdError=attached[2],
                                    lpAttributeList={"handle_list": edge.inherited})
        args = (sys.executable, "-I", "-S", "-B", "-u", "-X", "utf8", "-c", CHILD,
                str(edge.readers[0]), str(edge.readers[1]))
        proc, thread, pid, _ = win.CreateProcess(sys.executable, subprocess.list2cmdline(args), None, None, True,
                                                 0x4 | 0x08000000, None, None, si)
        finals.callback(win.CloseHandle, proc)
        finals.callback(win.CloseHandle, thread)
        first = API["live_birth"](proc)
        need(first["pid"] == pid, "FIXTURE_CREATED_ORIGINAL")
        original_identity = {"pid": pid, "creation_ticks": int(first["created"])}
        refused = None
        try:
            grant = edge.bind_suspended_original(proc, original_identity)
            need(not stale and grant["pid"] == pid, "FIXTURE_FALSE_GRANT_ACCEPTED")
        except ValueError as error:
            need(stale and str(error) == "R56_DESCENDANT_ORIGINAL_GRANT_UNCONFIRMED", "FIXTURE_FAILURE_SCOPE")
            refused = str(error)
        launch.close()
        if refused is not None:
            need(edge.state == "UNKNOWN_NO_RETRY" and API["live_birth"](proc) == first, "FIXTURE_OWNED_PRE_RESUME_REFUSAL")
            win.TerminateProcess(proc, 91)
            expected = 91
        else:
            for i, marker in zip((0, 3, 4), MARKERS, strict=True):
                need(win.WriteFile(parent_ends[i], marker) == (len(marker), 0), "FIXTURE_COMPLETE_MARKER_WRITE")
            expected = 0
        # Parent write endpoints close before the role reads to EOF. The read endpoints stay held.
        inputs.close()
        resume_result = None
        if refused is None:
            resume_result = resume(thread)
            need(resume_result == 1, "FIXTURE_RESUME_COUNT")
        need(API["wait"](proc, 8000) == 0, "FIXTURE_TERMINAL_WAIT")
        stdout, stderr = read_to_eof(parent_ends[1]), read_to_eof(parent_ends[2])
        end = API["snapshot"](proc)
        exit_value = D()
        need(API["get_exit"](proc, ctypes.byref(exit_value)) and exit_value.value == expected
             and end["pid"] == first["pid"] and end["created"] == first["created"] and int(end["exited"]) > 0,
             "FIXTURE_TRUE_TERMINAL")
        need(not stderr and stdout == (b"" if stale else b"ROLE_CHANNELS_DISTINCT\n"), "FIXTURE_STREAM_CONTENT")
        return {"stale": stale, "birth": first, "terminal": end, "exit_code": exit_value.value,
                "resume_calls": 0 if resume_result is None else 1, "resume_previous_suspend_count": resume_result,
                "stdout_b64": base64.b64encode(stdout).decode("ascii"), "stderr_b64": base64.b64encode(stderr).decode("ascii"),
                "stdout_EOF": True, "stderr_EOF": True, "process_and_thread_original_closed": True,
                "grant_refusal": refused}


if __name__ == "__main__":
    filename = HERE / "suspended_os_window.actual.json"
    assert not filename.exists()
    actual = [trial(stale) for stale in (False, True)]
    result = {"state": "PASS_OWNED_OS_SUSPENDED_WINDOW_ONLY", "cases": actual,
              "ordinary_fixture_starts": 2, "formal_R56_starts": 0, "protected_writes": 0}
    with filename.open("x", encoding="utf-8", newline="\n") as output:
        json.dump(result, output, indent=2)
        output.write("\n")
    print(result["state"])
