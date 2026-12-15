#include "entry_candidate_embedded.c"
#include "g2_native_entry_plan_sender_v1.h"
#include "g2_issuer_entry_launch_command_v1.h"
#include "g2_issuer_entry_status_grants_v1.h"
#include "g2_issuer_entry_offer_adopt_v1.h"

#define FIXTURE_LEAF L"G2_V562_LIVE_ENTRY_OFFER_AND_TERMINAL_JOIN_V1"
#define FIXTURE_DIR RESEARCH_PATH L"\\" FIXTURE_LEAF
#define FIXTURE_EXE FIXTURE_DIR L"\\control.exe"
#define FIXTURE_NORMAL_PLAN FIXTURE_DIR L"\\normal\\execution_plan.json"
#define FIXTURE_ABORT_CODE 92U
#define RAW_CAP 2048U
#define FIXTURE_RAW_PATH FIXTURE_DIR L"\\normal\\root.stdout.raw"
#define FIXTURE_STATUS_PATH FIXTURE_DIR L"\\normal\\entry.status.raw"
#define FIXTURE_POLL_COUNT 500U

static unsigned direct_work_calls, direct_tail_calls;
#define FIXTURE_CALL(expr) ((C.tail ? ++direct_tail_calls : ++direct_work_calls), (expr))

typedef struct {
    BYTE bytes[RAW_CAP];
    DWORD used;
    unsigned reads;
    BOOL eof;
} FixtureStream;

typedef struct {
    HANDLE raw;
    Sha digest;
    uint64_t bytes, requests;
    unsigned reads, polls, messages, more_data;
    BOOL eof;
} JoinedStatus;

static BOOL status_retain(JoinedStatus *status, const char *data, DWORD bytes)
{
    if (status->bytes + bytes > G2_ISSUER_STATUS_REQUEST_CEILING ||
        !write_bytes(status->raw, (const BYTE *)data, bytes)) return FALSE;
    sha_update(&status->digest, (const BYTE *)data, bytes);
    status->bytes += bytes;
    return TRUE;
}

static BOOL live_status_message(HANDLE reader, JoinedStatus *status, char *frame,
                                DWORD capacity, DWORD *width)
{
    for (unsigned i = 0; i < FIXTURE_POLL_COUNT; ++i) {
        DWORD available = 0, current = 0, got = 0;
        ++status->polls;
        if (!CALL(G2_ENTRY_PIPE_PEEK, sizeof(available) + sizeof(current), 0,
            PeekNamedPipe(reader, NULL, 0, NULL, &available, &current))) return FALSE;
        if (available) {
            if (!current || current >= capacity) return FALSE;
            ++status->reads;
            status->requests += current;
            if (!CALL_IO_H(O_READ, current, 0, reader, ReadFile(reader, frame, current, &got, NULL), got) ||
                got != current || !status_retain(status, frame, got)) return FALSE;
            frame[got] = 0;
            *width = got;
            ++status->messages;
            return TRUE;
        }
        if (!CALL(O_SLEEP, 0, 0, (Sleep(10), 1))) return FALSE;
    }
    return fail("LIVE_STATUS_MESSAGE_TIMEOUT", WAIT_TIMEOUT);
}

static BOOL terminal_status_capture(HANDLE reader, JoinedStatus *status)
{
    char block[4096];
    uint64_t terminal_bytes = 0;
    BOOL boundary = FALSE;
    for (unsigned i = 0; i < 66; ++i) {
        DWORD got = 0, error;
        BOOL ok;
        ++status->reads;
        status->requests += sizeof(block);
        ok = (BOOL)CALL_IO_H(O_READ, sizeof(block), 0, reader,
            ReadFile(reader, block, sizeof(block), &got, NULL), got);
        error = C.last_error;
        if (got) {
            if (!status_retain(status, block, got) || boundary ||
                terminal_bytes + got > G2_ENTRY_SUMMARY_CAP - 1) return FALSE;
            terminal_bytes += got;
        }
        if (!ok) {
            if (error == ERROR_BROKEN_PIPE && !got) {
                status->eof = boundary && terminal_bytes == G2_ENTRY_SUMMARY_CAP - 1;
                return status->eof;
            }
            if (error != ERROR_MORE_DATA || !got) return FALSE;
            ++status->more_data;
        } else {
            if (!got || boundary) return FALSE;
            boundary = TRUE;
            ++status->messages;
        }
    }
    return fail("TERMINAL_STATUS_CAPTURE_LIMIT", 0);
}

static BOOL ordinary(void)
{
    HANDLE token;
    TOKEN_ELEVATION level;
    DWORD size;
    BOOL observed, closed;
    if (!FIXTURE_CALL(OpenProcessToken(GetCurrentProcess(), TOKEN_QUERY, &token))) return FALSE;
    observed = FIXTURE_CALL(GetTokenInformation(
        token, TokenElevation, &level, sizeof(level), &size));
    closed = FIXTURE_CALL(CloseHandle(token));
    return observed && closed && size == sizeof(level) && !level.TokenIsElevated;
}

static BOOL inherit_flag(HANDLE handle)
{
    DWORD flags;
    return handle && handle != INVALID_HANDLE_VALUE &&
        FIXTURE_CALL(GetHandleInformation(handle, &flags)) && flags == HANDLE_FLAG_INHERIT;
}

