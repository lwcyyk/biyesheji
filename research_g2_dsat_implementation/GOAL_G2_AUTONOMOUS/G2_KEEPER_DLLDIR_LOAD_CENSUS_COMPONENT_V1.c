#define wmain embedded_supervisor_main
#include "g2_native_supervisor_v29.c"
#undef wmain

#define FIXTURE_DIR RESEARCH_PATH L"\\G2_KEEPER_DLLDIR_LOAD_CENSUS_BUILD_V1"
#define ENTRY_DIR RESEARCH_PATH L"\\G2_NATIVE_SOURCE_KEEPER_DYNAMIC_BUILD_V1"
#define ENTRY_EXE ENTRY_DIR L"\\keeper_dynamic_release.exe"
#define ENTRY_SHA "c4198a21dd37123c9ca879bc6744a06ee490561240623b4d1509a8750ab3a01f"
#define ENTRY_BYTES 32768U
#define OBSERVE_CREATE ((Op)(O_LAST + 77))
#define OBSERVE_EVENT ((Op)(O_LAST + 78))
#define OBSERVE_CONTINUE ((Op)(O_LAST + 79))
#define OBSERVE_STOP ((Op)(O_LAST + 80))
#define OBSERVE_DLLDIR_SET ((Op)(O_LAST + 81))
#define OBSERVE_DLLDIR_GET ((Op)(O_LAST + 82))
static BOOL dll_directory_set, dll_directory_observed, dll_directory_restored;

typedef struct {
    Pin original;
    BOOL executable;
} LoadedImage;

typedef struct {
    const wchar_t *path;
    HANDLE child;
    Identity initial, final;
    char digest[65];
    BOOL eof;
} RawStream;

static LoadedImage loaded[20];
static Pin entry_original;
static RawStream streams[] = {{FIXTURE_DIR L"\\child.stdout.raw"}, {FIXTURE_DIR L"\\child.stderr.raw"}};
static PROCESS_INFORMATION original;
static uint64_t born, exited;
static DWORD exit_code, event_exit, event_count, breakpoint_count, unload_count;
static size_t image_count;
static BOOL child_started, child_terminal, exit_event, stopped, image_birth;

static BOOL inspect_event_file(HANDLE supplied, BOOL is_executable)
{
    wchar_t resolved[PATH_CAP + 4];
    Identity event_id = {0};
    Pin *pin;
    DWORD count;
    size_t index;

    if (!supplied || supplied == INVALID_HANDLE_VALUE)
        return fail("LOAD_EVENT_NO_ORIGINAL_FILE", 0);
    hold(supplied, "loader_returned_original_file");
    if (image_count == _countof(loaded))
        return fail("LOAD_EVENT_IMAGE_CAP", 0);
    count = (DWORD)CALL(O_PATH, sizeof(resolved), 0, GetFinalPathNameByHandleW(supplied, resolved,
                                                   _countof(resolved), FILE_NAME_NORMALIZED));
    if (count <= 4 || count >= _countof(resolved) || wcsncmp(resolved, L"\\\\?\\", 4) ||
        !safe_path(resolved + 4) ||
        (is_executable && _wcsicmp(resolved + 4, ENTRY_EXE)) ||
        !file_identity(supplied, resolved + 4, &event_id, FALSE))
        return fail("LOAD_EVENT_PHYSICAL_PATH", C.last_error);
    for (index = 0; index < image_count; ++index)
        if (!memcmp(event_id.id, loaded[index].original.identity.id, sizeof(event_id.id)))
            return fail("LOAD_EVENT_UNEXPECTED_REPEATED_OBJECT", 0);
    pin = &loaded[image_count].original;
    if (is_executable) {
        *pin = entry_original;
    } else {
        wcscpy_s(pin->path, PATH_CAP, resolved + 4);
        pin->handle = open_file(pin->path, GENERIC_READ, FILE_SHARE_READ, OPEN_EXISTING, FALSE, FALSE, NULL);
        if (!pin->handle || !file_identity(pin->handle, pin->path, &pin->identity, FALSE))
            return FALSE;
    }
    if (memcmp(event_id.id, pin->identity.id, sizeof(event_id.id)) || pin->identity.bytes != event_id.bytes)
        return fail("LOAD_EVENT_PIN_DID_NOT_MATCH", C.last_error);
    loaded[image_count].executable = is_executable;
    ++image_count;
    return close_held(supplied);
}

