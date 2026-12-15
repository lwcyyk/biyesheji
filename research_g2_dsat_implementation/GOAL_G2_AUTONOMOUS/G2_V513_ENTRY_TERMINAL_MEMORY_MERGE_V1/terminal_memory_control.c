#include "entry_control_embedded.c"

static G2EntryDispatch probe;

int wmain(int argc, wchar_t **argv)
{
    wchar_t image[PATH_CAP], command[PATH_CAP+32]; DWORD chars, exit_code=STILL_ACTIVE, error;
    STARTUPINFOW startup={0}; PROCESS_INFORMATION child={0};
    FILETIME born={0},gone={0},kernel={0},user={0};
    BOOL observed, identity, process_closed, thread_closed;
    if(argc==2 && !wcscmp(argv[1],L"--subject")) {
        volatile BYTE *memory=(volatile BYTE *)VirtualAlloc(NULL,4U*1024U*1024U,MEM_COMMIT|MEM_RESERVE,PAGE_READWRITE);
        if(!memory) return 10;
        for(size_t i=0;i<4U*1024U*1024U;i+=4096) memory[i]=(BYTE)(i>>12);
        return 0;
    }
    if(argc!=1) return 2;
    ZeroMemory(&C,sizeof(C)); C.handle_cap=HANDLE_CAP; C.work_cap=C.tail_cap=100;
    C.native_work_cap=C.native_tail_cap=800; C.clock_cap=512; C.deadline=1e100;
    if(!QueryPerformanceFrequency(&C.frequency)) return 3;
    chars=GetModuleFileNameW(NULL,image,_countof(image));
    if(!chars || chars>=_countof(image) || swprintf_s(command,_countof(command),L"\"%s\" --subject",image)<=0) return 4;
    startup.cb=sizeof(startup);
    if(!CreateProcessW(image,command,NULL,NULL,FALSE,CREATE_NO_WINDOW,NULL,NULL,&startup,&child)) return 5;
    if(WaitForSingleObject(child.hProcess,10000)!=WAIT_OBJECT_0) {
        puts("{\"state\":\"ORIGINAL_RETAINED_UNKNOWN\",\"formal_starts\":0}"); fflush(stdout);
        WaitForSingleObject(child.hProcess,INFINITE); return 6;
    }
    identity=GetProcessId(child.hProcess)==child.dwProcessId &&
             GetProcessTimes(child.hProcess,&born,&gone,&kernel,&user) && ft64(born) && ft64(gone)>=ft64(born) &&
             GetExitCodeProcess(child.hProcess,&exit_code) && exit_code==0;
    probe.terminal=identity; probe.birth.process=child.hProcess;
    probe.keeper.root=child.hProcess; probe.keeper.root_exited=ft64(gone);
    C.tail=TRUE;
    observed=g2_entry_observe_root_terminal_memory(&probe); error=C.last_error;
    thread_closed=CloseHandle(child.hThread); process_closed=CloseHandle(child.hProcess);
    printf("{\"schema\":\"g2-v513-terminal-memory/1\",\"subject_pid\":%lu,\"subject_created\":\"%llu\","
           "\"subject_exited\":\"%llu\",\"subject_exit\":%lu,\"original_identity_terminal\":%s,"
           "\"memory_observed\":%s,\"error\":%lu,\"peak_working\":%llu,\"peak_commit\":%llu,"
           "\"selected_tail_calls\":%llu,\"native_tail_calls\":%llu,\"originals_closed\":%s,\"formal_starts\":0}\n",
           child.dwProcessId,(unsigned long long)ft64(born),(unsigned long long)ft64(gone),exit_code,
           identity?"true":"false",observed?"true":"false",error,
           (unsigned long long)probe.root_terminal_peak_working,(unsigned long long)probe.root_terminal_peak_commit,
           (unsigned long long)C.tail_calls,(unsigned long long)C.native_tail,
           thread_closed&&process_closed?"true":"false");
    return identity && thread_closed && process_closed ? 0 : 7;
}
