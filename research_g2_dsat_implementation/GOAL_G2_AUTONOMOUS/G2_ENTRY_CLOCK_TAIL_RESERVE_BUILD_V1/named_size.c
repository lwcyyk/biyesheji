#pragma warning(disable:4505)
#include "entry_clock_reserve_v19.c"
int main(void){printf("{\"entry_named_bytes\":%llu,\"pending_grants_bytes\":%zu,\"guard_globals_bytes\":%zu}\n",(unsigned long long)ENTRY_NAMED_BYTES,sizeof(G2PendingGrants),sizeof(g2_entry_clock_guard_enabled)+sizeof(g2_entry_pending_untracked));return 0;}