static BOOL narrow(HANDLE input, DWORD rights, HANDLE *result)
{
    HANDLE self = GetCurrentProcess();
    return FIXTURE_CALL(DuplicateHandle(self, input, self, result, rights, TRUE, 0)) &&
        hold(*result, "fixture_inherited_grant") && inherit_flag(*result);
}

static BOOL reader_grant(G2IssuerCarrier *carrier, const wchar_t *label, HANDLE *result)
{
    wchar_t name[128];
    return swprintf_s(name, _countof(name), L"\\\\.\\pipe\\g2-issuer-v558-%lu-%s",
                      GetCurrentProcessId(), label) > 0 &&
        g2_issuer_carrier_prepare(carrier, name, C.create_sd) &&
        narrow(carrier->reader, FILE_GENERIC_READ, result) && close_held(carrier->reader);
}

static BOOL capture_pipe(HANDLE *reader, HANDLE *writer)
{
    SECURITY_ATTRIBUTES attributes = {sizeof(attributes), NULL, TRUE};
    return FIXTURE_CALL(CreatePipe(reader, writer, &attributes, 4096)) &&
        hold(*reader, "fixture_capture_reader") && hold(*writer, "fixture_capture_writer") &&
        FIXTURE_CALL(SetHandleInformation(*reader, HANDLE_FLAG_INHERIT, 0));
}

static BOOL drain_terminated_stream(HANDLE reader, FixtureStream *stream)
{
    DWORD available = 0, got = 0;
    ++stream->reads;
    if (FIXTURE_CALL(ReadFile(reader, stream->bytes, sizeof(stream->bytes), &got, NULL))) {
        stream->used = got;
        if (!got || got >= sizeof(stream->bytes)) return FALSE;
        if (FIXTURE_CALL(PeekNamedPipe(reader, NULL, 0, NULL, &available, NULL))) return FALSE;
        if (GetLastError() != ERROR_BROKEN_PIPE) return FALSE;
        ++stream->reads;
        if (FIXTURE_CALL(ReadFile(reader, stream->bytes + got, 1, &available, NULL))) return FALSE;
    }
    stream->eof = GetLastError() == ERROR_BROKEN_PIPE;
    return stream->eof;
}

static BOOL issuer_times(HANDLE process, uint64_t *born, uint64_t *ended)
{
    FILETIME creation, exit, kernel, user;
    if (!FIXTURE_CALL(GetProcessTimes(process, &creation, &exit, &kernel, &user))) return FALSE;
    *born = ft64(creation);
    *ended = ft64(exit);
    return *born != 0;
}

static BOOL child_receipt_reader(HANDLE reader, DWORD issuer)
{
    DWORD grant, mode;
    ULONG server;
    return root_query_handle(reader, FILE_GENERIC_READ, &grant) &&
        FIXTURE_CALL(GetFileType(reader)) == FILE_TYPE_PIPE &&
        FIXTURE_CALL(GetNamedPipeHandleStateW(reader, &mode, NULL, NULL, NULL, NULL, 0)) &&
        (mode & (PIPE_NOWAIT | PIPE_READMODE_MESSAGE)) == (PIPE_NOWAIT | PIPE_READMODE_MESSAGE) &&
        FIXTURE_CALL(GetNamedPipeServerProcessId(reader, &server)) && server == issuer;
}

static BOOL fixture_reply_then_eof(HANDLE reader)
{
    DWORD available = 0, width = 0, received = 0;
    char reply = 0;
    BOOL seen = FALSE;
    for (unsigned i = 0; i < FIXTURE_POLL_COUNT; ++i) {
        BOOL ready = (BOOL)CALL(G2_ENTRY_PIPE_PEEK, sizeof(available) + sizeof(width), 0,
            PeekNamedPipe(reader, NULL, 0, NULL, &available, &width));
        if (C.issue[0] || C.uncertain) return FALSE;
        if (!ready) return seen && C.last_error == ERROR_BROKEN_PIPE;
        if (available) {
            if (seen || available != 1 || width != 1 ||
                !CALL_IO(O_READ, 1, 0, ReadFile(reader, &reply, 1, &received, NULL), received) ||
                received != 1 || reply != 'F') return FALSE;
            seen = TRUE;
        }
        if (!CALL(O_SLEEP, 0, 0, (Sleep(10), 1))) return FALSE;
    }
    return fail("FIXTURE_REPLY_TIMEOUT", WAIT_TIMEOUT);
}

