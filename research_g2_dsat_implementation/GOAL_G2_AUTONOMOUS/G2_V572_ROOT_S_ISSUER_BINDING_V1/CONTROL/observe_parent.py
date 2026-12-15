"""One ordinary metadata child for the actual-parent primitive."""
import ctypes
from ctypes import wintypes
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent


def stamp(path):
    body = path.read_bytes()
    return {"path": str(path), "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()}


def save(name, value):
    with (HERE / name).open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def main():
    executable = HERE / "parent_control.exe"
    build = json.loads((HERE / "build.actual.json").read_bytes())
    image = stamp(executable)
    assert build["exit"] == 0
    assert (build["bytes"], build["sha256"]) == (image["bytes"], image["sha256"])
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.GetCurrentProcess.restype = wintypes.HANDLE
    kernel.DuplicateHandle.argtypes = [
        wintypes.HANDLE, wintypes.HANDLE, wintypes.HANDLE,
        ctypes.POINTER(wintypes.HANDLE), wintypes.DWORD, wintypes.BOOL, wintypes.DWORD,
    ]
    kernel.DuplicateHandle.restype = wintypes.BOOL
    kernel.GetProcessTimes.argtypes = [
        wintypes.HANDLE, *([ctypes.POINTER(wintypes.FILETIME)] * 4),
    ]
    kernel.GetProcessTimes.restype = wintypes.BOOL
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    kernel.CloseHandle.restype = wintypes.BOOL

    def times(handle):
        fields = [wintypes.FILETIME() for _ in range(4)]
        if not kernel.GetProcessTimes(handle, *(ctypes.byref(field) for field in fields)):
            raise ctypes.WinError(ctypes.get_last_error())
        return [int(field.dwLowDateTime) | (int(field.dwHighDateTime) << 32) for field in fields[:2]]

    current = kernel.GetCurrentProcess()
    born, ended = times(current)
    assert born and not ended
    parent = wintypes.HANDLE()
    if not kernel.DuplicateHandle(current, current, current, ctypes.byref(parent), 0x101000, True, 0):
        raise ctypes.WinError(ctypes.get_last_error())
    report = {"state": "UNKNOWN_NO_RETRY", "formal_native_starts": 0, "formal_native_remaining": 1}
    process = None
    try:
        save("control.slot.json", {
            "attempts": 1, "automatic_retries": 0, "ordinary_metadata_children": 1,
            "formal_native_starts": 0, "image": image, "observer": stamp(Path(__file__)),
            "parent_pid": os.getpid(), "parent_created": str(born),
        })
        startup = subprocess.STARTUPINFO()
        startup.lpAttributeList = {"handle_list": [parent.value]}
        process = subprocess.Popen(
            [str(executable), str(os.getpid()), str(born), str(parent.value), sys.executable],
            cwd=HERE, startupinfo=startup, close_fds=True,
            creationflags=subprocess.CREATE_NO_WINDOW,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        )
        original = int(process._handle)
        before = times(original)
        report["child_pid"] = process.pid
        report["original_birth"] = [str(value) for value in before]
        stdout, stderr = process.communicate(timeout=10)
        after = times(original)
        report["original_terminal"] = [str(value) for value in after]
        report["exit"] = process.returncode
        report["stdout_eof"] = report["stderr_eof"] = True
        process._handle.Close()
        report["original_handle_closed"] = True
        for name, body in (("control.stdout.raw", stdout), ("control.stderr.raw", stderr)):
            with (HERE / name).open("xb") as stream:
                stream.write(body)
        control = json.loads(stdout)
        report["control"] = control
        assert process.returncode == 0 and not stderr
        assert before[0] == after[0] and before[1] == 0 and after[1] >= after[0]
        assert control["state"] == "PASS_ACTUAL_PARENT_AND_PRESERVED_FULL_AUTHORITY_GUARD"
        assert control["self_pid"] == process.pid and control["parent_pid"] == os.getpid()
        assert control["self_created"] == str(before[0]) and control["parent_created"] == str(born)
        assert all(control[key] is True for key in (
            "actual_parent_accepted", "wrong_parent_birth_refused", "wrong_parent_pid_refused",
            "missing_full_authority_refused", "known_handles_closed",
        ))
        assert control["normal_selected_calls"] == 5
        assert control["wrong_birth_selected_calls"] == 3
        assert control["wrong_pid_selected_calls"] == 1
        assert control["formal_starts"] == 0
        report["state"] = "PASS_ACTUAL_PARENT_COMPONENT_ONLY"
    except Exception as error:
        report["issue"] = repr(error)
        if process is not None and process.poll() is None:
            save("control.pending.json", {
                "state": "ORIGINAL_METADATA_CHILD_RETAINED", "pid": process.pid,
                "birth": report.get("original_birth"), "automatic_retries": 0,
                "formal_native_starts": 0,
            })
            process.wait()
        if process is not None and not report.get("original_handle_closed"):
            stdout, stderr = process.communicate()
            for name, body in (("control.stdout.raw", stdout), ("control.stderr.raw", stderr)):
                if not (HERE / name).exists():
                    with (HERE / name).open("xb") as stream:
                        stream.write(body)
            report["exit"] = process.returncode
            report["stdout_eof"] = report["stderr_eof"] = True
            report["original_terminal"] = [str(value) for value in times(int(process._handle))]
            process._handle.Close()
            report["original_handle_closed"] = True
    finally:
        if not kernel.CloseHandle(parent):
            report["state"] = "UNKNOWN_NO_RETRY"
            report["parent_query_close_error"] = ctypes.get_last_error()
        report["files"] = [stamp(HERE / name) for name in (
            "control.slot.json", "control.stdout.raw", "control.stderr.raw",
        ) if (HERE / name).is_file()]
        save("control.actual.json", report)
    print(json.dumps(report, ensure_ascii=False))
    return 0 if report["state"] == "PASS_ACTUAL_PARENT_COMPONENT_ONLY" else 2


if __name__ == "__main__":
    raise SystemExit(main())
