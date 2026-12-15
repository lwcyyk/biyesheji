
#include <stdio.h>
#include <string.h>
typedef int BOOL;
#define TRUE 1
#define FALSE 0
typedef struct { BOOL grants_closed; } Keeper;
typedef struct { Keeper keeper; BOOL raw_launch_release_attempted, terminal, retained; } G2EntryDispatch;
typedef struct { int unused; } Pin;
static const char *issue;
static BOOL release_ok, lease_ok, seal_ok;
static char order[8];
static unsigned observed;
static BOOL fail(const char *message, int code) {
    (void)code; if (!issue) issue = message; return FALSE;
}
static BOOL g2_keeper_close_launch_grants(Keeper *keeper) {
    order[observed++] = 'C';
    if (release_ok) keeper->grants_closed = TRUE;
    return release_ok;
}
static BOOL g2_entry_recheck_leases(G2EntryDispatch *d, const Pin *issuer, const Pin *plan) {
    (void)d; (void)issuer; (void)plan; order[observed++] = 'L'; return lease_ok;
}
static BOOL g2_keeper_finish(Keeper *keeper) {
    if (!keeper->grants_closed) return FALSE;
    order[observed++] = 'S'; return seal_ok;
}
static BOOL g2_entry_release_raw_launch_once(G2EntryDispatch *dispatch)
{
    if (dispatch->keeper.grants_closed)
        return TRUE;
    if (dispatch->raw_launch_release_attempted)
        return FALSE;
    dispatch->raw_launch_release_attempted = TRUE;
    return g2_keeper_close_launch_grants(&dispatch->keeper);
}

static BOOL g2_entry_finish_terminal_custody(G2EntryDispatch *dispatch,
                                              const Pin *issuer, const Pin *plan)
{
    BOOL leases, sealed;

    if (!dispatch->terminal || !g2_entry_release_raw_launch_once(dispatch)) {
        dispatch->retained = TRUE;
        return fail("ENTRY_TERMINAL_LAUNCH_GRANTS_UNCONFIRMED", 0);
    }
    leases = g2_entry_recheck_leases(dispatch, issuer, plan);
    sealed = g2_keeper_finish(&dispatch->keeper);
    if (!leases || !sealed) {
        dispatch->retained = TRUE;
        return fail("ENTRY_TERMINAL_SEAL_INCOMPLETE", 0);
    }
    return TRUE;
}


typedef struct {
    const char *name;
    BOOL terminal, closed, tried, release_ok, lease_ok, seal_ok;
    const char *want_order;
    BOOL want_pass, retained;
} Case;
int main(void) {
    const Case cases[] = {
      {"known_terminal_normal", 1,1,1, 1,1,1, "LS", 1,0},
      {"known_terminal_first_failure", 1,0,0, 1,1,1, "CLS", 1,0},
      {"unknown_terminal", 0,0,0, 1,1,1, "", 0,1},
      {"previous_close_attempt_unknown", 1,0,1, 1,1,1, "", 0,1},
      {"new_close_attempt_unknown", 1,0,0, 0,1,1, "C", 0,1},
      {"lease_recheck_failed", 1,1,1, 1,0,1, "LS", 0,1},
      {"raw_seal_failed", 1,1,1, 1,1,0, "LS", 0,1},
    };
    for (unsigned i=0; i<sizeof(cases)/sizeof(cases[0]); ++i) {
        const Case *c = &cases[i];
        G2EntryDispatch d = {{c->closed}, c->tried, c->terminal, 0};
        Pin p = {0};
        BOOL got;
        observed=0; issue=NULL; memset(order,0,sizeof(order));
        release_ok=c->release_ok; lease_ok=c->lease_ok; seal_ok=c->seal_ok;
        got=g2_entry_finish_terminal_custody(&d, &p, &p);
        if (got!=c->want_pass || d.retained!=c->retained || strcmp(order,c->want_order))
            return (int)i+2;
        printf("{\"case\":\"%s\",\"order\":\"%s\",\"passed\":%d,\"retained\":%d}\n",
               c->name,order,got,d.retained);
    }
    return 0;
}
