
#define wmain entry_not_used_by_issuer_receipt_control
#include "entry_candidate.c"
#undef wmain

typedef struct {const char *key; const char *old; const char *new_value;} Patch;
static unsigned check_n;
static BOOL check_parse(const char *label, char *raw, BOOL wanted)
{
    Json view;
    G2IssuerBirthEvidence got={0};
    BOOL actual = parse(&view,raw,strlen(raw),C.pt) && entry_parse_issuer_birth(&view,&got);
    if(actual != wanted) return FALSE;
    printf("{\"case\":\"%s\",\"pass\":true,\"admitted\":%s}\n",label,actual?"true":"false");
    ++check_n;
    return TRUE;
}
static BOOL control_replace(char *out, size_t cap, const char *base, const char *key, const char* replacement)
{
    const char *at=strstr(base,key);
    if(!at||strstr(at+strlen(key),key))return FALSE;
    return sprintf_s(out,cap,"%.*s%s%s",(int)(at-base),base,replacement,at+strlen(key))>0;
}
int main(void)
{
    const char *sha_a="aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa";
    const char *sha_b="bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb";
    const char *sha_c="cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc";
    char id[49], other[49], packet[4096], changed[4096];
    G2EntryIssuerWitness match={0};
    Json view;
    C.self.pid=17; C.self.created=3017;
    memset(entry_issuer.identity.id,0x17,sizeof(entry_issuer.identity.id));
    entry_issuer.identity.bytes=123;entry_issuer.identity.links=1;
    identity_text(entry_issuer.identity.id,id);
    memset(other,'a',48);other[48]=0;
    strcpy_s(admission.manifest.sha,sizeof(admission.manifest.sha),sha_a);
    strcpy_s(entry_issuer.sha,sizeof(entry_issuer.sha),sha_b);
    if(sprintf_s(packet,sizeof(packet),
      "{\"schema\":\"g2-independent-issuer-birth/1\",\"scope\":\"%s\","
      "\"original_process_handles_observed\":true,\"issuer_image_same_backing\":true,"
      "\"source_guards_held_at_entry_birth\":true,\"independent_receipt_readback\":true,"
      "\"issuer_pid\":16,\"observer_pid\":15,\"entry_pid\":17,\"issuer_created\":\"3016\","
      "\"observer_created\":\"3015\",\"entry_created\":\"3017\",\"manifest_sha256\":\"%s\","
      "\"entry_sha256\":\"%s\",\"entry_file_id\":\"%s\",\"issuer_file_id\":\"%s\",\"issuer_sha256\":\"%s\"}",
      SCENARIO,sha_a,sha_b,id,other,sha_c)<=0)return 2;
    if(!check_parse("matching_independent_fixture_claim",packet,TRUE))return 3;
    const Patch negatives[]={
        {"observer_alias","\"observer_pid\":15","\"observer_pid\":16"},
        {"wrong_entry","\"entry_pid\":17","\"entry_pid\":18"},
        {"wrong_entry_birth","\"entry_created\":\"3017\"","\"entry_created\":\"3018\""},
        {"backing_unknown","\"issuer_image_same_backing\":true","\"issuer_image_same_backing\":false"},
        {"guards_missing","\"source_guards_held_at_entry_birth\":true","\"source_guards_held_at_entry_birth\":false"},
        {"same_manifest_digest_required",sha_a,"dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd"},
        {"entry_file_id_required",id,"777777777777777777777777777777777777777777777777"}
    };
    for(size_t i=0;i<_countof(negatives);++i)
        if(!control_replace(changed,sizeof(changed),packet,negatives[i].old,negatives[i].new_value)||
           !check_parse(negatives[i].key,changed,FALSE))return 4;
    if(!parse(&view,packet,strlen(packet),C.pt)||!entry_parse_issuer_birth(&view,&issuer_birth_evidence))return 5;
    match.process=(HANDLE)(UINT_PTR)8;match.pid=16;match.created=3016;
    match.live_checked=match.file_checked=match.parent_checked=match.no_job=TRUE;
    match.observed_self_pid=17;match.observed_self_created=3017;match.observed_parent_pid=16;
    strcpy_s(match.file_id,sizeof(match.file_id),other);
    strcpy_s(match.file_sha,sizeof(match.file_sha),sha_c);
    if(!entry_matches_independently_observed_issuer(&match))return 6;
    match.file_sha[0]='f';
    if(entry_matches_independently_observed_issuer(&match))return 7;
    printf("{\"case\":\"live_pin_must_match_independent_record\",\"pass\":true,\"count\":%u}\n",check_n);
    return 0;
}
