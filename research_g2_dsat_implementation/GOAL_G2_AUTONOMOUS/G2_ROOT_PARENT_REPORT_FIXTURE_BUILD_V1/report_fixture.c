#include "root_report_diagnostic.c"

enum { EARLY_ROWS = 256, LATE_ROWS = 704, HELD_SLOTS = 32 };

static void fill_path_width(wchar_t *path, BOOL wide)
{
    size_t index, length = wide ? PATH_CAP - 1 : 197;
    path[0] = L'D';
    path[1] = L':';
    path[2] = L'\\';
    for (index = wide ? 0 : 3; index < length; ++index)
        path[index] = wide ? 0xffff : L'A';
    path[length] = 0;
}

static void fill_digest(char *digest)
{
    memset(digest, 'f', 64);
    digest[64] = 0;
}

static void fill_renderer_inputs(unsigned profile, BOOL deferred)
{
    size_t index;
    ZeroMemory(&C, sizeof(C));
    ZeroMemory(&RB, sizeof(RB));
    ZeroMemory(external_root_snapshots, sizeof(external_root_snapshots));
    deferred_root_receipt = deferred;
    memset(C.issue, 255, sizeof(C.issue) - 1);
    C.issue_error = UINT32_MAX;
    C.pi.hProcess = C.pi.hThread = (HANDLE)(ULONG_PTR)UINT64_MAX;
    C.pi.dwProcessId = C.pi.dwThreadId = UINT32_MAX;
    C.self.pid = C.child.pid = C.child.exit = RB.original.pid = UINT32_MAX;
    C.self.created = C.child.created = C.child.exited = RB.original.created = UINT64_MAX;
    C.self_type = C.self_elevation = C.self_integrity = UINT32_MAX;
    C.peak_working = C.peak_commit = C.self_peak_working = C.self_peak_commit = SIZE_MAX;
    C.work_calls = C.tail_calls = C.native_work = C.native_tail = C.clocks = UINT64_MAX;
    C.source_read_requests = SOURCE_CAP;
    C.read_requests = UINT64_MAX;
    C.returned_writes = UINT64_MAX;
    C.live = C.peak = HANDLE_CAP;
    C.create_sd = (PSECURITY_DESCRIPTOR)(ULONG_PTR)1;
    root_created = profile == 3;
    root_providers_verified = profile == 3;
    root_provider_refs_count = UINT32_MAX;
    root_create_error = root_Y_total = root_Y_active = root_entry_parent_access = root_entry_job_access = UINT32_MAX;
    root_own_ws.minimum = root_own_ws.maximum = root_S_ws.minimum = root_S_ws.maximum = SIZE_MAX;
    root_own_ws.flags = root_S_ws.flags = UINT32_MAX;
    fill_digest(root_own_sha);
    fill_digest(root_S_expected_sha);
    fill_digest(C.manifest_sha);
    fill_path_width(C.self.image, profile == 1);
    fill_path_width(RB.original.image, profile == 0);
    if (profile >= 2) {
        C.image_count = 16;
        for (index = 0; index < C.image_count; ++index) {
            fill_path_width(C.images[index].path, profile == 2);
            C.images[index].identity.bytes = -1;
        }
    }

    if (profile == 3) {
        fill_path_width(C.child.image, TRUE);
        for (index = 0; index < _countof(C.sinks); ++index) {
            Sink *sink = &C.sinks[index];
            G2ExternalRawSnapshot *snapshot = &external_root_snapshots[index];
            fill_path_width(sink->path, FALSE);
            fill_digest(sink->sha);
            sink->final_id.bytes = -1;
            sink->cap = UINT32_MAX;
            snapshot->writer_terminal = TRUE;
            snapshot->file.links = snapshot->file.attributes = UINT32_MAX;
            fill_digest(snapshot->attempt);
        }
    }

    C.trace_count = profile == 3 ? LATE_ROWS : EARLY_ROWS;
    for (index = 0; index < C.trace_count; ++index) {
        Trace *trace = &C.trace[index];
        trace->op = ROOT_STOP;
        trace->stage = 2;
        trace->tail = (uint8_t)(index % 2);
        trace->read = trace->write = trace->error = UINT32_MAX;
        trace->returned = trace->before = trace->after = trace->object = UINT64_MAX;
    }
    C.held_count = HELD_SLOTS;
    for (index = 0; index < C.held_count; ++index) {
        C.held[index].value = (HANDLE)(ULONG_PTR)UINT64_MAX;
        C.held[index].kind = "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA";
    }
}

/* Each decimal threshold requires that many units in a bucket. Across all
   buckets, the count above a threshold is bounded by both slots and units. */
static uint64_t decimal_extra_digits(uint64_t total, uint64_t slots)
{
    uint64_t extra = 0;
    for (total /= 10; total; total /= 10)
        extra += total < slots ? total : slots;
    return extra;
}

