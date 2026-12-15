
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <wchar.h>
#include <string.h>

typedef struct {
    BOOL grants_closed;
    HANDLE writers[2], readers[2];
    char raw[2][16];
    DWORD lengths[2];
    BOOL eof[2];
    unsigned closes;
} Keeper;
typedef struct { HANDLE handle; FILE_ID_INFO identity; } Pin;
typedef struct {
    Keeper keeper;
    BOOL raw_launch_release_attempted, terminal, retained;
} G2EntryDispatch;
static const char *issue;
static BOOL fail(const char *message, DWORD error) {
    (void)error; if(!issue) issue=message; return FALSE;
}
static BOOL g2_keeper_close_launch_grants(Keeper *keeper) {
    for(unsigned i=0;i<2;++i) {
        if(!keeper->writers[i] || !CloseHandle(keeper->writers[i])) return FALSE;
        keeper->writers[i]=NULL;
        ++keeper->closes;
    }
    keeper->grants_closed=TRUE;
    return TRUE;
}
static BOOL pin_check(const Pin *p) {
    FILE_ID_INFO id={0};
    return GetFileInformationByHandleEx(p->handle,FileIdInfo,&id,sizeof(id)) &&
        id.VolumeSerialNumber==p->identity.VolumeSerialNumber &&
        memcmp(&id.FileId,&p->identity.FileId,sizeof(id.FileId))==0;
}
static BOOL g2_entry_recheck_leases(G2EntryDispatch *d, const Pin *issuer, const Pin *plan) {
    (void)d; return pin_check(issuer)&&pin_check(plan);
}
static BOOL g2_keeper_finish(Keeper *keeper) {
    if(!keeper->grants_closed) return FALSE;
    for(unsigned i=0;i<2;++i) {
        DWORD n=0;
        if(!ReadFile(keeper->readers[i],keeper->raw[i],sizeof(keeper->raw[i])-1,&n,NULL) || !n) return FALSE;
        keeper->lengths[i]=n;
        if(ReadFile(keeper->readers[i],keeper->raw[i]+n,1,&n,NULL) || GetLastError()!=ERROR_BROKEN_PIPE)
            return FALSE;
        keeper->eof[i]=TRUE;
        if(!CloseHandle(keeper->readers[i])) return FALSE;
        keeper->readers[i]=NULL;
    }
    return TRUE;
}
static BOOL g2_entry_release_raw_launch_once(G2EntryDispatch *dispatch)
{
    if (dispatch->keeper.grants_closed)
        return TRUE;
    if (dispatch->raw_launch_release_attempted)
        return FALSE;
    dispatch->raw_launch_release_attempted = TRUE;
    return g2_keeper_close_launch_grants(&dispatch->keeper);
}

static BOOL g2_entry_finish_terminal_custody(G2EntryDispatch *dispatch,
                                              const Pin *issuer, const Pin *plan)
{
    BOOL leases, sealed;

    if (!dispatch->terminal || !g2_entry_release_raw_launch_once(dispatch)) {
        dispatch->retained = TRUE;
        return fail("ENTRY_TERMINAL_LAUNCH_GRANTS_UNCONFIRMED", 0);
    }
    leases = g2_entry_recheck_leases(dispatch, issuer, plan);
    sealed = g2_keeper_finish(&dispatch->keeper);
    if (!leases || !sealed) {
        dispatch->retained = TRUE;
        return fail("ENTRY_TERMINAL_SEAL_INCOMPLETE", 0);
    }
    return TRUE;
}


