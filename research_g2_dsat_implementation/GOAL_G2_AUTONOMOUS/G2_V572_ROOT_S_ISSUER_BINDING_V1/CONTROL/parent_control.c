#include "../S/supervisor_candidate_embedded.c"

static void clear_expected_issue(void)
{
    C.issue[0]=0;
    C.issue_error=0;
}

int wmain(int argc,wchar_t **argv)
{
    uint64_t pid=0,created=0,value=0;
    HANDLE parent=NULL;
    FILETIME born={0},ended={0},kernel={0},user={0};
    DWORD rights=0;
    uint64_t before=0,normal=0,bad_birth=0,bad_parent=0;
    BOOL accepted=FALSE,birth_refused=FALSE,parent_refused=FALSE,missing=FALSE,closed;
    if(argc!=5 || !root_decimal(argv[1],&pid) || pid>=MAXDWORD ||
       !root_decimal(argv[2],&created) || !root_decimal(argv[3],&value) ||
       !g2_chain_open_meter(0,16))return 2;
    parent=(HANDLE)(UINT_PTR)value;
    if(!root_query_handle(parent,PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE,&rights) ||
       !hold(parent,"metadata_parent_original_query"))return 2;
    C.self.pid=(DWORD)CALL(O_PID,sizeof(DWORD),0,GetProcessId((HANDLE)(LONG_PTR)-1));
    if(!CALL(O_TIMES,32,0,GetProcessTimes((HANDLE)(LONG_PTR)-1,&born,&ended,&kernel,&user)) ||
       ft64(ended))return 2;
    C.self.created=ft64(born);
    before=C.work_calls;
    accepted=g2_issuer_actual_parent(parent,(DWORD)pid,created,argv[4]);
    normal=C.work_calls-before;
    if(!accepted)goto finish;
    before=C.work_calls;
    birth_refused=!g2_issuer_actual_parent(parent,(DWORD)pid,created+1,argv[4]) &&
        !strcmp(C.issue,"ISSUER_ROLE_PARENT_INSTANCE");
    bad_birth=C.work_calls-before;
    if(!birth_refused)goto finish;
    clear_expected_issue();
    before=C.work_calls;
    parent_refused=!g2_issuer_actual_parent(parent,(DWORD)pid+1,created,argv[4]) &&
        !strcmp(C.issue,"ISSUER_ROLE_ACTUAL_PARENT");
    bad_parent=C.work_calls-before;
    if(!parent_refused)goto finish;
    clear_expected_issue();
    before=C.work_calls;
    missing=!supervisor_qualify_writer_source() &&
        !strcmp(C.issue,"S_ISSUER_PARENT_PATH_UNQUALIFIED") &&
        !g2_receipt_exclusive_writer_qualified &&
        !supervisor_issuer_source.verified && C.work_calls==before;
    if(!missing)goto finish;
    clear_expected_issue();
finish:
    closed=release_all();
    printf("{\"state\":\"%s\",\"self_pid\":%lu,\"self_created\":\"%llu\","
        "\"parent_pid\":%lu,\"parent_created\":\"%llu\",\"actual_parent_accepted\":%s,"
        "\"wrong_parent_birth_refused\":%s,\"wrong_parent_pid_refused\":%s,"
        "\"missing_full_authority_refused\":%s,\"normal_selected_calls\":%llu,"
        "\"wrong_birth_selected_calls\":%llu,\"wrong_pid_selected_calls\":%llu,"
        "\"work_calls\":%llu,\"tail_calls\":%llu,\"known_handles_closed\":%s,"
        "\"formal_starts\":0}\n",
        accepted&&birth_refused&&parent_refused&&missing&&closed?
            "PASS_ACTUAL_PARENT_AND_PRESERVED_FULL_AUTHORITY_GUARD":"CONTROL_UNCONFIRMED",
        C.self.pid,(unsigned long long)C.self.created,(DWORD)pid,(unsigned long long)created,
        accepted?"true":"false",birth_refused?"true":"false",parent_refused?"true":"false",
        missing?"true":"false",(unsigned long long)normal,(unsigned long long)bad_birth,
        (unsigned long long)bad_parent,(unsigned long long)C.work_calls,
        (unsigned long long)C.tail_calls,closed?"true":"false");
    return accepted&&birth_refused&&parent_refused&&missing&&closed&&fflush(stdout)==0?0:2;
}
