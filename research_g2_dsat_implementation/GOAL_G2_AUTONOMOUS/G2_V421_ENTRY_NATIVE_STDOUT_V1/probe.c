#define WIN32_LEAN_AND_MEAN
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
