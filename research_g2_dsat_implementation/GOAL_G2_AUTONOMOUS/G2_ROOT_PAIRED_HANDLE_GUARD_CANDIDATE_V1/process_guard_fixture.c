#include "root_cap_candidate.c"

int main(int argc,char **argv)
{
    HANDLE events[64]={0};STARTUPINFOW si={0};PROCESS_INFORMATION pi={0};
    FILETIME born={0},exited={0},kernel={0},user={0};wchar_t image[PATH_CAP],command[PATH_CAP+32];
    size_t n,i,before=0,after=0,closed=0;DWORD code=STILL_ACTIVE,waited,child_pid=0;
    BOOL allowed=FALSE,issued=FALSE,created=FALSE,terminal=FALSE,all_closed=TRUE,ok;
    if(argc==2&&!strcmp(argv[1],"--child"))return 0;
    if(argc!=2)return 2;n=(size_t)strtoul(argv[1],NULL,10);
    if(n>64||!g2_chain_open_meter(0,160))return 2;C.handle_cap=64;
    for(i=0;i<n;++i){events[i]=CreateEventW(NULL,FALSE,FALSE,NULL);if(!events[i]||!hold(events[i],"fixture_event"))goto finish;}
    before=C.live;g2_entry_clock_guard_enabled=TRUE;
    allowed=root_handle_pair_room();
    if(allowed){
        DWORD units=(DWORD)CALL(O_SELF_IMAGE,sizeof(image),0,GetModuleFileNameW(NULL,image,PATH_CAP));
        if(!units||units>=PATH_CAP||swprintf_s(command,_countof(command),L"\"%s\" --child",image)<0)goto finish;
        si.cb=sizeof(si);issued=TRUE;
        created=(BOOL)CALL(ROOT_CREATE,0,0,CreateProcessW(image,command,NULL,NULL,FALSE,
                                CREATE_SUSPENDED|CREATE_NO_WINDOW,NULL,NULL,&si,&pi));
        if(!created||!pi.hProcess||!pi.hThread)goto unknown;
        C.process=hold(pi.hProcess,"fixture_original_process");C.thread=hold(pi.hThread,"fixture_original_thread");
        after=C.live;
        child_pid=(DWORD)CALL(O_PID,sizeof(DWORD),0,GetProcessId(C.process));
        if(child_pid!=pi.dwProcessId||!CALL(O_TIMES,32,0,GetProcessTimes(C.process,&born,&exited,&kernel,&user))||
           !ft64(born)||ft64(exited)||
           (DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(C.process,0))!=WAIT_TIMEOUT||
           (DWORD)CALL(O_RESUME,0,0,ResumeThread(C.thread))!=1)goto unknown;
        waited=(DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(C.process,5000));
        if(waited!=WAIT_OBJECT_0||!CALL(O_EXIT,sizeof(code),0,GetExitCodeProcess(C.process,&code))||
           !CALL(O_TIMES,32,0,GetProcessTimes(C.process,&born,&exited,&kernel,&user))||
           !ft64(exited)||ft64(exited)<ft64(born))goto unknown;
        terminal=TRUE;
    }else after=C.live;
finish:
    C.tail=TRUE;
    for(i=C.held_count;i>0;--i){Held*h=&C.held[i-1];if(!h->closed&&!h->issued){if(close_held(h->value))++closed;else all_closed=FALSE;}}
    ok=before==n&&all_closed&&C.live==0&&!C.uncertain&&
       ((n<=62&&allowed&&issued&&created&&terminal&&code==0&&after==n+2)||
        (n>62&&!allowed&&!issued&&!created&&!terminal&&after==n&&!strcmp(C.issue,"ROOT_HANDLE_PAIR_RESERVATION")));
    printf("{\"state\":\"%s\",\"before\":%zu,\"allowed\":%s,\"create_issued\":%s,"
           "\"create_returned\":%s,\"after\":%zu,\"child_pid\":%lu,\"child_created\":\"%llu\","
           "\"child_exited\":\"%llu\",\"child_exit\":%lu,\"original_terminal\":%s,\"issue\":\"%s\","
           "\"closed\":%zu,\"all_close_returned\":%s,\"final_live\":%zu,\"formal_starts\":0}\n",
           ok?"PASS_EXPECTED_PROCESS_BOUNDARY":"FAIL",before,allowed?"true":"false",issued?"true":"false",
           created?"true":"false",after,child_pid,(unsigned long long)ft64(born),(unsigned long long)ft64(exited),code,
           terminal?"true":"false",C.issue,closed,all_closed?"true":"false",C.live);
    return ok?0:5;
unknown:
    /* Preserve owned handles if creation or terminal state is unknown. */
    printf("{\"state\":\"UNKNOWN_RETAINED\",\"before\":%zu,\"create_issued\":%s,\"create_returned\":%s,\"formal_starts\":0}\n",
           before,issued?"true":"false",created?"true":"false");fflush(stdout);Sleep(INFINITE);return 6;
}
