/* Native wire parser test. File metadata comes from the retained V8 component.
   Role identities and terminal status in the constructed JSON are fixtures. */
#include "entry_contract_candidate.c"

static G2NativeRawKeeper holder;
static Sink sample[6];
static G2ExternalRawSnapshot snapshots[4];
static const char expected_image[] = "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb";
static const char expected_attempt[] = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa";
static size_t largest_wire;

static BOOL prepare(void)
{
    size_t i;
    holder.lanes = sample;
    holder.root_pid = 100;
    holder.root_created = 101;
    holder.root_exited = 120;
    holder.all_sealed = TRUE;
    strcpy_s(holder.attempt, sizeof(holder.attempt), expected_attempt);
    for (i = 0; i < _countof(sample); ++i) {
        Sink *lane = &sample[i];
        HANDLE h;
        if (swprintf_s(lane->path, PATH_CAP,
              RESEARCH_PATH L"\\G2_EXTERNAL_RAW_KEEPER_BUILD_V8\\restricted\\lane-%zu.raw", i) <= 0)
            return FALSE;
        h = open_file(lane->path, FILE_READ_ATTRIBUTES | READ_CONTROL, FILE_SHARE_READ,
                      OPEN_EXISTING, FALSE, FALSE, NULL);
        if (!h || !file_identity(h, lane->path, &lane->final_id, FALSE) || !close_held(h))
            return FALSE;
        lane->initial = lane->final_id;
        lane->initial.bytes = 0;
        lane->cap = i == 0 ? 0 : 64;
        lane->finalized = lane->eof = TRUE;
        /* Hash flag in this fixture is only the syntactic upstream seal input.
           Actual sealed raw digests remain in the original V8 receipt. */
        strcpy_s(lane->sha, sizeof(lane->sha), expected_image);
    }
    return TRUE;
}

static void begin_wire(BOOL root, unsigned int fault)
{
    const char *schema = root ? "g2-native-outer-original-S-receipt/1" :
                               "g2-native-Win32-supervisor-receipt/1";
    const char *status = root ? "ROOT_EXPECTATIONS_COLLECTED_PENDING_EXTERNAL_ACCEPTANCE" :
                               "LOCAL_EXPECTATIONS_COLLECTED";
    appendf("{\"schema\":\"%s\",\"%s\":\"%s\",\"issue\":\"\",\"manifest_sha256\":\"%s\","
             "\"%s\":\"%s\",", schema, root ? "state" : "status", status,
             fault == 1 ? expected_image : expected_attempt,
             root ? "root_source_sha256" : "supervisor_sha256",
             fault == 5 ? expected_attempt : expected_image);
    if (fault == 3)
        appendf("\"manifest_sha256\":\"%s\",", expected_attempt);
    if (!root)
        appendf("\"scope\":\"FORMAL_NATIVE\",");
    appendf("\"%s\":{\"pid\":100,\"created\":\"%u\",\"verified\":true,\"inspect_only\":false},"
            "\"%s\":{\"pid\":102,\"created\":\"103\",\"exited\":\"%u\",\"exit\":0,\"terminal\":true,"
            "\"original_handle\":true,\"same_original_handle\":true,\"create_issued\":true,\"resumed\":true},"
            "\"%s\":{\"active\":%u,\"total\":%u},\"%s\":[",
             root ? "ROOT" : "ROOT_binding", fault == 2 ? 102u : 101u,
             root ? "S" : "child", fault == 8 ? 121u : 119u, root ? "Y" : "guardian",
             root ? 1u : 0u, root ? 6u : 4u, root ? "raw_S_streams" : "raw_streams");
}

