#include "root_candidate_embedded.c"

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


static BOOL run_bound(size_t count,size_t held,size_t native_rows,BOOL deferred,BOOL ack,BOOL capture_refused)
{
 size_t i;const char *start,*end;uint64_t measured,zeros=2,slots=2ULL*(ROOT_STOP+(ack?17:14)),tight,upper;
 fill_renderer_inputs(3,deferred);
 root_s_resume_issued=TRUE;root_s_resume_returned=TRUE;root_s_resume_value=MAXDWORD;
 ZeroMemory(&root_release_seen,sizeof(root_release_seen));
 root_release_seen.attempted=ack;
 root_notice_entered=ack;
 root_notice_issued=FALSE;
 root_notice_returned=FALSE;
 root_notice_matched=FALSE;
 root_notice_written=G2_BIRTH_NOTICE_BYTES;
 fill_digest(root_notice_sha);

 if (ack) {
  root_release_seen.ack_bytes=G2_ROOT_RELEASE_ACK_BYTES;
  root_release_seen.receipt_bytes=G2_S_FRAME_CAP;
  fill_digest(root_release_seen.ack_sha);
  fill_digest(root_release_seen.receipt_sha);
 }
 root_image_capture_failed=capture_refused;
 root_failed_metadata_known=capture_refused;
 root_failed_path_state=capture_refused?3:0;
 root_failed_image_index=15;
 if (capture_refused) {
  fill_path_width(C.images[root_failed_image_index].path,TRUE);
  C.images[root_failed_image_index].identity.links=UINT32_MAX;
  C.images[root_failed_image_index].identity.attributes=UINT32_MAX;
 }

 if(count>TRACE_CAP||held>HANDLE_CAP||native_rows>count||native_rows<1)return FALSE;
 C.trace_count=count;C.held_count=held;
 for(i=0;i<held;++i){C.held[i].value=(HANDLE)(ULONG_PTR)UINT64_MAX;
  C.held[i].kind="AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA";C.held[i].issued=0;C.held[i].closed=0;}
 for(i=0;i<count;++i){Trace*t=&C.trace[i];ZeroMemory(t,sizeof(*t));t->op=UINT16_MAX;t->stage=2;t->tail=(uint8_t)(i%2);
  t->read=t->write=t->error=UINT32_MAX;t->returned=t->before=t->after=t->object=UINT64_MAX;}
 for(i=0;i<native_rows;++i)C.trace[i].op=(uint16_t)(i+1==native_rows?G2_PARENT_SAME_BACKING:G2_OP_SAME_BACKING);
 root_report(4194303);if(C.report_overflow)return FALSE;
 start=strstr(C.report,"\"API_phase_counts\":[");end=strstr(C.report,"],\"non_success_shaped_return_rows\":[");
 if(!start||!end||end<start)return FALSE;start+=sizeof("\"API_phase_counts\":")-1;measured=(uint64_t)(end+1-start);
 for(i=1;i<=ROOT_STOP+(ack?17:14);++i){char row[256];int n=snprintf(row,sizeof(row),
  "{\"api\":\"%s\",\"work\":[0,0,0,0,0],\"tail\":[0,0,0,0,0]}",root_api(parent_report_op(i)));
  if(n<=0||(size_t)n>=sizeof(row)||!strcmp(root_api(parent_report_op(i)),"UNKNOWN"))return FALSE;
  zeros+=(uint64_t)n+(i>1?1U:0U);}
 tight=zeros+3*decimal_extra_digits(count,slots)+2*decimal_extra_digits(count*(uint64_t)UINT32_MAX,slots);
 if(tight<measured)return FALSE;upper=C.report_used-measured+tight+64;
 printf("{\"rows\":%zu,\"held_slots\":%zu,\"native_rows\":%zu,\"deferred\":%s,"
        "\"ack_report\":%s,\"capture_refused\":%s,\"sample_bytes\":%zu,\"api_sample_bytes\":%llu,\"api_bound_bytes\":%llu,"
        "\"conditional_upper\":%llu,\"receipt_cap\":%u}\n",count,held,native_rows,
        deferred?"true":"false",ack?"true":"false",capture_refused?"true":"false",C.report_used,(unsigned long long)measured,
        (unsigned long long)tight,(unsigned long long)upper,ROOT_RECEIPT_CAP);
 return TRUE;
}


