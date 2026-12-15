#include "g2_native_entry_authority_v5.c"

#define TEST_BUILD RESEARCH_PATH L"\\G2_NATIVE_ENTRY_V5_PREBOUND_TRANSPORT_BUILD_V1"
#define TEST_IMAGE TEST_BUILD L"\\g2_native_entry_v5_prebound_transport.exe"
#define TEST_PLAN TEST_BUILD L"\\fixture-plan.json"
#define TEST_SOURCE_CAP 8192U
#define TEST_STREAM_CAP 2048U
#define T_CREATE_PIPE ((Op)(O_LAST + 81))
#define T_CONNECT_PIPE ((Op)(O_LAST + 82))
#define T_CLIENT_PID ((Op)(O_LAST + 83))
#define T_SERVER_PID ((Op)(O_LAST + 84))
#define T_CREATE ((Op)(O_LAST + 85))
#define T_UTF8 ((Op)(O_LAST + 86))
#define T_STOP ((Op)(O_LAST + 87))

typedef struct {
    HANDLE reader, writer;
    BYTE bytes[TEST_STREAM_CAP];
    DWORD used, eof_error;
    BOOL eof;
} TestStream;

static TestStream output[2];
static HANDLE input, sender;
static PROCESS_INFORMATION child;
static DWORD worker_exit, writes;
static uint64_t created, ended;
static BOOL create_returned, sender_closed, resume_issued, resume_returned, original_terminal;
static BOOL pid_pair, resume_refused_before_close, stop_issued, stop_returned;

static BOOL fixture_meter(void)
{
    if (!g2_chain_open_meter(TEST_SOURCE_CAP, 40))
        return FALSE;
    C.write_cap = G2_PLAN_FRAME_CAP;
    C.tail_read_cap = TEST_SOURCE_CAP;
    return TRUE;
}

static BOOL birth_digest(DWORD pid, uint64_t born, char digest[65])
{
    char stamp[48];
    int size = snprintf(stamp, sizeof(stamp), "%lu/%llu", pid, (unsigned long long)born);
    if (size <= 0 || (size_t)size >= sizeof(stamp))
        return FALSE;
    hash_memory(stamp, (size_t)size, digest);
    return TRUE;
}

static BOOL open_input(void)
{
    wchar_t name[128];
    SECURITY_ATTRIBUTES inherit = {sizeof(inherit), NULL, TRUE};
    DWORD client_pid = 0, server_pid = 0;
    DWORD self = (DWORD)CALL(O_PID, 4, 0, GetProcessId((HANDLE)(LONG_PTR)-1));
    if (!self || swprintf_s(name, _countof(name), L"\\\\.\\pipe\\G2-Entry-V5-Prebound-%lu-%llu", self,
                         (unsigned long long)C.last_qpc) <= 0)
        return fail("TEST_NAMED_PIPE_NAME", 0);
    input = hold((HANDLE)(UINT_PTR)CALL(T_CREATE_PIPE, 0, 0,
        CreateNamedPipeW(name, PIPE_ACCESS_INBOUND | FILE_FLAG_FIRST_PIPE_INSTANCE,
            PIPE_TYPE_MESSAGE | PIPE_READMODE_MESSAGE | PIPE_NOWAIT | PIPE_REJECT_REMOTE_CLIENTS,
            1, 0, G2_PLAN_FRAME_CAP, 1000, &inherit)), "test_input_original");
    if (!input)
        return fail("TEST_NAMED_PIPE_READER", C.last_error);
    sender = hold((HANDLE)(UINT_PTR)CALL(O_OPEN, 0, 0,
        CreateFileW(name, GENERIC_WRITE, 0, NULL, OPEN_EXISTING, 0, NULL)), "test_sole_noninherited_sender");
    if (!sender || (!CALL(T_CONNECT_PIPE, 0, 0, ConnectNamedPipe(input, NULL)) && C.last_error != ERROR_PIPE_CONNECTED) ||
        !CALL(T_CLIENT_PID, 4, 0, GetNamedPipeClientProcessId(input, &client_pid)) || client_pid != self ||
        !CALL(T_SERVER_PID, 4, 0, GetNamedPipeServerProcessId(sender, &server_pid)) || server_pid != self)
        return fail("TEST_NAMED_PIPE_PEERS", C.last_error);
    pid_pair = TRUE;
    return TRUE;
}

