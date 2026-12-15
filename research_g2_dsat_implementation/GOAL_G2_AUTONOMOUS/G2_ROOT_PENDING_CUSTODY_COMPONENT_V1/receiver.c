#pragma warning(disable:4505)
#define wmain embedded_native_supervisor_main
#include "g2_native_supervisor_v29.c"
#undef wmain
#include "root_pending_custody_v1.h"

int wmain(int argc, wchar_t **argv)
{
    G2RootPending pending={0}; uintptr_t standard[3]; uint64_t n;
    BOOL ok=FALSE,closed=FALSE, expected_unknown; size_t i;
    if (argc!=59 || !root_decimal(argv[2],&n)) return 2; standard[0]=(uintptr_t)n;
    if (!root_decimal(argv[3],&n)) return 2; standard[1]=(uintptr_t)n;
    if (!root_decimal(argv[4],&n)) return 2; standard[2]=(uintptr_t)n;
    expected_unknown=wcscmp(argv[1],L"good")!=0;
    if (!g2_chain_open_meter(0,64)) return 2;
    if (!wcscmp(argv[1],L"flag")) {
        if (!SetHandleInformation((HANDLE)standard[2],HANDLE_FLAG_INHERIT,0)) return 2;
    }
    ok=g2_root_pending_capture(54,(const wchar_t *const *)(argv+5),standard,&pending);
    if (ok) {
        for(i=0;i<G2_ROOT_VECTOR_COUNT;++i)
            if(!g2_root_pending_claim(&pending,(HANDLE)pending.vector.handles[i])) {ok=FALSE;break;}
        if (C.live!=39 || C.held_count!=39 || pending.registered!=39) ok=FALSE;
        C.tail=TRUE; closed=release_all();
    }
    printf("{\"state\":\"%s\",\"registered\":%zu,\"held_slots\":%zu,\"live\":%zu,"
           "\"work_calls\":%llu,\"tail_calls\":%llu,\"metadata_bytes\":%llu,"
           "\"uncertain\":%s,\"formal_starts\":0}\n",
           ok&&closed?"PASS":expected_unknown&&!ok&&C.uncertain&&pending.registered==0?"UNKNOWN":"FAIL",
           pending.registered,C.held_count,C.live,(unsigned long long)C.work_calls,
           (unsigned long long)C.tail_calls,(unsigned long long)C.read_requests,
           C.uncertain?"true":"false");
    return ok&&closed&&!expected_unknown&&C.live==0?0:
        expected_unknown&&!ok&&C.uncertain&&pending.registered==0?0:3;
}
