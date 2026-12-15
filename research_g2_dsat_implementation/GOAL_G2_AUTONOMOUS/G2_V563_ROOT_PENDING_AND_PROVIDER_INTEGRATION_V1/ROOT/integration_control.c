#include "root_candidate_embedded.c"

static void reset_expected_issue(void)
{
    C.issue[0] = 0;
    C.issue_error = 0;
}

int wmain(void)
{
    const wchar_t *argv[G2_ROOT_OBSERVE_ARGC];
    wchar_t values[G2_ROOT_VECTOR_COUNT][32];
    HANDLE owned[G2_ROOT_VECTOR_COUNT] = {0};
    uintptr_t standard[3];
    static const unsigned argument_slots[] = {5,7,13,14,16,17,19,20,22,23,26,27,
        29,30,31,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,47,48,49,50,
        52,53,55,57};
    SECURITY_ATTRIBUTES attributes = {sizeof(attributes), NULL, TRUE};
    uint64_t work_before = 0, capture_calls = 0;
    BOOL accepted = FALSE, bad_count = FALSE, bad_ledger = FALSE;
    BOOL provider_unqualified = FALSE, release_unqualified = FALSE, closed;
    unsigned event_creates = 0;

    if (!g2_chain_open_meter(0, 64)) return 2;
    for (size_t i = 0; i < G2_ROOT_VECTOR_COUNT; ++i) {
        owned[i] = CreateEventW(&attributes, TRUE, FALSE, NULL);
        ++event_creates;
        if (!owned[i]) return 2;
        if (swprintf_s(values[i], _countof(values[i]), L"%llu",
                (unsigned long long)(UINT_PTR)owned[i]) <= 0) return 2;
    }
    for (size_t i = 0; i < G2_ROOT_OBSERVE_ARGC; ++i) argv[i] = L"1";
    argv[1] = L"--observe";
    argv[4] = L"--root-parent";
    argv[6] = L"--root-job";
    argv[8] = L"--root-pid";
    argv[10] = L"--root-created";
    argv[12] = L"--external-raw";
    argv[25] = L"--root-source";
    argv[28] = L"--formal-providers";
    argv[51] = L"--parent-source";
    argv[54] = L"--receipt-reader";
    argv[56] = L"--receipt-observer";
    argv[58] = L"--root-stdout-id";
    argv[59] = L"111111111111111111111111111111111111111111111111";
    for (size_t i = 0; i < 3; ++i) standard[i] = (uintptr_t)owned[i];
    for (size_t i = 0; i < _countof(argument_slots); ++i) argv[argument_slots[i]] = values[i + 3];

    work_before = C.work_calls;
    if (!g2_root_pending_capture_v2(G2_ROOT_OBSERVE_ARGC, argv, standard, &root_pending)) return 2;
    capture_calls = C.work_calls - work_before;
    g2_root_vector_preheld = TRUE;
    work_before = C.work_calls;
    accepted = root_pending_integration_ready() && C.work_calls == work_before;
    --root_pending.registered;
    bad_count = !root_pending_integration_ready() &&
        !strcmp(C.issue, "ROOT_PENDING_INTEGRATION_STATE") && C.work_calls == work_before;
    ++root_pending.registered;
    reset_expected_issue();
    C.held[0].issued = TRUE;
    bad_ledger = !root_pending_integration_ready() &&
        !strcmp(C.issue, "ROOT_PENDING_INTEGRATION_LEDGER") && C.work_calls == work_before;
    C.held[0].issued = FALSE;
    reset_expected_issue();
    provider_unqualified = !root_provider_forwarding_ready() &&
        !strcmp(C.issue, "ROOT_PROVIDER_FORWARDING_STATE") && C.work_calls == work_before;
    reset_expected_issue();

    /* Exercise only the existing pre-native authority refusal. The events
       are actual owned objects, with no claim to provider or process type. */
    root_s_suspended_prepared = TRUE;
    C.process = GetCurrentProcess();
    C.thread = owned[0];
    release_unqualified = !root_resume_prepared_S(&root_release_authority) &&
        !strcmp(C.issue, "ROOT_S_BOUND_ACK_PENDING") &&
        !root_s_resume_issued && C.work_calls == work_before;
    C.process = C.thread = NULL;
    root_s_suspended_prepared = FALSE;
    reset_expected_issue();
    closed = release_all();
    printf("{\"state\":\"%s\",\"event_creates\":%u,\"capture_calls\":%llu,"
        "\"accepted_local_ready\":%s,\"bad_registered_count_refused\":%s,\"bad_ledger_refused\":%s,"
        "\"unqualified_provider_refused\":%s,\"missing_authority_refused\":%s,"
        "\"ready_added_calls\":0,\"resume_calls\":0,\"native_role_starts\":0,\"formal_starts\":0,"
        "\"work_calls\":%llu,\"tail_calls\":%llu,\"known_handles_closed\":%s}\n",
        accepted && bad_count && bad_ledger && provider_unqualified && release_unqualified && closed ?
            "PASS_ROOT_LOCAL_INTEGRATION_AND_PRESERVED_AUTHORITY_GATES" : "CONTROL_UNCONFIRMED",
        event_creates, (unsigned long long)capture_calls, accepted ? "true" : "false",
        bad_count ? "true" : "false", bad_ledger ? "true" : "false",
        provider_unqualified ? "true" : "false", release_unqualified ? "true" : "false",
        (unsigned long long)C.work_calls, (unsigned long long)C.tail_calls, closed ? "true" : "false");
    return accepted && bad_count && bad_ledger && provider_unqualified && release_unqualified &&
        closed && fflush(stdout) == 0 ? 0 : 2;
}