static int child_offer_and_terminal(HANDLE reply_reader, const char *plan_sha,
                                    const char *provider_ids, DWORD issuer)
{
    G2EntryDispatch joined = {0};
    PROCESS_INFORMATION root = {0};
    STARTUPINFOW startup = {0};
    HANDLE raw_guard = NULL;
    wchar_t command[PATH_CAP + 64], image[PATH_CAP];
    uint64_t born = 0, ended = 0, sampled = 0;
    DWORD root_exit = MAXDWORD, image_chars = PATH_CAP, sent = 0;
    BOOL offered = FALSE, reply = FALSE, terminal = FALSE, closed = FALSE, stopped = FALSE;
    char banner[160];
    int banner_bytes, header;
    const char *stage = "CHILD_SELF_IDENTITY";
    C.write_cap = 1048576;
    C.tail_read_cap = 1048576;
    if (!issuer_times(GetCurrentProcess(), &C.self.created, &ended) || ended) goto finish_child;
    C.self.pid = GetCurrentProcessId();
    banner_bytes = snprintf(banner, sizeof(banner),
        "{\"state\":\"NATIVE_ENTRY_AWAITING_PROTECTED_PLAN\",\"pid\":%lu,\"created\":\"%llu\","
        "\"formal_starts\":0}\n", C.self.pid, (unsigned long long)C.self.created);
    if (banner_bytes <= 0 || (size_t)banner_bytes >= sizeof(banner) ||
        !CALL_IO(O_WRITE, 0, (DWORD)banner_bytes,
            WriteFile(GetStdHandle(STD_OUTPUT_HANDLE), banner, (DWORD)banner_bytes, &sent, NULL), sent) ||
        sent != (DWORD)banner_bytes) goto finish_child;
    stage = "CHILD_RAW_FILE";
    raw_guard = open_file(FIXTURE_RAW_PATH, GENERIC_READ | GENERIC_WRITE | READ_CONTROL,
        FILE_SHARE_READ | FILE_SHARE_WRITE, CREATE_NEW, FALSE, FALSE, NULL);
    joined.issuer_raw_reader = open_file(FIXTURE_RAW_PATH, FILE_GENERIC_READ,
        FILE_SHARE_READ | FILE_SHARE_WRITE, OPEN_EXISTING, FALSE, FALSE, NULL);
    if (!raw_guard || !joined.issuer_raw_reader ||
        !file_identity(joined.issuer_raw_reader, FIXTURE_RAW_PATH, &joined.issuer_raw_initial, FALSE) ||
        joined.issuer_raw_initial.bytes || joined.issuer_raw_initial.links != 1) goto finish_child;
    stage = "CHILD_SUSPENDED_ROOT_CREATE";
    if (swprintf_s(command, _countof(command), L"\"%s\" --fixture-root-never-resumed", FIXTURE_EXE) <= 0)
        goto finish_child;
    startup.cb = sizeof(startup);
    if (!FIXTURE_CALL(CreateProcessW(FIXTURE_EXE, command, NULL, NULL, FALSE,
            CREATE_SUSPENDED | CREATE_NO_WINDOW, NULL, FIXTURE_DIR L"\\normal", &startup, &root)))
        goto finish_child;
    hold(root.hProcess, "fixture_child_original_ROOT");
    hold(root.hThread, "fixture_child_ROOT_primary");
    if (!issuer_times(root.hProcess, &born, &ended) || ended ||
        FIXTURE_CALL(GetProcessId(root.hProcess)) != root.dwProcessId ||
        FIXTURE_CALL(WaitForSingleObject(root.hProcess, 0)) != WAIT_TIMEOUT ||
        !FIXTURE_CALL(QueryFullProcessImageNameW(root.hProcess, 0, image, &image_chars)) ||
        image_chars >= PATH_CAP || _wcsicmp(image, FIXTURE_EXE)) goto finish_child;
    joined.birth.process = root.hProcess;
    joined.birth.main_thread = root.hThread;
    joined.birth.verified = TRUE;
    joined.keeper.root = root.hProcess;
    joined.keeper.root_pid = root.dwProcessId;
    joined.keeper.root_created = born;
    joined.keeper.root_bound = TRUE;
    stage = "CHILD_EXISTING_OFFER_PRODUCER";
    offered = g2_entry_emit_root_offer(&joined, issuer, plan_sha);
    if (!offered) goto finish_child;
    stage = "CHILD_WAIT_ADOPTION_REPLY";
    reply = fixture_reply_then_eof(reply_reader);

finish_child:
    C.tail = TRUE;
    if (root.hProcess) {
        if (FIXTURE_CALL(WaitForSingleObject(root.hProcess, 0)) != WAIT_TIMEOUT)
            return 3;
        stopped = FIXTURE_CALL(TerminateProcess(root.hProcess, 86));
        terminal = stopped && FIXTURE_CALL(WaitForSingleObject(root.hProcess, 3000)) == WAIT_OBJECT_0;
        if (!terminal) {
            fprintf(stderr, "ROOT_ORIGINAL_RETAINED_UNKNOWN %s\n", stage);
            fflush(stderr);
            Sleep(INFINITE);
            return 3;
        }
        terminal = issuer_times(root.hProcess, &sampled, &ended) && sampled == born &&
            ended >= born && FIXTURE_CALL(GetExitCodeProcess(root.hProcess, &root_exit)) && root_exit == 86;
    }
    if (joined.issuer_raw_reader &&
        !same_file_end(joined.issuer_raw_reader, &joined.issuer_raw_initial)) terminal = FALSE;
    closed = release_all();
    if (!offered || !reply || !terminal || !closed) {
        fprintf(stderr, "CHILD_OFFER_JOIN_FAILED %s %s\n", stage, C.issue);
        fflush(stderr);
        return 2;
    }
    header = snprintf(C.report, sizeof(C.report),
        "{\"state\":\"PASS_FIXTURE_ENTRY_OFFER_JOIN\",\"entry_pid\":%lu,\"entry_created\":\"%llu\","
        "\"root_pid\":%lu,\"root_created\":\"%llu\",\"root_exited\":\"%llu\",\"root_exit\":%lu,"
        "\"root_resume_calls\":0,\"root_stop_calls\":1,\"root_terminal\":true,\"root_originals_closed\":true,"
        "\"live_offer_committed\":true,\"issuer_reply_and_eof\":true,\"plan_sha256\":\"%s\","
        "\"provider_id_sha256\":\"%s\",\"work_calls\":%llu,\"tail_calls_before_report\":%llu,"
        "\"padding\":\"",
        C.self.pid, (unsigned long long)C.self.created, root.dwProcessId,
        (unsigned long long)born, (unsigned long long)ended, root_exit, plan_sha, provider_ids,
        (unsigned long long)C.work_calls, (unsigned long long)C.tail_calls);
    if (header <= 0 || header >= G2_ENTRY_SUMMARY_CAP - 5) return 2;
    memset(C.report + header, 'a', G2_ENTRY_SUMMARY_CAP - 5 - (size_t)header);
    memcpy(C.report + G2_ENTRY_SUMMARY_CAP - 5, "\"}\n", 3);
    C.report_used = G2_ENTRY_SUMMARY_CAP - 2;
    entry_summary_target = GetStdHandle(STD_OUTPUT_HANDLE);
    return entry_emit_terminal_summary() ? 0 : 2;
}

