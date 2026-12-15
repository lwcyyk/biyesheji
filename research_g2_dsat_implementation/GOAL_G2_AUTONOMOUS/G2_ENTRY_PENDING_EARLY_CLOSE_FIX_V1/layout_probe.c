#include "entry_test_snapshot.c"
typedef struct { HANDLE handles[G2_PENDING_GRANT_MAX]; DWORD count,registered,already_held,unresolved,closed; BOOL attempted,validated; } OldPending;
int main(void){printf("{\"pointer\":%zu,\"count\":%u,\"old\":%zu,\"new\":%zu,\"delta\":%zu,\"formal_starts\":0}\n",sizeof(void*),(unsigned)G2_PENDING_GRANT_MAX,sizeof(OldPending),sizeof(G2PendingGrants),sizeof(G2PendingGrants)-sizeof(OldPending));return 0;}
