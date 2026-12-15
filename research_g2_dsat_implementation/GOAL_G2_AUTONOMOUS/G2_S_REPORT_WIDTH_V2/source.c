/* Standard Win32 port of the already specified G2 independent supervisor.
 * Existing P and all R/O/I logic are separate, immutable inputs.
 * No credentials, network, arbitrary target termination or retry interface.
 */
#define WIN32_LEAN_AND_MEAN
#define UNICODE
#define _UNICODE
#define _WIN32_WINNT 0x0A00
#define PSAPI_VERSION 2
#include <windows.h>
#include <sddl.h>
#include <aclapi.h>
#include <psapi.h>
#include <bcrypt.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <wchar.h>
#include <stdarg.h>
#include <stddef.h>

#define PATH_CAP 512
#define DOC_CAP 65536
#define TOKEN_CAP 4096
#define REPORT_CAP 262144
#define TRACE_CAP 1536
#define PIN_CAP 96
#define HANDLE_CAP 160
#define HASH_CHUNK 131072
#define SOURCE_CAP 33554432ULL
#define PAYLOAD_CAP 2097152ULL
#define PYTHON_PATH L"D:\\G2-CC02-FormalHostCode-V1\\G2_PY312_ZIP_V1\\python.exe"
#define PROGRAM_PATH L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_job_zip_v1.py"
#define CODE_PATH L"D:\\G2-CC02-FormalHostCode-V1"
#define PROJECT_PATH L"D:\\毕业设计\\auth-lifecycle"
#define RESEARCH_PATH L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS"
#define OUTPUT_PATH L"D:\\毕业设计\\research_g2_dsat_implementation\\g2_supervised_native_qualification_runs\\job_semantics_001"
#define CACHE_PATH L"D:\\G2-CC02-FormalHostCode-V1\\R62_FROZEN_EMPTY_CACHE_V1"
#define OWNER_SID L"S-1-5-21-3999791725-3004789629-844009965-1001"
#define PRIVATE_SD L"O:BAG:BAD:P(A;;FA;;;SY)(A;;FA;;;BA)(A;;RC;;;OW)(A;;FR;;;" OWNER_SID L")"
#define SCENARIO "R58-NQ-ONE-BARRIER-ANCESTOR-TERMINATE"

typedef enum {
 O_OPEN=1,O_ID,O_STANDARD,O_ATTRIBUTES,O_PATH,O_READ,O_WRITE,O_FLUSH,O_CLOSE,
 O_SECURITY,O_SD_OWNER,O_SD_CONTROL,O_ACCESS,O_TOKEN_OPEN,O_TOKEN_INFO,
 O_TOKEN_LINK,O_TOKEN_DUP,O_TOKEN_RESTRICT,O_SDDL,O_SD_DACL,O_TOKEN_DEFAULT,
 O_FREE,O_LOOKUP,O_PRIVILEGE,O_JOB_CREATE,O_JOB_SET,O_JOB_QUERY,O_JOB_STOP,
 O_PIPE,O_INHERIT,O_HANDLE_INFO,O_LOCK,O_UNLOCK,O_ATTRIBUTE_SIZE,O_ATTRIBUTE_INIT,
 O_ATTRIBUTE_UPDATE,O_ATTRIBUTE_DELETE,O_CREATE,O_PID,O_TIMES,O_IMAGE,O_JOB_MEMBER,
 O_RESUME,O_WAIT,O_EXIT,O_MEMORY,O_MODULES,O_MODULE_NAME,O_MKDIR,O_RNG,O_REVERT,
 O_IMPERSONATE,O_PEER_OPEN_PROCESS,O_PEER_OPEN_THREAD,O_FORMAT,O_SLEEP,O_SELF_IMAGE,O_TID,O_TOKEN_INTEGRITY,O_LAST
} Op;
static const char *const op_names[]={"UNKNOWN","CreateFileW","FileIdInfo","FileStandardInfo",
 "FileAttributeTagInfo","GetFinalPathNameByHandleW","ReadFile","WriteFile","FlushFileBuffers","CloseHandle",
 "GetKernelObjectSecurity","GetSecurityDescriptorOwner","GetSecurityDescriptorControl","AccessCheck",
 "OpenProcessToken","GetTokenInformation","GetTokenInformation_LinkedToken","DuplicateTokenEx",
 "CreateRestrictedToken","ConvertStringSecurityDescriptorToSecurityDescriptorW","GetSecurityDescriptorDacl",
 "SetTokenInformation_DefaultDacl","LocalFree","LookupPrivilegeValueW","AdjustTokenPrivileges",
 "CreateJobObjectW","SetInformationJobObject","QueryInformationJobObject","TerminateJobObject",
 "CreatePipe","SetHandleInformation","GetHandleInformation","LockFileEx","UnlockFileEx",
 "InitializeProcThreadAttributeList_Size","InitializeProcThreadAttributeList","UpdateProcThreadAttribute",
 "DeleteProcThreadAttributeList","CreateProcessAsUserW","GetProcessId","GetProcessTimes",
 "QueryFullProcessImageNameW","IsProcessInJob","ResumeThread","WaitForSingleObject","GetExitCodeProcess",
 "K32GetProcessMemoryInfo","K32EnumProcessModulesEx","K32GetModuleFileNameExW","CreateDirectoryW",
 "BCryptGenRandom","RevertToSelf","SetThreadToken","OpenProcess_PeerProbe","OpenThread_PeerProbe","FormatMessageW","Sleep","GetModuleFileNameW","GetThreadId","SetTokenInformation_OWN_COPY_MEDIUM"};
