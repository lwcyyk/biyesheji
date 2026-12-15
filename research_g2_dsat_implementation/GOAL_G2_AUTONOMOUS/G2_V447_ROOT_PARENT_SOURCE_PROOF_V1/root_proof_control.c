
#include "root_candidate.c"
static BOOL parse_proof(const char *label, char *raw, BOOL positive)
{
    BOOL found;
    memset(C.issue,0,sizeof(C.issue));
    if(!parse(&C.dj,raw,strlen(raw),C.dt))return FALSE;
    found = root_bind_native_parent_proof();
    if(found!=positive || root_parent_issuer_qualified!=positive || root_parent_memory_qualified!=positive)
        return FALSE;
    if(positive ? (root_parent_image_extent!=1470464 || root_parent_admitted_extent!=1572864) :
       (root_parent_image_extent!=0 || root_parent_admitted_extent!=0))return FALSE;
    printf("{\"case\":\"%s\",\"pass\":true,\"mapped\":false,\"source_bind_predicate\":%s}\n",
        label,positive?"true":"false");
    return TRUE;
}
typedef struct {const char *label,*from,*to;} Edit;
int main(void)
{
    const char *digest="aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa";
    const char *id="bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb";
    char manifest[512], proof[2048], mutated[2048];
    const Edit edits[]={
       {"unapproved","\"approved\":true","\"approved\":false"},
       {"wrong_birth","\"entry_created\":\"3011\"","\"entry_created\":\"3012\""},
       {"wrong_pid","\"entry_pid\":11","\"entry_pid\":12"},
       {"missing_holder","\"original_source_guard_transferred\":true","\"original_source_guard_transferred\":false"},
       {"missing_authority","\"independent_entry_authority_bound\":true","\"independent_entry_authority_bound\":false"},
       {"not_enough_mapping_reserve","\"approved_mapping_extent_bytes\":1572864","\"approved_mapping_extent_bytes\":1470463"},
       {"not_a_page_extent","\"expected_image_extent_bytes\":1470464","\"expected_image_extent_bytes\":1470465"},
       {"wrong_file_id","bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb","cccccccccccccccccccccccccccccccccccccccccccccccc"}
    };
    RB.parent=(HANDLE)(UINT_PTR)8;
    RB.expected_pid=11; RB.expected_created=3011; root_birth_verified=TRUE;
    if(sprintf_s(manifest,sizeof(manifest),"{\"native_entry\":{\"bytes\":251904,\"identity\":\"%s\",\"sha256\":\"%s\"}}",id,digest)<=0||
       !parse(&C.mj,manifest,strlen(manifest),C.mt))return 2;
    if(sprintf_s(proof,sizeof(proof),"{\"approved\":true,\"ROOT_runtime_memory_contract_qualified\":true,"
       "\"parent_entry_source\":{\"independent_entry_authority_bound\":true,\"original_source_guard_transferred\":true,"
       "\"entry_pid\":11,\"entry_created\":\"3011\",\"file_bytes\":251904,\"sha256\":\"%s\",\"identity\":\"%s\","
       "\"expected_image_extent_bytes\":1470464,\"approved_mapping_extent_bytes\":1572864}}",digest,id)<=0||
       !parse_proof("matching_source_file_identity_and_reserve",proof,TRUE))return 3;
    for(size_t i=0;i<_countof(edits);++i) {
        const Edit *edit=&edits[i];const char *point=strstr(proof,edit->from);
        if(!point||sprintf_s(mutated,sizeof(mutated),"%.*s%s%s",(int)(point-proof),proof,edit->to,
                  point+strlen(edit->from))<=0||!parse_proof(edit->label,mutated,FALSE))return 4;
    }
    return 0;
}
