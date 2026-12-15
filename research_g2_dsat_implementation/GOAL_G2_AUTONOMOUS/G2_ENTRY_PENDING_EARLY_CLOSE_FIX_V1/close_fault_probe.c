#define WIN32_LEAN_AND_MEAN
#define UNICODE
#define _UNICODE
#define _WIN32_WINNT 0x0A00
#define PSAPI_VERSION 2
#include <windows.h>
static HANDLE fixture_target;
static unsigned fixture_target_calls;
static BOOL fixture_underlying_closed;
static BOOL WINAPI fixture_close_result(HANDLE h){
 if(h==fixture_target){fixture_target_calls++;fixture_underlying_closed=CloseHandle(h);SetLastError(ERROR_GEN_FAILURE);return FALSE;}
 return CloseHandle(h);
}
#define CloseHandle fixture_close_result
#include "entry_test_snapshot.c"
#undef CloseHandle
int main(void){
 HANDLE h[2]={0};size_t i;BOOL early,registered,released,ok;
 if(!g2_chain_open_meter(0,64))return 2;
 for(i=0;i<2;i++){h[i]=CreateEventW(NULL,FALSE,FALSE,NULL);if(!h[i]||!hold(h[i],"entry_pending_grant"))return 3;entry_pending.handles[i]=h[i];}
 entry_pending.count=2;entry_pending.validated=TRUE;entry_pending.attempted=TRUE;fixture_target=h[1];
 early=g2_entry_pending_close(h[1]);registered=g2_pending_register_remaining();released=release_all();g2_pending_count_closed();
 ok=!early&&!entry_pending.early_closed[1]&&!registered&&!released&&C.uncertain&&entry_pending.closed==1&&entry_pending.unresolved==1&&C.live==1&&fixture_target_calls==1&&fixture_underlying_closed&&!strcmp(C.issue,"CLOSE_UNKNOWN");
 printf("{\"state\":\"%s\",\"model\":\"INJECTED_FALSE_AFTER_REAL_EVENT_CLOSE\",\"close_issued\":%u,\"underlying_fixture_close_returned\":%s,\"reported_result\":false,\"early_recorded\":%u,\"registered\":%s,\"released\":%s,\"pending_closed\":%lu,\"pending_unresolved\":%lu,\"uncertain\":%s,\"ledger_live_unknown\":%zu,\"issue\":\"%s\",\"formal_starts\":0}\n",ok?"PASS_UNKNOWN_AND_NO_RETRY":"FAIL",fixture_target_calls,fixture_underlying_closed?"true":"false",(unsigned)entry_pending.early_closed[1],registered?"true":"false",released?"true":"false",entry_pending.closed,entry_pending.unresolved,C.uncertain?"true":"false",C.live,C.issue);
 return ok?0:5;
}
