/* Owned synthetic writers and scratch files only. No entry into the formal G2 workload. */
#define wmain embedded_supervisor_main
#include "g2_native_supervisor_v22.c"
#undef wmain

#define RAW_BUILD RESEARCH_PATH L"\\G2_V435_SIX_LANE_TERMINAL_FIXTURE_V3"
#define RAW_TEST_EXE RAW_BUILD L"\\g2_external_raw_keeper.exe"
#define RAW_CAP 64U
#define ROLE_COUNT 3U
#define LANE_COUNT (2U * ROLE_COUNT)
#define RAW_APPEND_ACCESS (FILE_APPEND_DATA | SYNCHRONIZE | READ_CONTROL | FILE_READ_ATTRIBUTES)
#define TEST_STOP_EXIT 1128476719UL
#define TEST_COLD_CREATE ((Op)(O_LAST + 30))
#define TEST_TERMINAL_GUARD ((Op)(O_LAST + 31))
#define TEST_SIGNAL ((Op)(O_LAST + 32))
#define TEST_START_EVENT ((Op)(O_LAST + 33))

typedef struct {
    HANDLE process, ready;
    DWORD pid, exit;
    uint64_t created, exited;
    BOOL member_before_resume, ready_verified;
} TestWriter;

static Sink lanes[LANE_COUNT];
static TestWriter writers[ROLE_COUNT];
static DWORD created_count, ready_count, active_before;
static DWORD lock_conflicts_after_stop;
static BOOL keeper_outside, all_terminal;
static BOOL stop_return;
static const wchar_t *case_path = RAW_BUILD L"\\restricted";
typedef struct {
    DWORD assigned, seen;
    ULONG_PTR pid[16];
} JobPidList;
static JobPidList pre_ids, post_ids;
static wchar_t pre_image[16][PATH_CAP];
static DWORD pre_error[16], total_before, total_after;
static BOOL raw_finalization_pass, accounting_matches;
#include "G2_RAW_KEEPER_RESTRICTED_V3.h"
#include "g2_native_external_raw_keeper_v1.h"

static G2ExternalRawSnapshot snapshots[LANE_COUNT];
static HANDLE snapshot_handles[LANE_COUNT];
static DWORD recorded_snapshots, joined_snapshots, rejected_joins;
static uint64_t snapshot_read_bytes;
typedef struct {
    G2NativeRawKeeper keeper;
    BOOL terminal, retained, raw_launch_release_attempted;
} G2EntryDispatch;

static G2EntryDispatch terminal_custody;

static BOOL first_failure_control;
static BOOL launch_copies_closed_at_terminal;
static Pin fixture_image;

static BOOL g2_entry_recheck_leases(G2EntryDispatch *dispatch, const Pin *issuer, const Pin *plan)
{
    return dispatch->terminal && issuer->handle && plan->handle &&
        same_file_end(issuer->handle, &issuer->identity) &&
        same_file_end(plan->handle, &plan->identity);
}
static BOOL g2_entry_release_raw_launch_once(G2EntryDispatch *dispatch)
{
    if (dispatch->keeper.grants_closed)
        return TRUE;
    if (dispatch->raw_launch_release_attempted)
        return FALSE;
    dispatch->raw_launch_release_attempted = TRUE;
    return g2_keeper_close_launch_grants(&dispatch->keeper);
}

static BOOL g2_entry_finish_terminal_custody(G2EntryDispatch *dispatch,
                                              const Pin *issuer, const Pin *plan)
{
    BOOL leases, sealed;

    if (!dispatch->terminal || !g2_entry_release_raw_launch_once(dispatch)) {
        dispatch->retained = TRUE;
        return fail("ENTRY_TERMINAL_LAUNCH_GRANTS_UNCONFIRMED", 0);
    }
    leases = g2_entry_recheck_leases(dispatch, issuer, plan);
    sealed = g2_keeper_finish(&dispatch->keeper);
    if (!leases || !sealed) {
        dispatch->retained = TRUE;
        return fail("ENTRY_TERMINAL_SEAL_INCOMPLETE", 0);
    }
    return TRUE;
}

#define keeper terminal_custody.keeper

static BOOL vector_round_trip, live_seal_refused, combined_inner_join;
static size_t vector_width;
static const char *const attempt_key = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa";
static const char *const other_attempt = "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb";

static DWORD test_cap(DWORD index)
{
    return index == 0 ? 0 : RAW_CAP;
}

