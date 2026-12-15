/* Standard Win32 ROOT baseline: fixed S22, frozen S17 helpers, original handles and custody.
 * Reuses the already reviewed fixed source readers and operation meter.
 * No Python/CLR/ShellExecute, credentials, remote target, or retry surface.
 */
#define wmain g2_embedded_S17_entry_not_used_by_ROOT
#include "core_trace_guard_diagnostic.c"
#undef wmain
#include "g2_external_raw_grants_v1.h"
#include "g2_root_source_grant_v2.h"
#include "root_pending_custody_v2.h"
#include "g2_parent_source_transfer_candidate_v2.h"
#include "g2_ack_reader_identity_v1.h"
#include "detached_frame_transport.h"
#include "g2_root_release_ack_v1.h"
#include "g2_root_release_receive_v1.h"
#include "g2_root_release_room_v1.h"
#include "g2_s_birth_prefix_v1.h"
#include "../g2_bound_issuer_v1.h"
static G2RootPendingV2 root_pending;
static G2ParentSourceTransfer root_parent_source;
static BOOL root_parent_issuer_qualified,root_parent_memory_qualified;
static uint64_t root_parent_image_extent, root_parent_admitted_extent;
#define ROOT_STD_HANDLE ((Op)(O_LAST+116))
_Static_assert(G2_OP_SAME_BACKING==O_LAST+3 && G2_PARENT_SAME_BACKING==O_LAST+114,"backing op binding");
#include "g2_formal_provider_types_v1.h"
static G2FormalProviders g2_root_providers;
static BOOL g2_formal_provider_forward(G2FormalProviders *, HANDLE *);
static BOOL g2_formal_provider_move_to_S(G2FormalProviders *, HANDLE *);
static G2RootSourceGrant root_source_grant;
static Pin root_issuer_verified_self;
static BOOL root_self_source_from_issuer;
#include "g2_deferred_receipt_publication_v1.h"
static BOOL deferred_root_receipt;

static G2RawGrant external_root_lanes[4];
static G2ExternalRawSnapshot external_root_snapshots[2];
static Sink root_forward_p[2];

#define ROOT_ASSIGN ((Op)(G2_OP_MODULE_RELEASE+1))
#define ROOT_CREATE ((Op)(G2_OP_MODULE_RELEASE+2))
#define ROOT_STOP ((Op)(G2_OP_MODULE_RELEASE+3))
#define ROOT_RECEIPT_PIPE_TYPE ((Op)(O_LAST+117))
#define ROOT_RECEIPT_PIPE_MODE ((Op)(O_LAST+118))
#define ROOT_RECEIPT_PIPE_SERVER ((Op)(O_LAST+119))
#include "g2_root_receipt_budget_v1.h"
#define ROOT_RECEIPT_CAP G2_ROOT_RECEIPT_CAP
/* Diagnostic report adapter only; this fixture does not adopt parent grants. */
_Static_assert(O_LAST + 110 > ROOT_STOP && O_LAST + 126 <= UINT16_MAX,
               "parent-operation-index-out-of-range");
static unsigned parent_report_op(size_t index) {
    return index <= ROOT_STOP ? (unsigned)index : (unsigned)(O_LAST + 109 + index - ROOT_STOP);
}
#define G2_NATIVE_ENTRY_PATH CODE_PATH L"\\g2_native_entry_authority_v640.exe"
static HANDLE RY;
static BOOL root_created,root_resumed,root_stop,root_safe,root_inspect,root_custody_reserved,root_binding_check,root_origin_check;
static Identity root_S_source;
static HANDLE root_S_source_guard,root_notice_writer;
static Identity root_notice_initial;
static BOOL root_notice_entered,root_notice_issued,root_notice_returned,root_notice_matched;
static DWORD root_notice_written;
static char root_notice_sha[65];
static wchar_t root_S_path[PATH_CAP],root_S_control[PATH_CAP];
static char root_S_expected_sha[65],root_own_sha[65];
static BYTE root_Y_submitted[144],root_Y_observed[144],root_Y_account[48];
static DWORD root_Y_total,root_Y_active;
static HANDLE root_parent_grant,root_job_grant;
static HANDLE root_receipt_reader,root_receipt_observer,root_ack_reader;
static G2AckProcessRef root_ack_sender;
static G2RootReleaseSeen root_release_seen;

/* This witness is assigned after actual parent/source validation. */
typedef struct {
    HANDLE issuer, ack, receipt;
    G2AckProcessRef issuer_birth;
    char manifest_sha[65];
    BOOL independently_observed;
} G2RootReleaseAuthority;
static G2RootReleaseAuthority root_release_authority;
static G2BoundIssuerWitness root_issuer_source;
static WorkingSetWitness root_own_ws,root_S_ws;
static BOOL root_birth_verified,root_parent_any_job,root_create_result_known,root_create_returned;
static BOOL root_s_suspended_prepared;
static BOOL root_s_resume_issued, root_s_resume_returned;
static DWORD root_s_resume_value;
static DWORD root_create_error;
static BOOL root_providers_verified;static unsigned root_provider_refs_count;
static DWORD root_entry_parent_access,root_entry_job_access;
static BOOL root_image_capture_failed,root_failed_metadata_known;
static DWORD root_failed_image_index,root_failed_path_state;
#define ROOT_NATIVE_STORAGE_BYTES (NATIVE_STORAGE_BYTES+sizeof(RY)+sizeof(root_created)+sizeof(root_resumed)+sizeof(root_stop)+sizeof(root_safe)+sizeof(root_inspect)+sizeof(root_custody_reserved)+sizeof(root_binding_check)+sizeof(root_origin_check)+sizeof(root_S_source)+sizeof(root_S_source_guard)+sizeof(root_notice_writer)+sizeof(root_notice_initial)+sizeof(root_notice_entered)+sizeof(root_notice_issued)+sizeof(root_notice_returned)+sizeof(root_notice_matched)+sizeof(root_notice_written)+sizeof(root_notice_sha)+sizeof(root_S_path)+sizeof(root_S_control)+sizeof(root_S_expected_sha)+sizeof(root_own_sha)+sizeof(root_Y_submitted)+sizeof(root_Y_observed)+sizeof(root_Y_account)+sizeof(root_Y_total)+sizeof(root_Y_active)+sizeof(root_parent_grant)+sizeof(root_job_grant)+sizeof(root_receipt_reader)+sizeof(root_receipt_observer)+sizeof(root_ack_reader)+sizeof(root_ack_sender)+sizeof(root_release_seen)+sizeof(root_release_authority)+sizeof(root_issuer_source)+sizeof(root_own_ws)+sizeof(root_S_ws)+sizeof(root_birth_verified)+sizeof(root_parent_any_job)+sizeof(root_entry_parent_access)+sizeof(root_entry_job_access)+sizeof(root_create_result_known)+sizeof(root_create_returned)+sizeof(root_create_error)+sizeof(root_s_suspended_prepared)+sizeof(root_s_resume_issued)+sizeof(root_s_resume_returned)+sizeof(root_s_resume_value)+sizeof(root_providers_verified)+sizeof(root_provider_refs_count)+sizeof(external_root_lanes)+sizeof(external_root_snapshots)+sizeof(root_forward_p)+sizeof(deferred_root_receipt)+sizeof(root_source_grant)+sizeof(root_issuer_verified_self)+sizeof(root_self_source_from_issuer)+sizeof(G2FormalProviders)+sizeof(g2_formal_providers)+sizeof(root_pending)+sizeof(root_parent_source)+sizeof(root_parent_issuer_qualified)+sizeof(root_parent_memory_qualified)+sizeof(root_parent_image_extent)+sizeof(root_parent_admitted_extent)+sizeof(root_image_capture_failed)+sizeof(root_failed_metadata_known)+sizeof(root_failed_image_index)+sizeof(root_failed_path_state))


static BOOL root_configure(void){
 uint64_t n,a,b;int lim=member(&C.mj,0,"root_limits"),r1=member(&C.mj,lim,"R1"),r2=member(&C.mj,lim,"R2"),r3=member(&C.mj,lim,"R3"),r6=member(&C.mj,lim,"R6");
 if(!jeq(&C.mj,member(&C.mj,r2,"read_bytes_metric"),"READFILE_INPUT_REQUESTED_BYTES_V1")||!jeq(&C.mj,member(&C.mj,r2,"metadata_cost_dimension"),"R2_API_CALLS_AND_R3_BUFFERS"))return fail("ROOT_EXPLICIT_READ_DIMENSIONS_REQUIRED",0);
 if(!number_member(&C.mj,r2,"work_calls",&a)||!a||!number_member(&C.mj,r2,"tail_calls",&b)||b<2||a+b>TRACE_CAP||a>600||b>400)return fail("ROOT_CALL_VECTOR",0);C.work_cap=(DWORD)a;C.tail_cap=(DWORD)b-1;
 if(!number_member(&C.mj,r2,"work_native_calls",&a)||!number_member(&C.mj,r2,"tail_native_calls",&b)||!a||b<2)return fail("ROOT_NATIVE_VECTOR",0);C.native_work_cap=a;C.native_tail_cap=b-1;root_custody_reserved=TRUE;
 if(!number_member(&C.mj,r2,"work_read_bytes",&a)||!number_member(&C.mj,r2,"tail_read_bytes",&b)||a>SOURCE_CAP||b>SOURCE_CAP-a)return fail("ROOT_SOURCE_VECTOR",0);C.work_read_cap=a;C.tail_read_cap=b;C.read_cap=a+b;
 if(!number_member(&C.mj,r1,"clock_reads_per_process",&n)||!n||n>40000)return fail("ROOT_CLOCK_VECTOR",0);C.clock_cap=(DWORD)n;
 if(!number_member(&C.mj,r3,"handles",&n)||!n||n>64)return fail("ROOT_HANDLE_VECTOR",0);C.handle_cap=(DWORD)n;
 if(!number_member(&C.mj,r3,"named_bytes",&n)||n<ROOT_NATIVE_STORAGE_BYTES+1048576)return fail("ROOT_STORAGE_VECTOR",0);
 if(!number_member(&C.mj,r6,"write_bytes",&n)||n<ROOT_RECEIPT_CAP||n>PAYLOAD_CAP)return fail("ROOT_PAYLOAD_VECTOR",0);C.write_cap=n;
 if(!number_member(&C.mj,0,"root_stdout_cap",&n)||n>8192)return fail("ROOT_STDOUT_VECTOR",0);C.stdout_cap=(DWORD)n;
 if(!number_member(&C.mj,0,"root_stderr_cap",&n)||n>8192)return fail("ROOT_STDERR_VECTOR",0);C.stderr_cap=(DWORD)n;
 if((uint64_t)C.stdout_cap+C.stderr_cap+ROOT_RECEIPT_CAP+1024>C.write_cap)return fail("ROOT_REPORT_AND_RAW_RESERVATION",0);
 if(!wide_string(&C.mj,member(&C.mj,0,"root_control_root"),C.root,PATH_CAP)||!beneath(C.root,RESEARCH_PATH))return fail("ROOT_CONTROL_ARGUMENT",0);
 if(!wide_string(&C.mj,member(&C.mj,0,"control_root"),root_S_control,PATH_CAP)||!beneath(root_S_control,RESEARCH_PATH)||!_wcsicmp(C.root,root_S_control))return fail("ROOT_SEPARATE_CONTROL_ARGUMENT",0);
 if(C.work_calls>C.work_cap||C.source_read_requests>C.read_cap||C.native_work>C.native_work_cap)return fail("ROOT_BOOTSTRAP_VECTOR",0);
 return TRUE;
}


typedef struct {
 DWORD work_cap,tail_cap,clock_cap,handle_cap,stdout_cap,stderr_cap;
 uint64_t native_work_cap,native_tail_cap,read_cap,work_read_cap,tail_read_cap,write_cap;
 BOOL custody_reserved;
 wchar_t root[PATH_CAP],s_control[PATH_CAP];
} RootConfigSnapshot;

