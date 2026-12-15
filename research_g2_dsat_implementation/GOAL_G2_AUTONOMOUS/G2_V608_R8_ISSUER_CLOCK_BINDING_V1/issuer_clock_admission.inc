static char issuer_clock_window_sha[65];

static BOOL issuer_clock_record_digest(Json *view, int record, char digest[65])
{
    int first, end;
    if (record < 0 || view->tokens[record].type != JT_OBJECT)
        return FALSE;
    first = view->tokens[record].start;
    end = view->tokens[record].end;
    if (first < 0 || end <= first || (size_t)end > view->length)
        return FALSE;
    hash_memory(view->s + first, (size_t)(end - first), digest);
    return TRUE;
}

static BOOL issuer_accept_clock_window(Json *contract, uint64_t work_ms, uint64_t end_ms, uint64_t tail_ms)
{
    G2IssuerClock clock = {0};
    int record = member(contract, 0, "r8_qpc_window");
    int entry = member(contract, record, "entry");
    if (!jeq(contract, member(contract, record, "schema"), "g2-absolute-qpc-window/1") ||
        !number_member(contract, record, "epoch_qpc", &clock.epoch) ||
        !number_member(contract, record, "frequency_hz", &clock.frequency) ||
        !number_member(contract, record, "outer_hard_qpc", &clock.outer_hard) ||
        !number_member(contract, record, "issuer_work_qpc", &clock.work) ||
        !number_member(contract, record, "issuer_hard_qpc", &clock.hard) ||
        !number_member(contract, entry, "hard_until_qpc", &clock.entry_hard) ||
        !issuer_clock_record_digest(contract, record, issuer_clock_window_sha))
        return fail("LIVE_CONTROL_CLOCK_WINDOW_REQUIRED", 0);

    if (now() >= C.deadline ||
        !g2_bound_issuer_clock(&clock, (uint64_t)C.frequency.QuadPart, C.start_qpc, C.last_qpc,
                              issuer_epoch + (double)work_ms / 1000.0,
                              issuer_epoch + (double)end_ms / 1000.0, (double)tail_ms / 1000.0,
                              &issuer_work_deadline, &issuer_end_deadline))
        return fail("LIVE_CONTROL_CLOCK_WINDOW_INCONSISTENT_OR_EXPIRED", WAIT_TIMEOUT);

    C.deadline = issuer_work_deadline;
    return TRUE;
}

static BOOL issuer_plan_clock_matches(Json *plan)
{
    char observed[65];
    if (!issuer_clock_record_digest(plan, member(plan, 0, "r8_qpc_window"), observed) ||
        strcmp(observed, issuer_clock_window_sha))
        return fail("LIVE_PLAN_CLOCK_WINDOW_MISMATCH", 0);
    return TRUE;
}
