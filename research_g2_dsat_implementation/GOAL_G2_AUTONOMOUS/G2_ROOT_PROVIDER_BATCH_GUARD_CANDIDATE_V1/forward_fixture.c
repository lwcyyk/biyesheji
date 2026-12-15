#include "root_cap_candidate.c"

int main(int argc,char **argv)
{
    const wchar_t path[]=RESEARCH_PATH L"\\G2_ORIGIN_COMPONENT_V15_ROOT\\ROOT_RECEIPT.json";
    G2FormalProviders set={0};HANDLE forwarded[2*G2_FORMAL_PROVIDER_COUNT]={0},events[20]={0};
    size_t i,event_count,forwarded_count=0,before=0,after=0,closed=0;uint64_t work_before=0,work_after=0;
    BOOL accepted=FALSE,all_closed=TRUE,ok;
    if(argc!=2)return 2;event_count=(size_t)strtoul(argv[1],NULL,10);
    if((event_count!=19&&event_count!=20)||!g2_chain_open_meter(0,160))return 2;C.handle_cap=64;
    for(i=0;i<G2_FORMAL_PROVIDER_COUNT;++i){
        HANDLE file=CreateFileW(path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,NULL,OPEN_EXISTING,FILE_FLAG_OPEN_REPARSE_POINT,NULL);
        HANDLE section;
        if(!file||file==INVALID_HANDLE_VALUE||!hold(file,"fixture_source_file"))goto finish;
        section=CreateFileMappingW(file,NULL,PAGE_READONLY,0,0,NULL);
        if(!section||!hold(section,"fixture_source_section"))goto finish;
        set.handles[2*i]=file;set.handles[2*i+1]=section;
    }
    for(i=0;i<event_count;++i){events[i]=CreateEventW(NULL,FALSE,FALSE,NULL);if(!events[i]||!hold(events[i],"fixture_event"))goto finish;}
    before=C.live;g2_entry_pending_untracked=1;g2_entry_clock_guard_enabled=TRUE;
    work_before=C.work_calls;accepted=g2_formal_provider_forward(&set,forwarded);work_after=C.work_calls;after=C.live;
    for(i=0;i<_countof(forwarded);++i)if(forwarded[i])++forwarded_count;
finish:
    g2_entry_pending_untracked=0;C.tail=TRUE;
    for(i=C.held_count;i>0;--i){Held*h=&C.held[i-1];if(!h->closed&&!h->issued){if(close_held(h->value))++closed;else all_closed=FALSE;}}
    ok=all_closed&&C.live==0&&!C.uncertain&&
       ((event_count==19&&before==41&&accepted&&after==63&&forwarded_count==22&&
         work_after-work_before==44&&!C.issue[0]&&!g2_root_trace_refused&&closed==63)||
        (event_count==20&&before==42&&!accepted&&after==42&&forwarded_count==0&&
         work_after==work_before&&!strcmp(C.issue,"FORMAL_PROVIDER_FORWARD_RESERVATION")&&g2_root_trace_refused&&
         g2_root_refusal_count==1&&g2_root_first_refused_op==O_DUPLICATE_HANDLE&&
         g2_root_first_refused_reason==4&&closed==42));
    printf("{\"state\":\"%s\",\"before\":%zu,\"pending_fixture\":1,\"forwarded\":%zu,"
           "\"accepted\":%s,\"after\":%zu,\"work_delta\":%llu,\"uncertain\":%s,\"issue\":\"%s\","
           "\"refusal_count\":%lu,\"refusal_op\":%lu,\"refusal_reason\":%lu,"
           "\"closed\":%zu,\"all_close_returned\":%s,\"final_live\":%zu,\"formal_starts\":0}\n",
           ok?"PASS_BATCH_BOUNDARY":"FAIL",before,forwarded_count,accepted?"true":"false",after,
           (unsigned long long)(work_after-work_before),C.uncertain?"true":"false",C.issue,g2_root_refusal_count,g2_root_first_refused_op,
           g2_root_first_refused_reason,closed,all_closed?"true":"false",C.live);
    return ok?0:5;
}
