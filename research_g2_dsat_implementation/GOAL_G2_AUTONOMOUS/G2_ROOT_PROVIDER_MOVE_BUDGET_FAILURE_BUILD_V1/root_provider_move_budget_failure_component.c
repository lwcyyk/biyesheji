#define wmain embedded_supervisor_main
#include "g2_native_supervisor_v29.c"
#undef wmain
#pragma warning(push)
#pragma warning(disable:4505)
#include "g2_formal_provider_root_v3.h"
#pragma warning(pop)
#include "g2_native_root_birth_v3.h"

#define FIXTURE_BUILD RESEARCH_PATH L"\\G2_ROOT_PROVIDER_MOVE_BUDGET_FAILURE_BUILD_V1"
#define FIXTURE_IMAGE FIXTURE_BUILD L"\\g2_root_birth_provider_vector.exe"
#define FIXTURE_MANIFEST FIXTURE_BUILD L"\\fixture-manifest.json"
#define F_STD ((Op)(O_LAST + 62))
#define F_SOURCE_LIMIT 1048576U

static const char fixture_sha[] = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa";
static const BYTE stdin_sample[] = "fixture";
static G2RootBirth birth;
static G2NativeRawKeeper keeper;
static Sink lanes[G2_KEEPER_LANES];

static BOOL fixture_meter(void)
{
    if (!g2_chain_open_meter(F_SOURCE_LIMIT, 80))
        return FALSE;
    C.tail_read_cap = F_SOURCE_LIMIT;
    C.tail_cap = 250;
    C.native_tail_cap = 1800;
    C.write_cap = 4096;
    return TRUE;
}

static BOOL fixture_path(wchar_t *path, DWORD index)
{
    wchar_t leaf[32];
    return swprintf_s(leaf, _countof(leaf), L"lane-%lu.raw", index) > 0 && join(path, FIXTURE_BUILD, leaf);
}

static BOOL fixture_lanes(void)
{
    DWORD index;
    for (index = 0; index < G2_KEEPER_LANES; ++index) {
        Sink *sink = &lanes[index];
        Identity writer = {0};
        if (!fixture_path(sink->path, index))
            return FALSE;
        sink->cap = 64;
        sink->lock.Offset = sink->cap;
        sink->guard = open_file(sink->path, GENERIC_READ | GENERIC_WRITE | READ_CONTROL,
            FILE_SHARE_READ | FILE_SHARE_WRITE, CREATE_NEW, FALSE, FALSE, NULL);
        if (!sink->guard || !file_identity(sink->guard, sink->path, &sink->initial, FALSE) ||
            sink->initial.bytes || sink->initial.links != 1 ||
            !CALL(O_LOCK, 0, 0, LockFileEx(sink->guard, LOCKFILE_EXCLUSIVE_LOCK | LOCKFILE_FAIL_IMMEDIATELY,
                  0, 1, 0, &sink->lock)))
            return fail("FIXTURE_LANE_GUARD", C.last_error);
        sink->locked = TRUE;
        sink->writer = open_file(sink->path, G2_APPEND_ONLY_MASK, FILE_SHARE_READ | FILE_SHARE_WRITE,
                                 OPEN_EXISTING, FALSE, TRUE, NULL);
        if (!sink->writer || !file_identity(sink->writer, sink->path, &writer, FALSE) ||
            memcmp(&writer, &sink->initial, sizeof(writer)))
            return fail("FIXTURE_LANE_WRITER", C.last_error);
        C.raw_reservation += sink->cap;
    }
    return TRUE;
}

static BOOL fixture_append(HANDLE writer, DWORD index)
{
    BYTE sample[] = "{\"z\":0}";
    sample[5] = (BYTE)('0' + index);
    return write_bytes(writer, sample, sizeof(sample) - 1);
}

