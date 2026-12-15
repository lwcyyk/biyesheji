#include "root_cap_candidate.c"

int main(int argc,char **argv)
{
    wchar_t wide[59][64],*wargv[59];uintptr_t standard[3]={0};uint64_t v;
    G2FormalProviders providers={0};HANDLE forwarded[2*G2_FORMAL_PROVIDER_COUNT]={0},reader=NULL,writer=NULL,a=NULL,b=NULL;
    SECURITY_ATTRIBUTES sa={sizeof(sa),NULL,TRUE};size_t i,forwarded_count=0,before=0,after=0;BOOL captured=FALSE,accepted=FALSE,forward_ok=FALSE,closed,ok=FALSE;
    if(argc!=59||strcmp(argv[1],"good")||!g2_chain_open_meter(0,64))return 2;
    wargv[0]=L"fixture";for(i=1;i<59;++i){if(!MultiByteToWideChar(CP_UTF8,MB_ERR_INVALID_CHARS,argv[i],-1,wide[i],64))return 2;wargv[i]=wide[i];}
    for(i=0;i<3;++i){if(!root_decimal(wargv[2+i],&v))return 2;standard[i]=(uintptr_t)v;}
    captured=g2_root_pending_capture_v2(54,(const wchar_t *const *)(wargv+5),standard,&root_pending);
    if(!captured)goto finish;g2_root_vector_preheld=TRUE;
    accepted=g2_formal_provider_accept(wargv+5+29,&providers);if(!accepted)goto finish;
    if(!root_handle_pair_room()||!CALL(O_PIPE,0,0,CreatePipe(&reader,&writer,&sa,4096)))goto finish;
    hold(reader,"fixture_S_input_reader");hold(writer,"fixture_S_input_writer");
    if(!root_query_grant((HANDLE)(LONG_PTR)-1,PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE,&a,"fixture_parent_query")||
       !root_query_grant((HANDLE)(LONG_PTR)-1,PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE,&b,"fixture_job_query"))goto finish;
    before=C.live;forward_ok=g2_formal_provider_forward(&providers,forwarded);after=C.live;
    for(i=0;i<_countof(forwarded);++i)if(forwarded[i])++forwarded_count;
finish:
    C.tail=TRUE;closed=release_all();
    ok=captured&&accepted&&root_pending.registered==39&&g2_entry_pending_untracked==0&&before==43&&
       !forward_ok&&forwarded_count==0&&after==43&&!C.uncertain&&
       !strcmp(C.issue,"FORMAL_PROVIDER_FORWARD_RESERVATION")&&closed&&C.live==0;
    printf("{\"state\":\"%s\",\"captured\":%s,\"registered\":%zu,\"pending\":%lu,"
           "\"providers_accepted\":%s,\"before_forward\":%zu,\"forwarded\":%zu,\"after_forward\":%zu,"
           "\"forward_ok\":%s,\"issue\":\"%s\",\"uncertain\":%s,\"closed\":%s,\"live_final\":%zu,"
           "\"work_calls\":%llu,\"tail_calls\":%llu,\"peak_handles\":%zu,\"source_requests\":%llu,\"formal_starts\":0}\n",
           ok?"PASS_EXPECTED_PRES_S_STOP":"FAIL",captured?"true":"false",root_pending.registered,g2_entry_pending_untracked,
           accepted?"true":"false",before,forwarded_count,after,forward_ok?"true":"false",C.issue,
           C.uncertain?"true":"false",closed?"true":"false",C.live,(unsigned long long)C.work_calls,
           (unsigned long long)C.tail_calls,C.peak,(unsigned long long)C.source_read_requests);
    return ok?0:5;
}