static BOOL open_outputs(void)
{
    SECURITY_ATTRIBUTES inherit = {sizeof(inherit), NULL, TRUE};
    size_t index;
    for (index = 0; index < _countof(output); ++index) {
        TestStream *stream = &output[index];
        if (!CALL(O_PIPE, 0, 0, CreatePipe(&stream->reader, &stream->writer, &inherit, TEST_STREAM_CAP)))
            return fail("TEST_OUTPUT_PIPE_CREATE", C.last_error);
        hold(stream->reader, "test_stream_reader");
        hold(stream->writer, "test_stream_child_writer");
        if (!CALL(O_INHERIT, 0, 0, SetHandleInformation(stream->reader, HANDLE_FLAG_INHERIT, 0)))
            return fail("TEST_OUTPUT_READER_EXCLUSION", C.last_error);
    }
    return TRUE;
}

static BOOL create_original(void)
{
    STARTUPINFOEXW startup = {0};
    HANDLE inherited[3] = {input, output[0].writer, output[1].writer};
    wchar_t command[PATH_CAP + 32], observed[PATH_CAP];
    wchar_t env[] = L"SystemRoot=C:\\Windows\0WINDIR=C:\\Windows\0";
    SIZE_T needed = 0;
    DWORD width = PATH_CAP;
    FILETIME start = {0}, finish = {0}, kernel = {0}, user = {0};

    if (CALL(O_ATTRIBUTE_SIZE, sizeof(needed), 0, InitializeProcThreadAttributeList(NULL, 1, 0, &needed)) ||
        C.last_error != ERROR_INSUFFICIENT_BUFFER || !needed || needed > sizeof(attribute_storage) ||
        !CALL(O_ATTRIBUTE_INIT, 0, 0, InitializeProcThreadAttributeList(
                (LPPROC_THREAD_ATTRIBUTE_LIST)attribute_storage, 1, 0, &needed)))
        return fail("TEST_EXACT_INHERITANCE_ATTRIBUTE", C.last_error);
    C.attributes_initialized = TRUE;
    startup.lpAttributeList = (LPPROC_THREAD_ATTRIBUTE_LIST)attribute_storage;
    if (!CALL(O_ATTRIBUTE_UPDATE, 0, 0, UpdateProcThreadAttribute(startup.lpAttributeList, 0,
           PROC_THREAD_ATTRIBUTE_HANDLE_LIST, inherited, sizeof(inherited), NULL, NULL)) ||
        swprintf_s(command, _countof(command), L"\"%s\" --fixture-receiver", TEST_IMAGE) <= 0)
        return fail("TEST_EXACT_INHERITANCE_VECTOR", C.last_error);
    startup.StartupInfo.cb = sizeof(startup);
    startup.StartupInfo.dwFlags = STARTF_USESTDHANDLES;
    startup.StartupInfo.hStdInput = inherited[0];
    startup.StartupInfo.hStdOutput = inherited[1];
    startup.StartupInfo.hStdError = inherited[2];
    create_returned = (BOOL)CALL(T_CREATE, 0, 0, CreateProcessW(TEST_IMAGE, command, NULL, NULL, TRUE,
        CREATE_SUSPENDED | DETACHED_PROCESS | EXTENDED_STARTUPINFO_PRESENT | CREATE_UNICODE_ENVIRONMENT,
        env, TEST_BUILD, &startup.StartupInfo, &child));
    if (!create_returned)
        return fail("TEST_ONLY_OWN_CHILD_CREATION", C.last_error);
    hold(child.hProcess, "test_original_own_process");
    hold(child.hThread, "test_original_own_thread");
    if (!CALL(O_ATTRIBUTE_DELETE, 0, 0, (DeleteProcThreadAttributeList(startup.lpAttributeList), 1)))
        return FALSE;
    C.attributes_initialized = FALSE;
    if (!child.hProcess || !child.hThread || (DWORD)CALL(O_PID, 4, 0, GetProcessId(child.hProcess)) != child.dwProcessId ||
        (DWORD)CALL(O_TID, 4, 0, GetThreadId(child.hThread)) != child.dwThreadId ||
        !CALL(O_TIMES, 32, 0, GetProcessTimes(child.hProcess, &start, &finish, &kernel, &user)) ||
        !ft64(start) || ft64(finish) ||
        !CALL(O_IMAGE, sizeof(observed), 0, QueryFullProcessImageNameW(child.hProcess, 0, observed, &width)) ||
        !width || width >= PATH_CAP || _wcsicmp(observed, TEST_IMAGE))
        return fail("TEST_ORIGINAL_BIRTH_AND_IMAGE", C.last_error);
    created = ft64(start);
    return close_held(input) && close_held(output[0].writer) && close_held(output[1].writer);
}

static BOOL resume_original(void)
{
    if (!create_returned || !sender_closed || writes != 1 || resume_issued || !created)
        return FALSE;
    resume_returned = CALL(O_RESUME, 0, 0, (resume_issued = TRUE, ResumeThread(child.hThread))) == 1;
    return resume_returned ? close_held(child.hThread) : fail("TEST_RESUME_ORIGINAL", C.last_error);
}

