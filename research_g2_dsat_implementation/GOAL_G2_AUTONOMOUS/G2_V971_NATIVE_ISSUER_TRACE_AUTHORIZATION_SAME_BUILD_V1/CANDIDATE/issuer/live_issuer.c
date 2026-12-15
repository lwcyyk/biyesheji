/* Current protected issuer lifecycle. Formal authority is supplied only by
   same-attempt protected documents and the post-Commit observer response. */
#include "source_preparation.c"
#include "../g2_bounded_native_wait_v1.h"
#include "g2_live_entry_controller_v2.h"
#include "g2_issuer_entry_offer_adopt_v1.h"
#include "g2_root_release_ack_v1.h"
#include "g2_s_birth_prefix_v1.h"
#include "g2_observer_ack_event_v1.h"

#define LIVE_COMMIT_CAP 8192U
#define LIVE_APPROVAL_CAP 8192U
#define LIVE_CONTROL_CAP 4096U
#define LIVE_NAMED_POLL_LIMIT 128U
#define LIVE_INPUT_DIR_PREFIX RESEARCH_PATH L"\\G2_NATIVE_FORMAL_ATTEMPT_"
#define G2_LIVE_OBSERVER_PYTHON L"C:\\Program Files\\Python314\\python.exe"
#define LIVE_PARENT_QUERY ((Op)(O_LAST+152))
#define LIVE_STD_INPUT ((Op)(O_LAST+154))
#define LIVE_STD_OUTPUT ((Op)(O_LAST+155))
__declspec(dllimport) LONG NTAPI NtQueryInformationProcess(HANDLE,ULONG,PVOID,ULONG,PULONG);

static G2LiveEntry entry_live;
static G2IssuerAdoptedOffer root_live;
static G2LiveStream live_streams[2];
static HANDLE observer_original,supervisor_original;
static HANDLE control_directory_guard;
static DWORD observer_pid;
static uint64_t observer_created;
static wchar_t input_directory[PATH_CAP];
static wchar_t root_raw_path[PATH_CAP];
static Pin *plan_pin,*commit_pin,*approval_pin;
static BYTE post_commit_nonce[32];
static char post_commit_hex[65],joint_digest[65];
static BOOL committed,approved,root_terminal,supervisor_terminal,source_final;
static BOOL stdout_prefix_known;
static size_t trace_export_prefix;
static BOOL trace_exported;
static size_t trace_export_suffix;
static char trace_export_id[49],trace_export_sha[65];
static BOOL raw_finalize_issued,raw_finalized,normal_tail_pending;
static double issuer_epoch,issuer_work_deadline,issuer_end_deadline;
static DWORD issuer_work_polls,issuer_tail_polls;
static Identity live_raw_initial[2];
static char live_raw_ids[2][49];
static Pin *issuer_contract_pin;
static HANDLE witness_authority_original;
static BOOL issuer_accept_witness_contract(Json *contract);

#include "../g2_issuer_clock_bound_v1.h"
#include "../g2_post_commit_poll_v1.h"
#include "../issuer_clock_admission.inc"

static BOOL issuer_runtime_contract(const char *expected_sha)
{
    wchar_t path[PATH_CAP];Json contract;
    uint64_t work_ms=0,end_ms=0,tail_ms=0,work_polls=0,tail_polls=0;
    uint64_t work_calls=0,tail_calls=0;
    if(!join(path,input_directory,L"issuer_control_contract.json"))return FALSE;
    if(C.pin_count>=PIN_CAP)return fail("LIVE_CONTROL_CONTRACT_PIN_CAPACITY",0);
    issuer_contract_pin=&C.pins[C.pin_count++];
    issuer_contract_pin->handle=open_file(path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);
    if(wcscpy_s(issuer_contract_pin->path,PATH_CAP,path) || !issuer_contract_pin->handle ||
       !file_identity(issuer_contract_pin->handle,path,&issuer_contract_pin->identity,FALSE) ||
       issuer_contract_pin->identity.links!=1 || issuer_contract_pin->identity.bytes<=0 ||
       issuer_contract_pin->identity.bytes>8192 || !acl_read_only(issuer_contract_pin->handle,TRUE,NULL) ||
       !hash_handle(issuer_contract_pin->handle,&issuer_contract_pin->identity,issuer_contract_pin->sha,C.document,sizeof(C.document)) ||
       strcmp(issuer_contract_pin->sha,expected_sha) ||
       !parse(&contract,C.document,(size_t)issuer_contract_pin->identity.bytes,C.pt) ||
       !jeq(&contract,member(&contract,0,"schema"),"g2-live-issuer-control-contract/1") ||
       !jeq(&contract,member(&contract,0,"state"),"APPROVED") ||
       !boolean_member(&contract,0,"bootstrap_and_final_record_included") ||
       !number_member(&contract,0,"work_ms",&work_ms) || !work_ms || work_ms>120000 ||
       !number_member(&contract,0,"end_ms",&end_ms) || end_ms>180000 || end_ms<=work_ms ||
       !number_member(&contract,0,"tail_reserved_ms",&tail_ms) || !tail_ms || tail_ms>end_ms-work_ms ||
       !number_member(&contract,0,"work_polls",&work_polls) || !work_polls || work_polls>4096 ||
       !number_member(&contract,0,"tail_polls",&tail_polls) || !tail_polls || tail_polls>4096 ||
       !number_member(&contract,0,"work_calls",&work_calls) || !work_calls || work_calls>3000 ||
       !number_member(&contract,0,"tail_calls",&tail_calls) || tail_calls<2 || tail_calls>1000 ||
       work_calls+tail_calls>TRACE_CAP || work_calls<C.work_calls || tail_calls<C.tail_calls)
        return fail("LIVE_APPROVED_ISSUER_TIME_AND_CALL_CONTRACT_REQUIRED",0);
    C.work_cap=(DWORD)work_calls;C.tail_cap=(DWORD)tail_calls;
    issuer_work_polls=(DWORD)work_polls;issuer_tail_polls=(DWORD)tail_polls;
    return issuer_accept_clock_window(&contract,work_ms,end_ms,tail_ms) &&
           issuer_accept_witness_contract(&contract);
}