static BOOL check_release_room(void)
{
    G2RootReleaseRoom basis={0}, trial;
    uint64_t *caps[8];
    basis.work=10; basis.work_cap=58;
    basis.native_work=20; basis.native_work_cap=308;
    basis.work_source=1000; basis.work_source_cap=1172;
    basis.all_source=4000; basis.all_source_cap=4172;
    basis.clocks=10; basis.clock_cap=166;
    basis.tail=3; basis.tail_cap=7;
    basis.native_tail=10; basis.native_tail_cap=34;
    basis.trace=20; basis.trace_cap=72;
    basis.close_slots=3;
    if (!g2_root_release_room(&basis)) return FALSE;
    caps[0]=&trial.work_cap; caps[1]=&trial.native_work_cap;
    caps[2]=&trial.work_source_cap; caps[3]=&trial.all_source_cap;
    caps[4]=&trial.clock_cap; caps[5]=&trial.tail_cap;
    caps[6]=&trial.native_tail_cap; caps[7]=&trial.trace_cap;
    for (size_t i=0;i<_countof(caps);++i) {
        trial=basis;
        --*caps[i];
        if (g2_root_release_room(&trial)) return FALSE;
    }
    trial=basis; trial.close_slots=UINT64_MAX;
    if (g2_root_release_room(&trial)) return FALSE;
    puts("{\"release_reserve_boundary_cases\":10,\"pass\":true}");
    return TRUE;
}

static BOOL check_authority_absent(void)
{
    ZeroMemory(&C,sizeof(C));
    ZeroMemory(&root_release_seen,sizeof(root_release_seen));
    ZeroMemory(&root_release_authority,sizeof(root_release_authority));
    root_s_suspended_prepared=TRUE;
    root_s_resume_issued=FALSE;
    root_binding_check=FALSE;
    root_resumed=FALSE;
    C.process=(HANDLE)(ULONG_PTR)1;
    C.thread=(HANDLE)(ULONG_PTR)2;
    if (root_resume_prepared_S(&root_release_authority) ||
        strcmp(C.issue,"ROOT_S_BOUND_ACK_PENDING") ||
        root_release_seen.attempted || root_s_resume_issued || C.trace_count)
        return FALSE;
    puts("{\"absent_authority\":\"REFUSED_BEFORE_ACK_READ_AND_RESUME\",\"metered_calls\":0}");
    return TRUE;
}


static BOOL check_root_stdout_id_vector(void)
{
    const wchar_t *args[G2_ROOT_OBSERVE_ARGC];
    wchar_t values[G2_ROOT_OBSERVE_ARGC][8];
    uintptr_t handles[3]={11,12,13};
    G2RootVector vector;

    for(size_t i=0;i<_countof(args);++i) {
        if(swprintf_s(values[i],_countof(values[i]),L"%zu",100+i)<=0)return FALSE;
        args[i]=values[i];
    }
    args[1]=L"--observe";
    args[4]=L"--root-parent";
    args[6]=L"--root-job";
    args[8]=L"--root-pid";
    args[10]=L"--root-created";
    args[12]=L"--external-raw";
    args[25]=L"--root-source";
    args[28]=L"--formal-providers";
    args[51]=L"--parent-source";
    args[54]=L"--receipt-reader";
    args[56]=L"--receipt-observer";
    args[58]=L"--root-stdout-id";
    args[59]=L"0123456789abcdef0123456789abcdef0123456789abcdef";
    if(!g2_root_vector_shape(G2_ROOT_OBSERVE_ARGC,args,handles,&vector) ||
       vector.count!=41 || vector.handles[1]!=12 ||
       g2_root_vector_shape(58,args,handles,&vector))return FALSE;
    args[58]=L"--wrong";
    if(g2_root_vector_shape(G2_ROOT_OBSERVE_ARGC,args,handles,&vector))return FALSE;
    args[58]=L"--root-stdout-id";
    args[59]=L"0123456789ABCDEF0123456789abcdef0123456789abcdef";
    if(g2_root_vector_shape(G2_ROOT_OBSERVE_ARGC,args,handles,&vector))return FALSE;
    args[59]=L"0123456789abcdef";
    if(g2_root_vector_shape(G2_ROOT_OBSERVE_ARGC,args,handles,&vector))return FALSE;
    args[59]=L"0123456789abcdef0123456789abcdef0123456789abcdef0";
    if(g2_root_vector_shape(G2_ROOT_OBSERVE_ARGC,args,handles,&vector))return FALSE;
    args[59]=L"0123456789abcdef0123456789abcdef0123456789abcdef";
    handles[0]=handles[1];
    if(g2_root_vector_shape(G2_ROOT_OBSERVE_ARGC,args,handles,&vector))return FALSE;
    puts("{\"stdout_identity_vector_cases\":7,\"inherited_handles\":41,\"pass\":true}");
    return TRUE;
}

int wmain(void)
{
    if (!check_root_stdout_id_vector() || !check_release_room() || !check_authority_absent()) return 2;
    if (!run_bound(704,41,18,FALSE,TRUE,FALSE)) return 3;
    if (!run_bound(704,64,18,TRUE,FALSE,FALSE)) return 4;
    if (!run_bound(704,64,18,TRUE,TRUE,FALSE)) return 5;
    if (!run_bound(704,160,18,TRUE,TRUE,FALSE)) return 6;
    if (!run_bound(704,160,18,FALSE,FALSE,TRUE)) return 7;
    return fflush(stdout)==0 ? 0 : 8;
}