static BOOL send_once(BOOL wrong_digest)
{
    char frame[G2_PLAN_FRAME_CAP], path[PATH_CAP * 3], digest[65];
    DWORD wrote = 0;
    int size;
    if (!birth_digest(child.dwProcessId, created, digest) ||
        !(int)CALL(T_UTF8, sizeof(path), 0, WideCharToMultiByte(CP_UTF8, WC_ERR_INVALID_CHARS,
                     TEST_PLAN, -1, path, sizeof(path), NULL, NULL)))
        return fail("TEST_SYNTHETIC_FRAME_FORMAT", C.last_error);
    if (wrong_digest)
        digest[0] = digest[0] == '0' ? '1' : '0';
    size = snprintf(frame, sizeof(frame), G2_PLAN_PREFIX "%s\n%s\n", digest, path);
    if (size <= 0 || (size_t)size >= sizeof(frame) || writes ||
        !CALL_IO(O_WRITE, 0, (DWORD)size, (++writes, WriteFile(sender, frame, (DWORD)size, &wrote, NULL)), wrote) ||
        wrote != (DWORD)size)
        return fail("TEST_SEND_ONCE_AND_TERMINAL_CLOSE", C.last_error);
    resume_refused_before_close = !resume_original() && !resume_issued;
    if (!resume_refused_before_close || !close_held(sender))
        return fail("TEST_SEND_ONCE_AND_TERMINAL_CLOSE", C.last_error);
    sender_closed = TRUE;
    return TRUE;
}

static BOOL drain_one(TestStream *stream)
{
    DWORD available = 0, returned = 0;
    BYTE terminal_byte;
    if (stream->eof)
        return TRUE;
    if (!CALL(G2_ENTRY_PIPE_PEEK, sizeof(available), 0,
              PeekNamedPipe(stream->reader, NULL, 0, NULL, &available, NULL))) {
        if (C.last_error != ERROR_BROKEN_PIPE ||
            CALL_IO(O_READ, 1, 0, ReadFile(stream->reader, &terminal_byte, 1, &returned, NULL), returned) ||
            C.last_error != ERROR_BROKEN_PIPE || returned)
            return fail("TEST_STREAM_EOF_UNKNOWN", C.last_error);
        stream->eof_error = C.last_error;
        stream->eof = TRUE;
        return TRUE;
    }
    if (!available)
        return TRUE;
    if (available > sizeof(stream->bytes) - stream->used ||
        !CALL_IO(O_READ, available, 0, ReadFile(stream->reader, stream->bytes + stream->used,
                  available, &returned, NULL), returned) || returned != available)
        return fail("TEST_STREAM_BOUNDED_READ", C.last_error);
    stream->used += returned;
    return TRUE;
}

static BOOL finish_stream(TestStream *stream)
{
    if (!drain_one(stream) || !drain_one(stream) || !stream->eof)
        return fail("TEST_STREAM_EOF_AFTER_ORIGINAL_EXIT", C.last_error);
    return TRUE;
}

static BOOL observe_terminal(void)
{
    unsigned poll;
    for (poll = 0; poll < 25; ++poll) {
        DWORD state;
        if (!drain_one(output) || !drain_one(output + 1))
            return FALSE;
        state = (DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(child.hProcess, 50));
        if (C.issue[0] || (state != WAIT_OBJECT_0 && state != WAIT_TIMEOUT))
            return fail("TEST_ORIGINAL_WAIT_STATE", C.last_error);
        if (state == WAIT_OBJECT_0) {
            FILETIME start = {0}, finish = {0}, kernel = {0}, user = {0};
            original_terminal = CALL(O_TIMES, 32, 0, GetProcessTimes(
                child.hProcess, &start, &finish, &kernel, &user)) && ft64(start) == created && ft64(finish) >= created &&
                CALL(O_EXIT, 4, 0, GetExitCodeProcess(child.hProcess, &worker_exit)) && worker_exit != STILL_ACTIVE;
            ended = original_terminal ? ft64(finish) : 0;
            return original_terminal && finish_stream(output) && finish_stream(output + 1);
        }
    }
    return fail("TEST_COLLECTION_DEADLINE", WAIT_TIMEOUT);
}

