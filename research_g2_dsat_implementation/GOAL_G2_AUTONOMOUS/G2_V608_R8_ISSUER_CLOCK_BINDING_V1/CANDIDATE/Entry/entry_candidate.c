/* Native protected entry. V5 keeps the V4 runtime and separates built-in
   component checks from the production image. */
#define wmain embedded_native_supervisor_main
#include "g2_native_supervisor_v29.c"
#undef wmain
#include "g2_formal_provider_root_v3.h"
static BOOL g2_entry_pending_close(HANDLE handle);
static HANDLE entry_receipt_reader,entry_receipt_observer,entry_ack_reader;
#include "g2_native_entry_dispatch_v3.h"

#ifndef G2_NATIVE_ENTRY_RELEASE
#define G2_NATIVE_ENTRY_RELEASE 0
#endif

/* Root25 authenticates this canonical protected publication name. */
#define G2_ENTRY_IMAGE CODE_PATH L"\\g2_native_entry_authority_v608.exe"
#define G2_ROOT_IMAGE CODE_PATH L"\\g2_native_outer_entry_v608.exe"
#define G2_ROOT_BYTES 303104ULL
#define G2_ROOT_SHA "878c6cf057b1d9c54ab11de955e74d48c427e4bdef036c3cdf4b283279b02d62"
#define G2_ATTEMPT_PREFIX RESEARCH_PATH L"\\G2_NATIVE_FORMAL_ATTEMPT_"
#define G2_PLAN_FRAME_CAP 4096U
#define G2_ENTRY_ROOT_STREAM_CAP 8192U
#define G2_ENTRY_RAW_LANES 6U
#define G2_JOINT_PROOF_INDEX 0U
#define G2_PLAN_PREFIX "G2NATIVE1\n"
#define G2_ENTRY_INPUT ((Op)(O_LAST + 50))
#define G2_ENTRY_STD_HANDLE ((Op)(O_LAST + 51))
#define G2_ENTRY_FILE_TYPE ((Op)(O_LAST + 52))
#define G2_ENTRY_UTF8 ((Op)(O_LAST + 53))
#define G2_ENTRY_PIPE_STATE ((Op)(O_LAST + 65))
#define G2_ENTRY_PIPE_PEEK ((Op)(O_LAST + 66))
#define G2_ENTRY_WORK_SECONDS 90U
#define G2_ENTRY_DEADLINE_SECONDS 120U
#define G2_ENTRY_SUMMARY_CAP REPORT_CAP
#define G2_ENTRY_TRACE_BASE_RESERVE 8192ULL
#define G2_ENTRY_ROOT_MEMORY_REPORT_RESERVE 160ULL
#define G2_ENTRY_SEAL_EXTRA_SLOTS 119U
#define G2_ENTRY_TRACE_ROW_RESERVE 153ULL

typedef struct {
    wchar_t path[PATH_CAP];
    char identity[49], sha[65];
    uint64_t bytes;
} EntryFile;

typedef struct {
    wchar_t root_dir[PATH_CAP], input_dir[PATH_CAP];
    char root_dir_id[49], input_dir_id[49];
    EntryFile manifest, root, finals[3];
    DWORD raw_caps[G2_ENTRY_RAW_LANES];
} EntryAdmission;

static EntryAdmission admission;
static uint64_t entry_terminal_trace_reserved;
static HANDLE entry_summary_target;
static BOOL entry_terminal_write_issued,entry_stdout_prefix_unknown;
static G2RootSourceGrant prepared_root_source,prepared_parent_source;
static BOOL entry_root_parent_binding_qualified;
static G2EntryDispatch dispatch_state;
static Pin entry_issuer, entry_plan;
typedef struct {
    HANDLE process;
    DWORD pid, integrity;
    uint64_t created;
    BOOL live_checked, file_checked, no_job;
    BOOL parent_query_returned, parent_checked;
    uint64_t observed_self_pid, observed_parent_pid, observed_self_created;
    char file_id[49], file_sha[65];
} G2EntryIssuerWitness;
static G2EntryIssuerWitness provider_issuer;
static BOOL entry_issuer_actual_verified;
#define G2_ISSUER_BIRTH_RECEIPT_CAP 8192U
typedef struct {
    BOOL receipt_bound;
    DWORD issuer_pid, observer_pid;
    uint64_t issuer_created, observer_created;
    char issuer_file_id[49], issuer_sha[65];
} G2IssuerBirthEvidence;
static G2IssuerBirthEvidence issuer_birth_evidence;
#define G2_PENDING_GRANT_MAX (2 * G2_FORMAL_PROVIDER_COUNT + 3)
typedef struct {
    HANDLE handles[G2_PENDING_GRANT_MAX];
    DWORD count, registered, already_held, unresolved, closed;
    BOOL attempted, validated;
    BYTE early_closed[G2_PENDING_GRANT_MAX];
} G2PendingGrants;
static G2PendingGrants entry_pending;

/* Record a successful close while the original pending identity is still live.
   Closed ledger slots can later be reused, so their numeric value alone cannot
   prove the generation that belonged to the inherited vector. */
static BOOL g2_entry_pending_close(HANDLE handle)
{
    size_t i, found=G2_PENDING_GRANT_MAX;
    if (!entry_pending.validated || !handle || handle==INVALID_HANDLE_VALUE)
        return fail("ENTRY_PENDING_MOVE_CLOSE_SCOPE",0);
    for (i=1;i<entry_pending.count;++i)
        if (entry_pending.handles[i]==handle && !entry_pending.early_closed[i]) {
            if (found!=G2_PENDING_GRANT_MAX) { C.uncertain=TRUE; return fail("ENTRY_PENDING_MOVE_CLOSE_ALIAS",0); }
            found=i;
        }
    if (found==G2_PENDING_GRANT_MAX) { C.uncertain=TRUE; return fail("ENTRY_PENDING_MOVE_CLOSE_IDENTITY",0); }
    if (!close_held(handle)) return FALSE;
    entry_pending.early_closed[found]=1;
    return TRUE;
}

#define ENTRY_NAMED_BYTES (NATIVE_STORAGE_BYTES + sizeof(admission) + sizeof(prepared_root_source) + \
    sizeof(dispatch_state) + sizeof(entry_receipt_reader) + sizeof(entry_receipt_observer) + sizeof(entry_ack_reader) + sizeof(entry_terminal_trace_reserved) + sizeof(entry_summary_target) + sizeof(entry_terminal_write_issued) + sizeof(entry_stdout_prefix_unknown) + sizeof(prepared_parent_source) + sizeof(entry_root_parent_binding_qualified) + sizeof(entry_issuer) + sizeof(entry_plan) + sizeof(entry_issuer_actual_verified) + sizeof(issuer_birth_evidence) + sizeof(provider_issuer) + sizeof(entry_pending) + 1048576ULL)

static BOOL entry_id(const char *id)
{
    size_t index;
    unsigned int nonzero = 0;
    if (strlen(id) != 48)
        return FALSE;
    for (index = 0; index < 48; ++index) {
        unsigned char c = (unsigned char)id[index];
        if ((c < '0' || c > '9') && (c < 'a' || c > 'f'))
            return FALSE;
        nonzero |= c != '0';
    }
    return nonzero != 0;
}

static BOOL entry_ref(Json *view, int item, EntryFile *file, uint64_t cap)
{
    return wide_string(view, member(view,item,"path"), file->path, PATH_CAP) &&
           safe_path(file->path) &&
           ascii(view, member(view,item,"identity"), file->identity, sizeof(file->identity)) &&
           entry_id(file->identity) &&
           ascii(view, member(view,item,"sha256"), file->sha, sizeof(file->sha)) &&
           valid_digest(file->sha) &&
           number_member(view, item, "bytes", &file->bytes) && file->bytes != 0 && file->bytes <= cap;
}

static BOOL entry_gate_fields(Json *view)
{
    static const char *const required[] = {
        "full_G4","full_B_H","all_R1_R8","remaining_one_attempt","all_owners_priced"
    };
    uint64_t runs, retries;
    int gate = member(view,0,"qualification");
    size_t index;
    if (!jeq(view,member(view,0,"schema"),"g2-qualified-formal-execution-plan/1") ||
        !boolean_member(view,0,"approved") || !boolean_member(view,0,"genuine_Grant_issued") ||
        !number_member(view,0,"runs",&runs) || runs != 1 ||
        !number_member(view,0,"automatic_reruns",&retries) || retries != 0)
        return FALSE;
    for (index=0;index<_countof(required);++index)
        if (!boolean_member(view,gate,required[index]))
            return FALSE;
    return TRUE;
}

static BOOL entry_dirs(Json *view, EntryAdmission *candidate)
{
    int control = member(view,0,"control_directory"), input = member(view,0,"input_directory");
    wchar_t root[PATH_CAP];
    size_t prefix = wcslen(G2_ATTEMPT_PREFIX), index, length;
    if (!wide_string(view,member(view,control,"path"),candidate->root_dir,PATH_CAP) ||
        !wide_string(view,member(view,input,"path"),candidate->input_dir,PATH_CAP) ||
        !ascii(view,member(view,control,"identity"),candidate->root_dir_id,49) ||
        !ascii(view,member(view,input,"identity"),candidate->input_dir_id,49) ||
        !entry_id(candidate->root_dir_id) || !entry_id(candidate->input_dir_id) ||
        !strcmp(candidate->root_dir_id,candidate->input_dir_id) ||
        !safe_path(candidate->root_dir) || !safe_path(candidate->input_dir) ||
        wcsncmp(candidate->input_dir,G2_ATTEMPT_PREFIX,prefix))
        return FALSE;
    length = wcslen(candidate->input_dir);
    if (length <= prefix || length > prefix + 6)
        return FALSE;
    for (index=prefix;index<length;++index)
        if (candidate->input_dir[index]<L'0'||candidate->input_dir[index]>L'9')
            return FALSE;
    return swprintf_s(root,PATH_CAP,L"%s_ROOT",candidate->input_dir)>0 &&
           !wcscmp(root,candidate->root_dir);
}

static BOOL entry_plan_shape(Json *view, EntryAdmission *candidate)
{
    const wchar_t *names[]={L"joint_proof.json",L"runtime_certificate.json",L"capacity_certificate.json"};
    wchar_t path[PATH_CAP], birth[32];
    int owner=member(view,0,"entry_authority"), final=member(view,0,"final_document_bindings"), obj;
    uint64_t pid, born;
    size_t index, prior;

    if (!entry_gate_fields(view) ||
        !number_member(view,owner,"pid",&pid) || pid != C.self.pid ||
        !wide_string(view,member(view,owner,"created"),birth,_countof(birth)) ||
        !root_decimal(birth,&born) || born != C.self.created || !entry_dirs(view,candidate) ||
        !entry_ref(view,member(view,0,"manifest"),&candidate->manifest,32768) ||
        !join(path,candidate->input_dir,L"manifest.json") || wcscmp(path,candidate->manifest.path) ||
        !entry_ref(view,member(view,0,"Root"),&candidate->root,G2_ROOT_BYTES) ||
        wcscmp(candidate->root.path,G2_ROOT_IMAGE) || candidate->root.bytes!=G2_ROOT_BYTES ||
        strcmp(candidate->root.sha,G2_ROOT_SHA) || final<0 || view->tokens[final].type!=JT_ARRAY)
        return FALSE;
    obj=final+1;
    for (index=0;index<_countof(names);++index) {
        if (obj>=view->tokens[final].next ||
            !entry_ref(view,obj,&candidate->finals[index],DOC_CAP-1) ||
            !join(path,candidate->input_dir,names[index]) || wcscmp(path,candidate->finals[index].path) ||
            !strcmp(candidate->finals[index].identity,candidate->manifest.identity))
            return FALSE;
        for (prior=0;prior<index;++prior)
            if (!strcmp(candidate->finals[index].identity,candidate->finals[prior].identity))
                return FALSE;
        obj=view->tokens[obj].next;
    }
    return obj==view->tokens[final].next;
}

static BOOL entry_pin_dir(const wchar_t *path, const char *id)
{
    Identity observed;
    char text[49];
    HANDLE file = open_file(path, FILE_LIST_DIRECTORY | FILE_READ_ATTRIBUTES | READ_CONTROL,
                            FILE_SHARE_READ | FILE_SHARE_WRITE, OPEN_EXISTING, TRUE, FALSE, NULL);
    if (!file || !file_identity(file,path,&observed,TRUE) || !acl_read_only(file,TRUE,NULL))
        return FALSE;
    identity_text(observed.id,text);
    return strcmp(text,id)==0;
}