static void root_config_snapshot(RootConfigSnapshot *s)
{
 ZeroMemory(s,sizeof(*s));
 s->work_cap=C.work_cap;s->tail_cap=C.tail_cap;s->clock_cap=C.clock_cap;s->handle_cap=C.handle_cap;
 s->stdout_cap=C.stdout_cap;s->stderr_cap=C.stderr_cap;
 s->native_work_cap=C.native_work_cap;s->native_tail_cap=C.native_tail_cap;
 s->read_cap=C.read_cap;s->work_read_cap=C.work_read_cap;s->tail_read_cap=C.tail_read_cap;s->write_cap=C.write_cap;
 s->custody_reserved=root_custody_reserved;
 memcpy(s->root,C.root,sizeof(s->root));memcpy(s->s_control,root_S_control,sizeof(s->s_control));
}
static void root_config_restore(const RootConfigSnapshot *s)
{
 C.work_cap=s->work_cap;C.tail_cap=s->tail_cap;C.clock_cap=s->clock_cap;C.handle_cap=s->handle_cap;
 C.stdout_cap=s->stdout_cap;C.stderr_cap=s->stderr_cap;
 C.native_work_cap=s->native_work_cap;C.native_tail_cap=s->native_tail_cap;
 C.read_cap=s->read_cap;C.work_read_cap=s->work_read_cap;C.tail_read_cap=s->tail_read_cap;C.write_cap=s->write_cap;
 root_custody_reserved=s->custody_reserved;
 memcpy(C.root,s->root,sizeof(s->root));memcpy(root_S_control,s->s_control,sizeof(s->s_control));
}
static BOOL root_configure_guarded(void)
{
 RootConfigSnapshot saved;uint64_t slots;BOOL accepted;
 root_config_snapshot(&saved);
 if(C.tail||C.uncertain||!root_pending.verified||!g2_entry_clock_guard_enabled)
    return fail("ROOT_CONFIG_PENDING_PRECONDITION",0);
 accepted=root_configure();
 slots=(uint64_t)C.live+g2_entry_pending_untracked+g2_entry_cleanup_extra;
 if(accepted&&(C.live>C.handle_cap||C.tail_calls+slots+1>C.tail_cap||
    C.native_tail+6ULL*(slots+1)>C.native_tail_cap||
    (uint64_t)C.clocks+C.freq_calls+3ULL*(slots+1)>C.clock_cap||
    C.source_work_read>C.work_read_cap||C.source_tail_read>C.tail_read_cap||
    C.write_requests>C.write_cap||C.raw_reservation>C.write_cap-C.write_requests)) {
    accepted=FALSE;fail("ROOT_CONFIG_CLOSE_RESERVE",0);
 }
 if(!accepted)root_config_restore(&saved);
 return accepted;
}

/* Capture has already queried every incoming handle. Check the local
   ledger without adding another object query or consuming a grant. */
static BOOL root_pending_integration_ready(void)
{
    if (C.issue[0] || C.tail || C.uncertain || !root_pending.attempted ||
        !root_pending.verified || !g2_root_vector_preheld ||
        !g2_entry_clock_guard_enabled || g2_entry_pending_untracked ||
        root_pending.registered != G2_ROOT_VECTOR_COUNT ||
        root_pending.vector.count != G2_ROOT_VECTOR_COUNT ||
        C.live != G2_ROOT_VECTOR_COUNT)
        return fail("ROOT_PENDING_INTEGRATION_STATE", 0);
    for (size_t i = 0; i < G2_ROOT_VECTOR_COUNT; ++i) {
        size_t matches = 0;
        for (size_t j = 0; j < C.held_count; ++j) {
            Held *entry = &C.held[j];
            if (entry->value == (HANDLE)root_pending.vector.handles[i] &&
                !entry->closed && !entry->issued)
                ++matches;
        }
        if (matches != 1)
            return fail("ROOT_PENDING_INTEGRATION_LEDGER", 0);
    }
    return TRUE;
}

/* Detailed access, identity and mapped-image checks precede this gate.
   Transfer still occurs in the existing suspended-S preparation path. */
static BOOL root_provider_forwarding_ready(void)
{
    if (C.issue[0] || C.tail || C.uncertain || !root_pending.verified ||
        !g2_root_vector_preheld || !root_providers_verified ||
        !(g2_root_providers.matched & (1UL << G2_FORMAL_PROVIDER_COUNT)))
        return fail("ROOT_PROVIDER_FORWARDING_STATE", 0);
    for (size_t i = 0; i < _countof(g2_root_providers.handles); ++i)
        if (!g2_root_providers.handles[i] ||
            (uintptr_t)g2_root_providers.handles[i] != root_pending.vector.handles[15 + i])
            return fail("ROOT_PROVIDER_FORWARDING_VECTOR", 0);
    return TRUE;
}


static BOOL root_path_width_profile(const wchar_t *path);
static BOOL root_capture_path_admit(Pin *image,DWORD n)
{
 size_t observed;
 if(!image||C.image_count>=16)return fail("ROOT_CAPTURE_PATH_SCOPE",0);
 observed=wcsnlen(image->path,PATH_CAP);
 if(!n||n>=PATH_CAP||observed!=n||!root_path_width_profile(image->path)){
  root_image_capture_failed=TRUE;root_failed_image_index=(DWORD)C.image_count;
  root_failed_path_state=!n?0U:(n>=PATH_CAP||observed!=n)?2U:1U;root_failed_metadata_known=FALSE;
  return fail(n&&n<PATH_CAP&&observed==n?"ROOT_PROVIDER_IMAGE_PATH_WIDTH":"ROOT_IMAGE_PATH",C.last_error);
 }
 return TRUE;
}

/* Metadata only. Provider body hash/custody remains a separate G4 gate. */
static BOOL root_capture_images(void){
 HMODULE modules[16];DWORD needed=0,i;C.image_count=0;root_image_capture_failed=FALSE;root_failed_metadata_known=FALSE;
 if(!CALL(O_MODULES,sizeof(modules),0,K32EnumProcessModulesEx((HANDLE)(LONG_PTR)-1,modules,sizeof(modules),&needed,LIST_MODULES_ALL))||needed>sizeof(modules)||needed%sizeof(HMODULE))return fail("ROOT_IMAGE_SET_BOUND_16",C.last_error);
 for(i=0;i<needed/sizeof(HMODULE);i++){
  Pin*image=&C.images[C.image_count];HANDLE file;DWORD n;
  ZeroMemory(image,sizeof(*image));
  n=(DWORD)CALL(O_MODULE_NAME,sizeof(image->path),0,K32GetModuleFileNameExW((HANDLE)(LONG_PTR)-1,modules[i],image->path,PATH_CAP));
  if(!root_capture_path_admit(image,n))return FALSE;
  file=open_file(image->path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ|FILE_SHARE_WRITE,OPEN_EXISTING,FALSE,FALSE,NULL);
  if(!file||!file_identity(file,image->path,&image->identity,FALSE)){
   root_image_capture_failed=TRUE;root_failed_image_index=(DWORD)C.image_count;root_failed_path_state=1;root_failed_metadata_known=FALSE;return FALSE;}
  if(!close_held(file)){
   root_image_capture_failed=TRUE;root_failed_image_index=(DWORD)C.image_count;root_failed_path_state=1;root_failed_metadata_known=TRUE;return FALSE;}
  C.image_count++;
 }
 return TRUE;
}

static BOOL root_entry_manifest_binding(void){uint64_t pid,born;wchar_t text[32];int entry=member(&C.mj,0,"entry_authority");
 if(!root_birth_verified||!number_member(&C.mj,entry,"pid",&pid)||pid!=RB.expected_pid||!wide_string(&C.mj,member(&C.mj,entry,"created"),text,32)||!root_decimal(text,&born)||born!=RB.expected_created)return fail("ENTRY_MANIFEST_ORIGINAL_BINDING",0);
 return TRUE;
}
static BOOL root_path_width_profile(const wchar_t*path){size_t i,n=2;if(!path)return FALSE;for(i=0;i<PATH_CAP&&path[i];i++){unsigned c=path[i];n+=(c=='"'||c=='\\')?2:(c<32||c>=127)?6:1;if(n>200)return FALSE;}return i<PATH_CAP;}
static BOOL root_provider_metadata(Pin*self){int refs=member(&C.dj,0,"root_provider_refs"),r,prior;size_t i,j;unsigned count=0;BOOL saw_self=FALSE;
 root_providers_verified=FALSE;root_provider_refs_count=0;
 if(!self||refs<0||C.dj.tokens[refs].type!=JT_ARRAY||C.image_count<1||C.image_count>16)return fail("ROOT_PROVIDER_REFERENCE_SET",0);
 for(r=refs+1;r<C.dj.tokens[refs].next;r=C.dj.tokens[r].next){wchar_t path[PATH_CAP];char identity[49],digest[65];uint64_t bytes;
  if(++count>32||!wide_string(&C.dj,member(&C.dj,r,"path"),path,PATH_CAP)||!safe_path(path)||!root_path_width_profile(path)||!ascii(&C.dj,member(&C.dj,r,"identity"),identity,49)||strlen(identity)!=48||!ascii(&C.dj,member(&C.dj,r,"sha256"),digest,65)||!valid_digest(digest)||!number_member(&C.dj,r,"bytes",&bytes)||bytes==0||bytes>SOURCE_CAP)return fail("ROOT_PROVIDER_REFERENCE_FIELDS",0);
  for(prior=refs+1;prior<r;prior=C.dj.tokens[prior].next){wchar_t other[PATH_CAP];if(!wide_string(&C.dj,member(&C.dj,prior,"path"),other,PATH_CAP)||!_wcsicmp(other,path))return fail("ROOT_PROVIDER_REFERENCE_DUPLICATE",0);}
 }
 if(!count)return fail("ROOT_PROVIDER_REFERENCE_EMPTY",0);
 for(i=0;i<C.image_count;i++){Pin*image=&C.images[i];BOOL matched=FALSE;char observed[49];identity_text(image->identity.id,observed);
  if(!root_path_width_profile(image->path))return fail("ROOT_PROVIDER_IMAGE_PATH_WIDTH",0);
  for(j=0;j<i;j++)if(!_wcsicmp(image->path,C.images[j].path))return fail("ROOT_PROVIDER_IMAGE_DUPLICATE",0);
  if(!_wcsicmp(image->path,C.self_path)){if(saw_self||memcmp(image->identity.id,self->identity.id,24)||image->identity.bytes!=self->identity.bytes)return fail("ROOT_PROVIDER_SELF_OBJECT",0);saw_self=TRUE;continue;}
  for(r=refs+1;r<C.dj.tokens[refs].next;r=C.dj.tokens[r].next){wchar_t path[PATH_CAP];char identity[49];uint64_t bytes;
   if(!wide_string(&C.dj,member(&C.dj,r,"path"),path,PATH_CAP)||!ascii(&C.dj,member(&C.dj,r,"identity"),identity,49)||!number_member(&C.dj,r,"bytes",&bytes))return fail("ROOT_PROVIDER_MATCH_FIELDS",0);
   if(!_wcsicmp(path,image->path)&&!strcmp(identity,observed)&&bytes==(uint64_t)image->identity.bytes){matched=TRUE;break;}
  }
  if(!matched)return fail("ROOT_PROVIDER_IMAGE_UNBOUND",0);
 }
 if(!saw_self)return fail("ROOT_PROVIDER_SELF_MISSING",0);root_provider_refs_count=count;root_providers_verified=TRUE;return TRUE;
}
static BOOL root_bind_native_parent_proof(void)
{
    char wanted_sha[65], stated_sha[65], wanted_id[49], stated_id[49];
    wchar_t birth[32];
    uint64_t pid, born, file_bytes, declared_bytes, extent, admitted;
    int parent = member(&C.dj, 0, "parent_entry_source");
    int entry = member(&C.mj, 0, "native_entry");

    root_parent_issuer_qualified = FALSE;
    root_parent_memory_qualified = FALSE;
    root_parent_image_extent = root_parent_admitted_extent = 0;
    if (!root_birth_verified || !RB.parent ||
        !boolean_member(&C.dj, 0, "approved") ||
        !boolean_member(&C.dj, 0, "ROOT_runtime_memory_contract_qualified") ||
        !boolean_member(&C.dj, parent, "independent_entry_authority_bound") ||
        !boolean_member(&C.dj, parent, "original_source_guard_transferred") ||
        !number_member(&C.dj, parent, "entry_pid", &pid) || !pid || pid != RB.expected_pid ||
        !wide_string(&C.dj, member(&C.dj, parent, "entry_created"), birth, _countof(birth)) ||
        !root_decimal(birth, &born) || !born || born != RB.expected_created ||
        !number_member(&C.mj, entry, "bytes", &file_bytes) ||
        !number_member(&C.dj, parent, "file_bytes", &declared_bytes) || file_bytes != declared_bytes ||
        !ascii(&C.mj, member(&C.mj, entry, "sha256"), wanted_sha, sizeof(wanted_sha)) ||
        !ascii(&C.dj, member(&C.dj, parent, "sha256"), stated_sha, sizeof(stated_sha)) ||
        !valid_digest(wanted_sha) || strcmp(wanted_sha, stated_sha) ||
        !ascii(&C.mj, member(&C.mj, entry, "identity"), wanted_id, sizeof(wanted_id)) ||
        !ascii(&C.dj, member(&C.dj, parent, "identity"), stated_id, sizeof(stated_id)) ||
        strlen(wanted_id) != 48 || strcmp(wanted_id, stated_id) ||
        !number_member(&C.dj, parent, "expected_image_extent_bytes", &extent) ||
        !number_member(&C.dj, parent, "approved_mapping_extent_bytes", &admitted) ||
        !extent || extent > admitted || admitted > UINT32_MAX || (extent & 4095u))
        return fail("ROOT_PARENT_SOURCE_PROOF_BINDING_OR_RESERVE", 0);
    root_parent_image_extent = extent;
    root_parent_admitted_extent = admitted;
    root_parent_issuer_qualified = TRUE;
    root_parent_memory_qualified = TRUE;
    return TRUE;
}

