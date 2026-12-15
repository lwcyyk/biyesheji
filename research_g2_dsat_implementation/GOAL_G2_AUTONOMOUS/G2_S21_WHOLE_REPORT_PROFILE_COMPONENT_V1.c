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
#define PYTHON_PATH L"D:\\G2-CC02-FormalHostCode-V1\\G2_PY312_MINZIP_V1\\python.exe"
#define PROGRAM_PATH L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_job_zip_control_v12.py"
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
 O_IMPERSONATE,O_PEER_OPEN_PROCESS,O_PEER_OPEN_THREAD,O_FORMAT,O_SLEEP,O_SELF_IMAGE,O_TID,O_TOKEN_INTEGRITY,O_ROOT_OBJECT,O_WORKING_SET_GET,O_WORKING_SET_SET,O_DUPLICATE_HANDLE,O_TICK_MS,O_LAST
} Op;

_Static_assert(sizeof(IO_COUNTERS)==48&&sizeof(JOBOBJECT_BASIC_AND_IO_ACCOUNTING_INFORMATION)==96,"STANDARD_JOB_IO_LAYOUT");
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
 "BCryptGenRandom","RevertToSelf","SetThreadToken","OpenProcess_PeerProbe","OpenThread_PeerProbe","FormatMessageW","Sleep","GetModuleFileNameW","GetThreadId","SetTokenInformation_OWN_COPY_MEDIUM","NtQueryObject_GrantedAccess","GetProcessWorkingSetSizeEx","SetProcessWorkingSetSizeEx","DuplicateHandle","GetTickCount64"};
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
 IO_COUNTERS guardian_io;BOOL guardian_io_captured,guardian_io_latest_ok;DWORD guardian_io_trace_index;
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

typedef struct {SIZE_T minimum,maximum;DWORD flags;BOOL verified;} WorkingSetWitness;
typedef struct {
 BOOL inspect,verified,root_member,self_member;HANDLE parent,job;
 DWORD expected_pid,root_integrity,parent_access,job_access;uint64_t expected_created;
 ProcessIdentity original;Identity source;char expected_sha[65];
 BYTE limits[144],accounting[48];WorkingSetWitness self_ws,P_ws;
} RootBinding;
static RootBinding RB;
__declspec(dllimport) LONG NTAPI NtQueryObject(HANDLE,ULONG,PVOID,ULONG,PULONG);
static BOOL source_inspect,custody_safe,custody_reserved,creation_result_known,creation_returned;
static DWORD creation_error,data_lease_count;
static uint64_t policy_tick_ms,policy_tick_qpc_before,policy_tick_qpc_after;static double policy_monotonic_epoch;static BOOL policy_clock_captured;
typedef struct {wchar_t path[PATH_CAP];Identity id;HANDLE handle;DWORD ordinary_mask;} NamespacePin;
static NamespacePin namespace_pins[8];static size_t namespace_count;
#define NATIVE_STORAGE_BYTES (sizeof(C)+sizeof(attribute_storage)+sizeof(RB)+sizeof(namespace_pins)+sizeof(namespace_count)+sizeof(source_inspect)+sizeof(custody_safe)+sizeof(custody_reserved)+sizeof(creation_result_known)+sizeof(creation_returned)+sizeof(creation_error)+sizeof(data_lease_count)+sizeof(policy_tick_ms)+sizeof(policy_tick_qpc_before)+sizeof(policy_tick_qpc_after)+sizeof(policy_monotonic_epoch)+sizeof(policy_clock_captured))

static const wchar_t *const artifact_names[]={L"SOURCE_AND_PLATFORM_LOCK.json",L"NATIVE_CALL_WITNESS.jsonl",
 L"PROCESS_AND_JOB_IDENTITIES.json",L"OWNERSHIP_LEDGER.json",L"EXIT_AND_CLEANUP.json",L"PROBE_RECEIPT.json",L"stdout.raw",L"stderr.raw"};