static BOOL issuer_raw_end(void)
{
    static const wchar_t *const names[]={L"issuer.entry.stdout.raw",L"issuer.entry.stderr.raw"};
    wchar_t path[PATH_CAP];Identity final_id;
    if(!live_streams[0].eof || !live_streams[1].eof)return FALSE;
    if(raw_finalize_issued)return raw_finalized;
    raw_finalize_issued=TRUE;
    for(unsigned i=0;i<2;++i) {
        if(!live_streams[i].eof || !join(path,input_directory,names[i]) ||
           !file_identity(live_streams[i].raw,path,&final_id,FALSE) || final_id.links!=1 ||
           memcmp(final_id.id,live_raw_initial[i].id,24) || final_id.bytes<0 ||
           (uint64_t)final_id.bytes!=live_streams[i].bytes ||
           !CALL(O_FLUSH,0,0,FlushFileBuffers(live_streams[i].raw))){C.uncertain=TRUE;return FALSE;}
        identity_text(final_id.id,live_raw_ids[i]);
    }
    raw_finalized=TRUE;
    return TRUE;
}

static BOOL issuer_close_before_trace(void)
{
    BOOL good=TRUE;
    for(size_t i=C.held_count;i>0;--i) {
        Held *item=&C.held[i-1];
        if(!item->closed && !item->issued && item->value!=control_directory_guard && !close_held(item->value))
            good=FALSE;
    }
    return good && !C.uncertain;
}

static BOOL issuer_same_instance(HANDLE process,DWORD pid,uint64_t created,BOOL terminal)
{
    FILETIME born={0},gone={0},kernel={0},user={0};
    DWORD wait;
    if(!process || (DWORD)CALL(O_PID,sizeof(DWORD),0,GetProcessId(process))!=pid ||
       !CALL(O_TIMES,32,0,GetProcessTimes(process,&born,&gone,&kernel,&user)) ||
       ft64(born)!=created)return fail("LIVE_SAME_ORIGINAL_INSTANCE",C.last_error);
    wait=(DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(process,0));
    return terminal ? wait==WAIT_OBJECT_0 && ft64(gone)>=created : wait==WAIT_TIMEOUT && !ft64(gone);
}

static BOOL issuer_parent_observer(void)
{
    ULONG_PTR basic[6]={0};ULONG used=0;
    DWORD ordinary=0,integrity=0,width=PATH_CAP;BOOL member=TRUE;
    wchar_t image[PATH_CAP];HANDLE token=NULL;
    if(!exact_handle_access(observer_original,PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE|READ_CONTROL) ||
       !issuer_clear_inheritance(observer_original) ||
       !issuer_same_instance(observer_original,observer_pid,observer_created,FALSE) ||
       (LONG)CALL(LIVE_PARENT_QUERY,sizeof(basic),0,NtQueryInformationProcess(
           (HANDLE)(LONG_PTR)-1,0,basic,sizeof(basic),&used))!=0 ||
       used!=sizeof(basic) || basic[4]!=(ULONG_PTR)C.self.pid || basic[5]!=(ULONG_PTR)observer_pid ||
       !issuer_private_object(observer_original,FALSE,&ordinary) ||
       !CALL(O_IMAGE,sizeof(image),0,QueryFullProcessImageNameW(observer_original,0,image,&width)) ||
       !width || width>=PATH_CAP || _wcsicmp(image,G2_LIVE_OBSERVER_PYTHON) ||
       !CALL(O_JOB_MEMBER,sizeof(member),0,IsProcessInJob(observer_original,NULL,&member)) || member ||
       !CALL(O_TOKEN_OPEN,0,0,OpenProcessToken(observer_original,TOKEN_QUERY,&token)))
        return fail("LIVE_INDEPENDENT_OBSERVER_ORIGINAL_PARENT",C.last_error);
    hold(token,"issuer_observer_primary_query");
    if(!token_identity(token,TRUE,&integrity) || integrity<SECURITY_MANDATORY_HIGH_RID || !close_held(token))
        return fail("LIVE_OBSERVER_PRIMARY_SOURCE_ROLE",0);
    return observer_created<=C.self.created;
}

#include "g2_issuer_metered_commit_witness_v684.h"

/* Exactly one bounded LF-terminated JSON message per state. Bytes beyond its
   boundary refuse the transition; a sender cannot prequeue START with COMMIT. */
static BOOL issuer_control_message(Json *view,char body[LIVE_CONTROL_CAP],
                                   unsigned polls,unsigned interval,double cutoff)
{
    HANDLE input=(HANDLE)(UINT_PTR)CALL(LIVE_STD_INPUT,0,0,GetStdHandle(STD_INPUT_HANDLE));
    DWORD used=0,requested=0;
    unsigned limit=polls?polls:LIVE_NAMED_POLL_LIMIT;
    if(!input || input==INVALID_HANDLE_VALUE)return FALSE;
    for(unsigned poll=0;poll<limit;++poll) {
        DWORD available=0,got=0,request;
        if(!issuer_same_instance(observer_original,observer_pid,observer_created,FALSE) ||
           !CALL(G2_LIVE_PIPE_PEEK,sizeof(available),0,PeekNamedPipe(input,NULL,0,NULL,&available,NULL)))
            return fail("LIVE_OBSERVER_CONTROL_ORIGIN",C.last_error);
        if(available) {
            if(used>=LIVE_CONTROL_CAP-1 || available>LIVE_CONTROL_CAP-1-used)
                return fail("LIVE_CONTROL_MESSAGE_BOUND",0);
            if(polls && available>G2_START_MAX_MESSAGE-requested)
                return fail("LIVE_BOUNDED_CONTROL_INPUT_REQUEST",0);
            request=available;requested+=request;
            if(!CALL_IO(O_READ,request,0,ReadFile(input,body+used,request,&got,NULL),got) || !got)
                return FALSE;
            used+=got;body[used]=0;
            for(DWORD i=0;i<used;++i)if(body[i]=='\n') {
                if(i+1!=used)return fail("LIVE_CONTROL_EXTRA_FRAME",0);
                return parse(view,body,used,C.pt);
            }
        }
        if(polls){
            if(poll+1U<limit && !CALL(O_SLEEP,0,0,(Sleep(g2_start_poll_delay(interval,
                (double)C.active->before/(double)C.frequency.QuadPart,cutoff)),1)))return FALSE;
        }else if(!CALL(O_SLEEP,0,0,(Sleep(25),1)))return FALSE;
    }
    return fail("LIVE_OBSERVER_CONTROL_DEADLINE",WAIT_TIMEOUT);
}

