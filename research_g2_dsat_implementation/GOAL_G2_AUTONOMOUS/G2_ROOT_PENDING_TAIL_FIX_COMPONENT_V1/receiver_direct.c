#pragma warning(disable:4505)
#define wmain embedded_native_supervisor_main
#include "core_tail_guard_v1.c"
#undef wmain
#include "root_pending_custody_v2.h"

int wmain(int argc,wchar_t **argv)
{
    G2RootPendingV2 pending={0};uintptr_t standard[3];uint64_t n;size_t i;
    unsigned issued=0;BOOL closed;
    if(argc!=59||wcscmp(argv[1],L"direct"))return 2;
    if(!root_decimal(argv[2],&n))return 2;standard[0]=(uintptr_t)n;
    if(!root_decimal(argv[3],&n))return 2;standard[1]=(uintptr_t)n;
    if(!root_decimal(argv[4],&n))return 2;standard[2]=(uintptr_t)n;
    if(!g2_chain_open_meter(0,64)||
       !g2_root_pending_capture_v2(54,(const wchar_t *const *)(argv+5),standard,&pending)||C.live!=39)return 3;
    C.clock_cap=(DWORD)(C.clocks+C.freq_calls+3ULL*(C.live+g2_entry_cleanup_extra)+3ULL);
    C.tail=TRUE;
    for(i=0;i<6;i++) {if(now()>=1e99)break;++issued;}
    closed=release_all();
    printf("{\"state\":\"%s\",\"direct_reads\":%u,\"closed\":%s,\"live\":%zu,"
           "\"issue\":\"%s\",\"formal_starts\":0}\n",
           issued==6&&!closed&&C.live==39?"DIRECT_TICK_GAP":"FAIL",issued,
           closed?"true":"false",C.live,C.issue);
    return issued==6&&!closed&&C.live==39?0:4;
}