static BOOL root_bind_native_parent_source(void)
{
    wchar_t path[PATH_CAP];char id[49],sha[65];uint64_t bytes;
    int entry=member(&C.mj,0,"native_entry");
    if(!root_parent_issuer_qualified||!root_parent_memory_qualified||!root_parent_image_extent)
        return fail("ROOT_PARENT_SOURCE_QUALIFICATION_PENDING",0);
    if(!wide_string(&C.mj,member(&C.mj,entry,"path"),path,PATH_CAP)||
       _wcsicmp(path,G2_NATIVE_ENTRY_PATH)||_wcsicmp(path,RB.original.image)||
       !ascii(&C.mj,member(&C.mj,entry,"identity"),id,sizeof(id))||
       !ascii(&C.mj,member(&C.mj,entry,"sha256"),sha,sizeof(sha))||
       !number_member(&C.mj,entry,"bytes",&bytes)) return fail("ROOT_NATIVE_ISSUER_REFERENCE",0);
    root_parent_source.metadata=(HANDLE)root_pending.vector.handles[37];
    root_parent_source.section=(HANDLE)root_pending.vector.handles[38];
    return g2_parent_source_accept(&root_parent_source,path,id,sha,bytes,
        root_parent_image_extent,root_parent_admitted_extent,root_parent_issuer_qualified,
        root_parent_memory_qualified,TRUE);
}

#include "g2_s36_reference_v1.h"

static BOOL root_sources_and_proofs(void){
 wchar_t path[PATH_CAP];char digest[65];uint64_t bytes;Pin*self;HANDLE h;int ref_index;size_t i;
 static const char*const required[]={"ROOT_bootstrap_origin_qualified","ROOT_runtime_memory_contract_qualified","ROOT_full_normal_failure_costs_qualified","ROOT_checked_deadline_and_unknown_custody_qualified","ROOT_single_raw_objects_qualified","ROOT_scope_and_actor_counts_approved"};
 if(!root_entry_manifest_binding())return FALSE;
 ref_index=member(&C.mj,0,"root_entry");
 if(!wide_string(&C.mj,member(&C.mj,ref_index,"path"),path,PATH_CAP)||_wcsicmp(path,C.self_path)||!beneath(path,CODE_PATH))return fail("ROOT_EXACT_SELF_REFERENCE",0);
 if(root_binding_check||root_inspect) {
  self=reference(&C.mj,ref_index,TRUE,NULL,0);
  if(!self)return fail("ROOT_SELF_SOURCE_PIN",0);
 }else{
  char expected[49];
  if(!number_member(&C.mj,ref_index,"bytes",&bytes)||
     !ascii(&C.mj,member(&C.mj,ref_index,"sha256"),digest,sizeof(digest))||
     !ascii(&C.mj,member(&C.mj,0,"root_immutable_file_id"),expected,sizeof(expected))||
     !g2_accept_root_source_grant(&root_source_grant,path,bytes,expected,digest,&root_issuer_verified_self)||
     !acl_read_only(root_issuer_verified_self.handle,TRUE,NULL))
      return fail("ROOT_ISSUER_CUSTODY_SELF_SOURCE",0);
  self=&root_issuer_verified_self;
  root_self_source_from_issuer=TRUE;
 }
 strcpy_s(root_own_sha,65,self->sha);
 {char observed[49],expected[49];identity_text(self->identity.id,observed);if(!ascii(&C.mj,member(&C.mj,0,"root_immutable_file_id"),expected,49)||strcmp(observed,expected))return fail("ROOT_SELF_PUBLISHER_ID",0);}
 ref_index=member(&C.mj,0,"supervisor");
 if(!wide_string(&C.mj,member(&C.mj,ref_index,"path"),root_S_path,PATH_CAP)||
    !number_member(&C.mj,ref_index,"bytes",&bytes)||
    !ascii(&C.mj,member(&C.mj,ref_index,"sha256"),root_S_expected_sha,65)||
    !root_matches_supervisor(root_S_path,bytes,root_S_expected_sha))return fail("ROOT_FIXED_S22_REFERENCE",0);
 h=open_file(root_S_path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);if(!h)return FALSE;
 if(!file_identity(h,root_S_path,&root_S_source,FALSE)||(uint64_t)root_S_source.bytes!=bytes||!acl_read_only(h,TRUE,NULL))return fail("ROOT_S_SOURCE_ID_AUTHORITY",0);
 {char observed[49],expected[49];identity_text(root_S_source.id,observed);if(!ascii(&C.mj,member(&C.mj,0,"supervisor_immutable_file_id"),expected,49)||strcmp(observed,expected))return fail("ROOT_S_PUBLISHER_ID_BINDING",0);}
 root_S_source_guard=h;
 /* S performs its complete body hash before P. ROOT independently binds the
    prior protected publisher's immutable physical object, not a free OS code
    item or a claimed fresh ROOT hash. This handle remains held until cleanup. */
 if(!doc(&C.mj,member(&C.mj,0,"root_runtime_and_resource_proof")))return FALSE;
 if(!ascii(&C.dj,member(&C.dj,0,"root_source_sha256"),digest,65)||strcmp(digest,root_own_sha))return fail("ROOT_PROOF_SOURCE_BINDING",0);
 if(!root_binding_check&&!root_inspect&&
       (!root_bind_native_parent_proof() || !root_bind_native_parent_source()))return FALSE;
 if(!root_provider_metadata(self))return FALSE;
 if(root_binding_check){uint64_t starts,native;
  if(root_origin_check&&(!boolean_member(&C.mj,0,"origin_inspection_authorized")||!jeq(&C.mj,member(&C.mj,0,"origin_component"),"FIXED_G4_CATALOG_NO_P_V1")))return fail("ROOT_FIXED_ORIGIN_COMPONENT_SCOPE",0);
  if(!jeq(&C.mj,member(&C.mj,0,"binding_component"),"FIXED_ROOT_Y_S_BINDING_V1")||!boolean_member(&C.mj,0,"binding_component_authorized")||!jeq(&C.mj,member(&C.mj,0,"binding_component_authorization_basis"),"USER_STANDING_G2_AUTHORIZATION")||!number_member(&C.mj,0,"binding_component_S_starts",&starts)||starts!=1||!number_member(&C.mj,0,"binding_component_P_starts",&native)||native!=0)return fail("ROOT_FIXED_BINDING_COMPONENT_SCOPE",0);
  return TRUE;
 }
 for(i=0;i<sizeof(required)/sizeof(required[0]);i++)if(!boolean_member(&C.dj,0,required[i]))return fail(required[i],0);
 if(!number_member(&C.dj,0,"whole_experiment_jobs",&bytes)||bytes!=5||!number_member(&C.dj,0,"whole_experiment_processes",&bytes)||bytes!=6)return fail("ROOT_WHOLE_SCOPE_VECTOR",0);
 if(!boolean_member(&C.dj,0,"STRICT_120S_COMPLETION_PROVED")&&!jeq(&C.dj,member(&C.dj,0,"R8_semantics"),"R57_CHECKED_ADMISSION_AND_RETAINED_UNKNOWN"))return fail("ROOT_EXACT_R8_MODEL_REQUIRED",0);
 if(!boolean_member(&C.mj,0,"approved"))return fail("ROOT_RUNTIME_AUTHORIZATION_PENDING",0);
 return TRUE;
}

