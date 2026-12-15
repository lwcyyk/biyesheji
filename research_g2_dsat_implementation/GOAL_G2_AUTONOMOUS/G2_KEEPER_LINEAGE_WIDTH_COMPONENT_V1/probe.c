#include "entry_contract_candidate.c"

static BOOL padded(char *out,size_t capacity,const char *prefix,const char *suffix,size_t total)
{
    size_t a=strlen(prefix),b=strlen(suffix);
    if(total>=capacity||a+b>total)return FALSE;
    memcpy(out,prefix,a);memset(out+a,'a',total-a-b);memcpy(out+total-b,suffix,b);out[total]=0;
    return TRUE;
}

int main(void)
{
    const char root_start[]="{\"S\":{\"pid\":102,\"created\":\"103\",\"exited\":\"119\"},\"pad\":\"";
    const char root_end[]="\"}";
    const char s_start[]="{\"before_own_report\":{\"self\":{\"pid\":102,\"created\":\"103\"}},\"child\":{\"pid\":104,\"created\":\"105\",\"exited\":\"118\"},\"pad\":\"";
    const char s_end[]="\"}";
    const char inner_start[]="{\"before_own_report\":{\"self\":{\"pid\":102,\"created\":\"103\"},\"pad\":\"";
    const char inner_end[]="\"},\"child\":{\"pid\":104,\"created\":\"105\",\"exited\":\"118\"}}";
    const size_t object_prefix=strlen("{\"before_own_report\":");
    const size_t after_object=strlen(",\"child\":{\"pid\":104,\"created\":\"105\",\"exited\":\"118\"}}");
    G2NativeRawKeeper keeper={0};G2KeeperSLineage line={0};
    LARGE_INTEGER freq={0},start={0},middle={0},end={0};
    BOOL root_ok,s_ok,inner_65535,inner_65536,report_at_cap_rejected;
    keeper.root_pid=100;keeper.root_created=101;keeper.root_exited=120;
    if(!QueryPerformanceFrequency(&freq)||freq.QuadPart<=0||
       !padded(C.report,sizeof(C.report),root_start,root_end,131072)||!QueryPerformanceCounter(&start))return 2;
    root_ok=g2_lineage_root(&keeper,C.report,131072,&line);
    if(!QueryPerformanceCounter(&middle)||!padded(C.report,sizeof(C.report),s_start,s_end,REPORT_CAP-1))return 3;
    s_ok=g2_lineage_supervisor(&keeper,C.report,REPORT_CAP-1,&line);
    if(!QueryPerformanceCounter(&end))return 4;
    if(!padded(C.report,sizeof(C.report),inner_start,inner_end,object_prefix+65535+after_object))return 5;
    inner_65535=g2_lineage_supervisor(&keeper,C.report,object_prefix+65535+after_object,&line);
    if(!padded(C.report,sizeof(C.report),inner_start,inner_end,object_prefix+65536+after_object))return 6;
    inner_65536=g2_lineage_supervisor(&keeper,C.report,object_prefix+65536+after_object,&line);
    report_at_cap_rejected=!g2_lineage_supervisor(&keeper,C.report,REPORT_CAP,&line);
    printf("{\"state\":\"%s\",\"root_bytes\":131072,\"root_accepted\":%s,"
           "\"S_bytes\":%u,\"S_accepted\":%s,\"nested_65535_accepted\":%s,"
           "\"nested_65536_rejected\":%s,\"report_at_cap_rejected\":%s,"
           "\"qpc_frequency\":\"%llu\",\"root_ticks\":\"%llu\",\"S_ticks_with_buffer_fill\":\"%llu\","
           "\"formal_starts\":0}\n",
           root_ok&&s_ok&&inner_65535&&!inner_65536&&report_at_cap_rejected?"PASS_WIDTH_BOUNDARIES":"FAIL",
           root_ok?"true":"false",REPORT_CAP-1,s_ok?"true":"false",inner_65535?"true":"false",
           !inner_65536?"true":"false",report_at_cap_rejected?"true":"false",
           (unsigned long long)freq.QuadPart,(unsigned long long)(middle.QuadPart-start.QuadPart),
           (unsigned long long)(end.QuadPart-middle.QuadPart));
    return root_ok&&s_ok&&inner_65535&&!inner_65536&&report_at_cap_rejected?0:7;
}
