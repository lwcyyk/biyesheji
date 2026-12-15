#include "root_cap_candidate.c"

int main(int argc,char **argv)
{
    const wchar_t path[]=RESEARCH_PATH L"\\G2_ORIGIN_COMPONENT_V15_ROOT\\ROOT_RECEIPT.json";
    HANDLE events[64]={0},file=NULL;size_t n,i,closed=0,before=0,after=0,t0=0,t1=0;
    unsigned pending,tail_mode,unknown_mode;BOOL all_closed=TRUE,allowed,issued=FALSE,ok;
    if(argc!=5)return 2;n=(size_t)strtoul(argv[1],NULL,10);pending=(unsigned)strtoul(argv[2],NULL,10);
    tail_mode=(unsigned)strtoul(argv[3],NULL,10);unknown_mode=(unsigned)strtoul(argv[4],NULL,10);
    if(n>64||pending>4||tail_mode>1||unknown_mode>1||!g2_chain_open_meter(0,160))return 2;C.handle_cap=64;
    for(i=0;i<n;++i){events[i]=CreateEventW(NULL,FALSE,FALSE,NULL);if(!events[i]||!hold(events[i],"fixture_event"))goto finish;}
    before=C.live;g2_entry_pending_untracked=pending;g2_entry_clock_guard_enabled=TRUE;
    C.tail=tail_mode!=0;C.uncertain=unknown_mode!=0;t0=C.trace_count;
    file=open_file(path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);
    t1=C.trace_count;issued=t1==t0+1;after=C.live;
finish:
    g2_entry_pending_untracked=0;C.tail=TRUE;
    for(i=C.held_count;i>0;--i){Held*h=&C.held[i-1];if(!h->closed&&!h->issued){if(close_held(h->value))++closed;else all_closed=FALSE;}}
    allowed=n+pending<64;
    ok=before==n&&all_closed&&C.live==0&&C.uncertain==(unknown_mode!=0)&&
       ((allowed&&issued&&file&&after==n+1&&!g2_root_trace_refused)||
        (!allowed&&!issued&&!file&&after==n&&g2_root_trace_refused&&g2_root_refusal_count==1&&
         g2_root_first_refused_op==O_OPEN&&g2_root_first_refused_reason==3&&
         !strcmp(C.issue,"ROOT_FILE_HANDLE_RESERVATION")));
    printf("{\"state\":\"%s\",\"before\":%zu,\"pending_fixture\":%u,\"tail\":%s,\"prior_unknown\":%s,"
           "\"open_issued\":%s,\"opened\":%s,\"after\":%zu,\"issue\":\"%s\","
           "\"refused\":%s,\"refusal_count\":%lu,\"refusal_op\":%lu,\"refusal_reason\":%lu,"
           "\"closed\":%zu,\"all_close_returned\":%s,\"final_live\":%zu,\"formal_starts\":0}\n",
           ok?"PASS_EXPECTED_BOUNDARY":"FAIL",before,pending,tail_mode?"true":"false",unknown_mode?"true":"false",
           issued?"true":"false",file?"true":"false",after,C.issue,g2_root_trace_refused?"true":"false",
           g2_root_refusal_count,g2_root_first_refused_op,g2_root_first_refused_reason,
           closed,all_closed?"true":"false",C.live);
    return ok?0:5;
}