static BOOL entry_pin_ref(const EntryFile *ref, char *body, size_t room)
{
    Pin *pin = pin_file(ref->path,ref->bytes,ref->sha,TRUE,body,room);
    char text[49];
    if (!pin)
        return FALSE;
    identity_text(pin->identity.id,text);
    return pin->identity.links == 1 && strcmp(text, ref->identity) == 0;
}

static BOOL entry_manifest_layout(Json *manifest, EntryAdmission *candidate)
{
    static const char *const lane_keys[] = {
        "root_stdout_cap", "root_stderr_cap", "outer_stdout_cap", "outer_stderr_cap"
    };
    const EntryFile *joint = &candidate->finals[G2_JOINT_PROOF_INDEX];
    wchar_t path[PATH_CAP];
    char digest[65];
    DWORD caps[G2_ENTRY_RAW_LANES] = {G2_ENTRY_ROOT_STREAM_CAP, G2_ENTRY_ROOT_STREAM_CAP};
    uint64_t bytes, runs, retries, reserve = 2 * G2_ENTRY_ROOT_STREAM_CAP;
    int ref = member(manifest, 0, "joint_proof");
    size_t index;

    if (!jeq(manifest, member(manifest, 0, "schema"), "g2-supervised-native-attempt/1") ||
        !boolean_member(manifest, 0, "approved") ||
        !number_member(manifest, 0, "runs", &runs) || runs != 1 ||
        !number_member(manifest, 0, "automatic_reruns", &retries) || retries != 0)
        return fail("NATIVE_ENTRY_MANIFEST_RUN_SCOPE", 0);

    if (!wide_string(manifest, member(manifest, 0, "root_control_root"), path, PATH_CAP) ||
        wcscmp(path, candidate->root_dir) ||
        !wide_string(manifest, member(manifest, 0, "control_root"), path, PATH_CAP) ||
        wcscmp(path, candidate->input_dir))
        return fail("NATIVE_ENTRY_MANIFEST_CONTROL_DIRECTORIES", 0);

    if (!wide_string(manifest, member(manifest, ref, "path"), path, PATH_CAP) ||
        wcscmp(path, joint->path) ||
        !ascii(manifest, member(manifest, ref, "sha256"), digest, sizeof(digest)) ||
        strcmp(digest, joint->sha) ||
        !number_member(manifest, ref, "bytes", &bytes) || bytes != joint->bytes)
        return fail("NATIVE_ENTRY_MANIFEST_JOINT_PROOF", 0);

    for (index = 0; index < _countof(lane_keys); ++index) {
        uint64_t cap = index < 2 ? G2_ENTRY_ROOT_STREAM_CAP : PAYLOAD_CAP;
        if (!number_member(manifest, 0, lane_keys[index], &bytes) || bytes > cap ||
            bytes > PAYLOAD_CAP - reserve)
            return fail("NATIVE_ENTRY_MANIFEST_RAW_CAPS", 0);
        caps[2 + index] = (DWORD)bytes;
        reserve += bytes;
    }

    memcpy(candidate->raw_caps, caps, sizeof(caps));
    return TRUE;
}

static BOOL entry_bind_manifest(void)
{
    EntryFile root, issuer;
    Identity identity;
    HANDLE source, mapping;
    HMODULE loaded;
    wchar_t created[32];
    char id[49];
    uint64_t pid, born;
    LONG status = 0;
    int bound, root_ref;
    if (!parse(&C.mj,C.manifest,(size_t)admission.manifest.bytes,C.mt))
        return fail("NATIVE_ENTRY_MANIFEST_BINDING",0);
    if (!entry_manifest_layout(&C.mj, &admission))
        return FALSE;
    root_ref=member(&C.mj,0,"root_entry");
    if (!wide_string(&C.mj,member(&C.mj,root_ref,"path"),root.path,PATH_CAP) ||
        !ascii(&C.mj,member(&C.mj,root_ref,"sha256"),root.sha,sizeof(root.sha)) ||
        !ascii(&C.mj,member(&C.mj,0,"root_immutable_file_id"),root.identity,sizeof(root.identity)) ||
        !number_member(&C.mj,root_ref,"bytes",&root.bytes) ||
        wcscmp(root.path,admission.root.path) || root.bytes!=admission.root.bytes ||
        strcmp(root.sha,admission.root.sha) || strcmp(root.identity,admission.root.identity) ||
        !entry_ref(&C.mj,member(&C.mj,0,"native_entry"),&issuer,1048576) ||
        wcscmp(issuer.path,G2_ENTRY_IMAGE))
        return fail("NATIVE_ENTRY_MANIFEST_BINDING",0);
    bound=member(&C.mj,0,"entry_authority");
    if (!number_member(&C.mj,bound,"pid",&pid)||pid!=C.self.pid||
        !wide_string(&C.mj,member(&C.mj,bound,"created"),created,_countof(created))||
        !root_decimal(created,&born)||born!=C.self.created)
        return fail("NATIVE_ENTRY_MANIFEST_ORIGINAL_INSTANCE",0);
    source=open_file(issuer.path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);
    if (!source||!file_identity(source,issuer.path,&identity,FALSE)||!acl_read_only(source,TRUE,NULL)||
        identity.bytes<0||(uint64_t)identity.bytes!=issuer.bytes)
        return fail("NATIVE_ENTRY_SELF_PHYSICAL",C.last_error);
    identity_text(identity.id,id);
    if (strcmp(id,issuer.identity))
        return fail("NATIVE_ENTRY_SELF_FILE_ID",0);
    mapping=g2_source_map_grant(source);
    loaded=(HMODULE)(ULONG_PTR)CALL(G2_OP_MODULE_HOLD,0,0,GetModuleHandleW(NULL));
    if (!mapping||!loaded||!g2_map_same_backing(loaded,mapping,&status)||status!=0||
        !close_held(mapping))
        return fail("NATIVE_ENTRY_MAPPED_SELF_OBJECT",(DWORD)status);
    if (identity.links != 1)
        return fail("NATIVE_ENTRY_SELF_LINK_COUNT", 0);
    entry_issuer.handle = source;
    entry_issuer.identity = identity;
    wcscpy_s(entry_issuer.path, PATH_CAP, issuer.path);
    strcpy_s(entry_issuer.sha, sizeof(entry_issuer.sha), issuer.sha);
    /* Digest authority comes from the authenticated issuer and birth evidence.
       ROOT checks the transferred object and mapped backing. */
    return TRUE;
}

static BOOL entry_frame(const char *frame, size_t length, wchar_t path[PATH_CAP], char digest[65])
{
    size_t prefix = sizeof(G2_PLAN_PREFIX)-1, i, path_width;
    int units;
    if (length<=prefix+66 || length>G2_PLAN_FRAME_CAP ||
        memcmp(frame,G2_PLAN_PREFIX,prefix) || frame[prefix+64]!='\n' || frame[length-1]!='\n')
        return FALSE;
    memcpy(digest,frame+prefix,64);
    digest[64]=0;
    if (!valid_digest(digest))
        return FALSE;
    path_width=length-prefix-66;
    for (i=0;i<path_width;++i)
        if ((unsigned char)frame[prefix+65+i]<32)
            return FALSE;
    units = (int)CALL(G2_ENTRY_UTF8,PATH_CAP*sizeof(wchar_t),0,
                      MultiByteToWideChar(CP_UTF8,MB_ERR_INVALID_CHARS,frame+prefix+65,
                                          (int)path_width,path,PATH_CAP-1));
    if (!units)
        return FALSE;
    path[units]=0;
    return beneath(path,RESEARCH_PATH);
}

static BOOL entry_receive_plan(wchar_t path[PATH_CAP], char digest[65])
{
    HANDLE input;
    char frame[G2_PLAN_FRAME_CAP];
    DWORD read = 0;
    input=(HANDLE)(ULONG_PTR)CALL(G2_ENTRY_STD_HANDLE,0,0,GetStdHandle(STD_INPUT_HANDLE));
    if (!input||input==INVALID_HANDLE_VALUE||
        (DWORD)CALL(G2_ENTRY_FILE_TYPE,0,0,GetFileType(input))!=FILE_TYPE_PIPE||
        !CALL_IO(G2_ENTRY_INPUT,sizeof(frame),0,ReadFile(input,frame,sizeof(frame),&read,NULL),read))
        return fail("NATIVE_ADMISSION_PIPE_READ",C.last_error);
    return entry_frame(frame,read,path,digest) ? TRUE : fail("NATIVE_ADMISSION_FRAME",0);
}

static BOOL entry_receive_dispatch_plan(wchar_t path[PATH_CAP], char digest[65])
{
    HANDLE input = (HANDLE)(UINT_PTR)CALL(G2_ENTRY_STD_HANDLE, 0, 0, GetStdHandle(STD_INPUT_HANDLE));
    char frame[G2_PLAN_FRAME_CAP];
    DWORD state=0, available=0, queued=0, read=0;
    unsigned poll;
    BOOL got_body=FALSE;
    if (!input || input == INVALID_HANDLE_VALUE ||
        (DWORD)CALL(G2_ENTRY_FILE_TYPE,0,0,GetFileType(input))!=FILE_TYPE_PIPE ||
        !CALL(G2_ENTRY_PIPE_STATE,sizeof(state),0,GetNamedPipeHandleStateW(input,&state,NULL,NULL,NULL,NULL,0)) ||
        (state&(PIPE_NOWAIT|PIPE_READMODE_MESSAGE))!=(PIPE_NOWAIT|PIPE_READMODE_MESSAGE))
        return fail("ENTRY_DISPATCH_NONBLOCKING_MESSAGE_REQUIRED",C.last_error);

    /* The pre-body and post-body observations share the original work
       window. A complete body is not accepted while a writer can still append. */
    for (poll=0;poll<64;++poll) {
        BOOL peek;
        available=queued=0;
        peek=(BOOL)CALL(G2_ENTRY_PIPE_PEEK,sizeof(available)+sizeof(queued),0,
                        PeekNamedPipe(input,NULL,0,NULL,&queued,&available));
        if(C.issue[0]||C.uncertain)return FALSE;
        if(!peek) {
            if(C.last_error!=ERROR_BROKEN_PIPE)
                return fail("ENTRY_DISPATCH_TRANSPORT_PEEK",C.last_error);
            if(!got_body)
                return fail("ENTRY_DISPATCH_FRAME_MISSING",ERROR_BROKEN_PIPE);
            if(!entry_frame(frame,read,path,digest))
                return fail("ENTRY_DISPATCH_FRAME",0);
            return TRUE;
        }
        if(queued || available) {
            if(got_body || !available || queued!=available)
                return fail("ENTRY_DISPATCH_EXTRA_FRAME",ERROR_INVALID_DATA);
            if(available>sizeof(frame))
                return fail("ENTRY_DISPATCH_FRAME_WIDTH",ERROR_INSUFFICIENT_BUFFER);
            if(!CALL_IO(O_READ,available,0,ReadFile(input,frame,available,&read,NULL),read) ||
               read!=available || C.issue[0] || C.uncertain)
                return fail("ENTRY_DISPATCH_FRAME_READ",C.last_error);
            got_body=TRUE;
            continue;
        }
        if(poll+1<64 && !CALL(O_SLEEP,0,0,(Sleep(200),1)))return FALSE;
    }
    return fail(got_body?"ENTRY_DISPATCH_EOF_TIMEOUT":"ENTRY_DISPATCH_FRAME_TIMEOUT",WAIT_TIMEOUT);
}

static BOOL entry_exact_certificate_scope(Json *view)
{
    char sha[65], id[49];
    return boolean_member(view, 0, "approved") &&
           jeq(view, member(view, 0, "scope"), SCENARIO) &&
           ascii(view, member(view, 0, "native_entry_sha256"), sha, sizeof(sha)) &&
           ascii(view, member(view, 0, "native_entry_file_id"), id, sizeof(id)) &&
           strcmp(sha, entry_issuer.sha) == 0 && g2_source_identity_matches(&entry_issuer.identity,
               id, (uint64_t)entry_issuer.identity.bytes);
}

