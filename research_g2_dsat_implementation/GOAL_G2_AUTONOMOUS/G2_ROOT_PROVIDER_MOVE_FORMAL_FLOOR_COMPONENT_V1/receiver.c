#include "root_cap_candidate.c"

int main(int argc,char **argv)
{
    wchar_t wide[59][64],*wargv[59];uintptr_t standard[3]={0};uint64_t v,work_before=0,work_after=0;
    G2FormalProviders providers={0};HANDLE forwarded[2*G2_FORMAL_PROVIDER_COUNT]={0},reader=NULL,writer=NULL,a=NULL,b=NULL;
    SECURITY_ATTRIBUTES sa={sizeof(sa),NULL,TRUE};size_t i,forwarded_count=0,remaining=0,before=0,after=0,closed_count=0,trace_after=0;
    BOOL captured=FALSE,accepted=FALSE,move_ok=FALSE,pair_after=FALSE,all_closed=TRUE,unknown_before=FALSE,ok=FALSE;const char *mode;
    if(argc!=59||!g2_chain_open_meter(0,64))return 2;mode=argv[1];
    if(strcmp(mode,"t581")&&strcmp(mode,"t582"))return 2;
    wargv[0]=L"fixture";for(i=1;i<59;++i){if(!MultiByteToWideChar(CP_UTF8,MB_ERR_INVALID_CHARS,argv[i],-1,wide[i],64))return 2;wargv[i]=wide[i];}
    for(i=0;i<3;++i){if(!root_decimal(wargv[2+i],&v))return 2;standard[i]=(uintptr_t)v;}
    captured=g2_root_pending_capture_v2(54,(const wchar_t *const *)(wargv+5),standard,&root_pending);
    if(!captured)goto finish;g2_root_vector_preheld=TRUE;
    accepted=g2_formal_provider_accept(wargv+5+29,&providers);if(!accepted)goto finish;
    if(!root_handle_pair_room()||!CALL(O_PIPE,0,0,CreatePipe(&reader,&writer,&sa,4096)))goto finish;
    hold(reader,"fixture_S_input_reader");hold(writer,"fixture_S_input_writer");
    if(!root_query_grant((HANDLE)(LONG_PTR)-1,PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE,&a,"fixture_parent_query")||
       !root_query_grant((HANDLE)(LONG_PTR)-1,PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE,&b,"fixture_job_query"))goto finish;
    /* Fixture-only live slots stand in for additional independently owned objects. */
    for(i=0;i<10;++i){HANDLE extra=CreateEventW(NULL,FALSE,FALSE,NULL);if(!extra||!hold(extra,"fixture_additional_live_slot"))goto finish;}
    before=C.live;work_before=C.work_calls;
    C.trace_count=!strcmp(mode,"t581")?581:582;
    g2_entry_clock_guard_enabled=TRUE;
    move_ok=g2_formal_provider_move_to_S(&providers,forwarded);
    work_after=C.work_calls;after=C.live;unknown_before=C.uncertain;trace_after=C.trace_count;
    for(i=0;i<_countof(forwarded);++i){if(forwarded[i])++forwarded_count;if(providers.handles[i])++remaining;}
    if(move_ok)pair_after=root_handle_pair_room();
finish:
    C.tail=TRUE;
    for(i=C.held_count;i>0;--i){Held*h=&C.held[i-1];if(!h->closed&&!h->issued){if(close_held(h->value))++closed_count;else all_closed=FALSE;}}
    ok=captured&&accepted&&root_pending.registered==39&&g2_entry_pending_untracked==0&&before==53&&all_closed&&C.live==0&&
      ((!strcmp(mode,"t581")&&move_ok&&pair_after&&forwarded_count==22&&remaining==0&&after==53&&!unknown_before&&!C.issue[0]&&work_after-work_before==66&&trace_after==647)||
       (!strcmp(mode,"t582")&&!move_ok&&forwarded_count==22&&remaining==1&&after==54&&unknown_before&&!strcmp(C.issue,"ROOT_PRE_REPORT_TRACE_RESERVE")&&work_after-work_before==64&&trace_after==646));
    printf("{\"injected_trace\":%d,\"trace_after_move\":%llu,\"trace_after_cleanup\":%llu,\"clock_guard_enabled\":true,\"summary\":",!strcmp(mode,"t581")?581:582,(unsigned long long)trace_after,(unsigned long long)C.trace_count);
    printf("{\"state\":\"%s\",\"mode\":\"%s\",\"captured\":%s,\"registered\":%zu,\"pending\":%lu,"
           "\"providers_accepted\":%s,\"before_move\":%zu,\"move_ok\":%s,\"forwarded\":%zu,\"remaining\":%zu,"
           "\"after_move\":%zu,\"pair_room_after\":%s,\"work_delta\":%llu,\"unknown_before_cleanup\":%s,"
           "\"issue\":\"%s\",\"closed\":%zu,\"all_close_returned\":%s,\"live_final\":%zu,"
           "\"work_calls\":%llu,\"tail_calls\":%llu,\"peak_handles\":%zu,\"source_requests\":%llu,\"formal_starts\":0}",
           ok?"PASS_EXPECTED_MOVE_CASE":"FAIL",mode,captured?"true":"false",root_pending.registered,g2_entry_pending_untracked,
           accepted?"true":"false",before,move_ok?"true":"false",forwarded_count,remaining,after,pair_after?"true":"false",
           (unsigned long long)(work_after-work_before),unknown_before?"true":"false",C.issue,closed_count,all_closed?"true":"false",C.live,
           (unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,C.peak,(unsigned long long)C.source_read_requests);
    printf("}\n");
    return ok?0:5;
}
