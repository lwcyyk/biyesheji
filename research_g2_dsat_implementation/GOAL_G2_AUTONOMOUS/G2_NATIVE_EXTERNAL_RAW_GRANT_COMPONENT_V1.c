#define wmain embedded_supervisor_main
#include "g2_native_supervisor_v26.c"
#undef wmain

#define GRANT_TEST_ROOT RESEARCH_PATH L"\\G2_NATIVE_EXTERNAL_RAW_ROLE_BUILD_V1"
#define GRANT_TEST_EXE GRANT_TEST_ROOT L"\\g2_external_raw_grant_component.exe"
static const wchar_t *const test_paths[] = {
    GRANT_TEST_ROOT L"\\grant-fixture-0.raw", GRANT_TEST_ROOT L"\\grant-fixture-1.raw"
};
static Sink originals[2];
static G2RawGrant grants[2];
static G2ChainTerminal observed[4];

static int inspect_grants(int argc, wchar_t **argv)
{
    G2RawGrant rows[2] = {0};
    Sink received[2] = {0};
    size_t i;
    DWORD flags = 0;
    int status = 2;

    if (!g2_chain_open_meter(0, 6))
        return 2;
    if (!g2_parse_raw_grants(argc, argv, 5, rows, 2)) {
        if (!strcmp(C.issue, "EXTERNAL_RAW_GRANT_ALIAS"))
            status = 4;
    } else {
        status = 0;
        for (i = 0; i < _countof(rows); ++i) {
            if (!g2_attach_raw_grant(&rows[i], &received[i], test_paths[i], (DWORD)(64 * i))) {
                status = 3;
                break;
            }
            if (!CALL(O_HANDLE_INFO, 4, 0, GetHandleInformation(rows[i].writer, &flags)) ||
                (flags & HANDLE_FLAG_INHERIT) ||
                !CALL(O_HANDLE_INFO, 4, 0, GetHandleInformation(rows[i].metadata, &flags)) ||
                (flags & HANDLE_FLAG_INHERIT)) {
                status = 2;
                break;
            }
        }
    }
    if (!release_all() || C.source_read_requests)
        return 2;
    return status;
}

static BOOL prepare(void)
{
    size_t i;
    for (i = 0; i < _countof(grants); ++i) {
        Sink *sink = &originals[i];
        G2RawGrant *row = &grants[i];
        sink->guard = open_file(test_paths[i], GENERIC_READ | GENERIC_WRITE | READ_CONTROL,
                                FILE_SHARE_READ | FILE_SHARE_WRITE, CREATE_NEW, FALSE, FALSE, NULL);
        if (!sink->guard || !file_identity(sink->guard, test_paths[i], &sink->initial, FALSE) ||
            sink->initial.bytes != 0)
            return FALSE;
        sink->lock.Offset = (DWORD)(64 * i);
        if (!CALL(O_LOCK, 0, 0, LockFileEx(sink->guard, LOCKFILE_EXCLUSIVE_LOCK |
                  LOCKFILE_FAIL_IMMEDIATELY, 0, 1, 0, &sink->lock)))
            return FALSE;
        sink->locked = TRUE;
        row->writer = open_file(test_paths[i], G2_APPEND_ONLY_MASK,
                                FILE_SHARE_READ | FILE_SHARE_WRITE, OPEN_EXISTING, FALSE, TRUE, NULL);
        row->metadata = g2_source_observer_duplicate(sink->guard, TRUE);
        if (!row->writer || !row->metadata)
            return FALSE;
        identity_text(sink->initial.id, row->identity);
    }
    return TRUE;
}

