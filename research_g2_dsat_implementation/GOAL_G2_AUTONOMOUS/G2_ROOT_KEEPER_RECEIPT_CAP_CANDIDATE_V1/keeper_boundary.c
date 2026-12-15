#include "entry_cap_candidate.c"

_Static_assert(G2_ROOT_RECEIPT_CAP==131072U,"root cap mismatch");

int main(int argc,char **argv)
{
 Identity id={0};HANDLE file=NULL;BOOL exact,accepted,closed;char digest[65],expected[65];size_t i;
 const wchar_t *path;
 if(argc!=2||(strcmp(argv[1],"exact")&&strcmp(argv[1],"over")))return 2;
 exact=!strcmp(argv[1],"exact");
 id.links=1;
 if(g2_keeper_receipt_length_valid(NULL,G2_ROOT_RECEIPT_CAP)||g2_keeper_receipt_length_valid(&id,G2_ROOT_RECEIPT_CAP))return 3;
 id.bytes=-1;if(g2_keeper_receipt_length_valid(&id,G2_ROOT_RECEIPT_CAP))return 3;
 id.bytes=1;if(!g2_keeper_receipt_length_valid(&id,G2_ROOT_RECEIPT_CAP))return 3;
 id.bytes=131072;if(!g2_keeper_receipt_length_valid(&id,G2_ROOT_RECEIPT_CAP))return 3;
 id.bytes=131073;if(g2_keeper_receipt_length_valid(&id,G2_ROOT_RECEIPT_CAP))return 3;
 id.bytes=1;id.links=2;if(g2_keeper_receipt_length_valid(&id,G2_ROOT_RECEIPT_CAP))return 3;
 if(!g2_chain_open_meter(SOURCE_CAP,64))return 4;
 path=exact?RESEARCH_PATH L"\\G2_ROOT_KEEPER_RECEIPT_CAP_CANDIDATE_V1\\fixtures\\exact.raw":
            RESEARCH_PATH L"\\G2_ROOT_KEEPER_RECEIPT_CAP_CANDIDATE_V1\\fixtures\\over.raw";
 file=open_file(path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);
 if(!file||!file_identity(file,path,&id,FALSE))return 5;
 accepted=g2_keeper_receipt_length_valid(&id,G2_ROOT_RECEIPT_CAP);
 if(exact){
  if(!accepted||!hash_handle(file,&id,digest,C.report,sizeof(C.report)))return 6;
  for(i=0;i<(size_t)id.bytes;++i)if(C.report[i]!='A')return 7;
  hash_memory(C.report,(size_t)id.bytes,expected);if(strcmp(digest,expected))return 8;
 }else if(accepted)return 9;
 C.tail=TRUE;closed=release_all();
 printf("{\"state\":\"%s\",\"accepted\":%s,\"length\":%llu,\"source_requests\":%llu,"
        "\"closed\":%s,\"live\":%zu,\"formal_starts\":0}\n",
        closed&&C.live==0&&C.source_read_requests==(exact?131073ULL:0ULL)?"PASS":"FAIL",
        accepted?"true":"false",(unsigned long long)id.bytes,(unsigned long long)C.source_read_requests,
        closed?"true":"false",C.live);
 return closed&&C.live==0&&C.source_read_requests==(exact?131073ULL:0ULL)?0:10;
}