static BOOL issuer_emit_original_ack(void)
{
    char frame[G2_OBSERVER_ACK_EVENT_CAP];
    int width = g2_format_observer_ack_event(frame, sizeof(frame), C.self.pid, C.self.created,
                                            entry_live.original.dwProcessId, entry_live.born);
    HANDLE output;
    if (!width) return fail("LIVE_ORIGINAL_ACK_EVENT_WIDTH", 0);
    output = (HANDLE)(UINT_PTR)CALL(LIVE_STD_OUTPUT,0,0,GetStdHandle(STD_OUTPUT_HANDLE));
    if (!output || output==INVALID_HANDLE_VALUE) return fail("LIVE_ORIGINAL_ACK_OUTPUT", C.last_error);
    return write_bytes(output,(const BYTE *)frame,(DWORD)width);
}

static Pin *issuer_bound_reference(Json *view,int object,const wchar_t *leaf,uint64_t cap,char *body,size_t room)
{
    wchar_t path[PATH_CAP],wanted[PATH_CAP];
    char id[49],sha[65],actual[49];uint64_t bytes=0;
    Pin *pin;
    if(!wide_string(view,member(view,object,"path"),path,PATH_CAP) ||
       !join(wanted,input_directory,leaf) || wcscmp(path,wanted) ||
       !ascii(view,member(view,object,"identity"),id,sizeof(id)) || strlen(id)!=48 ||
       !ascii(view,member(view,object,"sha256"),sha,sizeof(sha)) || !valid_digest(sha) ||
       !number_member(view,object,"bytes",&bytes) || !bytes || bytes>cap)
        return NULL;
    pin=pin_file(path,bytes,sha,TRUE,body,room);
    if(!pin)return NULL;
    identity_text(pin->identity.id,actual);
    return strcmp(id,actual)?NULL:pin;
}

static BOOL issuer_document_instance(Json *view)
{
    uint64_t pid=0,born=0;wchar_t text[32];
    return number_member(view,0,"issuer_pid",&pid) && pid==C.self.pid &&
        wide_string(view,member(view,0,"issuer_created"),text,_countof(text)) &&
        root_decimal(text,&born) && born==C.self.created &&
        number_member(view,0,"entry_pid",&pid) && pid==entry_live.original.dwProcessId &&
        wide_string(view,member(view,0,"entry_created"),text,_countof(text)) &&
        root_decimal(text,&born) && born==entry_live.born;
}

static BOOL issuer_observe_commit(Json *message)
{
    Json plan,commit;
    char body[LIVE_COMMIT_CAP + 1],plan_digest[65];
    int final,qualification;
    static const char *const gates[]={"full_G4","full_B_H","all_R1_R8","remaining_one_attempt","all_owners_priced"};
    if(!jeq(message,member(message,0,"op"),"COMMIT"))return FALSE;
    plan_pin=issuer_bound_reference(message,member(message,0,"plan"),L"execution_plan.json",32768,
                                   C.document,sizeof(C.document));
    if(!plan_pin || !parse(&plan,C.document,(size_t)plan_pin->identity.bytes,C.dt) ||
       !jeq(&plan,member(&plan,0,"schema"),"g2-qualified-formal-execution-plan/1") ||
       !boolean_member(&plan,0,"approved") || !boolean_member(&plan,0,"genuine_Grant_issued"))
        return fail("LIVE_PLAN_QUALIFIED_DOCUMENT_REQUIRED",0);
    if(!issuer_plan_clock_matches(&plan))return FALSE;
    qualification=member(&plan,0,"qualification");
    for(size_t i=0;i<_countof(gates);++i)
        if(!boolean_member(&plan,qualification,gates[i]))return fail("LIVE_PLAN_FULL_ADMISSION_REQUIRED",0);
    {
        wchar_t stamp[32];uint64_t pid=0,born=0,runs=0,retries=0;
        int authority=member(&plan,0,"entry_authority");
        if(!number_member(&plan,0,"runs",&runs) || runs!=1 ||
           !number_member(&plan,0,"automatic_reruns",&retries) || retries ||
           !number_member(&plan,authority,"pid",&pid) || pid!=entry_live.original.dwProcessId ||
           !wide_string(&plan,member(&plan,authority,"created"),stamp,_countof(stamp)) ||
           !root_decimal(stamp,&born) || born!=entry_live.born)return fail("LIVE_PLAN_ENTRY_BIRTH",0);
    }
    if(!ascii(&plan,member(&plan,member(&plan,0,"manifest"),"sha256"),C.manifest_sha,sizeof(C.manifest_sha)) ||
       !valid_digest(C.manifest_sha))return fail("LIVE_PLAN_MANIFEST_BINDING",0);
    final=member(&plan,0,"final_document_bindings");
    if(final<0 || plan.tokens[final].type!=JT_ARRAY ||
       !ascii(&plan,member(&plan,final+1,"sha256"),joint_digest,sizeof(joint_digest)) || !valid_digest(joint_digest))
        return fail("LIVE_PLAN_JOINT_BINDING",0);
    commit_pin=issuer_bound_reference(message,member(message,0,"commit"),L"issuer_commit.json",
                                      LIVE_COMMIT_CAP,body,sizeof(body));
    if(!commit_pin || !parse(&commit,body,(size_t)commit_pin->identity.bytes,C.pt) ||
       !jeq(&commit,member(&commit,0,"schema"),"g2-live-issuer-commit/1") ||
       !jeq(&commit,member(&commit,0,"state"),"COMMITTED") || !issuer_document_instance(&commit) ||
       !ascii(&commit,member(&commit,0,"plan_sha256"),plan_digest,sizeof(plan_digest)) ||
       strcmp(plan_digest,plan_pin->sha) || !same_file_end(plan_pin->handle,&plan_pin->identity) ||
       !issuer_sources_end())return fail("LIVE_COMMIT_OR_SOURCE_BINDING",0);
    if((LONG)CALL(O_RNG,0,0,BCryptGenRandom(NULL,post_commit_nonce,sizeof(post_commit_nonce),BCRYPT_USE_SYSTEM_PREFERRED_RNG))!=0)
        return fail("LIVE_POST_COMMIT_CHALLENGE",C.last_error);
    if(now()>=issuer_commit_until)
        return fail("LIVE_COMMIT_VALIDATION_LATE",WAIT_TIMEOUT);
    hex(post_commit_nonce,sizeof(post_commit_nonce),post_commit_hex);
    committed=TRUE;
    if (!issuer_emit_metered_commit_witness(commit_pin->sha, post_commit_hex))
        return FALSE;
    printf("{\"event\":\"COMMIT_OBSERVED\",\"commit_sha256\":\"%s\",\"challenge\":\"%s\",\"entry_resumes\":0}\n",
           commit_pin->sha,post_commit_hex);
    return fflush(stdout)==0;
}

