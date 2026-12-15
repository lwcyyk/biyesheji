"""Build a fixed read-delay fixture on the exact V421 synchronous output code."""

import hashlib
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
BASE = ROOT / "G2_V421_ENTRY_NATIVE_STDOUT_V2"
OUT = ROOT / "G2_V422_ENTRY_PIPE_LATE_RETURN_V1"

PROBE = r'''#define WIN32_LEAN_AND_MEAN
#define UNICODE
#define _UNICODE
#define _WIN32_WINNT 0x0A00
#define PSAPI_VERSION 2
#include <windows.h>
#include <stdio.h>
static LONGLONG native_before, native_after;
static DWORD native_requested, native_returned, native_error;
static unsigned native_calls;
static BOOL native_ok, observation_complete;
static BOOL WINAPI observed_write(HANDLE h,LPCVOID p,DWORD n,LPDWORD received,LPOVERLAPPED ov)
{
    LARGE_INTEGER a,b;
    BOOL begin_known=QueryPerformanceCounter(&a);
    ++native_calls;
    native_requested=n;
    SetLastError(0);
    native_ok=WriteFile(h,p,n,received,ov);
    native_error=GetLastError();
    observation_complete=QueryPerformanceCounter(&b)&&begin_known;
    native_returned=*received;
    if(observation_complete) {
        native_before=a.QuadPart;
        native_after=b.QuadPart;
    }
    SetLastError(native_error);
    return native_ok;
}
#define WriteFile observed_write
#include "entry_candidate.c"
#undef WriteFile

int main(void)
{
    const size_t logical=196608, physical=196656;
    LARGE_INTEGER first,frequency;
    LONGLONG deadline;
    size_t i;
    BOOL accepted;
    ZeroMemory(&C,sizeof(C));
    if(!QueryPerformanceFrequency(&frequency)||frequency.QuadPart<1000||
       !QueryPerformanceCounter(&first))return 2;
    deadline=first.QuadPart+frequency.QuadPart;
    C.frequency=frequency;
    C.deadline=(double)deadline/(double)frequency.QuadPart;
    C.tail=TRUE;
    C.tail_cap=8;
    C.native_tail_cap=64;
    C.clock_cap=32;
    C.write_cap=physical;
    C.raw_reservation=physical;
    C.report_used=logical;
    entry_terminal_trace_reserved=physical;
    entry_summary_target=GetStdHandle(STD_OUTPUT_HANDLE);
    if(!entry_summary_target||entry_summary_target==INVALID_HANDLE_VALUE||
       GetFileType(entry_summary_target)!=FILE_TYPE_PIPE)return 2;
    for(i=0;i<logical;++i)
        C.report[i]=i%4096==4095 ? (char)0x0a : (char)('A'+i%26);
    if(fprintf(stderr,"{\"state\":\"ARMED\",\"qpc_frequency\":%lld,\"cutoff\":%lld,"
        "\"logical_bytes\":%zu,\"physical_bytes\":%zu}\n",
        (long long)frequency.QuadPart,(long long)deadline,logical,physical)<0 ||
        fflush(stderr)!=0)return 2;
    accepted=entry_emit_terminal_summary();
    if(fprintf(stderr,"{\"state\":\"OBSERVED\",\"before\":%lld,\"after\":%lld,"
        "\"timings_known\":%s,\"win32_returned\":%s,\"win32_error\":%lu,\"native_writes\":%u,"
        "\"requested\":%lu,\"returned\":%lu,\"entry_accepted\":%s,\"issue\":\"%s\","
        "\"charged_requested\":%llu,\"known_returned\":%llu}\n",
        (long long)native_before,(long long)native_after,observation_complete?"true":"false",
        native_ok?"true":"false",native_error,native_calls,native_requested,native_returned,
        accepted?"true":"false",C.issue,(unsigned long long)C.write_requests,
        (unsigned long long)C.returned_writes)<0 || fflush(stderr)!=0)return 2;
    return accepted?0:2;
}
'''


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def checked(path, expected):
    raw = path.read_bytes()
    assert sha(raw) == expected, path
    return raw


def pin(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": sha(raw)}


def seal(path, raw):
    if isinstance(raw, str):
        raw = raw.encode()
    with path.open("xb", buffering=0) as file:
        assert file.write(raw) == len(raw)
        os.fsync(file.fileno())


def main():
    assert not OUT.exists()
    original = BASE / "entry_candidate.c"
    config = json.loads(checked(BASE / "builds.json",
        "830de8d9cf95502a5deb5f9464445bbad8cc1f6c437f22d38d252e4257a19335"))
    entry = checked(original, "830f0582bfc0a7761dc6f37bd8f9839968904fc4b14ebfd28f4c717361a0bf59")
    common = checked(BASE / "g2_native_supervisor_v29.c",
        "eb23e6d81e81f65dc6d71b383c79359286d0f489d19d4d90496074e4aad9d95e")
    OUT.mkdir()
    seal(OUT / original.name, entry)
    seal(OUT / "g2_native_supervisor_v29.c", common)
    source = OUT / "probe.c"
    seal(source, PROBE)
    cmd = []
    for arg in config["units"]["unpublished_entry"]["arguments"]:
        if arg == str(original):
            arg = str(source)
        elif arg == "/I" + str(BASE):
            arg = "/I" + str(OUT)
        elif arg.startswith("/Fo"):
            arg = "/Fo" + str(OUT / "probe.obj")
        elif arg.startswith("/OUT:"):
            arg = "/OUT:" + str(OUT / "probe.exe")
        cmd.append(arg)
    cmd.append("/ENTRY:mainCRTStartup")
    assert "/WX" in cmd and "/DG2_NATIVE_ENTRY_RELEASE=1" in cmd and cmd.count(str(source)) == 1
    child = subprocess.run(cmd, cwd=OUT, stdin=subprocess.DEVNULL, capture_output=True, timeout=30)
    seal(OUT / "compiler.stdout.raw", child.stdout)
    seal(OUT / "compiler.stderr.raw", child.stderr)
    build = {"state": "BUILD_FAILED", "exit": child.returncode, "cmd": cmd,
             "probe": pin(source), "V421_sources": [pin(original), pin(BASE/"g2_native_supervisor_v29.c")],
             "attempts": {"drain_immediately": 1, "drain_after_cutoff": 1},
             "scope": "one anonymous pipe and fixed synthetic stdout per case, no formal roles",
             "output_bound": 196656, "formal_native_starts": 0}
    if child.returncode == 0:
        out = child.stdout.decode("utf-8", errors="replace")
        assert str(OUT / original.name) in out and str(OUT/"g2_native_supervisor_v29.c") in out
        assert "G2_ENTRY_PENDING_EARLY_CLOSE_FIX_V1\\g2_native_root_birth_v3.h" in out
        build.update(state="STRICT_BUILD_FIXED_PIPE_DELAY_CONTROL", binary=pin(OUT/"probe.exe"))
    seal(OUT / "build.json", json.dumps(build, indent=2) + "\n")
    print(json.dumps({"state": build["state"], "binary": build.get("binary")}))
    return child.returncode


if __name__ == "__main__":
    raise SystemExit(main())
