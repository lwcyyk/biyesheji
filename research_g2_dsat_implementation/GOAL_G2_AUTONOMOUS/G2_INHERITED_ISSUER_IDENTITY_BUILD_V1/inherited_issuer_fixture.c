#define wmain embedded_entry_candidate_main
#include "g2_native_entry_v12_candidate.c"
#undef wmain

int wmain(int argc, wchar_t **argv)
{
    uint64_t pid64, born, h1, h2, h3;
    HANDLE weak, wrong, actual;
    G2EntryIssuerWitness a = {0}, b = {0}, c = {0};
    DWORD flags = 0, wait = 0;
    BOOL denied = FALSE, mismatch = FALSE, accepted = FALSE, cleared = FALSE, still_live = FALSE, closed;
    if (argc != 7 || !root_decimal(argv[1], &pid64) || pid64 > MAXDWORD ||
        !root_decimal(argv[2], &born) || born == UINT64_MAX ||
        !root_decimal(argv[3], &h1) || !root_decimal(argv[4], &h2) || !root_decimal(argv[5], &h3) ||
        !h1 || !h2 || !h3 || h1 == h2 || h1 == h3 || h2 == h3 ||
        !g2_chain_open_meter(SOURCE_CAP, 64)) return 2;
    weak = (HANDLE)(UINT_PTR)h1; wrong = (HANDLE)(UINT_PTR)h2; actual = (HANDLE)(UINT_PTR)h3;
    denied = !g2_entry_issuer_live(weak, (DWORD)pid64, born, argv[6], &a) &&
             !strcmp(C.issue, "ROOT_HANDLE_NOT_QUERY_ONLY");
    hold(weak, "fixture_weak_original"); C.tail = TRUE;
    if (!close_held(weak) || !denied) goto finish;
    C.issue[0] = 0; C.issue_error = 0; C.uncertain = FALSE; C.tail = FALSE;
    mismatch = !g2_entry_issuer_live(wrong, (DWORD)pid64, born + 1, argv[6], &b) &&
               !strcmp(C.issue, "ENTRY_ISSUER_INSTANCE");
    C.tail = TRUE;
    if (!close_held(wrong) || !mismatch) goto finish;
    C.issue[0] = 0; C.issue_error = 0; C.uncertain = FALSE; C.tail = FALSE;
    accepted = g2_entry_issuer_live(actual, (DWORD)pid64, born, argv[6], &c);
    if (!accepted) goto finish;
    cleared = CALL(O_HANDLE_INFO, sizeof(flags), 0, GetHandleInformation(actual, &flags)) &&
              !(flags & HANDLE_FLAG_INHERIT);
    wait = (DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(actual, 0));
    still_live = wait == WAIT_TIMEOUT;
finish:
    C.tail = TRUE; closed = release_all();
    printf("{\"state\":\"%s\",\"issue\":\"%s\",\"weak_rejected\":%s,\"wrong_birth_rejected\":%s,"
           "\"actual_accepted\":%s,\"inherit_cleared\":%s,\"still_live\":%s,\"pid\":%lu,\"created\":\"%llu\","
           "\"integrity\":%lu,\"no_job\":%s,\"work_calls\":%llu,\"tail_calls\":%llu,\"metadata_requests\":%llu,"
           "\"peak_handles\":%zu,\"known_handles\":%zu,\"formal_starts\":0}\n",
           denied && mismatch && accepted && cleared && still_live && closed ? "PASS" : "INCOMPLETE", C.issue,
           denied?"true":"false", mismatch?"true":"false", accepted?"true":"false", cleared?"true":"false",
           still_live?"true":"false", c.pid, (unsigned long long)c.created, c.integrity, c.no_job?"true":"false",
           (unsigned long long)C.work_calls, (unsigned long long)C.tail_calls,
           (unsigned long long)(C.read_requests-C.source_read_requests), C.peak, C.live);
    return denied && mismatch && accepted && cleared && still_live && closed ? 0 : 2;
}