static BOOL fixture_child(int argc, wchar_t **argv)
{
    G2RawGrant raw[4] = {0};
    G2RootSourceGrant source = {0};
    Pin observed = {0};
    Identity identity = {0};
    HANDLE input, own;
    BYTE sample[sizeof(stdin_sample) - 1];
    DWORD granted = 0, read = 0, index;
    BOOL member = FALSE;
    char id[49];
    FILETIME created = {0}, exited = {0}, kernel = {0}, user = {0};

    if (!fixture_meter() || argc != 49 || wcscmp(argv[2], FIXTURE_MANIFEST) ||
        wcscmp(argv[3], L"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa") ||
        !root_arguments(12, argv) || !g2_parse_raw_grants(25, argv, 12, raw, _countof(raw)) ||
        !g2_parse_root_source_grant(28, argv, 25, &source) ||
        !root_query_handle(RB.parent, PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE, &granted) ||
        !root_query_handle(RB.job, JOB_OBJECT_QUERY | SYNCHRONIZE, &granted) ||
        (DWORD)CALL(O_PID, sizeof(DWORD), 0, GetProcessId(RB.parent)) != RB.expected_pid ||
        !CALL(O_TIMES, 32, 0, GetProcessTimes(RB.parent, &created, &exited, &kernel, &user)) ||
        ft64(created) != RB.expected_created || ft64(exited) ||
        !CALL(O_JOB_MEMBER, sizeof(member), 0, IsProcessInJob((HANDLE)(LONG_PTR)-1, RB.job, &member)) || !member)
        return fail("FIXTURE_CHILD_PARENT_AND_JOB", C.last_error);

    own = open_file(FIXTURE_IMAGE, FILE_READ_ATTRIBUTES, FILE_SHARE_READ, OPEN_EXISTING, FALSE, FALSE, NULL);
    if (!own || !file_identity(own, FIXTURE_IMAGE, &identity, FALSE) || !close_held(own))
        return FALSE;
    identity_text(identity.id, id);
    if (!g2_accept_root_source_grant(&source, FIXTURE_IMAGE, (uint64_t)identity.bytes,
                                     id, fixture_sha, &observed))
        return FALSE;

    if (wcscmp(argv[28], L"--formal-providers")) return fail("FIXTURE_PROVIDER_FLAG", 0);
    for (index = 0; index < 2 * G2_FORMAL_PROVIDER_COUNT; ++index) {
        uint64_t value;
        HANDLE incoming;
        if (!root_decimal(argv[29 + index], &value)) return fail("FIXTURE_PROVIDER_VALUE", 0);
        incoming = (HANDLE)(UINT_PTR)value;
        if (!root_query_handle(incoming, index % 2 ? SECTION_MAP_READ : G2_SOURCE_OBSERVER_ACCESS, &granted)) return FALSE;
        hold(incoming, "fixture_child_provider");
        if (index % 2) {
            HMODULE image = (HMODULE)(ULONG_PTR)CALL(G2_OP_MODULE_HOLD, 0, 0, GetModuleHandleW(NULL));
            LONG status = 0;
            if (!image || !g2_map_same_backing(image, incoming, &status) || status != 0)
                return fail("FIXTURE_PROVIDER_BACKING", (DWORD)status);
        } else if (!file_identity(incoming, FIXTURE_IMAGE, &identity, FALSE) ||
                   memcmp(identity.id, observed.identity.id, sizeof(identity.id)))
            return fail("FIXTURE_PROVIDER_METADATA", 0);
    }

    input = hold((HANDLE)(UINT_PTR)CALL(F_STD, 0, 0, GetStdHandle(STD_INPUT_HANDLE)), "fixture_input");
    if (!input || !read_exact(input, sample, sizeof(sample)) || memcmp(sample, stdin_sample, sizeof(sample)) ||
        CALL_IO(O_READ, 1, 0, ReadFile(input, sample, 1, &read, NULL), read) ||
        C.last_error != ERROR_BROKEN_PIPE || read || !close_held(input))
        return fail("FIXTURE_UNLISTED_PIPE_WRITER_OR_STDIN", C.last_error);

    for (index = 0; index < G2_KEEPER_LANES; ++index) {
        wchar_t path[PATH_CAP];
        HANDLE writer;
        if (!fixture_path(path, index))
            return FALSE;
        if (index < 2) {
            writer = hold((HANDLE)(UINT_PTR)CALL(F_STD, 0, 0,
                         GetStdHandle(index == 0 ? STD_OUTPUT_HANDLE : STD_ERROR_HANDLE)), "fixture_raw_std");
            if (!writer || !root_query_handle(writer, G2_APPEND_ONLY_MASK, &granted) ||
                !file_identity(writer, path, &identity, FALSE) || identity.bytes || identity.links != 1)
                return FALSE;
        } else {
            Sink sink = {0};
            if (!g2_attach_raw_grant(&raw[index - 2], &sink, path, 64))
                return FALSE;
            writer = sink.writer;
        }
        if (!fixture_append(writer, index))
            return FALSE;
    }
    return release_all();
}