static BOOL exact_process(BOOL terminal)
{
    FILETIME created = {0}, finished = {0}, kernel = {0}, user = {0};
    DWORD pid = (DWORD)CALL(O_PID, 4, 0, GetProcessId(original.hProcess));
    if (!pid || pid != original.dwProcessId ||
        !CALL(O_TIMES, 32, 0, GetProcessTimes(original.hProcess, &created, &finished, &kernel, &user)) ||
        !ft64(created))
        return fail("LOAD_CENSUS_ORIGINAL_PROCESS", C.last_error);
    if (terminal) {
        if (ft64(created) != born || ft64(finished) < born ||
            !CALL(O_EXIT, 4, 0, GetExitCodeProcess(original.hProcess, &exit_code)))
            return fail("LOAD_CENSUS_TERMINAL_PROCESS", C.last_error);
        exited = ft64(finished);
    } else {
        born = ft64(created);
    }
    return TRUE;
}

static BOOL verify_child_security(void)
{
    HANDLE token = NULL;
    DWORD integrity = 0;
    BOOL member = FALSE;
    if (!CALL(O_TOKEN_OPEN, 0, 0, OpenProcessToken(original.hProcess, TOKEN_QUERY, &token)))
        return fail("LOAD_CENSUS_CHILD_TOKEN", C.last_error);
    hold(token, "protected_entry_primary_token");
    if (!token_identity(token, TRUE, &integrity) || integrity < SECURITY_MANDATORY_HIGH_RID ||
        !close_held(token) || !CALL(O_JOB_MEMBER, 4, 0, IsProcessInJob(original.hProcess, NULL, &member)) || !member)
        return fail("LOAD_CENSUS_ELEVATED_INHERITED_JOB", C.last_error);
    return TRUE;
}

