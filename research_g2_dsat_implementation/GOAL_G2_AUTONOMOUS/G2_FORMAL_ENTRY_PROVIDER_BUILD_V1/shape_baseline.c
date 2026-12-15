#pragma warning(disable:4505)
#define wmain embedded_probe_supervisor
#include "g2_native_supervisor_v29.c"
#undef wmain
#include "g2_formal_provider_root_v3.h"
#include "g2_native_entry_dispatch_v1.h"
int main(void) {
 printf("{\"root_birth\":%zu,\"dispatch\":%zu,\"provider_set\":%zu,\"catalog\":%zu,\"bool\":%zu}\n",sizeof(G2RootBirth),sizeof(G2EntryDispatch),sizeof(G2FormalProviders),sizeof(g2_formal_providers),sizeof(BOOL));
 return 0;
}
