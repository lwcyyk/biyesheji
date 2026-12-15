#include "entry_test_snapshot.c"
int main(void){
 HANDLE h[2]={0};size_t i;BOOL early,registered,released,ok;
 if(!g2_chain_open_meter(0,64))return 2;
 for(i=0;i<2;i++){h[i]=CreateEventW(NULL,FALSE,FALSE,NULL);if(!h[i]||!hold(h[i],"entry_pending_grant"))return 3;entry_pending.handles[i]=h[i];}
 entry_pending.count=2;entry_pending.validated=TRUE;entry_pending.attempted=TRUE;C.work_cap=(DWORD)C.work_calls;
 early=g2_entry_pending_close(h[1]);registered=g2_pending_register_remaining();released=release_all();g2_pending_count_closed();
 ok=!early&&!entry_pending.early_closed[1]&&registered&&released&&!C.uncertain&&entry_pending.closed==2&&entry_pending.unresolved==0&&C.live==0&&!strcmp(C.issue,"ADMISSION_RESOURCE_LIMIT");
 printf("{\"state\":\"%s\",\"early_close_returned\":%s,\"recorded_early\":%u,\"registered\":%s,\"released\":%s,\"closed\":%lu,\"unresolved\":%lu,\"uncertain\":%s,\"live\":%zu,\"issue\":\"%s\",\"formal_starts\":0}\n",ok?"PASS_KNOWN_NOT_ISSUED":"FAIL",early?"true":"false",(unsigned)entry_pending.early_closed[1],registered?"true":"false",released?"true":"false",entry_pending.closed,entry_pending.unresolved,C.uncertain?"true":"false",C.live,C.issue);
 return ok?0:5;
}
