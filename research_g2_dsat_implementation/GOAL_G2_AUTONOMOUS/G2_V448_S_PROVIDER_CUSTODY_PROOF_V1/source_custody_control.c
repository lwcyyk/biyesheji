
#include "supervisor_candidate.c"
static BOOL check_proof(const char *label, BOOL expected, BOOL approved, DWORD pid, const char *born,
                        size_t count, BOOL backing, BOOL credit, BOOL wrong_source)
{
    memset(C.issue,0,sizeof(C.issue));
    C.report_used=0;C.report_overflow=FALSE;
    appendf("{\"approved\":%s,\"supervisor_provider_custody\":{\"root_pid\":%lu,\"root_created\":\"%s\","
            "\"independent_issuer_and_root_custody_confirmed\":true,"
            "\"original_provider_guards_held_through_S_binding\":%s,\"source_read_credit_approved\":%s,"
            "\"root_file_id\":\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\","
            "\"root_sha256\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\","
            "\"ordered_provider_refs\":[",approved?"true":"false",pid,born,backing?"true":"false",credit?"true":"false");
    for(size_t i=0;i<count;++i) {
        appendf("%s{\"path\":",i?",":"");
        wide_json(g2_formal_providers[i].path);
        appendf(",\"bytes\":%llu,\"identity\":\"%s\",\"sha256\":\"%s\"}",
           (unsigned long long)g2_formal_providers[i].bytes,g2_formal_providers[i].id,
           wrong_source&&i==0?"cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc":
           g2_formal_providers[i].sha256);
    }
    appendf("]}}");
    if(C.report_overflow||!parse(&C.dj,C.report,C.report_used,C.dt)||
       supervisor_source_custody_qualified()!=expected||g2_s_issuer_actual_verified!=expected)
        return FALSE;
    printf("{\"case\":\"%s\",\"pass\":true,\"custody_predicate\":%s}\n",label,expected?"true":"false");
    return TRUE;
}
int main(void)
{
    char manifest[]="{\"approved\":true,\"root_immutable_file_id\":"
        "\"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa\","
        "\"root_entry\":{\"sha256\":\"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb\"}}";
    if(!parse(&C.mj,manifest,strlen(manifest),C.mt))return 2;
    RB.parent=(HANDLE)(UINT_PTR)7;RB.verified=TRUE;RB.expected_pid=20;RB.expected_created=3020;
    g2_s_provider_bound=TRUE;
    if(!check_proof("observed_source_vector_matches",TRUE,TRUE,20,"3020",11,TRUE,TRUE,FALSE)||
       !check_proof("unapproved_proof",FALSE,FALSE,20,"3020",11,TRUE,TRUE,FALSE)||
       !check_proof("other_root_process",FALSE,TRUE,21,"3020",11,TRUE,TRUE,FALSE)||
       !check_proof("other_root_birth",FALSE,TRUE,20,"3021",11,TRUE,TRUE,FALSE)||
       !check_proof("missing_provider",FALSE,TRUE,20,"3020",10,TRUE,TRUE,FALSE)||
       !check_proof("guards_not_observed",FALSE,TRUE,20,"3020",11,FALSE,TRUE,FALSE)||
       !check_proof("credit_unapproved",FALSE,TRUE,20,"3020",11,TRUE,FALSE,FALSE)||
       !check_proof("wrong_provider_digest",FALSE,TRUE,20,"3020",11,TRUE,TRUE,TRUE))
        return 3;
    return 0;
}