static BOOL start_census(void)
{
    STARTUPINFOEXW startup = {0};
    HANDLE input, inherited[3];
    SIZE_T bytes = 0;
    wchar_t command[PATH_CAP + 64];
    wchar_t environment[] = L"SystemRoot=C:\\Windows\0WINDIR=C:\\Windows\0";
    SECURITY_ATTRIBUTES attributes = {sizeof(attributes), NULL, TRUE};
    size_t index;

    wcscpy_s(entry_original.path, PATH_CAP, ENTRY_EXE);
    entry_original.handle = open_file(ENTRY_EXE, GENERIC_READ, FILE_SHARE_READ, OPEN_EXISTING, FALSE, FALSE, NULL);
    if (!entry_original.handle || !file_identity(entry_original.handle, ENTRY_EXE, &entry_original.identity, FALSE) ||
        entry_original.identity.bytes != ENTRY_BYTES || entry_original.identity.links != 1 ||
        !hash_handle(entry_original.handle, &entry_original.identity, entry_original.sha, NULL, 0) ||
        strcmp(entry_original.sha, ENTRY_SHA))
        return fail("LOAD_CENSUS_FIXED_IMAGE_DIGEST", C.last_error);
    input = hold((HANDLE)(UINT_PTR)CALL(O_OPEN, 0, 0, CreateFileW(L"NUL", GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE,
                                                    &attributes, OPEN_EXISTING, 0, NULL)), "known_empty_fixture_stdin");
    if (!input)
        return fail("LOAD_CENSUS_STDIN", C.last_error);
    inherited[0] = input;
    for (index = 0; index < _countof(streams); ++index) {
        RawStream *stream = &streams[index];
        stream->child = open_file(stream->path, GENERIC_WRITE, FILE_SHARE_READ, CREATE_NEW, FALSE, TRUE, NULL);
        if (!stream->child || !file_identity(stream->child, stream->path, &stream->initial, FALSE) || stream->initial.bytes)
            return fail("LOAD_CENSUS_RAW_NEW_OBJECT", C.last_error);
        inherited[1 + index] = stream->child;
    }
    if (CALL(O_ATTRIBUTE_SIZE, sizeof(bytes), 0, InitializeProcThreadAttributeList(NULL, 1, 0, &bytes)) ||
        C.last_error != ERROR_INSUFFICIENT_BUFFER || !bytes || bytes > sizeof(attribute_storage) ||
        !CALL(O_ATTRIBUTE_INIT, 0, 0, InitializeProcThreadAttributeList(
            (LPPROC_THREAD_ATTRIBUTE_LIST)attribute_storage, 1, 0, &bytes)))
        return fail("LOAD_CENSUS_ATTRIBUTE_INIT", C.last_error);
    C.attributes_initialized = TRUE;
    startup.lpAttributeList = (LPPROC_THREAD_ATTRIBUTE_LIST)attribute_storage;
    if (!CALL(O_ATTRIBUTE_UPDATE, 0, 0, UpdateProcThreadAttribute(startup.lpAttributeList, 0,
           PROC_THREAD_ATTRIBUTE_HANDLE_LIST, inherited, sizeof(inherited), NULL, NULL)) ||
        swprintf_s(command, _countof(command), L"\"%s\" --dispatch-protected-plan", ENTRY_EXE) <= 0)
        return fail("LOAD_CENSUS_ATTRIBUTE_BIND", C.last_error);
    startup.StartupInfo.cb = sizeof(startup);
    startup.StartupInfo.dwFlags = STARTF_USESTDHANDLES;
    startup.StartupInfo.hStdInput = inherited[0];
    startup.StartupInfo.hStdOutput = inherited[1];
    startup.StartupInfo.hStdError = inherited[2];
    {
        wchar_t actual[PATH_CAP];
        DWORD length;
        const wchar_t *expected = CODE_PATH L"\\G2_PY312_MINZIP_V1";
        if (!CALL(OBSERVE_DLLDIR_SET, 0, 0, SetDllDirectoryW(expected)))
            return fail("DLLDIR_SET", C.last_error);
        dll_directory_set = TRUE;
        length = (DWORD)CALL(OBSERVE_DLLDIR_GET, sizeof(actual), 0, GetDllDirectoryW(PATH_CAP, actual));
        if (!length || length >= PATH_CAP || _wcsicmp(actual, expected)) return fail("DLLDIR_READBACK", C.last_error);
        dll_directory_observed = TRUE;
    }
    child_started = (BOOL)CALL(OBSERVE_CREATE, 0, 0, CreateProcessW(ENTRY_EXE, command, NULL, NULL, TRUE,
        DEBUG_ONLY_THIS_PROCESS | DETACHED_PROCESS | EXTENDED_STARTUPINFO_PRESENT | CREATE_UNICODE_ENVIRONMENT,
        environment, ENTRY_DIR, &startup.StartupInfo, &original));
    if (!child_started)
        return fail("LOAD_CENSUS_OWN_CHILD_CREATE", C.last_error);
    if (!CALL(OBSERVE_DLLDIR_SET, 0, 0, SetDllDirectoryW(NULL))) return fail("DLLDIR_RESTORE", C.last_error);
    dll_directory_restored = TRUE;
    hold(original.hProcess, "fixed_v4_original_process");
    hold(original.hThread, "fixed_v4_original_thread");
    if (!CALL(O_ATTRIBUTE_DELETE, 0, 0, (DeleteProcThreadAttributeList(startup.lpAttributeList), 1)))
        return FALSE;
    C.attributes_initialized = FALSE;
    return exact_process(FALSE) && verify_child_security() && close_held(input) && close_held(streams[0].child) && close_held(streams[1].child);
}