static DWORD test_length(DWORD index)
{
    return index == 1 ? 7 : test_cap(index);
}

static BOOL job_list(JobPidList *list)
{
    DWORD bytes = 0;
    if (!CALL(O_JOB_QUERY, sizeof(*list), 0, QueryInformationJobObject(C.guardian,
               JobObjectBasicProcessIdList, list, sizeof(*list), &bytes)) ||
        list->assigned != list->seen || list->seen > _countof(list->pid))
        return fail("TEST_JOB_PID_LIST", C.last_error);
    return TRUE;
}

static void observe_job_images(void)
{
    DWORD i;
    for (i = 0; i < pre_ids.seen; ++i) {
        DWORD chars = PATH_CAP;
        HANDLE process = (HANDLE)(ULONG_PTR)CALL(O_PEER_OPEN_PROCESS, 0, 0,
             OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, FALSE, (DWORD)pre_ids.pid[i]));
        if (!process) {
            pre_error[i] = C.last_error;
            continue;
        }
        hold(process, "owned_test_job_snapshot_pid");
        if (!CALL(O_IMAGE, sizeof(pre_image[i]), 0,
                  QueryFullProcessImageNameW(process, 0, pre_image[i], &chars)))
            pre_error[i] = C.last_error;
        if (!close_held(process))
            pre_error[i] = C.last_error;
    }
}

static BOOL init_meter(uint64_t writes)
{
    C.native_work_cap = 4800;
    C.native_tail_cap = 1800;
    C.clock_cap = 3300;
    C.handle_cap = 48;
    C.work_cap = 650;
    C.tail_cap = 250;
    C.read_cap = C.work_read_cap = C.tail_read_cap = 4096;
    C.write_cap = writes;
    C.deadline = 1e100;
    if (!native_take(1) || !QueryPerformanceFrequency(&C.frequency) || C.frequency.QuadPart <= 0)
        return FALSE;
    C.freq_calls = 1;
    C.deadline = now() + 25;
    return TRUE;
}

static BOOL create_test_lane(DWORD index)
{
    Sink *sink = &lanes[index];
    wchar_t name[32];
    Identity observed;

    if (swprintf_s(name, _countof(name), L"lane-%lu.raw", index) <= 0 ||
        !join(sink->path, case_path, name))
        return fail("TEST_RAW_NAME", 0);
    sink->cap = test_cap(index);
    sink->lock.Offset = sink->cap;
    sink->guard = open_file(sink->path, GENERIC_READ | GENERIC_WRITE | READ_CONTROL,
                            FILE_SHARE_READ | FILE_SHARE_WRITE, CREATE_NEW, FALSE, FALSE, C.create_sd);
    if (!sink->guard || !file_identity(sink->guard, sink->path, &sink->initial, FALSE) ||
        sink->initial.bytes || sink->initial.links != 1)
        return fail("TEST_RAW_NEW_OBJECT", C.last_error);
    if (!CALL(O_LOCK, 0, 0, LockFileEx(sink->guard,
              LOCKFILE_EXCLUSIVE_LOCK | LOCKFILE_FAIL_IMMEDIATELY, 0, 1, 0, &sink->lock)))
        return fail("TEST_RAW_LOCK", C.last_error);
    sink->locked = TRUE;
    sink->writer = open_file(sink->path, RAW_APPEND_ACCESS, FILE_SHARE_READ | FILE_SHARE_WRITE,
                            OPEN_EXISTING, FALSE, TRUE, NULL);
    if (!sink->writer || !file_identity(sink->writer, sink->path, &observed, FALSE) ||
        memcmp(&sink->initial, &observed, sizeof(observed)))
        return fail("TEST_RAW_APPEND_SAME_OBJECT", C.last_error);
    if (C.raw_reservation + sink->cap > C.write_cap)
        return fail("TEST_RAW_RESERVE", 0);
    C.raw_reservation += sink->cap;
    snapshot_handles[index] = g2_source_observer_duplicate(sink->guard, FALSE);
    return snapshot_handles[index] != NULL;
}

