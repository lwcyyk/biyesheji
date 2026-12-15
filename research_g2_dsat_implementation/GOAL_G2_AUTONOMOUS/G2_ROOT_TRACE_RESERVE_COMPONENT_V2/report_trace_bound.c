#include "root_trace_guard_diagnostic.c"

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
        C.held[index].kind = "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA";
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


static BOOL run_bound(size_t count,size_t held,size_t native_rows,BOOL deferred)
{
 size_t i;const char *start,*end;uint64_t measured,zeros=2,slots=2ULL*(ROOT_STOP+7),tight,upper;
 fill_renderer_inputs(3,deferred);
 g2_root_backing_trace_count=18;g2_root_trace_refused=FALSE;g2_root_first_refused_op=65535;g2_root_first_refused_phase=1;g2_root_first_refused_reason=2;g2_root_refusal_count=UINT32_MAX;g2_root_refusal_overflow=FALSE;
 root_image_capture_failed=TRUE;root_failed_metadata_known=TRUE;root_failed_image_index=16;root_failed_path_state=2;
 fill_path_width(C.images[16].path,TRUE);C.images[16].identity.bytes=INT64_MAX;
 memset(C.images[16].identity.id,255,sizeof(C.images[16].identity.id));
 C.images[16].identity.links=C.images[16].identity.attributes=UINT32_MAX;
 if(count>TRACE_CAP||held>HANDLE_CAP||native_rows>count||native_rows<1)return FALSE;
 C.trace_count=count;C.held_count=held;
 for(i=0;i<held;++i){C.held[i].value=(HANDLE)(ULONG_PTR)UINT64_MAX;
  C.held[i].kind="AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA";C.held[i].issued=0;C.held[i].closed=0;}
 for(i=0;i<count;++i){Trace*t=&C.trace[i];ZeroMemory(t,sizeof(*t));t->op=UINT16_MAX;t->stage=2;t->tail=(uint8_t)(i%2);
  t->read=t->write=t->error=UINT32_MAX;t->returned=t->before=t->after=t->object=UINT64_MAX;}
 for(i=0;i<native_rows;++i)C.trace[i].op=(uint16_t)(i+1==native_rows?G2_PARENT_SAME_BACKING:G2_OP_SAME_BACKING);
 root_report(4194303);if(C.report_overflow)return FALSE;
 start=strstr(C.report,"\"API_phase_counts\":[");end=strstr(C.report,"],\"non_success_shaped_return_rows\":[");
 if(!start||!end||end<start)return FALSE;start+=sizeof("\"API_phase_counts\":")-1;measured=(uint64_t)(end+1-start);
 for(i=1;i<=ROOT_STOP+7;++i){char row[256];int n=snprintf(row,sizeof(row),
  "{\"api\":\"%s\",\"work\":[0,0,0,0,0],\"tail\":[0,0,0,0,0]}",root_api(parent_report_op(i)));
  if(n<=0||(size_t)n>=sizeof(row)||!strcmp(root_api(parent_report_op(i)),"UNKNOWN"))return FALSE;
  zeros+=(uint64_t)n+(i>1?1U:0U);}
 tight=zeros+3*decimal_extra_digits(count,slots)+2*decimal_extra_digits(count*(uint64_t)UINT32_MAX,slots);
 if(tight<measured)return FALSE;upper=C.report_used-measured+tight+64;
 printf("{\"rows\":%zu,\"held_slots\":%zu,\"native_rows\":%zu,\"deferred\":%s,"
        "\"sample_bytes\":%zu,\"api_sample_bytes\":%llu,\"api_bound_bytes\":%llu,"
        "\"conditional_upper\":%llu,\"receipt_cap\":%u}\n",count,held,native_rows,
        deferred?"true":"false",C.report_used,(unsigned long long)measured,
        (unsigned long long)tight,(unsigned long long)upper,ROOT_RECEIPT_CAP);
 return TRUE;
}

int main(void)
{
 return run_bound(704,41,18,FALSE)&&run_bound(704,64,18,FALSE)&&
        run_bound(704,160,18,FALSE)&&run_bound(999,160,18,FALSE)&&
        run_bound(1536,160,18,FALSE)?0:2;
}
