#include "g2_native_entry_authority_v6.c"

static void fill_digest(char digest[65])
{
    memset(digest, 'f', 64);
    digest[64] = 0;
}

static void prepare_width_fixture(void)
{
    G2RootBirth *birth = &dispatch_state.birth;
    size_t index;

    memset(C.issue, 'Q', sizeof(C.issue) - 1);
    C.work_calls = C.tail_calls = C.native_work = C.native_tail = UINT64_MAX;
    C.source_read_requests = C.write_requests = UINT64_MAX;
    C.live = SIZE_MAX;
    birth->create_issued = birth->resume_issued = birth->resume_verified = TRUE;
    birth->create_error = UINT32_MAX;
    birth->raw_slots.hProcess = birth->raw_slots.hThread = (HANDLE)(UINT_PTR)UINTPTR_MAX;
    birth->raw_slots.dwProcessId = birth->raw_slots.dwThreadId = UINT32_MAX;
    dispatch_state.keeper.root_pid = dispatch_state.keeper.root_exit = UINT32_MAX;
    dispatch_state.keeper.root_created = dispatch_state.keeper.root_exited = UINT64_MAX;
    dispatch_state.retained = dispatch_state.terminal = TRUE;
    dispatch_state.final_y.BasicInfo.TotalProcesses = dispatch_state.final_y.BasicInfo.ActiveProcesses = UINT32_MAX;
    fill_digest(dispatch_state.claim.digest);
    fill_digest(dispatch_state.receipts.sha[0]);
    fill_digest(dispatch_state.receipts.sha[1]);

    for (index = 0; index < _countof(dispatch_state.lanes); ++index) {
        Sink *lane = &dispatch_state.lanes[index];
        lane->initial.links = 1;
        lane->finalized = TRUE;
        lane->final_id.bytes = -1;
        memset(lane->final_id.id, 0xff, sizeof(lane->final_id.id));
        fill_digest(lane->sha);
    }
}

int main(int argc, char **argv)
{
    if (argc != 2)
        return 2;
    if (!strcmp(argv[1], "--fixture-null"))
        return entry_dispatch_summary(FALSE) ? 0 : 2;
    if (strcmp(argv[1], "--fixture-width") && strcmp(argv[1], "--fixture-unsealed"))
        return 2;

    prepare_width_fixture();
    if (!strcmp(argv[1], "--fixture-unsealed")) {
        dispatch_state.terminal = FALSE;
        dispatch_state.lanes[0].initial.links = 0;
        dispatch_state.lanes[1].finalized = FALSE;
    }
    if (printf("{\"state\":\"NATIVE_ENTRY_AWAITING_PROTECTED_PLAN\",\"pid\":%lu,"
               "\"created\":\"%llu\",\"formal_starts\":0}\n", (unsigned long)UINT32_MAX,
               (unsigned long long)UINT64_MAX) <= 0 || fflush(stdout) != 0)
        return 2;
    return entry_dispatch_summary(FALSE) ? 0 : 2;
}