static BOOL root_adopt_birth_guard(void){
 FILETIME born={0},gone={0},kernel={0},user={0};DWORD count=PATH_CAP,used=0,exit_code=0,integrity=0;HANDLE token=NULL;JOBOBJECT_EXTENDED_LIMIT_INFORMATION limits;JOBOBJECT_BASIC_ACCOUNTING_INFORMATION a;BOOL self_member=FALSE;
 if(!root_query_handle(RB.parent,PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE,&root_entry_parent_access)||!root_query_handle(RB.job,JOB_OBJECT_QUERY|SYNCHRONIZE,&root_entry_job_access))return FALSE;
 RY=RB.job;RB.original.pid=(DWORD)CALL(O_PID,4,0,GetProcessId(RB.parent));
 if(RB.original.pid!=RB.expected_pid||!CALL(O_TIMES,32,0,GetProcessTimes(RB.parent,&born,&gone,&kernel,&user))||ft64(born)!=RB.expected_created||ft64(gone))return fail("ENTRY_ORIGINAL_PARENT_ID",C.last_error);RB.original.created=ft64(born);
 if(!CALL(O_IMAGE,sizeof(RB.original.image),0,QueryFullProcessImageNameW(RB.parent,0,RB.original.image,&count))||count>=PATH_CAP||_wcsicmp(RB.original.image,(root_binding_check||root_inspect)?
             L"C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe":G2_NATIVE_ENTRY_PATH))return fail("ENTRY_ORIGINAL_PARENT_IMAGE",C.last_error);
 if(CALL(O_WAIT,0,0,WaitForSingleObject(RB.parent,0))!=WAIT_TIMEOUT||!CALL(O_EXIT,4,0,GetExitCodeProcess(RB.parent,&exit_code))||exit_code!=STILL_ACTIVE)return fail("ENTRY_PARENT_NOT_LIVE",C.last_error);
 if(!CALL(O_TOKEN_OPEN,0,0,OpenProcessToken(RB.parent,TOKEN_QUERY,&token)))return fail("ENTRY_PARENT_TOKEN",C.last_error);hold(token,"entry_primary_query");
 if(!token_identity(token,TRUE,&integrity)||integrity<SECURITY_MANDATORY_HIGH_RID||!close_held(token))return fail("ENTRY_ACTUAL_PRIMARY",0);
 if(!CALL(O_JOB_MEMBER,4,0,IsProcessInJob(RB.parent,NULL,&root_parent_any_job))||root_parent_any_job||!CALL(O_JOB_MEMBER,4,0,IsProcessInJob((HANDLE)(LONG_PTR)-1,RY,&self_member))||!self_member)return fail("ENTRY_JOB_MEMBERSHIP",C.last_error);
 ZeroMemory(&limits,sizeof(limits));ZeroMemory(&a,sizeof(a));
 if(!CALL(O_JOB_QUERY,sizeof(limits),0,QueryInformationJobObject(RY,JobObjectExtendedLimitInformation,&limits,sizeof(limits),&used))||used!=sizeof(limits))return fail("ENTRY_Y_LIMITS_QUERY",C.last_error);
 if(limits.BasicLimitInformation.LimitFlags!=(JOB_OBJECT_LIMIT_ACTIVE_PROCESS|JOB_OBJECT_LIMIT_PROCESS_MEMORY|JOB_OBJECT_LIMIT_JOB_MEMORY|JOB_OBJECT_LIMIT_WORKINGSET)||limits.BasicLimitInformation.ActiveProcessLimit!=6||limits.BasicLimitInformation.MinimumWorkingSetSize!=204800||limits.BasicLimitInformation.MaximumWorkingSetSize!=67108864||limits.ProcessMemoryLimit!=134217728||limits.JobMemoryLimit!=805306368)return fail("ENTRY_Y_EXACT_LIMITS",0);
 memcpy(root_Y_observed,&limits,sizeof(limits));
 if(!CALL(O_JOB_QUERY,sizeof(a),0,QueryInformationJobObject(RY,JobObjectBasicAccountingInformation,&a,sizeof(a),&used))||used!=sizeof(a)||a.TotalProcesses!=1||a.ActiveProcesses!=1)return fail("ENTRY_Y_BIRTH_ACTORS",C.last_error);
 memcpy(root_Y_account,&a,sizeof(a));root_Y_total=a.TotalProcesses;root_Y_active=a.ActiveProcesses;
 if(!CALL(O_WORKING_SET_GET,2*sizeof(SIZE_T)+sizeof(DWORD),0,GetProcessWorkingSetSizeEx((HANDLE)(LONG_PTR)-1,&root_own_ws.minimum,&root_own_ws.maximum,&root_own_ws.flags))||root_own_ws.minimum!=204800||root_own_ws.maximum!=67108864||!(root_own_ws.flags&QUOTA_LIMITS_HARDWS_MAX_ENABLE)||(root_own_ws.flags&QUOTA_LIMITS_HARDWS_MAX_DISABLE))return fail("ENTRY_ROOT_HARD_WS",C.last_error);
 root_own_ws.verified=TRUE;root_birth_verified=TRUE;return TRUE;
}

static BOOL root_S_identity(BOOL final){
 FILETIME born={0},gone={0},kernel={0},user={0};DWORD count=PATH_CAP,id=(DWORD)CALL(O_PID,4,0,GetProcessId(C.process));
 if(!id||!CALL(O_TIMES,32,0,GetProcessTimes(C.process,&born,&gone,&kernel,&user)))return fail("ROOT_ORIGINAL_S_IDENTITY",C.last_error);
 if(final){if(id!=C.child.pid||ft64(born)!=C.child.created||!ft64(gone))return fail("ROOT_ORIGINAL_S_TERMINAL_ID",0);C.child.exited=ft64(gone);C.child.terminal=TRUE;}
 else{C.child.pid=id;C.child.created=ft64(born);if(!C.child.created||ft64(gone))return fail("ROOT_S_BIRTH_NOT_LIVE",0);if(!CALL(O_IMAGE,sizeof(C.child.image),0,QueryFullProcessImageNameW(C.process,0,C.child.image,&count))||count>=PATH_CAP||_wcsicmp(C.child.image,root_S_path))return fail("ROOT_ORIGINAL_S_IMAGE",C.last_error);}
 return TRUE;
}

#include "../g2_bounded_native_wait_v1.h"

static BOOL root_wait(DWORD ms,double cutoff){
 DWORD result=g2_wait_original_until(C.process,cutoff,ms);
 if(result==WAIT_TIMEOUT)return FALSE;
 if(result!=WAIT_OBJECT_0)return fail("ROOT_ORIGINAL_WAIT_UNKNOWN",C.last_error);
 if(!CALL(O_EXIT,4,0,GetExitCodeProcess(C.process,&C.child.exit))||C.child.exit==STILL_ACTIVE)return fail("ROOT_EXIT_QUERY_UNKNOWN",C.last_error);
 if(!root_S_identity(TRUE))return FALSE;
 {PROCESS_MEMORY_COUNTERS_EX m;ZeroMemory(&m,sizeof(m));m.cb=sizeof(m);if(!CALL(O_MEMORY,sizeof(m),0,K32GetProcessMemoryInfo(C.process,(PROCESS_MEMORY_COUNTERS*)&m,sizeof(m))))return fail("ROOT_S_LIFECYCLE_MEMORY",C.last_error);C.peak_working=m.PeakWorkingSetSize;C.peak_commit=m.PeakPagefileUsage;}
 return TRUE;
}

static BOOL root_Y_snapshot(void){
 JOBOBJECT_BASIC_ACCOUNTING_INFORMATION a={0};DWORD returned=0;
 if(!CALL(O_JOB_QUERY,sizeof(a),0,QueryInformationJobObject(RY,JobObjectBasicAccountingInformation,&a,sizeof(a),&returned))||returned!=sizeof(a))return fail("ROOT_Y_ACCOUNT",C.last_error);
 memcpy(root_Y_account,&a,sizeof(a));root_Y_total=a.TotalProcesses;root_Y_active=a.ActiveProcesses;
 return TRUE;
}

static BOOL root_query_grant(HANDLE source,DWORD rights,HANDLE*out,const char*kind){BOOL ok,issued=FALSE;
 *out=NULL;ok=(BOOL)CALL(O_DUPLICATE_HANDLE,0,0,(issued=TRUE,DuplicateHandle((HANDLE)(LONG_PTR)-1,source,(HANDLE)(LONG_PTR)-1,out,rights,TRUE,0)));
 if(!issued)return FALSE;
 if(*out)hold(*out,kind);if(!ok||!*out){C.uncertain=TRUE;return fail("ROOT_QUERY_GRANT_OWNERSHIP_UNKNOWN",C.last_error);}return TRUE;
}

static BOOL g2_root_parse_pending_raw(int argc,wchar_t **argv,G2RawGrant rows[4])
{
 size_t i;
 if(!g2_parse_raw_grants(argc,argv,12,rows,4))return FALSE;
 if(!g2_root_vector_preheld||!root_pending.verified){C.uncertain=TRUE;return fail("ROOT_RAW_PENDING_UNQUALIFIED",0);}
 for(i=0;i<4;++i)if((UINT_PTR)rows[i].writer!=root_pending.vector.handles[5+2*i]||
                       (UINT_PTR)rows[i].metadata!=root_pending.vector.handles[6+2*i]){
    C.uncertain=TRUE;return fail("ROOT_RAW_PENDING_BINDING",0);
 }
 return TRUE;
}

/* Transport validation only: source authority and exclusive writer custody remain pending. */
static BOOL root_adopt_receipt_inputs(int argc,wchar_t **argv)
{
 uint64_t rv,ov; DWORD flags=0,access=0,mode=0,pid=0; ULONG server_pid=0;
 FILETIME born={0},ended={0},kernel={0},user={0};
 if(argc!=G2_ROOT_OBSERVE_ARGC || wcscmp(argv[54],L"--receipt-reader") || wcscmp(argv[56],L"--receipt-observer") ||
    !root_decimal(argv[55],&rv) || !root_decimal(argv[57],&ov) || rv==ov)
  return fail("ROOT_RECEIPT_INPUT_ARGUMENTS",0);
 if(!root_pending.verified || root_pending.vector.handles[39]!=(uintptr_t)rv ||
    root_pending.vector.handles[40]!=(uintptr_t)ov ||
    !g2_root_pending_claim_v2(&root_pending,(HANDLE)(ULONG_PTR)rv) ||
    !g2_root_pending_claim_v2(&root_pending,(HANDLE)(ULONG_PTR)ov))
  return fail("ROOT_RECEIPT_PENDING_BINDING",0);
 root_receipt_reader=(HANDLE)(ULONG_PTR)rv;
 root_receipt_observer=(HANDLE)(ULONG_PTR)ov;
 if(!root_receipt_reader || !root_receipt_observer || C.issue[0] || C.uncertain ||
    !CALL(O_HANDLE_INFO,sizeof(flags),0,GetHandleInformation(root_receipt_reader,&flags)) ||
    (flags&(HANDLE_FLAG_INHERIT|HANDLE_FLAG_PROTECT_FROM_CLOSE))!=HANDLE_FLAG_INHERIT ||
    !CALL(O_INHERIT,0,0,SetHandleInformation(root_receipt_reader,HANDLE_FLAG_INHERIT,0)) ||
    !CALL(O_HANDLE_INFO,sizeof(flags),0,GetHandleInformation(root_receipt_reader,&flags)) ||
    (flags&HANDLE_FLAG_INHERIT) ||
    !root_query_handle(root_receipt_observer,PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE,&access) ||
    (DWORD)CALL(ROOT_RECEIPT_PIPE_TYPE,0,0,GetFileType(root_receipt_reader))!=FILE_TYPE_PIPE ||
    !CALL(ROOT_RECEIPT_PIPE_MODE,sizeof(mode),0,GetNamedPipeHandleStateW(root_receipt_reader,&mode,NULL,NULL,NULL,NULL,0)) ||
    (mode&(PIPE_NOWAIT|PIPE_READMODE_MESSAGE))!=(PIPE_NOWAIT|PIPE_READMODE_MESSAGE) ||
    !(pid=(DWORD)CALL(O_PID,sizeof(pid),0,GetProcessId(root_receipt_observer))) || pid==C.self.pid ||
    !CALL(O_TIMES,sizeof(born)+sizeof(ended)+sizeof(kernel)+sizeof(user),0,
          GetProcessTimes(root_receipt_observer,&born,&ended,&kernel,&user)) ||
    !ft64(born) || ft64(ended) || ft64(born)>C.self.created ||
    (DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(root_receipt_observer,0))!=WAIT_TIMEOUT ||
    !CALL(ROOT_RECEIPT_PIPE_SERVER,sizeof(server_pid),0,GetNamedPipeServerProcessId(root_receipt_reader,&server_pid)) ||
    server_pid!=pid || C.issue[0] || C.uncertain)
  return fail("ROOT_RECEIPT_INPUT_UNBOUND",C.last_error);
 root_ack_reader=(HANDLE)root_pending.vector.handles[0];
 if(!g2_root_pending_claim_v2(&root_pending,root_ack_reader))
  return FALSE;
 if(!g2_ack_reader_identity(root_ack_reader,root_receipt_reader,pid,
                            ROOT_RECEIPT_PIPE_TYPE,ROOT_RECEIPT_PIPE_MODE,ROOT_RECEIPT_PIPE_SERVER))
  return FALSE;
 root_ack_sender=(G2AckProcessRef){pid,ft64(born)};
 return TRUE;
}
static BOOL root_qualify_issuer_release(void)
{
    ZeroMemory(&root_release_authority,sizeof(root_release_authority));
    if(C.issue[0] || C.tail || C.uncertain || !root_birth_verified ||
       !root_parent_issuer_qualified || !root_parent_memory_qualified ||
       !root_parent_source.guard || !root_parent_source.compared ||
       !root_parent_source.matched || !root_parent_source.views_released ||
       !root_providers_verified || !root_self_source_from_issuer ||
       !root_receipt_observer || !root_receipt_reader || !root_ack_reader ||
       !valid_digest(C.manifest_sha))
        return fail("ROOT_ISSUER_PARENT_PATH_UNQUALIFIED",0);
    if(!g2_bind_issuer_from_parent(RB.parent,RB.expected_pid,RB.expected_created,
         G2_NATIVE_ENTRY_PATH,root_receipt_observer,root_ack_sender.pid,
         root_ack_sender.created,&root_issuer_source))
        return FALSE;
    root_release_authority.issuer=root_receipt_observer;
    root_release_authority.ack=root_ack_reader;
    root_release_authority.receipt=root_receipt_reader;
    root_release_authority.issuer_birth=root_ack_sender;
    strcpy_s(root_release_authority.manifest_sha,sizeof(root_release_authority.manifest_sha),C.manifest_sha);
    root_release_authority.independently_observed=root_issuer_source.verified;
    return root_release_authority.independently_observed;
}

