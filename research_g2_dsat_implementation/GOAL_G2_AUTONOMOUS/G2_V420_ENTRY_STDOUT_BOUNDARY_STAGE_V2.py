"""Stage strict Entry terminal stdout admission without changing its JSON encoder."""

import hashlib
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
BASE = ROOT / "G2_V419_ENTRY_LAST_TICK_V1"
OUT = ROOT / "G2_V420_ENTRY_STDOUT_BOUNDARY_V2"
CL = Path(r"C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe")

GUARD = """static BOOL entry_stdout_before_deadline(void)
{
    LARGE_INTEGER sampled;
    if (!tick(&sampled))
        return FALSE;
    if (!((double)sampled.QuadPart/(double)C.frequency.QuadPart < C.deadline))
        return fail("ENTRY_STDOUT_DEADLINE",WAIT_TIMEOUT);
    return TRUE;
}

static BOOL entry_emit_terminal_summary(void)
{
    uint64_t size=C.report_used, reserved=entry_terminal_trace_reserved, other;
    uint64_t physical=size;
    size_t returned,i;
    if(C.report_overflow || !size || size>=G2_ENTRY_SUMMARY_CAP)
        return fail("ENTRY_STDOUT_RESERVATION",ERROR_NOT_ENOUGH_QUOTA);
    /* Text stdout can expand every LF into CRLF. Reserve that physical
       upper envelope without changing the original UTF-8 byte stream. */
    for(i=0;i<(size_t)size;++i)
        if(C.report[i]=='\\n') ++physical;
    if(reserved>C.raw_reservation || (reserved && physical>reserved))
        return fail("ENTRY_STDOUT_RESERVATION",ERROR_NOT_ENOUGH_QUOTA);
    other=C.raw_reservation-reserved;
    if(C.write_requests>C.write_cap || other>C.write_cap-C.write_requests ||
       physical>C.write_cap-C.write_requests-other)
        return fail("ENTRY_STDOUT_WRITE_BUDGET",ERROR_NOT_ENOUGH_QUOTA);
    C.tail=TRUE;
    if(C.clocks+C.freq_calls+3ULL>C.clock_cap || !native_room(3))
        return fail("ENTRY_STDOUT_CLOCK_RESERVE",ERROR_NOT_ENOUGH_QUOTA);
    if(!entry_stdout_before_deadline())
        return FALSE;
    /* Convert the summary's existing reservation into a charged write. The
       already rendered report is a pre-write snapshot; the outer original
       process receipt must still capture the actual output and exit. */
    C.raw_reservation=other;
    C.write_requests+=physical;
    returned=fwrite(C.report,1,(size_t)size,stdout);
    if(returned>size)
        return fail("ENTRY_STDOUT_RETURN_WIDTH",ERROR_INVALID_DATA);
    C.returned_writes+=returned;
    if(returned!=size)
        return fail("ENTRY_STDOUT_SHORT_WRITE",ERROR_WRITE_FAULT);
    if(!entry_stdout_before_deadline())
        return FALSE;
    if(fflush(stdout)!=0)
        return fail("ENTRY_STDOUT_FLUSH",ERROR_WRITE_FAULT);
    return entry_stdout_before_deadline();
}

"""

