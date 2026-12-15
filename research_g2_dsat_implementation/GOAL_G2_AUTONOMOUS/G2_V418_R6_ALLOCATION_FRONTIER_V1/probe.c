#include "entry_candidate.c"

typedef struct {
    const char *label;
    unsigned work, tail, write;
    BOOL accepted;
} BoundCase;

static BOOL run_row(const BoundCase *test)
{
    static const DWORD lanes[] = {8192U,8192U,0U,8192U,0U,409600U};
    Json plan={0},certificate={0};
    char raw[1024];
    BOOL accepted, passed;
    int n;
    ZeroMemory(&C,sizeof(C));
    ZeroMemory(&admission,sizeof(admission));
    ZeroMemory(&entry_pending,sizeof(entry_pending));
    memcpy(admission.raw_caps,lanes,sizeof(lanes));
    n=snprintf(raw,sizeof(raw),"{\"entry_limits\":{\"work_calls\":%u,\"tail_calls\":%u,"
        "\"work_native_calls\":4700,\"tail_native_calls\":2600,\"work_read_bytes\":400000,"
        "\"tail_read_bytes\":400000,\"own_write_bytes\":%u,\"clock_reads\":8192,"
        "\"handles\":64,\"named_bytes\":16777216,\"work_seconds\":90,\"deadline_seconds\":120}}",
        test->work,test->tail,test->write);
    if(n<=0 || (size_t)n>=sizeof(raw) || !parse(&plan,raw,(size_t)n,C.mt) ||
       !parse(&certificate,raw,(size_t)n,C.dt)) return FALSE;
    accepted=entry_apply_dispatch_limits(&plan,&certificate);
    passed=accepted==test->accepted && (accepted ?
        (C.raw_reservation==G2_ENTRY_TRACE_BASE_RESERVE+G2_ENTRY_TRACE_ROW_RESERVE*(test->work+test->tail)
         && C.write_cap==test->write+434176U && !C.issue[0]) :
        (strcmp(C.issue,"ENTRY_DISPATCH_TRACE_RESERVATION")==0));
    printf("{\"case\":\"%s\",\"records\":%u,\"own_write\":%u,\"accepted\":%s,\"issue\":\"%s\","
           "\"trace_reserve\":%llu,\"local_write_plus_distinct_raw\":%llu}\n",
           test->label,test->work+test->tail,test->write,accepted?"true":"false",C.issue,
           (unsigned long long)C.raw_reservation,(unsigned long long)C.write_cap);
    return passed;
}

int main(void)
{
    static const BoundCase tests[] = {
        { "max_records_under_fixed_joint_model", 500U,153U,108825U, TRUE },
        { "one_more_record_under_same_share",    501U,153U,108825U, FALSE },
        { "one_byte_below_653_row_local_minimum",500U,153U,108741U-1U, FALSE },
        { "653_rows_at_local_minimum",           500U,153U,108741U, TRUE },
        { "1000_rows_local_only",                600U,400U,161832U, TRUE },
        { "1000_rows_one_byte_short",            600U,400U,161831U, FALSE }
    };
    size_t i;
    for(i=0;i<_countof(tests);++i) if(!run_row(&tests[i])) return 2;
    return 0;
}
