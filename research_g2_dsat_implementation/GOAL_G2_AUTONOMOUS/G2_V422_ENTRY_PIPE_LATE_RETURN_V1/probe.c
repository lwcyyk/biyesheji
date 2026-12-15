#define WIN32_LEAN_AND_MEAN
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
