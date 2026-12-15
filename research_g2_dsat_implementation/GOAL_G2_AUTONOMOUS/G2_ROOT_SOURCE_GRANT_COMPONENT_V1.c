#define wmain embedded_supervisor_main
#include "g2_native_supervisor_v29.c"
#undef wmain
#include "g2_root_source_grant_v1.h"

#define ROOT_TEST_DIR RESEARCH_PATH L"\\G2_NATIVE_ROOT_SOURCE_GRANT_BUILD_V1"
#define ROOT_TEST_IMAGE ROOT_TEST_DIR L"\\g2_root_source_grant_component.exe"
#define ROOT_TEST_SHADOW ROOT_TEST_DIR L"\\identical-shadow.raw"

static Pin original;
static G2RootSourceGrant issued;
static G2ChainTerminal cases[2];
static BOOL pinned_after_both;

static int observe(int argc, wchar_t **argv)
{
    uint64_t length;
    char id[49], sha[65];
    size_t i;
    Pin verified = {0};
    G2RootSourceGrant grant = {0};
    int result = 2;

    if (argc != 8 || !g2_chain_open_meter(0, 8) ||
        !root_decimal(argv[2], &length) || wcslen(argv[3]) != 48 || wcslen(argv[4]) != 64)
        return 2;
    for (i = 0; i < 48; ++i) {
        if (argv[3][i] > 127)
            return 2;
        id[i] = (char)argv[3][i];
    }
    id[48] = 0;
    for (i = 0; i < 64; ++i) {
        if (argv[4][i] > 127)
            return 2;
        sha[i] = (char)argv[4][i];
    }
    sha[64] = 0;
    if (g2_parse_root_source_grant(argc, argv, 5, &grant) &&
        g2_accept_root_source_grant(&grant, ROOT_TEST_IMAGE, length, id, sha, &verified)) {
        result = 0;
    } else if (!strcmp(C.issue, "ROOT_SOURCE_GRANT_BACKING") && C.issue_error == 0xC00000D4UL) {
        result = 3;
    }
    if (!release_all() || C.source_read_requests)
        result = 2;
    return result;
}

static BOOL launch(const G2RootSourceGrant *grant, G2ChainTerminal *result)
{
    wchar_t line[PATH_CAP + 220];
    char id[49];
    HANDLE inherited[2] = {grant->metadata, grant->mapping};
    PROCESS_INFORMATION pi = {0};
    STARTUPINFOEXW startup = {0};
    PPROC_THREAD_ATTRIBUTE_LIST attrs = (PPROC_THREAD_ATTRIBUTE_LIST)attribute_storage;
    SIZE_T bytes = 0;
    FILETIME born = {0}, ended = {0}, kernel = {0}, user = {0};
    BOOL ok = FALSE;

    identity_text(original.identity.id, id);
    if (swprintf_s(line, _countof(line), L"\"%s\" --observe %lld %S %S", ROOT_TEST_IMAGE,
                  (long long)original.identity.bytes, id, original.sha) < 0 ||
        !g2_append_root_source_grant(line, _countof(line), grant))
        return FALSE;
    if (CALL(O_ATTRIBUTE_SIZE, sizeof(bytes), 0, InitializeProcThreadAttributeList(NULL, 1, 0, &bytes)) ||
        C.last_error != ERROR_INSUFFICIENT_BUFFER || !bytes || bytes > sizeof(attribute_storage))
        return FALSE;
    if (!CALL(O_ATTRIBUTE_INIT, 0, 0, InitializeProcThreadAttributeList(attrs, 1, 0, &bytes)))
        return FALSE;
    if (!CALL(O_ATTRIBUTE_UPDATE, 0, 0, UpdateProcThreadAttribute(attrs, 0,
                  PROC_THREAD_ATTRIBUTE_HANDLE_LIST, inherited, sizeof(inherited), NULL, NULL)))
        goto finish;
    startup.StartupInfo.cb = sizeof(startup);
    startup.lpAttributeList = attrs;
    if (!CALL(G2_CHAIN_CREATE_OP, 0, 0, CreateProcessW(ROOT_TEST_IMAGE, line, NULL, NULL, TRUE,
                  DETACHED_PROCESS | EXTENDED_STARTUPINFO_PRESENT, NULL, ROOT_TEST_DIR,
                  &startup.StartupInfo, &pi)))
        goto finish;
    hold(pi.hProcess, "original_root_source_component");
    hold(pi.hThread, "original_root_source_component_thread");
    result->pid = (DWORD)CALL(O_PID, 4, 0, GetProcessId(pi.hProcess));
    if (result->pid != pi.dwProcessId || !close_held(pi.hThread) ||
        (DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(pi.hProcess, 5000)) != WAIT_OBJECT_0 ||
        !CALL(O_EXIT, 4, 0, GetExitCodeProcess(pi.hProcess, &result->outcome)) ||
        !CALL(O_TIMES, 32, 0, GetProcessTimes(pi.hProcess, &born, &ended, &kernel, &user)) ||
        !ft64(born) || ft64(ended) < ft64(born))
        goto finish;
    result->created = ft64(born);
    result->exited = ft64(ended);
    ok = close_held(pi.hProcess);
finish:
    return CALL(O_ATTRIBUTE_DELETE, 0, 0, (DeleteProcThreadAttributeList(attrs), 1)) && ok;
}

