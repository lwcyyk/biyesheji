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
    Stamp before = {0}, after = {0};
    wchar_t image[1024], cmd[1152];
    DWORD count, exit_code = MAXDWORD;
    char release = 0;
    const HANDLE self = GetCurrentProcess();

    if (!fixture_meter_init() || !image_fingerprint()) return 82;
    if (!fixture_provider_begin_inherited(provider_args) ||
        !g2_formal_provider_forward(&fixture_providers.set,allowed+6)) return fixture_provider_retain();
    if (reader == out || reader == error || out == error || observer == reader || observer == out || observer == error)
        return 80;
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
        printf("{\"stage\":\"S_SUSPENDED\",\"pid\":%lu,\"created\":\"%llu\","
               "\"owner_process_handle\":\"%llu\",\"launch_copies_closed\":true,"
               "\"self_backing_verified\":true,\"provider_initial_mask\":%lu,\"root_file_id\":\"%s\",\"root_sha256\":\"%s\"}\n",
               before.pid, (unsigned long long)before.created, (unsigned long long)(UINT_PTR)child.hProcess,
               fixture_providers.initial_mask,actual_root_id,actual_root_sha);
        if (fflush(stdout) == 0 && fixture_read_exact(GetStdHandle(STD_INPUT_HANDLE), &release, 1) &&
            (release == 'R' || release == 'X') && read_eof(GetStdHandle(STD_INPUT_HANDLE))) {
            ack = TRUE;
            if (release == 'R')
                resumed = ResumeThread(child.hThread) == 1;
        }
    }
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
    C.tail=TRUE;if(!fixture_provider_end())return fixture_provider_retain();
    printf("{\"stage\":\"ROOT_FINAL\",\"provider_final_mask\":%lu,\"provider_work_calls\":%llu,\"provider_tail_calls\":%llu,\"created\":%s,\"launch_copies_closed\":%s,"
           "\"ack\":%s,\"resumed\":%s,\"terminated\":%s,\"terminal\":%s,"
           "\"originals_closed\":%s,\"S_exit\":%lu,\"S_exited\":\"%llu\"}\n",
           fixture_providers.final_mask,(unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,
           created ? "true" : "false", copies_closed ? "true" : "false", ack ? "true" : "false",
           resumed ? "true" : "false", terminated ? "true" : "false", terminal ? "true" : "false",
           owned_released ? "true" : "false", exit_code, (unsigned long long)after.exited);
    return fflush(stdout) == 0 && created && copies_closed && terminal && owned_released && ack &&
           ((release == 'R' && resumed && !terminated && exit_code == 0) ||
            (release == 'X' && !resumed && terminated && exit_code == 86)) ? 0 : 81;
}
