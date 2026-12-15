#pragma warning(disable:4505)
#define wmain embedded_native_supervisor_main
#include "g2_native_supervisor_v29.c"
#undef wmain
#include "root_pending_custody_v1.h"
#include "root_pending_custody_v2.h"

int wmain(int argc,wchar_t **argv)
{
    G2RootPending a={0}; G2RootPendingV2 b={0}; uintptr_t standard[3];
    uint64_t n; size_t i; BOOL guard,ok,closed; unsigned issued=0;
    if(argc!=59||(!wcscmp(argv[1],L"guarded")?0:wcscmp(argv[1],L"unguarded"))) return 2;
    guard=!wcscmp(argv[1],L"guarded");
    if(!root_decimal(argv[2],&n)) return 2;standard[0]=(uintptr_t)n;
    if(!root_decimal(argv[3],&n)) return 2;standard[1]=(uintptr_t)n;
    if(!root_decimal(argv[4],&n)) return 2;standard[2]=(uintptr_t)n;
    if(!g2_chain_open_meter(0,64)) return 2;
    ok=guard?g2_root_pending_capture_v2(54,(const wchar_t *const *)(argv+5),standard,&b):
             g2_root_pending_capture(54,(const wchar_t *const *)(argv+5),standard,&a);
    if(!ok||C.live!=39) return 3;
    /* Synthetic exact cap; baseline and guard receive the same remaining budget. */
    C.clock_cap=(DWORD)(C.clocks+C.freq_calls+3ULL*(C.live+g2_entry_cleanup_extra)+3ULL);
    for(i=0;i<6;i++) {
        if(!CALL(O_SLEEP,0,0,(Sleep(0),1))) break;
        ++issued;
    }
    C.tail=TRUE;closed=release_all();
    printf("{\"state\":\"%s\",\"guard\":%s,\"work_issued\":%u,"
           "\"closed\":%s,\"live\":%zu,\"issue\":\"%s\",\"formal_starts\":0}\n",
           guard?(issued==1&&closed&&C.live==0?"GUARDED":"FAIL"):
                 (issued==6&&!closed&&C.live==1?"UNGUARDED_INCOMPLETE":"FAIL"),
           guard?"true":"false",issued,closed?"true":"false",C.live,C.issue);
    return guard?(issued==1&&closed&&C.live==0?0:4):
                 (issued==6&&!closed&&C.live==1?0:5);
}