static int receive_fixture(int argc, wchar_t **argv)
{
    static const size_t named_slots[] = {5, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18,
        19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 30, 32};
    HANDLE observed[G2_ISSUER_ENTRY_HANDLES] = {GetStdHandle(STD_INPUT_HANDLE),
        GetStdHandle(STD_OUTPUT_HANDLE), GetStdHandle(STD_ERROR_HANDLE)};
    FILE_ID_INFO ids[G2_FORMAL_PROVIDER_COUNT];
    uint64_t issuer, expected_birth, birth, ended, raw;
    DWORD grant = 0, issuer_grant = 0;
    wchar_t path[PATH_CAP];
    char digest[65], id_digest[65];
    unsigned mapped = 0;
    const char *stage = "ARGUMENTS";

    if (!ordinary() || argc != G2_ENTRY_DISPATCH_ARGC ||
        wcscmp(argv[2], L"--source-issuer") || wcscmp(argv[6], L"--formal-providers") ||
        wcscmp(argv[29], L"--receipt-reader") || wcscmp(argv[31], L"--release-ack-reader") ||
        !root_decimal(argv[3], &issuer) || issuer > MAXDWORD ||
        !root_decimal(argv[4], &expected_birth) || !g2_chain_open_meter(1048576, 96)) goto fail_child;
    for (size_t i = 0; i < _countof(named_slots); ++i) {
        if (!root_decimal(argv[named_slots[i]], &raw)) goto fail_child;
        observed[i + 3] = (HANDLE)(UINT_PTR)raw;
    }
    stage = "ALL_INHERITED_DISTINCT";
    for (size_t i = 0; i < _countof(observed); ++i) {
        if (!inherit_flag(observed[i])) goto fail_child;
        for (size_t j = 0; j < i; ++j) if (observed[j] == observed[i]) goto fail_child;
    }
    stage = "ISSUER";
    if (!root_query_handle(observed[3], G2_ENTRY_ISSUER_QUERY_WAIT, &issuer_grant) ||
        FIXTURE_CALL(GetProcessId(observed[3])) != (DWORD)issuer ||
        FIXTURE_CALL(WaitForSingleObject(observed[3], 0)) != WAIT_TIMEOUT ||
        !issuer_times(observed[3], &birth, &ended) || birth != expected_birth || ended) goto fail_child;
    stage = "STATUS_ISSUER_ENDPOINT";
    if (g2_issuer_status_endpoint(observed[1], (DWORD)issuer ^ 1U) ||
        C.issue[0] || C.uncertain ||
        !g2_issuer_status_endpoint(observed[1], (DWORD)issuer)) goto fail_child;
    stage = "SYNTHETIC_PROVIDER_PAIRS";
    for (size_t i = 0; i < _countof(ids); ++i) {
        HANDLE meta = observed[4 + 2 * i], section = observed[5 + 2 * i];
        BYTE *view;
        BOOL matches, unmapped;
        if (!root_query_handle(meta, G2_SOURCE_OBSERVER_ACCESS, &grant) ||
            !FIXTURE_CALL(GetFileInformationByHandleEx(meta, FileIdInfo, &ids[i], sizeof(ids[i]))) ||
            !root_query_handle(section, SECTION_MAP_READ, &grant)) goto fail_child;
        view = FIXTURE_CALL(MapViewOfFile(section, FILE_MAP_READ, 0, 0, G2_MAP_SIZE));
        if (!view) goto fail_child;
        matches = view[0] == (BYTE)('A' + i);
        unmapped = FIXTURE_CALL(UnmapViewOfFile(view));
        if (!matches || !unmapped) goto fail_child;
        ++mapped;
    }
    stage = "DISTINCT_RECEIPT_AND_ACK";
    if (!child_receipt_reader(observed[26], (DWORD)issuer) ||
        !g2_ack_reader_identity(observed[27], observed[26], (DWORD)issuer,
          G2_ENTRY_FILE_TYPE, G2_ENTRY_PIPE_STATE, G2_ENTRY_RECEIPT_SERVER_PID)) goto fail_child;
    stage = "PLAN_FRAME_AND_EOF";
    if (!entry_receive_dispatch_plan(path, digest) || _wcsicmp(path, FIXTURE_NORMAL_PLAN)) goto fail_child;
    hash_memory(ids, sizeof(ids), id_digest);
    fputs("V562 ordinary inherited-handle and offer fixture\n", stderr);
    if (fflush(stderr) != 0) return 2;
    return mapped == G2_FORMAL_PROVIDER_COUNT &&
        issuer_grant == G2_ENTRY_ISSUER_QUERY_WAIT ?
        child_offer_and_terminal(observed[26], digest, id_digest, (DWORD)issuer) : 2;

fail_child:
    fprintf(stderr, "V559_FAIL %s %s %lu\n", stage, C.issue, C.last_error);
    fflush(stderr);
    return 2;
}