static BOOL birth_job(void)
{
    JOBOBJECT_EXTENDED_LIMIT_INFORMATION submitted = {0}, actual = {0};
    DWORD length = 0;
    BOOL member = TRUE;

    C.guardian = hold((HANDLE)(ULONG_PTR)CALL(O_JOB_CREATE, 0, 0, CreateJobObjectW(NULL, NULL)),
                      "owned_raw_component_stop_domain");
    submitted.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE |
                                                JOB_OBJECT_LIMIT_ACTIVE_PROCESS;
    submitted.BasicLimitInformation.ActiveProcessLimit = ROLE_COUNT;
    if (!C.guardian || !CALL(O_JOB_SET, 0, 0, SetInformationJobObject(C.guardian,
                                      JobObjectExtendedLimitInformation, &submitted, sizeof(submitted))) ||
        !CALL(O_JOB_QUERY, sizeof(actual), 0, QueryInformationJobObject(C.guardian,
                                      JobObjectExtendedLimitInformation, &actual, sizeof(actual), &length)) ||
        length != sizeof(actual) ||
        actual.BasicLimitInformation.LimitFlags != submitted.BasicLimitInformation.LimitFlags ||
        actual.BasicLimitInformation.ActiveProcessLimit != ROLE_COUNT ||
        !CALL(O_JOB_MEMBER, 4, 0, IsProcessInJob((HANDLE)(LONG_PTR)-1, C.guardian, &member)) ||
        member)
        return fail("TEST_JOB_LIMITS_OR_KEEPER_MEMBERSHIP", C.last_error);
    keeper_outside = TRUE;
    return TRUE;
}

