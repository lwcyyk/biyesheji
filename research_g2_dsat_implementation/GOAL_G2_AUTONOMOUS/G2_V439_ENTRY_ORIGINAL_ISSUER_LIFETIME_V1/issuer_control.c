
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <wchar.h>

static struct {DWORD last_error;} C;
static const char *issue;
static unsigned calls;
static UINT_PTR observed(UINT_PTR value) { C.last_error=GetLastError(); return value; }
#define CALL(op,read,write,action) (++calls,SetLastError(0),observed((UINT_PTR)(action)))
static BOOL fail(const char *message,DWORD error) { (void)error; if(!issue)issue=message; return FALSE; }
static uint64_t ft64(FILETIME t) {return ((uint64_t)t.dwHighDateTime<<32)|t.dwLowDateTime;}
static BOOL g2_entry_check_original_issuer(HANDLE issuer_process, DWORD issuer_pid,
                                           uint64_t issuer_created)
{
    FILETIME born = {0}, exited = {0}, kernel = {0}, user = {0};
    DWORD status;
    if (!issuer_process || issuer_process == INVALID_HANDLE_VALUE || !issuer_pid || !issuer_created ||
        (DWORD)CALL(O_PID, sizeof(DWORD), 0, GetProcessId(issuer_process)) != issuer_pid ||
        !CALL(O_TIMES, 32, 0, GetProcessTimes(issuer_process, &born, &exited, &kernel, &user)) ||
        ft64(born) != issuer_created)
        return fail("ENTRY_ISSUER_ORIGINAL_IDENTITY_UNCONFIRMED", C.last_error);
    if (ft64(exited))
        return fail("ENTRY_ISSUER_ORIGINAL_TERMINAL", 0);
    status = (DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(issuer_process, 0));
    if (status == WAIT_OBJECT_0)
        return fail("ENTRY_ISSUER_ORIGINAL_TERMINAL", 0);
    if (status != WAIT_TIMEOUT)
        return fail("ENTRY_ISSUER_WAIT_UNCONFIRMED", C.last_error);
    return TRUE;
}


static BOOL check(const char *label,HANDLE handle,DWORD pid,uint64_t born,BOOL positive,const char *expected,
                  unsigned expected_calls) {
    BOOL result;
    issue=NULL; calls=0;
    result=g2_entry_check_original_issuer(handle,pid,born);
    if(result!=positive||calls!=expected_calls||
       (expected ? (!issue||strcmp(issue,expected)) : issue!=NULL))
       return FALSE;
    printf("{\"case\":\"%s\",\"pass\":true,\"predicate\":%s,\"calls\":%u,\"issue\":\"%s\"}\n",
           label, result?"true":"false",calls,issue?issue:"");
    return TRUE;
}
int wmain(int argc,wchar_t **argv)
{
    FILETIME born={0},gone={0},kernel={0},user={0};
    HANDLE own;
    DWORD pid=GetCurrentProcessId();
    STARTUPINFOW si;
    PROCESS_INFORMATION child={0};
    wchar_t image[32768], command[32768];
    DWORD size,code=1;
    if(argc==2&&!wcscmp(argv[1],L"--fixed-exit"))return 0;
    if(argc!=1)return 2;
    own=OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE,FALSE,pid);
    if(!own||!GetProcessTimes(own,&born,&gone,&kernel,&user))return 3;
    if(!check("actual_alive_original",own,pid,ft64(born),TRUE,NULL,3)||
       !check("actual_wrong_birth",own,pid,ft64(born)+1,FALSE,"ENTRY_ISSUER_ORIGINAL_IDENTITY_UNCONFIRMED",2)||
       !check("actual_wrong_pid",own,pid+1,ft64(born),FALSE,"ENTRY_ISSUER_ORIGINAL_IDENTITY_UNCONFIRMED",1)||
       !CloseHandle(own))return 4;
    size=GetModuleFileNameW(NULL,image,(DWORD)_countof(image));
    if(!size||size>=(DWORD)_countof(image)||
       swprintf_s(command,_countof(command),L"\"%s\" --fixed-exit",image)<0)return 5;
    ZeroMemory(&si,sizeof(si));si.cb=sizeof(si);
    if(!CreateProcessW(image,command,NULL,NULL,FALSE,0,NULL,NULL,&si,&child))return 6;
    if(!CloseHandle(child.hThread)||WaitForSingleObject(child.hProcess,5000)!=WAIT_OBJECT_0||
       !GetProcessTimes(child.hProcess,&born,&gone,&kernel,&user)||!ft64(gone)||
       !GetExitCodeProcess(child.hProcess,&code)||code!=0)return 7;
    if(!check("actual_already_terminal_original",child.hProcess,child.dwProcessId,ft64(born),FALSE,
              "ENTRY_ISSUER_ORIGINAL_TERMINAL",2)||!CloseHandle(child.hProcess))return 8;
    return 0;
}