/* The raw lane already belongs to the historical ENTRY -> ROOT output vector.
   A notice is a provisional prefix, not a terminal receipt or source authority. */
static BOOL root_bind_notice_writer(const wchar_t *expected_id)
{
    wchar_t path[PATH_CAP];
    char id[49],semantic[49];
    DWORD access=0;
    const DWORD append_rights=FILE_APPEND_DATA|SYNCHRONIZE|READ_CONTROL|FILE_READ_ATTRIBUTES;
    if(!root_pending.verified || !g2_root_stdout_id_shape(expected_id) ||
       !join(path,C.root,L"ENTRY_ROOT_STDOUT.raw"))
        return fail("ROOT_NOTICE_INPUT_SCOPE",0);
    root_notice_writer=(HANDLE)root_pending.vector.handles[1];
    if(!g2_root_pending_claim_v2(&root_pending,root_notice_writer) ||
       !root_query_handle(root_notice_writer,append_rights,&access) ||
       !file_identity(root_notice_writer,path,&root_notice_initial,FALSE) ||
       root_notice_initial.bytes || root_notice_initial.links!=1 ||
       !acl_read_only(root_notice_writer,TRUE,NULL))
        return fail("ROOT_NOTICE_ORIGINAL_OUTPUT_BINDING",C.last_error);
    identity_text(root_notice_initial.id,id);
    for(size_t i=0;i<48;++i)semantic[i]=(char)expected_id[i];
    semantic[48]=0;
    return !strcmp(id,semantic) || fail("ROOT_NOTICE_EXTERNAL_FILE_ID",0);
}

static BOOL root_publish_S_birth_notice(void)
{
    G2BirthNotice data={0};
    BYTE raw[G2_BIRTH_NOTICE_BYTES];
    Identity after;
    BOOL result;
    if(root_notice_entered || !root_notice_writer || !root_s_suspended_prepared ||
       !C.process || !C.thread || root_s_resume_issued || C.tail || C.issue[0] || C.uncertain)
        return fail("ROOT_S_BIRTH_NOTICE_ONCE_SCOPE",0);
    root_notice_entered=TRUE;
    if(!same_file_end(root_notice_writer,&root_notice_initial))
        return FALSE;
    data.root_pid=C.self.pid;data.root_created=C.self.created;
    data.child_pid=C.child.pid;data.child_created=C.child.created;
    data.root_local_child_handle=(uint64_t)(UINT_PTR)C.process;
    strcpy_s(data.manifest_sha,sizeof(data.manifest_sha),C.manifest_sha);
    memcpy(data.raw_file_id,root_notice_initial.id,sizeof(data.raw_file_id));
    if(!g2_notice_encode(&data,raw))
        return fail("ROOT_S_BIRTH_NOTICE_BODY",0);
    result=(BOOL)CALL_IO_H(O_WRITE,0,sizeof(raw),root_notice_writer,
                      (root_notice_issued=TRUE,WriteFile(root_notice_writer,raw,sizeof(raw),&root_notice_written,NULL)),
                      root_notice_written);
    if(root_notice_issued && C.active && C.active->stage==2)root_notice_returned=TRUE;
    if(!result || root_notice_written!=sizeof(raw) || C.uncertain || C.issue[0]) {
        if(root_notice_issued)C.uncertain=TRUE;
        return fail("ROOT_S_BIRTH_NOTICE_WRITE_UNCONFIRMED",C.last_error);
    }
    C.returned_writes+=root_notice_written;
    after=root_notice_initial;
    after.bytes=sizeof(raw);
    if(!same_file_end(root_notice_writer,&after))
        return fail("ROOT_S_BIRTH_NOTICE_END_OBJECT",C.last_error);
    hash_memory(raw,sizeof(raw),root_notice_sha);
    root_notice_matched=TRUE;
    return TRUE;
}

static BOOL root_duplicate_receipt(HANDLE from,HANDLE *to,const char *kind)
{
 DWORD flags=0; BOOL ok;
 *to=NULL;
 if(!from || C.live>=C.handle_cap)return fail("ROOT_RECEIPT_FORWARD_CAP",0);
 ok=(BOOL)CALL(O_DUPLICATE_HANDLE,0,0,DuplicateHandle((HANDLE)(LONG_PTR)-1,from,
            (HANDLE)(LONG_PTR)-1,to,0,TRUE,DUPLICATE_SAME_ACCESS));
 if(*to)hold(*to,kind);
 if(!ok || !*to || C.issue[0] || C.uncertain){C.uncertain=TRUE;return fail("ROOT_RECEIPT_FORWARD_UNKNOWN",C.last_error);}
 if(!CALL(O_HANDLE_INFO,sizeof(flags),0,GetHandleInformation(*to,&flags)) ||
    (flags&(HANDLE_FLAG_INHERIT|HANDLE_FLAG_PROTECT_FROM_CLOSE))!=HANDLE_FLAG_INHERIT)
  return fail("ROOT_RECEIPT_FORWARD_FLAGS",C.last_error);
 return TRUE;
}
static BOOL root_attach_external_lanes(void)
{
    uint64_t stdout_cap, stderr_cap;
    if (!number_member(&C.mj, 0, "outer_stdout_cap", &stdout_cap) || stdout_cap > PAYLOAD_CAP ||
        !number_member(&C.mj, 0, "outer_stderr_cap", &stderr_cap) || stderr_cap > PAYLOAD_CAP)
        return fail("ROOT_P_EXTERNAL_CAPS", 0);
    return g2_adopt_raw_lane(&external_root_lanes[0], &C.sinks[0], C.root,
                             L"ROOT_S_STDOUT.raw", C.stdout_cap, TRUE) &&
           g2_adopt_raw_lane(&external_root_lanes[1], &C.sinks[1], C.root,
                             L"ROOT_S_STDERR.raw", C.stderr_cap, TRUE) &&
           g2_adopt_raw_lane(&external_root_lanes[2], &root_forward_p[0], root_S_control,
                             L"outer_stdout.raw", (DWORD)stdout_cap, FALSE) &&
           g2_adopt_raw_lane(&external_root_lanes[3], &root_forward_p[1], root_S_control,
                             L"outer_stderr.raw", (DWORD)stderr_cap, FALSE) &&
           g2_set_raw_inheritable(external_root_lanes[2].metadata) &&
           g2_set_raw_inheritable(external_root_lanes[3].metadata);
}

/* A successful pipe or process creation can return two owned handles. */
static BOOL root_handle_pair_room(void){
 uint64_t used=(uint64_t)C.live+g2_entry_pending_untracked;
 if(C.uncertain||used>(uint64_t)C.handle_cap||2ULL>(uint64_t)C.handle_cap-used)
  return fail("ROOT_HANDLE_PAIR_RESERVATION",ERROR_NOT_ENOUGH_QUOTA);
 return TRUE;
}

