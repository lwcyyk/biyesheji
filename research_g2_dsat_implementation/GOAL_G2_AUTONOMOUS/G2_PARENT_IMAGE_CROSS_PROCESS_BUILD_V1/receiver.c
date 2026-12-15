#pragma warning(disable:4505)
#define wmain embedded_native_supervisor_main
#include "g2_native_supervisor_v29.c"
#undef wmain
#include "g2_root_source_grant_v2.h"

#define TEST_PARENT L"C:\\Program Files\\Python314\\python.exe"
#define T_IMAGE_SECTION ((Op)(O_LAST + 100))
#define T_IMAGE_VIEW ((Op)(O_LAST + 101))
#define T_DATA_VIEW ((Op)(O_LAST + 102))
#define T_VIEW_QUERY ((Op)(O_LAST + 103))
#define T_COMPARE ((Op)(O_LAST + 104))
#define T_UNMAP ((Op)(O_LAST + 105))

static BOOL ascii_fixed(const wchar_t *s,char *out,size_t width)
{
    size_t i;if (wcslen(s)!=width) return FALSE;
    for(i=0;i<width;++i) {if(s[i]>127) return FALSE;out[i]=(char)s[i];}
    out[width]=0;return TRUE;
}
int wmain(int argc,wchar_t **argv)
{
    uint64_t pid,born,raw_process,raw_metadata,raw_section,bytes;
    HANDLE process=NULL,metadata=NULL,section=NULL,guard=NULL,image_section=NULL;
    PVOID image_view=NULL,data_view=NULL; MEMORY_BASIC_INFORMATION im={0},dm={0};
    FILETIME created={0},exited={0},kernel={0},user={0};
    wchar_t path[PATH_CAP];char id[49],sha[65],observed[49]; Identity meta_id={0},file_id={0};
    DWORD granted=0,units=PATH_CAP;LONG status=0;size_t before;BOOL setup=FALSE,live_after=FALSE,closed,unmapped=TRUE;
    if(argc!=10||wcscmp(argv[1],L"--observe")||!root_decimal(argv[2],&pid)||pid>MAXDWORD||
       !root_decimal(argv[3],&born)||!root_decimal(argv[4],&raw_process)||!root_decimal(argv[5],&raw_metadata)||
       !root_decimal(argv[6],&raw_section)||!root_decimal(argv[7],&bytes)||bytes<4096||
       !ascii_fixed(argv[8],id,48)||!ascii_fixed(argv[9],sha,64)||!valid_digest(sha)||!g2_chain_open_meter(0,64))return 2;
    process=(HANDLE)(UINT_PTR)raw_process;metadata=(HANDLE)(UINT_PTR)raw_metadata;section=(HANDLE)(UINT_PTR)raw_section;
    if(process==metadata||process==section||metadata==section)goto finish;
    if(!root_query_handle(process,PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE,&granted))goto finish;
    hold(process,"fixture_original_parent_query");
    if((DWORD)CALL(O_PID,4,0,GetProcessId(process))!=(DWORD)pid ||
       !CALL(O_TIMES,32,0,GetProcessTimes(process,&created,&exited,&kernel,&user)) || ft64(created)!=born || ft64(exited) ||
       (DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(process,0))!=WAIT_TIMEOUT ||
       !CALL(O_IMAGE,sizeof(path),0,QueryFullProcessImageNameW(process,0,path,&units)) || units>=PATH_CAP || _wcsicmp(path,TEST_PARENT))goto finish;
    if(!root_query_handle(metadata,G2_SOURCE_OBSERVER_ACCESS,&granted))goto finish;
    hold(metadata,"fixture_parent_original_metadata");
    if(!root_query_handle(section,SECTION_MAP_READ,&granted))goto finish;
    hold(section,"fixture_parent_original_data_section");
    if(!file_identity(metadata,TEST_PARENT,&meta_id,FALSE)||!g2_source_identity_matches(&meta_id,id,bytes)||meta_id.links!=1)goto finish;
    guard=open_file(TEST_PARENT,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);
    if(!guard||!file_identity(guard,TEST_PARENT,&file_id,FALSE)||memcmp(meta_id.id,file_id.id,sizeof(meta_id.id))||file_id.bytes!=meta_id.bytes)goto finish;
    image_section=hold((HANDLE)(UINT_PTR)CALL(T_IMAGE_SECTION,0,0,CreateFileMappingW(guard,NULL,PAGE_READONLY|SEC_IMAGE,0,0,NULL)),"fixture_parent_sec_image");
    if(!image_section)goto finish;
    image_view=(PVOID)(UINT_PTR)CALL(T_IMAGE_VIEW,0,0,MapViewOfFile(image_section,FILE_MAP_READ,0,0,0));
    if(!image_view)goto finish;
    data_view=(PVOID)(UINT_PTR)CALL(T_DATA_VIEW,0,0,MapViewOfFile(section,FILE_MAP_READ,0,0,4096));
    if(!data_view)goto finish;
    if(CALL(T_VIEW_QUERY,sizeof(im),0,VirtualQuery(image_view,&im,sizeof(im)))!=sizeof(im)||
       CALL(T_VIEW_QUERY,sizeof(dm),0,VirtualQuery(data_view,&dm,sizeof(dm)))!=sizeof(dm)||
       im.AllocationBase!=image_view||im.Type!=MEM_IMAGE||im.State!=MEM_COMMIT||
       dm.AllocationBase!=data_view||dm.Type!=MEM_MAPPED||dm.State!=MEM_COMMIT||dm.Protect!=PAGE_READONLY)goto finish;
    before=C.trace_count;status=(LONG)CALL(T_COMPARE,0,0,NtAreMappedFilesTheSame(image_view,data_view));
    if(C.trace_count!=before+1||C.trace[before].stage!=2||C.uncertain||C.issue[0])goto finish;
    live_after=(DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(process,0))==WAIT_TIMEOUT;
    if(!live_after||!same_file_end(guard,&file_id))goto finish;
    identity_text(meta_id.id,observed);setup=TRUE;
finish:
    C.tail=TRUE;
    if(data_view && !CALL(T_UNMAP,0,0,UnmapViewOfFile(data_view)))unmapped=FALSE;
    if(image_view && !CALL(T_UNMAP,0,0,UnmapViewOfFile(image_view)))unmapped=FALSE;
    closed=release_all();
    printf("{\"state\":\"%s\",\"status\":\"%08lx\",\"issue\":\"%s\",\"parent_pid\":%lu,"
           "\"parent_created\":\"%llu\",\"parent_live_after\":%s,\"file_id\":\"%s\",\"claim_sha256\":\"%s\","
           "\"image_type\":%lu,\"data_type\":%lu,\"explicit_source_requests\":%llu,\"metadata_requests\":%llu,"
           "\"work_calls\":%llu,\"tail_calls\":%llu,\"peak_handles\":%zu,\"known_handles\":%zu,"
           "\"unmapped\":%s,\"issuer_qualified\":false,\"formal_starts\":0}\n",
           setup&&unmapped&&closed&&status==0?"MATCH":setup&&unmapped&&closed&&(DWORD)status==0xC00000D4UL?"MISMATCH":"INCOMPLETE",
           (DWORD)status,C.issue,(DWORD)pid,(unsigned long long)born,live_after?"true":"false",setup?observed:"",sha,
           im.Type,dm.Type,(unsigned long long)C.source_read_requests,(unsigned long long)(C.read_requests-C.source_read_requests),
           (unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,C.peak,C.live,unmapped?"true":"false");
    if(setup&&unmapped&&closed&&!C.source_read_requests&&status==0)return 0;
    if(setup&&unmapped&&closed&&!C.source_read_requests&&(DWORD)status==0xC00000D4UL)return 3;
    return 2;
}
