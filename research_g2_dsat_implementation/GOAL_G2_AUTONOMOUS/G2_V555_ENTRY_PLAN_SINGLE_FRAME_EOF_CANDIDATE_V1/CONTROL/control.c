#include "entry_candidate_embedded.c"

static int plan_case(unsigned index,const char *label,const char *expected)
{
    HANDLE saved=GetStdHandle(STD_INPUT_HANDLE),reader=INVALID_HANDLE_VALUE,writer=INVALID_HANDLE_VALUE;
    wchar_t name[128], path[PATH_CAP], received_path[PATH_CAP];
    char tail[PATH_CAP*3],frame[G2_PLAN_FRAME_CAP],got_digest[65];
    DWORD sent=0,error=0;
    int bytes,matched=0;
    BOOL accepted=FALSE,closed=TRUE;
    ZeroMemory(&C,sizeof(C));
    if(!g2_chain_open_meter(16384,16))return 0;
    if(swprintf_s(name,_countof(name),L"\\\\.\\pipe\\g2-entry-plan-v555-%lu-%u",GetCurrentProcessId(),index)<=0 ||
       swprintf_s(path,_countof(path),L"%s\\G2_V555_FIXTURE_PLAN.json",RESEARCH_PATH)<=0 ||
       !WideCharToMultiByte(CP_UTF8,0,path,-1,tail,sizeof(tail),NULL,NULL))
        return 0;
    bytes=snprintf(frame,sizeof(frame),"%s%s\n%s\n",G2_PLAN_PREFIX,G2_ROOT_SHA,tail);
    if(bytes<=0 || (size_t)bytes>=sizeof(frame))return 0;
    if(index==4)frame[0]='X';

    reader=CreateNamedPipeW(name,PIPE_ACCESS_INBOUND|FILE_FLAG_FIRST_PIPE_INSTANCE,
           PIPE_TYPE_MESSAGE|PIPE_READMODE_MESSAGE|PIPE_NOWAIT|PIPE_REJECT_REMOTE_CLIENTS,
           1,G2_PLAN_FRAME_CAP,G2_PLAN_FRAME_CAP,0,NULL);
    if(reader==INVALID_HANDLE_VALUE)goto done;
    writer=CreateFileW(name,GENERIC_WRITE,0,NULL,OPEN_EXISTING,0,NULL);
    if(writer==INVALID_HANDLE_VALUE)goto done;
    if(!ConnectNamedPipe(reader,NULL))error=GetLastError();
    if(error&&error!=ERROR_PIPE_CONNECTED)goto done;
    if(index!=3 && (!WriteFile(writer,frame,(DWORD)bytes,&sent,NULL)||sent!=(DWORD)bytes))goto done;
    if(index==2 && (!WriteFile(writer,"X",1,&sent,NULL)||sent!=1))goto done;
    if(index!=1) {
        if(!CloseHandle(writer))goto done;
        writer=INVALID_HANDLE_VALUE;
    }
    if(!SetStdHandle(STD_INPUT_HANDLE,reader))goto done;
    accepted=entry_receive_dispatch_plan(received_path,got_digest);
    matched=(accepted==(!expected)) && !strcmp(C.issue,expected?expected:"") &&
            (!accepted || (!_wcsicmp(received_path,path)&&!strcmp(got_digest,G2_ROOT_SHA)));
done:
    if(!SetStdHandle(STD_INPUT_HANDLE,saved))closed=FALSE;
    if(writer!=INVALID_HANDLE_VALUE && !CloseHandle(writer))closed=FALSE;
    if(reader!=INVALID_HANDLE_VALUE && !CloseHandle(reader))closed=FALSE;
    printf("{\"case\":\"%s\",\"accepted\":%s,\"issue\":\"%s\",\"body_read_requests\":%llu,"
           "\"work_calls\":%llu,\"closed\":%s,\"pass\":%s}\n",label,accepted?"true":"false",C.issue,
           (unsigned long long)C.source_read_requests,(unsigned long long)C.work_calls,closed?"true":"false",
           matched&&closed?"true":"false");
    fflush(stdout);
    return matched&&closed;
}

int wmain(void)
{
    BOOL ok=TRUE;
    if(!plan_case(0,"single_complete_and_closed",NULL))ok=FALSE;
    if(!plan_case(1,"writer_left_open","ENTRY_DISPATCH_EOF_TIMEOUT"))ok=FALSE;
    if(!plan_case(2,"extra_frame","ENTRY_DISPATCH_EXTRA_FRAME"))ok=FALSE;
    if(!plan_case(3,"closed_without_frame","ENTRY_DISPATCH_FRAME_MISSING"))ok=FALSE;
    if(!plan_case(4,"malformed_complete_frame","ENTRY_DISPATCH_FRAME"))ok=FALSE;
    return ok?0:2;
}
