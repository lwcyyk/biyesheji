#pragma warning(disable:4505)
#define wmain embedded_native_supervisor_main
#include "g2_native_supervisor_v29.c"
#undef wmain
#include "g2_root_source_grant_v2.h"
#include "g2_parent_source_transfer_candidate_v2.h"
#define TEST_PARENT L"C:\\Program Files\\Python314\\python.exe"
static BOOL ascii_fixed(const wchar_t *s,char *out,size_t width)
{
    size_t i;if(wcslen(s)!=width)return FALSE;
    for(i=0;i<width;++i){if(s[i]>127)return FALSE;out[i]=(char)s[i];}out[width]=0;return TRUE;
}
int wmain(int argc,wchar_t **argv)
{
    uint64_t pid,born,raw_process,raw_metadata,raw_section,bytes;
    HANDLE process=NULL;G2ParentSourceTransfer x={0};
    FILETIME created={0},exited={0},kernel={0},user={0};
    wchar_t path[PATH_CAP];char id[49],sha[65];DWORD granted=0,units=PATH_CAP;
    BOOL issuer,mem,ok=FALSE,live_after=FALSE,closed,no_views;uint64_t admitted;
    if(argc!=11||wcscmp(argv[1],L"--observe")||!root_decimal(argv[2],&pid)||pid>MAXDWORD||
       !root_decimal(argv[3],&born)||!root_decimal(argv[4],&raw_process)||!root_decimal(argv[5],&raw_metadata)||
       !root_decimal(argv[6],&raw_section)||!root_decimal(argv[7],&bytes)||bytes<4096||
       !ascii_fixed(argv[8],id,48)||!ascii_fixed(argv[9],sha,64)||!valid_digest(sha)||
       (wcscmp(argv[10],L"--synthetic-permit")&&wcscmp(argv[10],L"--issuer-deny")&&wcscmp(argv[10],L"--memory-deny")&&
        wcscmp(argv[10],L"--extent-deny")&&wcscmp(argv[10],L"--alias"))||
       !g2_chain_open_meter(0,64))return 2;
    issuer=wcscmp(argv[10],L"--issuer-deny")!=0;mem=wcscmp(argv[10],L"--memory-deny")!=0;
    admitted=!wcscmp(argv[10],L"--extent-deny")?106495:106496;
    process=(HANDLE)(UINT_PTR)raw_process;x.metadata=(HANDLE)(UINT_PTR)raw_metadata;x.section=(HANDLE)(UINT_PTR)raw_section;
    if(process==x.metadata||process==x.section){C.uncertain=TRUE;goto finish;}
    if(!root_query_handle(process,PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE,&granted))goto finish;
    hold(process,"fixture_original_parent_query");
    if((DWORD)CALL(O_PID,4,0,GetProcessId(process))!=(DWORD)pid ||
       !CALL(O_TIMES,32,0,GetProcessTimes(process,&created,&exited,&kernel,&user)) || ft64(created)!=born || ft64(exited) ||
       (DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(process,0))!=WAIT_TIMEOUT ||
       !CALL(O_IMAGE,sizeof(path),0,QueryFullProcessImageNameW(process,0,path,&units)) || units>=PATH_CAP || _wcsicmp(path,TEST_PARENT))goto finish;
    /* TRUE values are synthetic fixture inputs, never a formal authorization. */
    ok=g2_parent_source_accept(&x,TEST_PARENT,id,sha,bytes,106496,admitted,issuer,mem,FALSE);
    if(!ok)C.tail=TRUE;
    live_after=(DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(process,0))==WAIT_TIMEOUT;
finish:
    C.tail=TRUE;no_views=!x.image_view&&!x.data_view&&!x.image_section;closed=release_all();
    printf("{\"state\":\"%s\",\"status\":\"%08lx\",\"issue\":\"%s\",\"parent_pid\":%lu,"
           "\"parent_created\":\"%llu\",\"parent_live_after\":%s,\"compared\":%s,\"views_released\":%s,"
           "\"no_views\":%s,\"image_extent\":%llu,\"image_regions\":%lu,\"explicit_source_requests\":%llu,"
           "\"metadata_requests\":%llu,\"work_calls\":%llu,\"tail_calls\":%llu,\"peak_handles\":%zu,"
           "\"known_handles\":%zu,\"uncertain\":%s,\"issuer_qualified\":false,\"formal_starts\":0}\n",
           ok&&closed&&live_after?"MATCH":closed&&live_after&&!strcmp(C.issue,"PARENT_SOURCE_AUTHORITY_OR_MEMORY_UNQUALIFIED")?"DENIED":
           closed&&live_after&&!strcmp(C.issue,"PARENT_SOURCE_ARGUMENTS")?"DENIED_EXTENT":
           C.uncertain&&live_after&&!strcmp(C.issue,"PARENT_SOURCE_VECTOR_UNKNOWN")?"UNKNOWN_VECTOR":
           closed&&live_after&&x.compared&&(DWORD)x.backing_status==0xC00000D4UL?"MISMATCH":"INCOMPLETE",
           (DWORD)x.backing_status,C.issue,(DWORD)pid,(unsigned long long)born,live_after?"true":"false",x.compared?"true":"false",
           x.views_released?"true":"false",no_views?"true":"false",(unsigned long long)x.image_extent,x.image_regions,
           (unsigned long long)C.source_read_requests,(unsigned long long)(C.read_requests-C.source_read_requests),
           (unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,C.peak,C.live,C.uncertain?"true":"false");
    if(ok&&closed&&live_after&&!C.source_read_requests&&no_views)return 0;
    if(closed&&live_after&&!strcmp(C.issue,"PARENT_SOURCE_AUTHORITY_OR_MEMORY_UNQUALIFIED")&&!C.source_read_requests&&no_views)return 4;
    if(closed&&live_after&&!strcmp(C.issue,"PARENT_SOURCE_ARGUMENTS")&&!C.source_read_requests&&no_views)return 5;
    if(C.uncertain&&live_after&&!strcmp(C.issue,"PARENT_SOURCE_VECTOR_UNKNOWN")&&!C.source_read_requests&&no_views)return 6;
    if(closed&&live_after&&x.compared&&(DWORD)x.backing_status==0xC00000D4UL&&!C.source_read_requests&&no_views)return 3;
    return 2;
}
