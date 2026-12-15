#include "entry_contract_candidate.c"

#define HISTORICAL_RECEIPT RESEARCH_PATH L"\\G2_ORIGIN_COMPONENT_V15_ROOT\\ROOT_RECEIPT.json"
#define HISTORICAL_SHA "0ead7693cf537facb6811a597b97eac9a2d18eea94ae454d79edb42b02c81256"

int main(void)
{
 HANDLE primary=NULL,impersonation=NULL,file=NULL;Identity id={0};DWORD mask=0;
 char sha[65],idtext[49];BOOL acl=FALSE,capture,accepted,closed;size_t i,found=0;
 G2ReceiptField fields[]={{"trace_guard",NULL,0},{"ROOT_image_capture_failure",NULL,0},
                          {"native_backing_returns",NULL,0}};
 if(!g2_chain_open_meter(131072,64))return 2;
 if(!CALL(O_TOKEN_OPEN,0,0,OpenProcessToken((HANDLE)(LONG_PTR)-1,TOKEN_QUERY|TOKEN_DUPLICATE,&primary)))return 3;
 hold(primary,"fixture_primary_token");
 if(!CALL(O_TOKEN_DUP,0,0,DuplicateTokenEx(primary,TOKEN_QUERY|TOKEN_IMPERSONATE,NULL,
                   SecurityImpersonation,TokenImpersonation,&impersonation)))return 4;
 C.ordinary=hold(impersonation,"fixture_ordinary_impersonation");
 file=open_file(HISTORICAL_RECEIPT,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);
 if(!file||!file_identity(file,HISTORICAL_RECEIPT,&id,FALSE)||id.bytes!=12508||id.links!=1)return 5;
 acl=acl_read_only(file,TRUE,&mask);
 if(!acl||!hash_handle(file,&id,sha,C.report,sizeof(C.report))||strcmp(sha,HISTORICAL_SHA)||!same_file_end(file,&id))return 6;
 capture=g2_receipt_capture(C.report,(size_t)id.bytes,fields,_countof(fields));
 for(i=0;i<_countof(fields);++i)if(fields[i].body)++found;
 accepted=g2_validate_root_trace_receipt(C.report,(size_t)id.bytes);
 identity_text(id.id,idtext);C.tail=TRUE;closed=release_all();
 printf("{\"state\":\"%s\",\"bytes\":%llu,\"identity\":\"%s\",\"sha256\":\"%s\","
        "\"protected_acl\":%s,\"ordinary_mask\":%lu,\"required_fields_found\":%zu,"
        "\"capture\":%s,\"accepted\":%s,\"source_requests\":%llu,\"metadata_requests\":%llu,"
        "\"work_calls\":%llu,\"tail_calls\":%llu,\"closed\":%s,\"live\":%zu,\"formal_starts\":0}\n",
        acl&&!capture&&!accepted&&!found&&closed&&C.live==0?"PASS_LEGACY_REJECTED":"FAIL",
        (unsigned long long)id.bytes,idtext,sha,acl?"true":"false",mask,found,capture?"true":"false",
        accepted?"true":"false",(unsigned long long)C.source_read_requests,
        (unsigned long long)(C.read_requests-C.source_read_requests),(unsigned long long)C.work_calls,
        (unsigned long long)C.tail_calls,closed?"true":"false",C.live);
 return acl&&!capture&&!accepted&&!found&&closed&&C.live==0?0:7;
}