PROBE = r'''#define WIN32_LEAN_AND_MEAN
#define UNICODE
#define _UNICODE
#define _WIN32_WINNT 0x0A00
#define PSAPI_VERSION 2
#include <windows.h>
#include <stdio.h>
#include <string.h>
static LONGLONG samples[3];
static unsigned qpc_reads, writes, flushes;
static BOOL simulate;
static size_t returned_bytes;
static BOOL WINAPI observed_qpc(LARGE_INTEGER *out)
{
    if(qpc_reads>=sizeof(samples)/sizeof(samples[0])) return FALSE;
    out->QuadPart=samples[qpc_reads++];
    return TRUE;
}
static size_t observed_fwrite(const void *p,size_t n,size_t count,FILE *file)
{
    if(!simulate) return fwrite(p,n,count,file);
    ++writes;
    return returned_bytes<=count ? returned_bytes : count;
}
static int observed_fflush(FILE *file)
{
    if(!simulate) return fflush(file);
    ++flushes;
    return 0;
}
#define QueryPerformanceCounter observed_qpc
#define fwrite observed_fwrite
#define fflush observed_fflush
#include "entry_candidate.c"
#undef fflush
#undef fwrite
#undef QueryPerformanceCounter

static void init(LONGLONG a,LONGLONG b,LONGLONG c)
{
    ZeroMemory(&C,sizeof(C));
    ZeroMemory(&entry_pending,sizeof(entry_pending));
    ZeroMemory(&dispatch_state,sizeof(dispatch_state));
    g2_entry_clock_guard_enabled=FALSE;
    g2_entry_work_window_enabled=FALSE;
    C.deadline=120.0;
    C.frequency.QuadPart=1000;
    C.clock_cap=32;
    C.native_tail_cap=64;
    C.tail=TRUE;
    C.write_cap=262144;
    samples[0]=a;samples[1]=b;samples[2]=c;
    qpc_reads=writes=flushes=0;
}

#if V420_NEW
static BOOL row(const char *name,LONGLONG a,LONGLONG b,LONGLONG c,
                uint64_t own_cap,uint64_t reserve,unsigned clock_cap,
                size_t accepted_bytes,BOOL expected,unsigned want_write,unsigned want_flush,
                unsigned want_qpc,const char *issue)
{
    BOOL actual;
    init(a,b,c);
    simulate=TRUE;
    returned_bytes=accepted_bytes;
    C.report_used=8;
    memcpy(C.report,"PAYLOAD\n",8);
    C.write_requests=100;
    entry_terminal_trace_reserved=reserve;
    C.raw_reservation=reserve+12;
    C.write_cap=own_cap;
    C.clock_cap=clock_cap;
    actual=entry_emit_terminal_summary();
    printf("{\"case\":\"%s\",\"accepted\":%s,\"writes\":%u,\"flushes\":%u,"
      "\"qpc_reads\":%u,\"charged_requests\":%llu,\"returned\":%llu,\"remaining_raw_reservation\":%llu,\"issue\":\"%s\"}\n",
      name,actual?"true":"false",writes,flushes,qpc_reads,(unsigned long long)C.write_requests,
      (unsigned long long)C.returned_writes,(unsigned long long)C.raw_reservation,C.issue);
    return actual==expected && writes==want_write && flushes==want_flush && qpc_reads==want_qpc &&
           strcmp(C.issue,issue)==0 && C.write_requests==100ULL+9ULL*writes &&
           C.raw_reservation==(writes ? 12ULL : reserve+12ULL) &&
           C.returned_writes==accepted_bytes*writes;
}
#endif

int main(int argc,char **argv)
{
    if(argc==2 && strcmp(argv[1],"render")==0) {
        init(119997,119998,119999);
        simulate=FALSE;
        return entry_dispatch_summary(FALSE)?0:2;
    }
#if V420_NEW
    if(argc==2 && strcmp(argv[1],"limits")==0) {
        if(!row("fits_exactly",119997,119998,119999,121,9,32,8,TRUE,1,1,3,"") ||
           !row("write_at_deadline",120000,120000,120000,121,9,32,8,FALSE,0,0,1,"ENTRY_STDOUT_DEADLINE") ||
           !row("write_before_flush_at_deadline",119999,120000,120001,121,9,32,8,FALSE,1,0,2,"ENTRY_STDOUT_DEADLINE") ||
           !row("flush_returns_at_deadline",119998,119999,120000,121,9,32,8,FALSE,1,1,3,"ENTRY_STDOUT_DEADLINE") ||
           !row("own_bytes_one_short",119997,119998,119999,120,9,32,8,FALSE,0,0,0,"ENTRY_STDOUT_WRITE_BUDGET") ||
           !row("summary_slot_one_short",119997,119998,119999,121,8,32,8,FALSE,0,0,0,"ENTRY_STDOUT_RESERVATION") ||
           !row("clock_budget_one_short",119997,119998,119999,121,9,2,8,FALSE,0,0,0,"ENTRY_STDOUT_CLOCK_RESERVE") ||
           !row("partial_write_preserved",119997,119998,119999,121,9,32,3,FALSE,1,0,1,"ENTRY_STDOUT_SHORT_WRITE"))
           return 2;
        return 0;
    }
#endif
    return 2;
}
'''


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": sha(raw)}


def checked(path, expected):
    data = path.read_bytes()
    assert sha(data) == expected, path
    return data


def write(path, raw):
    if isinstance(raw, str):
        raw = raw.encode()
    with path.open("xb", buffering=0) as f:
        assert f.write(raw) == len(raw)
        os.fsync(f.fileno())


