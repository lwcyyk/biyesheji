#include "root_cap_candidate.c"

int main(int argc,char **argv)
{
    HANDLE events[64]={0},reader=NULL,writer=NULL;SECURITY_ATTRIBUTES sa={sizeof(sa),NULL,TRUE};
    size_t n,i,closed=0,before=0,after=0;unsigned pending;BOOL allowed=FALSE,issued=FALSE,pipe_ok=FALSE,all_closed=TRUE,ok;
    if(argc!=3)return 2;n=(size_t)strtoul(argv[1],NULL,10);pending=(unsigned)strtoul(argv[2],NULL,10);
    if(n>64||pending>4||!g2_chain_open_meter(0,160))return 2;C.handle_cap=64;
    for(i=0;i<n;++i){events[i]=CreateEventW(NULL,FALSE,FALSE,NULL);if(!events[i]||!hold(events[i],"fixture_event"))goto finish;}
    before=C.live;g2_entry_pending_untracked=pending;g2_entry_clock_guard_enabled=TRUE;
    allowed=root_handle_pair_room();
    if(allowed){issued=TRUE;pipe_ok=(BOOL)CALL(O_PIPE,0,0,CreatePipe(&reader,&writer,&sa,4096));
        if(pipe_ok){hold(reader,"ROOT_S_stdin_read");hold(writer,"ROOT_stdin_write");}}
    after=C.live;
finish:
    /* The pending count above is a synthetic number, not a real owned handle. */
    g2_entry_pending_untracked=0;C.tail=TRUE;
    for(i=C.held_count;i>0;--i){Held*h=&C.held[i-1];if(!h->closed&&!h->issued){if(close_held(h->value))++closed;else all_closed=FALSE;}}
    ok=before==n&&all_closed&&C.live==0&&!C.uncertain&&
       ((n+pending<=62&&allowed&&issued&&pipe_ok&&after==n+2)||
        (n+pending>62&&!allowed&&!issued&&!pipe_ok&&after==n&&!strcmp(C.issue,"ROOT_HANDLE_PAIR_RESERVATION")));
    printf("{\"state\":\"%s\",\"before\":%zu,\"pending_fixture\":%u,\"allowed\":%s,"
           "\"pipe_issued\":%s,\"pipe_ok\":%s,\"after\":%zu,\"issue\":\"%s\","
           "\"closed\":%zu,\"all_close_returned\":%s,\"final_live\":%zu,\"formal_starts\":0}\n",
           ok?"PASS_EXPECTED_BOUNDARY":"FAIL",before,pending,allowed?"true":"false",issued?"true":"false",
           pipe_ok?"true":"false",after,C.issue,closed,all_closed?"true":"false",C.live);
    return ok?0:5;
}