static BOOL writer_ready(DWORD index)
{
    TestWriter *writer = &writers[index];
    HANDLE self = (HANDLE)(LONG_PTR)-1, event, inherited[3], wait_for[2];
    STARTUPINFOEXW si = {0};
    PROCESS_INFORMATION process = {0};
    LPPROC_THREAD_ATTRIBUTE_LIST attributes = (LPPROC_THREAD_ATTRIBUTE_LIST)attribute_storage;
    SIZE_T needed = 0;
    DWORD chars = PATH_CAP, wait;
    BOOL member = FALSE, ok = FALSE;
    FILETIME born = {0}, ended = {0}, kernel = {0}, user = {0};
    wchar_t command[PATH_CAP + 100], image[PATH_CAP];

    event = hold((HANDLE)(ULONG_PTR)CALL(TEST_START_EVENT, 0, 0,
                    CreateEventW(NULL, TRUE, FALSE, NULL)), "writer_ready_event");
    if (!event || !CALL(O_DUPLICATE_HANDLE, 0, 0,
              DuplicateHandle(self, event, self, &writer->ready, EVENT_MODIFY_STATE, TRUE, 0)) ||
        !hold(writer->ready, "writer_event_grant"))
        return fail("TEST_WRITER_EVENT", C.last_error);
    inherited[0] = lanes[2 * index].writer;
    inherited[1] = lanes[2 * index + 1].writer;
    inherited[2] = writer->ready;
    if (swprintf_s(command, _countof(command), L"\"%s\" %s %lu %llu %llu %llu", RAW_TEST_EXE,
            first_failure_control ? L"--writer-first-failure" : L"--writer-normal", index, (unsigned long long)(UINT_PTR)inherited[0], (unsigned long long)(UINT_PTR)inherited[1],
            (unsigned long long)(UINT_PTR)inherited[2]) < 0)
        return fail("TEST_WRITER_COMMAND", 0);
    if (CALL(O_ATTRIBUTE_SIZE, sizeof(needed), 0, InitializeProcThreadAttributeList(NULL, 2, 0, &needed)) ||
        C.last_error != ERROR_INSUFFICIENT_BUFFER || !needed || needed > sizeof(attribute_storage))
        return fail("TEST_WRITER_ATTRIBUTE_SIZE", C.last_error);
    if (!CALL(O_ATTRIBUTE_INIT, 0, 0, InitializeProcThreadAttributeList(attributes, 2, 0, &needed)))
        return fail("TEST_WRITER_ATTRIBUTE_INIT", C.last_error);
    if (!CALL(O_ATTRIBUTE_UPDATE, 0, 0, UpdateProcThreadAttribute(attributes, 0,
                  PROC_THREAD_ATTRIBUTE_HANDLE_LIST, inherited, sizeof(inherited), NULL, NULL)) ||
        !CALL(O_ATTRIBUTE_UPDATE, 0, 0, UpdateProcThreadAttribute(attributes, 0,
                  PROC_THREAD_ATTRIBUTE_JOB_LIST, &C.guardian, sizeof(C.guardian), NULL, NULL))) {
        fail("TEST_WRITER_ATTRIBUTES", C.last_error);
        goto finish;
    }
    si.StartupInfo.cb = sizeof(si);
    si.lpAttributeList = attributes;
    wchar_t environment[] = L"SystemRoot=C:\\Windows\0WINDIR=C:\\Windows\0\0";
    if (!CALL(O_CREATE, 0, 0, CreateProcessAsUserW(C.lua, RAW_TEST_EXE, command, NULL, NULL, TRUE,
                     CREATE_SUSPENDED | DETACHED_PROCESS | EXTENDED_STARTUPINFO_PRESENT | CREATE_UNICODE_ENVIRONMENT,
                     environment, case_path, &si.StartupInfo, &process))) {
        fail("TEST_WRITER_CREATE", C.last_error);
        goto finish;
    }
    writer->process = hold(process.hProcess, "original_raw_writer");
    hold(process.hThread, "original_raw_writer_thread");
    created_count++;
    writer->pid = (DWORD)CALL(O_PID, 4, 0, GetProcessId(writer->process));
    if (!writer->pid || writer->pid != process.dwProcessId ||
        (DWORD)CALL(O_TID, 4, 0, GetThreadId(process.hThread)) != process.dwThreadId ||
        !CALL(O_TIMES, 32, 0, GetProcessTimes(writer->process, &born, &ended, &kernel, &user)) ||
        !ft64(born) || ft64(ended) ||
        !CALL(O_IMAGE, sizeof(image), 0, QueryFullProcessImageNameW(writer->process, 0, image, &chars)) ||
        chars >= PATH_CAP || _wcsicmp(image, RAW_TEST_EXE) ||
        !CALL(O_JOB_MEMBER, 4, 0, IsProcessInJob(writer->process, C.guardian, &member)) ||
        !member) {
        fail("TEST_WRITER_ORIGINAL_BIRTH", C.last_error);
        goto finish;
    }
    writer->created = ft64(born);
    writer->member_before_resume = TRUE;
    if (index == 0 && !g2_keeper_bind_suspended_root(&keeper, writer->process, writer->pid))
        goto finish;
    if (!verify_original_child_primary(writer->process)) {
        fail("TEST_BORN_RESTRICTIONS_CHANGED", C.last_error);
        goto finish;
    }
    if (!close_held(writer->ready))
        goto finish;
    writer->ready = NULL;
    if (!first_failure_control) {
        if (!close_held(lanes[2 * index].writer) || !close_held(lanes[2 * index + 1].writer))
            goto finish;
        lanes[2 * index].writer = lanes[2 * index + 1].writer = NULL;
    }
    if ((DWORD)CALL(O_RESUME, 0, 0, ResumeThread(process.hThread)) != 1 ||
        !close_held(process.hThread)) {
        fail("TEST_WRITER_RESUME", C.last_error);
        goto finish;
    }
    wait_for[0] = event;
    wait_for[1] = writer->process;
    wait = (DWORD)CALL(O_WAIT, 0, 0, WaitForMultipleObjects(2, wait_for, FALSE, 2500));
    if (wait != WAIT_OBJECT_0 ||
        (DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(writer->process, 0)) != WAIT_TIMEOUT) {
        if (wait == WAIT_OBJECT_0 + 1)
            CALL(O_EXIT, 4, 0, GetExitCodeProcess(writer->process, &writer_ready_errors[index]));
        fail("TEST_WRITER_READY", wait);
        goto finish;
    }
    writer->ready_verified = TRUE;
    ready_count++;
    ok = close_held(event);

finish:
    if (!ok)
        C.tail = TRUE;
    if (!CALL(O_ATTRIBUTE_DELETE, 0, 0, (DeleteProcThreadAttributeList(attributes), 1)))
        ok = FALSE;
    return ok;
}

static BOOL child_append(HANDLE output, DWORD lane)
{
    BYTE body[RAW_CAP];
    BYTE extra = 0x21;
    DWORD done = 0;
    DWORD size = test_length(lane);
    memset(body, (int)('A' + lane), sizeof(body));
    if (size && (!CALL_IO(O_WRITE, 0, size, WriteFile(output, body, size, &done, NULL), done) ||
                 done != size))
        return FALSE;
    if (size < test_cap(lane))
        return TRUE;
    done = 0;
    return !CALL_IO(O_WRITE, 0, 1, WriteFile(output, &extra, 1, &done, NULL), done) &&
           C.last_error == ERROR_LOCK_VIOLATION && done == 0;
}