static BOOL entry_apply_dispatch_limits(Json *plan, Json *certificate)
{
    int slot = member(plan, 0, "entry_limits");
    uint64_t work, tail, native_work, native_tail, read_work, read_tail, write, clocks, handles, named;
    uint64_t raw = 0, work_seconds, deadline_seconds, trace_reserve;
    size_t index;
    if (!serialized_same(plan, slot, certificate, member(certificate, 0, "entry_limits")) ||
        !number_member(plan, slot, "work_calls", &work) || !work || work > TRACE_CAP ||
        !number_member(plan, slot, "tail_calls", &tail) || tail < 2 || tail > TRACE_CAP - work ||
        !number_member(plan, slot, "work_native_calls", &native_work) || !native_work ||
        !number_member(plan, slot, "tail_native_calls", &native_tail) || native_tail < 2 ||
        !number_member(plan, slot, "work_read_bytes", &read_work) || read_work > SOURCE_CAP ||
        !number_member(plan, slot, "tail_read_bytes", &read_tail) || read_tail > SOURCE_CAP - read_work ||
        !number_member(plan, slot, "own_write_bytes", &write) || write < G2_ENTRY_CLAIM_CAP || write > PAYLOAD_CAP ||
        !number_member(plan, slot, "clock_reads", &clocks) || !clocks || clocks > 40000 ||
        !number_member(plan, slot, "handles", &handles) || !handles || handles > HANDLE_CAP ||
        !number_member(plan, slot, "named_bytes", &named) || named < ENTRY_NAMED_BYTES ||
        !number_member(plan, slot, "work_seconds", &work_seconds) || work_seconds != G2_ENTRY_WORK_SECONDS ||
        !number_member(plan, slot, "deadline_seconds", &deadline_seconds) || deadline_seconds != G2_ENTRY_DEADLINE_SECONDS)
        return fail("ENTRY_DISPATCH_ALLOCATION_NOT_BOUND", 0);
    /* Necessary floor for pending closes and the existing two tail slots.
       Other live resources and later clock use still require a full proof. */
    if (entry_pending.validated) {
        uint64_t slots=(uint64_t)C.live+g2_entry_pending_untracked+g2_entry_cleanup_extra;
        if (tail<C.tail_calls+slots || native_tail<C.native_tail+6ULL*slots ||
            clocks<(uint64_t)C.clocks+C.freq_calls+3ULL*slots)
            return fail("ENTRY_PENDING_CLEANUP_FLOOR",0);
    }
    trace_reserve = G2_ENTRY_TRACE_BASE_RESERVE + G2_ENTRY_ROOT_MEMORY_REPORT_RESERVE +
        G2_ENTRY_TRACE_ROW_RESERVE * (work + tail);
    if (C.raw_reservation || trace_reserve > PAYLOAD_CAP - G2_ENTRY_CLAIM_CAP ||
        write < trace_reserve + G2_ENTRY_CLAIM_CAP)
        return fail("ENTRY_DISPATCH_TRACE_RESERVATION", 0);
    for (index = 0; index < _countof(admission.raw_caps); ++index)
        raw += admission.raw_caps[index];
    if (raw > PAYLOAD_CAP - write || C.work_calls > work || C.native_work > native_work ||
        C.source_read_requests > read_work || C.clocks + C.freq_calls > clocks || C.peak > handles)
        return fail("ENTRY_DISPATCH_BOOTSTRAP_OR_RAW_ALLOCATION", 0);
    C.work_cap = (DWORD)work;
    C.tail_cap = (DWORD)tail;
    C.native_work_cap = native_work;
    C.native_tail_cap = native_tail;
    C.work_read_cap = read_work;
    C.tail_read_cap = read_tail;
    C.read_cap = read_work + read_tail;
    C.write_cap = write + raw;
    C.raw_reservation = trace_reserve;
    entry_terminal_trace_reserved = trace_reserve;
    C.clock_cap = (DWORD)clocks;
    C.handle_cap = (DWORD)handles;
    return TRUE;
}

static BOOL entry_parse_issuer_birth(Json *view, G2IssuerBirthEvidence *result)
{
    uint64_t issuer_pid, observer_pid, actual_entry, issuer_born, observer_born, actual_born;
    wchar_t born[32];
    char manifest[65], entry_hash[65], id[49];
    G2IssuerBirthEvidence value = {0};

    if (!jeq(view, member(view, 0, "schema"), "g2-independent-issuer-birth/1") ||
        !jeq(view, member(view, 0, "scope"), SCENARIO) ||
        !boolean_member(view, 0, "original_process_handles_observed") ||
        !boolean_member(view, 0, "issuer_image_same_backing") ||
        !boolean_member(view, 0, "source_guards_held_at_entry_birth") ||
        !boolean_member(view, 0, "independent_receipt_readback") ||
        !number_member(view, 0, "issuer_pid", &issuer_pid) || !issuer_pid || issuer_pid > MAXDWORD ||
        !number_member(view, 0, "observer_pid", &observer_pid) || !observer_pid || observer_pid > MAXDWORD ||
        !number_member(view, 0, "entry_pid", &actual_entry) || actual_entry != C.self.pid ||
        issuer_pid == observer_pid || issuer_pid == actual_entry || observer_pid == actual_entry ||
        !wide_string(view, member(view, 0, "issuer_created"), born, _countof(born)) ||
        !root_decimal(born, &issuer_born) ||
        !wide_string(view, member(view, 0, "observer_created"), born, _countof(born)) ||
        !root_decimal(born, &observer_born) ||
        !wide_string(view, member(view, 0, "entry_created"), born, _countof(born)) ||
        !root_decimal(born, &actual_born) || actual_born != C.self.created ||
        !observer_born || observer_born > issuer_born || issuer_born > actual_born ||
        !ascii(view, member(view, 0, "manifest_sha256"), manifest, sizeof(manifest)) ||
        strcmp(manifest, admission.manifest.sha) ||
        !ascii(view, member(view, 0, "entry_sha256"), entry_hash, sizeof(entry_hash)) ||
        strcmp(entry_hash, entry_issuer.sha) ||
        !ascii(view, member(view, 0, "entry_file_id"), id, sizeof(id)) ||
        !g2_source_identity_matches(&entry_issuer.identity, id, (uint64_t)entry_issuer.identity.bytes) ||
        !ascii(view, member(view, 0, "issuer_file_id"), value.issuer_file_id, sizeof(value.issuer_file_id)) ||
        !entry_id(value.issuer_file_id) ||
        !ascii(view, member(view, 0, "issuer_sha256"), value.issuer_sha, sizeof(value.issuer_sha)) ||
        !valid_digest(value.issuer_sha))
        return FALSE;
    value.issuer_pid = (DWORD)issuer_pid;
    value.observer_pid = (DWORD)observer_pid;
    value.issuer_created = issuer_born;
    value.observer_created = observer_born;
    value.receipt_bound = TRUE;
    *result = value;
    return TRUE;
}

static BOOL entry_pin_issuer_birth(Json *runtime)
{
    EntryFile evidence;
    Json view;
    wchar_t expected[PATH_CAP];
    if (!entry_ref(runtime, member(runtime, 0, "independent_issuer_birth_receipt"), &evidence,
                   G2_ISSUER_BIRTH_RECEIPT_CAP) ||
        !join(expected, admission.input_dir, L"issuer_birth_receipt.json") ||
        wcscmp(expected, evidence.path) ||
        !entry_pin_ref(&evidence, C.document, sizeof(C.document)) ||
        !parse(&view, C.document, (size_t)evidence.bytes, C.pt) ||
        !entry_parse_issuer_birth(&view, &issuer_birth_evidence))
        return fail("ENTRY_INDEPENDENT_ISSUER_BIRTH_RECEIPT", C.last_error);
    return TRUE;
}

static BOOL entry_matches_independently_observed_issuer(const G2EntryIssuerWitness *witness)
{
    return issuer_birth_evidence.receipt_bound && witness->process &&
        witness->live_checked && witness->file_checked && witness->no_job && witness->parent_checked &&
        witness->pid == issuer_birth_evidence.issuer_pid &&
        witness->created == issuer_birth_evidence.issuer_created &&
        witness->observed_self_pid == C.self.pid && witness->observed_self_created == C.self.created &&
        witness->observed_parent_pid == witness->pid &&
        !strcmp(witness->file_id, issuer_birth_evidence.issuer_file_id) &&
        !strcmp(witness->file_sha, issuer_birth_evidence.issuer_sha);
}

static BOOL entry_pin_final_documents(Json *plan, BOOL dispatch)
{
    Json certificate;
    size_t index;
    for (index = 0; index < _countof(admission.finals); ++index) {
        const EntryFile *file = &admission.finals[index];
        if (!entry_pin_ref(file, dispatch ? C.document : NULL, dispatch ? sizeof(C.document) : 0))
            return fail("NATIVE_ENTRY_FINAL_DOCUMENT", C.last_error);
        if (!dispatch)
            continue;
        if (!parse(&certificate, C.document, (size_t)file->bytes, C.pt) || !boolean_member(&certificate, 0, "approved"))
            return fail("ENTRY_DISPATCH_FINAL_DOCUMENT_NOT_APPROVED", 0);
        if (index == 1 && (!entry_exact_certificate_scope(&certificate) ||
            !boolean_member(&certificate, 0, "closure_verified") ||
            !boolean_member(&certificate, 0, "bootstrap_and_shutdown_included") ||
            !boolean_member(&certificate, 0, "physical_origin_verified") ||
            !boolean_member(&certificate, 0, "runtime_pin_lifetime_qualified") ||
            !boolean_member(&certificate, 0, "native_entry_transport_and_observer_qualified")))
            return fail("ENTRY_DISPATCH_RUNTIME_CERTIFICATE", 0);
        if (index == 1 && !entry_pin_issuer_birth(&certificate))
            return FALSE;
        if (index == 2 && (!entry_exact_certificate_scope(&certificate) ||
            !boolean_member(&certificate, 0, "normal_complete") ||
            !boolean_member(&certificate, 0, "failure_complete") ||
            !boolean_member(&certificate, 0, "pre_P_bootstrap_covered") ||
            !boolean_member(&certificate, 0, "controller_tail_covered") ||
            !entry_apply_dispatch_limits(plan, &certificate)))
            return fail("ENTRY_DISPATCH_CAPACITY_CERTIFICATE", 0);
    }
    return TRUE;
}

#define G2_ENTRY_PROVIDER_ISSUER_IMAGE CODE_PATH L"\\g2_native_source_issuer_v608.exe"
#define G2_ENTRY_ISSUER_OPEN ((Op)(O_LAST + 67))
#define G2_ENTRY_RECEIPT_SERVER_PID ((Op)(O_LAST + 68))
#define G2_ENTRY_DISPATCH_ARGC 33
#define G2_ENTRY_RECEIPT_ARG 30
#define G2_ENTRY_ACK_ARG 32
#include "g2_ack_reader_identity_v1.h"

/* Checks the actual retained process instance and token. This is not a proof
   that the executable's loaded image is the expected backing object. */
static HANDLE g2_pending_claim(HANDLE handle,const char *kind)
{
    size_t index;
    if (entry_pending.validated) for (index=0;index<C.held_count;++index)
        if (!C.held[index].closed && C.held[index].value==handle && C.held[index].kind &&
            !strcmp(C.held[index].kind,"entry_pending_grant")) {
            C.held[index].kind=kind;return handle;
        }
    return hold(handle,kind);
}
static BOOL g2_entry_issuer_live(HANDLE process, DWORD pid, uint64_t born,
                                 const wchar_t *expected_image, G2EntryIssuerWitness *witness)
{
    FILETIME created = {0}, exited = {0}, kernel = {0}, user = {0};
    DWORD granted = 0, width = PATH_CAP, integrity = 0;
    wchar_t image[PATH_CAP];
    HANDLE token = NULL;
    BOOL member = TRUE;
    if (!process || !pid || !born || !expected_image || !witness) return fail("ENTRY_ISSUER_ARGUMENT", 0);
    if (!root_query_handle(process, PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE, &granted)) {
        C.uncertain = TRUE; return FALSE;
    }
    witness->process = g2_pending_claim(process, "entry_original_issuer_query");
    if (!witness->process || C.uncertain ||
        (DWORD)CALL(O_PID, sizeof(DWORD), 0, GetProcessId(process)) != pid ||
        !CALL(O_TIMES, 32, 0, GetProcessTimes(process, &created, &exited, &kernel, &user)) ||
        ft64(created) != born || ft64(exited) ||
        (DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(process, 0)) != WAIT_TIMEOUT ||
        !CALL(O_IMAGE, sizeof(image), 0, QueryFullProcessImageNameW(process, 0, image, &width)) ||
        width >= PATH_CAP || _wcsicmp(image, expected_image))
        return fail("ENTRY_ISSUER_INSTANCE", C.last_error);
    if (!CALL(O_TOKEN_OPEN, 0, 0, OpenProcessToken(process, TOKEN_QUERY, &token)))
        return fail("ENTRY_ISSUER_TOKEN_OPEN", C.last_error);
    hold(token, "entry_original_issuer_token");
    if (!token_identity(token, TRUE, &integrity) || integrity < SECURITY_MANDATORY_HIGH_RID ||
        !close_held(token) || !CALL(O_JOB_MEMBER, sizeof(member), 0, IsProcessInJob(process, NULL, &member)) || member)
        return fail("ENTRY_ISSUER_TOKEN_OR_JOB", C.last_error);
    witness->pid = pid; witness->created = born; witness->integrity = integrity;
    witness->no_job = TRUE; witness->live_checked = TRUE;
    return TRUE;
}

