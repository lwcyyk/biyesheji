#define wmain g2_unused_production_main
#include "supervisor_candidate.c"
#undef wmain
#include "issuer_carrier.h"
#include "g2_ack_reader_identity_v1.h"

static BOOL fixture_carrier(G2IssuerCarrier *carrier, unsigned slot, unsigned lane)
{
    wchar_t name[128];
    if (swprintf_s(name, _countof(name), L"\\\\.\\pipe\\g2-issuer-v537-%lu-%u-%u",
                   GetCurrentProcessId(), slot, lane) <= 0)
        return FALSE;
    return g2_issuer_carrier_prepare(carrier, name, C.create_sd);
}

static BOOL check_reader_identity(unsigned test, const char *issue)
{
    G2IssuerCarrier receipt = {0}, ack = {0};
    HANDLE reader = NULL, source;
    const HANDLE self = (HANDLE)(LONG_PTR)-1;
    BOOL observed = FALSE, pass = FALSE, closed;
    char observed_issue[96] = {0};
    uint64_t start = 0, calls = 0;

    ZeroMemory(&C,sizeof(C));
    C.work_cap=128; C.tail_cap=32; C.handle_cap=8; C.clock_cap=700;
    C.native_work_cap=768; C.native_tail_cap=192;
    C.read_cap=C.work_read_cap=C.tail_read_cap=8192; C.write_cap=1024;
    C.deadline=2.0;
    if(!QueryPerformanceFrequency(&C.frequency) || C.frequency.QuadPart<=0)
        goto done;
    C.epoch=now();
    C.deadline=C.epoch+2.0;
    if(!CALL(O_SDDL,0,0,ConvertStringSecurityDescriptorToSecurityDescriptorW(
           L"D:P(A;;GA;;;SY)(A;;GA;;;" OWNER_SID L")",1,&C.create_sd,NULL)) ||
       !fixture_carrier(&receipt,100+test,0) || !fixture_carrier(&ack,100+test,1))
        goto done;
    source=test==1 ? receipt.reader : ack.reader;
    if(!CALL(O_DUPLICATE_HANDLE,0,0,
          DuplicateHandle(self,source,self,&reader,test==2 ? FILE_GENERIC_READ|FILE_WRITE_ATTRIBUTES : FILE_GENERIC_READ,TRUE,0)) ||
       !hold(reader,"fixture_received_ack"))
        goto done;
    start=C.work_calls;
    observed=g2_ack_reader_identity(reader,receipt.reader,GetCurrentProcessId(),
                                    G2_S_FRAME_FILE_TYPE,G2_S_FRAME_PIPE_STATE,G2_ISSUER_PIPE_SERVER);
    calls=C.work_calls-start;
    strcpy_s(observed_issue,sizeof(observed_issue),C.issue);
    pass=observed==(issue==NULL) && !strcmp(observed_issue,issue?issue:"");
done:
    closed=release_all();
    printf("{\"identity_case\":%u,\"accepted\":%s,\"issue\":\"%s\",\"selected\":%llu,\"closed\":%s,\"pass\":%s}\n",
           test,observed?"true":"false",observed_issue[0]?observed_issue:C.issue,
           (unsigned long long)calls,closed?"true":"false",(closed&&pass)?"true":"false");
    return closed&&pass;
}


int wmain(void)
{
    return check_reader_identity(2, "ROOT_HANDLE_NOT_QUERY_ONLY") && !fflush(stdout) ? 0 : 2;
}
