#include "root_cap_candidate.c"

int main(void)
{
    const wchar_t path[]=RESEARCH_PATH L"\\G2_ORIGIN_COMPONENT_V15_ROOT\\ROOT_RECEIPT.json";
    HANDLE events[64]={0},file=NULL;size_t i,before=0,after=0,closed=0,trace_before=0,trace_after=0;
    BOOL all_closed=TRUE,ok;
    if(!g2_chain_open_meter(0,160))return 2;C.handle_cap=64;
    for(i=0;i<_countof(events);++i){events[i]=CreateEventW(NULL,FALSE,FALSE,NULL);if(!events[i]||!hold(events[i],"fixture_event"))goto finish;}
    before=C.live;g2_entry_clock_guard_enabled=TRUE;trace_before=C.trace_count;
    file=open_file(path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);
    trace_after=C.trace_count;after=C.live;
finish:
    C.tail=TRUE;
    for(i=C.held_count;i>0;--i){Held*h=&C.held[i-1];if(!h->closed&&!h->issued){if(close_held(h->value))++closed;else all_closed=FALSE;}}
    ok=before==64&&file&&trace_after==trace_before+1&&after==65&&C.uncertain&&
       !strcmp(C.issue,"DECLARED_HANDLE_PEAK")&&closed==65&&all_closed&&C.live==0;
    printf("{\"state\":\"%s\",\"before\":%zu,\"file_open_issued\":%s,\"opened\":%s,"
           "\"after\":%zu,\"uncertain\":%s,\"issue\":\"%s\",\"closed\":%zu,"
           "\"all_close_returned\":%s,\"final_live\":%zu,\"formal_starts\":0}\n",
           ok?"PASS_OBSERVED_64_TO_65":"FAIL",before,trace_after==trace_before+1?"true":"false",
           file?"true":"false",after,C.uncertain?"true":"false",C.issue,closed,
           all_closed?"true":"false",C.live);
    return ok?0:5;
}
