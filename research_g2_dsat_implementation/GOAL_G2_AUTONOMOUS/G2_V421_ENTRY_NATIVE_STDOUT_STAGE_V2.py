"""Use one checked native write for the existing Entry terminal report."""

import hashlib
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
BASE = ROOT / "G2_V420_ENTRY_STDOUT_BOUNDARY_V2"
OUT = ROOT / "G2_V421_ENTRY_NATIVE_STDOUT_V2"

WRITER = """static BOOL entry_emit_terminal_summary(void)
{
    uint64_t size=C.report_used,reserved=entry_terminal_trace_reserved,other,physical=size;
    size_t i,j;
    DWORD written=0,error;
    BOOL sent,before_cutoff;
    if(entry_terminal_write_issued)
        return fail("ENTRY_STDOUT_NO_RETRY",ERROR_OPERATION_ABORTED);
    if(!entry_summary_target || entry_summary_target==INVALID_HANDLE_VALUE || entry_stdout_prefix_unknown)
        return fail("ENTRY_STDOUT_CHANNEL_UNKNOWN",ERROR_INVALID_HANDLE);
    if(C.report_overflow || !size || size>=G2_ENTRY_SUMMARY_CAP)
        return fail("ENTRY_STDOUT_RESERVATION",ERROR_NOT_ENOUGH_QUOTA);
    for(i=0;i<(size_t)size;++i)
        if(C.report[i]==(char)0x0a) ++physical;
    if(physical>=G2_ENTRY_SUMMARY_CAP || reserved>C.raw_reservation ||
       (reserved && physical>reserved))
        return fail("ENTRY_STDOUT_RESERVATION",ERROR_NOT_ENOUGH_QUOTA);
    other=C.raw_reservation-reserved;
    if(C.write_requests>C.write_cap || other>C.write_cap-C.write_requests ||
       physical>C.write_cap-C.write_requests-other)
        return fail("ENTRY_STDOUT_WRITE_BUDGET",ERROR_NOT_ENOUGH_QUOTA);
    C.tail=TRUE;
    if(C.tail_calls>=C.tail_cap || C.clocks+C.freq_calls+2ULL>C.clock_cap || !native_room(5))
        return fail("ENTRY_STDOUT_TAIL_RESERVE",ERROR_NOT_ENOUGH_QUOTA);
    /* Expand the existing text-mode wire bytes in place before the last
       admission sample. No CRT buffer owns the terminal summary. */
    i=(size_t)size;j=(size_t)physical;
    while(i) {
        char value=C.report[--i];
        C.report[--j]=value;
        if(value==(char)0x0a) C.report[--j]=(char)0x0d;
    }
    if(!entry_stdout_before_deadline() || !primary_charge())
        return FALSE;
    /* This report is a pre-write snapshot. Its external observer owns the
       terminal write/exit receipt; the report cannot contain its own return. */
    entry_terminal_write_issued=TRUE;
    ++C.tail_calls;
    C.raw_reservation=other;
    C.write_requests+=physical;
    SetLastError(0);
    sent=WriteFile(entry_summary_target,C.report,(DWORD)physical,&written,NULL);
    error=capture_error();
    before_cutoff=entry_stdout_before_deadline();
    if(!sent || written>physical) {
        C.uncertain=TRUE;
        return fail("ENTRY_STDOUT_RESULT_UNKNOWN",error);
    }
    C.returned_writes+=written;
    if(written!=physical)
        return fail("ENTRY_STDOUT_SHORT_WRITE",ERROR_WRITE_FAULT);
    return before_cutoff;
}

"""

