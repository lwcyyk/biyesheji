#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdlib.h>
#include <string.h>
#include "g2_entry_root_offer_v1.h"

static uint64_t birth(HANDLE process)
{
    FILETIME b={0},e={0},k={0},u={0};
    return GetProcessTimes(process,&b,&e,&k,&u)?
           ((uint64_t)b.dwHighDateTime<<32)|b.dwLowDateTime:0;
}

int wmain(int argc,wchar_t **argv)
{
    HANDLE guard=INVALID_HANDLE_VALUE,reader=INVALID_HANDLE_VALUE;
    PROCESS_INFORMATION root={0};
    STARTUPINFOW si={0};
    FILE_ID_INFO file={0};
    G2EntryRootOffer offer={0};
    wchar_t command[1024];
    char frame[G2_ENTRY_ROOT_OFFER_MAX];
    DWORD exit_code=MAXDWORD,n=0;
    BOOL ok=FALSE,closed=TRUE;
    int width;
    si.cb=sizeof(si);
    if(argc!=3 || swprintf_s(command,_countof(command),L"\"%s\"",argv[1])<=0)
        return 2;
    guard=CreateFileW(argv[2],GENERIC_READ|GENERIC_WRITE|READ_CONTROL,FILE_SHARE_READ|FILE_SHARE_WRITE,
                      NULL,CREATE_NEW,FILE_FLAG_OPEN_REPARSE_POINT,NULL);
    if(guard==INVALID_HANDLE_VALUE)goto finish;
    reader=CreateFileW(argv[2],GENERIC_READ|READ_CONTROL,FILE_SHARE_READ|FILE_SHARE_WRITE,
                       NULL,OPEN_EXISTING,FILE_FLAG_OPEN_REPARSE_POINT,NULL);
    if(reader==INVALID_HANDLE_VALUE||!GetFileInformationByHandleEx(reader,FileIdInfo,&file,sizeof(file)))
        goto finish;
    if(!CreateProcessW(argv[1],command,NULL,NULL,FALSE,CREATE_SUSPENDED|CREATE_NO_WINDOW,
                       NULL,NULL,&si,&root))goto finish;
    offer.entry_pid=GetCurrentProcessId();
    offer.entry_created=birth(GetCurrentProcess());
    offer.root_pid=root.dwProcessId;
    offer.root_created=birth(root.hProcess);
    offer.entry_root_process=(UINT_PTR)root.hProcess;
    offer.entry_raw_reader=(UINT_PTR)reader;
    memset(offer.manifest,'a',64);
    if(sprintf_s(offer.raw_file_id,sizeof(offer.raw_file_id),"%016llx",
                 (unsigned long long)file.VolumeSerialNumber)!=16)goto finish;
    for(size_t i=0;i<16;++i) {
        static const char hexchars[]="0123456789abcdef";
        BYTE v=file.FileId.Identifier[i];
        offer.raw_file_id[16+i*2]=hexchars[v>>4];
        offer.raw_file_id[17+i*2]=hexchars[v&15];
    }
    width=g2_root_offer_encode(&offer,frame);
    if(width<=0 || !WriteFile(GetStdHandle(STD_OUTPUT_HANDLE),frame,(DWORD)width,&n,NULL) || n!=(DWORD)width)
        goto finish;
    ok=getchar()=='F';
finish:
    if(root.hProcess) {
        if(!TerminateProcess(root.hProcess,86) || WaitForSingleObject(root.hProcess,5000)!=WAIT_OBJECT_0 ||
           !GetExitCodeProcess(root.hProcess,&exit_code) || exit_code!=86) {
            /* Only our own newly created suspended stub is in scope. */
            Sleep(INFINITE);
        }
        if(root.hThread && !CloseHandle(root.hThread))closed=FALSE;
        if(!CloseHandle(root.hProcess))closed=FALSE;
    }
    if(reader!=INVALID_HANDLE_VALUE && !CloseHandle(reader))closed=FALSE;
    if(guard!=INVALID_HANDLE_VALUE && !CloseHandle(guard))closed=FALSE;
    return ok&&closed ? 0:2;
}