/* A necessary parent relationship check. It does not prove issuer custody,
 * image backing, or prevent a privileged creator from choosing a parent. */
typedef struct {
    PVOID reserved1, peb;
    PVOID reserved2[2];
    ULONG_PTR unique_pid;
    PVOID inherited_parent_pid;
} G2BasicProcessInformation;
_Static_assert(sizeof(G2BasicProcessInformation) == 48, "x64 process basic ABI");
__declspec(dllimport) LONG NTAPI NtQueryInformationProcess(HANDLE, ULONG, PVOID, ULONG, PULONG);
#define G2_ENTRY_QUERY_PARENT ((Op)(O_LAST + 85))
static BOOL g2_entry_issuer_parent(DWORD issuer_pid, uint64_t issuer_born, G2EntryIssuerWitness *witness)
{
    G2BasicProcessInformation basic = {0};
    ULONG size = 0;
    DWORD own_pid;
    FILETIME created = {0}, exited = {0}, kernel = {0}, user = {0};
    LONG status;
    if (!witness) return fail("ENTRY_PARENT_WITNESS_REQUIRED", 0);
    status = (LONG)CALL(G2_ENTRY_QUERY_PARENT, sizeof(basic), 0,
        NtQueryInformationProcess((HANDLE)(LONG_PTR)-1, 0, &basic, sizeof(basic), &size));
    if (status != 0 || size != sizeof(basic)) return fail("ENTRY_PARENT_QUERY_UNKNOWN", (DWORD)status);
    witness->parent_query_returned = TRUE;
    witness->observed_self_pid = (uint64_t)(ULONG_PTR)basic.unique_pid;
    witness->observed_parent_pid = (uint64_t)(ULONG_PTR)basic.inherited_parent_pid;
    own_pid = (DWORD)CALL(O_PID, sizeof(DWORD), 0, GetProcessId((HANDLE)(LONG_PTR)-1));
    if (!own_pid || (ULONG_PTR)basic.unique_pid != (ULONG_PTR)own_pid ||
        (ULONG_PTR)basic.inherited_parent_pid != (ULONG_PTR)issuer_pid || !issuer_born ||
        !CALL(O_TIMES, 32, 0, GetProcessTimes((HANDLE)(LONG_PTR)-1, &created, &exited, &kernel, &user)))
        return fail("ENTRY_ISSUER_PARENT_INSTANCE", C.last_error);
    witness->observed_self_created = ft64(created);
    if (!witness->observed_self_created || ft64(exited) || issuer_born > witness->observed_self_created)
        return fail("ENTRY_ISSUER_PARENT_INSTANCE", C.last_error);
    witness->parent_checked = TRUE;
    return TRUE;
}

static BOOL g2_entry_bind_provider_issuer(wchar_t **argv)
{
    EntryFile file;
    Pin *pin;
    uint64_t pid, born, raw_handle, manifest_pid, manifest_born;
    wchar_t created[32];
    char observed[49];
    int instance = member(&C.mj, 0, "source_issuer_instance");
    if (!root_decimal(argv[3], &pid) || pid > MAXDWORD || !root_decimal(argv[4], &born) ||
        !root_decimal(argv[5], &raw_handle) ||
        !number_member(&C.mj, instance, "pid", &manifest_pid) || manifest_pid != pid ||
        !wide_string(&C.mj, member(&C.mj, instance, "created"), created, _countof(created)) ||
        !root_decimal(created, &manifest_born) || manifest_born != born ||
        !entry_ref(&C.mj, member(&C.mj, 0, "source_issuer"), &file, 1048576) ||
        _wcsicmp(file.path, G2_ENTRY_PROVIDER_ISSUER_IMAGE))
        return fail("ENTRY_ISSUER_MANIFEST_BINDING", 0);
    if (!g2_entry_issuer_live((HANDLE)(UINT_PTR)raw_handle, (DWORD)pid, born, file.path, &provider_issuer) ||
        !g2_entry_issuer_parent((DWORD)pid, born, &provider_issuer))
        return FALSE;
    pin = pin_file(file.path, file.bytes, file.sha, TRUE, NULL, 0);
    if (!pin) return fail("ENTRY_ISSUER_FILE_PIN", C.last_error);
    identity_text(pin->identity.id, observed);
    if (strcmp(observed, file.identity) || pin->identity.links != 1)
        return fail("ENTRY_ISSUER_FILE_IDENTITY", 0);
    strcpy_s(provider_issuer.file_id, sizeof(provider_issuer.file_id), observed);
    strcpy_s(provider_issuer.file_sha, sizeof(provider_issuer.file_sha), pin->sha);
    provider_issuer.file_checked = TRUE;
    /* Issuer loaded-image backing and continuous custody are separate open gates. */
    return TRUE;
}

/* Capture only a complete, non-aliased inherited vector. A failed or
   partial capture is deliberately UNKNOWN; no speculative close is issued. */
static BOOL g2_pending_capture(wchar_t **argv, BOOL component)
{
    HANDLE standard[3]; uint64_t value; DWORD flags; size_t i,j;
    entry_pending.attempted=TRUE;
    entry_pending.count=(DWORD)(1+2*G2_FORMAL_PROVIDER_COUNT+2);
    g2_entry_clock_guard_enabled=TRUE;g2_entry_pending_untracked=entry_pending.count;
    if (entry_pending.count>G2_PENDING_GRANT_MAX || C.live> C.handle_cap ||
        entry_pending.count>C.handle_cap-C.live) goto unknown;
    standard[0]=(HANDLE)(UINT_PTR)CALL(G2_ENTRY_STD_HANDLE,0,0,GetStdHandle(STD_INPUT_HANDLE));
    standard[1]=(HANDLE)(UINT_PTR)CALL(G2_ENTRY_STD_HANDLE,0,0,GetStdHandle(STD_OUTPUT_HANDLE));
    standard[2]=(HANDLE)(UINT_PTR)CALL(G2_ENTRY_STD_HANDLE,0,0,GetStdHandle(STD_ERROR_HANDLE));
    for (i=0;i<3;++i) if (!standard[i]||standard[i]==INVALID_HANDLE_VALUE) goto unknown;
    for (i=0;i<entry_pending.count;++i) {
        size_t arg=i==0?5:6+i;
        if (!component && i+2==entry_pending.count) arg=G2_ENTRY_RECEIPT_ARG;
        if (!component && i+1==entry_pending.count) arg=G2_ENTRY_ACK_ARG;
        if (!root_decimal(argv[arg],&value) || !value || value>(uint64_t)UINTPTR_MAX-2) goto unknown;
        entry_pending.handles[i]=(HANDLE)(UINT_PTR)value;
        for (j=0;j<3;++j) if (entry_pending.handles[i]==standard[j]) goto unknown;
        for (j=0;j<i;++j) if (entry_pending.handles[i]==entry_pending.handles[j]) goto unknown;
        for (j=0;j<C.held_count;++j) if (!C.held[j].closed && entry_pending.handles[i]==C.held[j].value) goto unknown;
    }
    for (i=0;i<entry_pending.count;++i) {
        flags=0;
        if (!CALL(O_HANDLE_INFO,sizeof(flags),0,GetHandleInformation(entry_pending.handles[i],&flags)) ||
            (flags&(HANDLE_FLAG_INHERIT|HANDLE_FLAG_PROTECT_FROM_CLOSE))!=HANDLE_FLAG_INHERIT) goto unknown;
    }
    for (i=0;i<entry_pending.count;++i) {
        HANDLE held=hold(entry_pending.handles[i],"entry_pending_grant");
        if (held && g2_entry_pending_untracked) --g2_entry_pending_untracked;
        if (!held || C.uncertain) goto unknown;
    }
    entry_pending.validated=TRUE;return TRUE;
unknown:
    entry_pending.unresolved=entry_pending.count;C.uncertain=TRUE;
    return fail("ENTRY_INHERITED_VECTOR_UNKNOWN",C.last_error);
}
static BOOL g2_pending_register_remaining(void)
{
    size_t i,j; BOOL found;
    C.tail=TRUE;
    if (!entry_pending.attempted || !entry_pending.validated) return FALSE;
    for (i=0;i<entry_pending.count;++i) {
        if (entry_pending.early_closed[i]) continue;
        found=FALSE;
        for (j=C.held_count;j>0;--j) if (C.held[j-1].value==entry_pending.handles[i]) {
            found=TRUE;
            if (C.held[j-1].closed) { ++entry_pending.unresolved; C.uncertain=TRUE; }
            else ++entry_pending.already_held;
            break;
        }
        if (!found) {
            if (!hold(entry_pending.handles[i],"entry_pending_unadopted")) { ++entry_pending.unresolved; C.uncertain=TRUE; }
            else ++entry_pending.registered;
        }
    }
    return entry_pending.unresolved==0 && !C.uncertain;
}
static void g2_pending_count_closed(void)
{
    size_t i,j;
    entry_pending.closed=0;
    if (!entry_pending.validated) return;
    for (i=0;i<entry_pending.count;++i) {
        if (entry_pending.early_closed[i]) { ++entry_pending.closed; continue; }
        for (j=C.held_count;j>0;--j) if (C.held[j-1].value==entry_pending.handles[i]) {
            if (C.held[j-1].closed) ++entry_pending.closed;
            break;
        }
    }
    if (entry_pending.count-entry_pending.closed>entry_pending.unresolved)
        entry_pending.unresolved=entry_pending.count-entry_pending.closed;
    if (entry_pending.unresolved) C.uncertain=TRUE;
}

/* This checks the carrier and creator process identity; custody authority stays separate. */
static BOOL g2_entry_adopt_receipt_reader(int argc,wchar_t **argv)
{
 uint64_t value,ack; DWORD flags=0,mode=0; ULONG server_pid=0;
 if(argc!=G2_ENTRY_DISPATCH_ARGC || wcscmp(argv[29],L"--receipt-reader") ||
    wcscmp(argv[31],L"--release-ack-reader") || !root_decimal(argv[G2_ENTRY_RECEIPT_ARG],&value) ||
    !root_decimal(argv[G2_ENTRY_ACK_ARG],&ack) || ack==value ||
    !provider_issuer.process || !provider_issuer.live_checked)return fail("ENTRY_RECEIPT_ARGUMENTS",0);
 if(!entry_pending.validated || entry_pending.count<2 ||
    entry_pending.handles[entry_pending.count-2]!=(HANDLE)(ULONG_PTR)value ||
    entry_pending.handles[entry_pending.count-1]!=(HANDLE)(ULONG_PTR)ack)
    return fail("ENTRY_RECEIPT_PENDING_IDENTITY",0);
 entry_receipt_reader=g2_pending_claim((HANDLE)(ULONG_PTR)value,"entry_receipt_reader_original");
 entry_receipt_observer=provider_issuer.process;
 if(!entry_receipt_reader || C.issue[0] || C.uncertain ||
    !CALL(O_HANDLE_INFO,sizeof(flags),0,GetHandleInformation(entry_receipt_reader,&flags)) ||
    (flags&(HANDLE_FLAG_INHERIT|HANDLE_FLAG_PROTECT_FROM_CLOSE))!=HANDLE_FLAG_INHERIT ||
    !CALL(O_INHERIT,0,0,SetHandleInformation(entry_receipt_reader,HANDLE_FLAG_INHERIT,0)) ||
    !CALL(O_HANDLE_INFO,sizeof(flags),0,GetHandleInformation(entry_receipt_reader,&flags)) ||
    (flags&HANDLE_FLAG_INHERIT) ||
    (DWORD)CALL(G2_ENTRY_FILE_TYPE,0,0,GetFileType(entry_receipt_reader))!=FILE_TYPE_PIPE ||
    !CALL(G2_ENTRY_PIPE_STATE,sizeof(mode),0,GetNamedPipeHandleStateW(entry_receipt_reader,&mode,NULL,NULL,NULL,NULL,0)) ||
    (mode&(PIPE_NOWAIT|PIPE_READMODE_MESSAGE))!=(PIPE_NOWAIT|PIPE_READMODE_MESSAGE) ||
    !CALL(G2_ENTRY_RECEIPT_SERVER_PID,sizeof(server_pid),0,GetNamedPipeServerProcessId(entry_receipt_reader,&server_pid)) ||
    server_pid!=provider_issuer.pid || C.issue[0] || C.uncertain)
  return fail("ENTRY_RECEIPT_CARRIER_UNBOUND",C.last_error);
 entry_ack_reader=g2_pending_claim((HANDLE)(ULONG_PTR)ack,"entry_release_ack_reader_original");
 return g2_ack_reader_identity(entry_ack_reader,entry_receipt_reader,provider_issuer.pid,
                               G2_ENTRY_FILE_TYPE,G2_ENTRY_PIPE_STATE,G2_ENTRY_RECEIPT_SERVER_PID);
}

