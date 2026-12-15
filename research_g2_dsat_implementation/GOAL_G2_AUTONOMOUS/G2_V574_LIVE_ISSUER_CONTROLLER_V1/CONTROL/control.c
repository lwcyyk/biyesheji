#include "entry_candidate_embedded.c"
#include "g2_native_entry_plan_sender_v1.h"
#include "g2_issuer_entry_launch_command_v1.h"
#include "g2_issuer_entry_status_grants_v1.h"
#include "g2_issuer_entry_offer_adopt_v1.h"

#define FIXTURE_LEAF L"G2_V574_LIVE_ISSUER_CONTROLLER_V1\\CONTROL"
#define FIXTURE_DIR RESEARCH_PATH L"\\" FIXTURE_LEAF
#define FIXTURE_EXE FIXTURE_DIR L"\\control.exe"
#define FIXTURE_NORMAL_PLAN FIXTURE_DIR L"\\normal\\execution_plan.json"
#define FIXTURE_ABORT_CODE 92U
#define RAW_CAP 2048U
#define FIXTURE_RAW_PATH FIXTURE_DIR L"\\normal\\root.stdout.raw"
#define FIXTURE_STATUS_PATH FIXTURE_DIR L"\\normal\\entry.status.raw"
#define FIXTURE_POLL_COUNT 500U
#include "g2_live_entry_controller_v1.h"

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
    static const BYTE plan_bytes[]="{\"approved\":false,\"scope\":\"V574 ordinary fixture\"}\n";
    const wchar_t *dir=inject_refusal?FIXTURE_DIR L"\\refusal":FIXTURE_DIR L"\\normal";
    HANDLE allow[G2_ISSUER_ENTRY_HANDLES],out=NULL,err=NULL,unused=NULL;
    G2IssuerEntryLaunchGrants grants={0};
    G2IssuerCarrier plan_lane={0},receipt={0},ack={0};
    Pin pins[G2_FORMAL_PROVIDER_COUNT]={0},plan={0};
    G2LiveEntry live={0};
    G2LiveStream streams[2];
    G2IssuerAdoptedOffer adopted={0};
    JoinedStatus prefix={0};
    Json parsed;
    BYTE block[G2_MAP_SIZE]={0};
    wchar_t path[PATH_CAP],image[PATH_CAP],command[G2_ISSUER_ENTRY_CMD_CAP],pipe[128];
    char observer[96],extra=0,banner[512],offer[G2_ENTRY_ROOT_OFFER_MAX];
    uint64_t issuer_born=0,ended=0,observer_pid=0,observer_born=0,root_born=0,root_gone=0;
    unsigned long ack_pid=0;unsigned long long ack_born=0;
    DWORD width=0,capacity=0,root_exit=MAXDWORD;
    BOOL success=FALSE,closed=FALSE,same=FALSE,root_terminal=FALSE,refused=FALSE,observed=FALSE;
    BOOL stream_ok=FALSE;
    const char *stage="ORDINARY_ADMISSION";
    ZeroMemory(streams,sizeof(streams));
    if(!ordinary() || !g2_chain_open_meter(1048576,128))goto finish;
    C.work_cap=1100;C.tail_cap=420;C.native_work_cap=7000;C.native_tail_cap=2600;
    C.clock_cap=6000;C.write_cap=1048576;C.tail_read_cap=1048576;
    if(!FIXTURE_CALL(GetModuleFileNameW(NULL,image,PATH_CAP)) || _wcsicmp(image,FIXTURE_EXE) ||
       !CALL(O_SDDL,0,0,ConvertStringSecurityDescriptorToSecurityDescriptorW(
          L"D:P(A;;GA;;;SY)(A;;GA;;;" OWNER_SID L")",1,&C.create_sd,NULL)))goto finish;
    stage="SYNTHETIC_PROVIDER_AND_PLAN_SOURCES";
    for(size_t i=0;i<_countof(pins);++i) {
        block[0]=(BYTE)('A'+i);
        if(swprintf_s(path,PATH_CAP,L"%s\\synthetic-provider-%02zu.raw",dir,i)<=0 ||
           !write_source(&pins[i],path,block,sizeof(block)))goto finish;
        grants.providers[2*i]=g2_source_observer_duplicate(pins[i].handle,TRUE);
        grants.providers[2*i+1]=g2_source_map_grant(pins[i].handle);
        if(!grants.providers[2*i] || !grants.providers[2*i+1])goto finish;
    }
    if(swprintf_s(path,PATH_CAP,L"%s\\execution_plan.json",dir)<=0 ||
       !write_source(&plan,path,plan_bytes,sizeof(plan_bytes)-1) ||
       !hash_handle(plan.handle,&plan.identity,plan.sha,NULL,0))goto finish;
    if(swprintf_s(path,PATH_CAP,L"%s\\entry.status.raw",dir)<=0)goto finish;
    prefix.raw=open_file(path,GENERIC_READ|GENERIC_WRITE|READ_CONTROL,FILE_SHARE_READ,
                         CREATE_NEW,FALSE,FALSE,C.create_sd);
    if(!prefix.raw || swprintf_s(path,PATH_CAP,L"%s\\entry.stderr.raw",dir)<=0)goto finish;
    unused=open_file(path,GENERIC_READ|GENERIC_WRITE|READ_CONTROL,FILE_SHARE_READ,
                     CREATE_NEW,FALSE,FALSE,C.create_sd);
    if(!unused)goto finish;
    sha_init(&prefix.digest);
    stage="EXACT_28_HANDLE_ABI";
    if(swprintf_s(pipe,_countof(pipe),L"\\\\.\\pipe\\g2-issuer-v574-%lu-plan",GetCurrentProcessId())<=0 ||
       !g2_issuer_entry_plan_prepare(&plan_lane,pipe,C.create_sd) ||
       !reader_grant(&receipt,L"receipt",&grants.receipt_reader) ||
       !reader_grant(&ack,L"ack",&grants.ack_reader) ||
       !capture_pipe(&err,&grants.stderr_writer) ||
       !issuer_times(GetCurrentProcess(),&issuer_born,&ended) || ended ||
       swprintf_s(pipe,_countof(pipe),L"\\\\.\\pipe\\g2-issuer-v574-%lu-status",GetCurrentProcessId())<=0 ||
       !g2_issuer_prepare_entry_status(pipe,C.create_sd,G2_ISSUER_STATUS_REQUEST_CEILING,
            &capacity,&out,&grants.stdout_writer) ||
       !g2_issuer_prepare_entry_query_wait(&grants.issuer_query))goto finish;
    grants.stdin_reader=plan_lane.reader;
    if(!g2_issuer_entry_launch_command(image,GetCurrentProcessId(),issuer_born,&grants,allow,command))goto finish;
    stage="SHARED_SUSPENDED_CREATE";
    if(!g2_live_create(&live,image,command,dir,allow,_countof(allow),NULL) ||
       !g2_live_close_launch_copies(&live,allow,_countof(allow)))goto finish;
    /* The external observer duplicates from this actual original handle. */
    printf("{\"event\":\"ENTRY_BORN_SUSPENDED\",\"pid\":%lu,\"created\":\"%llu\","
           "\"original_handle\":\"%llu\",\"formal_starts\":0}\n",
           live.original.dwProcessId,(unsigned long long)live.born,
           (unsigned long long)(UINT_PTR)live.original.hProcess);
    if(fflush(stdout) || !fgets(observer,sizeof(observer),stdin) ||
       sscanf_s(observer,"ACK %lu %llu %c",&ack_pid,&ack_born,&extra,1u)!=2 ||
       !g2_live_observer_ack(&live,(DWORD)ack_pid,(uint64_t)ack_born))goto finish;
    observed=TRUE;
    stage="SOURCE_BOUND_PLAN_AND_FIRST_REFUSAL";
    if(inject_refusal)plan.identity.id[sizeof(plan.identity.id)-1]^=1;
    success=g2_issuer_send_entry_plan(&plan_lane,&plan);
    if(inject_refusal)plan.identity.id[sizeof(plan.identity.id)-1]^=1;
    if(inject_refusal) {
        refused=!success && !strcmp(C.issue,"SOURCE_CHANGED") && !plan_lane.write_issued && !plan_lane.unknown;
        C.tail=TRUE;
        if(!refused || !close_held(plan_lane.writer))goto finish;
        plan_lane.writer=NULL;
        if(!g2_live_dispose_suspended(&live,FIXTURE_ABORT_CODE,3000))goto finish;
        root_terminal=TRUE;
    } else {
        /* These values only describe this synthetic plan and observer ACK. */
        if(!success || !g2_live_resume(&live,&plan_lane,TRUE,observed))goto finish;
        stage="LIVE_OFFER_ORIGINAL_ADOPTION";
        if(!live_status_message(out,&prefix,banner,sizeof(banner),&width) ||
           !parse(&parsed,banner,width,C.pt) ||
           !jeq(&parsed,member(&parsed,0,"state"),"NATIVE_ENTRY_AWAITING_PROTECTED_PLAN") ||
           !number_member(&parsed,0,"pid",&observer_pid) || observer_pid!=live.original.dwProcessId ||
           !issuer_offer_decimal(&parsed,"created",&observer_born) || observer_born!=live.born ||
           !live_status_message(out,&prefix,offer,sizeof(offer),&width) ||
           !issuer_adopt_entry_offer(live.original.hProcess,live.original.dwProcessId,live.born,
                image,image,FIXTURE_RAW_PATH,plan.sha,offer,width,&adopted) ||
           !g2_issuer_carrier_send_once(&receipt,(const BYTE *)"F",1))goto finish;
    }
    stage="SHARED_DUAL_DRAIN_AND_ORIGINAL_TERMINAL";
    g2_live_stream_init(&streams[0],out,prefix.raw,capacity);
    streams[0].bytes=prefix.bytes;streams[0].requests=prefix.requests;
    streams[0].reads=prefix.reads;streams[0].digest=prefix.digest;
    g2_live_stream_init(&streams[1],err,unused,RAW_CAP);
    for(unsigned poll=0;poll<256;++poll) {
        if(!g2_live_stream_step(&streams[0]) || !g2_live_stream_step(&streams[1]) ||
           !g2_live_wait_step(&live))goto finish;
        if(live.terminal && streams[0].eof && streams[1].eof){stream_ok=TRUE;break;}
        if(!CALL(O_SLEEP,0,0,(Sleep(10),1)))goto finish;
    }
    C.tail=TRUE;
    if(!stream_ok)goto finish;
    if(!inject_refusal) {
        root_terminal=(DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(adopted.root,0))==WAIT_OBJECT_0 &&
            issuer_times(adopted.root,&root_born,&root_gone) && root_born==adopted.root_created &&
            root_gone>=root_born && FIXTURE_CALL(GetExitCodeProcess(adopted.root,&root_exit)) && root_exit==86;
    }
    same=same_file_end(plan.handle,&plan.identity);
    for(size_t i=0;i<_countof(pins)&&same;++i)same=same_file_end(pins[i].handle,&pins[i].identity);
    if(adopted.raw_reader)same=same && same_file_end(adopted.raw_reader,&adopted.raw);
    if(!same || !root_terminal || !g2_live_release(&live,streams[0].eof,streams[1].eof,root_terminal))goto finish;
    success=inject_refusal ? refused && live.exit_code==FIXTURE_ABORT_CODE :
        live.exit_code==0 && streams[0].bytes==prefix.bytes+G2_ENTRY_SUMMARY_CAP-1;