def once(text, before, after):
    assert text.count(before) == 1, before
    return text.replace(before, after, 1)


def main():
    assert not OUT.exists()
    b = json.loads(checked(BASE / "builds.json",
        "32382b60360f0e8bd3408a40fcb0f3ae5e1b0aab71750c97396dba09713e969c"))
    src = BASE / "new/entry_candidate.c"
    old = checked(src, "d56d882e1d5b6209fd0f47b76b30cf383ca40626c74fb00b5c7c590a981e5887")
    core = checked(BASE / "new/g2_native_supervisor_v29.c",
        "eb23e6d81e81f65dc6d71b383c79359286d0f489d19d4d90496074e4aad9d95e")
    text = old.decode()
    text = once(text,"static EntryAdmission admission;",
        "static EntryAdmission admission;\nstatic uint64_t entry_terminal_trace_reserved;")
    text = once(text,"sizeof(dispatch_state) + sizeof(prepared_parent_source)",
        "sizeof(dispatch_state) + sizeof(entry_terminal_trace_reserved) + sizeof(prepared_parent_source)")
    text = once(text,"    C.raw_reservation = trace_reserve;",
        "    C.raw_reservation = trace_reserve;\n    entry_terminal_trace_reserved = trace_reserve;")
    text = once(text,"static BOOL entry_dispatch_summary(BOOL ok)",GUARD+"static BOOL entry_dispatch_summary(BOOL ok)")
    text = once(text,'''    return !C.report_overflow && C.report_used < G2_ENTRY_SUMMARY_CAP &&
           fwrite(C.report, 1, C.report_used, stdout) == C.report_used && fflush(stdout) == 0;''',
        "    return entry_emit_terminal_summary();")
    result = {}
    for label,body in (("new",text.encode()),):
        folder=OUT/label
        folder.mkdir(parents=True)
        entry=folder/src.name
        write(entry,body)
        write(folder/"g2_native_supervisor_v29.c",core)
        probe=folder/"probe.c"
        write(probe,"#define V420_NEW "+("1" if label=="new" else "0")+"\n"+PROBE)
        for name,s in (("probe",probe),)+((("unpublished_entry",entry),) if label=="new" else ()):
            exe=folder/(name+".exe")
            cmd=[]
            for arg in b["builds"]["unpublished_release"]["cmd"]:
                if arg == "/I"+str(src.parent):
                    arg="/I"+str(folder)
                elif arg == str(src):
                    arg=str(s)
                elif arg.startswith("/Fo"):
                    arg="/Fo"+str(folder/(name+".obj"))
                elif arg.startswith("/OUT:"):
                    arg="/OUT:"+str(exe)
                cmd.append(arg)
            if name=="probe":
                cmd.append("/ENTRY:mainCRTStartup")
            assert cmd.count(str(s))==1 and "/WX" in cmd and "/DG2_NATIVE_ENTRY_RELEASE=1" in cmd
            p=subprocess.run(cmd,cwd=folder,stdin=subprocess.DEVNULL,capture_output=True,timeout=30)
            write(folder/(name+".compiler.stdout.raw"),p.stdout)
            write(folder/(name+".compiler.stderr.raw"),p.stderr)
            row={"source":pin(s),"exit":p.returncode,"command":cmd}
            if p.returncode==0:
                row["binary"]=pin(exe)
                out=p.stdout.decode("utf-8",errors="replace")
                assert str(folder/"g2_native_supervisor_v29.c") in out
                assert "G2_ENTRY_PENDING_EARLY_CLOSE_FIX_V1\\g2_native_root_birth_v3.h" in out
            write(folder/(name+".build.json"), json.dumps(row,indent=2)+"\n")
            assert p.returncode==0
            result[f"{label}_{name}"]=row
    summary={"state":"STRICT_BUILD_UNPUBLISHED_ENTRY_INDEPENDENT_TESTS_READY","builds":result,
             "timing":"two preissue QPC observations and one post-flush return observation; explicit CRT only",
             "accounting":"compare maximum CRLF-expanded width against reservation, charge physical request upper bound and retain logical return count",
             "formal_starts": 0,"original_Entry_preserved":True,"prior_last_tick_preserved":True}
    write(OUT/"builds.json",json.dumps(summary,indent=2)+"\n")
    print(json.dumps({"state":summary["state"],"candidate":result["new_unpublished_entry"]["binary"]}))


if __name__ == "__main__":
    main()