#if !G2_NATIVE_ENTRY_RELEASE
static int g2_entry_issuer_identity_component(int argc, wchar_t **argv)
{
    G2EntryIssuerWitness wrong = {0}, correct = {0};
    uint64_t pid, born;
    HANDLE process = NULL;
    BOOL rejected = FALSE, accepted = FALSE, closed;
    if (argc != 5 || !root_decimal(argv[2], &pid) || pid > MAXDWORD ||
        !root_decimal(argv[3], &born) || born == UINT64_MAX || !g2_chain_open_meter(SOURCE_CAP, 64)) return 2;
    process = (HANDLE)(ULONG_PTR)CALL(G2_ENTRY_ISSUER_OPEN, 0, 0,
                  OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE, TRUE, (DWORD)pid));
    if (!process) goto finish;
    rejected = !g2_entry_issuer_live(process, (DWORD)pid, born + 1, argv[4], &wrong) &&
               !strcmp(C.issue, "ENTRY_ISSUER_INSTANCE");
    C.tail = TRUE;
    if (!close_held(process) || !rejected) goto finish;
    C.issue[0] = 0; C.issue_error = 0; C.tail = FALSE;
    process = (HANDLE)(ULONG_PTR)CALL(G2_ENTRY_ISSUER_OPEN, 0, 0,
                  OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE, TRUE, (DWORD)pid));
    if (!process) goto finish;
    accepted = g2_entry_issuer_live(process, (DWORD)pid, born, argv[4], &correct);
finish:
    C.tail = TRUE; closed = release_all();
    printf("{\"state\":\"%s\",\"issue\":\"%s\",\"wrong_birth_rejected\":%s,"
           "\"actual_instance_accepted\":%s,\"pid\":%lu,\"created\":\"%llu\","
           "\"integrity\":%lu,\"no_job\":%s,\"known_handles\":%zu,\"formal_starts\":0}\n",
           rejected && accepted && closed ? "PASS" : "INCOMPLETE", C.issue,
           rejected?"true":"false", accepted?"true":"false", correct.pid,
           (unsigned long long)correct.created, correct.integrity, correct.no_job?"true":"false", C.live);
    return rejected && accepted && closed ? 0 : 2;
}
#endif

static BOOL entry_read_protected_plan(const wchar_t *path,const char *digest,BOOL dispatch)
{
    HANDLE file;
    Identity id;
    Json view;
    char sha[65];
    wchar_t expected[PATH_CAP];
    file=open_file(path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);
    if (!file||!file_identity(file,path,&id,FALSE)||id.links!=1||id.bytes<=0||id.bytes>32768||
        !acl_read_only(file,TRUE,NULL)||!hash_handle(file,&id,sha,C.report,sizeof(C.report))||
        strcmp(sha,digest)||!parse(&view,C.report,(size_t)id.bytes,C.dt)||
        !entry_plan_shape(&view,&admission))
        return fail("NATIVE_ENTRY_PLAN_NOT_ADMITTED",C.last_error);
    if (dispatch && (!join(expected, admission.input_dir, L"execution_plan.json") || wcscmp(path, expected)))
        return fail("ENTRY_DISPATCH_PLAN_EXACT_PATH", 0);
    entry_plan.handle = file;
    entry_plan.identity = id;
    wcscpy_s(entry_plan.path, PATH_CAP, path);
    strcpy_s(entry_plan.sha, sizeof(entry_plan.sha), sha);
    if (!entry_pin_dir(admission.root_dir,admission.root_dir_id)||
        !entry_pin_dir(admission.input_dir,admission.input_dir_id)||
        !entry_pin_ref(&admission.manifest,C.manifest,sizeof(C.manifest))||
        !entry_bind_manifest())return fail("NATIVE_ENTRY_BOUND_FILES",C.last_error);
    if(dispatch && !serialized_same(&view,member(&view,0,"r8_qpc_window"),
                                    &C.mj,member(&C.mj,0,"r8_qpc_window")))
        return fail("ENTRY_PLAN_MANIFEST_CLOCK_WINDOW_MISMATCH",0);
    if(!entry_pin_ref(&admission.root,NULL,0))return fail("NATIVE_ENTRY_BOUND_FILES",C.last_error);
    if(!C.pin_count||!g2_issue_root_source_grant(&C.pins[C.pin_count-1],&prepared_root_source))
        return fail("NATIVE_ENTRY_ROOT_FORWARD_PREPARE",C.last_error);
    return entry_pin_final_documents(&view, dispatch);
}

#if !G2_NATIVE_ENTRY_RELEASE
static void fixture_ref(const wchar_t *path,const char *id,const char *sha,uint64_t bytes)
{
    appendf("{\"path\":");
    wide_json(path);
    appendf(",\"identity\":\"%s\",\"sha256\":\"%s\",\"bytes\":%llu}",id,sha,(unsigned long long)bytes);
}

static BOOL fixture_plan(DWORD fault)
{
    wchar_t file[PATH_CAP];
    const wchar_t *names[]={L"joint_proof.json",L"runtime_certificate.json",L"capacity_certificate.json"};
    char id[49];
    Json view;
    size_t index;
    EntryAdmission decoded = {0};
    const wchar_t *input=G2_ATTEMPT_PREFIX L"8";
    C.report_used=0;C.report_overflow=FALSE;
    appendf("{\"schema\":\"g2-qualified-formal-execution-plan/1\",\"approved\":true,"
      "\"genuine_Grant_issued\":true,\"runs\":%u,\"automatic_reruns\":0,"
      "\"qualification\":{\"full_G4\":%s,\"full_B_H\":true,\"all_R1_R8\":true,"
      "\"remaining_one_attempt\":true,\"all_owners_priced\":true},"
      "\"entry_authority\":{\"pid\":%u,\"created\":\"%u\"},\"control_directory\":{\"path\":",
      fault==1?2u:1u,fault==2?"false":"true",fault==3?71u:70u,fault==4?81u:80u);
    wide_json(G2_ATTEMPT_PREFIX L"8_ROOT");
    appendf(",\"identity\":\"111111111111111111111111111111111111111111111111\"},"
            "\"input_directory\":{\"path\":");
    wide_json(input);
    appendf(",\"identity\":\"222222222222222222222222222222222222222222222222\"},\"manifest\":");
    if(!join(file,input,L"manifest.json"))return FALSE;
    fixture_ref(file,"333333333333333333333333333333333333333333333333",G2_ROOT_SHA,2450);
    appendf(",\"Root\":");
    fixture_ref(G2_ROOT_IMAGE,"444444444444444444444444444444444444444444444444",
                fault==8?"f004e5c75bfc15095658720902ed7077981ed95aebffb39a78c89a8194566b7d":
                fault==5?"ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff":G2_ROOT_SHA,
                fault==9?G2_ROOT_BYTES+1ULL:G2_ROOT_BYTES);
    appendf(",\"final_document_bindings\":[");
    for(index=0;index<_countof(names);++index){
        if(!join(file,input,(fault==6&&index==0)?L"extra.json":names[index]))return FALSE;
        memset(id,(fault==7&&index==0)?'3':(int)('5'+index),48);id[48]=0;
        if(index)appendf(",");
        fixture_ref(file,id,G2_ROOT_SHA,1024);
    }
    appendf("]}");
    return !C.report_overflow&&parse(&view,C.report,C.report_used,C.dt)&&entry_plan_shape(&view,&decoded);
}

static BOOL fixture_manifest(DWORD fault)
{
    static const DWORD expected[] = {8192, 8192, 0, 8192, 0, 409600};
    static const char *const expected_issues[] = {
        "", "NATIVE_ENTRY_MANIFEST_CONTROL_DIRECTORIES", "NATIVE_ENTRY_MANIFEST_CONTROL_DIRECTORIES",
        "NATIVE_ENTRY_MANIFEST_JOINT_PROOF", "NATIVE_ENTRY_MANIFEST_JOINT_PROOF",
        "NATIVE_ENTRY_MANIFEST_JOINT_PROOF", "NATIVE_ENTRY_MANIFEST_RAW_CAPS",
        "NATIVE_ENTRY_MANIFEST_RAW_CAPS", "NATIVE_ENTRY_MANIFEST_RUN_SCOPE",
        "NATIVE_ENTRY_MANIFEST_RUN_SCOPE"
    };
    EntryAdmission candidate = {0};
    EntryFile *joint = &candidate.finals[G2_JOINT_PROOF_INDEX];
    Json view;
    const char id[] = "555555555555555555555555555555555555555555555555";
    const char alternate_sha[] = "ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff";
    size_t index;
    BOOL valid;

    wcscpy_s(candidate.root_dir, PATH_CAP, G2_ATTEMPT_PREFIX L"8_ROOT");
    wcscpy_s(candidate.input_dir, PATH_CAP, G2_ATTEMPT_PREFIX L"8");
    if (!join(joint->path, candidate.input_dir, L"joint_proof.json"))
        return FALSE;
    strcpy_s(joint->sha, sizeof(joint->sha), G2_ROOT_SHA);
    joint->bytes = 1024;

    C.report_used = 0;
    C.report_overflow = FALSE;
    C.issue[0] = 0;
    appendf("{\"schema\":\"g2-supervised-native-attempt/1\",\"approved\":true,"
            "\"runs\":%u,\"automatic_reruns\":%u,\"root_control_root\":",
            fault == 8 ? 2U : 1U, fault == 9 ? 1U : 0U);
    wide_json(fault == 1 ? candidate.input_dir : candidate.root_dir);
    appendf(",\"control_root\":");
    wide_json(fault == 2 ? candidate.root_dir : candidate.input_dir);
    appendf(",\"joint_proof\":");
    fixture_ref(fault == 3 ? G2_ATTEMPT_PREFIX L"9\\joint_proof.json" : joint->path,
                id, fault == 4 ? alternate_sha : joint->sha, fault == 5 ? 1025 : joint->bytes);
    if (fault == 10)
        appendf(",\"joint_proof\":null");
    appendf(",\"root_stdout_cap\":%u,\"root_stderr_cap\":8192,"
            "\"outer_stdout_cap\":0,\"outer_stderr_cap\":%u}",
            fault == 6 ? 8193U : 0U, fault == 7 ? (unsigned)PAYLOAD_CAP : 409600U);

    if (C.report_overflow)
        return FALSE;
    if (fault == _countof(expected_issues))
        return !parse(&view, C.report, C.report_used, C.dt);
    if (!parse(&view, C.report, C.report_used, C.dt))
        return FALSE;
    valid = entry_manifest_layout(&view, &candidate);
    if (!fault)
        return valid && memcmp(candidate.raw_caps, expected, sizeof(expected)) == 0;

    for (index = 0; index < _countof(candidate.raw_caps); ++index)
        if (candidate.raw_caps[index])
            return FALSE;
    return !valid && strcmp(C.issue, expected_issues[fault]) == 0;
}

static int entry_selftest(void)
{
    const char frame[]=G2_PLAN_PREFIX G2_ROOT_SHA "\n"
        "D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\fixture.json\n";
    char digest[65], broken[sizeof(frame)];
    wchar_t path[PATH_CAP];
    DWORD index;
    C.self.pid=70;C.self.created=80;
    if(!fixture_plan(0))return 2;
    for(index=1;index<=9;++index)if(fixture_plan(index))return 2;
    if(!entry_frame(frame,sizeof(frame)-1,path,digest)||strcmp(digest,G2_ROOT_SHA)||
       wcscmp(path,RESEARCH_PATH L"\\fixture.json")||
       entry_frame(frame,sizeof(frame)-2,path,digest))
        return 2;
    memcpy(broken,frame,sizeof(frame));
    broken[sizeof(G2_PLAN_PREFIX)-1]='A';
    if(entry_frame(broken,sizeof(frame)-1,path,digest))return 2;
    memcpy(broken,frame,sizeof(frame));
    broken[sizeof(G2_PLAN_PREFIX)-1+65]=0;
    if(entry_frame(broken,sizeof(frame)-1,path,digest))return 2;
    for (index = 0; index <= 10; ++index)
        if (!fixture_manifest(index)) {
            fprintf(stderr, "manifest fixture %lu failed\n", index);
            return 2;
        }
    printf("{\"selftest\":\"PASS\",\"approved_fixture_shapes\":1,\"rejected_fixture_shapes\":9,"
           "\"valid_frames\":1,\"rejected_frames\":3,\"matched_manifest_layouts\":1,"
           "\"rejected_manifest_layouts\":10,\"body_reads\":0,\"formal_starts\":0}\n");
    return 0;
}

