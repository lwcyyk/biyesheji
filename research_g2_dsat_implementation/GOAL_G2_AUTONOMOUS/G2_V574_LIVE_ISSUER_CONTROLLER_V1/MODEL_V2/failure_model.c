/* API-return injection only. This creates no child processes and never
   exercises real TerminateProcess or WaitForSingleObject on an unknown PID. */
#include "source_preparation.c"
static int mode;
static unsigned fake_stops,fake_waits,fake_creates;
static BOOL WINAPI model_stop(HANDLE process,UINT code)
{
    (void)process;(void)code;++fake_stops;
    if(mode==1){SetLastError(ERROR_ACCESS_DENIED);return FALSE;}
    return TRUE;
}
static DWORD WINAPI model_wait(HANDLE process,DWORD milliseconds)
{
    (void)process;(void)milliseconds;++fake_waits;
    return WAIT_TIMEOUT;
}
static BOOL WINAPI model_create(LPCWSTR image,LPWSTR command,LPSECURITY_ATTRIBUTES process_security,
    LPSECURITY_ATTRIBUTES thread_security,BOOL inherit,DWORD flags,LPVOID environment,
    LPCWSTR directory,LPSTARTUPINFOW startup,LPPROCESS_INFORMATION original)
{
    (void)image;(void)command;(void)process_security;(void)thread_security;(void)inherit;(void)flags;
    (void)environment;(void)directory;(void)startup;++fake_creates;
    original->hProcess=(HANDLE)(UINT_PTR)0x1234;
    original->hThread=(HANDLE)(UINT_PTR)0x5678;
    SetLastError(ERROR_INVALID_PARAMETER);return FALSE;
}
#define TerminateProcess model_stop
#define WaitForSingleObject model_wait
#define CreateProcessW model_create
#include "g2_live_entry_controller_v2.h"
#undef TerminateProcess
#undef WaitForSingleObject
#undef CreateProcessW

int wmain(void)
{
    G2LiveEntry live;BOOL pass[3]={FALSE,FALSE,FALSE};
    for(mode=1;mode<=2;++mode) {
        ZeroMemory(&C,sizeof(C));if(!g2_chain_open_meter(1048576,16))return 2;
        C.tail=TRUE;ZeroMemory(&live,sizeof(live));
        live.create_returned=TRUE;live.original.hProcess=(HANDLE)(UINT_PTR)0x7777;
        pass[mode-1]=!g2_live_dispose_suspended(&live,92,1) && live.uncertain && C.uncertain &&
            !live.terminal && live.stops==1 && C.live==0;
    }
    ZeroMemory(&C,sizeof(C));if(!g2_chain_open_meter(1048576,16))return 2;
    ZeroMemory(&live,sizeof(live));mode=3;
    {
        HANDLE events[3]={0};BOOL prepared=TRUE;
        SECURITY_ATTRIBUTES sa={sizeof(sa),NULL,TRUE};
        wchar_t command[]=L"unexecuted model";
        for(size_t i=0;i<3;++i)if(!(events[i]=CreateEventW(&sa,TRUE,FALSE,NULL)))prepared=FALSE;
        if(prepared)pass[2]=!g2_live_create(&live,PYTHON_PATH,command,RESEARCH_PATH,events,3,NULL) &&
            live.create_issued && !live.create_returned && live.uncertain && C.uncertain &&
            live.original.hProcess==(HANDLE)(UINT_PTR)0x1234 && C.held_count==0 && C.live==0;
        /* Only the real three known event handles and initialized attribute
           list are released. Synthetic PI values never reach CloseHandle. */
        for(size_t i=0;i<3;++i)if(events[i] && !CloseHandle(events[i]))return 2;
        if(live.attributes_ready)DeleteProcThreadAttributeList(live.startup.lpAttributeList);
    }
    printf("{\"schema\":\"g2-v574-return-injection/1\",\"simulation_only\":true,"
           "\"stop_failure_retained\":%s,\"stop_timeout_retained\":%s,\"false_PI_unowned\":%s,"
           "\"fake_stops\":%u,\"fake_waits\":%u,\"fake_creates\":%u,"
           "\"actual_child_creates\":0,\"actual_stops\":0,\"formal_starts\":0}\n",
           pass[0]?"true":"false",pass[1]?"true":"false",pass[2]?"true":"false",
           fake_stops,fake_waits,fake_creates);
    return fflush(stdout)==0 && pass[0] && pass[1] && pass[2]?0:2;
}
