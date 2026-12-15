#include "entry_snapshot.c"
int main(int argc,char **argv) {
 HANDLE h[2]={0}; BOOL early=FALSE,registered,released,prior_close=FALSE,ok; size_t i;
 if(argc!=2||(!strcmp(argv[1],"closed")? (early=TRUE,0) : (!strcmp(argv[1],"open")?(early=FALSE,0):1))||!g2_chain_open_meter(0,64))return 2;
 for(i=0;i<2;i++){h[i]=CreateEventW(NULL,FALSE,FALSE,NULL);if(!h[i]||!hold(h[i],"entry_pending_grant"))return 3;entry_pending.handles[i]=h[i];}
 entry_pending.count=2;entry_pending.validated=TRUE;entry_pending.attempted=TRUE;
 if(early){prior_close=close_held(h[0]);if(!prior_close)return 4;}
 registered=g2_pending_register_remaining();released=release_all();g2_pending_count_closed();
 ok=early?(!registered&&!released&&prior_close&&entry_pending.unresolved==1&&C.uncertain&&entry_pending.closed==2&&C.live==0):(registered&&released&&entry_pending.unresolved==0&&!C.uncertain&&entry_pending.closed==2&&C.live==0);
 printf("{\"state\":\"%s\",\"mode\":\"%s\",\"prior_close_returned\":%s,\"register_remaining\":%s,\"release_all\":%s,\"closed\":%lu,\"unresolved\":%lu,\"uncertain\":%s,\"live\":%zu,\"formal_starts\":0}\n",ok?"PASS_EXPECTED_BASELINE":"FAIL",argv[1],prior_close?"true":"false",registered?"true":"false",released?"true":"false",entry_pending.closed,entry_pending.unresolved,C.uncertain?"true":"false",C.live);
 return ok?0:5;
}