static int run_writer(int argc, wchar_t **argv)
{
    HANDLE inputs[3];
    uint64_t lane = 0, number;
    DWORD count, granted;

    if (argc != 6)
        return 2;
    if (wcscmp(argv[2], L"0") != 0 && !root_decimal(argv[2], &lane))
        return 2;
    if (lane >= ROLE_COUNT || !init_meter(2 * (RAW_CAP + 1)))
        return 2;
    for (count = 0; count < _countof(inputs); ++count) {
        if (!root_decimal(argv[3 + count], &number))
            return 2;
        inputs[count] = (HANDLE)(UINT_PTR)number;
        if (!root_query_handle(inputs[count],
              count < 2 ? RAW_APPEND_ACCESS : EVENT_MODIFY_STATE, &granted))
            return 2;
    }
    if (!check_path_isolation((DWORD)lane, inputs)) {
        if (!strcmp(C.issue, "TEST_RESTRICTED_PATH_GRANTED"))
            return (int)(0x52000000UL | C.issue_error);
        return (int)(0x53000000UL | C.issue_error);
    }
    if (!child_append(inputs[0], 2 * (DWORD)lane) || !child_append(inputs[1], 2 * (DWORD)lane + 1) ||
        !CALL(TEST_SIGNAL, 0, 0, SetEvent(inputs[2])))
        return 2;
    /* Ready means both append handles are still held by this Job member. */
    Sleep(INFINITE);
    return 2;
}

static BOOL stop_and_observe(void)
{
    DWORD i;
    FILETIME born = {0}, gone = {0}, kernel = {0}, user = {0};
    C.tail = TRUE;
    if (created_count) {
        if (C.stop_issued)
            return FALSE;
        C.stop_issued = TRUE;
        stop_return = CALL(O_JOB_STOP, 0, 0, TerminateJobObject(C.guardian, TEST_STOP_EXIT)) != 0;
        if (!stop_return)
            return fail("TEST_JOB_STOP_UNKNOWN", C.last_error);
    }
    for (i = 0; i < created_count; ++i) {
        TestWriter *writer = &writers[i];
        if ((DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(writer->process, 3500)) != WAIT_OBJECT_0 ||
            !CALL(O_EXIT, 4, 0, GetExitCodeProcess(writer->process, &writer->exit)) ||
            !CALL(O_TIMES, 32, 0, GetProcessTimes(writer->process, &born, &gone, &kernel, &user)) ||
            !ft64(gone) || (writer->created && writer->created != ft64(born)))
            return fail("TEST_WRITER_TERMINAL_UNKNOWN", C.last_error);
        writer->exited = ft64(gone);
    }
    if (!guardian_account() || C.guardian_active != 0 || !job_list(&post_ids) || post_ids.seen)
        return fail("TEST_JOB_TERMINAL_ACCOUNTING_OR_LIST", C.last_error);
    total_after = C.guardian_total;
    all_terminal = TRUE;
    return TRUE;
}

static BOOL probe_lock(Sink *sink, DWORD length, BOOL expect_conflict)
{
    HANDLE probe;
    Identity identity;
    OVERLAPPED position = {0};
    BOOL locked, accepted;
    DWORD error;
    position.Offset = sink->cap;
    probe = open_file(sink->path, GENERIC_READ | READ_CONTROL, FILE_SHARE_READ | FILE_SHARE_WRITE,
                      OPEN_EXISTING, FALSE, FALSE, NULL);
    if (!probe || !file_identity(probe, sink->path, &identity, FALSE) ||
        memcmp(sink->initial.id, identity.id, sizeof(identity.id)) || identity.bytes != length)
        return fail("TEST_RAW_PROBE_SAME_CAP_OBJECT", C.last_error);
    locked = CALL(O_LOCK, 0, 0, LockFileEx(probe, LOCKFILE_EXCLUSIVE_LOCK | LOCKFILE_FAIL_IMMEDIATELY,
                                         0, 1, 0, &position)) != 0;
    error = C.last_error;
    accepted = expect_conflict ? !locked && error == ERROR_LOCK_VIOLATION : locked;
    if (locked && !CALL(O_UNLOCK, 0, 0, UnlockFileEx(probe, 0, 1, 0, &position)))
        accepted = FALSE;
    if (!close_held(probe) || !accepted)
        return fail(expect_conflict ? "TEST_CAP_LOCK_LOST" : "TEST_CAP_LOCK_NOT_RELEASED", error);
    return TRUE;
}

