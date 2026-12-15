"""Derive the Entry R8 gate and compile matching old/new clock controls."""

import hashlib
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "G2_V419_ENTRY_LAST_TICK_V1"
V414 = ROOT / "G2_S36_ROOT_ENTRY_REBIND_BUILD_V2"
OLD_EMBEDDED = ROOT / "G2_ENTRY_PROVIDER_MOVE_ROOT_REBIND_CANDIDATE_V1/g2_native_supervisor_v29.c"
CL = Path(r"C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe")

CLOCK_PROBE = r'''#define WIN32_LEAN_AND_MEAN
#define UNICODE
#define _UNICODE
#define _WIN32_WINNT 0x0A00
#define PSAPI_VERSION 2
#include <windows.h>
static LONGLONG test_times[3];
static unsigned clock_reads;
static BOOL WINAPI scripted_qpc(LARGE_INTEGER *out)
{
    if (clock_reads >= sizeof(test_times)/sizeof(test_times[0])) return FALSE;
    out->QuadPart=test_times[clock_reads++];
    return TRUE;
}
#define QueryPerformanceCounter scripted_qpc
#include "entry_candidate.c"
#undef QueryPerformanceCounter

static BOOL row(const char *name, BOOL tail, LONGLONG first, LONGLONG second, unsigned expected)
{
    unsigned issued=0;
    ZeroMemory(&C,sizeof(C));
    g2_entry_work_window_enabled=TRUE;
    g2_entry_work_window_expired=FALSE;
    g2_entry_work_deadline=90.0;
    g2_entry_cutoff_qpc=0;
    g2_entry_clock_guard_enabled=FALSE;
    C.tail=tail;
    C.deadline=120.0;
    C.frequency.QuadPart=1000;
    C.clock_cap=C.work_cap=C.tail_cap=32;
    C.native_work_cap=C.native_tail_cap=64;
    test_times[0]=first;
    test_times[1]=second;
    test_times[2]=second+1;
    clock_reads=0;
    (void)CALL(O_FLUSH,0,0,(issued++,1));
    printf("{\"case\":\"%s\",\"first\":%lld,\"last_before\":%lld,\"issued\":%u,"
           "\"trace_rows\":%zu,\"qpc_reads\":%u,\"issue\":\"%s\",\"recorded_before\":%llu}\n",
           name,(long long)first,(long long)second,issued,C.trace_count,clock_reads,C.issue,
           C.trace_count ? (unsigned long long)C.trace[0].before : 0ULL);
    return issued==expected && C.trace_count==expected;
}

int main(void)
{
    if(!row("work_before",FALSE,89998,89999,1U) ||
       !row("work_crosses_to_cutoff",FALSE,89999,90000,PREVIOUS_EXPECTED) ||
       !row("work_crosses_past_cutoff",FALSE,89999,90001,PREVIOUS_EXPECTED) ||
       !row("tail_before",TRUE,119998,119999,1U) ||
       !row("tail_crosses_to_cutoff",TRUE,119999,120000,PREVIOUS_EXPECTED) ||
       !row("tail_crosses_past_cutoff",TRUE,119999,120001,PREVIOUS_EXPECTED) ||
       !row("tail_first_at_cutoff",TRUE,120000,120000,PREVIOUS_EXPECTED)) return 2;
    return 0;
}
'''

OLD_SITE = """ if(now()>C.deadline){C.last_error=WAIT_TIMEOUT;fail("ADMISSION_DEADLINE",WAIT_TIMEOUT);return NULL;}
 t=&C.trace[C.trace_count++];ZeroMemory(t,sizeof(*t));t->op=(uint16_t)op;t->tail=(uint8_t)C.tail;t->stage=1;t->read=read;t->write=write;
 if(!tick(&q)){C.uncertain=TRUE;return NULL;}t->before=(uint64_t)q.QuadPart;"""

NEW_SITE = """ if(!(now()<C.deadline)){C.last_error=WAIT_TIMEOUT;fail("ADMISSION_DEADLINE",WAIT_TIMEOUT);return NULL;}
 if(!tick(&q)){C.uncertain=TRUE;return NULL;}
 {double sampled=(double)q.QuadPart/(double)C.frequency.QuadPart;
  if(!C.tail&&g2_entry_work_window_enabled&&!(sampled<g2_entry_work_deadline)){
   g2_entry_work_window_expired=TRUE;g2_entry_cutoff_qpc=(uint64_t)q.QuadPart;C.last_error=WAIT_TIMEOUT;
   fail("ENTRY_WORK_TIME_BUDGET",WAIT_TIMEOUT);return NULL;}
  if(!(sampled<C.deadline)){C.last_error=WAIT_TIMEOUT;fail("ADMISSION_DEADLINE",WAIT_TIMEOUT);return NULL;}}
 t=&C.trace[C.trace_count++];ZeroMemory(t,sizeof(*t));t->op=(uint16_t)op;t->tail=(uint8_t)C.tail;t->stage=1;t->read=read;t->write=write;
 t->before=(uint64_t)q.QuadPart;"""


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": sha(raw)}