#endif

/* Conservative pre-dispatch floor: current held handles plus 110 selected
   tail calls at the named terminal cut, six future guards, and two potential
   new handles. Some current handles may close earlier. Full costs remain open. */
static BOOL g2_entry_enable_seal_floor(void)
{
    uint64_t slots=(uint64_t)C.live+g2_entry_pending_untracked+G2_ENTRY_SEAL_EXTRA_SLOTS;
    if (!g2_entry_clock_guard_enabled || !entry_pending.validated || C.tail || C.uncertain ||
        C.tail_calls+slots>C.tail_cap || C.native_tail+6ULL*slots>C.native_tail_cap ||
        C.clocks+C.freq_calls+3ULL*slots>C.clock_cap)
        return fail("ENTRY_SEAL_CONSERVATIVE_FLOOR_NOT_RESERVED",ERROR_NOT_ENOUGH_QUOTA);
    g2_entry_cleanup_extra=G2_ENTRY_SEAL_EXTRA_SLOTS;return TRUE;
}

/* Check the already issued local grants without consuming or clearing their
   inheritance flags. ROOT verifies its own loaded backing after creation. */
static BOOL entry_check_parent_source_grants(const Pin *self, const EntryFile *root,
        const G2RootSourceGrant *parent_grant, const G2RootSourceGrant *root_grant)
{
    HANDLE handles[4];
    Identity parent_id, root_id;
    HMODULE loaded;
    LONG status = -1;
    if (!self || !self->handle || self->identity.links != 1 ||
        self->identity.bytes < G2_MAP_SIZE || !safe_path(self->path) ||
        !valid_digest(self->sha) || !root || !safe_path(root->path) ||
        root->bytes < G2_MAP_SIZE || !entry_id(root->identity) ||
        !valid_digest(root->sha) || !parent_grant || !root_grant ||
        C.tail || C.issue[0] || C.uncertain)
        return fail("ENTRY_PARENT_GRANT_SCOPE", 0);
    handles[0] = parent_grant->metadata;
    handles[1] = parent_grant->mapping;
    handles[2] = root_grant->metadata;
    handles[3] = root_grant->mapping;
    for (size_t i = 0; i < _countof(handles); ++i) {
        BYTE object[56] = {0};
        ULONG used = 0;
        DWORD rights = 0, flags = 0;
        size_t held = 0;
        if (!handles[i] || handles[i] == INVALID_HANDLE_VALUE)
            return fail("ENTRY_PARENT_GRANT_MISSING", 0);
        for (size_t j = 0; j < i; ++j)
            if (handles[j] == handles[i])
                return fail("ENTRY_PARENT_GRANT_ALIAS", 0);
        for (size_t j = 0; j < C.held_count; ++j)
            if (C.held[j].value == handles[i] && !C.held[j].closed && !C.held[j].issued)
                ++held;
        if (held != 1)
            return fail("ENTRY_PARENT_GRANT_NOT_HELD", 0);
        if ((LONG)CALL(O_ROOT_OBJECT, sizeof(object), 0,
            NtQueryObject(handles[i], 0, object, sizeof(object), &used)) != 0 || used != sizeof(object))
            return fail("ENTRY_PARENT_GRANT_ACCESS_QUERY", C.last_error);
        memcpy(&rights, object + sizeof(DWORD), sizeof(rights));
        if (rights != (DWORD)(i % 2 ? SECTION_MAP_READ : G2_SOURCE_OBSERVER_ACCESS) ||
            !CALL(O_HANDLE_INFO, sizeof(flags), 0, GetHandleInformation(handles[i], &flags)) ||
            flags != HANDLE_FLAG_INHERIT)
            return fail("ENTRY_PARENT_GRANT_RIGHTS_OR_FLAGS", C.last_error);
    }
    if (!file_identity(parent_grant->metadata, self->path, &parent_id, FALSE) ||
        !file_identity(root_grant->metadata, root->path, &root_id, FALSE) ||
        memcmp(parent_id.id, self->identity.id, sizeof(parent_id.id)) ||
        parent_id.bytes != self->identity.bytes || parent_id.links != 1 ||
        !g2_source_identity_matches(&root_id, root->identity, root->bytes) || root_id.links != 1 ||
        !same_file_end(self->handle, &self->identity))
        return fail("ENTRY_PARENT_GRANT_SOURCE_OBJECT", C.last_error);
    loaded = (HMODULE)(ULONG_PTR)CALL(G2_OP_MODULE_HOLD, 0, 0, GetModuleHandleW(NULL));
    if (!loaded || !g2_map_same_backing(loaded, parent_grant->mapping, &status) || status != 0)
        return fail("ENTRY_PARENT_SOURCE_BACKING", (DWORD)status);
    return TRUE;
}

static BOOL entry_qualify_root_parent_handoff(void)
{
    entry_root_parent_binding_qualified = FALSE;
    if (!C.self_role_verified || !entry_issuer_actual_verified ||
        !entry_matches_independently_observed_issuer(&provider_issuer) ||
        !entry_pending.validated || entry_pending.count != G2_PENDING_GRANT_MAX ||
        entry_pending.unresolved || C.issue[0] || C.uncertain)
        return fail("ENTRY_PARENT_INDEPENDENT_AUTHORITY_PENDING", 0);
    if (!entry_check_parent_source_grants(&entry_issuer, &admission.root,
            &prepared_parent_source, &prepared_root_source))
        return FALSE;
    entry_root_parent_binding_qualified = TRUE;
    return TRUE;
}

#include "../g2_manifest_qpc_window_v1.h"

static BOOL entry_run_formal_transition(void)
{
    char s_sha[65];
    if (!ascii(&C.mj, member(&C.mj, member(&C.mj, 0, "supervisor"), "sha256"), s_sha, sizeof(s_sha)))
        return fail("ENTRY_DISPATCH_S_BINDING", 0);
    if (!g2_entry_enable_seal_floor()) return FALSE;
    if (!g2_manifest_qpc_window(&C.mj,G2_QPC_ENTRY,&g2_entry_work_deadline) ||
        !entry_qualify_root_parent_handoff()) return FALSE;
    return g2_dispatch_protected_entry(&dispatch_state, admission.root_dir, admission.root_dir_id,
        admission.input_dir, admission.raw_caps, admission.root.path, admission.manifest.path,
        admission.root.sha, admission.manifest.sha, entry_plan.sha, s_sha,
        &entry_issuer, &entry_plan, &prepared_root_source, &prepared_parent_source, &g2_root_providers, g2_entry_work_deadline,
        provider_issuer.process, provider_issuer.pid, provider_issuer.created);
}

#if !G2_NATIVE_ENTRY_RELEASE
static int entry_dispatch_allocation_selftest(void)
{
    static const char valid[] = "{\"entry_limits\":{\"work_calls\":600,\"tail_calls\":400,"
        "\"work_native_calls\":4700,\"tail_native_calls\":2600,\"work_read_bytes\":400000,"
        "\"tail_read_bytes\":400000,\"own_write_bytes\":200000,\"clock_reads\":8192,"
        "\"handles\":64,\"named_bytes\":4194304,\"work_seconds\":90,\"deadline_seconds\":120}}";
    static const char missing[] = "{}";
    Json plan, certificate;

    if (!parse(&plan, valid, sizeof(valid) - 1, C.mt) ||
        !parse(&certificate, valid, sizeof(valid) - 1, C.dt) ||
        !entry_apply_dispatch_limits(&plan, &certificate) ||
        C.work_cap != 600 || C.tail_cap != 400 || C.read_cap != 800000)
        return 2;
    C.raw_reservation = 0;
    admission.raw_caps[0] = (DWORD)PAYLOAD_CAP;
    if (entry_apply_dispatch_limits(&plan, &certificate) ||
        strcmp(C.issue, "ENTRY_DISPATCH_BOOTSTRAP_OR_RAW_ALLOCATION"))
        return 2;
    C.issue[0] = 0;
    if (!parse(&certificate, missing, sizeof(missing) - 1, C.dt) ||
        entry_apply_dispatch_limits(&plan, &certificate) ||
        strcmp(C.issue, "ENTRY_DISPATCH_ALLOCATION_NOT_BOUND"))
        return 2;
    printf("{\"state\":\"PASS\",\"bound_allocation\":true,\"reject_raw_oversubscription\":true,"
           "\"reject_unbound_allocation\":true,\"formal_starts\":0}\n");
    return 0;
}

#endif

static BOOL entry_stdout_before_deadline(void)
{
    LARGE_INTEGER sampled;
    if (!tick(&sampled))
        return FALSE;
    if (!((double)sampled.QuadPart/(double)C.frequency.QuadPart < C.deadline))
        return fail("ENTRY_STDOUT_DEADLINE",WAIT_TIMEOUT);
    return TRUE;
}

static BOOL entry_emit_terminal_summary(void)
{
    uint64_t size=C.report_used,reserved=entry_terminal_trace_reserved,other,physical=size;
    size_t i,j;
    DWORD written=0,error;
    BOOL sent,before_cutoff;
    if(entry_terminal_write_issued)
        return fail("ENTRY_STDOUT_NO_RETRY",ERROR_OPERATION_ABORTED);
    if(!entry_summary_target || entry_summary_target==INVALID_HANDLE_VALUE || entry_stdout_prefix_unknown)
        return fail("ENTRY_STDOUT_CHANNEL_UNKNOWN",ERROR_INVALID_HANDLE);
    if(C.report_overflow || !size || size>=G2_ENTRY_SUMMARY_CAP)
        return fail("ENTRY_STDOUT_RESERVATION",ERROR_NOT_ENOUGH_QUOTA);
    for(i=0;i<(size_t)size;++i)
        if(C.report[i]==(char)0x0a) ++physical;
    if(physical>=G2_ENTRY_SUMMARY_CAP || reserved>C.raw_reservation ||
       (reserved && physical>reserved))
        return fail("ENTRY_STDOUT_RESERVATION",ERROR_NOT_ENOUGH_QUOTA);
    other=C.raw_reservation-reserved;
    if(C.write_requests>C.write_cap || other>C.write_cap-C.write_requests ||
       physical>C.write_cap-C.write_requests-other)
        return fail("ENTRY_STDOUT_WRITE_BUDGET",ERROR_NOT_ENOUGH_QUOTA);
    C.tail=TRUE;
    if(C.tail_calls>=C.tail_cap || C.clocks+C.freq_calls+2ULL>C.clock_cap || !native_room(5))
        return fail("ENTRY_STDOUT_TAIL_RESERVE",ERROR_NOT_ENOUGH_QUOTA);
    /* Expand the existing text-mode wire bytes in place before the last
       admission sample. No CRT buffer owns the terminal summary. */
    i=(size_t)size;j=(size_t)physical;
    while(i) {
        char value=C.report[--i];
        C.report[--j]=value;
        if(value==(char)0x0a) C.report[--j]=(char)0x0d;
    }
    if(!entry_stdout_before_deadline() || !primary_charge())
        return FALSE;
    /* This report is a pre-write snapshot. Its external observer owns the
       terminal write/exit receipt; the report cannot contain its own return. */
    entry_terminal_write_issued=TRUE;
    ++C.tail_calls;
    C.raw_reservation=other;
    C.write_requests+=physical;
    SetLastError(0);
    sent=WriteFile(entry_summary_target,C.report,(DWORD)physical,&written,NULL);
    error=capture_error();
    before_cutoff=entry_stdout_before_deadline();
    if(!sent || written>physical) {
        C.uncertain=TRUE;
        return fail("ENTRY_STDOUT_RESULT_UNKNOWN",error);
    }
    C.returned_writes+=written;
    if(written!=physical)
        return fail("ENTRY_STDOUT_SHORT_WRITE",ERROR_WRITE_FAULT);
    return before_cutoff;
}

