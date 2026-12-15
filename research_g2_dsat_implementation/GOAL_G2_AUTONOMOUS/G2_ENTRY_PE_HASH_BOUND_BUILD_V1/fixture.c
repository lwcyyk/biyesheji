#pragma warning(disable:4505)
#define wmain embedded_native_supervisor_main
#include "g2_native_supervisor_v29.c"
#undef wmain
#include "g2_issuer_pe_hash_bound_v1.h"
#define GOOD RESEARCH_PATH L"\\G2_ENTRY_ROOT_S_BINDING_REBUILD_V1\\entry\\release.exe"
#define BAD RESEARCH_PATH L"\\G2_ENTRY_PE_HASH_BOUND_BUILD_V1\\bad_magic.exe.raw"
#define LARGE RESEARCH_PATH L"\\G2_ENTRY_PE_HASH_BOUND_BUILD_V1\\oversize.exe.raw"
typedef struct {const char *name,*issue;uint64_t source_requests,metadata_requests,work_calls,extent;BOOL expected;} Row;
static BOOL ascii64(const wchar_t *w,char out[65]){size_t i;if(wcslen(w)!=64)return FALSE;for(i=0;i<64;i++){if(w[i]>127)return FALSE;out[i]=(char)w[i];}out[64]=0;return valid_digest(out);}
static BOOL run_case(Row *row,const wchar_t *path,const char *expected,uint64_t cap,BOOL legacy,BOOL want,const char *failure)
{
    Pin pin={0};uint64_t before,meta,work,extent=0;BOOL value,match,closed;
    wcscpy_s(pin.path,PATH_CAP,path);pin.handle=open_file(path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);
    if(!pin.handle||!file_identity(pin.handle,path,&pin.identity,FALSE)||pin.identity.bytes!=244736||pin.identity.links!=1)return FALSE;
    before=C.source_read_requests;meta=C.read_requests-C.source_read_requests;work=C.work_calls;
    value=legacy?hash_handle(pin.handle,&pin.identity,pin.sha,NULL,0):g2_issuer_hash_and_pe(&pin,expected,cap,&extent);
    row->source_requests=C.source_read_requests-before;row->metadata_requests=(C.read_requests-C.source_read_requests)-meta;row->work_calls=C.work_calls-work;row->extent=extent;
    if(want)match=value&&!strcmp(pin.sha,expected)&&(legacy||extent==1449984);
    else match=!value&&!strcmp(C.issue,failure)&&!extent&&!pin.sha[0];
    row->issue=want?"":failure;row->expected=match;
    C.tail=TRUE;closed=close_held(pin.handle);C.tail=FALSE;
    if(C.uncertain||!closed||row->source_requests!=244737)return FALSE;
    C.issue[0]=0;C.issue_error=0;return match;
}
int wmain(int argc,wchar_t **argv)
{
    char good[65],bad[65],large[65],wrong[65];Row rows[6]={{"legacy"},{"single_read"},{"wrong_sha"},{"small_cap"},{"bad_magic"},{"oversize"}};BOOL ok,closed;size_t i;
    if(argc!=4||!ascii64(argv[1],good)||!ascii64(argv[2],bad)||!ascii64(argv[3],large)||!g2_chain_open_meter(SOURCE_CAP,32))return 2;
    memset(wrong,'0',64);wrong[64]=0;
    ok=run_case(&rows[0],GOOD,good,1449984,TRUE,TRUE,"")&&run_case(&rows[1],GOOD,good,1449984,FALSE,TRUE,"")&&
       run_case(&rows[2],GOOD,wrong,1449984,FALSE,FALSE,"ISSUER_PE_SHA_MISMATCH")&&
       run_case(&rows[3],GOOD,good,1449983,FALSE,FALSE,"ISSUER_PE_EXTENT_EXCEEDS_ADMISSION")&&
       run_case(&rows[4],BAD,bad,1449984,FALSE,FALSE,"ISSUER_PE_HEADER")&&
       run_case(&rows[5],LARGE,large,1449984,FALSE,FALSE,"ISSUER_PE_EXTENT_EXCEEDS_ADMISSION");
    C.tail=TRUE;closed=release_all();
    printf("{\"state\":\"%s\",\"total_source_requests\":%llu,\"known_handles\":%zu,\"formal_starts\":0,\"cases\":[",
           ok&&closed?"PASS":"INCOMPLETE",(unsigned long long)C.source_read_requests,C.live);
    for(i=0;i<6;++i)printf("%s{\"name\":\"%s\",\"expected\":%s,\"issue\":\"%s\",\"source_requests\":%llu,"
                           "\"metadata_requests\":%llu,\"work_calls\":%llu,\"verified_extent\":%llu}",i?",":"",rows[i].name,
                           rows[i].expected?"true":"false",rows[i].issue?rows[i].issue:"",(unsigned long long)rows[i].source_requests,
                           (unsigned long long)rows[i].metadata_requests,(unsigned long long)rows[i].work_calls,(unsigned long long)rows[i].extent);
    puts("]}");return ok&&closed?0:2;
}
