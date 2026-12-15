#define V420_NEW 1
#define WIN32_LEAN_AND_MEAN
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
