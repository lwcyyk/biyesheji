#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdlib.h>
#include <string.h>
#include "g2_entry_root_offer_v1.h"

int wmain(void)
{
    G2EntryRootOffer value={0},bad;
    wchar_t name[128];
    char frame[G2_ENTRY_ROOT_OFFER_MAX],got[G2_ENTRY_ROOT_OFFER_MAX];
    char invalid[G2_ENTRY_ROOT_OFFER_MAX];
    HANDLE server=INVALID_HANDLE_VALUE,writer=INVALID_HANDLE_VALUE;
    DWORD mode=PIPE_NOWAIT,queried=0,received=0,written=0,connect_error=0;
    ULONG pid=0;
    BOOL ok=FALSE,closed=TRUE;
    int n,checks=0;
    const char *stage="offer";
    value.entry_pid=UINT32_MAX; value.root_pid=UINT32_MAX-1;
    value.entry_created=UINT64_MAX-3;value.root_created=UINT64_MAX-1;
    value.entry_root_process=UINT64_MAX-20;value.entry_raw_reader=UINT64_MAX-21;
    memset(value.manifest,'a',64);
    memset(value.raw_file_id,'b',48);
    n=g2_root_offer_encode(&value,frame);
    if(n<=0||n>=G2_ENTRY_ROOT_OFFER_MAX||frame[n-1]!='\n')goto done;
    ++checks;
    bad=value;bad.entry_raw_reader=bad.entry_root_process;
    if(g2_root_offer_encode(&bad,invalid))goto done;
    ++checks;
    bad=value;bad.root_created=1;
    if(g2_root_offer_encode(&bad,invalid))goto done;
    ++checks;
    bad=value;bad.raw_file_id[47]='A';
    if(g2_root_offer_encode(&bad,invalid))goto done;
    ++checks;
    bad=value;bad.manifest[0]=0;
    if(g2_root_offer_encode(&bad,invalid))goto done;
    ++checks;
    bad=value;bad.entry_root_process=UINT64_MAX;
    if(g2_root_offer_encode(&bad,invalid))goto done;
    ++checks;
    stage="local_nonwaiting_status_pipe";
    if(swprintf_s(name,_countof(name),L"\\\\.\\pipe\\g2-entry-offer-control-%lu",GetCurrentProcessId())<=0)goto done;
    server=CreateNamedPipeW(name,PIPE_ACCESS_INBOUND|FILE_FLAG_FIRST_PIPE_INSTANCE,
        PIPE_TYPE_MESSAGE|PIPE_READMODE_MESSAGE|PIPE_NOWAIT|PIPE_REJECT_REMOTE_CLIENTS,
        1,512,512,0,NULL);
    if(server==INVALID_HANDLE_VALUE)goto done;
    writer=CreateFileW(name,GENERIC_WRITE|FILE_READ_ATTRIBUTES,0,NULL,OPEN_EXISTING,0,NULL);
    if(writer==INVALID_HANDLE_VALUE)goto done;
    if(!ConnectNamedPipe(server,NULL))connect_error=GetLastError();
    if(connect_error && connect_error!=ERROR_PIPE_CONNECTED)goto done;
    if(!SetNamedPipeHandleState(writer,&mode,NULL,NULL) ||
       !GetNamedPipeHandleStateW(writer,&queried,NULL,NULL,NULL,NULL,0) ||
       !(queried&PIPE_NOWAIT) || !GetNamedPipeServerProcessId(writer,&pid) ||
       pid!=GetCurrentProcessId())goto done;
    stage="complete_one_message";
    if(!WriteFile(writer,frame,(DWORD)n,&written,NULL)||written!=(DWORD)n||
       !ReadFile(server,got,sizeof(got),&received,NULL)||received!=written||memcmp(frame,got,received))
        goto done;
    ok=TRUE;
done:
    if(writer!=INVALID_HANDLE_VALUE&&!CloseHandle(writer))closed=FALSE;
    if(server!=INVALID_HANDLE_VALUE&&!CloseHandle(server))closed=FALSE;
    printf("{\"state\":\"%s\",\"stage\":\"%s\",\"synthetic_shape_cases\":%d,"
           "\"full_frame_bytes\":%d,\"status_writer_bytes\":%lu,\"status_reader_bytes\":%lu,"
           "\"real_nonwaiting_mode\":%s,\"same_server_creator_pid\":%s,\"known_handles_closed\":%s,\"formal_starts\":0}\n",
           ok&&closed?"PASS_ENTRY_OFFER_COMPONENT":"REFUSED_OR_INCOMPLETE",stage,checks,n,written,received,
           (queried&PIPE_NOWAIT)?"true":"false",pid==GetCurrentProcessId()?"true":"false",closed?"true":"false");
    return fflush(stdout)==0&&ok&&closed?0:2;
}