def write(path, raw):
    if isinstance(raw, str):
        raw = raw.encode()
    with path.open("xb", buffering=0) as f:
        assert f.write(raw) == len(raw)
        os.fsync(f.fileno())


def checked(path, expected):
    raw = path.read_bytes()
    assert sha(raw) == expected, path
    return raw


def compile_one(args, original, source, stem, tested):
    folder = source.parent
    binary = folder / (stem + ".exe")
    cmd = [str(CL), "/I"+str(folder)]
    for arg in args:
        if arg == str(original):
            arg = str(source)
        elif arg.startswith("/Fo"):
            arg = "/Fo"+str(folder/(stem+".obj"))
        elif arg.startswith("/OUT:"):
            arg = "/OUT:"+str(binary)
        cmd.append(arg)
    if tested:
        cmd.append("/ENTRY:mainCRTStartup")
    assert cmd.count(str(source)) == 1 and "/WX" in cmd and "/DG2_NATIVE_ENTRY_RELEASE=1" in cmd
    result = subprocess.run(cmd,cwd=folder,stdin=subprocess.DEVNULL,capture_output=True,timeout=30)
    write(folder/(stem+".compiler.stdout.raw"),result.stdout)
    write(folder/(stem+".compiler.stderr.raw"),result.stderr)
    row = {"source": pin(source), "cmd": cmd, "exit": result.returncode}
    if result.returncode == 0:
        expected_header=(str(folder/"g2_native_supervisor_v29.c"))
        assert any(expected_header in result.stdout.decode(codec,errors="replace")
                   for codec in ("utf-8","gb18030","mbcs")), "EMBEDDED_INCLUDE_PATH"
        assert b"G2_ENTRY_PENDING_EARLY_CLOSE_FIX_V1\\g2_native_root_birth_v3.h" in result.stdout
        row["binary"] = pin(binary)
    write(folder/(stem+".build.json"),json.dumps(row,indent=2)+"\n")
    assert result.returncode == 0
    return row


def main():
    assert not OUT.exists()
    config = json.loads(checked(V414/"builds.json",
        "86b1247f9fa80df569479b85c98ba0cf1a6dbc03b558b40d0a95139cf30a0ed3"))
    entry = next(row for row in config["entry_builds"] if row["unit"] == "release")
    original_src = Path(entry["source"]["path"])
    entry_raw = checked(original_src, "d56d882e1d5b6209fd0f47b76b30cf383ca40626c74fb00b5c7c590a981e5887")
    old = checked(OLD_EMBEDDED, "99e11652f570aa48ad9ad4fcd9373e275a8d3ecd58ac3677baed9673df9fd229")
    old_text = old.decode()
    windows_eol = "\r\n" in old_text
    eol = (lambda text: text.replace("\n","\r\n")) if windows_eol else (lambda text: text)
    assert old_text.count(eol(OLD_SITE)) == 1
    updated = old_text.replace(eol(OLD_SITE),eol(NEW_SITE),1).encode()
    assert updated.replace(eol(NEW_SITE).encode(),eol(OLD_SITE).encode(),1) == old
    rows = {}
    for name, core in (("old",old),("new",updated)):
        folder = OUT/name
        folder.mkdir(parents=True)
        write(folder/"g2_native_supervisor_v29.c",core)
        write(folder/"entry_candidate.c",entry_raw)
        probe = folder/"clock_probe.c"
        write(probe,CLOCK_PROBE.replace("PREVIOUS_EXPECTED","1U" if name=="old" else "0U"))
        rows[name] = compile_one(entry["args"],original_src,probe,"clock_probe",True)
    rows["unpublished_release"] = compile_one(entry["args"],original_src,OUT/"new/entry_candidate.c",
                                              "entry_last_tick_candidate",False)
    record = {"state": "STRICT_BUILDS_WITH_ISSUER_GATE_CLOSED",
              "historical_entry": pin(original_src), "historical_embedded": pin(OLD_EMBEDDED),
              "new_embedded": pin(OUT/"new/g2_native_supervisor_v29.c"), "builds": rows,
              "mode": "clock controls call a counted in-process stand-in, no protected Entry dispatch",
              "stable_clock_cost_success": "same observations and meter calls as published Entry",
              "deadline_scope": "known issue-time sample; scheduling after the sample still matters",
              "formal_starts":0, "protected_publications":0}
    write(OUT/"builds.json",json.dumps(record,indent=2)+"\n")
    print(json.dumps({"state":record["state"],"local_binaries": {k:v["binary"] for k,v in rows.items()}}))


if __name__ == "__main__":
    main()
