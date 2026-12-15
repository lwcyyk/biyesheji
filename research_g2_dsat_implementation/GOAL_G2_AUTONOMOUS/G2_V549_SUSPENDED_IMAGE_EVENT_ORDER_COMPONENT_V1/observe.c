/* Standard creation event ordering for one own harmless child per case. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define TERM_EXIT 86U

typedef struct {
    FILE_ID_INFO id;
    FILE_STANDARD_INFO standard;
} FileFacts;

static BOOL inspect_file(HANDLE f,FileFacts *r)
{
    return f && f!=INVALID_HANDLE_VALUE &&
        GetFileInformationByHandleEx(f,FileIdInfo,&r->id,sizeof(r->id)) &&
        GetFileInformationByHandleEx(f,FileStandardInfo,&r->standard,sizeof(r->standard)) &&
        !r->standard.Directory && r->standard.NumberOfLinks==1 && !r->standard.DeletePending;
}

static uint64_t ft(FILETIME v)
{
    return ((uint64_t)v.dwHighDateTime<<32)|v.dwLowDateTime;
}

static BOOL process_times(HANDLE h,uint64_t *birth,uint64_t *exited)
{
    FILETIME b={0},e={0},k={0},u={0};
    if(!GetProcessTimes(h,&b,&e,&k,&u))return FALSE;
    *birth=ft(b);
    *exited=ft(e);
    return *birth!=0;
}

static BOOL close_event_file(const DEBUG_EVENT *e)
{
    HANDLE h=NULL;
    if(e->dwDebugEventCode==CREATE_PROCESS_DEBUG_EVENT)h=e->u.CreateProcessInfo.hFile;
    else if(e->dwDebugEventCode==LOAD_DLL_DEBUG_EVENT)h=e->u.LoadDll.hFile;
    return !h || h==INVALID_HANDLE_VALUE || CloseHandle(h);
}

static void retain_unknown(const char *mode,const char *step,DWORD pid,DWORD error)
{
    printf("{\"mode\":\"%s\",\"state\":\"UNKNOWN_RETAINED\",\"step\":\"%s\",\"pid\":%lu,\"error\":%lu,\"formal_starts\":0}\n",
           mode,step,pid,error);
    fflush(stdout);
    Sleep(INFINITE);
}

static BOOL one_case(const wchar_t *image,const wchar_t *work,HANDLE pin,
                     const FileFacts *expected,BOOL explicitly_suspended)
{
    STARTUPINFOW si={0};
    PROCESS_INFORMATION pi={0};
    DEBUG_EVENT first={0};
    wchar_t cmd[1024],marker[1024];
    uint64_t initial_born=0,initial_ended=0,final_born=0,final_ended=0;
    DWORD err=0,first_code=0,close_error=0,cleanup_events=0,exit_value=0;
    DWORD flags=DEBUG_ONLY_THIS_PROCESS|CREATE_NO_WINDOW|(explicitly_suspended?CREATE_SUSPENDED:0);
    BOOL first_observed=FALSE,initial_live=FALSE,valid_file=FALSE,same_id=FALSE,terminal=FALSE;
    BOOL exit_event=FALSE,marker_absent=FALSE,closed=FALSE,success=FALSE;
    const char *mode=explicitly_suspended?"debug_plus_explicit_suspend":"debug_without_explicit_suspend";
    FileFacts actual={0},again={0};
    si.cb=sizeof(si);
    if(swprintf_s(cmd,_countof(cmd),L"\"%s\"",image)<=0 ||
       swprintf_s(marker,_countof(marker),L"%s\\fixture_entered.marker",work)<=0)
        return FALSE;
    if(GetFileAttributesW(marker)!=INVALID_FILE_ATTRIBUTES || GetLastError()!=ERROR_FILE_NOT_FOUND)
        return FALSE;
    if(!CreateProcessW(image,cmd,NULL,NULL,FALSE,flags,NULL,work,&si,&pi)) {
        printf("{\"mode\":\"%s\",\"state\":\"CREATE_FAILED\",\"error\":%lu,\"formal_starts\":0}\n",mode,GetLastError());
        fflush(stdout);
        return FALSE;
    }

    initial_live=process_times(pi.hProcess,&initial_born,&initial_ended) && !initial_ended &&
                 GetProcessId(pi.hProcess)==pi.dwProcessId && WaitForSingleObject(pi.hProcess,0)==WAIT_TIMEOUT;
    first_observed=WaitForDebugEventEx(&first,600);
    if(!first_observed)err=GetLastError();
    else {
        first_code=first.dwDebugEventCode;
        if(first.dwProcessId!=pi.dwProcessId)
            retain_unknown(mode,"unexpected_event_process",pi.dwProcessId,first.dwProcessId);
        if(first_code==CREATE_PROCESS_DEBUG_EVENT && first.dwThreadId==pi.dwThreadId) {
            valid_file=inspect_file(first.u.CreateProcessInfo.hFile,&actual);
            same_id=valid_file && !memcmp(&actual.id,&expected->id,sizeof(actual.id)) &&
                    actual.standard.EndOfFile.QuadPart==expected->standard.EndOfFile.QuadPart;
        }
        if(!close_event_file(&first))close_error=GetLastError();
    }

    /* Continuations are for cleanup only, after the owned stop request. */
    if(!TerminateProcess(pi.hProcess,TERM_EXIT))
        retain_unknown(mode,"owned_stop_returned_false",pi.dwProcessId,GetLastError());
    if(first_observed && !ContinueDebugEvent(first.dwProcessId,first.dwThreadId,DBG_CONTINUE))
        retain_unknown(mode,"outstanding_event_cleanup",pi.dwProcessId,GetLastError());
    for(unsigned i=0;i<24 && !exit_event;++i) {
        DEBUG_EVENT event={0};
        if(!WaitForDebugEventEx(&event,125)) {
            if(GetLastError()==ERROR_SEM_TIMEOUT && WaitForSingleObject(pi.hProcess,0)==WAIT_OBJECT_0)
                break;
            continue;
        }
        ++cleanup_events;
        if(event.dwProcessId!=pi.dwProcessId)
            retain_unknown(mode,"unexpected_cleanup_process",pi.dwProcessId,event.dwProcessId);
        if(!close_event_file(&event) && !close_error)close_error=GetLastError();
        exit_event=event.dwDebugEventCode==EXIT_PROCESS_DEBUG_EVENT;
        if(!ContinueDebugEvent(event.dwProcessId,event.dwThreadId,DBG_CONTINUE))
            retain_unknown(mode,"cleanup_continue_unknown",pi.dwProcessId,GetLastError());
    }
    terminal=WaitForSingleObject(pi.hProcess,3000)==WAIT_OBJECT_0 &&
             process_times(pi.hProcess,&final_born,&final_ended) &&
             initial_born==final_born && final_ended>=initial_born &&
             GetExitCodeProcess(pi.hProcess,&exit_value) && exit_value==TERM_EXIT;
    if(!terminal)retain_unknown(mode,"original_terminal_unknown",pi.dwProcessId,GetLastError());
    marker_absent=GetFileAttributesW(marker)==INVALID_FILE_ATTRIBUTES && GetLastError()==ERROR_FILE_NOT_FOUND;
    {
        BOOL a=CloseHandle(pi.hThread),b=CloseHandle(pi.hProcess);
        closed=a&&b;
    }
    success=initial_live && terminal && marker_absent && closed && !close_error &&
            inspect_file(pin,&again) && !memcmp(&again.id,&expected->id,sizeof(again.id)) &&
            (first_observed?(first_code==CREATE_PROCESS_DEBUG_EVENT && valid_file && same_id):err==ERROR_SEM_TIMEOUT);
    printf("{\"mode\":\"%s\",\"state\":\"%s\",\"pid\":%lu,\"created\":\"%llu\","
           "\"first_before_stop\":%s,\"first_code\":%lu,\"first_wait_win32\":%lu,"
           "\"image_file_query\":%s,\"same_loaded_image_identity\":%s,\"resume_calls\":0,"
           "\"continue_calls_before_stop\":0,\"cleanup_events\":%lu,\"exit_debug_event\":%s,"
           "\"exit_code\":%lu,\"original_terminal\":%s,\"originals_closed\":%s,"
           "\"fixture_entry_marker_absent\":%s,\"formal_starts\":0}\n",
           mode,success?"ORDER_OBSERVED":"REFUSED_OR_INCOMPLETE",pi.dwProcessId,(unsigned long long)initial_born,
           first_observed?"true":"false",first_code,err,valid_file?"true":"false",same_id?"true":"false",
           cleanup_events,exit_event?"true":"false",exit_value,terminal?"true":"false",
           closed?"true":"false",marker_absent?"true":"false");
    return success && fflush(stdout)==0;
}

int wmain(void)
{
    wchar_t image[768],a[768],b[768];
    DWORD n;
    HANDLE pin;
    FileFacts expected={0};
    BOOL first,second,closed;

    n=GetFullPathNameW(L"subject.exe",_countof(image),image,NULL);
    if(!n||n>=_countof(image))return 2;
    n=GetFullPathNameW(L"explicit-suspend",_countof(a),a,NULL);
    if(!n||n>=_countof(a))return 2;
    n=GetFullPathNameW(L"debug-barrier",_countof(b),b,NULL);
    if(!n||n>=_countof(b))return 2;
    pin=CreateFileW(image,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,NULL,OPEN_EXISTING,
                    FILE_FLAG_OPEN_REPARSE_POINT,NULL);
    if(pin==INVALID_HANDLE_VALUE)return 2;
    if(!inspect_file(pin,&expected)) {
        CloseHandle(pin);
        return 2;
    }
    first=one_case(image,a,pin,&expected,TRUE);
    second=one_case(image,b,pin,&expected,FALSE);
    closed=CloseHandle(pin);
    return first && second && closed ? 0:2;
}
