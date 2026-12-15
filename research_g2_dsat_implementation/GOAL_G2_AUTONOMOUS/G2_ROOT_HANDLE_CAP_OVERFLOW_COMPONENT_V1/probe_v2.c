#include "root_cap_candidate.c"

int main(void)
{
    HANDLE events[64]={0},read_end=NULL,write_end=NULL;
    SECURITY_ATTRIBUTES sa={sizeof(sa),NULL,TRUE};
    size_t i,closed=0,initial=0,after=0,live_after=0;
    BOOL pipe_ok=FALSE,uncertain=FALSE,all_closed=TRUE,peak_issue=FALSE;
    if(!g2_chain_open_meter(0,160))return 2;
    C.handle_cap=64;
    for(i=0;i<_countof(events);++i){
        events[i]=CreateEventW(NULL,FALSE,FALSE,NULL); /* fixture setup */
        if(!events[i]||!hold(events[i],"fixture_event"))goto finish;
    }
    initial=C.live;
    g2_entry_clock_guard_enabled=TRUE;
    pipe_ok=(BOOL)CALL(O_PIPE,0,0,CreatePipe(&read_end,&write_end,&sa,4096));
    if(pipe_ok){hold(read_end,"ROOT_S_stdin_read");hold(write_end,"ROOT_stdin_write");}
    after=C.held_count;live_after=C.live;uncertain=C.uncertain;
    peak_issue=!strcmp(C.issue,"DECLARED_HANDLE_PEAK");
finish:
    C.tail=TRUE;
    for(i=C.held_count;i>0;--i){
        Held *h=&C.held[i-1];
        if(!h->closed&&!h->issued){if(close_held(h->value))++closed;else all_closed=FALSE;}
    }
    printf("{\"state\":\"%s\",\"configured_cap\":64,\"setup_live\":%zu,\"pipe_ok\":%s,"
           "\"held_after_pipe\":%zu,\"live_after_pipe\":%zu,\"uncertain\":%s,\"peak_issue\":%s,"
           "\"closed\":%zu,\"all_close_returned\":%s,\"final_live\":%zu,\"formal_starts\":0}\n",
           initial==64&&pipe_ok&&after==66&&live_after==66&&uncertain&&peak_issue&&all_closed&&C.live==0?"PASS_64_TO_66":"FAIL",
           initial,pipe_ok?"true":"false",after,live_after,uncertain?"true":"false",peak_issue?"true":"false",
           closed,all_closed?"true":"false",C.live);
    return initial==64&&pipe_ok&&after==66&&live_after==66&&uncertain&&peak_issue&&all_closed&&C.live==0?0:5;
}