static BOOL observe_events(void)
{
    double stop_at = now() + 12;
    while (!exit_event && event_count < 96 && now() < stop_at) {
        DEBUG_EVENT event = {0};
        DWORD reply = DBG_CONTINUE;
        BOOL valid = TRUE;
        if (!CALL(OBSERVE_EVENT, sizeof(event), 0, WaitForDebugEventEx(&event, 250))) {
            if (C.last_error == ERROR_SEM_TIMEOUT && !C.issue[0])
                continue;
            return fail("LOAD_CENSUS_WAIT_EVENT", C.last_error);
        }
        ++event_count;
        if (event.dwProcessId != original.dwProcessId)
            valid = fail("LOAD_CENSUS_EVENT_WRONG_PROCESS", 0);
        else switch (event.dwDebugEventCode) {
        case CREATE_PROCESS_DEBUG_EVENT:
            image_birth = !image_birth && event.dwThreadId == original.dwThreadId &&
                inspect_event_file(event.u.CreateProcessInfo.hFile, TRUE);
            valid = image_birth;
            break;
        case LOAD_DLL_DEBUG_EVENT:
            valid = inspect_event_file(event.u.LoadDll.hFile, FALSE);
            break;
        case UNLOAD_DLL_DEBUG_EVENT:
            ++unload_count;
            break;
        case EXCEPTION_DEBUG_EVENT:
            if (event.u.Exception.dwFirstChance && event.u.Exception.ExceptionRecord.ExceptionCode == EXCEPTION_BREAKPOINT &&
                !breakpoint_count)
                ++breakpoint_count;
            else {
                reply = DBG_EXCEPTION_NOT_HANDLED;
                valid = fail("LOAD_CENSUS_UNEXPECTED_EXCEPTION", event.u.Exception.ExceptionRecord.ExceptionCode);
            }
            break;
        case EXIT_PROCESS_DEBUG_EVENT:
            event_exit = event.u.ExitProcess.dwExitCode;
            exit_event = TRUE;
            break;
        case CREATE_THREAD_DEBUG_EVENT:
        case EXIT_THREAD_DEBUG_EVENT:
        case OUTPUT_DEBUG_STRING_EVENT:
            break;
        default:
            valid = fail("LOAD_CENSUS_UNEXPECTED_EVENT", event.dwDebugEventCode);
            break;
        }
        if (!valid)
            C.tail = TRUE;
        if (!CALL(OBSERVE_CONTINUE, 0, 0, ContinueDebugEvent(event.dwProcessId, event.dwThreadId, reply)) || !valid)
            return FALSE;
    }
    return exit_event && image_birth && breakpoint_count == 1 && image_count >= 2;
}

static BOOL finish_census(void)
{
    size_t index;
    if (CALL(O_WAIT, 0, 0, WaitForSingleObject(original.hProcess, 1000)) != WAIT_OBJECT_0 ||
        !exact_process(TRUE) || exit_code != event_exit || exit_code != 2)
        return fail("LOAD_CENSUS_EXPECTED_WORKSPACE_REFUSAL", C.last_error);
    child_terminal = TRUE;
    for (index = 0; index < image_count; ++index) {
        Pin *pin = &loaded[index].original;
        if (loaded[index].executable ? !same_file_end(pin->handle, &pin->identity) :
                                      !hash_handle(pin->handle, &pin->identity, pin->sha, NULL, 0))
            return fail("LOAD_CENSUS_ORIGINAL_BODY", C.last_error);
    }
    for (index = 0; index < _countof(streams); ++index) {
        RawStream *stream = &streams[index];
        HANDLE read = open_file(stream->path, GENERIC_READ, FILE_SHARE_READ, OPEN_EXISTING, FALSE, FALSE, NULL);
        if (!read || !file_identity(read, stream->path, &stream->final, FALSE) ||
            memcmp(stream->initial.id, stream->final.id, sizeof(stream->initial.id)) ||
            stream->final.bytes < 0 || stream->final.bytes > 4096 ||
            !hash_handle(read, &stream->final, stream->digest, NULL, 0))
            return fail("LOAD_CENSUS_RAW_ORIGINAL_EOF", C.last_error);
        stream->eof = TRUE;
    }
    return TRUE;
}

