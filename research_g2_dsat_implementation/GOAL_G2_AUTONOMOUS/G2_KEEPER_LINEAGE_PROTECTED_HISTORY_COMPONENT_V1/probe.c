#include "entry_contract_candidate.c"

#define ROOT_RECEIPT RESEARCH_PATH L"\\G2_ORIGIN_COMPONENT_V15_ROOT\\ROOT_RECEIPT.json"
#define S_RECEIPT RESEARCH_PATH L"\\G2_ORIGIN_COMPONENT_V15_S\\supervisor_receipt.json"
#define ROOT_SHA "0ead7693cf537facb6811a597b97eac9a2d18eea94ae454d79edb42b02c81256"
#define S_SHA "f02a8d99fbce50a76a05fb2bcf31501b4b42db786187d056e1ca72a4934e4b13"

int main(void)
{
    HANDLE primary=NULL,impersonation=NULL,root=NULL,supervisor=NULL;
    Identity ri={0},si={0}; G2KeeperSLineage lineage={0}; G2NativeRawKeeper keeper={0};
    G2ReceiptField before={"before_own_report",NULL,0}; Json view; int self;
    uint64_t self_pid=0,self_born=0; DWORD root_mask=0,s_mask=0;
    char root_sha[65],s_sha[65]; BOOL root_acl=FALSE,s_acl=FALSE,self_match=FALSE;
    BOOL historical_rejected=FALSE,ends=FALSE,closed=FALSE,root_new_contract=FALSE,ok=FALSE;
    keeper.root_pid=25068;keeper.root_created=134404153965669301ULL;
    keeper.root_exited=134404153967570894ULL;keeper.root_exit=0;
    if(!g2_chain_open_meter(131072,64))return 2;
    if(!CALL(O_TOKEN_OPEN,0,0,OpenProcessToken((HANDLE)(LONG_PTR)-1,TOKEN_QUERY|TOKEN_DUPLICATE,&primary)))return 3;
    hold(primary,"history_primary_token");
    if(!CALL(O_TOKEN_DUP,0,0,DuplicateTokenEx(primary,TOKEN_QUERY|TOKEN_IMPERSONATE,NULL,
                     SecurityImpersonation,TokenImpersonation,&impersonation)))return 4;
    C.ordinary=hold(impersonation,"history_ordinary_token");
    root=open_file(ROOT_RECEIPT,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);
    if(!root||!file_identity(root,ROOT_RECEIPT,&ri,FALSE)||ri.bytes!=12508||ri.links!=1)goto done;
    root_acl=acl_read_only(root,TRUE,&root_mask);
    if(!root_acl||!hash_handle(root,&ri,root_sha,C.report,sizeof(C.report))||strcmp(root_sha,ROOT_SHA))goto done;
    root_new_contract=g2_validate_root_trace_receipt(C.report,(size_t)ri.bytes);
    if(root_new_contract||!g2_lineage_root(&keeper,C.report,(size_t)ri.bytes,&lineage))goto done;
    supervisor=open_file(S_RECEIPT,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);
    if(!supervisor||!file_identity(supervisor,S_RECEIPT,&si,FALSE)||si.bytes!=62129||si.links!=1)goto done;
    s_acl=acl_read_only(supervisor,TRUE,&s_mask);
    if(!s_acl||!hash_handle(supervisor,&si,s_sha,C.report,sizeof(C.report))||strcmp(s_sha,S_SHA))goto done;
    if(!g2_receipt_capture(C.report,(size_t)si.bytes,&before,1)||!g2_receipt_parse(&before,&view)||
       (self=member(&view,0,"self"))<0||view.tokens[self].type!=JT_OBJECT||
       !number_member(&view,self,"pid",&self_pid)||!g2_lineage_time(&view,self,"created",&self_born))goto done;
    self_match=self_pid==lineage.pid&&self_born==lineage.born;
    historical_rejected=!g2_lineage_supervisor(&keeper,C.report,(size_t)si.bytes,&lineage);
    ends=same_file_end(root,&ri)&&same_file_end(supervisor,&si);
    ok=self_match&&historical_rejected&&ends;
done:
    C.tail=TRUE;closed=release_all();
    printf("{\"state\":\"%s\",\"root_acl\":%s,\"S_acl\":%s,\"root_mask\":%lu,\"S_mask\":%lu,"
           "\"root_bytes\":%lld,\"S_bytes\":%lld,\"root_pid\":%lu,\"S_pid\":%llu,"
           "\"S_created\":\"%llu\",\"self_matches_root\":%s,\"historical_no_P_rejected\":%s,"
           "\"root_new_contract\":%s,\"both_same_file_end\":%s,\"source_requests\":%llu,"
           "\"metadata_requests\":%llu,\"work_calls\":%llu,\"tail_calls\":%llu,\"closed\":%s,\"live\":%zu,\"formal_starts\":0}\n",
           ok&&closed&&C.live==0?"PASS_PROTECTED_HISTORY_IDENTITY_ONLY":"FAIL",
           root_acl?"true":"false",s_acl?"true":"false",root_mask,s_mask,
           (long long)ri.bytes,(long long)si.bytes,keeper.root_pid,(unsigned long long)lineage.pid,
           (unsigned long long)lineage.born,self_match?"true":"false",historical_rejected?"true":"false",
           root_new_contract?"true":"false",ends?"true":"false",(unsigned long long)C.source_read_requests,
           (unsigned long long)(C.read_requests-C.source_read_requests),(unsigned long long)C.work_calls,
           (unsigned long long)C.tail_calls,closed?"true":"false",C.live);
    return ok&&closed&&C.live==0?0:5;
}