static BOOL issuer_observe_start(Json *message)
{
    char body[LIVE_APPROVAL_CAP + 1],commit_sha[65],challenge[65];
    wchar_t stamp[32];uint64_t pid=0,born=0;
    Json receipt;
    if(!committed || !jeq(message,member(message,0,"op"),"START"))return FALSE;
    approval_pin=issuer_bound_reference(message,member(message,0,"approval"),L"independent_start_approval.json",
                                        LIVE_APPROVAL_CAP,body,sizeof(body));
    if(!approval_pin || !memcmp(approval_pin->identity.id,commit_pin->identity.id,24) ||
       !parse(&receipt,body,(size_t)approval_pin->identity.bytes,C.pt) ||
       !jeq(&receipt,member(&receipt,0,"schema"),"g2-live-issuer-independent-start/1") ||
       !jeq(&receipt,member(&receipt,0,"decision"),"APPROVE") || !issuer_document_instance(&receipt) ||
       !ascii(&receipt,member(&receipt,0,"commit_sha256"),commit_sha,sizeof(commit_sha)) ||
       strcmp(commit_sha,commit_pin->sha) ||
       !ascii(&receipt,member(&receipt,0,"post_commit_challenge"),challenge,sizeof(challenge)) ||
       strcmp(challenge,post_commit_hex) ||
       !number_member(&receipt,0,"observer_pid",&pid) || pid!=observer_pid ||
       !wide_string(&receipt,member(&receipt,0,"observer_created"),stamp,_countof(stamp)) ||
       !root_decimal(stamp,&born) || born!=observer_created ||
       !issuer_same_instance(observer_original,observer_pid,observer_created,FALSE) ||
       !same_file_end(commit_pin->handle,&commit_pin->identity) ||
       !same_file_end(approval_pin->handle,&approval_pin->identity))
        return fail("LIVE_DISTINCT_POST_COMMIT_APPROVAL",0);
    approved=TRUE;
    return TRUE;
}

#include "../issuer_post_commit_admission.inc"

static BOOL issuer_live_message(char *body,DWORD room,DWORD *length)
{
    G2LiveStream *stream=&live_streams[0];
    for(unsigned poll=0;poll<LIVE_NAMED_POLL_LIMIT;++poll) {
        DWORD available=0,width=0,got=0;
        if(!g2_live_stream_step(&live_streams[1]) ||
           !CALL(G2_LIVE_PIPE_PEEK,8,0,PeekNamedPipe(stream->reader,NULL,0,NULL,&available,&width)))return FALSE;
        if(available) {
            if(!width || width>=room || stream->bytes>stream->cap || width>stream->cap-stream->bytes)
                return fail("LIVE_ENTRY_MESSAGE_BOUND",0);
            if(!CALL_IO_H(O_READ,width,0,stream->reader,ReadFile(stream->reader,body,width,&got,NULL),got) ||
               got!=width || !write_bytes(stream->raw,(BYTE *)body,got))return FALSE;
            stream->requests+=width;++stream->reads;stream->bytes+=got;
            sha_update(&stream->digest,body,got);body[got]=0;*length=got;
            return TRUE;
        }
        if(!CALL(O_SLEEP,0,0,(Sleep(10),1)))return FALSE;
    }
    return fail("LIVE_ENTRY_MESSAGE_DEADLINE",WAIT_TIMEOUT);
}

