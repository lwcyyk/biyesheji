/* Direct tests of the candidate comparison; never invokes the S entry. */
#define wmain frozen_supervisor_main
#include "supervisor_v36_candidate.c"
#undef wmain

static int check(const char *name, BOOL bound, BOOL terminal, BOOL measured,
                 uint64_t ws, uint64_t commit, const char *expected)
{
    BOOL accepted;
    ZeroMemory(&C, sizeof(C));
    C.approved_P_working = bound ? 67108864ULL : 0;
    C.approved_P_commit = bound ? 134217728ULL : 0;
    C.child.terminal = terminal;
    C.P_memory_sampled = measured;
    C.peak_working = ws;
    C.peak_commit = commit;
    accepted = verify_P_terminal_memory();
    if ((accepted != (expected == NULL)) || (expected && strcmp(C.issue, expected))) return 0;
    printf("{\"case\":\"%s\",\"accepted\":%s,\"issue\":\"%s\"}\n",
           name, accepted ? "true" : "false", C.issue);
    return 1;
}

int wmain(void)
{
    if (!check("below",TRUE,TRUE,TRUE,67108863,134217727,NULL) ||
        !check("at",TRUE,TRUE,TRUE,67108864,134217728,NULL) ||
        !check("working_plus_one",TRUE,TRUE,TRUE,67108865,134217728,"P_PEAK_WORKING_SET_OVER_LIMIT") ||
        !check("commit_plus_one",TRUE,TRUE,TRUE,67108864,134217729,"P_PEAK_COMMIT_OVER_LIMIT") ||
        !check("no_policy",FALSE,TRUE,TRUE,1,1,"P_TERMINAL_MEMORY_UNCONFIRMED") ||
        !check("no_terminal",TRUE,FALSE,TRUE,1,1,"P_TERMINAL_MEMORY_UNCONFIRMED") ||
        !check("no_sample",TRUE,TRUE,FALSE,1,1,"P_TERMINAL_MEMORY_UNCONFIRMED") ||
        !check("sample_zero",TRUE,TRUE,TRUE,0,0,"P_TERMINAL_MEMORY_UNCONFIRMED")) return 2;
    return 0;
}
