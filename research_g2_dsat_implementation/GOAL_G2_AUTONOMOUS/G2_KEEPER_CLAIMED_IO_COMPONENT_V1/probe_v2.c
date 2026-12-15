#define UNICODE
#define _UNICODE
#include <windows.h>
/* Test-only substitution: no ACL qualification is claimed by this fixture. */
static unsigned int fixture_acl_calls;
static BOOL g2_fixture_acl_only(HANDLE h,BOOL protected_required,DWORD *mask)
{
    (void)protected_required;
    if(mask)*mask=0;
    ++fixture_acl_calls;
    return h!=NULL && h!=INVALID_HANDLE_VALUE;
}
#define main prior_fixture_main
#include "prior_fixture.c"
#undef main

static BOOL write_new(const wchar_t *path,const BYTE *body,size_t bytes,Identity *id)
{
    HANDLE file;
    if(bytes>MAXDWORD)return FALSE;
    file=open_file(path,GENERIC_READ|GENERIC_WRITE|READ_CONTROL,FILE_SHARE_READ,
                   CREATE_NEW,FALSE,FALSE,NULL);
    if(!file||!write_bytes(file,body,(DWORD)bytes)||
       !CALL(O_FLUSH,0,0,FlushFileBuffers(file))||!file_identity(file,path,id,FALSE)||
       id->bytes!=(LONGLONG)bytes||id->links!=1||!same_file_end(file,id)||!close_held(file))return FALSE;
    return TRUE;
}

static BOOL create_report_and_claim(const wchar_t *path)
{
    wchar_t claim_path[PATH_CAP]; Identity id={0},claim_id={0};
    char digest[65],claim[G2_READBACK_CLAIM_CAP]; int length;
    if(!C.report_used||!g2_readback_claim_path(claim_path,path))return FALSE;
    hash_memory(C.report,C.report_used,digest);
    if(!write_new(path,(const BYTE *)C.report,C.report_used,&id))return FALSE;
    length=g2_readback_claim(claim,expected_attempt,&id,digest);
    return length>0&&write_new(claim_path,(const BYTE *)claim,(size_t)length,&claim_id);
}

int main(void)
{
    const wchar_t root_path[]=RESEARCH_PATH L"\\G2_KEEPER_CLAIMED_IO_COMPONENT_V1\\files\\ROOT_RECEIPT.json";
    const wchar_t s_path[]=RESEARCH_PATH L"\\G2_KEEPER_CLAIMED_IO_COMPONENT_V1\\files\\supervisor_receipt.json";
    const char old_child[]="\"child\":{\"pid\":102,\"created\":\"103\"";
    const char new_child[]="\"child\":{\"pid\":104,\"created\":\"105\"";
    char *child; G2KeeperReceiptEvidence evidence={0}; BOOL joined=FALSE,closed;
    if(!g2_chain_open_meter(1048576,64))return 2;
    C.write_cap=1048576;
    if(!prepare()||!make_wire(TRUE,0)||!create_report_and_claim(root_path)||!make_wire(FALSE,0))goto finish;
    child=strstr(C.report,old_child);
    if(!child||sizeof(old_child)!=sizeof(new_child)||!C.report_used||C.report[C.report_used-1]!='}')goto finish;
    memcpy(child,new_child,sizeof(old_child)-1);--C.report_used;
    appendf(",\"before_own_report\":{\"self\":{\"pid\":102,\"created\":\"103\"}}}");
    if(C.report_overflow||!create_report_and_claim(s_path))goto finish;
    joined=g2_keeper_join_claimed_receipts(&holder,expected_image,expected_image,&evidence);
finish:
    C.tail=TRUE;closed=release_all();
    printf("{\"state\":\"%s\",\"joined\":%s,\"acl_check\":\"TEST_STUB_ONLY\",\"acl_stub_calls\":%u,"
           "\"root_sha\":\"%s\",\"S_sha\":\"%s\",\"source_requests\":%llu,\"metadata_requests\":%llu,"
           "\"write_requests\":%llu,\"work_calls\":%llu,\"tail_calls\":%llu,\"closed\":%s,\"live\":%zu,"
           "\"formal_starts\":0,\"issue\":\"%s\"}\n",
           joined&&evidence.joined&&fixture_acl_calls==4&&closed&&C.live==0?"PASS_SYNTHETIC_CLAIMED_IO":"FAIL",
           joined&&evidence.joined?"true":"false",fixture_acl_calls,evidence.sha[0],evidence.sha[1],
           (unsigned long long)C.source_read_requests,(unsigned long long)(C.read_requests-C.source_read_requests),
           (unsigned long long)C.write_requests,(unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,
           closed?"true":"false",C.live,C.issue);
    return joined&&evidence.joined&&fixture_acl_calls==4&&closed&&C.live==0?0:5;
}
