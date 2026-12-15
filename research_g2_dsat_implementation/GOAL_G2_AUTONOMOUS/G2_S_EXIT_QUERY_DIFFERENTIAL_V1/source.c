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
enum {MODE_QUERY_FALSE,MODE_STILL_ACTIVE,MODE_NORMAL,MODE_TIMEOUT};
static unsigned mode,issued,attempted,exit_queries,wait_queries,cap;
static double mock_time;
static double now(void){return mock_time;}
static uint64_t fake_call(Op op){
 attempted++;if(issued>=cap){fail("ADMISSION_RESOURCE_LIMIT",1816);return 0;}issued++;
 if(op==O_WAIT){wait_queries++;if(mode==MODE_TIMEOUT){mock_time+=1;return WAIT_TIMEOUT;}return WAIT_OBJECT_0;}
 if(op==O_EXIT){exit_queries++;if(mode==MODE_QUERY_FALSE){C.last_error=5;return 0;}C.child.exit=mode==MODE_STILL_ACTIVE?STILL_ACTIVE:0;return 1;}
 return 1;
}
#define CALL(OP,RD,WR,EXPR) fake_call(OP)
static BOOL process_identity(HANDLE h,ProcessIdentity*id,BOOL final){
 (void)h;(void)final;if(!fake_call(O_PID)||!fake_call(O_TIMES))return fail("MOCK_IDENTITY_FAILURE",5);id->terminal=TRUE;id->exited=123;return TRUE;
}
static BOOL wait_terminal_v5(DWORD milliseconds){DWORD wait=(DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(C.process,milliseconds));if(wait==WAIT_TIMEOUT)return FALSE;if(wait!=WAIT_OBJECT_0){fail("ORIGINAL_WAIT_UNKNOWN",C.last_error);C.uncertain=TRUE;return FALSE;}if(!CALL(O_EXIT,4,0,GetExitCodeProcess(C.process,&C.child.exit))||C.child.exit==STILL_ACTIVE||!process_identity(C.process,&C.child,TRUE))return FALSE;
 {PROCESS_MEMORY_COUNTERS_EX m;ZeroMemory(&m,sizeof(m));m.cb=sizeof(m);if(!CALL(O_MEMORY,sizeof(m),0,K32GetProcessMemoryInfo(C.process,(PROCESS_MEMORY_COUNTERS*)&m,sizeof(m))))return fail("ORIGINAL_LIFETIME_MEMORY",C.last_error);C.peak_working=m.PeakWorkingSetSize;C.peak_commit=m.PeakPagefileUsage;}return TRUE;}
static BOOL wait_terminal_v6(DWORD milliseconds){DWORD wait=(DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(C.process,milliseconds));if(wait==WAIT_TIMEOUT)return FALSE;if(wait!=WAIT_OBJECT_0){fail("ORIGINAL_WAIT_UNKNOWN",C.last_error);C.uncertain=TRUE;return FALSE;}if(!CALL(O_EXIT,4,0,GetExitCodeProcess(C.process,&C.child.exit)))return fail("ORIGINAL_EXIT_QUERY_UNKNOWN",C.last_error);if(C.child.exit==STILL_ACTIVE)return fail("ORIGINAL_EXIT_STILL_ACTIVE_AFTER_SIGNAL",0);if(!process_identity(C.process,&C.child,TRUE))return FALSE;
 {PROCESS_MEMORY_COUNTERS_EX m;ZeroMemory(&m,sizeof(m));m.cb=sizeof(m);if(!CALL(O_MEMORY,sizeof(m),0,K32GetProcessMemoryInfo(C.process,(PROCESS_MEMORY_COUNTERS*)&m,sizeof(m))))return fail("ORIGINAL_LIFETIME_MEMORY",C.last_error);C.peak_working=m.PeakWorkingSetSize;C.peak_commit=m.PeakPagefileUsage;}return TRUE;}
static BOOL loop_v5(void){double until;until=C.epoch+115;while(!C.child.terminal&&now()<until){if(wait_terminal_v5(1000))break;if(C.issue[0])return FALSE;}
 if(!C.child.terminal)return fail("OUTER_COLLECTION_CUTOFF",WAIT_TIMEOUT);return TRUE;}
static BOOL loop_v6(void){double until;until=C.epoch+115;while(!C.child.terminal&&now()<until){if(wait_terminal_v6(1000))break;if(C.issue[0])return FALSE;}
 if(!C.child.terminal)return fail("OUTER_COLLECTION_CUTOFF",WAIT_TIMEOUT);return TRUE;}

static int evaluate(const char*name,unsigned version,unsigned selected_mode,unsigned limit,int cleanup){
 BOOL result;unsigned work;ZeroMemory(&C,sizeof(C));mode=selected_mode;issued=attempted=exit_queries=wait_queries=0;mock_time=0;cap=limit;
 result=version==5?loop_v5():loop_v6();work=issued;
 if(cleanup){mode=MODE_NORMAL;cap=400;C.tail=TRUE;if(!wait_terminal_v6(5000))return 2;}
 printf("{\"case\":\"%s\",\"version\":%u,\"loop_result\":%s,\"work_issued\":%u,\"total_issued\":%u,\"attempted\":%u,\"query_calls\":%u,\"wait_calls\":%u,\"terminal\":%s,\"issue\":\"%s\",\"issue_error\":%lu}\n",name,version,result?"true":"false",work,issued,attempted,exit_queries,wait_queries,C.child.terminal?"true":"false",C.issue,C.issue_error);
 return 0;
}
int main(void){
 if(evaluate("query_false",5,MODE_QUERY_FALSE,12,0)||evaluate("query_false",6,MODE_QUERY_FALSE,12,0))return 2;
 if(evaluate("still_active",5,MODE_STILL_ACTIVE,12,0)||evaluate("still_active",6,MODE_STILL_ACTIVE,12,0))return 2;
 if(evaluate("normal",5,MODE_NORMAL,400,0)||evaluate("normal",6,MODE_NORMAL,400,0))return 2;
 if(evaluate("timeout",5,MODE_TIMEOUT,400,0)||evaluate("timeout",6,MODE_TIMEOUT,400,0))return 2;
 if(evaluate("query_false_then_independent_cleanup",6,MODE_QUERY_FALSE,12,1))return 2;
 return 0;
}
