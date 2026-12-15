#define WIN32_LEAN_AND_MEAN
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
       !row("work_crosses_to_cutoff",FALSE,89999,90000,0U) ||
       !row("work_crosses_past_cutoff",FALSE,89999,90001,0U) ||
       !row("tail_before",TRUE,119998,119999,1U) ||
       !row("tail_crosses_to_cutoff",TRUE,119999,120000,0U) ||
       !row("tail_crosses_past_cutoff",TRUE,119999,120001,0U) ||
       !row("tail_first_at_cutoff",TRUE,120000,120000,0U)) return 2;
    return 0;
}
