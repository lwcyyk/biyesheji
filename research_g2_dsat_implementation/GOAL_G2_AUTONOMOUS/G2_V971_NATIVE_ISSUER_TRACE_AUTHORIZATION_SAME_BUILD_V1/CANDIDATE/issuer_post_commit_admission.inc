static BOOL issuer_receive_bounded_commit(Json *view,char body[LIVE_CONTROL_CAP])
{
    G2StartPollRoom room = {0};
    double enclosing_work = C.deadline, sampled;
    BOOL accepted;
    if (committed || approved || C.tail || C.issue[0] || C.uncertain ||
        !(issuer_commit_until<issuer_approval_until && issuer_approval_until<enclosing_work))
        return fail("LIVE_COMMIT_WINDOW_PRECONDITION",0);
    sampled=now();
    if (!g2_start_poll_room(issuer_commit_polls,issuer_commit_interval,sampled,issuer_commit_until,&room))
        return fail("LIVE_COMMIT_WINDOW_EXPIRED_OR_UNCOVERED",WAIT_TIMEOUT);
    if (C.work_calls+room.selected_calls>C.work_cap ||
        C.trace_count+room.selected_calls>TRACE_CAP ||
        (uint64_t)C.clocks+C.freq_calls+room.clocks>C.clock_cap ||
        !native_room(room.native_calls) || C.source_work_read+room.input_read>C.work_read_cap ||
        C.source_read_requests+room.input_read>C.read_cap)
        return fail("LIVE_COMMIT_RECEIVE_BUDGET",ERROR_NOT_ENOUGH_QUOTA);
    C.deadline=issuer_commit_until;
    accepted=issuer_control_message(view,body,issuer_commit_polls,issuer_commit_interval,issuer_commit_until) &&
        issuer_observe_commit(view) && now()<issuer_commit_until;
    C.deadline=enclosing_work;
    return accepted?TRUE:fail("LIVE_COMMIT_INCOMPLETE_OR_LATE",WAIT_TIMEOUT);
}

static BOOL issuer_receive_post_commit_approval(Json *view,char body[LIVE_CONTROL_CAP])
{
    G2StartPollRoom room = {0};
    double enclosing_work = C.deadline, sampled;
    BOOL accepted;
    if (!committed || approved || C.tail || C.issue[0] || C.uncertain ||
        !(issuer_approval_until < enclosing_work))
        return fail("LIVE_START_WINDOW_PRECONDITION", 0);

    sampled = now();
    if (!g2_start_poll_room(issuer_approval_polls, issuer_approval_interval, sampled,
                            issuer_approval_until, &room))
        return fail("LIVE_START_WINDOW_EXPIRED_OR_UNCOVERED", WAIT_TIMEOUT);
    if (C.work_calls + room.selected_calls > C.work_cap ||
        C.trace_count + room.selected_calls > TRACE_CAP ||
        (uint64_t)C.clocks + C.freq_calls + room.clocks > C.clock_cap ||
        !native_room(room.native_calls) || C.source_work_read + room.input_read > C.work_read_cap ||
        C.source_read_requests + room.input_read > C.read_cap)
        return fail("LIVE_START_RECEIVE_BUDGET", ERROR_NOT_ENOUGH_QUOTA);

    C.deadline = issuer_approval_until;
    accepted = issuer_control_message(view, body, issuer_approval_polls, issuer_approval_interval,
                                       issuer_approval_until) && issuer_observe_start(view) &&
               now() < issuer_approval_until;
    C.deadline = enclosing_work;
    if (!accepted) {
        approved = FALSE;
        return fail("LIVE_START_INCOMPLETE_OR_LATE", WAIT_TIMEOUT);
    }
    return TRUE;
}