finish:
    C.tail=TRUE;
    if(live.create_returned && !live.terminal) {
        if(!live.resumes && !live.stops && !live.uncertain)
            g2_live_dispose_suspended(&live,FIXTURE_ABORT_CODE,3000);
        if(!live.terminal) {
            fprintf(stderr,"V574_ORIGINALS_RETAINED_UNKNOWN %s %s\n",stage,C.issue);
            fflush(stderr);Sleep(INFINITE);return 3;
        }
    }
    if(live.attributes_ready) {
        CALL(O_ATTRIBUTE_DELETE,0,0,(DeleteProcThreadAttributeList(live.startup.lpAttributeList),1));
        live.attributes_ready=FALSE;
    }
    closed=release_all();
    success=success && closed && live.originals_released && stream_ok;
    printf("{\"state\":\"%s\",\"stage\":\"%s\",\"issue\":\"%s\",\"work_calls\":%llu,"
      "\"tail_calls\":%llu,\"native_work\":%llu,\"native_tail\":%llu,\"clocks\":%llu,"
      "\"direct_work_calls\":%u,\"direct_tail_calls\":%u,\"source_requests\":%llu,\"write_requests\":%llu,"
      "\"peak_handles\":%zu,\"create_calls\":%u,\"resume_calls\":%u,\"stop_calls\":%u,"
      "\"child_pid\":%lu,\"child_created\":\"%llu\",\"child_exited\":\"%llu\",\"child_exit\":%lu,"
      "\"original_terminal\":%s,\"originals_released\":%s,\"observer_bound\":%s,"
      "\"plan_write_issued\":%s,\"refusal_observed\":%s,\"root_terminal\":%s,\"sources_final\":%s,"
      "\"stdout_bytes\":%llu,\"stdout_requests\":%llu,\"stdout_eof\":%s,\"stdout_sha256\":\"%s\","
      "\"stderr_bytes\":%llu,\"stderr_requests\":%llu,\"stderr_eof\":%s,\"stderr_sha256\":\"%s\","
      "\"selected_stream_reads\":[%llu,%llu],\"known_handles_closed\":%s,"
      "\"extra_report_c_stdio_calls\":6,\"extra_observer_input_c_stdio_calls\":2,"
      "\"formal_starts\":0,\"authority_scope\":\"ORDINARY_FIXTURE_ONLY\"}\n",
      success?(inject_refusal?"PASS_SHARED_SOURCE_FIRST_REFUSAL":"PASS_SHARED_LIVE_ENTRY_JOIN"):"UNKNOWN_NO_RETRY",
      stage,C.issue,(unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,
      (unsigned long long)C.native_work,(unsigned long long)C.native_tail,
      (unsigned long long)(C.clocks+C.freq_calls),direct_work_calls,direct_tail_calls,
      (unsigned long long)C.source_read_requests,(unsigned long long)C.write_requests,C.peak,
      live.creates,live.resumes,live.stops,live.original.dwProcessId,(unsigned long long)live.born,
      (unsigned long long)live.ended,live.exit_code,live.terminal?"true":"false",
      live.originals_released?"true":"false",observed?"true":"false",plan_lane.write_issued?"true":"false",
      refused?"true":"false",root_terminal?"true":"false",same?"true":"false",
      (unsigned long long)streams[0].bytes,(unsigned long long)streams[0].requests,
      streams[0].eof?"true":"false",streams[0].sha256,(unsigned long long)streams[1].bytes,
      (unsigned long long)streams[1].requests,streams[1].eof?"true":"false",streams[1].sha256,
      (unsigned long long)streams[0].reads,(unsigned long long)streams[1].reads,closed?"true":"false");
    return fflush(stdout)==0 && success?0:2;
}

int wmain(int argc, wchar_t **argv)
{
    if (argc == 2 && !wcscmp(argv[1], L"--send-normal")) return send_fixture(FALSE);
    if (argc == 2 && !wcscmp(argv[1], L"--send-refusal")) return send_fixture(TRUE);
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
