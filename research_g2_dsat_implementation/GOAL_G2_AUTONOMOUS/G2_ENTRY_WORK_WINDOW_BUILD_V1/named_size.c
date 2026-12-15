#pragma warning(disable:4505)
#include "entry_work_window_v21.c"
int main(void){printf("{\"entry_named_bytes\":%llu,\"work_window_globals_bytes\":%zu}\n",(unsigned long long)ENTRY_NAMED_BYTES,sizeof(g2_entry_work_window_enabled)+sizeof(g2_entry_work_window_expired)+sizeof(g2_entry_work_deadline)+sizeof(g2_entry_cutoff_qpc));return 0;}