static BOOL root_prepare_S_suspended(const wchar_t*manifest,const char*sha){
 wchar_t command[4096],raw_path[PATH_CAP];STARTUPINFOEXW si;SIZE_T bytes=0;HANDLE inherited[11 + 2 * G2_FORMAL_PROVIDER_COUNT];size_t inherited_count=5, grant_index;int command_used;BOOL member=FALSE;HANDLE token=NULL;DWORD integrity=0;
 if(!root_custody_reserved)return fail("ROOT_CUSTODY_RESERVATION_REQUIRED",0);
 if(root_binding_check&&(!join(raw_path,C.root,L"ROOT_S_STDOUT.raw")||!sink_create(&C.sinks[0],raw_path,C.stdout_cap)||!join(raw_path,C.root,L"ROOT_S_STDERR.raw")||!sink_create(&C.sinks[1],raw_path,C.stderr_cap)))return FALSE;
 if(!root_handle_pair_room())return FALSE;
 {SECURITY_ATTRIBUTES sa={sizeof(sa),NULL,TRUE};if(!CALL(O_PIPE,0,0,CreatePipe(&C.stdin_read,&C.stdin_write,&sa,4096)))return fail("ROOT_STDIN_CREATE",C.last_error);hold(C.stdin_read,"ROOT_S_stdin_read");hold(C.stdin_write,"ROOT_stdin_write");if(!CALL(O_INHERIT,0,0,SetHandleInformation(C.stdin_write,HANDLE_FLAG_INHERIT,0)))return FALSE;}
 if(CALL(O_ATTRIBUTE_SIZE,sizeof(bytes),0,InitializeProcThreadAttributeList(NULL,1,0,&bytes))||C.last_error!=ERROR_INSUFFICIENT_BUFFER||!bytes||bytes>sizeof(attribute_storage))return fail("ROOT_ATTRIBUTE_BOUND",C.last_error);
 if(!CALL(O_ATTRIBUTE_INIT,0,0,InitializeProcThreadAttributeList((LPPROC_THREAD_ATTRIBUTE_LIST)attribute_storage,1,0,&bytes)))return FALSE;C.attributes_initialized=TRUE;
 if(!root_query_grant((HANDLE)(LONG_PTR)-1,PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE,&root_parent_grant,"ROOT_query_wait_grant")||!root_query_grant(RY,JOB_OBJECT_QUERY|SYNCHRONIZE,&root_job_grant,"Y_query_wait_grant"))return FALSE;
 inherited[0]=C.stdin_read;inherited[1]=C.sinks[0].writer;inherited[2]=C.sinks[1].writer;inherited[3]=root_parent_grant;inherited[4]=root_job_grant;
 if(!root_binding_check){
  inherited[5]=external_root_lanes[2].writer;inherited[6]=external_root_lanes[2].metadata;
  inherited[7]=external_root_lanes[3].writer;inherited[8]=external_root_lanes[3].metadata;inherited_count=9;
  if(!g2_formal_provider_move_to_S(&g2_root_providers,inherited+9))return FALSE;
  inherited_count+=2*G2_FORMAL_PROVIDER_COUNT;
  if(!root_duplicate_receipt(root_receipt_reader,&inherited[inherited_count],"ROOT_S_receipt_reader_grant") ||
     !root_duplicate_receipt(root_receipt_observer,&inherited[inherited_count+1],"ROOT_S_observer_query_grant"))return FALSE;
  inherited_count+=2;
 }
 if(!CALL(O_ATTRIBUTE_UPDATE,0,0,UpdateProcThreadAttribute((LPPROC_THREAD_ATTRIBUTE_LIST)attribute_storage,0,PROC_THREAD_ATTRIBUTE_HANDLE_LIST,inherited,inherited_count*sizeof(inherited[0]),NULL,NULL)))return FALSE;
 ZeroMemory(&si,sizeof(si));si.StartupInfo.cb=sizeof(si);si.StartupInfo.dwFlags=STARTF_USESTDHANDLES;si.StartupInfo.hStdInput=inherited[0];si.StartupInfo.hStdOutput=inherited[1];si.StartupInfo.hStdError=inherited[2];si.lpAttributeList=(LPPROC_THREAD_ATTRIBUTE_LIST)attribute_storage;
 command_used=swprintf_s(command,4096,L"\"%s\" %s \"%s\" %S --root-parent %llu --root-job %llu --root-pid %lu --root-created %llu",root_S_path,root_origin_check?L"--root-origin-inspect":root_binding_check?L"--root-binding-inspect":L"--run",manifest,sha,(unsigned long long)(ULONG_PTR)root_parent_grant,(unsigned long long)(ULONG_PTR)root_job_grant,C.self.pid,(unsigned long long)C.self.created);if(command_used<0)return fail("ROOT_COMMAND_BOUND",0);
 if(!root_binding_check&&swprintf_s(command+command_used,4096-command_used,
       L" %s %llu %llu %S %llu %llu %S",G2_RAW_GRANT_FLAG,
       (unsigned long long)(ULONG_PTR)inherited[5],(unsigned long long)(ULONG_PTR)inherited[6],external_root_lanes[2].identity,
       (unsigned long long)(ULONG_PTR)inherited[7],(unsigned long long)(ULONG_PTR)inherited[8],external_root_lanes[3].identity)<0)
    return fail("ROOT_FORWARD_RAW_COMMAND_BOUND",0);
 if(!root_binding_check){
  command_used=(int)wcsnlen(command,_countof(command));
  if(command_used<0||command_used>=4096)return fail("ROOT_PROVIDER_COMMAND_BOUND",0);
  {int added=swprintf_s(command+command_used,4096-command_used,L" --formal-providers");
   if(added<0)return fail("ROOT_PROVIDER_COMMAND_BOUND",0);command_used+=added;}
  for(grant_index=9;grant_index<9+2*G2_FORMAL_PROVIDER_COUNT;grant_index++){
   int added=swprintf_s(command+command_used,4096-command_used,L" %llu",(unsigned long long)(UINT_PTR)inherited[grant_index]);
   if(added<0)return fail("ROOT_PROVIDER_COMMAND_BOUND",0);command_used+=added;
  }
  if(swprintf_s(command+command_used,4096-command_used,L" --receipt-reader %llu --receipt-observer %llu",
      (unsigned long long)(ULONG_PTR)inherited[inherited_count-2],
      (unsigned long long)(ULONG_PTR)inherited[inherited_count-1])<0)
   return fail("ROOT_RECEIPT_COMMAND_BOUND",0);
 }
 if(!root_S_source_guard || !same_file_end(root_S_source_guard,&root_S_source) ||
    !root_handle_pair_room())return FALSE;
 {wchar_t env[]=L"SystemRoot=C:\\Windows\0WINDIR=C:\\Windows\0\0";
  root_create_returned=(BOOL)CALL(ROOT_CREATE,0,0,(root_created=TRUE,CreateProcessW(root_S_path,command,NULL,NULL,TRUE,CREATE_SUSPENDED|DETACHED_PROCESS|EXTENDED_STARTUPINFO_PRESENT|CREATE_UNICODE_ENVIRONMENT,env,PROJECT_PATH,&si.StartupInfo,&C.pi)));
  root_create_result_known=root_created;root_create_error=C.last_error;
  /* Raw PI remains intact. FALSE slots have undefined ownership. */
  if(!root_create_returned){C.uncertain=TRUE;return fail("ROOT_CREATE_S_RETURN_UNKNOWN",C.last_error);}
  if(C.pi.hProcess)C.process=hold(C.pi.hProcess,"ROOT_original_S");if(C.pi.hThread)C.thread=hold(C.pi.hThread,"ROOT_original_S_thread");
  if(!C.process||!C.thread){C.uncertain=TRUE;return fail("ROOT_CREATE_S_TRUE_MISSING_HANDLE",0);}
 }
 if(!root_S_identity(FALSE)||!CALL(O_JOB_MEMBER,4,0,IsProcessInJob(C.process,RY,&member))||!member)return fail("ROOT_Y_S_BIRTH_MEMBERSHIP",0);
 if(!CALL(O_TOKEN_OPEN,0,0,OpenProcessToken(C.process,TOKEN_QUERY,&token)))return FALSE;hold(token,"ROOT_S_primary_query");
 if(!token_identity(token,TRUE,&integrity)||integrity<SECURITY_MANDATORY_HIGH_RID||!close_held(token))return fail("ROOT_ACTUAL_S_ROLE",0);
 if(!set_and_verify_ws(C.process,204800,67108864,&root_S_ws)||!close_held(root_parent_grant)||!close_held(root_job_grant))return FALSE;root_parent_grant=root_job_grant=NULL;
 if(!close_held(C.stdin_read)||!close_held(C.stdin_write)||!close_held(C.sinks[0].writer)||!close_held(C.sinks[1].writer))return FALSE;
 C.stdin_read=C.stdin_write=NULL;C.sinks[0].writer=C.sinks[1].writer=NULL;
 if(!root_binding_check&&(!close_held(inherited[5])||!close_held(inherited[6])||
                          !close_held(inherited[7])||!close_held(inherited[8])))return FALSE;
 if(!root_binding_check)for(grant_index=9;grant_index<inherited_count;grant_index++)
  if(!close_held(inherited[grant_index]))return FALSE;
 root_s_suspended_prepared = TRUE;
 return TRUE;
}

static BOOL root_ack_release_preflight(void)
{
    uint64_t closes=(uint64_t)C.live+g2_entry_pending_untracked+g2_entry_cleanup_extra;
    const G2RootReleaseRoom room={
        C.work_calls,C.work_cap,C.native_work,C.native_work_cap,
        C.source_work_read,C.work_read_cap,C.source_read_requests,C.read_cap,
        (uint64_t)C.clocks+C.freq_calls,C.clock_cap,
        C.tail_calls,C.tail_cap,C.native_tail,C.native_tail_cap,
        C.trace_count,G2_ROOT_PRE_REPORT_TRACE_CAP,closes
    };
    if (C.tail || C.uncertain || C.issue[0] || !g2_entry_clock_guard_enabled ||
        !root_custody_reserved || !g2_root_release_room(&room))
        return fail("ROOT_S_ACK_RESERVE_REQUIRED",ERROR_NOT_ENOUGH_QUOTA);
    return TRUE;
}

#include "../g2_manifest_qpc_window_v1.h"

static BOOL root_receive_qualified_S_release(const G2RootReleaseAuthority *authority)
{
    G2RootReleaseBinding binding={0};

    if (!authority || !authority->independently_observed ||
        !root_ack_reader || !root_receipt_reader || !root_receipt_observer ||
        authority->issuer!=root_receipt_observer || authority->ack!=root_ack_reader ||
        authority->receipt!=root_receipt_reader ||
        authority->issuer_birth.pid!=root_ack_sender.pid ||
        authority->issuer_birth.created!=root_ack_sender.created ||
        authority->manifest_sha[64] || !valid_digest(authority->manifest_sha) ||
        strcmp(authority->manifest_sha,C.manifest_sha))
        return fail("ROOT_S_BOUND_ACK_PENDING",0);
    if (!root_ack_release_preflight()) return FALSE;

    binding.issuer=root_ack_sender;
    binding.root=(G2AckProcessRef){C.self.pid,C.self.created};
    binding.supervisor=(G2AckProcessRef){C.child.pid,C.child.created};
    strcpy_s(binding.manifest_sha,sizeof(binding.manifest_sha),C.manifest_sha);
    if(!g2_entry_work_window_enabled) return fail("ROOT_R8_WINDOW_REQUIRED_BEFORE_RELEASE",0);
    return g2_receive_root_release(root_ack_reader,root_receipt_reader,root_receipt_observer,
                                   C.process,&binding,&root_release_seen);
}

static BOOL root_resume_prepared_S(const G2RootReleaseAuthority *authority)
{
    if (!root_s_suspended_prepared || !C.process || !C.thread ||
        root_s_resume_issued || root_resumed || C.issue[0] || C.uncertain)
        return fail("ROOT_S_RESUME_PRECONDITION", 0);

    if (!root_binding_check && !root_receive_qualified_S_release(authority))
        return FALSE;

    CALL(O_RESUME, 0, 0,
         (root_s_resume_issued = TRUE,
          root_s_resume_value = ResumeThread(C.thread),
          root_s_resume_returned = TRUE, root_s_resume_value));
    if (!root_s_resume_returned || root_s_resume_value != 1)
        return fail("ROOT_RESUME_S_UNKNOWN", C.last_error);
    root_resumed = TRUE;
    if (!close_held(C.thread))
        return FALSE;
    C.thread = NULL;
    return TRUE;
}

