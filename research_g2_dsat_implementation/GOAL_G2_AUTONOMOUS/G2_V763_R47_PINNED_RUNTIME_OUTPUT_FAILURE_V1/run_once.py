"""Observe the one ordinary CP312 fixture from its original process handle."""

import _winapi
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
import msvcrt
import os
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
PYTHON = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\python.exe")
EXE_SHA = "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
PROFILE_SHA = "dcaaeb85c6c5e7f2a339aa0d2e82e7d0ea12abae357552aa7b8a223e8ae1ead6"


def need(value, issue):
    if not value:
        raise RuntimeError(issue)


def create(path, raw):
    with path.open("xb") as stream:
        need(stream.write(raw) == len(raw), "V763_ARCHIVE_SHORT")
    return {"path":str(path),"bytes":len(raw),"sha256":sha256(raw).hexdigest()}


def native_stamp(handle):
    kernel = ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll", use_last_error=True)
    get_pid = kernel.GetProcessId
    get_pid.argtypes, get_pid.restype = (wintypes.HANDLE,), wintypes.DWORD
    times = kernel.GetProcessTimes
    times.argtypes = (wintypes.HANDLE,) + (ctypes.POINTER(wintypes.FILETIME),) * 4
    times.restype = wintypes.BOOL
    stamps = [wintypes.FILETIME() for _ in range(4)]
    need(times(handle, *(ctypes.byref(value) for value in stamps)), "V763_PROCESS_TIMES")
    created, exited = (str((value.dwHighDateTime << 32) + value.dwLowDateTime) for value in stamps[:2])
    return {"pid":get_pid(handle),"created":created,"exited":exited}


def native_image(handle):
    kernel = ctypes.WinDLL(r"C:\Windows\System32\kernel32.dll", use_last_error=True)
    query = kernel.QueryFullProcessImageNameW
    query.argtypes = (wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD))
    query.restype = wintypes.BOOL
    image = ctypes.create_unicode_buffer(32768)
    width = wintypes.DWORD(len(image))
    need(query(handle, 0, image, ctypes.byref(width)), "V763_PROCESS_IMAGE")
    return Path(image.value)


def hold_read(path):
    handle = _winapi.CreateFile(str(path), 0x80000000, 1, 0, 3, 0x00200000, 0)
    try:
        fd = msvcrt.open_osfhandle(handle, os.O_RDONLY | os.O_BINARY)
    except OSError:
        _winapi.CloseHandle(handle)
        raise
    return os.fdopen(fd, "rb", buffering=0)


def main():
    intent = HERE / "fixture.execution.intent.json"
    result_path = HERE / "cp312_output_failure.actual.json"
    need(not intent.exists() and not result_path.exists(), "V763_ALREADY_ATTEMPTED")
    fixture = HERE / "check_r47_output_failure.py"
    raw_code = fixture.read_bytes()
    compile(raw_code, str(fixture), "exec")
    def info(stream):
        row = os.fstat(stream.fileno())
        return (row.st_dev, row.st_ino, row.st_size, row.st_nlink)

    with hold_read(PYTHON) as source, hold_read(PYTHON.with_name("python312._pth")) as profile:
        exe_identity, pth_identity = info(source), info(profile)
        pinned = source.read(107313)
        path_profile = profile.read(4097)
        need(len(pinned)==107312 and sha256(pinned).hexdigest()==EXE_SHA and exe_identity[-1]==1,
             "V763_RUNTIME_DIGEST_OR_LINK")
        need(len(path_profile)<4097 and sha256(path_profile).hexdigest()==PROFILE_SHA and pth_identity[-1]==1,
             "V763_PROFILE_DIGEST_OR_LINK")
        slot = {"fixture_max":1,"formal_starts":0,"automatic_retries":0,
                "fixture_sha256":sha256(raw_code).hexdigest(),"runtime_sha256":EXE_SHA,"profile_sha256":PROFILE_SHA}
        slot_ref = create(intent, (json.dumps(slot, indent=2) + "\n").encode("utf-8"))
        args = [str(PYTHON), "-I", "-S", "-B", "-u", "-X", "utf8", str(fixture)]
        process = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   cwd=HERE, close_fds=True, creationflags=subprocess.DETACHED_PROCESS)
        original = int(process._handle)
        birth = native_stamp(original)
        image = native_image(original)
        need(birth["pid"]==process.pid and birth["exited"]=="0" and image==PYTHON, "V763_ORIGINAL_BIRTH")
        timed_out = False
        try:
            stdout, stderr = process.communicate(input=b"X", timeout=15)
        except subprocess.TimeoutExpired:
            timed_out = True
            process.kill()
            stdout, stderr = process.communicate(timeout=5)
        terminal = native_stamp(original)
        need(terminal["pid"]==birth["pid"] and terminal["created"]==birth["created"] and int(terminal["exited"])>0,
             "V763_ORIGINAL_TERMINAL")
        process._handle.Close()
        need(info(source) == exe_identity and info(profile) == pth_identity, "V763_RUNTIME_ORIGINAL_CHANGED")
    stdout_ref = create(HERE/"fixture.stdout.raw", stdout)
    stderr_ref = create(HERE/"fixture.stderr.raw", stderr)
    success = (not timed_out and process.returncode == 0 and not stderr and
               stdout.strip() == b"PASS_PINNED_CP312_T20_AND_R7_FAILURE_CONTROLS" and result_path.is_file())
    record = {"state":"PASS_ORDINARY_PINNED_RUNTIME_FIXTURE_TERMINAL" if success else "UNKNOWN_NO_RETRY",
              "intent":slot_ref,"birth":birth,"terminal":terminal,"image":str(image),
              "same_original_handle":True,"original_close_returned":True,"stdout_EOF":True,"stderr_EOF":True,
              "stdout":stdout_ref,"stderr":stderr_ref,"exit_code":process.returncode,"timed_out":timed_out,
              "exe_file_identity":[str(v) for v in exe_identity],"profile_file_identity":[str(v) for v in pth_identity],
              "same_runtime_handles_until_terminal":True,"ordinary_fixture_starts":1,"formal_starts":0,
              "automatic_retries":0,"protected_writes":0}
    create(HERE/"fixture.terminal.actual.json",(json.dumps(record,ensure_ascii=False,indent=2)+"\n").encode("utf-8"))
    print(record["state"])
    need(success, "V763_FIXTURE_TERMINAL_EVIDENCE_RETAINED")


if __name__ == "__main__":
    main()