static BOOL fixture_open_parent(Pin *pin, G2RootSourceGrant *source)
{
    FILETIME created = {0}, exited = {0}, kernel = {0}, user = {0};
    HANDLE self = (HANDLE)(LONG_PTR)-1;
    wchar_t image[PATH_CAP];
    DWORD width = (DWORD)CALL(O_SELF_IMAGE, sizeof(image), 0, GetModuleFileNameW(NULL, image, PATH_CAP));
    if (!width || width >= PATH_CAP || _wcsicmp(image, FIXTURE_IMAGE))
        return fail("FIXTURE_IMAGE_PATH", C.last_error);
    C.self.pid = (DWORD)CALL(O_PID, 4, 0, GetProcessId(self));
    if (!C.self.pid || !CALL(O_TIMES, 32, 0, GetProcessTimes(self, &created, &exited, &kernel, &user)))
        return FALSE;
    C.self.created = ft64(created);
    wcscpy_s(pin->path, PATH_CAP, FIXTURE_IMAGE);
    pin->handle = open_file(pin->path, GENERIC_READ | READ_CONTROL, FILE_SHARE_READ, OPEN_EXISTING, FALSE, FALSE, NULL);
    return pin->handle && file_identity(pin->handle, pin->path, &pin->identity, FALSE) &&
           hash_handle(pin->handle, &pin->identity, pin->sha, NULL, 0) && g2_issue_root_source_grant(pin, source);
}

static BOOL fixture_digests(void)
{
    DWORD index;
    for (index = 0; index < G2_KEEPER_LANES; ++index) {
        BYTE sample[] = "{\"z\":0}";
        char expected[65];
        sample[5] = (BYTE)('0' + index);
        hash_memory(sample, sizeof(sample) - 1, expected);
        if (!lanes[index].eof || lanes[index].final_id.bytes != sizeof(sample) - 1 ||
            strcmp(lanes[index].sha, expected))
            return fail("FIXTURE_RAW_EXPECTED_CONTENT", 0);
    }
    return TRUE;
}