static BOOL attempt(size_t variant)
{
    /* The helper expects decimal handle slots. The two identities are separate
       non-handle arguments in the fixed command. */
    const wchar_t *expected_mode = L"--inspect-append-grants";
    G2RawGrant pair[2] = {grants[0], grants[1]};
    HANDLE inherited[4];
    STARTUPINFOEXW si = {0};
    PROCESS_INFORMATION pi = {0};
    PPROC_THREAD_ATTRIBUTE_LIST attrs = (PPROC_THREAD_ATTRIBUTE_LIST)attribute_storage;
    wchar_t command[PATH_CAP + 300];
    SIZE_T bytes = 0;
    FILETIME born = {0}, ended = {0}, kernel = {0}, user = {0};
    BOOL ok = FALSE;

    if (variant == 1) {
        pair[0].metadata = grants[1].metadata;
        pair[1].metadata = grants[0].metadata;
    } else if (variant == 2) {
        pair[0].metadata = grants[1].metadata;
    } else if (variant == 3) {
        pair[0].identity[0] = pair[0].identity[0] == '0' ? '1' : '0';
    }
    inherited[0]=grants[0].writer; inherited[1]=grants[0].metadata;
    inherited[2]=grants[1].writer; inherited[3]=grants[1].metadata;
    if (swprintf_s(command, _countof(command),
              L"\"%s\" %s 0 0 0 %s %llu %llu %S %llu %llu %S",
              GRANT_TEST_EXE, expected_mode, G2_RAW_GRANT_FLAG,
              (unsigned long long)(UINT_PTR)pair[0].writer, (unsigned long long)(UINT_PTR)pair[0].metadata, pair[0].identity,
              (unsigned long long)(UINT_PTR)pair[1].writer, (unsigned long long)(UINT_PTR)pair[1].metadata, pair[1].identity) < 0)
        return FALSE;
    if (CALL(O_ATTRIBUTE_SIZE, sizeof(bytes), 0, InitializeProcThreadAttributeList(NULL, 1, 0, &bytes)) ||
        C.last_error != ERROR_INSUFFICIENT_BUFFER || !bytes || bytes > sizeof(attribute_storage))
        return FALSE;
    if (!CALL(O_ATTRIBUTE_INIT, 0, 0, InitializeProcThreadAttributeList(attrs, 1, 0, &bytes)))
        return FALSE;
    if (!CALL(O_ATTRIBUTE_UPDATE, 0, 0, UpdateProcThreadAttribute(attrs, 0,
              PROC_THREAD_ATTRIBUTE_HANDLE_LIST, inherited, sizeof(inherited), NULL, NULL)))
        goto done;
    si.StartupInfo.cb = sizeof(si);
    si.lpAttributeList = attrs;
    if (!CALL(G2_CHAIN_CREATE_OP, 0, 0, CreateProcessW(GRANT_TEST_EXE, command, NULL, NULL, TRUE,
              DETACHED_PROCESS | EXTENDED_STARTUPINFO_PRESENT, NULL, GRANT_TEST_ROOT, &si.StartupInfo, &pi)))
        goto done;
    hold(pi.hProcess, "grant_component_original_process");
    hold(pi.hThread, "grant_component_original_thread");
    observed[variant].pid = pi.dwProcessId;
    if (!close_held(pi.hThread) ||
        (DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(pi.hProcess, 5000)) != WAIT_OBJECT_0 ||
        !CALL(O_EXIT, 4, 0, GetExitCodeProcess(pi.hProcess, &observed[variant].outcome)) ||
        !CALL(O_TIMES, 32, 0, GetProcessTimes(pi.hProcess, &born, &ended, &kernel, &user)) ||
        !ft64(born) || ft64(ended) < ft64(born))
        goto done;
    observed[variant].created = ft64(born);
    observed[variant].exited = ft64(ended);
    ok = close_held(pi.hProcess);
done:
    return CALL(O_ATTRIBUTE_DELETE, 0, 0, (DeleteProcThreadAttributeList(attrs), 1)) && ok;
}

int wmain(int argc, wchar_t **argv)
{
    const DWORD expected[] = {0,3,4,3};
    BOOL ok;
    size_t index;

    if (argc >= 2 && !wcscmp(argv[1], L"--inspect-append-grants"))
        return inspect_grants(argc, argv);
    if (argc != 1 || !g2_chain_open_meter(0, 20))
        return 2;
    ok = prepare();
    for (index = 0; ok && index < _countof(expected); ++index)
        ok = attempt(index) && observed[index].outcome == expected[index];
    C.tail = TRUE;
    for (index = 0; index < _countof(originals); ++index)
        if (originals[index].locked && !CALL(O_UNLOCK, 0, 0, UnlockFileEx(originals[index].guard,
                                                         0, 1, 0, &originals[index].lock)))
            ok = FALSE;
    if (!release_all() || C.source_read_requests)
        ok = FALSE;
    printf("{\"passed\":%s,\"formal_starts\":0,\"body_reads\":%llu,\"live\":%zu,\"cases\":[",
           ok ? "true" : "false", (unsigned long long)C.source_read_requests, C.live);
    for (index = 0; index < _countof(observed); ++index) {
        const G2ChainTerminal *row = &observed[index];
        printf("%s{\"pid\":%lu,\"born\":\"%llu\",\"terminal\":\"%llu\",\"exit\":%lu}",
                index ? "," : "", row->pid, (unsigned long long)row->created,
                (unsigned long long)row->exited, row->outcome);
    }
    puts("]}");
    return ok ? 0 : 2;
}