static BOOL issuer_bind_supervisor(G2BirthNotice *notice)
{
    BYTE raw[G2_BIRTH_NOTICE_BYTES];DWORD read=0;Identity before={0},after={0};
    LARGE_INTEGER zero={0};
    for(unsigned poll=0;poll<LIVE_NAMED_POLL_LIMIT;++poll) {
        if(!file_identity(root_live.raw_reader,root_raw_path,&before,FALSE))return FALSE;
        if(before.bytes==sizeof(raw))break;
        if(before.bytes!=0 || !g2_live_stream_step(&live_streams[1]) ||
           !CALL(O_SLEEP,0,0,(Sleep(10),1)))return fail("LIVE_S_BIRTH_PREFIX_LENGTH",0);
    }
    if(before.bytes!=sizeof(raw) || memcmp(before.id,root_live.raw.id,24) ||
       !CALL((Op)(O_LAST+153),0,0,SetFilePointerEx(root_live.raw_reader,zero,NULL,FILE_BEGIN)) ||
       !CALL_IO(O_READ,sizeof(raw),0,ReadFile(root_live.raw_reader,raw,sizeof(raw),&read,NULL),read) ||
       read!=sizeof(raw) || !g2_notice_decode(raw,read,notice) ||
       notice->root_pid!=root_live.root_pid || notice->root_created!=root_live.root_created ||
       strcmp(notice->manifest_sha,C.manifest_sha) || memcmp(notice->raw_file_id,before.id,24) ||
       !file_identity(root_live.raw_reader,root_raw_path,&after,FALSE) || memcmp(before.id,after.id,24) ||
       after.bytes!=before.bytes ||
       !CALL(O_DUPLICATE_HANDLE,0,0,DuplicateHandle(root_live.root,(HANDLE)(UINT_PTR)notice->root_local_child_handle,
          (HANDLE)(LONG_PTR)-1,&supervisor_original,PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE,FALSE,0)))
        return fail("LIVE_S_ORIGINAL_FROM_ROOT",C.last_error);
    hold(supervisor_original,"issuer_original_S_query_from_ROOT");
    return exact_handle_access(supervisor_original,PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE) &&
        issuer_offered_live(supervisor_original,notice->child_pid,notice->child_created,roles[2].path) &&
        same_file_end(prep.role[2].handle,&prep.role[2].identity) && issuer_sources_end();
}

static BOOL issuer_release_bound_supervisor(const G2BirthNotice *notice)
{
    char receipt[G2_ISSUER_FRAME_CAP],receipt_sha[65],root_id[49];
    BYTE ack[G2_ROOT_RELEASE_ACK_BYTES];G2RootReleaseBinding binding={0};
    int length;
    identity_text(prep.role[1].identity.id,root_id);
    length=snprintf(receipt,sizeof(receipt),
        "{\"schema\":\"g2-independent-root-custody/1\",\"scope\":\"%s\","
        "\"independent_issuer_and_root_custody_confirmed\":true,"
        "\"original_provider_guards_held_through_S_binding\":true,\"original_process_handles_observed\":true,"
        "\"root_pid\":%lu,\"root_created\":\"%llu\",\"supervisor_pid\":%lu,\"supervisor_created\":\"%llu\","
        "\"observer_pid\":%lu,\"observer_created\":\"%llu\",\"root_file_id\":\"%s\","
        "\"root_sha256\":\"%s\",\"manifest_sha256\":\"%s\",\"joint_proof_sha256\":\"%s\"}",
        SCENARIO,root_live.root_pid,(unsigned long long)root_live.root_created,notice->child_pid,
        (unsigned long long)notice->child_created,C.self.pid,(unsigned long long)C.self.created,
        root_id,prep.role[1].sha,C.manifest_sha,joint_digest);
    if(length<=0 || (size_t)length>=sizeof(receipt) || !committed || !approved ||
       !issuer_same_instance(root_live.root,notice->root_pid,notice->root_created,FALSE) ||
       !issuer_same_instance(supervisor_original,notice->child_pid,notice->child_created,FALSE))return FALSE;
    hash_memory(receipt,(size_t)length,receipt_sha);
    binding.issuer=(G2AckProcessRef){C.self.pid,C.self.created};
    binding.root=(G2AckProcessRef){notice->root_pid,notice->root_created};
    binding.supervisor=(G2AckProcessRef){notice->child_pid,notice->child_created};
    strcpy_s(binding.manifest_sha,sizeof(binding.manifest_sha),C.manifest_sha);
    strcpy_s(binding.receipt_sha,sizeof(binding.receipt_sha),receipt_sha);
    return g2_ack_encode(&binding,ack) &&
        g2_issuer_carrier_send_once(&prep.carriers[0],(BYTE *)receipt,(DWORD)length) &&
        g2_issuer_carrier_send_once(&prep.carriers[1],ack,sizeof(ack));
}

static BOOL issuer_trace_export_allowed(BOOL handles_closed, BOOL trace_authorized,
                                        HANDLE directory_original, PSECURITY_DESCRIPTOR private_descriptor)
{
    return handles_closed && trace_authorized && directory_original && private_descriptor;
}