typedef struct {uint16_t op;uint8_t tail,stage;DWORD error,read,write,transferred;uint64_t returned,before,after,object;} Trace;
typedef struct {HANDLE value;uint8_t closed,issued;const char *kind;} Held;
typedef struct {uint32_t h[8];uint64_t bytes;BYTE block[64];size_t used;} Sha;
typedef struct {int type,start,end,next;} Tok;
enum {JT_OBJECT=1,JT_ARRAY,JT_STRING,JT_NUMBER,JT_TRUE,JT_FALSE,JT_NULL};
typedef struct {const char *s;size_t length,pos;Tok *tokens;int count;const char *error;} Json;
typedef struct {BYTE id[24];LONGLONG bytes;DWORD links,attributes;} Identity;
typedef struct {HANDLE handle;Identity identity;wchar_t path[PATH_CAP];char sha[65];} Pin;
typedef struct {HANDLE guard,writer;Identity initial,final_id;OVERLAPPED lock;DWORD cap;BOOL locked,finalized,eof;char sha[65];wchar_t path[PATH_CAP];DWORD ordinary_mask;} Sink;
typedef struct {DWORD pid;uint64_t created,exited;DWORD exit;BOOL terminal;wchar_t image[PATH_CAP];} ProcessIdentity;
typedef struct {
 Trace trace[TRACE_CAP];size_t trace_count;Held held[HANDLE_CAP];size_t held_count,live,peak;
 Trace *active;uint64_t last_return;DWORD last_error;
 uint64_t native_work,native_tail,native_work_cap,native_tail_cap,status_calls,freq_calls,last_qpc,start_qpc;DWORD clock_cap,handle_cap,last_token_type,last_token_elevation;
 uint64_t work_calls,tail_calls,read_requests,work_read,tail_read,write_requests,returned_writes,raw_reservation,clocks;
 uint64_t source_read_requests,source_work_read,source_tail_read;
 DWORD work_cap,tail_cap;uint64_t read_cap,work_read_cap,tail_read_cap,write_cap;BOOL tail,uncertain,formal,create_issued,resumed,stop_issued;
 LARGE_INTEGER frequency;double deadline,epoch;char issue[160];DWORD issue_error;
 HANDLE lua,ordinary,peer,guardian,process,thread,stdin_read,stdin_write;DWORD linked_type,linked_level,comparison_type,comparison_level,comparison_integrity;
 PSECURITY_DESCRIPTOR create_sd;PROCESS_INFORMATION pi;ProcessIdentity child,self;DWORD self_type,self_elevation,self_integrity,child_type,child_elevation;BOOL self_role_verified;
 BYTE guard_submitted[144],guard_observed[144],guard_account[48];BOOL guard_verified;SIZE_T self_peak_working,self_peak_commit;
 DWORD integrity_rid,ordinary_elevation,guardian_total,guardian_active;
 SIZE_T peak_working,peak_commit,ws_min,ws_max,commit_process,commit_tree;
 DWORD stdout_cap,stderr_cap;Sink sinks[2];
 Pin pins[PIN_CAP],artifacts[8],images[96];size_t pin_count,image_count;HANDLE anchors[24];size_t anchor_count;
 char proof_limits[8192];size_t proof_limits_length;DWORD peer_integrity_rid;
 BOOL attributes_initialized;
 BYTE hash_buffer[HASH_CHUNK],security_buffer[4096],token_buffer[8192];
 char manifest[DOC_CAP],document[DOC_CAP],policy[DOC_CAP],report[REPORT_CAP];
 Tok mt[TOKEN_CAP],dt[TOKEN_CAP],pt[TOKEN_CAP];Json mj,dj,pj;
 wchar_t root[PATH_CAP],self_path[PATH_CAP],manifest_path[PATH_CAP];
 char self_sha[65],manifest_sha[65],policy_sha[65],approval_sha[65],nonce[65];
 size_t report_used;BOOL report_overflow;DWORD peer_process_error,peer_thread_error;
 BYTE process_label[256],thread_label[256];DWORD process_label_bytes,thread_label_bytes,original_thread_id;
 DWORD peer_process_errors[4],peer_thread_errors[3];
 BOOL original_released,root_ready,manifest_authenticated,complete_local;
} Context;
static Context C;
static __declspec(align(16)) BYTE attribute_storage[4096];
#define NATIVE_STORAGE_BYTES (sizeof(C)+sizeof(attribute_storage))
static const wchar_t *const artifact_names[]={L"SOURCE_AND_PLATFORM_LOCK.json",L"NATIVE_CALL_WITNESS.jsonl",
 L"PROCESS_AND_JOB_IDENTITIES.json",L"OWNERSHIP_LEDGER.json",L"EXIT_AND_CLEANUP.json",L"PROBE_RECEIPT.json",L"stdout.raw",L"stderr.raw"};