static int fixture_parent(void)
{
    JOBOBJECT_EXTENDED_LIMIT_INFORMATION limits = {0};
    SECURITY_ATTRIBUTES inheritable = {sizeof(inheritable), NULL, TRUE};
    HANDLE job = NULL, input = NULL, input_writer = NULL;
    Pin pin = {0};
    G2RootSourceGrant source = {0};
    BOOL alias_rejected = FALSE, provider_alias_rejected = FALSE, early_resume_rejected = FALSE,
         provider_close_gate_rejected = FALSE, terminal = FALSE, ok = FALSE, released = FALSE;
    DWORD done = 0;
    size_t provider_index;
    uint64_t work_at_launch = 0, read_at_launch = 0;

    if (!fixture_meter() || !fixture_open_parent(&pin, &source))
        goto finish;
    for (provider_index = 0; provider_index < 2 * G2_FORMAL_PROVIDER_COUNT; ++provider_index) {
        HANDLE grant = provider_index % 2 ? g2_source_map_grant(pin.handle) : g2_source_observer_duplicate(pin.handle, FALSE);
        if (!grant || !CALL(O_INHERIT, 0, 0, SetHandleInformation(grant, HANDLE_FLAG_INHERIT, 0))) goto finish;
        g2_root_providers.handles[provider_index] = grant;
    }
    job = hold((HANDLE)(UINT_PTR)CALL(O_JOB_CREATE, 0, 0, CreateJobObjectW(NULL, NULL)), "fixture_Y");
    limits.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_ACTIVE_PROCESS | JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;
    limits.BasicLimitInformation.ActiveProcessLimit = 6;
    if (!job || !CALL(O_JOB_SET, 0, 0, SetInformationJobObject(job, JobObjectExtendedLimitInformation,
              &limits, sizeof(limits))) || !fixture_lanes() || !g2_keeper_bind_lanes(&keeper, lanes, fixture_sha, job) ||
        !CALL(O_PIPE, 0, 0, CreatePipe(&input, &input_writer, &inheritable, 4096)))
        goto finish;
    hold(input, "fixture_input_reader");
    hold(input_writer, "fixture_unlisted_inheritable_writer");
    if (!CALL_IO(O_WRITE, 0, sizeof(stdin_sample) - 1,
            WriteFile(input_writer, stdin_sample, sizeof(stdin_sample) - 1, &done, NULL), done) ||
        done != sizeof(stdin_sample) - 1 ||
        !g2_prepare_root_birth(&birth, &keeper, &source, &g2_root_providers, input, FIXTURE_IMAGE, FIXTURE_MANIFEST, &limits))
        goto finish;
    {
        G2RootBirth alias = birth;
        alias.inherited[14] = alias.inherited[13];
        alias_rejected = !g2_root_birth_vector(&alias) && !birth.create_issued &&
                         strcmp(C.issue, "ROOT_BIRTH_INHERITANCE_ALIAS") == 0;
        if (!alias_rejected)
            goto finish;
        C.issue[0] = 0;
    }
    {
        G2RootBirth alias = birth;
        alias.inherited[34] = alias.inherited[15];
        provider_alias_rejected = !g2_root_birth_vector(&alias) && !birth.create_issued &&
                                  strcmp(C.issue, "ROOT_BIRTH_INHERITANCE_ALIAS") == 0;
        if (!provider_alias_rejected) goto finish;
        C.issue[0] = 0;
    }
    work_at_launch = C.work_calls;
    read_at_launch = C.source_read_requests;
    if (!g2_create_suspended_root(&birth, FIXTURE_BUILD) ||
        !g2_verify_suspended_root(&birth, &keeper, FALSE, SECURITY_MANDATORY_MEDIUM_RID, 204800, 1048576))
        goto finish;
    early_resume_rejected = !g2_resume_verified_root(&birth, &keeper) && !birth.resume_issued &&
                            strcmp(C.issue, "ROOT_BIRTH_RESUME_SCOPE") == 0;
    if (!early_resume_rejected)
        goto finish;
    C.issue[0] = 0;
    if (!g2_close_root_birth_preparation(&birth) || !g2_keeper_close_launch_grants(&keeper) ||
        !close_held(input) || !close_held(input_writer) || !close_held(source.metadata) ||
        !close_held(source.mapping)) goto finish;
    provider_close_gate_rejected = !g2_resume_verified_root(&birth, &keeper) && !birth.resume_issued &&
                                   strcmp(C.issue, "ROOT_BIRTH_LAUNCH_COPY_STILL_OWNED") == 0;
    if (!provider_close_gate_rejected) goto finish;
    C.issue[0] = 0;
    for (provider_index = 15; provider_index < _countof(birth.inherited); ++provider_index)
        if (!close_held(birth.inherited[provider_index])) goto finish;
    if (!g2_resume_verified_root(&birth, &keeper)) goto finish;
    C.tail = TRUE;
    if (CALL(O_WAIT, 0, 0, WaitForSingleObject(birth.process, 5000)) != WAIT_OBJECT_0)
        goto finish;
    terminal = g2_keeper_terminal_domain(&keeper);
    ok = terminal && keeper.root_exit == 0 && g2_keeper_finish(&keeper) && fixture_digests() &&
         same_file_end(pin.handle, &pin.identity);

finish:
    C.tail = TRUE;
    if (birth.create_returned && birth.process && !terminal) {
        if (!CALL(O_JOB_STOP, 0, 0, TerminateJobObject(job, 1128476724)) ||
            CALL(O_WAIT, 0, 0, WaitForSingleObject(birth.process, 5000)) != WAIT_OBJECT_0)
            C.uncertain = TRUE;
        else if (keeper.root_bound)
            terminal = g2_keeper_terminal_domain(&keeper);
    }
    if (!birth.create_issued || terminal) {
        if (birth.attributes_live && !g2_close_root_birth_preparation(&birth))
            ok = FALSE;
        released = release_all();
    }
    printf("{\"state\":\"%s\",\"issue\":\"%s\",\"error\":%lu,\"whitelist\":%u,"
           "\"alias_rejected\":%s,\"provider_alias_rejected\":%s,\"provider_close_gate_rejected\":%s,\"preclose_resume_rejected\":%s,\"create_issued\":%s,"
           "\"create_known\":%s,\"create_returned\":%s,\"create_error\":%lu,\"birth_verified\":%s,"
           "\"resumed\":%s,\"pid\":%lu,\"tid\":%lu,\"created\":\"%llu\",\"exited\":\"%llu\",\"exit\":%lu,"
           "\"token_type\":%lu,\"token_elevation\":%lu,\"integrity\":%lu,\"ws_min\":%llu,\"ws_max\":%llu,\"ws_flags\":%lu,"
           "\"exact_job_terminal\":%s,\"all_sealed\":%s,\"unlisted_pipe_writer_excluded\":%s,"
           "\"originals_released\":%s,\"known_handles\":%zu,\"peak_handles\":%zu,"
           "\"work_calls\":%llu,\"tail_calls\":%llu,\"work_at_create\":%llu,\"source_at_create\":%llu,"
           "\"source_total\":%llu,\"issuer_body_bytes\":%llu,\"formal_starts\":0}\n",
           ok && released ? "PASS" : "INCOMPLETE", C.issue, C.issue_error, (unsigned)G2_ROOT_BIRTH_HANDLES,
           alias_rejected ? "true" : "false", provider_alias_rejected ? "true" : "false",
           provider_close_gate_rejected ? "true" : "false", early_resume_rejected ? "true" : "false",
           birth.create_issued ? "true" : "false", birth.create_result_known ? "true" : "false",
           birth.create_returned ? "true" : "false", birth.create_error, birth.verified ? "true" : "false",
           birth.resume_verified ? "true" : "false", birth.raw_slots.dwProcessId, birth.raw_slots.dwThreadId,
           (unsigned long long)keeper.root_created, (unsigned long long)keeper.root_exited, keeper.root_exit,
           birth.token_type, birth.token_elevation, birth.integrity, (unsigned long long)birth.working_set.minimum,
           (unsigned long long)birth.working_set.maximum, birth.working_set.flags,
           terminal ? "true" : "false", keeper.all_sealed ? "true" : "false",
           terminal && keeper.root_exit == 0 ? "true" : "false", released ? "true" : "false", C.live, C.peak,
           (unsigned long long)C.work_calls, (unsigned long long)C.tail_calls,
           (unsigned long long)work_at_launch, (unsigned long long)read_at_launch,
           (unsigned long long)C.source_read_requests, (unsigned long long)pin.identity.bytes);
    return ok && released ? 0 : 2;
}


