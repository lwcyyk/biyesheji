/* Included by the component after the fixed Origin15 provider table. */
static DWORD observer_pid, observer_exit = STILL_ACTIVE;
static uint64_t observer_created, observer_exited;

static BOOL observer_child(int argc, wchar_t **argv)
{
    HANDLE incoming[PROVIDER_COUNT];
    size_t index;

    if (argc != 2 + (int)PROVIDER_COUNT)
        return FALSE;
    for (index = 0; index < PROVIDER_COUNT; ++index) {
        uint64_t value;
        size_t previous;
        DWORD granted;
        Identity observed;

        if (!root_decimal(argv[index + 2], &value) ||
            !value || value >= (uint64_t)(UINT_PTR)INVALID_HANDLE_VALUE)
            return FALSE;
        incoming[index] = (HANDLE)(UINT_PTR)value;
        for (previous = 0; previous < index; ++previous)
            if (incoming[index] == incoming[previous])
                return FALSE;
        if (!root_query_handle(incoming[index], G2_SOURCE_OBSERVER_ACCESS, &granted))
            return FALSE;
        hold(incoming[index], "inherited_source_metadata");
        if (!file_identity(incoming[index], providers[index].path, &observed, FALSE) ||
            !g2_source_identity_matches(&observed, providers[index].identity, providers[index].bytes))
            return FALSE;
    }
    return C.source_read_requests == 0;
}

static BOOL observer_handoff(void)
{
    STARTUPINFOEXW startup = {0};
    PROCESS_INFORMATION process = {0};
    SIZE_T needed = 0;
    wchar_t image[PATH_CAP];
    wchar_t command[PATH_CAP + 224];
    FILETIME born = {0}, ended = {0}, kernel = {0}, user = {0};
    int used, added;
    size_t index;
    BOOL ok = FALSE;
    BOOL attributes_ready = FALSE;
    DWORD chars;
    DWORD waited;
    LPPROC_THREAD_ATTRIBUTE_LIST attributes = (LPPROC_THREAD_ATTRIBUTE_LIST)attribute_storage;

    chars = (DWORD)CALL(O_SELF_IMAGE, sizeof(image), 0,
                        GetModuleFileNameW(NULL, image, PATH_CAP));
    if (!chars || chars >= PATH_CAP || !safe_path(image) ||
        !beneath(image, RESEARCH_PATH))
        return fail("OBSERVER_COMPONENT_IMAGE", C.last_error);
    used = swprintf_s(command, _countof(command), L"\"%s\" --observe", image);
    if (used < 0)
        return fail("OBSERVER_COMPONENT_COMMAND", 0);
    for (index = 0; index < PROVIDER_COUNT; ++index) {
        added = swprintf_s(command + used, _countof(command) - (size_t)used, L" %llu",
                           (unsigned long long)(UINT_PTR)observers[index]);
        if (added < 0)
            return fail("OBSERVER_COMPONENT_COMMAND", 0);
        used += added;
    }
    if (CALL(O_ATTRIBUTE_SIZE, sizeof(needed), 0,
             InitializeProcThreadAttributeList(NULL, 1, 0, &needed)) ||
        C.last_error != ERROR_INSUFFICIENT_BUFFER || !needed || needed > sizeof(attribute_storage))
        return fail("OBSERVER_ATTRIBUTE_SIZE", C.last_error);
    if (!CALL(O_ATTRIBUTE_INIT, 0, 0,
              InitializeProcThreadAttributeList(attributes, 1, 0, &needed)))
        return fail("OBSERVER_ATTRIBUTE_INIT", C.last_error);
    attributes_ready = TRUE;
    if (!CALL(O_ATTRIBUTE_UPDATE, 0, 0,
              UpdateProcThreadAttribute(attributes, 0, PROC_THREAD_ATTRIBUTE_HANDLE_LIST,
                                        observers, sizeof(observers), NULL, NULL))) {
        fail("OBSERVER_ATTRIBUTE_LIST", C.last_error);
        goto done;
    }
    startup.StartupInfo.cb = sizeof(startup);
    startup.lpAttributeList = attributes;
    if (!CALL(O_CREATE, 0, 0,
              CreateProcessW(image, command, NULL, NULL, TRUE,
                             EXTENDED_STARTUPINFO_PRESENT | CREATE_NO_WINDOW,
                             NULL, NULL, &startup.StartupInfo, &process))) {
        fail("OBSERVER_COMPONENT_CREATE", C.last_error);
        goto done;
    }
    hold(process.hProcess, "observer_original_process");
    hold(process.hThread, "observer_original_primary_thread");
    observer_pid = (DWORD)CALL(O_PID, sizeof(observer_pid), 0, GetProcessId(process.hProcess));
    if (!observer_pid || observer_pid != process.dwProcessId ||
        !CALL(O_TIMES, 32, 0, GetProcessTimes(process.hProcess, &born, &ended, &kernel, &user))) {
        fail("OBSERVER_COMPONENT_BIRTH", C.last_error);
        goto done;
    }
    observer_created = ft64(born);
    if (!observer_created || !close_held(process.hThread))
        goto done;
    C.tail = TRUE;
    for (index = 0; index < PROVIDER_COUNT; ++index)
        if (!close_held(observers[index]))
            goto done;

    waited = (DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(process.hProcess, 5000));
    if (waited != WAIT_OBJECT_0 ||
        !CALL(O_EXIT, sizeof(observer_exit), 0, GetExitCodeProcess(process.hProcess, &observer_exit)) ||
        !CALL(O_TIMES, 32, 0, GetProcessTimes(process.hProcess, &born, &ended, &kernel, &user)) ||
        ft64(born) != observer_created || ft64(ended) < observer_created || observer_exit != 0) {
        fail("OBSERVER_COMPONENT_TERMINAL", C.last_error);
        goto done;
    }
    observer_exited = ft64(ended);
    ok = close_held(process.hProcess);

done:
    if (attributes_ready && !CALL(O_ATTRIBUTE_DELETE, 0, 0,
                                   (DeleteProcThreadAttributeList(attributes), 1)))
        ok = FALSE;
    return ok;
}