static BOOL entry_dispatch_summary(BOOL ok)
{
    size_t index;
    C.report_used = 0;
    C.report_overflow = FALSE;
    appendf("{\"state\":\"%s\",\"issue\":\"%s\",\"create_issued\":%s,\"create_known\":%s,"
           "\"create_returned\":%s,\"create_error\":%lu,\"create_slot_ownership\":\"%s\","
           "\"raw_create_slots\":[\"%llu\",\"%llu\",%lu,%lu],\"resume_issued\":%s,\"root_pid\":%lu,"
           "\"root_created\":\"%llu\",\"root_exited\":\"%llu\",\"root_exit\":%lu,"
           "\"terminal\":%s,\"stop_issued\":%s,\"stop_returned\":%s,\"retained\":%s,"
           "\"claim\":\"%s\",\"joined\":%s,\"sealed\":%s,\"formal_native_starts\":\"%s\","
           "\"work_calls\":%llu,\"tail_calls\":%llu,\"native_work_calls\":%llu,\"native_tail_calls\":%llu,"
           "\"source_requests\":%llu,\"write_requests\":%llu,"
           "\"known_handles\":%zu,\"root_receipt_sha\":\"%s\",\"S_receipt_sha\":\"%s\",\"Y_final\":",
        ok ? "ENTRY_ROLE_RECEIPTS_JOINED" : dispatch_state.retained ? "ENTRY_ORIGINALS_RETAINED_UNKNOWN" : "ENTRY_INCOMPLETE",
        C.issue, dispatch_state.birth.create_issued ? "true" : "false",
        dispatch_state.birth.create_result_known ? "true" : "false", dispatch_state.birth.create_returned ? "true" : "false",
        dispatch_state.birth.create_error,
        !dispatch_state.birth.create_issued ? "NOT_ISSUED" :
            dispatch_state.birth.process && dispatch_state.birth.main_thread ? "ORIGINALS_OBTAINED" :
            dispatch_state.birth.resume_verified ? "ORIGINAL_THREAD_RELEASE_REQUESTED" : "UNKNOWN_OR_PARTIAL",
        (unsigned long long)(UINT_PTR)dispatch_state.birth.raw_slots.hProcess,
        (unsigned long long)(UINT_PTR)dispatch_state.birth.raw_slots.hThread,
        dispatch_state.birth.raw_slots.dwProcessId, dispatch_state.birth.raw_slots.dwThreadId,
        dispatch_state.birth.resume_issued ? "true" : "false", dispatch_state.keeper.root_pid,
        (unsigned long long)dispatch_state.keeper.root_created, (unsigned long long)dispatch_state.keeper.root_exited,
        dispatch_state.keeper.root_exit, dispatch_state.terminal ? "true" : "false",
        dispatch_state.stop_issued ? "true" : "false", dispatch_state.stop_returned ? "true" : "false",
        dispatch_state.retained ? "true" : "false", dispatch_state.claim.digest,
        dispatch_state.receipts.joined ? "true" : "false", dispatch_state.keeper.all_sealed ? "true" : "false",
        dispatch_state.birth.resume_issued ? "VERIFY_FROM_INDEPENDENT_S_P_RECEIPTS" : "0",
        (unsigned long long)C.work_calls, (unsigned long long)C.tail_calls,
        (unsigned long long)C.native_work, (unsigned long long)C.native_tail, (unsigned long long)C.source_read_requests,
        (unsigned long long)C.write_requests, C.live, dispatch_state.receipts.sha[0], dispatch_state.receipts.sha[1]);
    if (dispatch_state.terminal)
        appendf("{\"total\":%lu,\"active\":%lu,\"pid_list_empty\":true}",
                dispatch_state.final_y.BasicInfo.TotalProcesses, dispatch_state.final_y.BasicInfo.ActiveProcesses);
    else
        appendf("null");
    if (dispatch_state.root_terminal_memory_observed)
        appendf(",\"root_terminal_memory\":{\"state\":\"OBSERVED_ORIGINAL_HANDLE\","
                "\"peak_working\":%llu,\"peak_commit\":%llu}",
                (unsigned long long)dispatch_state.root_terminal_peak_working,
                (unsigned long long)dispatch_state.root_terminal_peak_commit);
    else
        appendf(",\"root_terminal_memory\":{\"state\":\"UNKNOWN\",\"peak_working\":null,\"peak_commit\":null}");
    appendf(",\"raw\":[");
    for (index = 0; index < _countof(dispatch_state.lanes); ++index) {
        char id[49];
        const Sink *lane = &dispatch_state.lanes[index];
        if (lane->initial.links != 1) {
            appendf("%snull", index ? "," : "");
            continue;
        }
        identity_text(lane->finalized ? lane->final_id.id : lane->initial.id, id);
        appendf("%s{\"identity\":\"%s\",\"bytes\":", index ? "," : "", id);
        if (lane->finalized)
            appendf("%llu,\"sha256\":\"%s\",\"eof\":true}", (unsigned long long)lane->final_id.bytes, lane->sha);
        else
            appendf("null,\"sha256\":null,\"eof\":false}");
    }
    appendf("],\"stdout_reservation_bytes\":%llu,", (unsigned long long)
            (C.raw_reservation >= entry_terminal_trace_reserved ? entry_terminal_trace_reserved : 0));
    trace_json();
    appendf(",\"entry_inherited_custody\":{\"attempted\":%s,\"validated\":%s,\"count\":%lu,"
            "\"already_held\":%lu,\"registered_on_cleanup\":%lu,\"closed\":%lu,\"unresolved\":%lu,"
            "\"clock_guard\":%s,\"pending_untracked\":%lu,\"clock_used\":%llu,\"clock_cap\":%lu,"
            "\"work_window_enabled\":%s,\"work_window_expired\":%s,\"cutoff_qpc\":\"%llu\",\"qpc_frequency\":\"%llu\",\"cleanup_extra\":%lu}",
            entry_pending.attempted?"true":"false",entry_pending.validated?"true":"false",entry_pending.count,
            entry_pending.already_held,entry_pending.registered,entry_pending.closed,entry_pending.unresolved,
            g2_entry_clock_guard_enabled?"true":"false",g2_entry_pending_untracked,
            (unsigned long long)(C.clocks+C.freq_calls),C.clock_cap,g2_entry_work_window_enabled?"true":"false",
            g2_entry_work_window_expired?"true":"false",(unsigned long long)g2_entry_cutoff_qpc,
            (unsigned long long)C.frequency.QuadPart,g2_entry_cleanup_extra);
    appendf(",\"provider_issuer\":{\"pid\":%lu,\"created\":\"%llu\",\"integrity\":%lu,"
            "\"no_job\":%s,\"live_checked\":%s,\"file_checked\":%s,\"file_id\":\"%s\","
            "\"file_sha256\":\"%s\",\"parent_query_returned\":%s,\"parent_checked\":%s,"
            "\"observed_self_pid\":\"%llu\",\"observed_parent_pid\":\"%llu\",\"observed_self_created\":\"%llu\","
            "\"mapped_backing\":\"UNKNOWN\",\"custody\":\"UNKNOWN\"}",
            provider_issuer.pid, (unsigned long long)provider_issuer.created, provider_issuer.integrity,
            provider_issuer.no_job?"true":"false", provider_issuer.live_checked?"true":"false",
            provider_issuer.file_checked?"true":"false", provider_issuer.file_id, provider_issuer.file_sha,
            provider_issuer.parent_query_returned?"true":"false", provider_issuer.parent_checked?"true":"false",
            (unsigned long long)provider_issuer.observed_self_pid, (unsigned long long)provider_issuer.observed_parent_pid,
            (unsigned long long)provider_issuer.observed_self_created);
    appendf(",\"extended_api_names\":{\"%u\":\"CreateFileMappingW\","
            "\"%u\":\"MapViewOfFile\",\"%u\":\"VirtualQuery\","
            "\"%u\":\"NtAreMappedFilesTheSame\",\"%u\":\"UnmapViewOfFile\","
            "\"%u\":\"GetModuleHandleW\",\"%u\":\"FreeLibrary\","
            "\"%u\":\"ReadFile_preflight\",\"%u\":\"GetStdHandle\","
            "\"%u\":\"GetFileType\",\"%u\":\"MultiByteToWideChar\","
            "\"%u\":\"CreateProcessW_suspended\",\"%u\":\"GetProcessIdOfThread\","
            "\"%u\":\"SetFilePointerEx\",\"%u\":\"OpenThreadToken\","
            "\"%u\":\"GetNamedPipeHandleStateW\",\"%u\":\"PeekNamedPipe\","
            "\"%u\":\"NtQueryInformationProcess_Parent\",\"%u\":\"GetNamedPipeServerProcessId\","
            "\"%u\":\"GetModuleHandleW_ack_compare\",\"%u\":\"GetProcAddress_ack_compare\","
            "\"%u\":\"CompareObjectHandles_ack_receipt\",\"%u\":\"GetNamedPipeInfo_ack_reader\","
            "\"%u\":\"GetStdHandle_root_offer\",\"%u\":\"GetFileType_root_offer\","
            "\"%u\":\"GetNamedPipeServerProcessId_root_offer\",\"%u\":\"GetNamedPipeHandleStateW_root_offer\"}}\n",
            (unsigned)G2_OP_SECTION, (unsigned)G2_OP_VIEW, (unsigned)G2_OP_VIEW_INFO,
            (unsigned)G2_OP_SAME_BACKING, (unsigned)G2_OP_UNMAP, (unsigned)G2_OP_MODULE_HOLD,
            (unsigned)G2_OP_MODULE_RELEASE, (unsigned)G2_ENTRY_INPUT, (unsigned)G2_ENTRY_STD_HANDLE,
            (unsigned)G2_ENTRY_FILE_TYPE, (unsigned)G2_ENTRY_UTF8, (unsigned)G2_ROOT_BIRTH_CREATE,
            (unsigned)G2_ROOT_BIRTH_THREAD_PROCESS, (unsigned)G2_ENTRY_CLAIM_SEEK,
            (unsigned)G2_ENTRY_THREAD_TOKEN_QUERY, (unsigned)G2_ENTRY_PIPE_STATE, (unsigned)G2_ENTRY_PIPE_PEEK,
            (unsigned)G2_ENTRY_QUERY_PARENT, (unsigned)G2_ENTRY_RECEIPT_SERVER_PID,
            (unsigned)G2_ACK_LOOKUP_MODULE, (unsigned)G2_ACK_LOOKUP_COMPARE,
            (unsigned)G2_ACK_COMPARE_OBJECT, (unsigned)G2_ACK_PIPE_INFO,
            (unsigned)G2_ENTRY_OFFER_STDOUT,(unsigned)G2_ENTRY_OFFER_FILE_TYPE,(unsigned)G2_ENTRY_OFFER_SERVER_PID,
            (unsigned)G2_ENTRY_OFFER_PIPE_MODE);
    return entry_emit_terminal_summary();
}

static BOOL entry_finish_summary(BOOL ok)
{
    DWORD kind;
    C.tail=TRUE;
    if(entry_stdout_prefix_unknown || (dispatch_state.root_offer_issued && !dispatch_state.root_offer_committed))
        return fail("ENTRY_STDOUT_PREFIX_UNKNOWN",ERROR_WRITE_FAULT);
    entry_summary_target=(HANDLE)(UINT_PTR)CALL(G2_ENTRY_STD_HANDLE,0,0,GetStdHandle(STD_OUTPUT_HANDLE));
    if(!entry_summary_target || entry_summary_target==INVALID_HANDLE_VALUE)
        return fail("ENTRY_STDOUT_CHANNEL_UNKNOWN",ERROR_INVALID_HANDLE);
    kind=(DWORD)CALL(G2_ENTRY_FILE_TYPE,0,0,GetFileType(entry_summary_target));
    if(kind!=FILE_TYPE_DISK && kind!=FILE_TYPE_PIPE)
        return fail("ENTRY_STDOUT_CHANNEL_TYPE",ERROR_INVALID_HANDLE);
    return entry_dispatch_summary(ok);
}


#if !G2_NATIVE_ENTRY_RELEASE
/* Diagnostic only: same positional source vector as formal dispatch, with two
   extra self-file grants. Token authority is not qualified by this component. */