static BOOL fixture_still_held(HANDLE value)
{
    size_t i;
    for (i = 0; i < C.held_count; ++i)
        if (!C.held[i].closed && C.held[i].value == value) return TRUE;
    return FALSE;
}
static int fixture_move_failure(void)
{
    Pin pin = {0};
    G2RootSourceGrant source = {0};
    HANDLE out[2 * G2_FORMAL_PROVIDER_COUNT] = {0}, original = NULL;
    size_t i, moved = 0;
    BOOL rejected = FALSE, both_tracked = FALSE, guard_ok = FALSE, release_report = TRUE, uncertain = FALSE;
    if (!fixture_meter() || !fixture_open_parent(&pin, &source)) goto finish;
    for (i = 0; i < 2 * G2_FORMAL_PROVIDER_COUNT; ++i) {
        HANDLE grant = i % 2 ? g2_source_map_grant(pin.handle) : g2_source_observer_duplicate(pin.handle, FALSE);
        if (!grant || !CALL(O_INHERIT, 0, 0, SetHandleInformation(grant, HANDLE_FLAG_INHERIT, 0))) goto finish;
        g2_root_providers.handles[i] = grant;
    }
    original = g2_root_providers.handles[10];
    /* Ten complete moves consume 30 selected calls; permit the 11th duplicate only. */
    C.work_cap = (DWORD)(C.work_calls + 31);
    rejected = !g2_root_birth_move_providers(&g2_root_providers, out) &&
               !strcmp(C.issue, "ADMISSION_RESOURCE_LIMIT") && C.uncertain;
    for (i = 0; i < 10; ++i) if (!g2_root_providers.handles[i] && out[i]) ++moved;
    both_tracked = original && out[10] && g2_root_providers.handles[10] == original &&
                   fixture_still_held(original) && fixture_still_held(out[10]);
finish:
    uncertain = C.uncertain;
    C.tail = TRUE;
    if (pin.handle) guard_ok = same_file_end(pin.handle, &pin.identity);
    release_report = release_all();
    printf("{\"state\":\"%s\",\"issue\":\"%s\",\"moved_before_rejection\":%zu,"
           "\"both_tracked\":%s,\"guard_ok\":%s,\"uncertain\":%s,\"release_all_returned\":%s,"
           "\"known_handles\":%zu,\"peak_handles\":%zu,\"work_calls\":%llu,\"tail_calls\":%llu,"
           "\"child_starts\":0,\"job_creates\":0,\"formal_starts\":0}\n",
           rejected && moved == 10 && both_tracked && guard_ok && uncertain && !release_report && C.live == 0 ? "PASS" : "INCOMPLETE",
           C.issue, moved, both_tracked?"true":"false", guard_ok?"true":"false", uncertain?"true":"false",
           release_report?"true":"false", C.live, C.peak, (unsigned long long)C.work_calls, (unsigned long long)C.tail_calls);
    return rejected && moved == 10 && both_tracked && guard_ok && uncertain && !release_report && C.live == 0 ? 0 : 2;
}

int wmain(int argc, wchar_t **argv)
{
    if (argc == 2 && !wcscmp(argv[1], L"--move-failure-fixture")) return fixture_move_failure();
    if (argc == 49 && !wcscmp(argv[1], L"--observe")) {
        BOOL ok = fixture_child(argc, argv);
        return ok ? 0 : 3;
    }
    return argc == 2 && !wcscmp(argv[1], L"--fixture") ? fixture_parent() : 2;
}