static BOOL make_wire(BOOL root, unsigned int fault)
{
    size_t index;
    C.report_used = 0;
    C.report_overflow = FALSE;
    begin_wire(root, fault);
    for (index = 0; index < 2; ++index) {
        const Sink *lane = &sample[(root ? 2 : 4) + index];
        char id[49];
        G2ExternalRawSnapshot pending = {0};
        identity_text(lane->initial.id, id);
        if (fault == 9 && index == 0)
            id[0] = '0';
        pending.file = lane->final_id;
        pending.writer_terminal = fault != 10;
        strcpy_s(pending.attempt, sizeof(pending.attempt), expected_attempt);
        appendf("%s{\"path\":", index ? "," : "");
        wide_json(lane->path);
        appendf(",\"identity\":\"%s\",\"bytes\":%lld,\"cap\":%lu,\"sha256\":\"\","
                "\"finalized\":%s,\"eof\":false", id,
                 (long long)(lane->final_id.bytes - (fault == 6 && index == 0 ? 1 : 0)),
                 lane->cap, fault == 4 ? "true" : "false");
        g2_raw_snapshot_json(&pending);
        appendf("}");
    }
    appendf("]");
    if(root){
        appendf(",\"trace_guard\":{\"limit\":704,\"backing_limit\":18,\"backing_count\":2,"
                "\"refused\":%s,\"first_op\":0,\"phase\":0,\"reason\":0,\"count\":0,\"overflow\":false},"
                "\"ROOT_image_capture_failure\":%s,\"native_backing_returns\":{\"source_op\":68,\"parent_op\":179,"
                "\"rows\":[[68,0,2,\"0\",0,\"1\",\"2\",\"0\",0],[179,0,%u,\"0\",0,\"3\",\"4\",\"0\",%u]]}",
                fault==11?"true":"false",fault==12?"{}":"null",fault==15?1U:2U,fault==13?3221225684U:0U);
        if(fault==14)appendf(",\"trace_guard\":{}");
    }
    if (fault == 7) {
        appendf(",\"ignored\":[0,]}");
    } else {
        appendf(",\"ignored\":\"");
        if (C.report_overflow || C.report_used + 72003 >= sizeof(C.report))
            return FALSE;
        memset(C.report + C.report_used, 'a', 72000);
        C.report_used += 72000;
        appendf("\"}");
    }
    if (C.report_used > largest_wire)
        largest_wire = C.report_used;
    return !C.report_overflow;
}

static BOOL exercise(unsigned int *positive, unsigned int *rejected)
{
    unsigned int role, fault;
    if (!prepare())
        return FALSE;
    for (role = 0; role < 2; ++role) {
        BOOL root = role == 0;
        G2ExternalRawSnapshot *pair = snapshots + 2 * role;
        if (!make_wire(root, 0) ||
            (root && !g2_validate_root_trace_receipt(C.report,C.report_used)) ||
            !g2_keeper_parse_role_receipt(&holder, root, expected_image, C.report, C.report_used, pair))
            return FALSE;
        (*positive)++;
    }
    if (!g2_keeper_join_inner(&holder, snapshots))
        return FALSE;
    for (role = 0; role < 2; ++role) {
        for (fault = 1; fault <= (role==0?15U:10U); ++fault) {
            G2ExternalRawSnapshot result[2] = {0};
            if (!make_wire(role == 0, fault))return FALSE;
            if (role==0) {
                if(g2_validate_root_trace_receipt(C.report,C.report_used) &&
                   g2_keeper_parse_role_receipt(&holder,TRUE,expected_image,C.report,C.report_used,result))return FALSE;
            } else if(g2_keeper_parse_role_receipt(&holder,FALSE,expected_image,C.report,C.report_used,result))return FALSE;
            (*rejected)++;
        }
    }
    return TRUE;
}

int main(void)
{
    unsigned int positive = 0, rejected = 0;
    BOOL ok;
    if (!g2_chain_open_meter(0, 12))
        return 2;
    ok = exercise(&positive, &rejected);
    if (!release_all())
        ok = FALSE;
    printf("{\"passed\":%s,\"positive\":%u,\"rejected\":%u,\"largest_wire\":%zu,"
           "\"body_reads\":%llu,\"formal_starts\":0,\"live\":%zu}\n",
           ok ? "true" : "false", positive, rejected, largest_wire,
           (unsigned long long)C.source_read_requests, C.live);
    return ok ? 0 : 2;
}