static int fixture_receiver(void)
{
    wchar_t path[PATH_CAP];
    char received[65], expected[65];
    FILETIME start = {0}, finish = {0}, kernel = {0}, user = {0};
    DWORD pid;
    BOOL ok;
    if (!fixture_meter())
        return 3;
    pid = (DWORD)CALL(O_PID, 4, 0, GetProcessId((HANDLE)(LONG_PTR)-1));
    if (!pid || !CALL(O_TIMES, 32, 0, GetProcessTimes((HANDLE)(LONG_PTR)-1, &start, &finish, &kernel, &user)) ||
        !birth_digest(pid, ft64(start), expected) || !entry_receive_dispatch_plan(path, received))
        return 3;
    ok = !wcscmp(path, TEST_PLAN) && !strcmp(received, expected);
    printf("{\"pid\":%lu,\"created\":\"%llu\",\"fixture_frame_bound\":%s,\"source_requests\":%llu,\"formal_starts\":0}\n",
           pid, (unsigned long long)ft64(start), ok ? "true" : "false", (unsigned long long)C.source_read_requests);
    fputs(ok ? "fixture receiver completed\n" : "fixture receiver rejected digest\n", stderr);
    return ok ? 0 : 2;
}

static int fixture_parent(BOOL wrong_digest)
{
    BOOL ready = FALSE, released;
    char hashes[2][65];
    if (!fixture_meter())
        return 3;
    if (open_input() && open_outputs() && create_original()) {
        ready = send_once(wrong_digest) && resume_original() &&
                observe_terminal() && worker_exit == (wrong_digest ? 2U : 0U);
    }
    C.tail = TRUE;
    if (C.attributes_initialized)
        CALL(O_ATTRIBUTE_DELETE, 0, 0, (DeleteProcThreadAttributeList((LPPROC_THREAD_ATTRIBUTE_LIST)attribute_storage), 1));
    if (create_returned && !original_terminal) {
        DWORD state = (DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(child.hProcess, 0));
        if (state == WAIT_TIMEOUT) {
            stop_returned = (BOOL)CALL(T_STOP, 0, 0, (stop_issued = TRUE, TerminateProcess(child.hProcess, 125)));
            if (stop_returned)
                CALL(O_WAIT, 0, 0, WaitForSingleObject(child.hProcess, 5000));
        }
    }
    released = release_all();
    hash_memory(output[0].bytes, output[0].used, hashes[0]);
    hash_memory(output[1].bytes, output[1].used, hashes[1]);
    printf("{\"state\":\"%s\",\"issue\":\"%s\",\"win32\":%lu,\"pid\":%lu,\"created\":\"%llu\",\"ended\":\"%llu\",\"exit\":%lu,"
           "\"peer_pid_pair\":%s,\"resume_refused_before_close\":%s,\"sender_closed\":%s,\"write_calls\":%lu,\"resumed\":%s,"
           "\"original_terminal\":%s,\"stdout_eof\":%s,\"stderr_eof\":%s,\"stdout_eof_error\":%lu,\"stderr_eof_error\":%lu,"
           "\"stdout_bytes\":%lu,\"stderr_bytes\":%lu,\"stdout_sha256\":\"%s\",\"stderr_sha256\":\"%s\","
           "\"stop_issued\":%s,\"stop_returned\":%s,\"send_bytes\":%llu,\"source_requests\":%llu,\"work_calls\":%llu,\"tail_calls\":%llu,"
           "\"peak_handles\":%zu,\"known_handles\":%zu,\"formal_starts\":0,\"stdout_hex\":\"",
        ready && released ? "PASS" : "INCOMPLETE", C.issue, C.issue_error, child.dwProcessId, (unsigned long long)created,
        (unsigned long long)ended, worker_exit, pid_pair ? "true" : "false", resume_refused_before_close ? "true" : "false",
        sender_closed ? "true" : "false", writes, resume_returned ? "true" : "false", original_terminal ? "true" : "false",
        output[0].eof ? "true" : "false", output[1].eof ? "true" : "false", output[0].eof_error, output[1].eof_error,
        output[0].used, output[1].used, hashes[0], hashes[1], stop_issued ? "true" : "false", stop_returned ? "true" : "false",
        (unsigned long long)C.write_requests, (unsigned long long)C.source_read_requests,
        (unsigned long long)C.work_calls, (unsigned long long)C.tail_calls,
        C.peak, C.live);
    for (DWORD index = 0; index < output[0].used; ++index)
        printf("%02x", (unsigned)output[0].bytes[index]);
    printf("\",\"stderr_hex\":\"");
    for (DWORD index = 0; index < output[1].used; ++index)
        printf("%02x", (unsigned)output[1].bytes[index]);
    printf("\"}\n");
    return ready && released ? 0 : 2;
}

int main(int argc, char **argv)
{
    if (argc != 2)
        return 2;
    if (!strcmp(argv[1], "--fixture-receiver"))
        return fixture_receiver();
    if (!strcmp(argv[1], "--fixture-valid"))
        return fixture_parent(FALSE);
    if (!strcmp(argv[1], "--fixture-wrong-digest"))
        return fixture_parent(TRUE);
    return 2;
}
