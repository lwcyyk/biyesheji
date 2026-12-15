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

static BOOL fail(const char *code,DWORD error){if(!C.issue[0]){strcpy_s(C.issue,sizeof(C.issue),code);C.issue_error=error;}return FALSE;}
static BOOL room=TRUE;
static BOOL native_room(uint64_t n){(void)n;return room;}
static double now(void){return 0;}
static BOOL tick(LARGE_INTEGER*q){q->QuadPart=100;C.clocks++;return TRUE;}
static Trace *old_start(Op op,DWORD read,DWORD write){Trace*t;LARGE_INTEGER q;uint64_t count=C.tail?C.tail_calls:C.work_calls;DWORD cap=C.tail?C.tail_cap:C.work_cap;
 if(C.issue[0]&&!C.tail){C.last_error=ERROR_OPERATION_ABORTED;return NULL;}
 if(C.clocks+C.freq_calls+3>C.clock_cap){fail("CLOCK_OPERATION_RESERVE",ERROR_NOT_ENOUGH_QUOTA);return NULL;}if(!native_room(6)){C.last_error=ERROR_NOT_ENOUGH_QUOTA;fail("NATIVE_ENTRY_OPERATION_RESERVE",C.last_error);return NULL;}
 if(C.trace_count==TRACE_CAP||count>=cap||C.read_requests+read>C.read_cap||(C.tail?C.tail_read+read>C.tail_read_cap:C.work_read+read>C.work_read_cap)||C.write_requests+write+C.raw_reservation>C.write_cap){C.last_error=ERROR_NOT_ENOUGH_QUOTA;fail("ADMISSION_RESOURCE_LIMIT",C.last_error);return NULL;}
 if(now()>C.deadline){C.last_error=WAIT_TIMEOUT;fail("ADMISSION_DEADLINE",WAIT_TIMEOUT);return NULL;}
 t=&C.trace[C.trace_count++];ZeroMemory(t,sizeof(*t));t->op=(uint16_t)op;t->tail=(uint8_t)C.tail;t->stage=1;t->read=read;t->write=write;
 if(!tick(&q)){C.uncertain=TRUE;return NULL;}t->before=(uint64_t)q.QuadPart;
 if(C.tail){C.tail_calls++;C.tail_read+=read;}else{C.work_calls++;C.work_read+=read;}C.read_requests+=read;C.write_requests+=write;C.active=t;return t;
}
static Trace *new_start(Op op,DWORD read,DWORD write){Trace*t;LARGE_INTEGER q;DWORD source_read=op==O_READ?read:0;uint64_t count=C.tail?C.tail_calls:C.work_calls;DWORD cap=C.tail?C.tail_cap:C.work_cap;
 if(C.issue[0]&&!C.tail){C.last_error=ERROR_OPERATION_ABORTED;return NULL;}
 if(C.clocks+C.freq_calls+3>C.clock_cap){fail("CLOCK_OPERATION_RESERVE",ERROR_NOT_ENOUGH_QUOTA);return NULL;}if(!native_room(6)){C.last_error=ERROR_NOT_ENOUGH_QUOTA;fail("NATIVE_ENTRY_OPERATION_RESERVE",C.last_error);return NULL;}
 if(C.trace_count==TRACE_CAP||count>=cap||C.source_read_requests+source_read>C.read_cap||(C.tail?C.source_tail_read+source_read>C.tail_read_cap:C.source_work_read+source_read>C.work_read_cap)||C.write_requests+write+C.raw_reservation>C.write_cap){C.last_error=ERROR_NOT_ENOUGH_QUOTA;fail("ADMISSION_RESOURCE_LIMIT",C.last_error);return NULL;}
 if(now()>C.deadline){C.last_error=WAIT_TIMEOUT;fail("ADMISSION_DEADLINE",WAIT_TIMEOUT);return NULL;}
 t=&C.trace[C.trace_count++];ZeroMemory(t,sizeof(*t));t->op=(uint16_t)op;t->tail=(uint8_t)C.tail;t->stage=1;t->read=read;t->write=write;
 if(!tick(&q)){C.uncertain=TRUE;return NULL;}t->before=(uint64_t)q.QuadPart;
 if(C.tail){C.tail_calls++;C.tail_read+=read;C.source_tail_read+=source_read;}else{C.work_calls++;C.work_read+=read;C.source_work_read+=source_read;}C.read_requests+=read;C.source_read_requests+=source_read;C.write_requests+=write;C.active=t;return t;
}
static void reset(void){ZeroMemory(&C,sizeof(C));C.work_cap=C.tail_cap=32;C.clock_cap=8192;C.deadline=120;C.read_cap=C.work_read_cap=C.tail_read_cap=16;C.write_cap=1024;room=TRUE;}
static void row(const char*name,BOOL accepted){
 printf("{\"case\":\"%s\",\"accepted\":%s,\"calls\":%llu,\"tail_calls\":%llu,\"legacy_read\":%llu,\"source_read\":%llu,\"source_work\":%llu,\"source_tail\":%llu,\"metadata_buffer\":%llu,\"write_requests\":%llu,\"issue\":\"%s\",\"context_bytes\":%llu}\n",name,accepted?"true":"false",(unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,(unsigned long long)C.read_requests,(unsigned long long)C.source_read_requests,(unsigned long long)C.source_work_read,(unsigned long long)C.source_tail_read,(unsigned long long)(C.read_requests-C.source_read_requests),(unsigned long long)C.write_requests,C.issue,(unsigned long long)NATIVE_STORAGE_BYTES);
}
int main(void){BOOL ok;
 reset();ok=old_start(O_ID,24,0)!=NULL;row("old_metadata_24_with_source_cap16",ok);
 reset();ok=new_start(O_ID,24,0)!=NULL;row("new_metadata_24_with_source_cap16",ok);
 ok=new_start(O_READ,16,0)!=NULL;row("new_file_exact16",ok);
 ok=new_start(O_READ,1,0)!=NULL;row("new_file17_refused",ok);
 reset();C.read_cap=8;C.work_read_cap=C.tail_read_cap=4;
 ok=new_start(O_READ,4,0)!=NULL;row("new_work_exact4",ok);
 C.tail=TRUE;ok=new_start(O_READ,4,0)!=NULL;row("new_tail_exact4",ok);
 ok=new_start(O_READ,1,0)!=NULL;row("new_joint9_refused",ok);
 reset();C.work_cap=1;ok=new_start(O_ID,24,0)!=NULL;row("metadata_call_cap_first",ok);
 ok=new_start(O_ID,24,0)!=NULL;row("metadata_call_cap_second_refused",ok);
 reset();C.write_cap=8;C.raw_reservation=4;ok=new_start(O_WRITE,0,5)!=NULL;row("write_reservation_still_refused",ok);
 reset();C.clock_cap=2;ok=new_start(O_ID,24,0)!=NULL;row("clock_reserve_still_refused",ok);
 reset();room=FALSE;ok=new_start(O_ID,24,0)!=NULL;row("native_reserve_still_refused",ok);
 return 0;
}