static int g2_joint_handoff_component(int argc,wchar_t **argv)
{
    uint64_t pid,born,hproc,meta,section;
    HANDLE process,self_meta,self_section;
    FILETIME created={0},exited={0},kernel={0},user={0};
    G2EntryIssuerWitness witness={0};
    wchar_t plan_path[PATH_CAP];
    char received[65],expected[65],stamp[48];
    FILETIME child_born={0},child_exit={0},child_kernel={0},child_user={0};
    DWORD granted=0,child_pid=0; int stamp_bytes;
    size_t index; unsigned adopted=0;
    BOOL ok=FALSE,closed,live_after=FALSE,frame_received=FALSE,frame_bound=FALSE;
    if (argc != 9 + 2 * (int)G2_FORMAL_PROVIDER_COUNT ||
        wcscmp(argv[2],L"--source-issuer") || wcscmp(argv[6],L"--formal-providers") ||
        !root_decimal(argv[3],&pid) || !pid || pid>MAXDWORD || !root_decimal(argv[4],&born) || !born ||
        !root_decimal(argv[5],&hproc) || !root_decimal(argv[7+2*G2_FORMAL_PROVIDER_COUNT],&meta) ||
        !root_decimal(argv[8+2*G2_FORMAL_PROVIDER_COUNT],&section) || !g2_chain_open_meter(SOURCE_CAP,80)) return 2;
    if (!g2_pending_capture(argv,TRUE)) goto finish;
    process=(HANDLE)(UINT_PTR)hproc;self_meta=(HANDLE)(UINT_PTR)meta;self_section=(HANDLE)(UINT_PTR)section;
    child_pid=(DWORD)CALL(O_PID,sizeof(DWORD),0,GetProcessId((HANDLE)(LONG_PTR)-1));
    if (!child_pid || !CALL(O_TIMES,32,0,GetProcessTimes((HANDLE)(LONG_PTR)-1,&child_born,&child_exit,&child_kernel,&child_user)) ||
        !ft64(child_born) || ft64(child_exit) || !entry_receive_dispatch_plan(plan_path,received)) goto finish;
    frame_received=TRUE;
    stamp_bytes=snprintf(stamp,sizeof(stamp),"%lu/%llu",child_pid,(unsigned long long)ft64(child_born));
    if (stamp_bytes<=0 || (size_t)stamp_bytes>=sizeof(stamp)) goto finish;
    hash_memory(stamp,(size_t)stamp_bytes,expected);
    frame_bound=!wcscmp(plan_path,RESEARCH_PATH L"\\G2_KEEPER_PLAN_HANDOFF_BUILD_V1\\fixture-plan.json") && !strcmp(expected,received);
    if (!frame_bound) { fail("JOINT_SYNTHETIC_BIRTH_DIGEST_MISMATCH",0); goto finish; }
    if (!root_query_handle(process,PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE,&granted)) goto finish;
    if (!g2_pending_claim(process,"joint_fixture_issuer_original")) goto finish;
    if ((DWORD)CALL(O_PID,sizeof(DWORD),0,GetProcessId(process))!=(DWORD)pid ||
        !CALL(O_TIMES,32,0,GetProcessTimes(process,&created,&exited,&kernel,&user)) ||
        ft64(created)!=born || ft64(exited) ||
        (DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(process,0))!=WAIT_TIMEOUT ||
        !g2_entry_issuer_parent((DWORD)pid,born,&witness)) goto finish;
    if (!root_query_handle(self_meta,G2_SOURCE_OBSERVER_ACCESS,&granted)) goto finish;
    if (!g2_pending_claim(self_meta,"joint_fixture_self_metadata")) goto finish;
    if (!root_query_handle(self_section,SECTION_MAP_READ,&granted)) goto finish;
    if (!g2_pending_claim(self_section,"joint_fixture_self_section")) goto finish;
    ok=g2_formal_provider_accept(argv+7,&g2_root_providers) &&
       g2_formal_provider_bind(&g2_root_providers,self_meta,self_section);
    live_after=(DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(process,0))==WAIT_TIMEOUT;
finish:
    C.tail=TRUE;
    if (!g2_pending_register_remaining()) ok=FALSE;
    closed=release_all();g2_pending_count_closed();
    if (entry_pending.closed!=entry_pending.count) closed=FALSE;
    for (index=0;index<C.held_count;++index) {
        const char *kind=C.held[index].kind;
        if (kind && (!strcmp(kind,"joint_fixture_issuer_original") || !strcmp(kind,"joint_fixture_self_metadata") ||
                     !strcmp(kind,"joint_fixture_self_section") || !strcmp(kind,"formal_provider_grant"))) ++adopted;
    }
    printf("{\"state\":\"%s\",\"issue\":\"%s\",\"issue_error\":%lu,\"issuer_pid\":%lu,"
           "\"issuer_created\":\"%llu\",\"observed_parent_pid\":\"%llu\",\"parent_checked\":%s,"
           "\"issuer_live_after\":%s,\"frame_received\":%s,\"frame_bound\":%s,\"unadopted_by_provider\":%u,"
           "\"pending_validated\":%s,\"pending_count\":%lu,\"pending_registered\":%lu,\"pending_closed\":%lu,\"pending_unresolved\":%lu,"
           "\"clock_guard\":%s,\"pending_untracked\":%lu,\"clock_used\":%llu,\"clock_cap\":%lu,"
           "\"provider_mask\":%lu,\"source_requests\":%llu,\"metadata_requests\":%llu,"
           "\"work_calls\":%llu,\"tail_calls\":%llu,\"peak_handles\":%zu,\"known_handles\":%zu,"
           "\"issuer_authority_qualified\":false,\"formal_starts\":0}\n",
           ok&&closed&&live_after&&C.source_read_requests==G2_PLAN_FRAME_CAP?"PASS":"INCOMPLETE",C.issue,C.issue_error,(DWORD)pid,
           (unsigned long long)born,(unsigned long long)witness.observed_parent_pid,witness.parent_checked?"true":"false",
           live_after?"true":"false",frame_received?"true":"false",frame_bound?"true":"false",adopted<=25U?25U-adopted:25U,
           entry_pending.validated?"true":"false",entry_pending.count,entry_pending.registered,entry_pending.closed,entry_pending.unresolved,
           g2_entry_clock_guard_enabled?"true":"false",g2_entry_pending_untracked,(unsigned long long)(C.clocks+C.freq_calls),C.clock_cap,
           g2_root_providers.matched,(unsigned long long)C.source_read_requests,
           (unsigned long long)(C.read_requests-C.source_read_requests),(unsigned long long)C.work_calls,
           (unsigned long long)C.tail_calls,C.peak,C.live);
    if (ok&&closed&&live_after&&C.source_read_requests==G2_PLAN_FRAME_CAP) return (int)(G2_ROLE_SOURCE_TAG|g2_root_providers.matched);
    if (closed&&frame_received&&!frame_bound&&!strcmp(C.issue,"JOINT_SYNTHETIC_BIRTH_DIGEST_MISMATCH")) return 4;
    if (closed&&!strcmp(C.issue,"FORMAL_PROVIDER_WRONG_BACKING")&&C.issue_error==0xC00000D4UL) return 3;
    return 2;
}
#endif

int wmain(int argc,wchar_t **argv)
{
    BOOL member=TRUE,ok=FALSE,dispatch;
    DWORD image_units;
    wchar_t path[PATH_CAP];
    char digest[65];
#if !G2_NATIVE_ENTRY_RELEASE
    if(argc>=2&&!wcscmp(argv[1],L"--component-shape"))return g2_joint_handoff_component(argc,argv);
    if(argc>=2&&!wcscmp(argv[1],L"--formal-provider-component"))return g2_formal_provider_component(argc,argv);
    if(argc>=2&&!wcscmp(argv[1],L"--formal-provider-forward-component"))return g2_formal_provider_forward_component(argc,argv);
#endif
#if !G2_NATIVE_ENTRY_RELEASE
    if(argc>=2&&!wcscmp(argv[1],L"--issuer-identity-component"))return g2_entry_issuer_identity_component(argc,argv);
#endif
    if((argc!=2&&argc!=G2_ENTRY_DISPATCH_ARGC)||!g2_chain_open_meter(SOURCE_CAP,HANDLE_CAP))
        return 2;
#if !G2_NATIVE_ENTRY_RELEASE
    if(!wcscmp(argv[1],L"--admission-selftest"))return entry_selftest();
    if (!wcscmp(argv[1], L"--dispatch-allocation-selftest"))
        return entry_dispatch_allocation_selftest();
#endif
    dispatch = wcscmp(argv[1], L"--dispatch-protected-plan") == 0;
    if ((!dispatch && (argc != 2 || wcscmp(argv[1], L"--await-protected-plan"))) ||
        (dispatch && (argc != G2_ENTRY_DISPATCH_ARGC || wcscmp(argv[2], L"--source-issuer") ||
          wcscmp(argv[6], L"--formal-providers") || wcscmp(argv[29], L"--receipt-reader") || wcscmp(argv[31], L"--release-ack-reader")))) return 2;
    C.epoch = now();
    C.start_qpc = C.last_qpc;
    if (C.issue[0]) goto finish;
    C.deadline = C.epoch + G2_ENTRY_DEADLINE_SECONDS;
    if (dispatch) {
        g2_entry_work_deadline=C.epoch+G2_ENTRY_WORK_SECONDS;
        g2_entry_work_window_enabled=TRUE;
        if (!g2_pending_capture(argv,FALSE)) goto finish;
    }
    image_units = (DWORD)CALL(O_SELF_IMAGE, sizeof(C.self_path), 0, GetModuleFileNameW(NULL,C.self_path,PATH_CAP));
    if (!image_units || image_units >= PATH_CAP || _wcsicmp(C.self_path, G2_ENTRY_IMAGE)) {
        fail("ENTRY_EXPECTED_PROTECTED_IMAGE", C.last_error);
        goto finish;
    }
    if (!prepare_authority() || !CALL(O_JOB_MEMBER, 4, 0, IsProcessInJob((HANDLE)(LONG_PTR)-1,NULL,&member)) || member) {
        fail("ENTRY_EXPECTED_HOST_AUTHORITY", C.last_error);
        goto finish;
    }
    if(dispatch) entry_stdout_prefix_unknown=TRUE;
    if(printf("{\"state\":\"NATIVE_ENTRY_AWAITING_PROTECTED_PLAN\",\"pid\":%lu,"
           "\"created\":\"%llu\",\"formal_starts\":0}\n",C.self.pid,
           (unsigned long long)C.self.created)<0 || fflush(stdout)!=0)
        goto finish;
    if(dispatch) entry_stdout_prefix_unknown=FALSE;
    if (!(dispatch ? entry_receive_dispatch_plan(path, digest) : entry_receive_plan(path, digest)))
        goto finish;
    ok = entry_read_protected_plan(path, digest, dispatch);
    if (ok && dispatch) {
        HANDLE self_map;
        if (!g2_entry_bind_provider_issuer(argv) || !g2_formal_provider_accept(argv + 7, &g2_root_providers) || !g2_entry_adopt_receipt_reader(argc,argv)) { ok = FALSE; goto finish; }
        self_map = g2_source_map_grant(entry_issuer.handle);
        if (!self_map || !CALL(O_INHERIT, 0, 0, SetHandleInformation(self_map, HANDLE_FLAG_INHERIT, 0)) ||
            !g2_formal_provider_bind(&g2_root_providers, entry_issuer.handle, self_map) ||
            !close_held(self_map)) { ok = FALSE; goto finish; }
        entry_issuer_actual_verified = entry_matches_independently_observed_issuer(&provider_issuer);
        if (!entry_issuer_actual_verified) { ok = fail("ENTRY_PROVIDER_ISSUER_PENDING", 0); goto finish; }
        if (!g2_issue_root_source_grant(&entry_issuer,&prepared_parent_source)) { ok=FALSE; goto finish; }
        ok = entry_run_formal_transition();
    }
finish:
    if (dispatch) {
        if (!entry_pending.attempted) {
            entry_pending.count=G2_PENDING_GRANT_MAX;
            entry_pending.unresolved=entry_pending.count;C.uncertain=TRUE;
        }
        if (dispatch_state.retained) {
            if (dispatch_state.retention_reserved) {
                ++C.tail_calls;
                ++C.native_tail;
            }
            (void)entry_finish_summary(FALSE);
            Sleep(INFINITE);
            return 2;
        }
        if (!g2_pending_register_remaining()) ok = FALSE;
        if (!release_all()) ok = FALSE;
        g2_pending_count_closed();
        if (entry_pending.closed != entry_pending.count) ok = FALSE;
        if (!entry_finish_summary(ok))
            ok = FALSE;
        return ok ? 0 : 2;
    }
    if(!release_all())
        ok=FALSE;
    if (ok)
        printf("{\"state\":\"PROTECTED_NATIVE_ADMISSION_PREFLIGHT_COMPLETE\","
               "\"formal_starts\":0,\"live_handles\":%zu,\"raw_caps\":[%lu,%lu,%lu,%lu,%lu,%lu]}\n",
               C.live, admission.raw_caps[0], admission.raw_caps[1], admission.raw_caps[2],
               admission.raw_caps[3], admission.raw_caps[4], admission.raw_caps[5]);
    else
        printf("{\"state\":\"NATIVE_ADMISSION_REJECTED\",\"formal_starts\":0,\"live_handles\":%zu}\n", C.live);
    return ok?0:2;
}