#include <float.h>
static char audit_buffer[4194304];
static void hex(const BYTE *p,size_t n,char *out){static const char x[]="0123456789abcdef";size_t i;for(i=0;i<n;i++){out[2*i]=x[p[i]>>4];out[2*i+1]=x[p[i]&15];}out[2*n]=0;}
static void identity_text(const BYTE id[24],char out[49]){uint64_t volume;memcpy(&volume,id,8);sprintf_s(out,49,"%016llx",(unsigned long long)volume);hex(id+8,16,out+16);}
static BOOL fail(const char *code,DWORD error){if(!C.issue[0]){strcpy_s(C.issue,sizeof(C.issue),code);C.issue_error=error;}return FALSE;}
static void appendf(const char*format,...){va_list ap;int n;if(C.report_overflow)return;va_start(ap,format);n=vsnprintf(audit_buffer+C.report_used,sizeof(audit_buffer)-C.report_used,format,ap);va_end(ap);if(n<0||(size_t)n>=sizeof(audit_buffer)-C.report_used){C.report_overflow=TRUE;return;}C.report_used+=(size_t)n;}
static void string_json(const char*s){const unsigned char*p=(const unsigned char*)s;appendf("\"");while(*p){unsigned c=*p++;if(c=='"'||c=='\\')appendf("\\%c",c);else if(c<32||c>=128)appendf("\\u%04x",c);else appendf("%c",c);}appendf("\"");}
static void wide_json(const wchar_t*s){size_t n=0,i;
 if(!s){C.uncertain=TRUE;fail("NATIVE_WIDE_OUTPUT_NULL",ERROR_INVALID_DATA);appendf("{\"state\":\"UNKNOWN_NATIVE_TEXT\",\"raw_available\":false}");return;}
 while(n<PATH_CAP&&s[n])n++;
 if(n==PATH_CAP){char raw[PATH_CAP*sizeof(wchar_t)*2+1];hex((const BYTE*)s,PATH_CAP*sizeof(wchar_t),raw);C.uncertain=TRUE;fail("NATIVE_WIDE_OUTPUT_UNTERMINATED",ERROR_INVALID_DATA);appendf("{\"state\":\"UNKNOWN_UNTERMINATED_UTF16\",\"capacity_units\":%u,\"raw_utf16le_hex\":\"%s\"}",(unsigned)PATH_CAP,raw);return;}
 appendf("\"");for(i=0;i<n;i++){unsigned c=(unsigned)s[i];if(c=='"'||c=='\\')appendf("\\%c",c);else if(c<32||c>=127)appendf("\\u%04x",c);else appendf("%c",c);}appendf("\"");
}
static void trace_json(void){size_t i;appendf("\"call_columns\":[\"api\",\"tail\",\"stage\",\"read_request\",\"write_request\",\"raw_return\",\"last_error\",\"transferred\",\"qpc_before\",\"qpc_after\",\"object\"],\"calls\":[");for(i=0;i<C.trace_count;i++){Trace*t=&C.trace[i];if(i)appendf(",");appendf("[%u,%u,%u,%lu,%lu,\"%llu\",%lu,%lu,\"%llu\",\"%llu\",\"%llu\"]",t->op,t->tail,t->stage,t->read,t->write,(unsigned long long)t->returned,t->error,t->transferred,(unsigned long long)t->before,(unsigned long long)t->after,(unsigned long long)t->object);}appendf("],\"api_names\":[");for(i=0;i<sizeof(op_names)/sizeof(op_names[0]);i++){if(i)appendf(",");string_json(op_names[i]);}appendf("]");}
static void root_binding_json(void){char id[49],limits[289],account[97];identity_text(RB.source.id,id);hex(RB.limits,144,limits);hex(RB.accounting,48,account);
 appendf("\"ROOT_binding\":{\"inspect_only\":%s,\"verified\":%s,\"parent_handle\":\"%llu\",\"job_handle\":\"%llu\",\"parent_access\":%lu,\"job_access\":%lu,\"pid\":%lu,\"created\":\"%llu\",\"integrity\":%lu,\"image\":",RB.inspect?"true":"false",RB.verified?"true":"false",(unsigned long long)(ULONG_PTR)RB.parent,(unsigned long long)(ULONG_PTR)RB.job,RB.parent_access,RB.job_access,RB.original.pid,(unsigned long long)RB.original.created,RB.root_integrity);wide_json(RB.original.image);
 appendf(",\"source_identity\":\"%s\",\"publisher_sha256_expected\":\"%s\",\"body_hashed_by_S\":false,\"Root_body_hash_by_Root_required\":true,\"Root_member\":%s,\"S_member\":%s,\"Y_limits_hex\":\"%s\",\"Y_accounting_hex\":\"%s\",\"S_hard_ws\":[%llu,%llu,%lu,%s],\"P_hard_ws\":[%llu,%llu,%lu,%s]},",id,RB.expected_sha,RB.root_member?"true":"false",RB.self_member?"true":"false",limits,account,(unsigned long long)RB.self_ws.minimum,(unsigned long long)RB.self_ws.maximum,RB.self_ws.flags,RB.self_ws.verified?"true":"false",(unsigned long long)RB.P_ws.minimum,(unsigned long long)RB.P_ws.maximum,RB.P_ws.flags,RB.P_ws.verified?"true":"false");
}
static void safety_json(void){size_t i;char id[49];
 appendf("\"S_safety\":{\"creation_return_known\":%s,\"creation_returned\":%s,\"creation_error\":%lu,\"raw_creation_slots\":[\"%llu\",\"%llu\",%lu,%lu],\"FALSE_slots_ownership\":\"UNKNOWN_NOT_ADOPTED\",\"custody_safe\":%s,\"custody_reserved\":%s,\"origin_inspect_only\":%s,\"data_leases\":%lu,\"namespace\":[",creation_result_known?"true":"false",creation_returned?"true":"false",creation_error,(unsigned long long)(ULONG_PTR)C.pi.hProcess,(unsigned long long)(ULONG_PTR)C.pi.hThread,C.pi.dwProcessId,C.pi.dwThreadId,custody_safe?"true":"false",custody_reserved?"true":"false",source_inspect?"true":"false",data_lease_count);
 for(i=0;i<namespace_count;i++){NamespacePin*p=&namespace_pins[i];if(i)appendf(",");identity_text(p->id.id,id);appendf("{\"path\":");wide_json(p->path);appendf(",\"identity\":\"%s\",\"ordinary_mask\":%lu}",id,p->ordinary_mask);}appendf("],\"policy_clock\":{\"captured\":%s,\"source\":\"CPYTHON312_GETTICKCOUNT64_SECONDS\",\"tick_ms\":\"%llu\",\"qpc_before\":\"%llu\",\"qpc_after\":\"%llu\",\"epoch_seconds\":%.17g}},",policy_clock_captured?"true":"false",(unsigned long long)policy_tick_ms,(unsigned long long)policy_tick_qpc_before,(unsigned long long)policy_tick_qpc_after,policy_monotonic_epoch);
}
static void guardian_io_json(void){appendf(",\"guardian_io\":{\"captured\":%s,\"latest_query_ok\":%s,\"last_success_trace_index\":%lu,\"information_class\":8,\"read_ops\":%llu,\"write_ops\":%llu,\"other_ops\":%llu,\"read_transfer_bytes\":%llu,\"write_transfer_bytes\":%llu,\"other_transfer_bytes\":%llu,\"transfer_bytes_are_requested_source_bytes\":false}",C.guardian_io_captured?"true":"false",C.guardian_io_latest_ok?"true":"false",C.guardian_io_trace_index,(unsigned long long)C.guardian_io.ReadOperationCount,(unsigned long long)C.guardian_io.WriteOperationCount,(unsigned long long)C.guardian_io.OtherOperationCount,(unsigned long long)C.guardian_io.ReadTransferCount,(unsigned long long)C.guardian_io.WriteTransferCount,(unsigned long long)C.guardian_io.OtherTransferCount);}
static void report(BOOL component,size_t predicted_size){size_t i;uint64_t post_calls=16+(predicted_size+8191)/8192+(predicted_size+HASH_CHUNK-1)/HASH_CHUNK+C.live+(C.create_sd?1:0);uint64_t post_read=predicted_size+1+2*(sizeof(FILE_ID_INFO)+sizeof(FILE_STANDARD_INFO)+sizeof(FILE_ATTRIBUTE_TAG_INFO)+(PATH_CAP+4)*sizeof(wchar_t))+sizeof(FILE_ID_INFO)+sizeof(FILE_STANDARD_INFO);C.report_used=0;C.report_overflow=FALSE;appendf("{\"schema\":\"g2-native-Win32-supervisor-receipt/1\",\"scope\":\"%s\",\"status\":\"%s\",\"issue\":",source_inspect?"ORIGIN_CATALOG_INSPECT":RB.inspect?"ROOT_Y_S_BINDING_INSPECT":component?"FIXED_STDIO_COMPONENT":"FORMAL_NATIVE",source_inspect&&C.complete_local&&!C.issue[0]&&!C.uncertain?"PASS_ORIGIN_CATALOG_ONLY":RB.inspect&&RB.verified&&!C.issue[0]&&!C.uncertain?"PASS_BINDING_ONLY":C.complete_local&&!C.issue[0]&&!C.uncertain?"LOCAL_EXPECTATIONS_COLLECTED":"INCOMPLETE");string_json(C.issue);appendf(",\"last_error\":%lu,\"supervisor_sha256\":\"%s\",\"manifest_sha256\":\"%s\",\"formal_P_create_issued\":%s,\"component_child_create_issued\":%s,\"credentials_read\":0,\"automatic_reruns\":0,\"child\":{\"pid\":%lu,\"created\":\"%llu\",\"exited\":\"%llu\",\"exit\":%lu,\"terminal\":%s,\"same_original_handle\":%s,\"integrity_rid\":%lu,\"elevation\":%lu,\"medium_peer_integrity_rid\":%lu,\"peer_process_write_error\":%lu,\"peer_thread_write_error\":%lu,\"peak_working\":%llu,\"peak_commit\":%llu},\"guardian\":{\"total\":%lu,\"active\":%lu},\"raw_streams\":[",C.issue_error,C.self_sha,C.manifest_sha,C.create_issued&&!component?"true":"false",C.create_issued&&component?"true":"false",C.child.pid,(unsigned long long)C.child.created,(unsigned long long)C.child.exited,C.child.exit,C.child.terminal?"true":"false",C.child.terminal?"true":"false",C.integrity_rid,C.ordinary_elevation,C.peer_integrity_rid,C.peer_process_error,C.peer_thread_error,(unsigned long long)C.peak_working,(unsigned long long)C.peak_commit,C.guardian_total,C.guardian_active);
 for(i=0;i<2;i++){Sink*s=&C.sinks[i];char identity[49];if(i)appendf(",");identity_text(s->final_id.id,identity);appendf("{\"path\":");wide_json(s->path);appendf(",\"identity\":\"%s\",\"bytes\":%llu,\"sha256\":\"%s\",\"cap\":%lu,\"finalized\":%s,\"eof\":%s,\"eof_basis\":\"REGULAR_FILE_EOF_AFTER_WRITER_TERMINAL\",\"physical_raw_objects\":1,\"ordinary_path_access\":%lu,\"locked\":%s}",identity,(unsigned long long)s->final_id.bytes,s->sha,s->cap,s->finalized?"true":"false",s->eof?"true":"false",s->ordinary_mask,s->locked?"true":"false");}
 {char ph[513],th[513];hex(C.process_label,C.process_label_bytes,ph);hex(C.thread_label,C.thread_label_bytes,th);appendf("],\"actual_object_labels\":{\"original_thread_id\":%lu,\"process_label_raw_hex\":\"%s\",\"thread_label_raw_hex\":\"%s\",\"process_probe_masks\":[32,8,2,262144],\"process_probe_errors\":[%lu,%lu,%lu,%lu],\"thread_probe_masks\":[16,32,262144],\"thread_probe_errors\":[%lu,%lu,%lu]},\"loaded_images\":[",C.original_thread_id,ph,th,C.peer_process_errors[0],C.peer_process_errors[1],C.peer_process_errors[2],C.peer_process_errors[3],C.peer_thread_errors[0],C.peer_thread_errors[1],C.peer_thread_errors[2]);}
 for(i=0;i<C.image_count;i++){Pin*p=&C.images[i];char identity[49];identity_text(p->identity.id,identity);if(i)appendf(",");appendf("{\"path\":");wide_json(p->path);appendf(",\"identity\":\"%s\",\"bytes\":%llu,\"source_pin_sha256\":\"%s\"}",identity,(unsigned long long)p->identity.bytes,p->sha);}
 appendf("],\"source_pins\":[");for(i=0;i<C.pin_count;i++){Pin*p=&C.pins[i];char identity[49];identity_text(p->identity.id,identity);if(i)appendf(",");appendf("{\"path\":");wide_json(p->path);appendf(",\"identity\":\"%s\",\"bytes\":%llu,\"sha256\":\"%s\"}",identity,(unsigned long long)p->identity.bytes,p->sha);}
 appendf("],\"artifacts\":[");for(i=0;i<8;i++){Pin*p=&C.artifacts[i];char identity[49];if(!p->path[0])continue;identity_text(p->identity.id,identity);if(i)appendf(",");appendf("{\"path\":");wide_json(p->path);appendf(",\"identity\":\"%s\",\"bytes\":%llu,\"sha256\":\"%s\"}",identity,(unsigned long long)p->identity.bytes,p->sha);}
 appendf("],\"ordinary_token_sources\":{\"linked_type\":%lu,\"linked_level\":%lu,\"linked_integrity_rid\":%lu,\"comparison_type\":%lu,\"comparison_level\":%lu,\"comparison_integrity_rid\":%lu,\"comparison_provenance\":\"DERIVED_OWN_LUA_MEDIUM_COMPARISON_TOKEN\"},\"before_own_report\":{",C.linked_type,C.linked_level,C.peer_integrity_rid,C.comparison_type,C.comparison_level,C.comparison_integrity);

 {char submitted[289],observed[289],account[97];hex(C.guard_submitted,144,submitted);hex(C.guard_observed,144,observed);hex(C.guard_account,48,account);appendf("\"native_work\":%llu,\"native_tail\":%llu,\"status_capture_calls\":%llu,\"frequency_queries\":%llu,",(unsigned long long)C.native_work,(unsigned long long)C.native_tail,(unsigned long long)C.status_calls,(unsigned long long)C.freq_calls);
  appendf("\"self\":{\"pid\":%lu,\"created\":\"%llu\",\"image\":",C.self.pid,(unsigned long long)C.self.created);wide_json(C.self.image);appendf(",\"type\":%lu,\"elevation\":%lu,\"integrity\":%lu,\"role_verified\":%s,\"pre_report_peak_working\":%llu,\"pre_report_peak_commit\":%llu,\"lifecycle_peak_source\":\"REQUIRES_OUTER_ORIGINAL_HANDLE\"},\"child_primary_type\":%lu,\"child_primary_elevation\":%lu,\"child_image\":",C.self_type,C.self_elevation,C.self_integrity,C.self_role_verified?"true":"false",(unsigned long long)C.self_peak_working,(unsigned long long)C.self_peak_commit,C.child_type,C.child_elevation);wide_json(C.child.image);
  appendf(",\"clock\":{\"frequency\":\"%llu\",\"epoch_qpc\":\"%llu\",\"last_qpc\":\"%llu\",\"epoch_seconds\":%.17g},\"guardian_raw\":{\"verified_enabled_fields\":%s,\"submitted_hex\":\"%s\",\"observed_hex\":\"%s\",\"accounting_hex\":\"%s\"},",(unsigned long long)C.frequency.QuadPart,(unsigned long long)C.start_qpc,(unsigned long long)C.last_qpc,C.epoch,C.guard_verified?"true":"false",submitted,observed,account);}
 appendf("\"work_calls\":%llu,\"tail_calls\":%llu,\"read_requests\":%llu,\"work_read_requests\":%llu,\"tail_read_requests\":%llu,\"write_requests\":%llu,\"accepted_own_writes\":%llu,\"raw_reservation\":%llu,\"clock_reads\":%llu,\"live_handles\":%llu,\"peak_handles\":%llu,\"native_context_bytes\":%llu},\"finalization_tariff\":{\"own_report_bytes\":%llu,\"post_snapshot_selected_calls\":%llu,\"post_snapshot_native_calls\":%llu,\"post_snapshot_read_requests\":%llu,\"post_snapshot_write_requests\":%llu,\"post_snapshot_clock_reads\":%llu,\"known_handles_final_if_original_S_exit0\":0,\"basis\":\"EXACT_SUCCESS_PATH_DERIVED_ONLY_WHEN_INDEPENDENT_ORIGINAL_S_EXIT0\"},\"retained_unknown\":%s,\"post_supervisor_exit_guard_custody\":\"UNKNOWN_IF_WRITERS_NOT_TERMINAL\",\"whole_goal_complete\":false,",(unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,(unsigned long long)C.read_requests,(unsigned long long)C.work_read,(unsigned long long)C.tail_read,(unsigned long long)C.write_requests,(unsigned long long)C.returned_writes,(unsigned long long)C.raw_reservation,(unsigned long long)C.clocks,(unsigned long long)C.live,(unsigned long long)C.peak,(unsigned long long)NATIVE_STORAGE_BYTES,(unsigned long long)predicted_size,(unsigned long long)post_calls,(unsigned long long)(6*post_calls),(unsigned long long)post_read,(unsigned long long)predicted_size,(unsigned long long)(3*post_calls),C.uncertain?"true":"false");appendf("\"read_request_dimensions\":{\"guard_metric\":\"READFILE_INPUT_REQUESTED_BYTES_V1\",\"source_file_requests\":%llu,\"metadata_return_buffer_requests\":%llu,\"source_work_requests\":%llu,\"source_tail_requests\":%llu,\"metadata_cost_dimension\":\"R2_API_CALLS_AND_R3_BUFFERS\",\"post_snapshot_source_file_requests\":%llu,\"post_snapshot_metadata_buffer_requests\":%llu},",(unsigned long long)C.source_read_requests,(unsigned long long)(C.read_requests-C.source_read_requests),(unsigned long long)C.source_work_read,(unsigned long long)C.source_tail_read,(unsigned long long)(predicted_size+1),(unsigned long long)(post_read-predicted_size-1));root_binding_json();safety_json();trace_json();guardian_io_json();appendf("}\n");
}
static void legacy20_report(BOOL component,size_t predicted_size){size_t i;uint64_t post_calls=16+(predicted_size+8191)/8192+(predicted_size+HASH_CHUNK-1)/HASH_CHUNK+C.live+(C.create_sd?1:0);uint64_t post_read=predicted_size+1+2*(sizeof(FILE_ID_INFO)+sizeof(FILE_STANDARD_INFO)+sizeof(FILE_ATTRIBUTE_TAG_INFO)+(PATH_CAP+4)*sizeof(wchar_t))+sizeof(FILE_ID_INFO)+sizeof(FILE_STANDARD_INFO);C.report_used=0;C.report_overflow=FALSE;appendf("{\"schema\":\"g2-native-Win32-supervisor-receipt/1\",\"scope\":\"%s\",\"status\":\"%s\",\"issue\":",source_inspect?"ORIGIN_CATALOG_INSPECT":RB.inspect?"ROOT_Y_S_BINDING_INSPECT":component?"FIXED_STDIO_COMPONENT":"FORMAL_NATIVE",source_inspect&&C.complete_local&&!C.issue[0]&&!C.uncertain?"PASS_ORIGIN_CATALOG_ONLY":RB.inspect&&RB.verified&&!C.issue[0]&&!C.uncertain?"PASS_BINDING_ONLY":C.complete_local&&!C.issue[0]&&!C.uncertain?"LOCAL_EXPECTATIONS_COLLECTED":"INCOMPLETE");string_json(C.issue);appendf(",\"last_error\":%lu,\"supervisor_sha256\":\"%s\",\"manifest_sha256\":\"%s\",\"formal_P_create_issued\":%s,\"component_child_create_issued\":%s,\"credentials_read\":0,\"automatic_reruns\":0,\"child\":{\"pid\":%lu,\"created\":\"%llu\",\"exited\":\"%llu\",\"exit\":%lu,\"terminal\":%s,\"same_original_handle\":%s,\"integrity_rid\":%lu,\"elevation\":%lu,\"medium_peer_integrity_rid\":%lu,\"peer_process_write_error\":%lu,\"peer_thread_write_error\":%lu,\"peak_working\":%llu,\"peak_commit\":%llu},\"guardian\":{\"total\":%lu,\"active\":%lu},\"raw_streams\":[",C.issue_error,C.self_sha,C.manifest_sha,C.create_issued&&!component?"true":"false",C.create_issued&&component?"true":"false",C.child.pid,(unsigned long long)C.child.created,(unsigned long long)C.child.exited,C.child.exit,C.child.terminal?"true":"false",C.child.terminal?"true":"false",C.integrity_rid,C.ordinary_elevation,C.peer_integrity_rid,C.peer_process_error,C.peer_thread_error,(unsigned long long)C.peak_working,(unsigned long long)C.peak_commit,C.guardian_total,C.guardian_active);
 for(i=0;i<2;i++){Sink*s=&C.sinks[i];char identity[49];if(i)appendf(",");identity_text(s->final_id.id,identity);appendf("{\"path\":");wide_json(s->path);appendf(",\"identity\":\"%s\",\"bytes\":%llu,\"sha256\":\"%s\",\"cap\":%lu,\"finalized\":%s,\"eof\":%s,\"eof_basis\":\"REGULAR_FILE_EOF_AFTER_WRITER_TERMINAL\",\"physical_raw_objects\":1,\"ordinary_path_access\":%lu,\"locked\":%s}",identity,(unsigned long long)s->final_id.bytes,s->sha,s->cap,s->finalized?"true":"false",s->eof?"true":"false",s->ordinary_mask,s->locked?"true":"false");}
 {char ph[513],th[513];hex(C.process_label,C.process_label_bytes,ph);hex(C.thread_label,C.thread_label_bytes,th);appendf("],\"actual_object_labels\":{\"original_thread_id\":%lu,\"process_label_raw_hex\":\"%s\",\"thread_label_raw_hex\":\"%s\",\"process_probe_masks\":[32,8,2,262144],\"process_probe_errors\":[%lu,%lu,%lu,%lu],\"thread_probe_masks\":[16,32,262144],\"thread_probe_errors\":[%lu,%lu,%lu]},\"loaded_images\":[",C.original_thread_id,ph,th,C.peer_process_errors[0],C.peer_process_errors[1],C.peer_process_errors[2],C.peer_process_errors[3],C.peer_thread_errors[0],C.peer_thread_errors[1],C.peer_thread_errors[2]);}
 for(i=0;i<C.image_count;i++){Pin*p=&C.images[i];char identity[49];identity_text(p->identity.id,identity);if(i)appendf(",");appendf("{\"path\":");wide_json(p->path);appendf(",\"identity\":\"%s\",\"bytes\":%llu,\"source_pin_sha256\":\"%s\"}",identity,(unsigned long long)p->identity.bytes,p->sha);}
 appendf("],\"source_pins\":[");for(i=0;i<C.pin_count;i++){Pin*p=&C.pins[i];char identity[49];identity_text(p->identity.id,identity);if(i)appendf(",");appendf("{\"path\":");wide_json(p->path);appendf(",\"identity\":\"%s\",\"bytes\":%llu,\"sha256\":\"%s\"}",identity,(unsigned long long)p->identity.bytes,p->sha);}
 appendf("],\"artifacts\":[");for(i=0;i<8;i++){Pin*p=&C.artifacts[i];char identity[49];if(!p->path[0])continue;identity_text(p->identity.id,identity);if(i)appendf(",");appendf("{\"path\":");wide_json(p->path);appendf(",\"identity\":\"%s\",\"bytes\":%llu,\"sha256\":\"%s\"}",identity,(unsigned long long)p->identity.bytes,p->sha);}
 appendf("],\"ordinary_token_sources\":{\"linked_type\":%lu,\"linked_level\":%lu,\"linked_integrity_rid\":%lu,\"comparison_type\":%lu,\"comparison_level\":%lu,\"comparison_integrity_rid\":%lu,\"comparison_provenance\":\"DERIVED_OWN_LUA_MEDIUM_COMPARISON_TOKEN\"},\"before_own_report\":{",C.linked_type,C.linked_level,C.peer_integrity_rid,C.comparison_type,C.comparison_level,C.comparison_integrity);

 {char submitted[289],observed[289],account[97];hex(C.guard_submitted,144,submitted);hex(C.guard_observed,144,observed);hex(C.guard_account,48,account);appendf("\"native_work\":%llu,\"native_tail\":%llu,\"status_capture_calls\":%llu,\"frequency_queries\":%llu,",(unsigned long long)C.native_work,(unsigned long long)C.native_tail,(unsigned long long)C.status_calls,(unsigned long long)C.freq_calls);
  appendf("\"self\":{\"pid\":%lu,\"created\":\"%llu\",\"image\":",C.self.pid,(unsigned long long)C.self.created);wide_json(C.self.image);appendf(",\"type\":%lu,\"elevation\":%lu,\"integrity\":%lu,\"role_verified\":%s,\"pre_report_peak_working\":%llu,\"pre_report_peak_commit\":%llu,\"lifecycle_peak_source\":\"REQUIRES_OUTER_ORIGINAL_HANDLE\"},\"child_primary_type\":%lu,\"child_primary_elevation\":%lu,\"child_image\":",C.self_type,C.self_elevation,C.self_integrity,C.self_role_verified?"true":"false",(unsigned long long)C.self_peak_working,(unsigned long long)C.self_peak_commit,C.child_type,C.child_elevation);wide_json(C.child.image);
  appendf(",\"clock\":{\"frequency\":\"%llu\",\"epoch_qpc\":\"%llu\",\"last_qpc\":\"%llu\",\"epoch_seconds\":%.17g},\"guardian_raw\":{\"verified_enabled_fields\":%s,\"submitted_hex\":\"%s\",\"observed_hex\":\"%s\",\"accounting_hex\":\"%s\"},",(unsigned long long)C.frequency.QuadPart,(unsigned long long)C.start_qpc,(unsigned long long)C.last_qpc,C.epoch,C.guard_verified?"true":"false",submitted,observed,account);}
 appendf("\"work_calls\":%llu,\"tail_calls\":%llu,\"read_requests\":%llu,\"work_read_requests\":%llu,\"tail_read_requests\":%llu,\"write_requests\":%llu,\"accepted_own_writes\":%llu,\"raw_reservation\":%llu,\"clock_reads\":%llu,\"live_handles\":%llu,\"peak_handles\":%llu,\"native_context_bytes\":%llu},\"finalization_tariff\":{\"own_report_bytes\":%llu,\"post_snapshot_selected_calls\":%llu,\"post_snapshot_native_calls\":%llu,\"post_snapshot_read_requests\":%llu,\"post_snapshot_write_requests\":%llu,\"post_snapshot_clock_reads\":%llu,\"known_handles_final_if_original_S_exit0\":0,\"basis\":\"EXACT_SUCCESS_PATH_DERIVED_ONLY_WHEN_INDEPENDENT_ORIGINAL_S_EXIT0\"},\"retained_unknown\":%s,\"post_supervisor_exit_guard_custody\":\"UNKNOWN_IF_WRITERS_NOT_TERMINAL\",\"whole_goal_complete\":false,",(unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,(unsigned long long)C.read_requests,(unsigned long long)C.work_read,(unsigned long long)C.tail_read,(unsigned long long)C.write_requests,(unsigned long long)C.returned_writes,(unsigned long long)C.raw_reservation,(unsigned long long)C.clocks,(unsigned long long)C.live,(unsigned long long)C.peak,(unsigned long long)NATIVE_STORAGE_BYTES,(unsigned long long)predicted_size,(unsigned long long)post_calls,(unsigned long long)(6*post_calls),(unsigned long long)post_read,(unsigned long long)predicted_size,(unsigned long long)(3*post_calls),C.uncertain?"true":"false");appendf("\"read_request_dimensions\":{\"guard_metric\":\"READFILE_INPUT_REQUESTED_BYTES_V1\",\"source_file_requests\":%llu,\"metadata_return_buffer_requests\":%llu,\"source_work_requests\":%llu,\"source_tail_requests\":%llu,\"metadata_cost_dimension\":\"R2_API_CALLS_AND_R3_BUFFERS\",\"post_snapshot_source_file_requests\":%llu,\"post_snapshot_metadata_buffer_requests\":%llu},",(unsigned long long)C.source_read_requests,(unsigned long long)(C.read_requests-C.source_read_requests),(unsigned long long)C.source_work_read,(unsigned long long)C.source_tail_read,(unsigned long long)(predicted_size+1),(unsigned long long)(post_read-predicted_size-1));root_binding_json();safety_json();guardian_io_json();trace_json();appendf("}\n");
}
static void baseline19_report(BOOL component,size_t predicted_size){size_t i;uint64_t post_calls=16+(predicted_size+8191)/8192+(predicted_size+HASH_CHUNK-1)/HASH_CHUNK+C.live+(C.create_sd?1:0);uint64_t post_read=predicted_size+1+2*(sizeof(FILE_ID_INFO)+sizeof(FILE_STANDARD_INFO)+sizeof(FILE_ATTRIBUTE_TAG_INFO)+(PATH_CAP+4)*sizeof(wchar_t))+sizeof(FILE_ID_INFO)+sizeof(FILE_STANDARD_INFO);C.report_used=0;C.report_overflow=FALSE;appendf("{\"schema\":\"g2-native-Win32-supervisor-receipt/1\",\"scope\":\"%s\",\"status\":\"%s\",\"issue\":",source_inspect?"ORIGIN_CATALOG_INSPECT":RB.inspect?"ROOT_Y_S_BINDING_INSPECT":component?"FIXED_STDIO_COMPONENT":"FORMAL_NATIVE",source_inspect&&C.complete_local&&!C.issue[0]&&!C.uncertain?"PASS_ORIGIN_CATALOG_ONLY":RB.inspect&&RB.verified&&!C.issue[0]&&!C.uncertain?"PASS_BINDING_ONLY":C.complete_local&&!C.issue[0]&&!C.uncertain?"LOCAL_EXPECTATIONS_COLLECTED":"INCOMPLETE");string_json(C.issue);appendf(",\"last_error\":%lu,\"supervisor_sha256\":\"%s\",\"manifest_sha256\":\"%s\",\"formal_P_create_issued\":%s,\"component_child_create_issued\":%s,\"credentials_read\":0,\"automatic_reruns\":0,\"child\":{\"pid\":%lu,\"created\":\"%llu\",\"exited\":\"%llu\",\"exit\":%lu,\"terminal\":%s,\"same_original_handle\":%s,\"integrity_rid\":%lu,\"elevation\":%lu,\"medium_peer_integrity_rid\":%lu,\"peer_process_write_error\":%lu,\"peer_thread_write_error\":%lu,\"peak_working\":%llu,\"peak_commit\":%llu},\"guardian\":{\"total\":%lu,\"active\":%lu},\"raw_streams\":[",C.issue_error,C.self_sha,C.manifest_sha,C.create_issued&&!component?"true":"false",C.create_issued&&component?"true":"false",C.child.pid,(unsigned long long)C.child.created,(unsigned long long)C.child.exited,C.child.exit,C.child.terminal?"true":"false",C.child.terminal?"true":"false",C.integrity_rid,C.ordinary_elevation,C.peer_integrity_rid,C.peer_process_error,C.peer_thread_error,(unsigned long long)C.peak_working,(unsigned long long)C.peak_commit,C.guardian_total,C.guardian_active);
 for(i=0;i<2;i++){Sink*s=&C.sinks[i];char identity[49];if(i)appendf(",");identity_text(s->final_id.id,identity);appendf("{\"path\":");wide_json(s->path);appendf(",\"identity\":\"%s\",\"bytes\":%llu,\"sha256\":\"%s\",\"cap\":%lu,\"finalized\":%s,\"eof\":%s,\"eof_basis\":\"REGULAR_FILE_EOF_AFTER_WRITER_TERMINAL\",\"physical_raw_objects\":1,\"ordinary_path_access\":%lu,\"locked\":%s}",identity,(unsigned long long)s->final_id.bytes,s->sha,s->cap,s->finalized?"true":"false",s->eof?"true":"false",s->ordinary_mask,s->locked?"true":"false");}
 {char ph[513],th[513];hex(C.process_label,C.process_label_bytes,ph);hex(C.thread_label,C.thread_label_bytes,th);appendf("],\"actual_object_labels\":{\"original_thread_id\":%lu,\"process_label_raw_hex\":\"%s\",\"thread_label_raw_hex\":\"%s\",\"process_probe_masks\":[32,8,2,262144],\"process_probe_errors\":[%lu,%lu,%lu,%lu],\"thread_probe_masks\":[16,32,262144],\"thread_probe_errors\":[%lu,%lu,%lu]},\"loaded_images\":[",C.original_thread_id,ph,th,C.peer_process_errors[0],C.peer_process_errors[1],C.peer_process_errors[2],C.peer_process_errors[3],C.peer_thread_errors[0],C.peer_thread_errors[1],C.peer_thread_errors[2]);}
 for(i=0;i<C.image_count;i++){Pin*p=&C.images[i];char identity[49];identity_text(p->identity.id,identity);if(i)appendf(",");appendf("{\"path\":");wide_json(p->path);appendf(",\"identity\":\"%s\",\"bytes\":%llu,\"source_pin_sha256\":\"%s\"}",identity,(unsigned long long)p->identity.bytes,p->sha);}
 appendf("],\"source_pins\":[");for(i=0;i<C.pin_count;i++){Pin*p=&C.pins[i];char identity[49];identity_text(p->identity.id,identity);if(i)appendf(",");appendf("{\"path\":");wide_json(p->path);appendf(",\"identity\":\"%s\",\"bytes\":%llu,\"sha256\":\"%s\"}",identity,(unsigned long long)p->identity.bytes,p->sha);}
 appendf("],\"artifacts\":[");for(i=0;i<8;i++){Pin*p=&C.artifacts[i];char identity[49];if(!p->path[0])continue;identity_text(p->identity.id,identity);if(i)appendf(",");appendf("{\"path\":");wide_json(p->path);appendf(",\"identity\":\"%s\",\"bytes\":%llu,\"sha256\":\"%s\"}",identity,(unsigned long long)p->identity.bytes,p->sha);}
 appendf("],\"ordinary_token_sources\":{\"linked_type\":%lu,\"linked_level\":%lu,\"linked_integrity_rid\":%lu,\"comparison_type\":%lu,\"comparison_level\":%lu,\"comparison_integrity_rid\":%lu,\"comparison_provenance\":\"DERIVED_OWN_LUA_MEDIUM_COMPARISON_TOKEN\"},\"before_own_report\":{",C.linked_type,C.linked_level,C.peer_integrity_rid,C.comparison_type,C.comparison_level,C.comparison_integrity);

 {char submitted[289],observed[289],account[97];hex(C.guard_submitted,144,submitted);hex(C.guard_observed,144,observed);hex(C.guard_account,48,account);appendf("\"native_work\":%llu,\"native_tail\":%llu,\"status_capture_calls\":%llu,\"frequency_queries\":%llu,",(unsigned long long)C.native_work,(unsigned long long)C.native_tail,(unsigned long long)C.status_calls,(unsigned long long)C.freq_calls);
  appendf("\"self\":{\"pid\":%lu,\"created\":\"%llu\",\"image\":",C.self.pid,(unsigned long long)C.self.created);wide_json(C.self.image);appendf(",\"type\":%lu,\"elevation\":%lu,\"integrity\":%lu,\"role_verified\":%s,\"pre_report_peak_working\":%llu,\"pre_report_peak_commit\":%llu,\"lifecycle_peak_source\":\"REQUIRES_OUTER_ORIGINAL_HANDLE\"},\"child_primary_type\":%lu,\"child_primary_elevation\":%lu,\"child_image\":",C.self_type,C.self_elevation,C.self_integrity,C.self_role_verified?"true":"false",(unsigned long long)C.self_peak_working,(unsigned long long)C.self_peak_commit,C.child_type,C.child_elevation);wide_json(C.child.image);
  appendf(",\"clock\":{\"frequency\":\"%llu\",\"epoch_qpc\":\"%llu\",\"last_qpc\":\"%llu\",\"epoch_seconds\":%.17g},\"guardian_raw\":{\"verified_enabled_fields\":%s,\"submitted_hex\":\"%s\",\"observed_hex\":\"%s\",\"accounting_hex\":\"%s\"},",(unsigned long long)C.frequency.QuadPart,(unsigned long long)C.start_qpc,(unsigned long long)C.last_qpc,C.epoch,C.guard_verified?"true":"false",submitted,observed,account);}
 appendf("\"work_calls\":%llu,\"tail_calls\":%llu,\"read_requests\":%llu,\"work_read_requests\":%llu,\"tail_read_requests\":%llu,\"write_requests\":%llu,\"accepted_own_writes\":%llu,\"raw_reservation\":%llu,\"clock_reads\":%llu,\"live_handles\":%llu,\"peak_handles\":%llu,\"native_context_bytes\":%llu},\"finalization_tariff\":{\"own_report_bytes\":%llu,\"post_snapshot_selected_calls\":%llu,\"post_snapshot_native_calls\":%llu,\"post_snapshot_read_requests\":%llu,\"post_snapshot_write_requests\":%llu,\"post_snapshot_clock_reads\":%llu,\"known_handles_final_if_original_S_exit0\":0,\"basis\":\"EXACT_SUCCESS_PATH_DERIVED_ONLY_WHEN_INDEPENDENT_ORIGINAL_S_EXIT0\"},\"retained_unknown\":%s,\"post_supervisor_exit_guard_custody\":\"UNKNOWN_IF_WRITERS_NOT_TERMINAL\",\"whole_goal_complete\":false,",(unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,(unsigned long long)C.read_requests,(unsigned long long)C.work_read,(unsigned long long)C.tail_read,(unsigned long long)C.write_requests,(unsigned long long)C.returned_writes,(unsigned long long)C.raw_reservation,(unsigned long long)C.clocks,(unsigned long long)C.live,(unsigned long long)C.peak,(unsigned long long)NATIVE_STORAGE_BYTES,(unsigned long long)predicted_size,(unsigned long long)post_calls,(unsigned long long)(6*post_calls),(unsigned long long)post_read,(unsigned long long)predicted_size,(unsigned long long)(3*post_calls),C.uncertain?"true":"false");appendf("\"read_request_dimensions\":{\"guard_metric\":\"READFILE_INPUT_REQUESTED_BYTES_V1\",\"source_file_requests\":%llu,\"metadata_return_buffer_requests\":%llu,\"source_work_requests\":%llu,\"source_tail_requests\":%llu,\"metadata_cost_dimension\":\"R2_API_CALLS_AND_R3_BUFFERS\",\"post_snapshot_source_file_requests\":%llu,\"post_snapshot_metadata_buffer_requests\":%llu},",(unsigned long long)C.source_read_requests,(unsigned long long)(C.read_requests-C.source_read_requests),(unsigned long long)C.source_work_read,(unsigned long long)C.source_tail_read,(unsigned long long)(predicted_size+1),(unsigned long long)(post_read-predicted_size-1));root_binding_json();safety_json();trace_json();appendf("}\n");
}
static void fill_sha(char*s){memset(s,'f',64);s[64]=0;}
static void fill_path(wchar_t*s,int broad){unsigned i,n=broad?511:197;s[0]=L'D';s[1]=L':';s[2]=L'\\';for(i=3;i<n;i++)s[i]=L'A';if(broad)for(i=0;i<n;i++)s[i]=0xffff;s[n]=0;}
static void fill_pin(Pin*p,int broad){fill_path(p->path,broad);memset(p->identity.id,255,24);p->identity.bytes=-1;fill_sha(p->sha);}
static void fill_all(void){unsigned i;ZeroMemory(&C,sizeof(C));ZeroMemory(&RB,sizeof(RB));ZeroMemory(namespace_pins,sizeof(namespace_pins));
 memset(C.issue,255,159);C.issue[159]=0;C.issue_error=UINT32_MAX;fill_sha(C.self_sha);fill_sha(C.manifest_sha);
 C.child.pid=C.child.exit=C.self.pid=UINT32_MAX;C.child.created=C.child.exited=C.self.created=UINT64_MAX;fill_path(C.child.image,0);fill_path(C.self.image,0);
 C.integrity_rid=C.ordinary_elevation=C.peer_integrity_rid=C.peer_process_error=C.peer_thread_error=UINT32_MAX;C.peak_working=C.peak_commit=C.self_peak_working=C.self_peak_commit=(SIZE_T)UINT64_MAX;
 C.guardian_total=C.guardian_active=C.self_type=C.self_elevation=C.self_integrity=C.child_type=C.child_elevation=UINT32_MAX;
 for(i=0;i<2;i++){Sink*q=&C.sinks[i];fill_path(q->path,0);memset(q->final_id.id,255,24);q->final_id.bytes=-1;fill_sha(q->sha);q->cap=q->ordinary_mask=UINT32_MAX;}
 C.process_label_bytes=C.thread_label_bytes=256;memset(C.process_label,255,256);memset(C.thread_label,255,256);C.original_thread_id=UINT32_MAX;
 for(i=0;i<4;i++)C.peer_process_errors[i]=UINT32_MAX;for(i=0;i<3;i++)C.peer_thread_errors[i]=UINT32_MAX;
 C.linked_type=C.linked_level=C.comparison_type=C.comparison_level=C.comparison_integrity=UINT32_MAX;
 C.native_work=C.native_tail=C.status_calls=C.freq_calls=C.work_calls=C.tail_calls=C.read_requests=C.work_read=C.tail_read=C.write_requests=C.returned_writes=C.raw_reservation=C.clocks=UINT64_MAX;
 C.source_read_requests=C.source_work_read=C.source_tail_read=33554432;C.live=C.peak=160;C.create_sd=(PSECURITY_DESCRIPTOR)(ULONG_PTR)1;
 C.frequency.QuadPart=-1;C.start_qpc=C.last_qpc=UINT64_MAX;C.epoch=-DBL_MAX;
 RB.parent=RB.job=(HANDLE)(ULONG_PTR)UINT64_MAX;RB.expected_pid=RB.root_integrity=RB.parent_access=RB.job_access=UINT32_MAX;RB.expected_created=RB.original.created=UINT64_MAX;fill_path(RB.original.image,0);memset(RB.source.id,255,24);fill_sha(RB.expected_sha);
 RB.self_ws.minimum=RB.self_ws.maximum=RB.P_ws.minimum=RB.P_ws.maximum=(SIZE_T)UINT64_MAX;RB.self_ws.flags=RB.P_ws.flags=UINT32_MAX;
 source_inspect=custody_safe=custody_reserved=creation_result_known=creation_returned=FALSE;creation_error=data_lease_count=UINT32_MAX;policy_tick_ms=policy_tick_qpc_before=policy_tick_qpc_after=UINT64_MAX;policy_monotonic_epoch=-DBL_MAX;policy_clock_captured=FALSE;C.pi.hProcess=C.pi.hThread=(HANDLE)(ULONG_PTR)UINT64_MAX;C.pi.dwProcessId=C.pi.dwThreadId=UINT32_MAX;
 namespace_count=7;for(i=0;i<7;i++){fill_path(namespace_pins[i].path,0);memset(namespace_pins[i].id.id,255,24);namespace_pins[i].ordinary_mask=UINT32_MAX;}
 C.pin_count=33;C.image_count=96;for(i=0;i<33;i++)fill_pin(&C.pins[i],0);for(i=0;i<96;i++)fill_pin(&C.images[i],0);for(i=0;i<8;i++)fill_pin(&C.artifacts[i],0);
}
static void fill_trace(Trace*t,unsigned kind){ZeroMemory(t,sizeof(*t));t->stage=2;t->tail=1;t->returned=t->before=t->after=UINT64_MAX;t->error=UINT32_MAX;
 if(kind==1){t->op=O_READ;t->read=131072;t->transferred=UINT32_MAX;t->object=UINT64_MAX;}
 else if(kind==2){t->op=O_WRITE;t->write=8192;t->transferred=UINT32_MAX;t->object=UINT64_MAX;}
 else if(kind==3){t->op=O_CLOSE;t->object=UINT64_MAX;}
 else if(kind==4){t->op=O_LAST-1;t->read=t->write=t->transferred=UINT32_MAX;t->object=UINT64_MAX;}
 else{t->op=O_LAST-1;t->read=8192;}
}

static const wchar_t *profile_pins[]={L"D:\\\u6bd5\u4e1a\u8bbe\u8ba1\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_NATIVE_FORMAL_ATTEMPT_999999\\manifest.json",L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_supervisor_v21.exe",L"D:\\G2-CC02-FormalHostCode-V1\\G2_PY312_MINZIP_V1\\python.exe",L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_job_zip_control_v12.py",L"D:\\\u6bd5\u4e1a\u8bbe\u8ba1\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_NATIVE_FORMAL_ATTEMPT_999999\\joint_proof.json",L"C:\\Windows\\SYSTEM32\\ntdll.dll",L"C:\\Windows\\System32\\KERNEL32.DLL",L"C:\\Windows\\System32\\KERNELBASE.dll",L"C:\\Windows\\System32\\ucrtbase.dll",L"D:\\G2-CC02-FormalHostCode-V1\\G2_PY312_MINZIP_V1\\VCRUNTIME140.dll",L"D:\\G2-CC02-FormalHostCode-V1\\G2_PY312_MINZIP_V1\\python312.dll",L"C:\\Windows\\System32\\WS2_32.dll",L"C:\\Windows\\System32\\RPCRT4.dll",L"C:\\Windows\\System32\\ADVAPI32.dll",L"C:\\Windows\\System32\\msvcrt.dll",L"C:\\Windows\\System32\\sechost.dll",L"C:\\Windows\\SYSTEM32\\VERSION.dll",L"C:\\Windows\\SYSTEM32\\bcrypt.dll",L"C:\\Windows\\System32\\bcryptprimitives.dll",L"D:\\G2-CC02-FormalHostCode-V1\\G2_PY312_MINZIP_V1\\python3.dll",L"C:\\Windows\\SYSTEM32\\apphelp.dll",L"D:\\G2-CC02-FormalHostCode-V1\\G2_PY312_MINZIP_V1\\stdlib.zip",L"D:\\G2-CC02-FormalHostCode-V1\\g2_platform_abi_935353e17715ad15_rx.cp312-win_amd64.pyd",L"D:\\G2-CC02-FormalHostCode-V1\\G2_PY312_MINZIP_V1\\python312._pth",L"D:\\G2-CC02-FormalHostCode-V1\\G2_PY312_MINZIP_V1\\DLLs\\_queue.pyd",L"D:\\\u6bd5\u4e1a\u8bbe\u8ba1\\research_g2_dsat_implementation\\2026-11-18_r61\\R61_CC01_DECISION_RECORD.json",L"C:\\Users\\a1887\\.codex\\attachments\\2ef5dfc9-9c38-4ebf-8dab-cc4d78d7f0eb\\\u5df2\u7c98\u8d34\u7684\u6587\u672c.txt",L"D:\\\u6bd5\u4e1a\u8bbe\u8ba1\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_NATIVE_FORMAL_ATTEMPT_999999\\runtime_certificate.json",L"D:\\\u6bd5\u4e1a\u8bbe\u8ba1\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_NATIVE_FORMAL_ATTEMPT_999999\\capacity_certificate.json",L"D:\\\u6bd5\u4e1a\u8bbe\u8ba1\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_NATIVE_FORMAL_ATTEMPT_999999\\authorization_record.json",L"D:\\\u6bd5\u4e1a\u8bbe\u8ba1\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_NATIVE_FORMAL_ATTEMPT_999999\\policy_template.json"};
static const wchar_t *profile_namespaces[]={L"D:\\",L"D:\\G2-CC02-FormalHostCode-V1",L"D:\\G2-CC02-FormalHostCode-V1\\G2_PY312_MINZIP_V1",L"D:\\G2-CC02-FormalHostCode-V1\\G2_PY312_MINZIP_V1\\DLLs",L"C:\\",L"C:\\Windows",L"C:\\Windows\\System32"};
static const wchar_t *profile_images[]={L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_supervisor_v21.exe",L"D:\\G2-CC02-FormalHostCode-V1\\G2_PY312_MINZIP_V1\\python.exe",L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_outer_entry_v18.exe"};



typedef void(*ReportFn)(BOOL,size_t);
static int emit(ReportFn encoder,int typed,int captured){unsigned i,iteration;size_t predicted=0;
 if(typed){fill_all();C.pin_count=31;C.image_count=21;C.trace_count=1536;namespace_count=7;
  for(i=0;i<31;i++)wcscpy_s(C.pins[i].path,PATH_CAP,profile_pins[i]);
  for(i=0;i<7;i++)wcscpy_s(namespace_pins[i].path,PATH_CAP,profile_namespaces[i]);
  wcscpy_s(C.self.image,PATH_CAP,profile_images[0]);wcscpy_s(C.child.image,PATH_CAP,profile_images[1]);wcscpy_s(RB.original.image,PATH_CAP,profile_images[2]);
  for(i=0;i<1536;i++)fill_trace(&C.trace[i],i<282?1:i<292?2:3);
  fill_path(C.self.image,1);fill_path(C.images[20].path,1);
  memset(&C.guardian_io,255,sizeof(C.guardian_io));C.guardian_io_trace_index=UINT32_MAX;
  C.guardian_io_captured=C.guardian_io_latest_ok=captured?TRUE:FALSE;
 }else{ZeroMemory(&C,sizeof(C));ZeroMemory(&RB,sizeof(RB));namespace_count=0;source_inspect=FALSE;C.guardian_io_captured=C.guardian_io_latest_ok=FALSE;}
 for(iteration=0;iteration<8;iteration++){encoder(FALSE,predicted);if(C.report_overflow)return 2;if(C.report_used==predicted)break;predicted=C.report_used;}
 if(iteration==8)return 2;return fwrite(audit_buffer,1,C.report_used,stdout)==C.report_used?0:2;
}
_Static_assert(sizeof(void*)==8&&sizeof(wchar_t)==2&&sizeof(IO_COUNTERS)==48,"EXACT_REPORT_ABI");
int main(void){
 if(emit(baseline19_report,0,0)||emit(legacy20_report,0,0)||emit(report,0,0)||emit(baseline19_report,1,0)||emit(report,1,0)||emit(report,1,1))return 2;
 return fflush(stdout)?2:0;
}
