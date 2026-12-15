#pragma warning(disable:4505)
#include "g2_native_entry_v12_candidate.c"
int main(void) { printf("{\"entry_named_bytes\":%llu,\"provider_set\":%zu,\"provider_catalog\":%zu,\"root_birth\":%zu,\"dispatch\":%zu}\n",(unsigned long long)ENTRY_NAMED_BYTES,sizeof(G2FormalProviders),sizeof(g2_formal_providers),sizeof(G2RootBirth),sizeof(G2EntryDispatch)); return 0; }
