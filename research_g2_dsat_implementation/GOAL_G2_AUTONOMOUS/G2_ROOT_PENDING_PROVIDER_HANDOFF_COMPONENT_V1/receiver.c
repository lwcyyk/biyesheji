#include "root_cap_candidate.c"

int main(int argc,char **argv)
{
    wchar_t wide[59][64];wchar_t *wargv[59];
    uintptr_t standard[3]={0};uint64_t v;size_t i,forwarded_count=0,live_after_capture=0,live_after_forward=0;
    G2FormalProviders providers={0};HANDLE forwarded[2*G2_FORMAL_PROVIDER_COUNT]={0};
    BOOL captured=FALSE,accepted=FALSE,forward_ok=FALSE,closed=FALSE,ok=FALSE;int mode;
    if(argc!=59||!g2_chain_open_meter(0,64))return 2;
    wargv[0]=L"fixture";for(i=1;i<59;++i){if(!MultiByteToWideChar(CP_UTF8,MB_ERR_INVALID_CHARS,argv[i],-1,wide[i],64))return 2;wargv[i]=wide[i];}
    mode=!wcscmp(wargv[1],L"good")?1:!wcscmp(wargv[1],L"swap")?2:0;if(!mode)return 2;
    for(i=0;i<3;++i){if(!root_decimal(wargv[2+i],&v))return 2;standard[i]=(uintptr_t)v;}
    captured=g2_root_pending_capture_v2(54,(const wchar_t *const *)(wargv+5),standard,&root_pending);
    live_after_capture=C.live;
    if(captured){
        g2_root_vector_preheld=TRUE;
        accepted=g2_formal_provider_accept(wargv+5+29,&providers);
        if(accepted)forward_ok=g2_formal_provider_forward(&providers,forwarded);
        live_after_forward=C.live;
        for(i=0;i<_countof(forwarded);++i)if(forwarded[i])++forwarded_count;
    }
    C.tail=TRUE;closed=release_all();
    ok=captured&&root_pending.registered==39&&g2_entry_pending_untracked==0&&live_after_capture==39&&
       closed&&C.live==0&&!C.uncertain&&
       ((mode==1&&accepted&&forward_ok&&forwarded_count==22&&live_after_forward==61&&!C.issue[0])||
        (mode==2&&!accepted&&!forward_ok&&!forwarded_count&&live_after_forward==39&&C.issue[0]));
    printf("{\"state\":\"%s\",\"mode\":\"%s\",\"captured\":%s,\"registered\":%zu,"
           "\"pending\":%lu,\"live_after_capture\":%zu,\"provider_accepted\":%s,\"forwarded\":%zu,"
           "\"live_after_forward\":%zu,\"closed\":%s,\"live_final\":%zu,\"uncertain\":%s,"
           "\"issue\":\"%s\",\"source_requests\":%llu,\"metadata_requests\":%llu,"
           "\"work_calls\":%llu,\"tail_calls\":%llu,\"peak_handles\":%zu,\"formal_starts\":0}\n",
           ok?"PASS_EXPECTED_HANDOFF":"FAIL",mode==1?"good":"swap",captured?"true":"false",root_pending.registered,
           g2_entry_pending_untracked,live_after_capture,accepted?"true":"false",forwarded_count,live_after_forward,
           closed?"true":"false",C.live,C.uncertain?"true":"false",C.issue,(unsigned long long)C.source_read_requests,
           (unsigned long long)(C.read_requests-C.source_read_requests),(unsigned long long)C.work_calls,
           (unsigned long long)C.tail_calls,C.peak);
    return ok?0:5;
}