static BOOL exercise(const wchar_t *expected)
{
    G2RootSourceGrant different;
    HANDLE shadow;
    Identity shadow_id;
    size_t i;

    if (wcslen(expected) != 64)
        return FALSE;
    wcscpy_s(original.path, PATH_CAP, ROOT_TEST_IMAGE);
    original.handle = open_file(original.path, GENERIC_READ | READ_CONTROL, FILE_SHARE_READ,
                               OPEN_EXISTING, FALSE, FALSE, NULL);
    if (!original.handle || !file_identity(original.handle, original.path, &original.identity, FALSE) ||
        !hash_handle(original.handle, &original.identity, original.sha, NULL, 0))
        return FALSE;
    for (i=0;i<64;++i)
        if (expected[i] != original.sha[i])
            return FALSE;
    if (!g2_issue_root_source_grant(&original, &issued))
        return FALSE;
    shadow = open_file(ROOT_TEST_SHADOW, GENERIC_READ | READ_CONTROL, FILE_SHARE_READ,
                      OPEN_EXISTING, FALSE, FALSE, NULL);
    if (!shadow || !file_identity(shadow, ROOT_TEST_SHADOW, &shadow_id, FALSE) ||
        shadow_id.bytes != original.identity.bytes ||
        !memcmp(shadow_id.id, original.identity.id, sizeof(shadow_id.id)))
        return FALSE;
    different = issued;
    different.mapping = g2_source_map_grant(shadow);
    if (!different.mapping || !launch(&issued, &cases[0]) || cases[0].outcome != 0 ||
        !launch(&different, &cases[1]) || cases[1].outcome != 3 ||
        C.source_read_requests != (uint64_t)original.identity.bytes + 1)
        return FALSE;
    pinned_after_both = same_file_end(original.handle, &original.identity);
    return pinned_after_both;
}

int wmain(int argc, wchar_t **argv)
{
    BOOL ok;
    size_t i;
    if (argc > 1 && !wcscmp(argv[1], L"--observe"))
        return observe(argc, argv);
    if (argc != 2 || !g2_chain_open_meter(SOURCE_CAP, 20))
        return 2;
    ok = exercise(argv[1]);
    if (!release_all())
        ok = FALSE;
    printf("{\"passed\":%s,\"pinned_after_receivers\":%s,\"issuer_body_requests\":%llu,"
           "\"image_bytes\":%lld,\"live_handles\":%zu,\"formal_starts\":0,\"cases\":[",
           ok?"true":"false", pinned_after_both?"true":"false",
           (unsigned long long)C.source_read_requests, (long long)original.identity.bytes, C.live);
    for (i=0;i<_countof(cases);++i)
        printf("%s{\"pid\":%lu,\"created\":\"%llu\",\"terminal\":\"%llu\",\"exit\":%lu}",
               i?",":"", cases[i].pid, (unsigned long long)cases[i].created,
               (unsigned long long)cases[i].exited, cases[i].outcome);
    puts("]}");
    return ok ? 0 : 2;
}