static BOOL round_trip_grants(void)
{
    wchar_t command[512] = L"ROOT22", *ctx = NULL, *word;
    wchar_t *argv[14];
    G2RawGrant parsed[4] = {0};
    size_t index;
    int argc = 0;

    if (!g2_keeper_append_root_grants(&keeper, command, _countof(command)))
        return FALSE;
    vector_width = wcslen(command);
    for (word = wcstok_s(command, L" ", &ctx); word && argc < (int)_countof(argv);
         word = wcstok_s(NULL, L" ", &ctx))
        argv[argc++] = word;
    if (word || !g2_parse_raw_grants(argc, argv, 1, parsed, _countof(parsed)))
        return FALSE;
    for (index = 0; index < _countof(parsed); ++index)
        if (parsed[index].writer != keeper.to_root[index].writer ||
            parsed[index].metadata != keeper.to_root[index].metadata ||
            strcmp(parsed[index].identity, keeper.to_root[index].identity))
            return FALSE;
    return TRUE;
}

static BOOL exercise(void)
{
    DWORD i, member;
    BOOL ok = TRUE;
    if (!prepare_restricted_writer() || !birth_job())
        return FALSE;
    fixture_image.handle = open_file(RAW_TEST_EXE, GENERIC_READ | READ_CONTROL, FILE_SHARE_READ,
                                     OPEN_EXISTING, FALSE, FALSE, NULL);
    if (!fixture_image.handle || !file_identity(fixture_image.handle, RAW_TEST_EXE, &fixture_image.identity, FALSE))
        return fail("TEST_FIXTURE_IMAGE_PIN", C.last_error);
    for (i = 0; i < LANE_COUNT; ++i)
        if (!create_test_lane(i))
            return FALSE;
    if (!g2_keeper_bind_lanes(&keeper, lanes, attempt_key, C.guardian) || !round_trip_grants())
        return FALSE;
    vector_round_trip = TRUE;
    for (i = 0; i < ROLE_COUNT; ++i) {
        if (!writer_ready(i)) {
            ok = FALSE;
            break;
        }
    }
    if (ok && (first_failure_control || g2_entry_release_raw_launch_once(&terminal_custody)) &&
        !g2_keeper_finish(&keeper) && !keeper.finish_issued &&
        guardian_account() && job_list(&pre_ids)) {
        live_seal_refused = TRUE;
        active_before = C.guardian_active;
        total_before = C.guardian_total;
        observe_job_images();
    } else {
        ok = FALSE;
    }
    if (!stop_and_observe() || !ok || ready_count != ROLE_COUNT)
        return FALSE;
    accounting_matches = active_before == ROLE_COUNT && pre_ids.seen == ROLE_COUNT &&
                         total_before == ROLE_COUNT && total_after == ROLE_COUNT;
    for (i = 0; i < ROLE_COUNT; ++i) {
        for (member = 0; member < pre_ids.seen && pre_ids.pid[member] != writers[i].pid; ++member)
            ;
        if (member == pre_ids.seen)
            accounting_matches = FALSE;
    }
    for (i = 0; i < ROLE_COUNT; ++i)
        if (writers[i].exit != TEST_STOP_EXIT)
            return fail("TEST_WRITER_STOP_EXIT", writers[i].exit);
    for (i = 0; i < LANE_COUNT; ++i) {
        DWORD length = test_length(i);
        if (!probe_lock(&lanes[i], length, TRUE))
            return FALSE;
        lock_conflicts_after_stop++;
    }

    /* This receiver phase owns only metadata rights and reads no file body. */
    for (i = 0; i < LANE_COUNT; ++i) {
        uint64_t before = C.source_read_requests;
        HANDLE metadata = snapshot_handles[i];
        if (!metadata || !g2_observe_locked_raw(metadata, lanes[i].path, &lanes[i].initial,
                    lanes[i].cap, all_terminal, attempt_key, &snapshots[i]) ||
            !close_held(metadata))
            return FALSE;
        snapshot_handles[i] = NULL;
        snapshot_read_bytes += C.source_read_requests - before;
        recorded_snapshots++;
        if (g2_raw_snapshot_matches(&snapshots[i], &lanes[i], attempt_key))
            return fail("TEST_UNSEALED_LANE_JOIN", 0);
        rejected_joins++;
    }
    if (snapshot_read_bytes)
        return fail("TEST_RECEIVER_BODY_READ", 0);

    /* Keeper alone seals the original entries and issues the real EOF reads. */
    launch_copies_closed_at_terminal = keeper.grants_closed;
    terminal_custody.terminal = all_terminal;
    if (!g2_entry_finish_terminal_custody(&terminal_custody, &fixture_image, &fixture_image) ||
        !g2_keeper_join_inner(&keeper, snapshots + 2))
        return fail("TEST_KEEPER_TERMINAL_JOIN", C.last_error);
    combined_inner_join = TRUE;
    for (i = 0; i < LANE_COUNT; ++i) {
        BYTE body[RAW_CAP];
        char expected[65];
        DWORD length = test_length(i);
        G2ExternalRawSnapshot wrong;
        memset(body, (int)('A' + i), sizeof(body));
        hash_memory(body, length, expected);
        if (strcmp(lanes[i].sha, expected) ||
            !g2_raw_snapshot_matches(&snapshots[i], &lanes[i], attempt_key))
            return fail("TEST_RAW_FINAL_JOIN_OR_RELEASE", C.last_error);
        joined_snapshots++;
        if (g2_raw_snapshot_matches(&snapshots[i], &lanes[i], other_attempt))
            return fail("TEST_WRONG_ATTEMPT_JOIN", 0);
        rejected_joins++;
        wrong = snapshots[i];
        wrong.file.id[0] ^= 1;
        if (g2_raw_snapshot_matches(&wrong, &lanes[i], attempt_key))
            return fail("TEST_WRONG_PHYSICAL_OBJECT_JOIN", 0);
        rejected_joins++;
        wrong = snapshots[i];
        wrong.file.bytes++;
        if (g2_raw_snapshot_matches(&wrong, &lanes[i], attempt_key))
            return fail("TEST_WRONG_BODY_LENGTH_JOIN", 0);
        rejected_joins++;
        wrong = snapshots[i];
        wrong.writer_terminal = FALSE;
        if (g2_raw_snapshot_matches(&wrong, &lanes[i], attempt_key))
            return fail("TEST_UNKNOWN_WRITER_TERMINAL_JOIN", 0);
        rejected_joins++;
    }
    raw_finalization_pass = TRUE;
    if (!accounting_matches)
        return fail("TEST_JOB_BIRTH_VECTOR_HAS_EXTRA_MEMBERS", 0);
    return TRUE;
}

