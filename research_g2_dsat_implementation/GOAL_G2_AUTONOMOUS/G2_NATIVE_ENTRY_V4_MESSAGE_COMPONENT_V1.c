#include "g2_native_entry_authority_v4.c"

int main(void)
{
    static const char fixture_digest[] = "dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd";
    static const wchar_t fixture_path[] = RESEARCH_PATH L"\\fixture-plan.json";
    wchar_t path[PATH_CAP];
    char digest[65];
    uint64_t start, read_calls = 0, peek_calls = 0, sleeps = 0, read_returned = 0;
    size_t index;
    BOOL received, matched;

    if (!g2_chain_open_meter(SOURCE_CAP, HANDLE_CAP))
        return 3;
    start = C.last_qpc;
    received = entry_receive_dispatch_plan(path, digest);
    matched = received && !wcscmp(path, fixture_path) && !strcmp(digest, fixture_digest);
    for (index = 0; index < C.trace_count; ++index) {
        const Trace *call = &C.trace[index];
        if (call->op == O_READ) {
            ++read_calls;
            read_returned += call->transferred;
        }
        if (call->op == G2_ENTRY_PIPE_PEEK)
            ++peek_calls;
        if (call->op == O_SLEEP)
            ++sleeps;
    }
    printf("{\"received\":%s,\"fixture_matched\":%s,\"issue\":\"%s\",\"win32\":%lu,"
           "\"source_requests\":%llu,\"read_returned\":%llu,\"read_calls\":%llu,"
           "\"peek_calls\":%llu,\"sleeps\":%llu,\"work_calls\":%llu,\"native_work_calls\":%llu,"
           "\"qpc_ticks\":%llu,\"qpc_frequency\":%llu,\"formal_starts\":0}\n",
           received ? "true" : "false", matched ? "true" : "false", C.issue, C.issue_error,
           (unsigned long long)C.source_read_requests, (unsigned long long)read_returned,
           (unsigned long long)read_calls, (unsigned long long)peek_calls, (unsigned long long)sleeps,
           (unsigned long long)C.work_calls, (unsigned long long)C.native_work,
           (unsigned long long)(C.last_qpc - start), (unsigned long long)C.frequency.QuadPart);
    return received ? (matched ? 0 : 3) : 2;
}
