#include "entry_contract_candidate.c"

int main(void)
{
    static const unsigned int limits[]={114010U,161831U,161832U};
    static const DWORD caps[]={8192U,8192U,0U,8192U,0U,409600U};
    char raw[1024];size_t i;unsigned int passed=0;
    printf("{\"rows\":[");
    for(i=0;i<_countof(limits);++i){
        Json plan={0},certificate={0};BOOL parsed,accepted;int n;
        ZeroMemory(&C,sizeof(C));ZeroMemory(&admission,sizeof(admission));ZeroMemory(&entry_pending,sizeof(entry_pending));
        memcpy(admission.raw_caps,caps,sizeof(caps));
        n=snprintf(raw,sizeof(raw),"{\"entry_limits\":{\"work_calls\":600,\"tail_calls\":400,"
          "\"work_native_calls\":4700,\"tail_native_calls\":2600,\"work_read_bytes\":400000,"
          "\"tail_read_bytes\":400000,\"own_write_bytes\":%u,\"clock_reads\":8192,"
          "\"handles\":64,\"named_bytes\":16777216,\"work_seconds\":90,\"deadline_seconds\":120}}",limits[i]);
        parsed=n>0&&(size_t)n<sizeof(raw)&&parse(&plan,raw,(size_t)n,C.mt)&&parse(&certificate,raw,(size_t)n,C.dt);
        accepted=parsed&&entry_apply_dispatch_limits(&plan,&certificate);
        if(parsed&&((i<2&&!accepted&&!strcmp(C.issue,"ENTRY_DISPATCH_TRACE_RESERVATION"))||
                    (i==2&&accepted&&!C.issue[0]&&C.raw_reservation==161192U)))++passed;
        printf("%s{\"cap\":%u,\"parsed\":%s,\"accepted\":%s,\"issue\":\"%s\",\"trace_reservation\":%llu}",
               i?",":"",limits[i],parsed?"true":"false",accepted?"true":"false",C.issue,
               (unsigned long long)C.raw_reservation);
    }
    printf("],\"passed\":%s,\"work_plus_tail\":1000,\"claim_reserve\":%u,\"formal_starts\":0}\n",
           passed==_countof(limits)?"true":"false",G2_ENTRY_CLAIM_CAP);
    return passed==_countof(limits)?0:2;
}