int wmain(int argc, wchar_t **argv)
{
    DWORD i;
    BOOL ok, closed;
    if (argc == 6 && !wcscmp(argv[1], L"--writer-normal")) {
        case_path = RAW_BUILD L"\\normal";
        return run_writer(argc, argv);
    }
    if (argc == 6 && !wcscmp(argv[1], L"--writer-first-failure")) {
        case_path = RAW_BUILD L"\\first_failure";
        return run_writer(argc, argv);
    }
    if (argc != 2 || !init_meter(RAW_CAP * LANE_COUNT))
        return 2;
    if (!wcscmp(argv[1], L"--normal"))
        case_path = RAW_BUILD L"\\normal";
    else if (!wcscmp(argv[1], L"--first-failure")) {
        case_path = RAW_BUILD L"\\first_failure";
        first_failure_control = TRUE;
    } else
        return 2;
    ok = exercise();
    closed = (!created_count || all_terminal) && !terminal_custody.retained ? release_all() : FALSE;
    appendf("{\"passed\":%s,\"issue\":", ok && closed ? "true" : "false");
    string_json(C.issue);
    appendf(",\"issue_error\":%lu,\"writer_count\":%lu,\"ready_count\":%lu,"
            "\"active_before\":%lu,\"active_after\":%lu,\"keeper_outside\":%s,"
            "\"stop_issued\":%s,\"stop_return\":%s,\"all_terminal\":%s,"
            "\"post_stop_lock_conflicts\":%lu,\"formal_starts\":0,"
            "\"work_calls\":%llu,\"tail_calls\":%llu,\"read_requests\":%llu,\"peak_handles\":%zu,"
            "\"live_handles\":%zu,\"writers\":[", C.issue_error, created_count, ready_count,
            active_before, C.guardian_active, keeper_outside ? "true" : "false",
            C.stop_issued ? "true" : "false", stop_return ? "true" : "false",
            all_terminal ? "true" : "false", lock_conflicts_after_stop,
            (unsigned long long)C.work_calls, (unsigned long long)C.tail_calls,
            (unsigned long long)C.source_read_requests, C.peak, C.live);
    for (i = 0; i < ROLE_COUNT; ++i)
        appendf("%s{\"pid\":%lu,\"born\":\"%llu\",\"terminal\":\"%llu\",\"exit\":%lu,\"pre_resume_job\":%s}",
                i ? "," : "", writers[i].pid, (unsigned long long)writers[i].created,
                (unsigned long long)writers[i].exited, writers[i].exit,
                writers[i].member_before_resume ? "true" : "false");
    appendf("],\"lanes\":[");
    for (i = 0; i < LANE_COUNT; ++i) {
        char id[49];
        identity_text(lanes[i].final_id.id, id);
        appendf("%s{\"id\":\"%s\",\"bytes\":%lld,\"sha256\":\"%s\",\"finalized\":%s}",
                i ? "," : "", id, (long long)lanes[i].final_id.bytes, lanes[i].sha,
                lanes[i].finalized ? "true" : "false");
    }
    appendf("],\"keeper_grant_round_trip\":%s,\"keeper_live_seal_refused\":%s,\"keeper_inner_join\":%s,"
            "\"keeper_vector_chars\":%zu,\"keeper_original_pid\":%lu,\"keeper_original_exited\":\"%llu\","
            "\"recorded_snapshots\":%lu,\"joined_snapshots\":%lu,\"rejected_joins\":%lu,\"snapshot_body_read_bytes\":%llu,"
            "\"detached\":true,\"validated_tokens\":%lu,\"integrity_rid\":%lu,"
            "\"launch_access_mask\":%lu,\"restriction_bytes\":%lu,\"restriction_value\":%u,\"ready_errors\":[%lu,%lu,%lu],\"total_before\":%lu,\"total_after\":%lu,"
            "\"post_ids\":%lu,\"raw_finalization_pass\":%s,\"accounting_matches\":%s,\"pre_members\":[",
            vector_round_trip ? "true" : "false", live_seal_refused ? "true" : "false",
            combined_inner_join ? "true" : "false", vector_width, keeper.root_pid,
            (unsigned long long)keeper.root_exited,
            recorded_snapshots, joined_snapshots, rejected_joins, (unsigned long long)snapshot_read_bytes,
            validated_tokens, token_integrity, launch_access_mask, restriction_bytes, (unsigned)restriction_value[0],
            writer_ready_errors[0], writer_ready_errors[1], writer_ready_errors[2],
            total_before, total_after, post_ids.seen,
            raw_finalization_pass ? "true" : "false", accounting_matches ? "true" : "false");
    for (i = 0; i < pre_ids.seen && i < _countof(pre_ids.pid); ++i) {
        appendf("%s{\"pid\":%lu,\"image_error\":%lu,\"image\":", i ? "," : "",
                (DWORD)pre_ids.pid[i], pre_error[i]);
        wide_json(pre_image[i]);
        appendf("}");
    }
    appendf("],\"custody_scenario\":\"%s\",\"launch_copies_closed_at_terminal\":%s,"
            "\"tail_release_attempted\":%s,\"retained\":%s,\"all_six_eof\":%s,"
            "\"native_work\":%llu,\"native_tail\":%llu,\"clock_reads\":%llu,"
            "\"metadata_request_bytes\":%llu,\"written_bytes_local\":%llu}\n",
            first_failure_control ? "FIRST_FAILURE_BEFORE_LAUNCH_COPY_RELEASE" : "NORMAL_CUSTODY",
            launch_copies_closed_at_terminal ? "true" : "false",
            terminal_custody.raw_launch_release_attempted ? "true" : "false",
            terminal_custody.retained ? "true" : "false",
            lanes[0].eof && lanes[1].eof && lanes[2].eof && lanes[3].eof && lanes[4].eof && lanes[5].eof ? "true" : "false",
            (unsigned long long)C.native_work, (unsigned long long)C.native_tail,
            (unsigned long long)(C.clocks+C.freq_calls),
            (unsigned long long)(C.read_requests-C.source_read_requests),
            (unsigned long long)C.returned_writes);
    fputs(C.report, stdout);
    fflush(stdout);
    if ((created_count && !all_terminal) || terminal_custody.retained)
        Sleep(INFINITE);
    return ok && closed && !C.report_overflow ? 0 : 2;
}