#include <float.h>
static char audit_buffer[1048576];
static void hex(const BYTE *p,size_t n,char *out){static const char x[]="0123456789abcdef";size_t i;for(i=0;i<n;i++){out[2*i]=x[p[i]>>4];out[2*i+1]=x[p[i]&15];}out[2*n]=0;}
static void identity_text(const BYTE id[24],char out[49]){uint64_t volume;memcpy(&volume,id,8);sprintf_s(out,49,"%016llx",(unsigned long long)volume);hex(id+8,16,out+16);}
static void appendf(const char*format,...){va_list ap;int n;if(C.report_overflow)return;va_start(ap,format);n=vsnprintf(audit_buffer+C.report_used,sizeof(audit_buffer)-C.report_used,format,ap);va_end(ap);if(n<0||(size_t)n>=sizeof(audit_buffer)-C.report_used){C.report_overflow=TRUE;return;}C.report_used+=(size_t)n;}
static void string_json(const char*s){const unsigned char*p=(const unsigned char*)s;appendf("\"");while(*p){unsigned c=*p++;if(c=='"'||c=='\\')appendf("\\%c",c);else if(c<32||c>=128)appendf("\\u%04x",c);else appendf("%c",c);}appendf("\"");}
static void wide_json(const wchar_t*s){appendf("\"");while(*s){unsigned c=(unsigned)*s++;if(c=='"'||c=='\\')appendf("\\%c",c);else if(c<32||c>=127)appendf("\\u%04x",c);else appendf("%c",c);}appendf("\"");}
static void trace_json(void){size_t i;appendf("\"call_columns\":[\"api\",\"tail\",\"stage\",\"read_request\",\"write_request\",\"raw_return\",\"last_error\",\"transferred\",\"qpc_before\",\"qpc_after\",\"object\"],\"calls\":[");for(i=0;i<C.trace_count;i++){Trace*t=&C.trace[i];if(i)appendf(",");appendf("[%u,%u,%u,%lu,%lu,\"%llu\",%lu,%lu,\"%llu\",\"%llu\",\"%llu\"]",t->op,t->tail,t->stage,t->read,t->write,(unsigned long long)t->returned,t->error,t->transferred,(unsigned long long)t->before,(unsigned long long)t->after,(unsigned long long)t->object);}appendf("],\"api_names\":[");for(i=0;i<sizeof(op_names)/sizeof(op_names[0]);i++){if(i)appendf(",");string_json(op_names[i]);}appendf("]");}
static void report(BOOL component,size_t predicted_size){size_t i;uint64_t post_calls=16+(predicted_size+8191)/8192+(predicted_size+HASH_CHUNK-1)/HASH_CHUNK+C.live+(C.create_sd?1:0);uint64_t post_read=predicted_size+1+2*(sizeof(FILE_ID_INFO)+sizeof(FILE_STANDARD_INFO)+sizeof(FILE_ATTRIBUTE_TAG_INFO)+(PATH_CAP+4)*sizeof(wchar_t))+sizeof(FILE_ID_INFO)+sizeof(FILE_STANDARD_INFO);C.report_used=0;C.report_overflow=FALSE;appendf("{\"schema\":\"g2-native-Win32-supervisor-receipt/1\",\"scope\":\"%s\",\"status\":\"%s\",\"issue\":",component?"FIXED_STDIO_COMPONENT":"FORMAL_NATIVE",C.complete_local&&!C.issue[0]&&!C.uncertain?"LOCAL_EXPECTATIONS_COLLECTED":"INCOMPLETE");string_json(C.issue);appendf(",\"last_error\":%lu,\"supervisor_sha256\":\"%s\",\"manifest_sha256\":\"%s\",\"formal_P_create_issued\":%s,\"component_child_create_issued\":%s,\"credentials_read\":0,\"automatic_reruns\":0,\"child\":{\"pid\":%lu,\"created\":\"%llu\",\"exited\":\"%llu\",\"exit\":%lu,\"terminal\":%s,\"same_original_handle\":%s,\"integrity_rid\":%lu,\"elevation\":%lu,\"medium_peer_integrity_rid\":%lu,\"peer_process_write_error\":%lu,\"peer_thread_write_error\":%lu,\"peak_working\":%llu,\"peak_commit\":%llu},\"guardian\":{\"total\":%lu,\"active\":%lu},\"raw_streams\":[",C.issue_error,C.self_sha,C.manifest_sha,C.create_issued&&!component?"true":"false",C.create_issued&&component?"true":"false",C.child.pid,(unsigned long long)C.child.created,(unsigned long long)C.child.exited,C.child.exit,C.child.terminal?"true":"false",C.child.terminal?"true":"false",C.integrity_rid,C.ordinary_elevation,C.peer_integrity_rid,C.peer_process_error,C.peer_thread_error,(unsigned long long)C.peak_working,(unsigned long long)C.peak_commit,C.guardian_total,C.guardian_active);
 for(i=0;i<2;i++){Sink*s=&C.sinks[i];char identity[49];if(i)appendf(",");identity_text(s->final_id.id,identity);appendf("{\"path\":");wide_json(s->path);appendf(",\"identity\":\"%s\",\"bytes\":%llu,\"sha256\":\"%s\",\"cap\":%lu,\"finalized\":%s,\"eof\":%s,\"eof_basis\":\"REGULAR_FILE_EOF_AFTER_WRITER_TERMINAL\",\"physical_raw_objects\":1,\"ordinary_path_access\":%lu,\"locked\":%s}",identity,(unsigned long long)s->final_id.bytes,s->sha,s->cap,s->finalized?"true":"false",s->eof?"true":"false",s->ordinary_mask,s->locked?"true":"false");}
 {char ph[513],th[513];hex(C.process_label,C.process_label_bytes,ph);hex(C.thread_label,C.thread_label_bytes,th);appendf("],\"actual_object_labels\":{\"original_thread_id\":%lu,\"process_label_raw_hex\":\"%s\",\"thread_label_raw_hex\":\"%s\",\"process_probe_masks\":[32,8,2,262144],\"process_probe_errors\":[%lu,%lu,%lu,%lu],\"thread_probe_masks\":[16,32,262144],\"thread_probe_errors\":[%lu,%lu,%lu]},\"loaded_images\":[",C.original_thread_id,ph,th,C.peer_process_errors[0],C.peer_process_errors[1],C.peer_process_errors[2],C.peer_process_errors[3],C.peer_thread_errors[0],C.peer_thread_errors[1],C.peer_thread_errors[2]);}
 for(i=0;i<C.image_count;i++){Pin*p=&C.images[i];char identity[49];identity_text(p->identity.id,identity);if(i)appendf(",");appendf("{\"path\":");wide_json(p->path);appendf(",\"identity\":\"%s\",\"bytes\":%llu,\"source_pin_sha256\":\"%s\"}",identity,(unsigned long long)p->identity.bytes,p->sha);}
 appendf("],\"source_pins\":[");for(i=0;i<C.pin_count;i++){Pin*p=&C.pins[i];char identity[49];identity_text(p->identity.id,identity);if(i)appendf(",");appendf("{\"path\":");wide_json(p->path);appendf(",\"identity\":\"%s\",\"bytes\":%llu,\"sha256\":\"%s\"}",identity,(unsigned long long)p->identity.bytes,p->sha);}
 appendf("],\"artifacts\":[");for(i=0;i<8;i++){Pin*p=&C.artifacts[i];char identity[49];if(!p->path[0])continue;identity_text(p->identity.id,identity);if(i)appendf(",");appendf("{\"path\":");wide_json(p->path);appendf(",\"identity\":\"%s\",\"bytes\":%llu,\"sha256\":\"%s\"}",identity,(unsigned long long)p->identity.bytes,p->sha);}
 appendf("],\"ordinary_token_sources\":{\"linked_type\":%lu,\"linked_level\":%lu,\"linked_integrity_rid\":%lu,\"comparison_type\":%lu,\"comparison_level\":%lu,\"comparison_integrity_rid\":%lu,\"comparison_provenance\":\"DERIVED_OWN_LUA_MEDIUM_COMPARISON_TOKEN\"},\"before_own_report\":{",C.linked_type,C.linked_level,C.peer_integrity_rid,C.comparison_type,C.comparison_level,C.comparison_integrity);

 {char submitted[289],observed[289],account[97];hex(C.guard_submitted,144,submitted);hex(C.guard_observed,144,observed);hex(C.guard_account,48,account);appendf("\"native_work\":%llu,\"native_tail\":%llu,\"status_capture_calls\":%llu,\"frequency_queries\":%llu,",(unsigned long long)C.native_work,(unsigned long long)C.native_tail,(unsigned long long)C.status_calls,(unsigned long long)C.freq_calls);
  appendf("\"self\":{\"pid\":%lu,\"created\":\"%llu\",\"image\":",C.self.pid,(unsigned long long)C.self.created);wide_json(C.self.image);appendf(",\"type\":%lu,\"elevation\":%lu,\"integrity\":%lu,\"role_verified\":%s,\"pre_report_peak_working\":%llu,\"pre_report_peak_commit\":%llu,\"lifecycle_peak_source\":\"REQUIRES_OUTER_ORIGINAL_HANDLE\"},\"child_primary_type\":%lu,\"child_primary_elevation\":%lu,\"child_image\":",C.self_type,C.self_elevation,C.self_integrity,C.self_role_verified?"true":"false",(unsigned long long)C.self_peak_working,(unsigned long long)C.self_peak_commit,C.child_type,C.child_elevation);wide_json(C.child.image);
  appendf(",\"clock\":{\"frequency\":\"%llu\",\"epoch_qpc\":\"%llu\",\"last_qpc\":\"%llu\",\"epoch_seconds\":%.17g},\"guardian_raw\":{\"verified_enabled_fields\":%s,\"submitted_hex\":\"%s\",\"observed_hex\":\"%s\",\"accounting_hex\":\"%s\"},",(unsigned long long)C.frequency.QuadPart,(unsigned long long)C.start_qpc,(unsigned long long)C.last_qpc,C.epoch,C.guard_verified?"true":"false",submitted,observed,account);}
 appendf("\"work_calls\":%llu,\"tail_calls\":%llu,\"read_requests\":%llu,\"work_read_requests\":%llu,\"tail_read_requests\":%llu,\"write_requests\":%llu,\"accepted_own_writes\":%llu,\"raw_reservation\":%llu,\"clock_reads\":%llu,\"live_handles\":%llu,\"peak_handles\":%llu,\"native_context_bytes\":%llu},\"finalization_tariff\":{\"own_report_bytes\":%llu,\"post_snapshot_selected_calls\":%llu,\"post_snapshot_native_calls\":%llu,\"post_snapshot_read_requests\":%llu,\"post_snapshot_write_requests\":%llu,\"post_snapshot_clock_reads\":%llu,\"known_handles_final_if_original_S_exit0\":0,\"basis\":\"EXACT_SUCCESS_PATH_DERIVED_ONLY_WHEN_INDEPENDENT_ORIGINAL_S_EXIT0\"},\"retained_unknown\":%s,\"post_supervisor_exit_guard_custody\":\"UNKNOWN_IF_WRITERS_NOT_TERMINAL\",\"whole_goal_complete\":false,",(unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,(unsigned long long)C.read_requests,(unsigned long long)C.work_read,(unsigned long long)C.tail_read,(unsigned long long)C.write_requests,(unsigned long long)C.returned_writes,(unsigned long long)C.raw_reservation,(unsigned long long)C.clocks,(unsigned long long)C.live,(unsigned long long)C.peak,(unsigned long long)NATIVE_STORAGE_BYTES,(unsigned long long)predicted_size,(unsigned long long)post_calls,(unsigned long long)(6*post_calls),(unsigned long long)post_read,(unsigned long long)predicted_size,(unsigned long long)(3*post_calls),C.uncertain?"true":"false");appendf("\"read_request_dimensions\":{\"guard_metric\":\"READFILE_INPUT_REQUESTED_BYTES_V1\",\"source_file_requests\":%llu,\"metadata_return_buffer_requests\":%llu,\"source_work_requests\":%llu,\"source_tail_requests\":%llu,\"metadata_cost_dimension\":\"R2_API_CALLS_AND_R3_BUFFERS\",\"post_snapshot_source_file_requests\":%llu,\"post_snapshot_metadata_buffer_requests\":%llu},",(unsigned long long)C.source_read_requests,(unsigned long long)(C.read_requests-C.source_read_requests),(unsigned long long)C.source_work_read,(unsigned long long)C.source_tail_read,(unsigned long long)(predicted_size+1),(unsigned long long)(post_read-predicted_size-1));trace_json();appendf("}\n");
}
static void digest_fill(char*s){memset(s,'f',64);s[64]=0;}
static void path_fill(wchar_t*s,unsigned width,int broad){
 unsigned i,n=broad?511:width-3;
 s[0]=L'D';s[1]=L':';s[2]=L'\\';
 for(i=3;i<n;i++)s[i]=broad?(wchar_t)0x4e00:L'A';s[n]=0;
}
static void pin_fill(Pin*p,unsigned width,int broad){
 path_fill(p->path,width,broad);memset(p->identity.id,255,24);p->identity.bytes=-1;digest_fill(p->sha);
}
static void scalar_fill(unsigned width,int broad){
 unsigned i;ZeroMemory(&C,sizeof(C));
 memset(C.issue,255,159);C.issue[159]=0;C.issue_error=UINT32_MAX;
 digest_fill(C.self_sha);digest_fill(C.manifest_sha);
 C.child.pid=UINT32_MAX;C.child.created=UINT64_MAX;C.child.exited=UINT64_MAX;C.child.exit=UINT32_MAX;
 C.integrity_rid=C.ordinary_elevation=C.peer_integrity_rid=C.peer_process_error=C.peer_thread_error=UINT32_MAX;
 C.peak_working=C.peak_commit=(SIZE_T)UINT64_MAX;C.guardian_total=C.guardian_active=UINT32_MAX;
 for(i=0;i<2;i++){Sink*p=&C.sinks[i];path_fill(p->path,width,broad);memset(p->final_id.id,255,24);p->final_id.bytes=-1;digest_fill(p->sha);p->cap=p->ordinary_mask=UINT32_MAX;}
 C.process_label_bytes=C.thread_label_bytes=256;memset(C.process_label,255,256);memset(C.thread_label,255,256);
 C.original_thread_id=UINT32_MAX;for(i=0;i<4;i++)C.peer_process_errors[i]=UINT32_MAX;for(i=0;i<3;i++)C.peer_thread_errors[i]=UINT32_MAX;
 C.linked_type=C.linked_level=C.comparison_type=C.comparison_level=C.comparison_integrity=UINT32_MAX;
 C.native_work=C.native_tail=C.status_calls=C.freq_calls=UINT64_MAX;
 C.self.pid=UINT32_MAX;C.self.created=UINT64_MAX;path_fill(C.self.image,width,broad);path_fill(C.child.image,width,broad);
 C.self_type=C.self_elevation=C.self_integrity=C.child_type=C.child_elevation=UINT32_MAX;
 C.self_peak_working=C.self_peak_commit=(SIZE_T)UINT64_MAX;
 C.frequency.QuadPart=-1;C.start_qpc=C.last_qpc=UINT64_MAX;C.epoch=-DBL_MAX;
 C.work_calls=C.tail_calls=C.read_requests=C.work_read=C.tail_read=C.write_requests=C.returned_writes=C.raw_reservation=C.clocks=UINT64_MAX;
 C.source_read_requests=C.source_work_read=C.source_tail_read=33554432;
 C.live=C.peak=160;C.create_sd=(PSECURITY_DESCRIPTOR)(ULONG_PTR)1;
}
static void trace_fill(Trace*t,unsigned kind){
 ZeroMemory(t,sizeof(*t));t->tail=1;t->stage=2;t->returned=UINT64_MAX;t->error=UINT32_MAX;t->before=t->after=UINT64_MAX;
 if(kind==1){t->op=O_READ;t->read=131072;t->transferred=UINT32_MAX;t->object=UINT64_MAX;}
 else if(kind==2){t->op=O_WRITE;t->write=8192;t->transferred=UINT32_MAX;t->object=UINT64_MAX;}
 else if(kind==3){t->op=O_CLOSE;t->object=UINT64_MAX;}
 else if(kind==4){t->op=O_LAST-1;t->read=t->write=t->transferred=UINT32_MAX;t->object=UINT64_MAX;}
 else{t->op=O_LAST-1;t->read=8192;}
}
static int evaluate(const char*name,unsigned count,unsigned reads,unsigned writes,unsigned closes,unsigned pins,unsigned images,unsigned width,int broad,int untyped){
 unsigned i;size_t predicted=999999;scalar_fill(width,broad);
 C.trace_count=count;C.pin_count=pins;C.image_count=images;
 for(i=0;i<count;i++)trace_fill(&C.trace[i],untyped?4:i<reads?1:i<reads+writes?2:i<reads+writes+closes?3:0);
 for(i=0;i<pins;i++)pin_fill(&C.pins[i],width,broad);for(i=0;i<images;i++)pin_fill(&C.images[i],width,broad);
 for(i=0;i<8;i++)pin_fill(&C.artifacts[i],width,broad);
 report(FALSE,predicted);if(C.report_overflow||C.report_used>=sizeof(audit_buffer))return 2;
 /* The normal status spelling is longer than the synthetic error status.
    Retain its full positive difference as an additional upper-bound term. */
 printf("{\"name\":\"%s\",\"count\":%u,\"reads\":%u,\"writes\":%u,\"closes\":%u,\"pins\":%u,\"images\":%u,\"path_json_bytes\":%u,\"typed_body_bytes\":%llu,\"normal_status_extra\":%u,\"safe_width_upper\":%llu,\"original_storage_bytes\":%u,\"native_storage_bytes\":%llu}\n",
  name,count,reads,writes,closes,pins,images,width,(unsigned long long)C.report_used,
  (unsigned)(strlen("LOCAL_EXPECTATIONS_COLLECTED")-strlen("INCOMPLETE")),
  (unsigned long long)(C.report_used+strlen("LOCAL_EXPECTATIONS_COLLECTED")-strlen("INCOMPLETE")),REPORT_CAP,(unsigned long long)NATIVE_STORAGE_BYTES);
 return 0;
}
int main(void){
 if(sizeof(DWORD)!=4||sizeof(void*)!=8||sizeof(wchar_t)!=2)return 2;
 if(evaluate("source_limits_broad_untyped",1536,0,0,0,96,96,3054,1,1))return 2;
 if(evaluate("typed_1536",1536,400,100,160,40,32,200,0,0))return 2;
 if(evaluate("typed_1200",1200,400,100,160,40,32,200,0,0))return 2;
 if(evaluate("typed_1100",1100,400,100,160,40,32,200,0,0))return 2;
 if(evaluate("empty_trace",0,0,0,0,40,32,200,0,0))return 2;
 if(evaluate("one_other",1,0,0,0,40,32,200,0,0))return 2;
 if(evaluate("one_read",1,1,0,0,40,32,200,0,0))return 2;
 if(evaluate("one_write",1,0,1,0,40,32,200,0,0))return 2;
 if(evaluate("one_close",1,0,0,1,40,32,200,0,0))return 2;
 return 0;
}