int wmain(void)
{
    size_t index;
    BOOL ok = FALSE, released;
    if (!g2_chain_open_meter(SOURCE_CAP, 80))
        return 3;
    C.tail_read_cap = SOURCE_CAP;
    C.tail_cap = 300;
    C.native_tail_cap = 2400;
    if (start_census() && observe_events()) {
        C.tail = TRUE;
        ok = finish_census();
    }
    C.tail = TRUE;
    if (dll_directory_set && !dll_directory_restored) {
        if (CALL(OBSERVE_DLLDIR_SET, 0, 0, SetDllDirectoryW(NULL))) dll_directory_restored = TRUE;
        else C.uncertain = TRUE;
    }
    if (child_started && !child_terminal) {
        DWORD state = (DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(original.hProcess, 0));
        if (state == WAIT_TIMEOUT)
            CALL(OBSERVE_STOP, 0, 0, (stopped = TRUE, TerminateProcess(original.hProcess, 125)));
    }
    if (C.attributes_initialized)
        CALL(O_ATTRIBUTE_DELETE, 0, 0, (DeleteProcThreadAttributeList((LPPROC_THREAD_ATTRIBUTE_LIST)attribute_storage), 1));
    released = release_all();
    printf("{\"dll_directory_set\":%s,\"dll_directory_observed\":%s,\"dll_directory_restored\":%s,",
           dll_directory_set?"true":"false",dll_directory_observed?"true":"false",dll_directory_restored?"true":"false");
    printf("\"state\":\"%s\",\"issue\":\"%s\",\"error\":%lu,\"events\":%lu,\"unloads\":%lu,\"breakpoints\":%lu,"
           "\"pid\":%lu,\"created\":\"%llu\",\"exited\":\"%llu\",\"exit\":%lu,\"exit_event\":%s,"
           "\"stopped\":%s,\"source_requests\":%llu,\"work_calls\":%llu,\"tail_calls\":%llu,"
           "\"peak_handles\":%zu,\"known_handles\":%zu,\"formal_starts\":0,\"images\":[",
        ok && released ? "PASS" : "INCOMPLETE", C.issue, C.issue_error, event_count, unload_count, breakpoint_count,
        original.dwProcessId, (unsigned long long)born, (unsigned long long)exited, exit_code,
        exit_event ? "true" : "false", stopped ? "true" : "false", (unsigned long long)C.source_read_requests,
        (unsigned long long)C.work_calls, (unsigned long long)C.tail_calls, C.peak, C.live);
    for (index = 0; index < image_count; ++index) {
        Pin *pin = &loaded[index].original;
        char id[49];
        identity_text(pin->identity.id, id);
        printf("%s{\"path\":", index ? "," : "");
        C.report_used = 0;
        C.report_overflow = FALSE;
        wide_json(pin->path);
        fputs(C.report, stdout);
        printf(",\"identity\":\"%s\",\"bytes\":%llu,\"sha256\":\"%s\",\"exe\":%s}", id,
               (unsigned long long)pin->identity.bytes, pin->sha, loaded[index].executable ? "true" : "false");
    }
    printf("],\"streams\":[");
    for (index = 0; index < _countof(streams); ++index) {
        const RawStream *stream = &streams[index];
        printf("%s{\"bytes\":%llu,\"sha256\":\"%s\",\"eof\":%s}", index ? "," : "",
               (unsigned long long)stream->final.bytes, stream->digest, stream->eof ? "true" : "false");
    }
    printf("]}\n");
    return ok && released ? 0 : 2;
}
