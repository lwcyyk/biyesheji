#define wmain v460_production_entry_inaccessible
#include "supervisor_candidate.c"
#undef wmain

#define ROOT_ID "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
#define ROOT_SHA "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
static char frozen[16384];
static char observed[G2_S_FRAME_CAP];
static DWORD query_calls, read_calls, read_requests;

typedef struct { DWORD pid; uint64_t created, exited; } Stamp;

static uint64_t fixture_ft(FILETIME time)
{
    return (uint64_t)time.dwHighDateTime << 32 | time.dwLowDateTime;
}

static BOOL stamp(HANDLE handle, Stamp *result)
{
    FILETIME born, end, kernel, user;
    ++query_calls;
    result->pid = GetProcessId(handle);
    ++query_calls;
    if (!GetProcessTimes(handle, &born, &end, &kernel, &user) || !result->pid)
        return FALSE;
    result->created = fixture_ft(born);
    result->exited = fixture_ft(end);
    return result->created != 0;
}

static BOOL root_image_matches_self(HANDLE handle)
{
    wchar_t original[1024], executable[1024];
    DWORD width = _countof(original);
    DWORD actual;
    ++query_calls;
    if (!QueryFullProcessImageNameW(handle, 0, original, &width) || width >= _countof(original))
        return FALSE;
    ++query_calls;
    actual = GetModuleFileNameW(NULL, executable, _countof(executable));
    return actual && actual < _countof(executable) && !_wcsicmp(original, executable);
}

static BOOL proof_set(char joint_sha[65], char manifest[512])
{
    int len;
    C.report_used = 0;
    appendf("{\"approved\":true,\"supervisor_provider_custody\":{\"source_read_credit_approved\":true,"
            "\"root_file_id\":\"" ROOT_ID "\",\"root_sha256\":\"" ROOT_SHA "\",\"ordered_provider_refs\":[");
    for (size_t i = 0; i < G2_FORMAL_PROVIDER_COUNT; ++i) {
        appendf("%s{\"path\":", i ? "," : "");
        wide_json(g2_formal_providers[i].path);
        appendf(",\"bytes\":%llu,\"identity\":\"%s\",\"sha256\":\"%s\"}",
                (unsigned long long)g2_formal_providers[i].bytes, g2_formal_providers[i].id,
                g2_formal_providers[i].sha256);
    }
    appendf("]}}");
    if (C.report_overflow || C.report_used >= sizeof(frozen))
        return FALSE;
    memcpy(frozen, C.report, C.report_used);
    hash_memory(frozen, C.report_used, joint_sha);
    if (!parse(&C.dj, frozen, C.report_used, C.dt))
        return FALSE;
    len = sprintf_s(manifest, 512,
        "{\"approved\":true,\"root_immutable_file_id\":\"" ROOT_ID "\","
        "\"root_entry\":{\"sha256\":\"" ROOT_SHA "\"},\"joint_proof\":{\"sha256\":\"%s\"}}", joint_sha);
    if (len <= 0)
        return FALSE;
    hash_memory(manifest, (size_t)len, C.manifest_sha);
    return parse(&C.mj, manifest, (size_t)len, C.mt);
}

static BOOL read_once(HANDLE input, void *buffer, DWORD want, DWORD *got)
{
    ++read_calls;
    read_requests += want;
    return ReadFile(input, buffer, want, got, NULL);
}

static BOOL fixture_read_exact(HANDLE input, char *out, DWORD length)
{
    DWORD bytes, done = 0;
    while (done < length) {
        if (!read_once(input, out + done, length - done, &bytes) || !bytes)
            return FALSE;
        done += bytes;
    }
    return TRUE;
}

static BOOL read_eof(HANDLE input)
{
    DWORD returned = 0;
    char extra;
    return !read_once(input, &extra, 1, &returned) && GetLastError() == ERROR_BROKEN_PIPE;
}

static int peer(void)
{
    HANDLE input = GetStdHandle(STD_INPUT_HANDLE);
    char stop;
    if (!input || input == INVALID_HANDLE_VALUE || !fixture_read_exact(input, &stop, 1) || stop != 'Q' || !read_eof(input))
        return 70;
    printf("{\"role\":\"peer\",\"released\":true,\"reads\":%lu,\"requests\":%lu}\n", read_calls, read_requests);
    return fflush(stdout) == 0 ? 0 : 71;
}

