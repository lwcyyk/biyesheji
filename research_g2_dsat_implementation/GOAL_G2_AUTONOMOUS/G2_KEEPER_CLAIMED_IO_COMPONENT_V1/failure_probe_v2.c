#define UNICODE
#define _UNICODE
#include <windows.h>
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

int main(int argc,char **argv)
{
    static const char wrong[]="cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc";
    G2KeeperReceiptEvidence evidence={0}; const char *root_sha=expected_image;
    BOOL accepted=FALSE,closed,setup=FALSE; unsigned int issued=0;
    if(argc!=2||!g2_chain_open_meter(1048576,64))return 2;
    if(!prepare())goto finish;
    setup=TRUE;
    if(!strcmp(argv[1],"wrong_attempt"))strcpy_s(holder.attempt,sizeof(holder.attempt),wrong);
    else if(!strcmp(argv[1],"wrong_root_sha"))root_sha=wrong;
    else goto finish;
    issued=1;
    accepted=g2_keeper_join_claimed_receipts(&holder,root_sha,expected_image,&evidence);
finish:
    C.tail=TRUE;closed=release_all();
    printf("{\"state\":\"%s\",\"mode\":\"%s\",\"setup\":%s,\"join_issued\":%u,\"accepted\":%s,"
           "\"acl_check\":\"TEST_STUB_ONLY\",\"acl_stub_calls\":%u,\"source_requests\":%llu,"
           "\"metadata_requests\":%llu,\"work_calls\":%llu,\"tail_calls\":%llu,\"closed\":%s,"
           "\"live\":%zu,\"issue\":\"%s\",\"formal_starts\":0}\n",
           setup&&issued&&!accepted&&!evidence.joined&&closed&&C.live==0?"PASS_EXPECTED_REJECTION":"FAIL",
           argc==2?argv[1]:"INVALID",setup?"true":"false",issued,accepted?"true":"false",fixture_acl_calls,
           (unsigned long long)C.source_read_requests,(unsigned long long)(C.read_requests-C.source_read_requests),
           (unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,closed?"true":"false",C.live,C.issue);
    return setup&&issued&&!accepted&&!evidence.joined&&closed&&C.live==0?0:5;
}
