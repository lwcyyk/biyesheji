#define main prior_fixture_main
#include "prior_fixture.c"
#undef main

static const char root_ok[] = "{\"S\":{\"pid\":102,\"created\":\"103\",\"exited\":\"119\"}}";
static const char s_ok[] = "{\"before_own_report\":{\"self\":{\"pid\":102,\"created\":\"103\"}},\"child\":{\"pid\":104,\"created\":\"105\",\"exited\":\"118\"}}";
static const char *const bad_s[] = {
 "{\"child\":{\"pid\":104,\"created\":\"105\",\"exited\":\"118\"}}",
 "{\"before_own_report\":{\"self\":{\"pid\":102,\"created\":\"103\"}},\"child\":{\"pid\":102,\"created\":\"103\",\"exited\":\"118\"}}",
 "{\"before_own_report\":{\"self\":{\"pid\":103,\"created\":\"103\"}},\"child\":{\"pid\":104,\"created\":\"105\",\"exited\":\"118\"}}",
 "{\"before_own_report\":{\"self\":{\"pid\":102,\"created\":\"104\"}},\"child\":{\"pid\":104,\"created\":\"105\",\"exited\":\"118\"}}",
 "{\"before_own_report\":{\"self\":{\"pid\":102,\"created\":\"103\"}},\"child\":{\"pid\":100,\"created\":\"105\",\"exited\":\"118\"}}",
 "{\"before_own_report\":{\"self\":{\"pid\":102,\"created\":\"103\"}},\"child\":{\"pid\":104,\"created\":\"102\",\"exited\":\"118\"}}",
 "{\"before_own_report\":{\"self\":{\"pid\":102,\"created\":\"103\"}},\"child\":{\"pid\":104,\"created\":\"105\",\"exited\":\"120\"}}",
 "{\"before_own_report\":{\"self\":{\"pid\":102,\"created\":\"103\"}},\"child\":{\"pid\":104,\"created\":\"106\",\"exited\":\"105\"}}",
 "{\"before_own_report\":{\"self\":{\"pid\":0,\"created\":\"103\"}},\"child\":{\"pid\":104,\"created\":\"105\",\"exited\":\"118\"}}",
 "{\"before_own_report\":{\"self\":{\"pid\":102,\"created\":\"103\"}},\"child\":{\"pid\":104,\"created\":\"105\",\"exited\":\"118\"},\"child\":{}}"
};

int main(void)
{
    G2KeeperSLineage line = {0};
    unsigned int previous_positive=0, previous_rejected=0, rejected=0;
    size_t i; BOOL ok=TRUE, closed, full_pair=FALSE;
    char *child;
    const char old_child[]="\"child\":{\"pid\":102,\"created\":\"103\"";
    const char new_child[]="\"child\":{\"pid\":104,\"created\":\"105\"";
    if (!g2_chain_open_meter(0, 12)) return 2;
    if (!exercise(&previous_positive,&previous_rejected)) ok=FALSE;
    if (!make_wire(TRUE,0) || !g2_lineage_root(&holder,C.report,C.report_used,&line)) ok=FALSE;
    if (!make_wire(FALSE,0) || g2_lineage_supervisor(&holder,C.report,C.report_used,&line)) ok=FALSE;
    if (!g2_lineage_supervisor(&holder,s_ok,sizeof(s_ok)-1,&line)) ok=FALSE;
    for (i=0;i<_countof(bad_s);++i) {
        if (g2_lineage_supervisor(&holder,bad_s[i],strlen(bad_s[i]),&line)) ok=FALSE;
        else ++rejected;
    }
    ZeroMemory(&line,sizeof(line));
    if (!g2_lineage_root(&holder,root_ok,sizeof(root_ok)-1,&line) ||
        !g2_lineage_supervisor(&holder,s_ok,sizeof(s_ok)-1,&line)) ok=FALSE;
    /* Exercise the old complete wire parser and four-lane join with a
       corrected S/P identity pair and S's actual self-report shape. */
    ZeroMemory(&line,sizeof(line));
    ZeroMemory(snapshots,sizeof(snapshots));
    if (make_wire(TRUE,0) && g2_validate_root_trace_receipt(C.report,C.report_used) &&
        g2_keeper_parse_role_receipt(&holder,TRUE,expected_image,C.report,C.report_used,snapshots) &&
        g2_lineage_root(&holder,C.report,C.report_used,&line) && make_wire(FALSE,0)) {
        child=strstr(C.report,old_child);
        if (child && sizeof(old_child)==sizeof(new_child) && C.report_used &&
            C.report[C.report_used-1]=='}') {
            memcpy(child,new_child,sizeof(old_child)-1);
            --C.report_used;
            appendf(",\"before_own_report\":{\"self\":{\"pid\":102,\"created\":\"103\"}}}");
            full_pair=!C.report_overflow &&
                g2_keeper_parse_role_receipt(&holder,FALSE,expected_image,C.report,C.report_used,snapshots+2) &&
                g2_lineage_supervisor(&holder,C.report,C.report_used,&line) &&
                g2_keeper_join_inner(&holder,snapshots);
        }
    }
    if (!full_pair) ok=FALSE;
    closed=release_all();
    printf("{\"passed\":%s,\"old_positive\":%u,\"old_rejected\":%u,"
           "\"old_lineage_rejected\":true,\"lineage_positive\":1,\"lineage_rejected\":%u,\"full_pair_joined\":%s,"
           "\"body_reads\":%llu,\"formal_starts\":0,\"live\":%zu}\n",
           ok&&closed?"true":"false",previous_positive,previous_rejected,rejected,full_pair?"true":"false",
           (unsigned long long)C.source_read_requests,C.live);
    return ok&&closed&&rejected==_countof(bad_s)?0:1;
}
