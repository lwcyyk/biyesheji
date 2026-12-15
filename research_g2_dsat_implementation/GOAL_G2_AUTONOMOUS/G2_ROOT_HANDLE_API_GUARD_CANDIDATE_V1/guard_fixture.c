#include "root_cap_candidate.c"

int main(int argc,char **argv)
{
    HANDLE events[64]={0},out=NULL,reader=NULL,writer=NULL;SECURITY_ATTRIBUTES sa={sizeof(sa),NULL,TRUE};
    size_t n,i,before=0,after=0,closed=0;unsigned pending,need=1;const char *mode;Op op=O_TOKEN_OPEN;
    BOOL issued=FALSE,api_ok=FALSE,all_closed=TRUE,expected,ok;DWORD wait_result=0;
    if(argc!=4)return 2;n=(size_t)strtoul(argv[1],NULL,10);pending=(unsigned)strtoul(argv[2],NULL,10);mode=argv[3];
    if(n<1||n>64||pending>4||g2_root_handle_slots((Op)G2_OP_SECTION)!=1||
       g2_root_handle_slots(ROOT_CREATE)!=2||g2_root_handle_slots(G2_PARENT_SEC_IMAGE)!=1||
       !g2_chain_open_meter(0,160))return 2;C.handle_cap=64;
    for(i=0;i<n;++i){events[i]=CreateEventW(NULL,FALSE,FALSE,NULL);if(!events[i]||!hold(events[i],"fixture_event"))goto finish;}
    before=C.live;g2_entry_pending_untracked=pending;g2_entry_clock_guard_enabled=TRUE;
    if(!strcmp(mode,"token")){
        op=O_TOKEN_OPEN;api_ok=(BOOL)CALL(op,0,0,(issued=TRUE,OpenProcessToken((HANDLE)(LONG_PTR)-1,TOKEN_QUERY,&out)));
    }else if(!strcmp(mode,"duplicate")){
        op=O_DUPLICATE_HANDLE;api_ok=(BOOL)CALL(op,0,0,(issued=TRUE,DuplicateHandle((HANDLE)(LONG_PTR)-1,events[0],
              (HANDLE)(LONG_PTR)-1,&out,0,FALSE,DUPLICATE_SAME_ACCESS)));
    }else if(!strcmp(mode,"query_grant")){
        size_t t=C.trace_count;op=O_DUPLICATE_HANDLE;
        api_ok=root_query_grant((HANDLE)(LONG_PTR)-1,PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE,&out,"fixture_query_grant");
        issued=C.trace_count==t+1;
    }else if(!strcmp(mode,"mapping")){
        op=(Op)O_LAST;out=(HANDLE)(UINT_PTR)CALL(op,0,0,(issued=TRUE,CreateFileMappingW(INVALID_HANDLE_VALUE,NULL,PAGE_READWRITE,0,4096,NULL)));api_ok=out!=NULL;
    }else if(!strcmp(mode,"pipe")){
        op=O_PIPE;need=2;api_ok=(BOOL)CALL(op,0,0,(issued=TRUE,CreatePipe(&reader,&writer,&sa,4096)));
        if(api_ok){hold(reader,"fixture_pipe_reader");hold(writer,"fixture_pipe_writer");}
    }else if(!strcmp(mode,"wait")){
        op=O_WAIT;need=0;wait_result=(DWORD)CALL(op,0,0,(issued=TRUE,WaitForSingleObject(events[0],0)));api_ok=wait_result==WAIT_TIMEOUT;
    }else if(!strcmp(mode,"linked")||!strcmp(mode,"process")||!strcmp(mode,"parent_section")){
        op=!strcmp(mode,"linked")?O_TOKEN_LINK:!strcmp(mode,"process")?(Op)(O_LAST+8):(Op)(O_LAST+110);
        need=!strcmp(mode,"process")?2:1;api_ok=(BOOL)CALL(op,0,0,(issued=TRUE,1));
    }else return 2;
    if(out&&strcmp(mode,"query_grant"))hold(out,"fixture_created_handle");after=C.live;
finish:
    g2_entry_pending_untracked=0;C.tail=TRUE;
    for(i=C.held_count;i>0;--i){Held*h=&C.held[i-1];if(!h->closed&&!h->issued){if(close_held(h->value))++closed;else all_closed=FALSE;}}
    expected=n+pending+need<=64;
    ok=before==n&&all_closed&&C.live==0&&!C.uncertain&&
       ((expected&&issued&&api_ok&&after==n+need&&!g2_root_trace_refused)||
        (!expected&&!issued&&!api_ok&&after==n&&g2_root_trace_refused&&g2_root_refusal_count==1&&
         g2_root_first_refused_op==(DWORD)op&&g2_root_first_refused_reason==4&&
         !strcmp(C.issue,"ROOT_API_HANDLE_RESERVATION")));
    printf("{\"state\":\"%s\",\"mode\":\"%s\",\"before\":%zu,\"pending_fixture\":%u,\"slots\":%u,"
           "\"issued\":%s,\"api_ok\":%s,\"after\":%zu,\"issue\":\"%s\",\"refused\":%s,"
           "\"refusal_op\":%lu,\"refusal_reason\":%lu,\"closed\":%zu,\"all_close_returned\":%s,"
           "\"final_live\":%zu,\"formal_starts\":0}\n",ok?"PASS_EXPECTED_BOUNDARY":"FAIL",mode,before,pending,need,
           issued?"true":"false",api_ok?"true":"false",after,C.issue,g2_root_trace_refused?"true":"false",
           g2_root_first_refused_op,g2_root_first_refused_reason,closed,all_closed?"true":"false",C.live);
    return ok?0:5;
}