int wmain(int argc,wchar_t **argv)
{
    char self_sha[65]={0},contract_sha[65]={0},control[LIVE_CONTROL_CAP],message[G2_ENTRY_ROOT_OFFER_MAX];
    wchar_t path[PATH_CAP],created[32];
    uint64_t value=0,pid=0,born=0,witness_authority_value=0;size_t prefix=wcslen(LIVE_INPUT_DIR_PREFIX);
    DWORD width=0,ordinary=0;BOOL in_job=TRUE,closed=FALSE,ok=FALSE,issued=FALSE;
    BOOL trace_authorized=FALSE;
    Json view;G2BirthNotice notice={0};
    if(argc==2 && !wcscmp(argv[1],L"--layout-only")) {
        printf("{\"schema\":\"g2-v574-live-layout/1\",\"context_bytes\":%zu,\"trace_row_bytes\":%zu,"
          "\"trace_capacity\":%u,\"live_entry_bytes\":%zu,\"live_stream_bytes\":%zu,"
          "\"prep_bytes\":%zu,\"entry_preparation_bytes\":%zu,\"offer_bytes\":%zu,"
          "\"base_named_storage\":%zu,\"named_storage_floor\":%zu,\"stack_reservation\":1048576,\"formal_starts\":0}\n",
          sizeof(C),sizeof(Trace),TRACE_CAP,sizeof(entry_live),sizeof(live_streams),sizeof(prep),
          sizeof(entry_preparation),sizeof(root_live),(size_t)NATIVE_STORAGE_BYTES,(size_t)NATIVE_STORAGE_BYTES+sizeof(prep)+sizeof(entry_preparation)+
          sizeof(entry_live)+sizeof(root_live)+sizeof(live_streams)+sizeof(input_directory)+
          sizeof(root_raw_path)+sizeof(post_commit_nonce)+sizeof(post_commit_hex)+sizeof(joint_digest)+sizeof(commit_witness));
        return fflush(stdout)==0?0:2;
    }
    if(argc!=9 || wcscmp(argv[1],L"--control-protected-source-issuer") || wcslen(argv[2])!=64 || wcslen(argv[7])!=64 ||
       !root_decimal(argv[3],&pid) || !pid || pid>MAXDWORD || !root_decimal(argv[4],&born) ||
       !root_decimal(argv[5],&value) || !value || !safe_path(argv[6]) ||
       !root_decimal(argv[8],&witness_authority_value) ||
       !witness_authority_value || witness_authority_value==value ||
       wcsncmp(argv[6],LIVE_INPUT_DIR_PREFIX,prefix) || wcslen(argv[6])<=prefix || wcslen(argv[6])>prefix+6)return 2;
    for(size_t i=prefix;argv[6][i];++i)if(argv[6][i]<L'0'||argv[6][i]>L'9')return 2;
    for(size_t i=0;i<64;++i){if(argv[2][i]>127 || argv[7][i]>127)return 2;
        self_sha[i]=(char)argv[2][i];contract_sha[i]=(char)argv[7][i];}
    if(!valid_digest(self_sha) || !valid_digest(contract_sha) || wcscpy_s(input_directory,PATH_CAP,argv[6]) ||
       !g2_chain_open_meter(33554432ULL,128))return 2;
    issuer_epoch=C.deadline-30.0;
    C.start_qpc=C.last_qpc;
    C.work_cap=3000;C.tail_cap=1000;C.native_work_cap=18000;C.native_tail_cap=6000;C.clock_cap=12500;
    C.write_cap=1048576;C.tail_read_cap=C.read_cap;
    observer_pid=(DWORD)pid;observer_created=born;
    observer_original=hold((HANDLE)(UINT_PTR)value,"issuer_inherited_observer_query_wait");
    witness_authority_original=hold((HANDLE)(UINT_PTR)witness_authority_value,
                                    "issuer_witness_authority_original_query_wait");
    commit_witness.authority=witness_authority_original;
    width=(DWORD)CALL(O_SELF_IMAGE,sizeof(C.self_path),0,GetModuleFileNameW(NULL,C.self_path,PATH_CAP));
    if(!width || width>=PATH_CAP || _wcsicmp(C.self_path,G2_ISSUER_PROTECTED_IMAGE) ||
       !prepare_authority() || !CALL(O_JOB_MEMBER,sizeof(in_job),0,
           IsProcessInJob((HANDLE)(LONG_PTR)-1,NULL,&in_job)) || in_job ||
       !issuer_private_object((HANDLE)(LONG_PTR)-1,FALSE,&ordinary) || !issuer_parent_observer())goto finish;
    {
        Identity directory_id;HANDLE directory;
        directory=open_file(input_directory,FILE_LIST_DIRECTORY|FILE_READ_ATTRIBUTES|READ_CONTROL,
                            FILE_SHARE_READ|FILE_SHARE_WRITE,OPEN_EXISTING,TRUE,FALSE,NULL);
        if(!directory || !file_identity(directory,input_directory,&directory_id,TRUE) ||
           !acl_read_only(directory,TRUE,NULL))goto finish;
        control_directory_guard=directory;
    }
    if(!issuer_runtime_contract(contract_sha) ||
       !issuer_record_sources(self_sha) ||
       !CALL(O_SDDL,0,0,ConvertStringSecurityDescriptorToSecurityDescriptorW(
           G2_ISSUER_PRIVATE_PIPES,1,&C.create_sd,NULL)))goto finish;
    trace_authorized=TRUE;
    if(!issuer_prepare_carriers())goto finish;
    prep.protected_image=prep.no_job=prep.private_process=prep.both_ready=TRUE;
    if(!issuer_sources_end())goto finish;prep.terminal_sources=TRUE;
    if(!issuer_prepare_entry_launch())goto finish;
    for(unsigned i=0;i<2;++i) {
        HANDLE raw;
        if(!join(path,input_directory,i?L"issuer.entry.stderr.raw":L"issuer.entry.stdout.raw"))goto finish;
        raw=open_file(path,GENERIC_READ|GENERIC_WRITE|READ_CONTROL,FILE_SHARE_READ,CREATE_NEW,FALSE,FALSE,C.create_sd);
        if(!raw || !file_identity(raw,path,&live_raw_initial[i],FALSE))goto finish;
        g2_live_stream_init(&live_streams[i],i?entry_preparation.stderr_reader:entry_preparation.status_reader,
                           raw,i?8192:G2_ISSUER_STATUS_REQUEST_CEILING);
    }
    if(!g2_live_create(&entry_live,roles[0].path,entry_preparation.command,input_directory,
         entry_preparation.allow,_countof(entry_preparation.allow),C.create_sd) ||
       !g2_live_close_launch_copies(&entry_live,entry_preparation.allow,_countof(entry_preparation.allow)))goto finish;
    printf("{\"event\":\"ENTRY_BORN_SUSPENDED\",\"pid\":%lu,\"created\":\"%llu\",\"original_handle\":\"%llu\","
        "\"issuer_pid\":%lu,\"issuer_created\":\"%llu\",\"loaded_initial\":%lu,\"loaded_final\":%lu,"
        "\"source_guards_live\":true,\"issuer_same_backing\":true,\"scope\":\"QUALIFICATION_PENDING\"}\n",
        entry_live.original.dwProcessId,(unsigned long long)entry_live.born,
        (unsigned long long)(UINT_PTR)entry_live.original.hProcess,C.self.pid,(unsigned long long)C.self.created,
        prep.loaded_initial,prep.loaded_final);
    if(fflush(stdout) || !issuer_control_message(&view,control,0,0,0.0) ||
       !jeq(&view,member(&view,0,"op"),"ACK_ORIGINAL") ||
       !number_member(&view,0,"pid",&pid) || pid>MAXDWORD ||
       !wide_string(&view,member(&view,0,"created"),created,_countof(created)) || !root_decimal(created,&born) ||
       !g2_live_observer_ack(&entry_live,(DWORD)pid,born) || !issuer_emit_original_ack() ||
       !issuer_receive_bounded_commit(&view,control) ||
       !issuer_receive_post_commit_approval(&view,control) ||
       !g2_issuer_send_entry_plan(&entry_preparation.plan,plan_pin) ||
       !g2_live_resume(&entry_live,&entry_preparation.plan,committed,approved))goto finish;
    if(!issuer_live_message(message,sizeof(message),&width) || !parse(&view,message,width,C.pt) ||
       !jeq(&view,member(&view,0,"state"),"NATIVE_ENTRY_AWAITING_PROTECTED_PLAN") ||
       !number_member(&view,0,"pid",&pid) || pid!=entry_live.original.dwProcessId ||
       !wide_string(&view,member(&view,0,"created"),created,_countof(created)) ||
       !root_decimal(created,&born) || born!=entry_live.born)goto finish;
    if(!issuer_live_message(message,sizeof(message),&width) ||
       swprintf_s(root_raw_path,PATH_CAP,L"%s_ROOT\\ENTRY_ROOT_STDOUT.raw",input_directory)<=0 ||
       !issuer_adopt_entry_offer(entry_live.original.hProcess,entry_live.original.dwProcessId,entry_live.born,
           roles[0].path,roles[1].path,root_raw_path,C.manifest_sha,message,width,&root_live) ||
       !issuer_bind_supervisor(&notice) || !issuer_release_bound_supervisor(&notice))goto finish;
    stdout_prefix_known=TRUE;
    for(unsigned poll=0;poll<issuer_work_polls && now()<issuer_work_deadline;++poll) {
        uint64_t before=live_streams[0].bytes+live_streams[1].bytes;
        if(!g2_live_stream_step(&live_streams[0]) || !g2_live_stream_step(&live_streams[1]) ||
           !g2_live_wait_step(&entry_live))goto finish;
        if(entry_live.terminal && live_streams[0].eof && live_streams[1].eof)break;
        if(before==live_streams[0].bytes+live_streams[1].bytes && !entry_live.terminal &&
           g2_wait_original_until(entry_live.original.hProcess,issuer_work_deadline,1000)==WAIT_FAILED)goto finish;
    }
    C.tail=TRUE;C.deadline=issuer_end_deadline;
    root_terminal=issuer_same_instance(root_live.root,notice.root_pid,notice.root_created,TRUE);
    supervisor_terminal=issuer_same_instance(supervisor_original,notice.child_pid,notice.child_created,TRUE);
    source_final=issuer_sources_end() && same_file_end(issuer_contract_pin->handle,&issuer_contract_pin->identity);
    if(!entry_live.terminal || entry_live.exit_code || !root_terminal || !supervisor_terminal || !source_final)goto finish;
    if(!live_streams[0].eof || !live_streams[1].eof) {
        /* A normal work->tail boundary, distinct from a recorded first failure. */
        normal_tail_pending=!C.issue[0] && !C.uncertain;
        goto finish;
    }
    if(!issuer_raw_end() ||
       !g2_live_release(&entry_live,live_streams[0].eof,live_streams[1].eof,root_terminal&&supervisor_terminal))goto finish;
    ok=TRUE;
finish:
    C.tail=TRUE;if(issuer_end_deadline>0)C.deadline=issuer_end_deadline;
    if(entry_live.resumes && (!entry_live.terminal || !live_streams[0].eof || !live_streams[1].eof) && issuer_end_deadline>0) {
        for(unsigned poll=0;poll<issuer_tail_polls && now()<issuer_end_deadline;++poll) {
            if(!g2_live_stream_step(&live_streams[0]) || !g2_live_stream_step(&live_streams[1]) ||
               !g2_live_wait_step(&entry_live))break;
            if(entry_live.terminal && live_streams[0].eof && live_streams[1].eof)break;
            {
                DWORD waited=g2_wait_original_until(entry_live.original.hProcess,issuer_end_deadline,100);
                if(waited!=WAIT_OBJECT_0 && waited!=WAIT_TIMEOUT)break;
            }
        }
    }
    /* Refresh only authenticated original grants. Missing grants keep the
       existing UNKNOWN gate; tail recovery never turns the first failure into success. */
    if(entry_live.resumes && entry_live.terminal && live_streams[0].eof && live_streams[1].eof) {
        if(root_live.root && notice.root_pid && notice.root_created)
            root_terminal=issuer_same_instance(root_live.root,notice.root_pid,notice.root_created,TRUE);
        if(supervisor_original && notice.child_pid && notice.child_created)
            supervisor_terminal=issuer_same_instance(supervisor_original,notice.child_pid,notice.child_created,TRUE);
        if(root_terminal && supervisor_terminal && !raw_finalize_issued)issuer_raw_end();
        if(normal_tail_pending && !C.issue[0] && !C.uncertain && !entry_live.exit_code &&
           root_terminal && supervisor_terminal && raw_finalized && issuer_sources_end() &&
           same_file_end(issuer_contract_pin->handle,&issuer_contract_pin->identity) &&
           g2_live_release(&entry_live,TRUE,TRUE,TRUE))ok=TRUE;
        /* Every recorded first failure keeps ok=false and its original issue. */
    }
    if(entry_live.create_returned && !entry_live.terminal && !entry_live.resumes && !entry_live.stops &&
       !entry_live.uncertain)g2_live_dispose_suspended(&entry_live,92,3000);
    if((entry_live.create_issued && !entry_live.create_returned) ||
       (entry_live.create_returned && !entry_live.terminal) || entry_live.uncertain || C.uncertain ||
       (entry_live.resumes && (!entry_live.terminal || !root_terminal || !supervisor_terminal ||
                              !live_streams[0].eof || !live_streams[1].eof))) {
        printf("{\"state\":\"UNKNOWN_RETAINED_NO_RETRY\",\"issue\":\"%s\",\"entry_creates\":%u,"
               "\"entry_resumes\":%u,\"formal_P_starts\":\"UNKNOWN_FROM_DOWNSTREAM_RECEIPTS\"}\n",
               C.issue,entry_live.creates,entry_live.resumes);fflush(stdout);
        /* Emergency custody tariff: one unbounded retained wait, no restart. */
        Sleep(INFINITE);return 3;
    }
    if(entry_live.attributes_ready) {
        issued=CALL(O_ATTRIBUTE_DELETE,0,0,(DeleteProcThreadAttributeList(entry_live.startup.lpAttributeList),1))!=0;
        if(issued)entry_live.attributes_ready=FALSE;
    }
    closed=issuer_close_before_trace();
    /* The directory guard remains live without FILE_SHARE_DELETE across this
       last CREATE_NEW, preventing directory replacement during the export. */
    if(issuer_trace_export_allowed(closed,trace_authorized,control_directory_guard,C.create_sd)) {
        HANDLE trace;
        trace_export_prefix=C.trace_count;
        hash_memory(C.trace,trace_export_prefix*sizeof(Trace),trace_export_sha);
        if(join(path,input_directory,L"issuer.trace.prefix.bin")) {
            trace=open_file(path,GENERIC_WRITE,FILE_SHARE_READ,CREATE_NEW,FALSE,FALSE,C.create_sd);
            Identity trace_id;
            if(trace && write_bytes(trace,(BYTE *)C.trace,(DWORD)(trace_export_prefix*sizeof(Trace))) &&
               CALL(O_FLUSH,0,0,FlushFileBuffers(trace)) && file_identity(trace,path,&trace_id,FALSE) &&
               trace_id.links==1 && trace_id.bytes==(LONGLONG)(trace_export_prefix*sizeof(Trace)) &&
               close_held(trace)) {
                identity_text(trace_id.id,trace_export_id);trace_exported=TRUE;
            }
        }
    }
    closed=closed && release_all();
    trace_export_suffix=C.trace_count>=trace_export_prefix?C.trace_count-trace_export_prefix:0;
    if(!closed || C.uncertain || (trace_authorized && !trace_exported)) {
        printf("{\"state\":\"UNKNOWN_RETAINED_NO_RETRY\",\"issue\":\"%s\",\"stage\":\"FINAL_EXPORT_OR_CLOSE\"}\n",C.issue);
        fflush(stdout);Sleep(INFINITE);return 3;
    }
    printf("{\"state\":\"%s\",\"issue\":\"%s\",\"entry_creates\":%u,\"entry_resumes\":%u,"
       "\"entry_terminal\":%s,\"entry_exit\":%lu,\"root_terminal\":%s,\"S_terminal\":%s,"
       "\"stdout_eof\":%s,\"stderr_eof\":%s,\"stdout_bytes\":%llu,\"stderr_bytes\":%llu,"
       "\"stdout_sha256\":\"%s\",\"stderr_sha256\":\"%s\",\"stdout_file_id\":\"%s\",\"stderr_file_id\":\"%s\","
       "\"committed\":%s,\"post_commit_start_approved\":%s,\"sources_final\":%s,\"closed\":%s,"
       "\"commit_witness_write_issued\":%s,\"commit_witness_write_returned\":%s,\"commit_witness_written\":%lu,"
       "\"work_calls\":%llu,\"tail_calls\":%llu,\"source_requests\":%llu,\"write_requests\":%llu,"
       "\"new_live_storage_bytes\":%llu,\"trace_prefix_rows\":%zu,\"trace_exported\":%s,"
       "\"trace_file_id\":\"%s\",\"trace_sha256\":\"%s\",\"trace_export_actual_suffix_calls\":%zu,\"final_c_stdio_calls\":2,"
       "\"formal_acceptance\":\"SEPARATE_OFFLINE_VERIFICATION\"}\n",
       ok&&closed?"LIVE_CONTROLLER_TERMINAL":"REFUSED_OR_UNQUALIFIED",C.issue,entry_live.creates,entry_live.resumes,
       entry_live.terminal?"true":"false",entry_live.exit_code,root_terminal?"true":"false",supervisor_terminal?"true":"false",
       live_streams[0].eof?"true":"false",live_streams[1].eof?"true":"false",
       (unsigned long long)live_streams[0].bytes,(unsigned long long)live_streams[1].bytes,
       live_streams[0].sha256,live_streams[1].sha256,live_raw_ids[0],live_raw_ids[1],
       committed?"true":"false",approved?"true":"false",source_final?"true":"false",closed?"true":"false",
       commit_witness.write_issued?"true":"false",commit_witness.write_returned?"true":"false",commit_witness.written,
       (unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,(unsigned long long)C.source_read_requests,
       (unsigned long long)C.write_requests,(unsigned long long)(sizeof(entry_live)+sizeof(root_live)+sizeof(live_streams)+sizeof(commit_witness)),
       trace_export_prefix,trace_exported?"true":"false",trace_export_id,trace_export_sha,trace_export_suffix);
    return fflush(stdout)==0 && ok && closed && trace_exported && C.live==0 && !C.uncertain?0:2;
}
