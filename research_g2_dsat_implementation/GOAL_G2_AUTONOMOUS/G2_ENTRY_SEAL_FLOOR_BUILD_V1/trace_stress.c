#include "entry_seal_floor_v23.c"

static BOOL allocation_case(uint64_t bytes)
{
    char json[1024];
    Json plan, certificate;
    int size = snprintf(json, sizeof(json), "{\"entry_limits\":{\"work_calls\":600,\"tail_calls\":400,"
        "\"work_native_calls\":4700,\"tail_native_calls\":2600,\"work_read_bytes\":400000,"
        "\"tail_read_bytes\":400000,\"own_write_bytes\":%llu,\"clock_reads\":8192,"
        "\"handles\":64,\"named_bytes\":4194304,\"work_seconds\":90,\"deadline_seconds\":120}}",
        (unsigned long long)bytes);
    return size > 0 && (size_t)size < sizeof(json) && parse(&plan, json, (size_t)size, C.mt) &&
           parse(&certificate, json, (size_t)size, C.dt) && entry_apply_dispatch_limits(&plan, &certificate);
}

static int allocation_test(void)
{
    uint64_t reserve = G2_ENTRY_TRACE_BASE_RESERVE + G2_ENTRY_TRACE_ROW_RESERVE * 1000;
    BOOL denied, admitted;
    denied = !allocation_case(reserve + G2_ENTRY_CLAIM_CAP - 1) &&
             !strcmp(C.issue, "ENTRY_DISPATCH_TRACE_RESERVATION") && !C.raw_reservation;
    C.issue[0] = 0;
    admitted = allocation_case(reserve + G2_ENTRY_CLAIM_CAP) && C.raw_reservation == reserve &&
               C.write_cap == reserve + G2_ENTRY_CLAIM_CAP;
    printf("{\"denied_one_byte_short\":%s,\"admitted_exact_reservation\":%s,"
           "\"trace_reservation\":%llu,\"claim_reservation\":%u,\"formal_starts\":0}\n",
           denied ? "true" : "false", admitted ? "true" : "false", (unsigned long long)reserve,
           G2_ENTRY_CLAIM_CAP);
    return denied && admitted ? 0 : 2;
}

static int summary_case(BOOL alternate)
{
    C.trace_count = 1;
    C.work_calls = 1;
    C.native_work = 6;
    C.trace[0].op = alternate ? O_TIMES : G2_ENTRY_QUERY_PARENT;
    C.trace[0].stage = 2;
    C.trace[0].read = alternate ? 32 : 0;
    C.trace[0].returned = 1;
    C.trace[0].before = 10;
    C.trace[0].after = 11;
    return entry_dispatch_summary(FALSE) ? 0 : 2;
}

static int maximum_trace(unsigned count)
{
    unsigned index;
    G2RootBirth *birth = &dispatch_state.birth;
    memset(C.issue, 'Q', sizeof(C.issue) - 1);
    C.work_calls = C.tail_calls = C.native_work = C.native_tail = UINT64_MAX;
    C.source_read_requests = C.write_requests = UINT64_MAX;
    C.live = SIZE_MAX;
    C.raw_reservation = UINT64_MAX;
    C.work_cap = count;
    birth->create_issued = birth->resume_issued = birth->resume_verified = TRUE;
    birth->create_error = UINT32_MAX;
    birth->raw_slots.hProcess = birth->raw_slots.hThread = (HANDLE)(UINT_PTR)UINTPTR_MAX;
    birth->raw_slots.dwProcessId = birth->raw_slots.dwThreadId = UINT32_MAX;
    dispatch_state.keeper.root_pid = dispatch_state.keeper.root_exit = UINT32_MAX;
    dispatch_state.keeper.root_created = dispatch_state.keeper.root_exited = UINT64_MAX;
    dispatch_state.retained = dispatch_state.terminal = TRUE;
    dispatch_state.final_y.BasicInfo.TotalProcesses = dispatch_state.final_y.BasicInfo.ActiveProcesses = UINT32_MAX;
    memset(dispatch_state.claim.digest, 'f', 64);
    memset(dispatch_state.receipts.sha[0], 'f', 64);
    memset(dispatch_state.receipts.sha[1], 'f', 64);
    for (index = 0; index < _countof(dispatch_state.lanes); ++index) {
        Sink *lane = &dispatch_state.lanes[index];
        lane->initial.links = 1;
        lane->finalized = TRUE;
        lane->final_id.bytes = -1;
        memset(lane->final_id.id, 0xff, sizeof(lane->final_id.id));
        memset(lane->sha, 'f', 64);
    }
    C.trace_count = count;
    for (index = 0; index < count; ++index) {
        Trace *row = &C.trace[index];
        row->op = UINT16_MAX;
        row->tail = row->stage = UINT8_MAX;
        row->error = row->read = row->write = row->transferred = UINT32_MAX;
        row->returned = row->before = row->after = row->object = UINT64_MAX;
    }
    g2_entry_cleanup_extra=UINT32_MAX;
    g2_entry_work_window_enabled=g2_entry_work_window_expired=TRUE;
    g2_entry_cutoff_qpc=UINT64_MAX;C.frequency.QuadPart=-1;
    g2_entry_clock_guard_enabled=TRUE;g2_entry_pending_untracked=UINT32_MAX;
    C.clocks=UINT64_MAX;C.freq_calls=0;C.clock_cap=UINT32_MAX;
    entry_pending.attempted = entry_pending.validated = TRUE;
    entry_pending.count = entry_pending.registered = entry_pending.already_held = entry_pending.unresolved = entry_pending.closed = UINT32_MAX;
    provider_issuer.parent_query_returned = provider_issuer.parent_checked = TRUE;
    provider_issuer.observed_self_pid = provider_issuer.observed_parent_pid = provider_issuer.observed_self_created = UINT64_MAX;
    provider_issuer.pid = provider_issuer.integrity = UINT32_MAX;
    provider_issuer.created = UINT64_MAX;
    memset(provider_issuer.file_id, 'f', 48);
    memset(provider_issuer.file_sha, 'f', 64);
    return entry_dispatch_summary(FALSE) ? 0 : 2;
}

int main(int argc, char **argv)
{
    if (argc != 2)
        return 2;
    if (!strcmp(argv[1], "--allocation"))
        return allocation_test();
    if (!strcmp(argv[1], "--summary-a"))
        return summary_case(FALSE);
    if (!strcmp(argv[1], "--summary-b"))
        return summary_case(TRUE);
    if (!strcmp(argv[1], "--maximum"))
        return maximum_trace(TRACE_CAP);
    if (!strcmp(argv[1], "--thousand"))
        return maximum_trace(1000);
    return 2;
}