static int receiver(HANDLE source, HANDLE pipe, HANDLE observer)
{
    Stamp own, initial, end;
    DWORD length;
    char joint_sha[65], manifest[512], digest[65];
    BOOL accepted, bound, source_closed, pipe_closed, observer_closed;
    if (!stamp(GetCurrentProcess(), &own) || !stamp(source, &initial) ||
        initial.exited || !root_image_matches_self(source) || !proof_set(joint_sha, manifest))
        return 72;
    ++query_calls;
    if (WaitForSingleObject(source, 0) != WAIT_TIMEOUT)
        return 73;
    RB.expected_pid = initial.pid; RB.expected_created = initial.created;
    RB.verified = TRUE; RB.parent = source;
    C.self.pid = own.pid; C.self.created = own.created;
    g2_s_provider_bound = TRUE;
    C.work_cap = 40; C.native_work_cap = 250; C.clock_cap = 160;
    C.read_cap = C.work_read_cap = 4096; C.deadline = 1e100;
    if (!QueryPerformanceFrequency(&C.frequency) || C.frequency.QuadPart <= 0)
        return 74;
    C.epoch = now(); C.deadline = C.epoch + 2.0;
    printf("{\"stage\":\"ready\",\"pid\":%lu,\"created\":\"%llu\","
           "\"root_pid\":%lu,\"root_created\":\"%llu\",\"manifest\":\"%s\",\"joint\":\"%s\"}\n",
           own.pid, (unsigned long long)own.created, initial.pid, (unsigned long long)initial.created,
           C.manifest_sha, joint_sha);
    if (fflush(stdout))
        return 75;
    bound = supervisor_bind_receipt_sender(pipe, observer);
    if (!bound) return 79;
    accepted = supervisor_check_custody_delivery(pipe, observed, &length);
    ++query_calls;
    if (WaitForSingleObject(source, 0) != WAIT_TIMEOUT || !stamp(source, &end) ||
        initial.pid != end.pid || initial.created != end.created || end.exited)
        return 76;
    source_closed = CloseHandle(source);
    pipe_closed = CloseHandle(pipe);
    observer_closed = CloseHandle(observer);
    if (!source_closed || !pipe_closed || !observer_closed || accepted != g2_s_issuer_actual_verified)
        return 77;
    hash_memory(observed, length, digest);
    printf("{\"stage\":\"observed\",\"accepted\":%s,\"issue\":\"%s\","
           "\"same_live_root_handle\":true,\"query_handle_closed\":true,\"receipt_pipe_closed\":true,\"sender_bound\":true,\"observer_closed\":true,"
           "\"receipt_sha\":\"%s\",\"receipt_bytes\":%lu,\"identity_query_calls\":%lu,"
           "\"selected_calls\":%llu,\"meter_native_with_setup\":%llu,\"receipt_read_requests\":%llu}\n",
           accepted ? "true" : "false", C.issue, digest, length, query_calls,
           (unsigned long long)C.work_calls, (unsigned long long)C.native_work,
           (unsigned long long)C.source_read_requests);
    if (fflush(stdout))
        return 78;
    return !accepted && !strcmp(C.issue,"S_EXCLUSIVE_WRITER_CUSTODY_PENDING") ? 0 : 11;
}

#include "root_fixture.inc"

int wmain(int argc, wchar_t **argv)
{
    uint64_t input, pipe, error, observer;
    if (argc == 6 && !wcscmp(argv[1], L"--fixture-root") &&
        root_decimal(argv[2], &input) && root_decimal(argv[3], &pipe) && root_decimal(argv[4], &error) &&
        root_decimal(argv[5], &observer) && input && pipe && error && observer &&
        input != UINT64_MAX && pipe != UINT64_MAX && error != UINT64_MAX && observer != UINT64_MAX)
        return root_fixture((HANDLE)(UINT_PTR)input, (HANDLE)(UINT_PTR)pipe, (HANDLE)(UINT_PTR)error, (HANDLE)(UINT_PTR)observer);
    if (argc == 2 && !wcscmp(argv[1], L"--peer"))
        return peer();
    if (argc != 5 || wcscmp(argv[1], L"--check") || !root_decimal(argv[2], &input) ||
        !root_decimal(argv[3], &pipe) || !root_decimal(argv[4], &observer))
        return 79;
    return receiver((HANDLE)(UINT_PTR)input, (HANDLE)(UINT_PTR)pipe, (HANDLE)(UINT_PTR)observer);
}