static uint64_t filetime64(FILETIME t) { return ((uint64_t)t.dwHighDateTime<<32)|t.dwLowDateTime; }
static BOOL times(HANDLE p, uint64_t *birth, uint64_t *exit) {
    FILETIME a={0},b={0},c={0},d={0};
    if(!GetProcessTimes(p,&a,&b,&c,&d))return FALSE;
    *birth=filetime64(a); *exit=filetime64(b); return TRUE;
}
static BOOL one_case(const wchar_t *image, BOOL early_failure) {
    G2EntryDispatch d={0};
    SIZE_T bytes=0;
    STARTUPINFOEXW s;
    PROCESS_INFORMATION child={0};
    SECURITY_ATTRIBUTES inheritable={sizeof(inheritable),NULL,TRUE};
    DECLSPEC_ALIGN(16) unsigned char attributes[256];
    wchar_t command[32768];
    HANDLE inherited[3], input;
    Pin lease={0};
    DWORD exit_code=0;
    uint64_t birth=0, end=0, seen_birth=0, unused=0;
    BOOL ok, released_before_finish;
    issue=NULL;
    ZeroMemory(&s,sizeof(s)); s.StartupInfo.cb=sizeof(s);
    if(swprintf_s(command,_countof(command),L"\"%s\" --writer",image)<0)return FALSE;
    lease.handle=CreateFileW(image,FILE_READ_ATTRIBUTES,FILE_SHARE_READ,NULL,OPEN_EXISTING,0,NULL);
    if(lease.handle==INVALID_HANDLE_VALUE ||
        !GetFileInformationByHandleEx(lease.handle,FileIdInfo,&lease.identity,sizeof(lease.identity)))return FALSE;
    for(unsigned i=0;i<2;++i) {
        if(!CreatePipe(&d.keeper.readers[i],&d.keeper.writers[i],&inheritable,4096)||
           !SetHandleInformation(d.keeper.readers[i],HANDLE_FLAG_INHERIT,0))return FALSE;
        inherited[i]=d.keeper.writers[i];
    }
    input=CreateFileW(L"NUL",GENERIC_READ,FILE_SHARE_READ|FILE_SHARE_WRITE,&inheritable,OPEN_EXISTING,0,NULL);
    if(input==INVALID_HANDLE_VALUE)return FALSE;
    inherited[2]=input;
    if(InitializeProcThreadAttributeList(NULL,1,0,&bytes)||
       GetLastError()!=ERROR_INSUFFICIENT_BUFFER||bytes>sizeof(attributes))return FALSE;
    s.lpAttributeList=(LPPROC_THREAD_ATTRIBUTE_LIST)(void*)attributes;
    if(!InitializeProcThreadAttributeList(s.lpAttributeList,1,0,&bytes))return FALSE;
    if(!UpdateProcThreadAttribute(s.lpAttributeList,0,PROC_THREAD_ATTRIBUTE_HANDLE_LIST,
                                   inherited,sizeof(inherited),NULL,NULL))return FALSE;
    s.StartupInfo.dwFlags=STARTF_USESTDHANDLES;
    s.StartupInfo.hStdInput=input;
    s.StartupInfo.hStdOutput=inherited[0];
    s.StartupInfo.hStdError=inherited[1];
    ok=CreateProcessW(image,command,NULL,NULL,TRUE,EXTENDED_STARTUPINFO_PRESENT,NULL,NULL,
                      &s.StartupInfo,&child);
    DeleteProcThreadAttributeList(s.lpAttributeList);
    if(!CloseHandle(input)||!ok)return FALSE;
    if(!times(child.hProcess,&birth,&unused)||!birth||!CloseHandle(child.hThread))return FALSE;
    if(!early_failure&&!g2_entry_release_raw_launch_once(&d))return FALSE;
    released_before_finish=d.keeper.grants_closed;
    if(WaitForSingleObject(child.hProcess,5000)!=WAIT_OBJECT_0) {
        printf("{\"state\":\"ORIGINAL_TERMINAL_UNCONFIRMED\",\"pid\":%lu}\n",child.dwProcessId);
        fflush(stdout);
        WaitForSingleObject(child.hProcess,INFINITE);
        return FALSE;
    }
    if(!times(child.hProcess,&seen_birth,&end)||seen_birth!=birth||end<birth||
       !GetExitCodeProcess(child.hProcess,&exit_code)||exit_code!=0)return FALSE;
    d.terminal=TRUE;
    if(!g2_entry_finish_terminal_custody(&d,&lease,&lease)||d.retained||
       !d.keeper.eof[0]||!d.keeper.eof[1]||d.keeper.closes!=2||
       strcmp(d.keeper.raw[0],"OUT-T01")||strcmp(d.keeper.raw[1],"ERR-T01")||
       !CloseHandle(child.hProcess)||!CloseHandle(lease.handle))return FALSE;
    printf("{\"state\":\"PASS\",\"case\":\"%s\",\"pid\":%lu,\"born\":\"%llu\","
           "\"exited\":\"%llu\",\"exit\":%lu,\"stdout_raw\":\"%s\",\"stderr_raw\":\"%s\","
           "\"stdout_eof\":true,\"stderr_eof\":true,\"write_closes\":%u,"
           "\"writes_released_before_finish\":%s,\"original_process_closed\":true}\n",
           early_failure?"first_failure_before_launch_copy_release":"normal",child.dwProcessId,
           (unsigned long long)birth,(unsigned long long)end,exit_code,
           d.keeper.raw[0],d.keeper.raw[1],d.keeper.closes,released_before_finish?"true":"false");
    return TRUE;
}
int wmain(int argc, wchar_t **argv) {
    if(argc==2&&!wcscmp(argv[1],L"--writer")) {
        DWORD out=0,err=0;
        return WriteFile(GetStdHandle(STD_OUTPUT_HANDLE),"OUT-T01",7,&out,NULL)&&out==7&&
            WriteFile(GetStdHandle(STD_ERROR_HANDLE),"ERR-T01",7,&err,NULL)&&err==7?0:3;
    }
    if(argc!=1)return 2;
    wchar_t image[32768];
    DWORD n=GetModuleFileNameW(NULL,image,_countof(image));
    if(!n||n>=(DWORD)_countof(image))return 2;
    return one_case(image,FALSE)&&one_case(image,TRUE)?0:4;
}
