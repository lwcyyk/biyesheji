/* Ordinary fixture only. This program does not call the formal role entry. */
static int root_fixture(HANDLE reader, HANDLE out, HANDLE error, HANDLE observer, wchar_t **provider_args)
{
    SECURITY_ATTRIBUTES security = {sizeof(security), NULL, TRUE};
    STARTUPINFOEXW startup = {0};
    PROCESS_INFORMATION child = {0};
    SIZE_T width = 0;
    HANDLE allowed[6+2*G2_FORMAL_PROVIDER_COUNT] = {0};
    BOOL attrs_live = FALSE, created = FALSE, copies_closed = TRUE, resumed = FALSE;
    BOOL terminal = FALSE, terminated = FALSE, owned_released = FALSE, ack = FALSE;
    Stamp before = {0}, after = {0}, own={0}, sender={0};
    HANDLE ack_reader=NULL, receipt_guard=NULL, issuer_guard=NULL;
    G2RootReleaseBinding release={0};
    G2RootReleaseSeen seen={0};
    char birth_notice_sha[65]={0};
    BOOL birth_notice_written=FALSE;
    char joint[65], manifest[512], ack_error[96]={0};
    uint64_t ack_start=0, ack_calls=0, ack_input_start=0, ack_reads=0;
    wchar_t image[1024], cmd[1152];
    DWORD count, exit_code = MAXDWORD;
    const HANDLE self = GetCurrentProcess();

    if (!fixture_meter_init() || !image_fingerprint()) return 82;
    if (!fixture_provider_begin_inherited(provider_args) ||
        !g2_formal_provider_forward(&fixture_providers.set,allowed+6)) return fixture_provider_retain();
    if (reader == out || reader == error || out == error || observer == reader || observer == out || observer == error)
        return 80;
    if (!stamp(self,&own) || !stamp(observer,&sender) || own.exited || sender.exited ||
        !proof_set(joint,manifest)) return 82;
    ack_reader=GetStdHandle(STD_INPUT_HANDLE);
    if (!g2_ack_reader_identity(ack_reader,reader,sender.pid,
                          G2_S_FRAME_FILE_TYPE,G2_S_FRAME_PIPE_STATE,G2_ISSUER_PIPE_SERVER) ||
        !hold(ack_reader,"fixture_ack_stdin_reader") ||
        !CALL(O_DUPLICATE_HANDLE,0,0,DuplicateHandle(self,reader,self,&receipt_guard,0,FALSE,DUPLICATE_SAME_ACCESS)) ||
        !hold(receipt_guard,"fixture_preserved_receipt_guard") ||
        !CALL(O_DUPLICATE_HANDLE,0,0,DuplicateHandle(self,observer,self,&issuer_guard,
                 PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE,FALSE,0)) ||
        !hold(issuer_guard,"fixture_preserved_issuer_query"))
        return fixture_provider_retain();
    allowed[0] = CreateFileW(L"NUL", GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE,
                             &security, OPEN_EXISTING, 0, NULL);
    allowed[1] = out; allowed[2] = error; allowed[4] = reader; allowed[5] = observer;
    if (allowed[0] == INVALID_HANDLE_VALUE ||
        !DuplicateHandle(self, self, self, &allowed[3], PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE,
                         TRUE, 0))
        goto finish;
    count = fixture_role_path(L"s.exe", image) ? (DWORD)wcslen(image) : 0;
    if (!count || count >= _countof(image) ||
        swprintf_s(cmd, _countof(cmd), L"\"%s\" --check %llu %llu %llu", image,
                   (unsigned long long)(UINT_PTR)allowed[3],
                   (unsigned long long)(UINT_PTR)reader,
                   (unsigned long long)(UINT_PTR)observer) < 0)
        goto finish;
    {size_t used=wcsnlen(cmd,_countof(cmd));
     for(size_t i=6;i<_countof(allowed);++i){int added=swprintf_s(cmd+used,_countof(cmd)-used,L" %llu",(unsigned long long)(UINT_PTR)allowed[i]);
       if(added<0)goto finish;used+=(size_t)added;}}
    if (InitializeProcThreadAttributeList(NULL, 1, 0, &width) ||
        GetLastError() != ERROR_INSUFFICIENT_BUFFER || !width || width > 4096)
        goto finish;
    startup.lpAttributeList = HeapAlloc(GetProcessHeap(), 0, width);
    if (!startup.lpAttributeList || !InitializeProcThreadAttributeList(startup.lpAttributeList, 1, 0, &width))
        goto finish;
    attrs_live = TRUE;
    if (!UpdateProcThreadAttribute(startup.lpAttributeList, 0, PROC_THREAD_ATTRIBUTE_HANDLE_LIST,
                                   allowed, sizeof(allowed), NULL, NULL))
        goto finish;
    startup.StartupInfo.cb = sizeof(startup);
    startup.StartupInfo.dwFlags = STARTF_USESTDHANDLES;
    startup.StartupInfo.hStdInput = allowed[0];
    startup.StartupInfo.hStdOutput = out;
    startup.StartupInfo.hStdError = error;
    created = CreateProcessW(image, cmd, NULL, NULL, TRUE,
                              CREATE_SUSPENDED | EXTENDED_STARTUPINFO_PRESENT | CREATE_NO_WINDOW,
                              NULL, NULL, &startup.StartupInfo, &child);
finish:
    if (attrs_live)
        DeleteProcThreadAttributeList(startup.lpAttributeList);
    if (startup.lpAttributeList)
        copies_closed = HeapFree(GetProcessHeap(), 0, startup.lpAttributeList);
    for (size_t i = 0; i < 6; ++i)
        if (allowed[i] && allowed[i] != INVALID_HANDLE_VALUE && !CloseHandle(allowed[i])) copies_closed = FALSE;
    for (size_t i = 6; i < _countof(allowed); ++i)
        if (allowed[i] && !close_held(allowed[i])) copies_closed = FALSE;
    if (created && copies_closed && stamp(child.hProcess, &before) && !before.exited) {
        HANDLE raw=GetStdHandle(STD_OUTPUT_HANDLE);
        FILE_ID_INFO file_id={0};
        FILE_STANDARD_INFO standard={0};
        G2BirthNotice notice={0};
        BYTE prefix[G2_BIRTH_NOTICE_BYTES];
        DWORD n=0;
        if(raw && raw!=INVALID_HANDLE_VALUE &&
           CALL(O_ID,sizeof(file_id),0,GetFileInformationByHandleEx(raw,FileIdInfo,&file_id,sizeof(file_id))) &&
           CALL(O_STANDARD,sizeof(standard),0,GetFileInformationByHandleEx(raw,FileStandardInfo,&standard,sizeof(standard))) &&
           !standard.EndOfFile.QuadPart && !standard.DeletePending && !standard.Directory && standard.NumberOfLinks==1) {
            notice.root_pid=own.pid;
            notice.root_created=own.created;
            notice.child_pid=before.pid;
            notice.child_created=before.created;
            notice.root_local_child_handle=(UINT_PTR)child.hProcess;
            strcpy_s(notice.manifest_sha,sizeof(notice.manifest_sha),C.manifest_sha);
            memcpy(notice.raw_file_id,&file_id,sizeof(notice.raw_file_id));
            if(g2_notice_encode(&notice,prefix)) {
                hash_memory(prefix,sizeof(prefix),birth_notice_sha);
                birth_notice_written=CALL_IO(O_WRITE,0,sizeof(prefix),
                                     WriteFile(raw,prefix,sizeof(prefix),&n,NULL),n) && n==sizeof(prefix);
            }
        }
        if (birth_notice_written) {
            release.issuer=(G2AckProcessRef){sender.pid,sender.created};
            release.root=(G2AckProcessRef){own.pid,own.created};
            release.supervisor=(G2AckProcessRef){before.pid,before.created};
            strcpy_s(release.manifest_sha,sizeof(release.manifest_sha),C.manifest_sha);
            ack_start=C.work_calls;
            ack_input_start=C.source_read_requests;
            ack=g2_receive_root_release(ack_reader,receipt_guard,issuer_guard,child.hProcess,&release,&seen);
            ack_calls=C.work_calls-ack_start;
            ack_reads=C.source_read_requests-ack_input_start;
            strcpy_s(ack_error,sizeof(ack_error),C.issue);
        }
    }
    if (!ack) C.tail=TRUE;
    if (!close_held(ack_reader) || !close_held(receipt_guard) || !close_held(issuer_guard))
        return fixture_provider_retain();
    if (ack && !C.issue[0] && !C.uncertain)
        resumed=ResumeThread(child.hThread)==1;
    if (created) {
        /* A controlled refusal owns only the suspended fixture child. */
        if (!resumed)
            terminated = TerminateProcess(child.hProcess, 86);
        terminal = WaitForSingleObject(child.hProcess, 6000) == WAIT_OBJECT_0;
        if (!terminal && resumed) {
            terminated = TerminateProcess(child.hProcess, 87);
            terminal = WaitForSingleObject(child.hProcess, 3000) == WAIT_OBJECT_0;
        }
        if (terminal)
            terminal = stamp(child.hProcess, &after) && after.pid == before.pid &&
                       after.created == before.created && after.exited >= after.created &&
                       GetExitCodeProcess(child.hProcess, &exit_code);
        if (!terminal) {
            /* Keep the only authoritative originals during unresolved state. */
            puts("{\"stage\":\"ORIGINAL_RETAINED_UNKNOWN\"}");
            fflush(stdout);
            WaitForSingleObject(child.hProcess, INFINITE);
            return 89;
        }
        {
            const BOOL thread_closed = CloseHandle(child.hThread);
            const BOOL process_closed = CloseHandle(child.hProcess);
            owned_released = thread_closed && process_closed;
        }
    }
    C.tail=TRUE;
    if (C.uncertain) return fixture_provider_retain();
    /* The known refusal issue survives in ack_error while the terminal sources are closed. */
    if (ack_error[0]) C.issue[0]=0;
    if(!fixture_provider_end())return fixture_provider_retain();
    printf("{\"stage\":\"ROOT_FINAL\",\"provider_final_mask\":%lu,\"provider_work_calls\":%llu,\"provider_tail_calls\":%llu,\"created\":%s,\"launch_copies_closed\":%s,"
           "\"birth_notice_written\":%s,\"birth_notice_sha256\":\"%s\",\"provider_initial_mask\":%lu,"
           "\"ack\":%s,\"ack_eof\":%s,\"ack_sha256\":\"%s\",\"receipt_peek_sha256\":\"%s\","
           "\"ack_calls\":%llu,\"ack_read_bytes\":%llu,\"ack_issue\":\"%s\","
           "\"resumed\":%s,\"terminated\":%s,\"terminal\":%s,"
           "\"originals_closed\":%s,\"S_exit\":%lu,\"S_exited\":\"%llu\"}\n",
           fixture_providers.final_mask,(unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,
           created ? "true" : "false", copies_closed ? "true" : "false",
           birth_notice_written?"true":"false",birth_notice_sha,fixture_providers.initial_mask,
           ack ? "true" : "false", seen.ack_eof ? "true" : "false", seen.ack_sha, seen.receipt_sha,
           (unsigned long long)ack_calls, (unsigned long long)ack_reads, ack_error,
           resumed ? "true" : "false", terminated ? "true" : "false", terminal ? "true" : "false",
           owned_released ? "true" : "false", exit_code, (unsigned long long)after.exited);
    return fflush(stdout) == 0 && created && copies_closed && terminal && owned_released && ack &&
           resumed && !terminated && exit_code == 0 ? 0 : 81;
}