static const char*root_api(unsigned op)
{
    const char *issuer_name=g2_issuer_source_op_name(op);
    static const char*const images[]={"CreateFileMappingW_source","MapViewOfFile_source",
        "VirtualQuery_source","NtAreMappedFilesTheSame","UnmapViewOfFile_source",
        "GetModuleHandleW_source","FreeLibrary_source"};
    if(issuer_name)return issuer_name;
    if(op<O_LAST)return op_names[op];
    if(op>=G2_OP_SECTION&&op<=G2_OP_MODULE_RELEASE)return images[op-G2_OP_SECTION];
    if(op==ROOT_ASSIGN)return "AssignProcessToJobObject";
    if(op==ROOT_CREATE)return "CreateProcessW";
    if(op==ROOT_STOP)return "TerminateProcess";
    if(op==ROOT_RECEIPT_PIPE_TYPE)return "GetFileType_receipt";
    if(op==ROOT_RECEIPT_PIPE_MODE)return "GetNamedPipeHandleStateW_receipt";
    if(op==ROOT_RECEIPT_PIPE_SERVER)return "GetNamedPipeServerProcessId_receipt";
    if(op==G2_ACK_LOOKUP_MODULE)return "GetModuleHandleW_ack_compare";
    if(op==G2_ACK_LOOKUP_COMPARE)return "GetProcAddress_ack_compare";
    if(op==G2_ACK_COMPARE_OBJECT)return "CompareObjectHandles_ack_receipt";
    if(op==G2_ACK_PIPE_INFO)return "GetNamedPipeInfo_ack_reader";
    if(op==G2_S_FRAME_FILE_TYPE)return "GetFileType_release_frame";
    if(op==G2_S_FRAME_PIPE_STATE)return "GetNamedPipeHandleStateW_release_frame";
    if(op==G2_S_FRAME_PIPE_PEEK)return "PeekNamedPipe_release_frame";
    if(op>=O_LAST+110 && op<=O_LAST+115) {
        static const char *const parent_names[]={"ParentSection","ParentImageView","ParentDataView",
            "ParentQuery","ParentBackingCheck","ParentUnmap"};
        return parent_names[op-(O_LAST+110)];
    }
    if(op==O_LAST+116)return "ParentStdHandle";
    return "UNKNOWN";
}
static void root_report(size_t predicted){
 size_t claim=deferred_root_receipt?g2_readback_claim_width(predicted):0;
 uint64_t suffix=(deferred_root_receipt?27u:16u)+(predicted+8191)/8192+
      (deferred_root_receipt?0u:(predicted+HASH_CHUNK-1)/HASH_CHUNK)+C.live+(C.create_sd?1:0);
 size_t i,j,regular_groups=ROOT_STOP+(root_release_seen.attempted?17:14);char id[49],a[289],b[289],account[97];uint64_t sums[2][6];
 C.report_used=0;C.report_overflow=FALSE;
 appendf("{\"schema\":\"g2-native-outer-original-S-receipt/1\",\"state\":\"%s\",\"issue\":",root_origin_check?"ROOT_ORIGIN_CATALOG_INSPECT":root_binding_check?"ROOT_Y_S_BINDING_INSPECT":root_inspect?"INSPECT_ONLY_NO_START":root_safe&&!C.issue[0]&&!C.uncertain?"ROOT_EXPECTATIONS_COLLECTED_PENDING_EXTERNAL_ACCEPTANCE":"INCOMPLETE");string_json(C.issue);
 appendf(",\"Root_provider_metadata\":{\"verified\":%s,\"refs\":%u,\"json_path_limit\":200,\"metadata_only\":true,\"self_hash_from_verified_issuer\":%s}",root_providers_verified?"true":"false",root_provider_refs_count,root_self_source_from_issuer?"true":"false");
 appendf(",\"issuer_source_binding\":");
 g2_issuer_source_json(&root_issuer_source);
 appendf(",\"issuer_authority_basis\":\"VERIFIED_PARENT_RELEASE_CODE_AND_LIVE_PROTECTED_SOURCE\"");
 appendf(",\"S_create_return\":{\"known\":%s,\"returned\":%s,\"error\":%lu,\"raw_slots\":[\"%llu\",\"%llu\",%lu,%lu],\"FALSE_slot_ownership\":\"UNKNOWN_NOT_ADOPTED\"}",root_create_result_known?"true":"false",root_create_returned?"true":"false",root_create_error,(unsigned long long)(ULONG_PTR)C.pi.hProcess,(unsigned long long)(ULONG_PTR)C.pi.hThread,C.pi.dwProcessId,C.pi.dwThreadId);
 appendf(",\"S_resume\":{\"prepared\":%s,\"independent_ack_required\":%s,\"issued\":%s,\"returned\":%s,\"raw\":",
        root_s_suspended_prepared?"true":"false",root_binding_check?"false":"true",
        root_s_resume_issued?"true":"false",root_s_resume_returned?"true":"false");
 if(root_s_resume_returned)appendf("%lu}",root_s_resume_value);else appendf("null}");
 if(root_notice_entered)
  appendf(",\"S_birth_notice\":{\"issued\":%s,\"returned\":%s,\"matched\":%s,\"bytes\":%lu,\"sha256\":\"%s\"}",
      root_notice_issued?"true":"false",root_notice_returned?"true":"false",
      root_notice_matched?"true":"false",root_notice_written,root_notice_sha);
 if(root_release_seen.attempted)
  appendf(",\"S_release_ack\":{\"eof\":%s,\"matched\":%s,\"ack_bytes\":%lu,\"receipt_bytes\":%lu,\"ack_sha256\":\"%s\",\"receipt_sha256\":\"%s\"}",
      root_release_seen.ack_eof?"true":"false",root_release_seen.matched?"true":"false",
      root_release_seen.ack_bytes,root_release_seen.receipt_bytes,root_release_seen.ack_sha,root_release_seen.receipt_sha);
 appendf(",\"last_error\":%lu,\"root_source_sha256\":\"%s\",\"manifest_sha256\":\"%s\",\"ROOT\":{\"pid\":%lu,\"created\":\"%llu\",\"image\":",C.issue_error,root_own_sha,C.manifest_sha,C.self.pid,(unsigned long long)C.self.created);wide_json(C.self.image);
 appendf(",\"primary_type\":%lu,\"elevation\":%lu,\"integrity\":%lu},\"S\":{\"create_issued\":%s,\"resumed\":%s,\"pid\":%lu,\"created\":\"%llu\",\"exited\":\"%llu\",\"exit\":%lu,\"terminal\":%s,\"original_handle\":%s,\"peak_working\":%llu,\"peak_commit\":%llu,\"image\":",C.self_type,C.self_elevation,C.self_integrity,root_created?"true":"false",root_resumed?"true":"false",C.child.pid,(unsigned long long)C.child.created,(unsigned long long)C.child.exited,C.child.exit,C.child.terminal?"true":"false",C.process?"true":"false",(unsigned long long)C.peak_working,(unsigned long long)C.peak_commit);wide_json(C.child.image);
 appendf("},\"ROOT_lifecycle_memory\":{\"peak_working\":%llu,\"peak_commit\":%llu},\"ROOT_loaded_images_metadata_only\":[",(unsigned long long)C.self_peak_working,(unsigned long long)C.self_peak_commit);
 for(i=0;i<C.image_count;i++){Pin*p=&C.images[i];identity_text(p->identity.id,id);if(i)appendf(",");appendf("{\"path\":");wide_json(p->path);appendf(",\"bytes\":%llu,\"identity\":\"%s\",\"body_hashed_by_this_census\":false}",(unsigned long long)p->identity.bytes,id);}
 appendf("],\"ROOT_image_capture_failure\":");
 if(!root_image_capture_failed)appendf("null");
 else {Pin *p=&C.images[root_failed_image_index];
  appendf("{\"path_status\":\"%s\",\"path\":",root_failed_path_state==0?"UNAVAILABLE":root_failed_path_state==2?"TRUNCATED_OR_UNKNOWN":"OBSERVED");
  if(root_failed_path_state==0)appendf("null");else wide_json(p->path);
  if(root_failed_metadata_known){identity_text(p->identity.id,id);appendf(",\"metadata_known\":true,\"bytes\":%llu,\"identity\":\"%s\",\"links\":%lu,\"attributes\":%lu",
    (unsigned long long)p->identity.bytes,id,p->identity.links,p->identity.attributes);}
  else appendf(",\"metadata_known\":false,\"bytes\":null,\"identity\":null,\"links\":null,\"attributes\":null");
  {char raw[PATH_CAP*sizeof(wchar_t)*2+1];hex((const BYTE*)p->path,sizeof(p->path),raw);
   appendf(",\"path_buffer_utf16le_hex\":\"%s\"}",raw);}
 }
 appendf(",\"emergency_custody_tariff\":{\"reserved_before_S\":%s,\"selected_calls\":1,\"native_calls\":1,\"read_bytes\":0,\"write_bytes\":0,\"clocks\":0,\"new_handles\":0,\"issued_after_snapshot\":\"UNKNOWN_0_1_IF_TREE_UNKNOWN\",\"duration\":\"UNBOUNDED_RETAINED_UNKNOWN\"}",root_custody_reserved?"true":"false");
 appendf(",\"Root_hard_ws\":[%llu,%llu,%lu,%s],\"S_hard_ws_before_resume\":[%llu,%llu,%lu,%s],\"binding_inspect_only\":%s,\"binding_only_pass_before_own_suffix\":%s",(unsigned long long)root_own_ws.minimum,(unsigned long long)root_own_ws.maximum,root_own_ws.flags,root_own_ws.verified?"true":"false",(unsigned long long)root_S_ws.minimum,(unsigned long long)root_S_ws.maximum,root_S_ws.flags,root_S_ws.verified?"true":"false",root_binding_check?"true":"false",root_binding_check&&root_safe&&C.child.terminal&&C.child.exit==0&&!C.issue[0]&&!C.uncertain?"true":"false");
 appendf(",\"entry_birth_guard\":{\"kernel_membership_and_WS_at_entry\":%s,\"birth_requires_independent_suspended_creation_record\":true,\"parent_pid\":%lu,\"parent_created\":\"%llu\",\"parent_image\":",root_birth_verified?"true":"false",RB.original.pid,(unsigned long long)RB.original.created);wide_json(RB.original.image);appendf(",\"parent_any_job\":%s,\"parent_access\":%lu,\"job_access\":%lu,\"Y_submitted_by_ROOT\":false}",root_parent_any_job?"true":"false",root_entry_parent_access,root_entry_job_access);
 identity_text(root_S_source.id,id);appendf(",\"S_immutable_publication\":{\"identity\":\"%s\",\"expected_sha256\":\"%s\",\"ROOT_body_hash_repeated\":false,\"S_body_hash_before_P_required\":true},",id,root_S_expected_sha);
 hex(root_Y_submitted,144,a);hex(root_Y_observed,144,b);hex(root_Y_account,48,account);
 appendf("\"Y\":{\"submitted_hex\":\"%s\",\"observed_hex\":\"%s\",\"accounting_hex\":\"%s\",\"total\":%lu,\"active\":%lu,\"KillOnClose\":false},\"raw_S_streams\":[",a,b,account,root_Y_total,root_Y_active);
 for(i=0;i<2;i++){Sink*s=&C.sinks[i];if(i)appendf(",");identity_text(s->final_id.id,id);appendf("{\"path\":");wide_json(s->path);appendf(",\"identity\":\"%s\",\"bytes\":%llu,\"sha256\":\"%s\",\"finalized\":%s,\"eof\":%s,\"cap\":%lu",id,(unsigned long long)s->final_id.bytes,s->sha,s->finalized?"true":"false",s->eof?"true":"false",s->cap);g2_raw_snapshot_json(&external_root_snapshots[i]);appendf("}");}
 appendf("],\"API_phase_counts\":[");
 for(i=1;i<=regular_groups+G2_ISSUER_SOURCE_OP_COUNT;i++){unsigned report_op=i<=regular_groups?parent_report_op(i):(unsigned)G2_ISSUER_SOURCE_VALID_SD+(unsigned)(i-regular_groups-1);ZeroMemory(sums,sizeof(sums));for(j=0;j<C.trace_count;j++){Trace*t=&C.trace[j];unsigned phase=t->tail?1:0;if(t->op==report_op){sums[phase][0]++;sums[phase][1]+=t->read;sums[phase][2]+=t->write;if(t->stage!=2)sums[phase][3]++;if(!t->returned||t->error)sums[phase][4]++;}}
  if(i>1)appendf(",");appendf("{\"api\":");string_json(root_api(report_op));appendf(",\"work\":[%llu,%llu,%llu,%llu,%llu],\"tail\":[%llu,%llu,%llu,%llu,%llu]}",(unsigned long long)sums[0][0],(unsigned long long)sums[0][1],(unsigned long long)sums[0][2],(unsigned long long)sums[0][3],(unsigned long long)sums[0][4],(unsigned long long)sums[1][0],(unsigned long long)sums[1][1],(unsigned long long)sums[1][2],(unsigned long long)sums[1][3],(unsigned long long)sums[1][4]);}
 appendf("],\"non_success_shaped_return_rows\":[");{BOOL first=TRUE;for(i=0;i<C.trace_count;i++){Trace*t=&C.trace[i];if(t->stage!=2||!t->returned||t->error){if(!first)appendf(",");first=FALSE;appendf("[%u,%u,%u,\"%llu\",%lu,\"%llu\",\"%llu\",\"%llu\"]",t->op,t->tail,t->stage,(unsigned long long)t->returned,t->error,(unsigned long long)t->before,(unsigned long long)t->after,(unsigned long long)t->object);}}}
 appendf("],\"native_backing_returns\":{\"source_op\":%u,\"parent_op\":%u,\"rows\":[",
          (unsigned)G2_OP_SAME_BACKING,(unsigned)G2_PARENT_SAME_BACKING);
 {BOOL first=TRUE;for(i=0;i<C.trace_count;i++){Trace*t=&C.trace[i];
  if(t->op==G2_OP_SAME_BACKING||t->op==G2_PARENT_SAME_BACKING){
   if(!first)appendf(",");first=FALSE;
   appendf("[%u,%u,%u,\"%llu\",%lu,\"%llu\",\"%llu\",\"%llu\",%lu]",
    t->op,t->tail,t->stage,(unsigned long long)t->returned,t->error,
    (unsigned long long)t->before,(unsigned long long)t->after,(unsigned long long)t->object,(DWORD)t->returned);
  }}}
 appendf("]},\"trace_guard\":{\"limit\":%u,\"backing_limit\":%u,\"backing_count\":%lu,\"refused\":%s,\"first_op\":%lu,\"phase\":%lu,\"reason\":%lu,\"count\":%lu,\"overflow\":%s},\"handle_ledger\":[",
        G2_ROOT_PRE_REPORT_TRACE_CAP,G2_ROOT_PRE_REPORT_BACKING_CAP,g2_root_backing_trace_count,g2_root_trace_refused?"true":"false",
        g2_root_first_refused_op,g2_root_first_refused_phase,g2_root_first_refused_reason,g2_root_refusal_count,g2_root_refusal_overflow?"true":"false");for(i=0;i<C.held_count;i++){Held*h=&C.held[i];if(i)appendf(",");appendf("{\"value\":\"%llu\",\"kind\":",(unsigned long long)(ULONG_PTR)h->value);string_json(h->kind);appendf(",\"close_issued\":%s,\"closed\":%s}",h->issued?"true":"false",h->closed?"true":"false");}
 appendf("],\"root_report_finalization_tariff\":{\"own_report_bytes\":%llu,\"post_snapshot_selected_calls\":%llu,\"post_snapshot_source_file_requests\":%llu,\"post_snapshot_metadata_buffer_requests\":%u,\"post_snapshot_write_requests\":%llu,\"readback_owner\":\"%s\",\"known_final_handles_if_original_ROOT_exit0\":0,\"basis\":\"SOURCE_SUCCESS_SUFFIX_REQUIRES_INDEPENDENT_ORIGINAL_ROOT_EXIT0\"},\"before_root_report\":{",(unsigned long long)predicted,(unsigned long long)suffix,(unsigned long long)((deferred_root_receipt?claim:predicted)+1),
        deferred_root_receipt?3360u:2224u,(unsigned long long)(predicted+claim),deferred_root_receipt?"OUTER_KEEPER":"PRODUCER");
appendf("\"work_calls\":%llu,\"tail_calls\":%llu,\"native_work\":%llu,\"native_tail\":%llu,\"clock_reads\":%llu,\"source_file_requests\":%llu,\"metadata_buffer_requests\":%llu,\"accepted_writes\":%llu,\"live_handles\":%llu,\"peak_handles\":%llu,\"native_context_bytes\":%llu},\"custody\":\"%s\",\"R8_semantics\":\"R57_CHECKED_ADMISSION_AND_RETAINED_UNKNOWN\",\"STRICT_120S_COMPLETION_PROVED\":false,\"S_evidence_body_verification\":\"SEPARATE_OFFLINE_VERIFIER_AFTER_ORIGINAL_S_TERMINAL\",\"formal_P_create_count_claimed_by_ROOT\":0,\"whole_goal_complete\":false}\n",(unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,(unsigned long long)C.native_work,(unsigned long long)C.native_tail,(unsigned long long)(C.clocks+C.freq_calls),(unsigned long long)C.source_read_requests,(unsigned long long)(C.read_requests-C.source_read_requests),(unsigned long long)C.returned_writes,(unsigned long long)C.live,(unsigned long long)C.peak,(unsigned long long)ROOT_NATIVE_STORAGE_BYTES,root_created&&!root_safe?"ROOT_RETAINS_OWNED_HANDLES_WHILE_TREE_UNKNOWN":"TERMINAL_OR_NO_CHILD");
}

#include "g2_native_role_source_chain_v1.h"
#include "g2_formal_provider_root_v3.h"

int wmain(int argc,wchar_t**argv){
 if(argc>=2&&!wcscmp(argv[1],L"--formal-provider-component"))return g2_formal_provider_component(argc,argv);
 if(argc>=2&&!wcscmp(argv[1],L"--formal-provider-forward-component"))return g2_formal_provider_forward_component(argc,argv);
 if(argc>=2&&!wcscmp(argv[1],G2_CHAIN_ROOT_MODE))return g2_chain_role(argc,argv,TRUE);
 if(argc>=2&&!wcscmp(argv[1],G2_ROLE_SOURCE_INSPECT))return g2_role_source_inspect(argc,argv);

 BOOL ok=FALSE,ready=FALSE,persisted=FALSE;wchar_t receipt[PATH_CAP];char digest[65];size_t i;
 ZeroMemory(&C,sizeof(C));C.native_work_cap=7500;C.native_tail_cap=2500;C.clock_cap=8192;C.handle_cap=64;C.work_cap=1200;C.tail_cap=336;C.read_cap=C.work_read_cap=C.tail_read_cap=SOURCE_CAP;C.write_cap=PAYLOAD_CAP;C.deadline=1e100;
 if(argc<2||!( (argc==G2_ROOT_OBSERVE_ARGC&&!wcscmp(argv[1],L"--observe")) ||
   (argc==12&&(!wcscmp(argv[1],L"--inspect")||!wcscmp(argv[1],L"--binding-inspect")||
                !wcscmp(argv[1],L"--origin-inspect"))) ))return 2;root_inspect=!wcscmp(argv[1],L"--inspect");root_origin_check=!wcscmp(argv[1],L"--origin-inspect");root_binding_check=root_origin_check||!wcscmp(argv[1],L"--binding-inspect");
 if(!native_take(1))return 2;C.freq_calls=1;if(!QueryPerformanceFrequency(&C.frequency)||C.frequency.QuadPart<=0)return 2;C.epoch=now();C.start_qpc=C.last_qpc;C.deadline=C.epoch+120;g2_entry_work_deadline=C.epoch+90;
 if(!root_binding_check&&!root_inspect){uintptr_t standard[3];
  standard[0]=(uintptr_t)CALL(ROOT_STD_HANDLE,0,0,GetStdHandle(STD_INPUT_HANDLE));
  standard[1]=(uintptr_t)CALL(ROOT_STD_HANDLE,0,0,GetStdHandle(STD_OUTPUT_HANDLE));
  standard[2]=(uintptr_t)CALL(ROOT_STD_HANDLE,0,0,GetStdHandle(STD_ERROR_HANDLE));
  if(!g2_root_pending_capture_v2(argc,(const wchar_t *const *)argv,standard,&root_pending))goto finish;
  g2_root_vector_preheld=TRUE;
 }
 if(!root_arguments(12,argv))goto finish;
 if(wcslen(argv[3])!=64){fail("ROOT_DIGEST_WIDTH",0);goto finish;}for(i=0;i<64;i++){if(argv[3][i]>127){fail("ROOT_DIGEST_ASCII",0);goto finish;}digest[i]=(char)argv[3][i];}digest[64]=0;
 if(!root_binding_check&&!root_inspect&&!root_pending_integration_ready())goto finish;
 if(!root_adopt_birth_guard())goto finish;
 if(!CALL(O_SELF_IMAGE,sizeof(C.self_path),0,GetModuleFileNameW(NULL,C.self_path,PATH_CAP))||!prepare_authority()||!create_descriptor()||!load_manifest(argv[2],digest))goto finish;
 if(!root_binding_check&&!root_inspect){
  if(!g2_manifest_qpc_window(&C.mj,G2_QPC_ROOT,&g2_entry_work_deadline))goto finish;
  g2_entry_work_window_enabled=TRUE;
 }
 if(!(root_binding_check||root_inspect?root_configure():root_configure_guarded())||!root_prepare(FALSE))goto finish;
 if(!root_binding_check&&!root_inspect&&
    !g2_parse_root_source_grant(28,argv,25,&root_source_grant))goto finish;
 if(!root_capture_images())goto finish;
 ready=root_sources_and_proofs();if(root_inspect||!ready)goto finish;
 if(!root_binding_check) {
  if(wcscmp(argv[28],L"--formal-providers") ||
     !g2_formal_provider_accept(argv+29,&g2_root_providers) ||
     !g2_formal_provider_bind(&g2_root_providers,root_source_grant.metadata,root_source_grant.mapping) ||
     !root_adopt_receipt_inputs(argc,argv) || !root_bind_notice_writer(argv[59]))goto finish;
  if(!root_provider_forwarding_ready() || !root_qualify_issuer_release())goto finish;
 }
 if(!root_binding_check&&(!g2_root_parse_pending_raw(25,argv,external_root_lanes)||
                          !root_attach_external_lanes()))goto finish;
 {wchar_t claim[PATH_CAP];const char*body="{\"state\":\"ROOT_CONSUMED_BEFORE_S_CREATE\",\"runs\":1,\"automatic_reruns\":0}\n";if(!join(claim,C.root,L"ROOT_consumed.json")||!publish(claim,(const BYTE*)body,strlen(body)))goto finish;}
 if(!root_birth_verified || !root_prepare_S_suspended(argv[2],digest) ||
    (!root_binding_check && !root_publish_S_birth_notice()) ||
    !root_resume_prepared_S(&root_release_authority))goto finish;
 while(!C.child.terminal&&now()<g2_entry_work_deadline){if(root_wait(1000,g2_entry_work_deadline))break;if(C.issue[0])goto finish;}
 ok=C.child.terminal&&C.child.exit==0;
finish:
 C.tail=TRUE;
 if(root_created&&C.process&&!C.child.terminal&&!root_stop){root_stop=TRUE;if(!CALL(ROOT_STOP,0,0,TerminateProcess(C.process,1128476724)))C.uncertain=TRUE;}
 if(root_created&&C.process&&!C.child.terminal)root_wait((DWORD)((C.deadline-now())>5?5000:0),C.deadline);
 if(RY&&root_created){unsigned poll;BOOL accounting_known=FALSE;for(poll=0;poll<20&&now()<C.deadline;poll++){accounting_known=root_Y_snapshot();if(!accounting_known)break;if(root_Y_active==1)break;CALL(O_SLEEP,0,0,(Sleep(25),1));}root_safe=accounting_known&&(C.child.terminal||(!C.process&&root_Y_total==1))&&root_Y_active==1;if(ok&&root_Y_total!=(root_binding_check?2u:6u)){ok=FALSE;fail("ROOT_WHOLE_CREATED_SCOPE",0);}}
 else root_safe=!root_created;
 if(root_created && root_safe && root_S_source_guard &&
    !same_file_end(root_S_source_guard,&root_S_source))C.uncertain=TRUE;
 if(C.attributes_initialized){CALL(O_ATTRIBUTE_DELETE,0,0,(DeleteProcThreadAttributeList((LPPROC_THREAD_ATTRIBUTE_LIST)attribute_storage),1));C.attributes_initialized=FALSE;}
 for(i=0;i<2;i++){
  if(C.sinks[i].guard){if(!root_safe||!sink_finalize(&C.sinks[i],TRUE))C.uncertain=TRUE;}
  else if(root_created&&!root_binding_check&&C.sinks[i].path[0]&&
          (!root_safe||!g2_take_raw_snapshot(&external_root_lanes[i],&C.sinks[i],TRUE,&external_root_snapshots[i])))
   C.uncertain=TRUE;
 }
 {PROCESS_MEMORY_COUNTERS_EX m;ZeroMemory(&m,sizeof(m));m.cb=sizeof(m);if(CALL(O_MEMORY,sizeof(m),0,K32GetProcessMemoryInfo((HANDLE)(LONG_PTR)-1,(PROCESS_MEMORY_COUNTERS*)&m,sizeof(m)))){C.self_peak_working=m.PeakWorkingSetSize;C.self_peak_commit=m.PeakPagefileUsage;}}
 deferred_root_receipt=ready&&ok&&root_safe&&C.root_ready&&!root_binding_check&&!root_inspect&&!C.issue[0]&&!C.uncertain;
 {size_t predicted=0;unsigned iteration;for(iteration=0;iteration<8;iteration++){root_report(predicted);if(C.report_used==predicted)break;predicted=C.report_used;}if(iteration==8)fail("ROOT_REPORT_FIXED_POINT",0);}
 g2_root_report_snapshot_done=TRUE;
 if(C.report_used>ROOT_RECEIPT_CAP)fail("ROOT_RECEIPT_COMPLETE_WIDTH_UNPROVED",0);
 if(!C.report_overflow&&C.report_used<=ROOT_RECEIPT_CAP){if(C.root_ready&&join(receipt,C.root,L"ROOT_RECEIPT.json"))
    persisted=deferred_root_receipt?g2_publish_deferred_receipt(receipt,(const BYTE*)C.report,C.report_used,C.manifest_sha)
                                     :publish(receipt,(BYTE*)C.report,C.report_used);else if(safe_path(argv[2])&&beneath(argv[2],RESEARCH_PATH)&&swprintf_s(receipt,PATH_CAP,L"%s.root.readiness.json",argv[2])>0)publish(receipt,(BYTE*)C.report,C.report_used);}
 if(root_created&&!root_safe){
  /* One selected/native call was reserved before S creation. No new clock,
     status, read, write, or handle request occurs here. The durable prefix
     records issue as UNKNOWN(0-1); successful completion is never inferred.
     Sleep retains ROOT/Y even when S is already terminal and descendants
     remain unknown. R57 checked gates do not promise this wait will end. */
  C.tail_calls++;C.native_tail++;
  Sleep(INFINITE);
  return 2;
 }
 if(!release_all())ok=FALSE;
 return ready&&persisted&&(ok||root_inspect)&&!C.issue[0]&&!C.uncertain?0:2;
}