static BOOL check_report_width(unsigned profile, BOOL deferred)
{
    static const char *const names[] = {
        "PRE_PARENT_IMAGE", "PRE_SELF_IMAGE", "UNVERIFIED_CENSUS", "VERIFIED_PROVIDER_LATE"
    };
    const char *start, *end;
    uint64_t measured, zeros = 2, expanded = 2, slots = 2 * (uint64_t)(ROOT_STOP + 6);
    uint64_t tight, old_style_upper, tight_upper;
    unsigned op;

    fill_renderer_inputs(profile, deferred);
    root_report(4194303);
    if (C.report_overflow)
        return FALSE;
    start = strstr(C.report, "\"API_phase_counts\":[");
    end = strstr(C.report, "],\"non_success_shaped_return_rows\":[");
    if (!start || !end || end < start)
        return FALSE;
    start += sizeof("\"API_phase_counts\":") - 1;
    measured = (uint64_t)(end + 1 - start);

    for (op = 1; op <= ROOT_STOP + 6; ++op) {
        const char *api = root_api(parent_report_op(op));
        char row[256];
        int n = snprintf(row, sizeof(row), "{\"api\":\"%s\",\"work\":[0,0,0,0,0],\"tail\":[0,0,0,0,0]}", api);
        if (n <= 0 || (size_t)n >= sizeof(row) || strcmp(api, "UNKNOWN") == 0)
            return FALSE;
        zeros += (uint64_t)n + (op > 1 ? 1U : 0U);
        n = snprintf(row, sizeof(row), "{\"api\":\"%s\",\"work\":[1000,4294967295000,4294967295000,1000,1000],\"tail\":[1000,4294967295000,4294967295000,1000,1000]}", api);
        if (n <= 0 || (size_t)n >= sizeof(row))
            return FALSE;
        expanded += (uint64_t)n + (op > 1 ? 1U : 0U);
    }

    tight = zeros + 3 * decimal_extra_digits(C.trace_count, slots) +
           2 * decimal_extra_digits(C.trace_count * (uint64_t)UINT32_MAX, slots);
    if (tight < measured || expanded < tight)
        return FALSE;
    old_style_upper = C.report_used - measured + expanded + 64;
    tight_upper = C.report_used - measured + tight + 64;
    printf("{\"profile\":\"%s\",\"deferred\":%s,\"rows\":%zu,\"named_apis\":%u,"
           "\"sample_bytes\":%zu,\"sample_api_bytes\":%llu,\"old_style_api_upper\":%llu,"
           "\"shared_count_api_upper\":%llu,\"old_style_upper\":%llu,"
           "\"shared_count_upper\":%llu,\"receipt_cap\":%u}\n",
           names[profile], deferred ? "true" : "false", C.trace_count, (unsigned)(ROOT_STOP + 6),
           C.report_used, (unsigned long long)measured, (unsigned long long)expanded,
           (unsigned long long)tight, (unsigned long long)old_style_upper,
           (unsigned long long)tight_upper, ROOT_RECEIPT_CAP);
    return TRUE;
}

static BOOL check_parent_rows(void)
{
    static const char *const names[]={"ParentSection","ParentImageView","ParentDataView",
        "ParentQuery","ParentBackingCheck","ParentUnmap"};
    unsigned i;
    char expected[180];
    ZeroMemory(&C,sizeof(C));
    C.trace_count=6;
    for(i=0;i<6;i++) {
        C.trace[i].op=(uint16_t)(O_LAST+110+i);
        C.trace[i].stage=2;
        C.trace[i].returned=i==4?0:1;
        if(i==3) C.trace[i].read=48;
    }
    root_report(0);
    if(C.report_overflow) return FALSE;
    for(i=0;i<6;i++) {
        if(sprintf_s(expected,sizeof(expected),
           "{\"api\":\"%s\",\"work\":[1,%u,0,0,%u],\"tail\":[0,0,0,0,0]}",
           names[i],i==3?48:0,i==4?1:0)<0 || !strstr(C.report,expected)) return FALSE;
    }
    if(sprintf_s(expected,sizeof(expected),"[%u,0,2,\"0\",0,",(unsigned)(O_LAST+114))<0 ||
       !strstr(C.report,expected)) return FALSE;
    puts("{\"parent_rows\":\"PASS\",\"parent_operations\":6,\"ntstatus_zero_shaped\":true}");
    return TRUE;
}

int main(void)
{
    unsigned profile;
    for (profile = 0; profile < 4; ++profile) {
        if (!check_report_width(profile, FALSE))
            return 2;
    }
    return check_report_width(3, TRUE) && check_parent_rows() ? 0 : 2;
}