FINISH = """static BOOL entry_finish_summary(BOOL ok)
{
    DWORD kind;
    C.tail=TRUE;
    if(entry_stdout_prefix_unknown)
        return fail("ENTRY_STDOUT_PREFIX_UNKNOWN",ERROR_WRITE_FAULT);
    entry_summary_target=(HANDLE)(UINT_PTR)CALL(G2_ENTRY_STD_HANDLE,0,0,GetStdHandle(STD_OUTPUT_HANDLE));
    if(!entry_summary_target || entry_summary_target==INVALID_HANDLE_VALUE)
        return fail("ENTRY_STDOUT_CHANNEL_UNKNOWN",ERROR_INVALID_HANDLE);
    kind=(DWORD)CALL(G2_ENTRY_FILE_TYPE,0,0,GetFileType(entry_summary_target));
    if(kind!=FILE_TYPE_DISK && kind!=FILE_TYPE_PIPE)
        return fail("ENTRY_STDOUT_CHANNEL_TYPE",ERROR_INVALID_HANDLE);
    return entry_dispatch_summary(ok);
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
static LONGLONG samples[2];
static unsigned reads, writes;
static DWORD actual_count, last_width;
static BOOL pretend, will_write, exact_wire;
static BOOL WINAPI test_qpc(LARGE_INTEGER *out)
{
    if(reads>=sizeof(samples)/sizeof(samples[0])) return FALSE;
    out->QuadPart=samples[reads++];return TRUE;
}
static BOOL WINAPI test_write(HANDLE h,LPCVOID p,DWORD n,LPDWORD done,LPOVERLAPPED over)
{
    if(!pretend) return WriteFile(h,p,n,done,over);
    ++writes;last_width=n;
    exact_wire=n==9 && memcmp(p,"PAYLOAD\r\n",9)==0;
    *done=actual_count;
    if(!will_write) SetLastError(ERROR_WRITE_FAULT);
    return will_write;
}
#define QueryPerformanceCounter test_qpc
#define WriteFile test_write
#include "entry_candidate.c"
#undef WriteFile
#undef QueryPerformanceCounter

static void init(LONGLONG a,LONGLONG b)
{
    ZeroMemory(&C,sizeof(C));
    ZeroMemory(&entry_pending,sizeof(entry_pending));
    ZeroMemory(&dispatch_state,sizeof(dispatch_state));
    g2_entry_clock_guard_enabled=FALSE;
    g2_entry_work_window_enabled=FALSE;
    C.deadline=120.0;C.frequency.QuadPart=1000;C.clock_cap=32;
    C.tail_cap=32;C.native_tail_cap=64;C.tail=TRUE;
    C.write_cap=262144;
    entry_terminal_trace_reserved=0;
    entry_summary_target=GetStdHandle(STD_OUTPUT_HANDLE);
    entry_stdout_prefix_unknown=FALSE;
    entry_terminal_write_issued=FALSE;
    samples[0]=a;samples[1]=b;reads=writes=last_width=0;exact_wire=FALSE;
}

static BOOL test(const char *name,LONGLONG a,LONGLONG b,uint64_t cap,uint64_t reserve,
                 DWORD tail_cap,BOOL sent,DWORD got,BOOL prefix_unknown,
                 BOOL accepted,unsigned calls,unsigned expected_reads,const char *issue)
{
    BOOL outcome,retry=FALSE;
    init(a,b);
    pretend=TRUE;will_write=sent;actual_count=got;
    entry_stdout_prefix_unknown=prefix_unknown;
    C.report_used=8;memcpy(C.report,"PAYLOAD\n",8);
    C.write_requests=100;C.raw_reservation=reserve+12;entry_terminal_trace_reserved=reserve;
    C.write_cap=cap;C.tail_cap=tail_cap;
    outcome=entry_emit_terminal_summary();
    if(entry_terminal_write_issued)
        retry=entry_emit_terminal_summary();
    printf("{\"case\":\"%s\",\"accepted\":%s,\"writes\":%u,\"qpc_reads\":%u,"
        "\"request_width\":%lu,\"request_total\":%llu,\"known_returned\":%llu,"
        "\"retry\":%s,\"issue\":\"%s\"}\n",name,outcome?"true":"false",writes,reads,last_width,
        (unsigned long long)C.write_requests,(unsigned long long)C.returned_writes,
        retry?"true":"false",C.issue);
    return outcome==accepted && writes==calls && reads==expected_reads && !retry &&
           (calls==0 || exact_wire) && C.tail_calls==calls &&
           C.write_requests==100ULL+9ULL*calls &&
           C.returned_writes==(sent ? (uint64_t)got*calls : 0ULL) &&
           strcmp(C.issue,issue)==0;
}

int main(int argc,char **argv)
{
    if(argc!=2) return 2;
    if(strcmp(argv[1],"render")==0) {
        init(119998,119999);pretend=FALSE;
        return entry_dispatch_summary(FALSE)?0:2;
    }
    if(strcmp(argv[1],"limits")!=0) return 2;
    if(!test("native_write_exactly_fits",119997,119998,121,9,32,TRUE,9,FALSE,TRUE,1,2,"ENTRY_STDOUT_NO_RETRY") ||
       !test("write_at_deadline",120000,120000,121,9,32,TRUE,9,FALSE,FALSE,0,1,"ENTRY_STDOUT_DEADLINE") ||
       !test("write_return_at_deadline",119999,120000,121,9,32,TRUE,9,FALSE,FALSE,1,2,"ENTRY_STDOUT_DEADLINE") ||
       !test("physical_byte_cap_one_short",119998,119999,120,9,32,TRUE,9,FALSE,FALSE,0,0,"ENTRY_STDOUT_WRITE_BUDGET") ||
       !test("selected_tail_full",119998,119999,121,9,0,TRUE,9,FALSE,FALSE,0,0,"ENTRY_STDOUT_TAIL_RESERVE") ||
       !test("short_native_write_keeps_three",119998,119999,121,9,32,TRUE,3,FALSE,FALSE,1,2,"ENTRY_STDOUT_SHORT_WRITE") ||
       !test("failed_native_write_no_known_return",119998,119999,121,9,32,FALSE,3,FALSE,FALSE,1,2,"ENTRY_STDOUT_RESULT_UNKNOWN") ||
       !test("unconfirmed_CRT_prefix",119998,119999,121,9,32,TRUE,9,TRUE,FALSE,0,0,"ENTRY_STDOUT_CHANNEL_UNKNOWN"))
        return 2;
    return 0;
}
'''


def sha(raw):return hashlib.sha256(raw).hexdigest()


def pin(path):
    raw=path.read_bytes()
    return {"path":str(path),"bytes":len(raw),"sha256":sha(raw)}


def checked(path,expected):
    body=path.read_bytes()
    assert sha(body)==expected,path
    return body


def write(path,body):
    if isinstance(body,str):body=body.encode()
    with path.open("xb",buffering=0) as file:
        assert file.write(body)==len(body)
        os.fsync(file.fileno())


def once(text,old,new):
    assert text.count(old)==1,old
    return text.replace(old,new,1)


def main():
    assert not OUT.exists()
    cfg=json.loads(checked(BASE/"builds.json",
        "603b5dc5facd5356bc414e6c22da3110f191b43df4006c14951069476658716c"))
    old=BASE/"new/entry_candidate.c"
    text=checked(old,"eb0e6b8022c32130210bb26fe520e8e0bfd1aa1fe537b4963f4a24857499dbb7").decode()
    core=checked(BASE/"new/g2_native_supervisor_v29.c",
        "eb23e6d81e81f65dc6d71b383c79359286d0f489d19d4d90496074e4aad9d95e")
    text=once(text,"static uint64_t entry_terminal_trace_reserved;",
              "static uint64_t entry_terminal_trace_reserved;\nstatic HANDLE entry_summary_target;\n"
              "static BOOL entry_terminal_write_issued,entry_stdout_prefix_unknown;")
    text=once(text,"sizeof(entry_terminal_trace_reserved) + sizeof(prepared_parent_source)",
              "sizeof(entry_terminal_trace_reserved) + sizeof(entry_summary_target) + "
              "sizeof(entry_terminal_write_issued) + sizeof(entry_stdout_prefix_unknown) + sizeof(prepared_parent_source)")
    start=text.index("static BOOL entry_emit_terminal_summary(void)")
    end=text.index("static BOOL entry_dispatch_summary(BOOL ok)",start)
    text=text[:start]+WRITER+text[end:]
    text=once(text,"    return entry_emit_terminal_summary();\n}\n",
              "    return entry_emit_terminal_summary();\n}\n\n"+FINISH)
    start=text.index("NATIVE_ENTRY_AWAITING_PROTECTED_PLAN")
    start=text.rfind("    printf(",0,start)
    end=text.index("    ok = entry_read_protected_plan",start)
    original_prefix=text[start:end]
    assert "fflush(stdout)" in original_prefix
    updated=original_prefix.replace("    printf(", "    if(dispatch) entry_stdout_prefix_unknown=TRUE;\n    if(printf(",1)
    updated=updated.replace("(unsigned long long)C.self.created);","(unsigned long long)C.self.created)<0 || fflush(stdout)!=0)\n"
        "        goto finish;\n    if(dispatch) entry_stdout_prefix_unknown=FALSE;",1)
    updated=updated.replace("if (fflush(stdout) != 0 || !(dispatch ?", "if (!(dispatch ?",1)
    text=text[:start]+updated+text[end:]
    text=once(text,"            entry_dispatch_summary(FALSE);","            (void)entry_finish_summary(FALSE);")
    text=once(text,"        if (!entry_dispatch_summary(ok))","        if (!entry_finish_summary(ok))")
    OUT.mkdir()
    source=OUT/"entry_candidate.c"
    write(source,text)
    write(OUT/"g2_native_supervisor_v29.c",core)
    harness=OUT/"probe.c"
    write(harness,PROBE)
    units={}
    for label,p in (("probe",harness),("unpublished_entry",source)):
        args=[]
        for item in cfg["builds"]["new_unpublished_entry"]["command"]:
            if item==str(old):
                item=str(p)
            elif item=="/I"+str(old.parent):
                item="/I"+str(OUT)
            elif item.startswith("/Fo"):
                item="/Fo"+str(OUT/(label+".obj"))
            elif item.startswith("/OUT:"):
                item="/OUT:"+str(OUT/(label+".exe"))
            args.append(item)
        if label=="probe":args.append("/ENTRY:mainCRTStartup")
        assert args.count(str(p))==1 and "/DG2_NATIVE_ENTRY_RELEASE=1" in args and "/WX" in args
        child=subprocess.run(args,cwd=OUT,capture_output=True,stdin=subprocess.DEVNULL,timeout=30)
        write(OUT/(label+".compiler.stdout.raw"),child.stdout)
        write(OUT/(label+".compiler.stderr.raw"),child.stderr)
        record={"source":pin(p),"arguments":args,"exit":child.returncode}
        if child.returncode==0:
            assert str(OUT/"g2_native_supervisor_v29.c") in child.stdout.decode("utf-8",errors="replace")
            assert b"G2_ENTRY_PENDING_EARLY_CLOSE_FIX_V1\\g2_native_root_birth_v3.h" in child.stdout
            record["binary"]=pin(OUT/(label+".exe"))
        write(OUT/(label+".build.json"),json.dumps(record,indent=2)+"\n")
        assert child.returncode==0
        units[label]=record
    summary={"state":"STRICT_NATIVE_SUMMARY_CANDIDATE_UNPUBLISHED","units":units,"baseline":pin(old),
             "current_cost_scope":{"bound_stdout_checked_calls":2,"write_selected_tail_calls":1,
                  "write_segment_QPC":2,"write_segment_native":5,"no_new_buffer":True},
             "formal_starts":0}
    write(OUT/"builds.json",json.dumps(summary,indent=2)+"\n")
    print(json.dumps({"state":summary["state"],"candidate":units["unpublished_entry"]["binary"]}))


if __name__=="__main__":
    main()
