/* Synthetic Entry role: retain original ROOT and expose only a pre-resume notice. */
static int entry_fixture(HANDLE reader,HANDLE s_out,HANDLE s_err,HANDLE r_in,HANDLE r_out,HANDLE r_err,HANDLE observer,wchar_t **provider_args)
{
    HANDLE allowed[7+2*G2_FORMAL_PROVIDER_COUNT]={reader,s_out,s_err,r_in,r_out,r_err,observer};
    STARTUPINFOEXW startup={0}; PROCESS_INFORMATION child={0};
    SIZE_T width=0; BOOL attrs=FALSE,created=FALSE,closed=TRUE,resumed=FALSE,terminal=FALSE,stopped=FALSE;
    BOOL originals_closed=FALSE; Stamp before={0},after={0}; DWORD count,exit_code=MAXDWORD;
    wchar_t image[1024],command[1200]; char ack=0,joint[65],manifest[512];
    for(size_t i=0;i<7;++i){
        if(!allowed[i]||allowed[i]==INVALID_HANDLE_VALUE)return 90;
        for(size_t j=0;j<i;++j)if(allowed[i]==allowed[j])return 90;
    }
    if(!fixture_meter_init())return 93;
    if(!image_fingerprint()||!root_source_fingerprint()||!proof_set(joint,manifest))goto finish;
    if(!fixture_provider_begin_inherited(provider_args)||
       !g2_formal_provider_forward(&fixture_providers.set,allowed+7))return fixture_provider_retain();
    for(size_t i=7;i<_countof(allowed);++i){
        if(!allowed[i]||allowed[i]==INVALID_HANDLE_VALUE)return fixture_provider_retain();
        for(size_t j=0;j<i;++j)if(allowed[i]==allowed[j])return fixture_provider_retain();
    }
    count=fixture_role_path(L"root.exe",image)?(DWORD)wcslen(image):0;
    if(!count||count>=_countof(image)||swprintf_s(command,_countof(command),
       L"\"%s\" --fixture-root %llu %llu %llu %llu",image,
       (unsigned long long)(UINT_PTR)reader,(unsigned long long)(UINT_PTR)s_out,
       (unsigned long long)(UINT_PTR)s_err,(unsigned long long)(UINT_PTR)observer)<0)goto finish;
    {size_t used=wcsnlen(command,_countof(command));
     for(size_t i=7;i<_countof(allowed);++i){int added=swprintf_s(command+used,_countof(command)-used,L" %llu",(unsigned long long)(UINT_PTR)allowed[i]);
       if(added<0)goto finish;used+=(size_t)added;}}
    if(InitializeProcThreadAttributeList(NULL,1,0,&width)||GetLastError()!=ERROR_INSUFFICIENT_BUFFER||!width||width>4096)goto finish;
    startup.lpAttributeList=HeapAlloc(GetProcessHeap(),0,width);
    if(!startup.lpAttributeList||!InitializeProcThreadAttributeList(startup.lpAttributeList,1,0,&width))goto finish;
    attrs=TRUE;
    if(!UpdateProcThreadAttribute(startup.lpAttributeList,0,PROC_THREAD_ATTRIBUTE_HANDLE_LIST,
                                 allowed,sizeof(allowed),NULL,NULL))goto finish;
    startup.StartupInfo.cb=sizeof(startup);startup.StartupInfo.dwFlags=STARTF_USESTDHANDLES;
    startup.StartupInfo.hStdInput=r_in;startup.StartupInfo.hStdOutput=r_out;startup.StartupInfo.hStdError=r_err;
    created=CreateProcessW(image,command,NULL,NULL,TRUE,CREATE_SUSPENDED|EXTENDED_STARTUPINFO_PRESENT|CREATE_NO_WINDOW,
                           NULL,NULL,&startup.StartupInfo,&child);
finish:
    if(attrs)DeleteProcThreadAttributeList(startup.lpAttributeList);
    if(startup.lpAttributeList)closed=HeapFree(GetProcessHeap(),0,startup.lpAttributeList);
    for(size_t i=0;i<7;++i)if(allowed[i]&&!CloseHandle(allowed[i]))closed=FALSE;
    for(size_t i=7;i<_countof(allowed);++i)if(allowed[i]&&!close_held(allowed[i]))closed=FALSE;
    if(created&&closed&&stamp(child.hProcess,&before)&&!before.exited){
        printf("{\"stage\":\"ROOT_SUSPENDED\",\"pid\":%lu,\"created\":\"%llu\","
               "\"owner_process_handle\":\"%llu\",\"launch_copies_closed\":true,\"self_backing_verified\":true,\"provider_initial_mask\":%lu,\"entry_file_id\":\"%s\",\"entry_sha256\":\"%s\","
               "\"root_file_id\":\"%s\",\"root_sha256\":\"%s\",\"manifest\":\"%s\",\"joint\":\"%s\"}\n",
               before.pid,(unsigned long long)before.created,(unsigned long long)(UINT_PTR)child.hProcess,
               fixture_providers.initial_mask,actual_self_id,actual_self_sha,actual_root_id,actual_root_sha,C.manifest_sha,joint);
        if(fflush(stdout)==0&&fixture_read_exact(GetStdHandle(STD_INPUT_HANDLE),&ack,1)&&ack=='R'&&
           read_eof(GetStdHandle(STD_INPUT_HANDLE)))resumed=ResumeThread(child.hThread)==1;
    }
    if(created){
        if(!resumed)stopped=TerminateProcess(child.hProcess,86);
        terminal=WaitForSingleObject(child.hProcess,10000)==WAIT_OBJECT_0;
        if(!terminal){puts("{\"stage\":\"ORIGINAL_RETAINED_UNKNOWN\"}");fflush(stdout);
            WaitForSingleObject(child.hProcess,INFINITE);return 91;}
        terminal=stamp(child.hProcess,&after)&&after.pid==before.pid&&after.created==before.created&&
                 after.exited>=after.created&&GetExitCodeProcess(child.hProcess,&exit_code);
        {BOOL t=CloseHandle(child.hThread),p=CloseHandle(child.hProcess);originals_closed=t&&p;}
    }
    C.tail=TRUE;if(fixture_providers.begun&&!fixture_provider_end())return fixture_provider_retain();
    printf("{\"stage\":\"ENTRY_FINAL\",\"provider_final_mask\":%lu,\"provider_work_calls\":%llu,\"provider_tail_calls\":%llu,\"created\":%s,\"resumed\":%s,\"stopped\":%s,"
           "\"terminal\":%s,\"originals_closed\":%s,\"root_exit\":%lu}\n",
           fixture_providers.final_mask,(unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,
           created?"true":"false",resumed?"true":"false",stopped?"true":"false",
           terminal?"true":"false",originals_closed?"true":"false",exit_code);
    return fflush(stdout)==0&&created&&closed&&resumed&&!stopped&&terminal&&originals_closed&&exit_code==0?0:92;
}