static BOOL write_source(Pin *pin, const wchar_t *path, const BYTE *bytes, DWORD size)
{
    HANDLE writer = open_file(path, GENERIC_WRITE, 0, CREATE_NEW, FALSE, FALSE, C.create_sd);
    return writer && write_bytes(writer, bytes, size) && close_held(writer) &&
        wcscpy_s(pin->path, PATH_CAP, path) == 0 &&
        (pin->handle = open_file(path, GENERIC_READ | READ_CONTROL, FILE_SHARE_READ,
                                 OPEN_EXISTING, FALSE, FALSE, NULL)) &&
        file_identity(pin->handle, pin->path, &pin->identity, FALSE) && pin->identity.bytes == size;
}

static int send_fixture(BOOL inject_refusal)
{
    static const BYTE plan_bytes[] = "{\"approved\":false,\"scope\":\"V562 ordinary fixture only\"}\n";
    const wchar_t *case_dir = inject_refusal ? FIXTURE_DIR L"\\refusal" : FIXTURE_DIR L"\\normal";
    HANDLE allow[G2_ISSUER_ENTRY_HANDLES], out_reader = NULL, err_reader = NULL, query_only = NULL;
    G2IssuerEntryLaunchGrants grants = {0};
    G2IssuerCarrier carrier = {0}, receipt = {0}, ack = {0};
    Pin pins[G2_FORMAL_PROVIDER_COUNT] = {0}, plan = {0};
    FILE_ID_INFO ids[G2_FORMAL_PROVIDER_COUNT] = {0};
    STARTUPINFOEXW si = {0};
    PROCESS_INFORMATION pi = {0};
    SIZE_T attr_bytes = 0;
    wchar_t path[PATH_CAP], image[PATH_CAP], command[G2_ISSUER_ENTRY_CMD_CAP], pipe[128];
    BYTE body[G2_MAP_SIZE] = {0};
    FixtureStream err = {0};
    JoinedStatus status = {0};
    G2IssuerAdoptedOffer adopted = {0};
    Json banner_json;
    char banner[512], offer[G2_ENTRY_ROOT_OFFER_MAX], status_sha[65] = "";
    char err_hex[RAW_CAP * 2 + 1], id_digest[65] = "";
    DWORD banner_width = 0, offer_width = 0, pipe_capacity = 0, root_exit = MAXDWORD;
    uint64_t banner_pid = 0, banner_born = 0, root_born = 0, root_ended = 0;
    uint64_t issuer_birth = 0, issuer_exit = 0, child_birth = 0, child_exit = 0, sampled_birth = 0;
    uint64_t send_write_before = 0, send_write_delta = 0;
    DWORD exit = MAXDWORD, previous_suspend = MAXDWORD, image_length, wait_error = 0;
    BOOL attrs = FALSE, terminal = FALSE, same_files = FALSE, success = FALSE, closed;
    BOOL sent, refusal_observed = FALSE, copies_closed = FALSE;
    BOOL anonymous_status_refused = FALSE, query_only_refused = FALSE;
    BOOL offer_adopted = FALSE, reply_sent = FALSE, root_terminal = FALSE, raw_end = FALSE;
    unsigned creates = 0, resumes = 0, stops = 0;
    const char *stage = "PARENT_SCOPE";

    if (!ordinary() || !g2_chain_open_meter(1048576, 96)) goto finish;
    C.write_cap = 1048576;
    C.tail_read_cap = 1048576;
    C.work_cap = 1000; C.tail_cap = 300;
    C.native_work_cap = 7000; C.native_tail_cap = 2000; C.clock_cap = 6000;
    sha_init(&status.digest);
    image_length = FIXTURE_CALL(GetModuleFileNameW(NULL, image, PATH_CAP));
    if (!image_length || image_length >= PATH_CAP || _wcsicmp(image, FIXTURE_EXE) ||
        !CALL(O_SDDL, 0, 0, ConvertStringSecurityDescriptorToSecurityDescriptorW(
             L"D:P(A;;GA;;;SY)(A;;GA;;;" OWNER_SID L")", 1, &C.create_sd, NULL))) goto finish;
    stage = "PROVIDER_FILES_AND_PLAN";
    for (size_t i = 0; i < _countof(pins); ++i) {
        body[0] = (BYTE)('A' + i);
        if (swprintf_s(path, _countof(path), L"%s\\synthetic-provider-%02zu.raw", case_dir, i) <= 0 ||
            !write_source(&pins[i], path, body, sizeof(body))) goto finish;
        memcpy(&ids[i], pins[i].identity.id, sizeof(ids[i]));
        grants.providers[2*i] = g2_source_observer_duplicate(pins[i].handle, TRUE);
        grants.providers[2*i+1] = g2_source_map_grant(pins[i].handle);
        if (!grants.providers[2*i] || !grants.providers[2*i+1]) goto finish;
    }
    hash_memory(ids, sizeof(ids), id_digest);
    if (swprintf_s(path, _countof(path), L"%s\\execution_plan.json", case_dir) <= 0 ||
        !write_source(&plan, path, plan_bytes, sizeof(plan_bytes)-1) ||
        !hash_handle(plan.handle, &plan.identity, plan.sha, NULL, 0)) goto finish;
    status.raw = open_file(FIXTURE_STATUS_PATH, GENERIC_READ | GENERIC_WRITE | READ_CONTROL,
        FILE_SHARE_READ, CREATE_NEW, FALSE, FALSE, C.create_sd);
    if (!status.raw) goto finish;
    stage = "PIPE_AND_HANDLE_GRANTS";
    if (swprintf_s(pipe, _countof(pipe), L"\\\\.\\pipe\\g2-issuer-v560-%lu-plan", GetCurrentProcessId()) <= 0 ||
        !g2_issuer_entry_plan_prepare(&carrier, pipe, C.create_sd) ||
        !reader_grant(&receipt, L"receipt", &grants.receipt_reader) ||
        !reader_grant(&ack, L"ack", &grants.ack_reader) ||
        !capture_pipe(&err_reader, &grants.stderr_writer) ||
        !issuer_times(GetCurrentProcess(), &issuer_birth, &issuer_exit) || issuer_exit ||
        !narrow(GetCurrentProcess(), PROCESS_QUERY_LIMITED_INFORMATION, &query_only)) goto finish;
    stage = "V559_GRANT_COMPARISON";
    anonymous_status_refused = !g2_issuer_status_endpoint(grants.stderr_writer, GetCurrentProcessId()) &&
        !C.issue[0] && !C.uncertain;
    if (FIXTURE_CALL(WaitForSingleObject(query_only, 0)) == WAIT_FAILED) wait_error = GetLastError();
    query_only_refused = wait_error == ERROR_ACCESS_DENIED;
    if (!anonymous_status_refused || !query_only_refused || !close_held(query_only)) goto finish;
    stage = "ISSUER_STATUS_AND_QUERY_WAIT";
    if (swprintf_s(pipe, _countof(pipe), L"\\\\.\\pipe\\g2-issuer-v560-%lu-status", GetCurrentProcessId()) <= 0 ||
        !g2_issuer_prepare_entry_status(pipe, C.create_sd, G2_ISSUER_STATUS_REQUEST_CEILING,
            &pipe_capacity, &out_reader, &grants.stdout_writer) ||
        !g2_issuer_prepare_entry_query_wait(&grants.issuer_query)) goto finish;
    grants.stdin_reader = carrier.reader;
    if (!g2_issuer_entry_launch_command(image, GetCurrentProcessId(), issuer_birth, &grants, allow, command)) goto finish;
    for (size_t i = 0; i < _countof(allow); ++i) if (!inherit_flag(allow[i])) goto finish;

    stage = "CLOSED_ALLOWLIST_AND_SUSPENDED_CREATE";
    si.StartupInfo.cb = sizeof(si);
    si.StartupInfo.dwFlags = STARTF_USESTDHANDLES;
    si.StartupInfo.hStdInput = grants.stdin_reader;
    si.StartupInfo.hStdOutput = grants.stdout_writer;
    si.StartupInfo.hStdError = grants.stderr_writer;
    if (FIXTURE_CALL(InitializeProcThreadAttributeList(NULL, 1, 0, &attr_bytes)) ||
        GetLastError() != ERROR_INSUFFICIENT_BUFFER || !attr_bytes || attr_bytes > 4096) goto finish;
    si.lpAttributeList = FIXTURE_CALL(HeapAlloc(GetProcessHeap(), 0, attr_bytes));
    if (!si.lpAttributeList ||
        !FIXTURE_CALL(InitializeProcThreadAttributeList(si.lpAttributeList, 1, 0, &attr_bytes))) goto finish;
    attrs = TRUE;
    if (!FIXTURE_CALL(UpdateProcThreadAttribute(si.lpAttributeList, 0, PROC_THREAD_ATTRIBUTE_HANDLE_LIST,
                                               allow, sizeof(allow), NULL, NULL))) goto finish;
    ++creates;
    if (!FIXTURE_CALL(CreateProcessW(image, command, NULL, NULL, TRUE,
           CREATE_SUSPENDED | EXTENDED_STARTUPINFO_PRESENT | CREATE_NO_WINDOW, NULL, case_dir,
           &si.StartupInfo, &pi))) goto finish;
    hold(pi.hProcess, "fixture_original_process");
    hold(pi.hThread, "fixture_original_thread");
    if (FIXTURE_CALL(GetProcessId(pi.hProcess)) != pi.dwProcessId ||
        !issuer_times(pi.hProcess, &child_birth, &child_exit) || child_exit ||
        FIXTURE_CALL(WaitForSingleObject(pi.hProcess, 0)) != WAIT_TIMEOUT) goto finish;

    stage = "PLAN_BINDING";
    send_write_before = C.write_requests;
    if (inject_refusal) plan.identity.id[sizeof(plan.identity.id)-1] ^= 1;
    sent = g2_issuer_send_entry_plan(&carrier, &plan);
    if (inject_refusal) plan.identity.id[sizeof(plan.identity.id)-1] ^= 1;
    send_write_delta = C.write_requests - send_write_before;
    if (!sent) C.tail = TRUE;
    if (inject_refusal) {
        refusal_observed = !sent && !strcmp(C.issue, "SOURCE_CHANGED") &&
            !carrier.write_issued && !carrier.unknown && !send_write_delta;
        if (!refusal_observed || !close_held(carrier.writer)) goto finish;
        carrier.writer = NULL;
        carrier.writer_closed = TRUE;
    } else if (!sent || !carrier.writer_closed) goto finish;

    stage = "PARENT_LAUNCH_COPY_CLOSE";
    for (size_t i = 0; i < _countof(allow); ++i) if (!close_held(allow[i])) goto finish;
    copies_closed = TRUE;
    if (inject_refusal) {
        stage = "OWNED_SUSPENDED_REFUSAL_STOP";
        if (FIXTURE_CALL(WaitForSingleObject(pi.hProcess, 0)) != WAIT_TIMEOUT) goto finish;
        ++stops;
        if (!FIXTURE_CALL(TerminateProcess(pi.hProcess, FIXTURE_ABORT_CODE))) goto finish;
    } else {
        stage = "RESUME";
        ++resumes;
        previous_suspend = FIXTURE_CALL(ResumeThread(pi.hThread));
        if (previous_suspend != 1) goto finish;
    }
    stage = "LIVE_STATUS_BANNER";
    if (!live_status_message(out_reader, &status, banner, sizeof(banner), &banner_width) ||
        !parse(&banner_json, banner, banner_width, C.pt) ||
        !jeq(&banner_json, member(&banner_json, 0, "state"), "NATIVE_ENTRY_AWAITING_PROTECTED_PLAN") ||
        !number_member(&banner_json, 0, "pid", &banner_pid) || banner_pid != pi.dwProcessId ||
        !issuer_offer_decimal(&banner_json, "created", &banner_born) || banner_born != child_birth)
        goto finish;
    stage = "LIVE_STATUS_OFFER";
    if (!live_status_message(out_reader, &status, offer, sizeof(offer), &offer_width)) goto finish;
    offer_adopted = issuer_adopt_entry_offer(pi.hProcess, pi.dwProcessId, child_birth,
        image, image, FIXTURE_RAW_PATH, plan.sha, offer, offer_width, &adopted);
    if (!offer_adopted) goto finish;
    stage = "REPLY_ONLY_AFTER_ORIGINAL_ADOPTION";
    reply_sent = g2_issuer_carrier_send_once(&receipt, (const BYTE *)"F", 1);
    if (!reply_sent || !receipt.writer_closed) goto finish;
    stage = "ORIGINAL_EXIT";
    terminal = FIXTURE_CALL(WaitForSingleObject(pi.hProcess, inject_refusal ? 3000 : 16000)) == WAIT_OBJECT_0;
    if (!terminal || !FIXTURE_CALL(GetExitCodeProcess(pi.hProcess, &exit)) ||
        !issuer_times(pi.hProcess, &sampled_birth, &child_exit) ||
        sampled_birth != child_birth || child_exit < child_birth) goto finish;
    C.tail = TRUE;
    stage = "DUAL_EOF_AND_SOURCE_END";
    {
        BOOL out_ok = terminal_status_capture(out_reader, &status);
        BOOL err_ok = drain_terminated_stream(err_reader, &err);
        root_terminal = (DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(adopted.root, 0)) == WAIT_OBJECT_0 &&
            issuer_times(adopted.root, &root_born, &root_ended) &&
            root_born == adopted.root_created && root_ended >= root_born &&
            FIXTURE_CALL(GetExitCodeProcess(adopted.root, &root_exit)) && root_exit == 86;
        raw_end = same_file_end(adopted.raw_reader, &adopted.raw);
        same_files = same_file_end(plan.handle, &plan.identity);
        for (size_t i = 0; i < _countof(pins) && same_files; ++i)
            same_files = same_file_end(pins[i].handle, &pins[i].identity);
        success = out_ok && err_ok && same_files && root_terminal && raw_end && exit == 0;
    }

finish:
    C.tail = TRUE;
    if (pi.hProcess && !terminal) {
        if (FIXTURE_CALL(WaitForSingleObject(pi.hProcess, 0)) == WAIT_OBJECT_0) terminal = TRUE;
        else if (resumes) {
            if (receipt.writer && !receipt.writer_closed && close_held(receipt.writer)) {
                receipt.writer = NULL;
                receipt.writer_closed = TRUE;
            }
            terminal = FIXTURE_CALL(WaitForSingleObject(pi.hProcess, 8000)) == WAIT_OBJECT_0;
            if (!terminal) {
                fprintf(stderr, "ENTRY_AND_NESTED_ORIGINALS_RETAINED_UNKNOWN\n");
                fflush(stderr);
                Sleep(INFINITE);
                return 3;
            }
        } else if (!stops) {
            ++stops;
            if (FIXTURE_CALL(TerminateProcess(pi.hProcess, FIXTURE_ABORT_CODE)))
                terminal = FIXTURE_CALL(WaitForSingleObject(pi.hProcess, 3000)) == WAIT_OBJECT_0;
        }
    }
    if (attrs) FIXTURE_CALL(DeleteProcThreadAttributeList(si.lpAttributeList));
    closed = !si.lpAttributeList || FIXTURE_CALL(HeapFree(GetProcessHeap(), 0, si.lpAttributeList));
    closed = (!pi.hProcess || terminal) && release_all() && closed;
    success = success && closed;
    sha_final(&status.digest, status_sha);
    hex(err.bytes, err.used, err_hex);
    printf("{\"state\":\"%s\",\"stage\":\"%s\",\"issue\":\"%s\",\"win32\":%lu,"
        "\"child_pid\":%lu,\"child_created\":\"%llu\",\"child_exited\":\"%llu\",\"child_exit\":%lu,"
        "\"create_calls\":%u,\"resume_calls\":%u,\"resume_previous_count\":%lu,\"stop_calls\":%u,"
        "\"plan_refusal_observed\":%s,\"plan_write_issued\":%s,\"plan_write_delta\":%llu,"
        "\"plan_writer_closed\":%s,\"local_inherited_copies_closed\":%s,"
        "\"writer_closed_before_resume\":%s,\"original_terminal\":%s,\"known_handles_closed\":%s,"
        "\"stdout_eof\":%s,\"stderr_eof\":%s,\"stdout_reads\":%u,\"stderr_reads\":%u,"
        "\"status_bytes\":%llu,\"status_read_requests\":%llu,\"status_messages\":%u,"
        "\"status_more_data\":%u,\"status_polls\":%u,\"status_sha256\":\"%s\",\"pipe_capacity\":%lu,"
        "\"offer_adopted_from_original\":%s,\"reply_sent_after_adoption\":%s,"
        "\"adopted_root_pid\":%lu,\"adopted_root_created\":\"%llu\",\"adopted_root_exited\":\"%llu\","
        "\"adopted_root_exit\":%lu,\"adopted_root_terminal\":%s,\"adopted_raw_end\":%s,"
        "\"same_file_end\":%s,\"ordered_id_sha256\":\"%s\",\"plan_sha256\":\"%s\",\"frame_bytes\":%lu,"
        "\"anonymous_status_refused\":%s,\"query_only_wait_refused\":%s,\"query_only_wait_error\":%lu,"
        "\"work_calls\":%llu,\"tail_calls\":%llu,\"direct_work_calls\":%u,\"direct_tail_calls\":%u,"
        "\"final_report_c_stdio_calls_if_exit_zero\":2,"
        "\"stderr_hex\":\"%s\",\"formal_starts\":0}\n",
        (success ? (inject_refusal ? "PASS_PLAN_SOURCE_FIRST_REFUSAL" : "PASS_LIVE_ENTRY_OFFER_TERMINAL_JOIN")
                 : "FIXTURE_UNCONFIRMED"), stage, C.issue, C.issue_error,
        pi.dwProcessId, (unsigned long long)child_birth, (unsigned long long)child_exit, exit,
        creates, resumes, previous_suspend, stops, refusal_observed ? "true" : "false",
        carrier.write_issued ? "true" : "false", (unsigned long long)send_write_delta,
        carrier.writer_closed ? "true" : "false", copies_closed ? "true" : "false",
        carrier.writer_closed && resumes ? "true" : "false",
        terminal ? "true" : "false", closed ? "true" : "false", status.eof ? "true" : "false",
        err.eof ? "true" : "false", status.reads, err.reads,
        (unsigned long long)status.bytes, (unsigned long long)status.requests, status.messages,
        status.more_data, status.polls, status_sha, pipe_capacity, offer_adopted ? "true" : "false",
        reply_sent ? "true" : "false", adopted.root_pid, (unsigned long long)adopted.root_created,
        (unsigned long long)root_ended, root_exit, root_terminal ? "true" : "false",
        raw_end ? "true" : "false", same_files ? "true" : "false", id_digest,
        plan.sha, carrier.bytes_written, anonymous_status_refused ? "true" : "false",
        query_only_refused ? "true" : "false", wait_error,
        (unsigned long long)C.work_calls, (unsigned long long)C.tail_calls,
        direct_work_calls, direct_tail_calls, err_hex);
    return fflush(stdout) == 0 && success ? 0 : 2;
}

int wmain(int argc, wchar_t **argv)
{
    if (argc == 1) return send_fixture(FALSE);
    if (argc == 2 && !wcscmp(argv[1], L"--fixture-root-never-resumed")) {
        HANDLE marker = CreateFileW(FIXTURE_DIR L"\\normal\\ROOT_STUB_ENTERED.marker",
            GENERIC_WRITE, 0, NULL, CREATE_NEW, 0, NULL);
        if (marker != INVALID_HANDLE_VALUE) CloseHandle(marker);
        return 99;
    }
    if (argc == G2_ENTRY_DISPATCH_ARGC && !wcscmp(argv[1], L"--dispatch-protected-plan"))
        return receive_fixture(argc, argv);
    return 2;
}
