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
#include "g2_formal_provider_types_v1.h"
static G2FormalProviders g2_root_providers;
static BYTE g2_s_reused_pins[96];
static BOOL g2_s_provider_bound, g2_s_issuer_actual_verified;
typedef struct {
    HANDLE original;
    HANDLE reader;
    DWORD pid;
    uint64_t created;
    BOOL verified;
} G2ReceiptSender;
static G2ReceiptSender g2_receipt_sender;
/* This flag is assigned after the real parent and live source issuer bind. */
static BOOL g2_receipt_exclusive_writer_qualified;
#include "../g2_bound_issuer_types_v1.h"
static G2BoundIssuerWitness supervisor_issuer_source;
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
#define PROGRAM_PATH L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_job_zip_control_v14.py"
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
 uint64_t approved_P_working,approved_P_commit;
 BOOL P_memory_sampled;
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
typedef enum {
    S_RECEIPT_UNOBSERVED, S_RECEIPT_NO_READER, S_RECEIPT_CARRIER_REFUSED,
    S_RECEIPT_JSON_REFUSED, S_RECEIPT_CUSTODY_REFUSED, S_RECEIPT_ACCEPTED
} SDetachedReceiptState;
static struct {
    SDetachedReceiptState state;
    DWORD bytes;
    BOOL eof;
    char sha256[65];
} s_detached_receipt;

#define NATIVE_STORAGE_BYTES (sizeof(C)+sizeof(g2_s_manifest_collection_until)+sizeof(attribute_storage)+sizeof(RB)+sizeof(namespace_pins)+sizeof(namespace_count)+sizeof(source_inspect)+sizeof(custody_safe)+sizeof(custody_reserved)+sizeof(creation_result_known)+sizeof(creation_returned)+sizeof(creation_error)+sizeof(data_lease_count)+sizeof(policy_tick_ms)+sizeof(policy_tick_qpc_before)+sizeof(policy_tick_qpc_after)+sizeof(policy_monotonic_epoch)+sizeof(policy_clock_captured)+sizeof(external_p_lanes)+sizeof(external_p_snapshots)+sizeof(deferred_receipt)+sizeof(G2FormalProviders)+sizeof(g2_formal_providers)+sizeof(g2_s_reused_pins)+sizeof(g2_s_provider_bound)+sizeof(g2_s_issuer_actual_verified)+sizeof(s_detached_receipt)+sizeof(g2_receipt_sender)+sizeof(g2_receipt_exclusive_writer_qualified)+sizeof(supervisor_issuer_source))

static const wchar_t *const artifact_names[]={L"SOURCE_AND_PLATFORM_LOCK.json",L"NATIVE_CALL_WITNESS.jsonl",
 L"PROCESS_AND_JOB_IDENTITIES.json",L"OWNERSHIP_LEDGER.json",L"EXIT_AND_CLEANUP.json",L"PROBE_RECEIPT.json",L"stdout.raw",L"stderr.raw"};
static const uint32_t sha_k[64]={
 0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
 0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
 0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,
 0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
 0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,
 0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
 0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,
 0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2};
static uint32_t rotr(uint32_t x,unsigned n){return(x>>n)|(x<<(32-n));}
static void sha_block(Sha *s,const BYTE *p){
 uint32_t w[64],a,b,c,d,e,f,g,h,t1,t2;unsigned i;
 for(i=0;i<16;i++)w[i]=((uint32_t)p[4*i]<<24)|((uint32_t)p[4*i+1]<<16)|((uint32_t)p[4*i+2]<<8)|p[4*i+3];
 for(i=16;i<64;i++)w[i]=w[i-16]+(rotr(w[i-15],7)^rotr(w[i-15],18)^(w[i-15]>>3))+w[i-7]+(rotr(w[i-2],17)^rotr(w[i-2],19)^(w[i-2]>>10));
 a=s->h[0];b=s->h[1];c=s->h[2];d=s->h[3];e=s->h[4];f=s->h[5];g=s->h[6];h=s->h[7];
 for(i=0;i<64;i++){t1=h+(rotr(e,6)^rotr(e,11)^rotr(e,25))+((e&f)^((~e)&g))+sha_k[i]+w[i];t2=(rotr(a,2)^rotr(a,13)^rotr(a,22))+((a&b)^(a&c)^(b&c));h=g;g=f;f=e;e=d+t1;d=c;c=b;b=a;a=t1+t2;}
 s->h[0]+=a;s->h[1]+=b;s->h[2]+=c;s->h[3]+=d;s->h[4]+=e;s->h[5]+=f;s->h[6]+=g;s->h[7]+=h;
}
static void sha_init(Sha *s){static const uint32_t iv[8]={0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19};ZeroMemory(s,sizeof(*s));memcpy(s->h,iv,sizeof(iv));}
static void sha_update(Sha *s,const void *data,size_t n){const BYTE*p=(const BYTE*)data;s->bytes+=n;while(n){size_t k=64-s->used;if(k>n)k=n;memcpy(s->block+s->used,p,k);s->used+=k;p+=k;n-=k;if(s->used==64){sha_block(s,s->block);s->used=0;}}}
static void hex(const BYTE *p,size_t n,char *out){static const char x[]="0123456789abcdef";size_t i;for(i=0;i<n;i++){out[2*i]=x[p[i]>>4];out[2*i+1]=x[p[i]&15];}out[2*n]=0;}
static void sha_final(Sha *s,char out[65]){uint64_t bits=s->bytes*8;BYTE d[32];unsigned i;s->block[s->used++]=0x80;if(s->used>56){memset(s->block+s->used,0,64-s->used);sha_block(s,s->block);s->used=0;}memset(s->block+s->used,0,56-s->used);for(i=0;i<8;i++)s->block[63-i]=(BYTE)(bits>>(8*i));sha_block(s,s->block);for(i=0;i<8;i++){d[4*i]=(BYTE)(s->h[i]>>24);d[4*i+1]=(BYTE)(s->h[i]>>16);d[4*i+2]=(BYTE)(s->h[i]>>8);d[4*i+3]=(BYTE)s->h[i];}hex(d,32,out);}
static void hash_memory(const void *p,size_t n,char out[65]){Sha s;sha_init(&s);sha_update(&s,p,n);sha_final(&s,out);}

static BOOL fail(const char *code,DWORD error){if(!C.issue[0]){strcpy_s(C.issue,sizeof(C.issue),code);C.issue_error=error;}return FALSE;}

static BOOL native_room(uint64_t n){uint64_t used=C.tail?C.native_tail:C.native_work,cap=C.tail?C.native_tail_cap:C.native_work_cap;return n<=cap&&used<=cap-n;}
static BOOL native_take(uint64_t n){if(!native_room(n))return fail("NATIVE_ENTRY_LIMIT",ERROR_NOT_ENOUGH_QUOTA);if(C.tail)C.native_tail+=n;else C.native_work+=n;return TRUE;}
static double g2_s_manifest_collection_until;
static BOOL tick(LARGE_INTEGER*q){if(C.clocks+C.freq_calls>=C.clock_cap)return fail("CLOCK_VECTOR_LIMIT",ERROR_NOT_ENOUGH_QUOTA);if(!native_take(1))return FALSE;C.clocks++;if(!QueryPerformanceCounter(q))return fail("CLOCK_QUERY",0);C.last_qpc=(uint64_t)q->QuadPart;return TRUE;}
static double now(void){LARGE_INTEGER q;if(!tick(&q))return 1e100;return(double)q.QuadPart/(double)C.frequency.QuadPart;}
static Trace *start_call(Op op,DWORD read,DWORD write){Trace*t;LARGE_INTEGER q;DWORD source_read=op==O_READ?read:0;uint64_t count=C.tail?C.tail_calls:C.work_calls;DWORD cap=C.tail?C.tail_cap:C.work_cap;
 if(C.issue[0]&&!C.tail){C.last_error=ERROR_OPERATION_ABORTED;return NULL;}
 if(C.clocks+C.freq_calls+3>C.clock_cap){fail("CLOCK_OPERATION_RESERVE",ERROR_NOT_ENOUGH_QUOTA);return NULL;}if(!native_room(6)){C.last_error=ERROR_NOT_ENOUGH_QUOTA;fail("NATIVE_ENTRY_OPERATION_RESERVE",C.last_error);return NULL;}
 if(C.trace_count==TRACE_CAP||count>=cap||C.source_read_requests+source_read>C.read_cap||(C.tail?C.source_tail_read+source_read>C.tail_read_cap:C.source_work_read+source_read>C.work_read_cap)||C.write_requests+write+C.raw_reservation>C.write_cap){C.last_error=ERROR_NOT_ENOUGH_QUOTA;fail("ADMISSION_RESOURCE_LIMIT",C.last_error);return NULL;}
 {double sampled=now();
  if(sampled>C.deadline||(!C.tail&&g2_s_manifest_collection_until>0.0&&sampled>=g2_s_manifest_collection_until)){
   C.last_error=WAIT_TIMEOUT;fail("ADMISSION_DEADLINE",WAIT_TIMEOUT);return NULL;}}
 t=&C.trace[C.trace_count++];ZeroMemory(t,sizeof(*t));t->op=(uint16_t)op;t->tail=(uint8_t)C.tail;t->stage=1;t->read=read;t->write=write;
 if(!tick(&q)){C.uncertain=TRUE;return NULL;}t->before=(uint64_t)q.QuadPart;
 if(C.tail){C.tail_calls++;C.tail_read+=read;C.source_tail_read+=source_read;}else{C.work_calls++;C.work_read+=read;C.source_work_read+=source_read;}C.read_requests+=read;C.source_read_requests+=source_read;C.write_requests+=write;C.active=t;return t;
}
static BOOL primary_charge(void){if(!native_take(2)){C.uncertain=TRUE;return FALSE;}C.status_calls++;return TRUE;}
static DWORD capture_error(void){if(!native_take(1)){C.uncertain=TRUE;return ERROR_NOT_ENOUGH_QUOTA;}C.status_calls++;return GetLastError();}
static uint64_t end_call(uint64_t returned,DWORD error,DWORD transferred){Trace*t=C.active;LARGE_INTEGER q;t->returned=returned;t->error=error;t->transferred=transferred;t->stage=2;C.last_return=returned;C.last_error=error;if(tick(&q))t->after=(uint64_t)q.QuadPart;else C.uncertain=TRUE;return returned;}
#define CALL(OP,RD,WR,EXPR) (start_call((OP),(DWORD)(RD),(DWORD)(WR))&&primary_charge()?(SetLastError(0),C.last_return=(uint64_t)(ULONG_PTR)(EXPR),C.last_error=capture_error(),end_call(C.last_return,C.last_error,0)):0)
#define CALL_IO(OP,RD,WR,EXPR,N) (start_call((OP),(DWORD)(RD),(DWORD)(WR))&&primary_charge()?(SetLastError(0),C.last_return=(uint64_t)(ULONG_PTR)(EXPR),C.last_error=capture_error(),end_call(C.last_return,C.last_error,(N))):0)
#define CALL_IO_H(OP,RD,WR,H,EXPR,N) (start_call((OP),(DWORD)(RD),(DWORD)(WR))&&primary_charge()?(C.active->object=(uint64_t)(ULONG_PTR)(H),SetLastError(0),C.last_return=(uint64_t)(ULONG_PTR)(EXPR),C.last_error=capture_error(),end_call(C.last_return,C.last_error,(N))):0)
static HANDLE hold(HANDLE h,const char *kind){size_t i,slot=HANDLE_CAP;if(!h||h==INVALID_HANDLE_VALUE)return NULL;for(i=0;i<C.held_count;i++){if(!C.held[i].closed&&C.held[i].value==h){fail("DUPLICATE_LIVE_HANDLE",0);C.uncertain=TRUE;return h;}if(C.held[i].closed&&slot==HANDLE_CAP)slot=i;}if(slot==HANDLE_CAP){if(C.held_count>=HANDLE_CAP){fail("HANDLE_LEDGER_FULL",0);C.uncertain=TRUE;return h;}slot=C.held_count++;}ZeroMemory(&C.held[slot],sizeof(Held));C.held[slot].value=h;C.held[slot].kind=kind;C.live++;if(C.live>C.peak)C.peak=C.live;if(C.live>C.handle_cap){C.uncertain=TRUE;fail("DECLARED_HANDLE_PEAK",0);}return h;}
static BOOL close_held(HANDLE h){size_t i;if(!h||h==INVALID_HANDLE_VALUE)return TRUE;for(i=C.held_count;i>0;i--){Held*p=&C.held[i-1];if(p->value==h&&!p->closed){if(p->issued)return fail("CLOSE_RESULT_UNKNOWN_NO_RETRY",0);if(!start_call(O_CLOSE,0,0))return FALSE;C.active->object=(uint64_t)(ULONG_PTR)h;p->issued=1;if(!primary_charge())return FALSE;SetLastError(0);{BOOL ok=CloseHandle(h);DWORD error=capture_error();end_call((uint64_t)ok,error,0);if(!ok){C.uncertain=TRUE;return fail("CLOSE_UNKNOWN",error);}}p->closed=1;C.live--;return TRUE;}}return fail("HANDLE_NOT_OWNED",0);}
static BOOL free_local(void *p){HLOCAL result;DWORD error;if(!p)return TRUE;if(!start_call(O_FREE,0,0)||!primary_charge())return FALSE;SetLastError(0);result=LocalFree(p);error=capture_error();end_call((uint64_t)(ULONG_PTR)result,error,0);return result==NULL?TRUE:fail("LOCALFREE_UNKNOWN",error);}

static int hx(char c){if(c>='0'&&c<='9')return c-'0';if(c>='a'&&c<='f')return c-'a'+10;if(c>='A'&&c<='F')return c-'A'+10;return-1;}
static void ws(Json*j){while(j->pos<j->length&&(j->s[j->pos]==' '||j->s[j->pos]=='\t'||j->s[j->pos]=='\r'||j->s[j->pos]=='\n'))j->pos++;}
static int jvalue(Json*j,unsigned depth);
static int jstring(Json*j){size_t start;int id;if(j->pos>=j->length||j->s[j->pos++]!='"')return-1;start=j->pos;while(j->pos<j->length){unsigned char c=(unsigned char)j->s[j->pos++];if(c=='"'){if(j->count>=TOKEN_CAP)return-1;id=j->count++;j->tokens[id]=(Tok){JT_STRING,(int)start,(int)(j->pos-1),id+1};return id;}if(c<32||c>=128)return-1;if(c=='\\'){size_t k;if(j->pos>=j->length)return-1;c=(unsigned char)j->s[j->pos++];if(c=='u'){for(k=0;k<4;k++)if(j->pos>=j->length||hx(j->s[j->pos++])<0)return-1;}else if(!strchr("\"\\/bfnrt",c))return-1;}}return-1;}
static int jvalue(Json*j,unsigned depth){int id,child;char c;size_t start;if(depth>32)return-1;ws(j);if(j->pos>=j->length||j->count>=TOKEN_CAP)return-1;c=j->s[j->pos];if(c=='"')return jstring(j);id=j->count++;start=j->pos;j->tokens[id].start=(int)start;
 if(c=='{'||c=='['){BOOL object=c=='{';j->tokens[id].type=object?JT_OBJECT:JT_ARRAY;j->pos++;ws(j);if(j->pos<j->length&&j->s[j->pos]==(object?'}':']'))j->pos++;else{for(;;){ws(j);if(object){int key=jstring(j),previous;if(key<0)return-1;
 {int a;for(a=j->tokens[key].start;a<j->tokens[key].end;a++)if(j->s[a]=='\\')return-1;}
 for(previous=id+1;previous<key;previous=j->tokens[previous+1].next){int a=j->tokens[previous].end-j->tokens[previous].start,b=j->tokens[key].end-j->tokens[key].start;if(a==b&&!memcmp(j->s+j->tokens[previous].start,j->s+j->tokens[key].start,(size_t)a))return-1;}
 ws(j);if(j->pos>=j->length||j->s[j->pos++]!=':')return-1;}child=jvalue(j,depth+1);if(child<0)return-1;ws(j);if(j->pos>=j->length)return-1;c=j->s[j->pos++];if(c==(object?'}':']'))break;if(c!=',')return-1;}}
 }else if(c=='t'&&j->length-j->pos>=4&&!memcmp(j->s+j->pos,"true",4)){j->tokens[id].type=JT_TRUE;j->pos+=4;
 }else if(c=='f'&&j->length-j->pos>=5&&!memcmp(j->s+j->pos,"false",5)){j->tokens[id].type=JT_FALSE;j->pos+=5;
 }else if(c=='n'&&j->length-j->pos>=4&&!memcmp(j->s+j->pos,"null",4)){j->tokens[id].type=JT_NULL;j->pos+=4;
 }else{j->tokens[id].type=JT_NUMBER;if(c=='-')j->pos++;if(j->pos>=j->length)return-1;if(j->s[j->pos]=='0')j->pos++;else{if(j->s[j->pos]<'1'||j->s[j->pos]>'9')return-1;do{j->pos++;}while(j->pos<j->length&&j->s[j->pos]>='0'&&j->s[j->pos]<='9');}if(j->pos<j->length&&j->s[j->pos]=='.'){j->pos++;if(j->pos==j->length||j->s[j->pos]<'0'||j->s[j->pos]>'9')return-1;do{j->pos++;}while(j->pos<j->length&&j->s[j->pos]>='0'&&j->s[j->pos]<='9');}if(j->pos<j->length&&(j->s[j->pos]=='e'||j->s[j->pos]=='E')){j->pos++;if(j->pos<j->length&&(j->s[j->pos]=='+'||j->s[j->pos]=='-'))j->pos++;if(j->pos==j->length||j->s[j->pos]<'0'||j->s[j->pos]>'9')return-1;do{j->pos++;}while(j->pos<j->length&&j->s[j->pos]>='0'&&j->s[j->pos]<='9');}}
 j->tokens[id].end=(int)j->pos;j->tokens[id].next=j->count;return id;}
static BOOL parse(Json*j,const char*s,size_t n,Tok*t){ZeroMemory(j,sizeof(*j));j->s=s;j->length=n;j->tokens=t;if(n==0||n>=DOC_CAP||jvalue(j,0)!=0)return FALSE;ws(j);return j->pos==n;}
static BOOL ascii(Json*j,int id,char*out,size_t cap){size_t n,k;if(id<0||id>=j->count||j->tokens[id].type!=JT_STRING)return FALSE;n=(size_t)(j->tokens[id].end-j->tokens[id].start);if(n>=cap)return FALSE;for(k=0;k<n;k++){char c=j->s[j->tokens[id].start+(int)k];if(c=='\\'||(unsigned char)c<32||(unsigned char)c>=127)return FALSE;out[k]=c;}out[n]=0;return TRUE;}
static BOOL jeq(Json*j,int id,const char*s){char value[160];return ascii(j,id,value,sizeof(value))&&!strcmp(value,s);}
static int member(Json*j,int obj,const char*key){int p,found=-1;if(obj<0||j->tokens[obj].type!=JT_OBJECT)return-1;for(p=obj+1;p<j->tokens[obj].next;){int value=p+1;if(value>=j->count)return-1;if(jeq(j,p,key)){if(found>=0){fail("JSON_DUPLICATE_KEY",0);return-1;}found=value;}p=j->tokens[value].next;}return found;}
static BOOL integer(Json*j,int id,uint64_t *out){uint64_t n=0;int k;if(id<0||j->tokens[id].type!=JT_NUMBER)return FALSE;for(k=j->tokens[id].start;k<j->tokens[id].end;k++){unsigned d=(unsigned)(j->s[k]-'0');if(d>9||n>(UINT64_MAX-d)/10)return FALSE;n=n*10+d;}*out=n;return TRUE;}
static BOOL number_member(Json*j,int obj,const char*key,uint64_t*out){return integer(j,member(j,obj,key),out);}
static BOOL boolean_member(Json*j,int obj,const char*key){int id=member(j,obj,key);return id>=0&&j->tokens[id].type==JT_TRUE;}
static BOOL wide_string(Json*j,int id,wchar_t*out,size_t cap){size_t used=0;int p,end;if(id<0||j->tokens[id].type!=JT_STRING)return FALSE;p=j->tokens[id].start;end=j->tokens[id].end;while(p<end){unsigned c=(unsigned char)j->s[p++];if(c=='\\'){unsigned k;if(p==end)return FALSE;c=(unsigned char)j->s[p++];if(c=='u'){c=0;for(k=0;k<4;k++){int d;if(p==end||(d=hx(j->s[p++]))<0)return FALSE;c=(c<<4)|(unsigned)d;}}else if(c=='\\'||c=='/'||c=='"'){}else return FALSE;}if(c<32||used+1>=cap)return FALSE;out[used++]=(wchar_t)c;}out[used]=0;return TRUE;}
static BOOL legal_part(const wchar_t*p,size_t n){wchar_t name[12];size_t k=0;if(!n||p[n-1]==L'.'||p[n-1]==L' ')return FALSE;while(k<n&&p[k]!=L'.'&&k<11){name[k]=p[k];k++;}name[k]=0;if(!_wcsicmp(name,L"CON")||!_wcsicmp(name,L"PRN")||!_wcsicmp(name,L"AUX")||!_wcsicmp(name,L"NUL")||!_wcsicmp(name,L"CONIN$")||!_wcsicmp(name,L"CONOUT$")||!_wcsicmp(name,L"CLOCK$"))return FALSE;if(k==4&&(!_wcsnicmp(name,L"COM",3)||!_wcsnicmp(name,L"LPT",3))&&((name[3]>=L'0'&&name[3]<=L'9')||name[3]==0xb9||name[3]==0xb2||name[3]==0xb3))return FALSE;return TRUE;}
static BOOL safe_path(const wchar_t*p){const wchar_t*q,*part;if(!p||wcslen(p)<3||p[1]!=L':'||p[2]!=L'\\'||p[0]<L'A'||(p[0]>L'Z'&&p[0]<L'a')||p[0]>L'z')return FALSE;part=p+3;for(q=part;;q++){wchar_t c=*q;if(c==0||c==L'\\'){size_t n=(size_t)(q-part);if(n==0){if(!c&&part==p+3)return TRUE;return FALSE;}if(!legal_part(part,n))return FALSE;if(!c)break;part=q+1;}else if(c<32||wcschr(L"/:\"<>|?*",c))return FALSE;else if(c>=0xd800&&c<=0xdbff){if(q[1]<0xdc00||q[1]>0xdfff)return FALSE;q++;}else if(c>=0xdc00&&c<=0xdfff)return FALSE;}return TRUE;}
static BOOL beneath(const wchar_t*p,const wchar_t*root){size_t n=wcslen(root);return safe_path(p)&&_wcsnicmp(p,root,n)==0&&p[n]==L'\\';}
static BOOL join(wchar_t*out,const wchar_t*root,const wchar_t*leaf){return swprintf_s(out,PATH_CAP,L"%s\\%s",root,leaf)>0&&safe_path(out);}
static BOOL valid_digest(const char*s){size_t k;if(strlen(s)!=64)return FALSE;for(k=0;k<64;k++)if(hx(s[k])<0||(s[k]>='A'&&s[k]<='F'))return FALSE;return TRUE;}

static BOOL file_identity(HANDLE h,const wchar_t*path,Identity*out,BOOL directory){
 FILE_ID_INFO id={0};FILE_STANDARD_INFO standard={0};FILE_ATTRIBUTE_TAG_INFO attr={0};wchar_t final[PATH_CAP+4];DWORD n;
 if(!CALL(O_ID,sizeof(id),0,GetFileInformationByHandleEx(h,FileIdInfo,&id,sizeof(id))))return fail("FILE_ID",C.last_error);
 if(!CALL(O_STANDARD,sizeof(standard),0,GetFileInformationByHandleEx(h,FileStandardInfo,&standard,sizeof(standard))))return fail("FILE_STANDARD",C.last_error);
 if(!CALL(O_ATTRIBUTES,sizeof(attr),0,GetFileInformationByHandleEx(h,FileAttributeTagInfo,&attr,sizeof(attr))))return fail("FILE_ATTRIBUTES",C.last_error);
 n=(DWORD)CALL(O_PATH,sizeof(final),0,GetFinalPathNameByHandleW(h,final,PATH_CAP+4,FILE_NAME_NORMALIZED));
 if(n==0||n>=PATH_CAP+4||wcsncmp(final,L"\\\\?\\",4)||_wcsicmp(final+4,path)||standard.DeletePending||!!standard.Directory!=!!directory||(attr.FileAttributes&FILE_ATTRIBUTE_REPARSE_POINT))return fail("PHYSICAL_PATH_SHAPE",C.last_error);
 memcpy(out->id,&id,sizeof(out->id));out->bytes=standard.EndOfFile.QuadPart;out->links=standard.NumberOfLinks;out->attributes=attr.FileAttributes;return TRUE;
}
static HANDLE open_file(const wchar_t*path,DWORD access,DWORD share,DWORD disposition,BOOL directory,BOOL inherit,PSECURITY_DESCRIPTOR sd){SECURITY_ATTRIBUTES sa={sizeof(sa),sd,inherit};HANDLE h=(HANDLE)(ULONG_PTR)CALL(O_OPEN,0,0,CreateFileW(path,access,share,(sd||inherit)?&sa:NULL,disposition,FILE_FLAG_OPEN_REPARSE_POINT|(directory?FILE_FLAG_BACKUP_SEMANTICS:0),NULL));if(!h||h==INVALID_HANDLE_VALUE){fail("FILE_OPEN",C.last_error);return NULL;}return hold(h,"file");}
static void identity_text(const BYTE id[24],char out[49]){uint64_t volume;memcpy(&volume,id,8);sprintf_s(out,49,"%016llx",(unsigned long long)volume);hex(id+8,16,out+16);}
static BOOL same_file_end(HANDLE h,const Identity*expected){FILE_ID_INFO id={0};FILE_STANDARD_INFO s={0};if(!CALL(O_ID,sizeof(id),0,GetFileInformationByHandleEx(h,FileIdInfo,&id,sizeof(id)))||!CALL(O_STANDARD,sizeof(s),0,GetFileInformationByHandleEx(h,FileStandardInfo,&s,sizeof(s))))return fail("SOURCE_END_INFO",C.last_error);return(!memcmp(&id,expected->id,24)&&s.EndOfFile.QuadPart==expected->bytes&&!s.DeletePending&&!s.Directory)?TRUE:fail("SOURCE_CHANGED",0);}
static BOOL read_exact(HANDLE h,BYTE*out,DWORD n){DWORD got=0;if(!CALL_IO_H(O_READ,n,0,h,ReadFile(h,out,n,&got,NULL),got))return fail("READ_RESULT",C.last_error);return got==n?TRUE:fail("SHORT_READ",0);}
static BOOL hash_handle(HANDLE h,const Identity*id,char digest[65],char*body,size_t capacity){LONGLONG left=id->bytes;size_t used=0;Sha s;DWORD got=0;if(left<0||(uint64_t)left>SOURCE_CAP)return fail("SOURCE_SIZE",0);sha_init(&s);while(left){DWORD n=(DWORD)(left>HASH_CHUNK?HASH_CHUNK:left);if(!read_exact(h,C.hash_buffer,n))return FALSE;sha_update(&s,C.hash_buffer,n);if(body){if(used+n>=capacity)return fail("DOCUMENT_CAPACITY",0);memcpy(body+used,C.hash_buffer,n);used+=n;}left-=n;}if(!CALL_IO(O_READ,1,0,ReadFile(h,C.hash_buffer,1,&got,NULL),got)||got)return fail("SOURCE_EOF",C.last_error);if(!same_file_end(h,id))return FALSE;if(body)body[used]=0;sha_final(&s,digest);return TRUE;}
static BOOL create_descriptor(void){return CALL(O_SDDL,0,0,ConvertStringSecurityDescriptorToSecurityDescriptorW(PRIVATE_SD,1,&C.create_sd,NULL))?TRUE:fail("CONTROL_DESCRIPTOR",C.last_error);}
static BOOL acl_read_only(HANDLE h,BOOL require_protected,DWORD *mask){DWORD used=0;PSID owner=NULL;BOOL defaulted=FALSE,status=FALSE;SECURITY_DESCRIPTOR_CONTROL control=0;DWORD revision=0,granted=0,priv_len=1024;BYTE privileges[1024];GENERIC_MAPPING map={FILE_GENERIC_READ,FILE_GENERIC_WRITE,FILE_GENERIC_EXECUTE,FILE_ALL_ACCESS};
 if(!CALL(O_SECURITY,sizeof(C.security_buffer),0,GetKernelObjectSecurity(h,OWNER_SECURITY_INFORMATION|GROUP_SECURITY_INFORMATION|DACL_SECURITY_INFORMATION,C.security_buffer,sizeof(C.security_buffer),&used)))return fail("SOURCE_SECURITY",C.last_error);
 if(used>sizeof(C.security_buffer)||used<20)return fail("SOURCE_SD_WIDTH",0);
 if(!CALL(O_SD_OWNER,0,0,GetSecurityDescriptorOwner(C.security_buffer,&owner,&defaulted))||!CALL(O_SD_CONTROL,0,0,GetSecurityDescriptorControl(C.security_buffer,&control,&revision)))return fail("SOURCE_SD_FIELDS",C.last_error);
 if(require_protected&&!(control&SE_DACL_PROTECTED))return fail("CONTROL_DACL_PROTECTION",0);
 /* Protected controls require a BA or SYSTEM owner; source authority for
    Windows servicing files is verified through the bound source certificate. */
 if(require_protected){BYTE*sid=(BYTE*)owner;BYTE ba[]={1,2,0,0,0,0,0,5,32,0,0,0,32,2,0,0};BYTE sy[]={1,1,0,0,0,0,0,5,18,0,0,0};if(!owner||!((sid[0]==1&&sid[1]==2&&!memcmp(sid,ba,sizeof(ba)))||(sid[0]==1&&sid[1]==1&&!memcmp(sid,sy,sizeof(sy)))))return fail("CONTROL_OWNER_AUTHORITY",0);}
 if(!CALL(O_ACCESS,sizeof(privileges),0,AccessCheck(C.security_buffer,C.ordinary,MAXIMUM_ALLOWED,&map,(PPRIVILEGE_SET)privileges,&priv_len,&granted,&status)))return fail("ORDINARY_ACCESS_CHECK",C.last_error);
 if(!status||(granted&0x000d0156)||!(granted&FILE_READ_DATA))return fail("ORDINARY_SOURCE_WRITE_ACCESS",granted);if(mask)*mask=granted;return TRUE;
}
static Pin *pin_file(const wchar_t*path,uint64_t bytes,const char*expected,BOOL control,char*body,size_t cap){Pin*p;HANDLE h;if(C.pin_count==PIN_CAP||!safe_path(path)||!valid_digest(expected))return NULL;h=open_file(path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);if(!h)return NULL;p=&C.pins[C.pin_count++];ZeroMemory(p,sizeof(*p));p->handle=h;wcscpy_s(p->path,PATH_CAP,path);if(!file_identity(h,path,&p->identity,FALSE)||p->identity.bytes<0||(uint64_t)p->identity.bytes!=bytes||!acl_read_only(h,control,NULL)||!hash_handle(h,&p->identity,p->sha,body,cap)||strcmp(p->sha,expected)){fail("PIN_REFERENCE_MISMATCH",0);return NULL;}return p;}
static Pin *reference(Json*j,int ref,BOOL control,char*body,size_t cap){wchar_t path[PATH_CAP];char digest[65];uint64_t bytes;if(!wide_string(j,member(j,ref,"path"),path,PATH_CAP)||!ascii(j,member(j,ref,"sha256"),digest,sizeof(digest))||!number_member(j,ref,"bytes",&bytes))return NULL;return pin_file(path,bytes,digest,control,body,cap);}
static BOOL write_bytes(HANDLE h,const BYTE*p,DWORD n){DWORD done=0;if(!CALL_IO_H(O_WRITE,0,n,h,WriteFile(h,p,n,&done,NULL),done)||done!=n){C.uncertain=TRUE;return fail("WRITE_EFFECT_UNKNOWN",C.last_error);}C.returned_writes+=done;return TRUE;}
static BOOL publish(const wchar_t*path,const BYTE*raw,size_t n){HANDLE h;Identity first;char expected[65],observed[65];size_t pos=0;h=open_file(path,GENERIC_READ|GENERIC_WRITE|READ_CONTROL,FILE_SHARE_READ,CREATE_NEW,FALSE,FALSE,C.create_sd);if(!h)return FALSE;if(!file_identity(h,path,&first,FALSE)||first.bytes)return fail("PUBLICATION_NEW_EMPTY",0);while(pos<n){DWORD k=(DWORD)((n-pos)>8192?8192:n-pos);if(!write_bytes(h,raw+pos,k))return FALSE;pos+=k;}if(!CALL(O_FLUSH,0,0,FlushFileBuffers(h))||!close_held(h))return fail("PUBLICATION_SYNC_CLOSE",C.last_error);h=open_file(path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);if(!h)return FALSE;{Identity after;if(!file_identity(h,path,&after,FALSE)||memcmp(first.id,after.id,24)||(uint64_t)after.bytes!=n||!hash_handle(h,&after,observed,NULL,0))return fail("PUBLICATION_SAME_OBJECT",0);}hash_memory(raw,n,expected);if(strcmp(expected,observed))return fail("PUBLICATION_CONTENT",0);return close_held(h);}

/* The remaining routines are the standard token, Guardian, single-object
   stream and full supervised-attempt wiring specified in the frozen scope. */

static BOOL token_info(HANDLE token,TOKEN_INFORMATION_CLASS kind,void*out,DWORD size,DWORD*used){if(!CALL(O_TOKEN_INFO,size,0,GetTokenInformation(token,kind,out,size,used)))return fail("TOKEN_INFORMATION",C.last_error);return *used>0&&*used<=size?TRUE:fail("TOKEN_INFORMATION_WIDTH",0);}
static BOOL sid_text_bounded(PSID sid,const BYTE*base,size_t n,wchar_t*out,size_t cap){const BYTE*p=(BYTE*)sid;unsigned k,count;uint64_t authority=0;int used;if(!p||p<base||p>base+n||((size_t)(base+n-p))<8||p[0]!=1)return FALSE;count=p[1];if(count>15||(size_t)(base+n-p)<8+4*count)return FALSE;for(k=2;k<8;k++)authority=(authority<<8)|p[k];used=swprintf_s(out,cap,L"S-1-%llu",(unsigned long long)authority);if(used<0)return FALSE;for(k=0;k<count;k++){DWORD v;int z;memcpy(&v,p+8+4*k,4);z=swprintf_s(out+used,cap-(size_t)used,L"-%lu",v);if(z<0)return FALSE;used+=z;}return TRUE;}
static BOOL token_identity(HANDLE token,BOOL elevated,DWORD *integrity){BYTE b[512];DWORD used=0,type=0,elevation=0;wchar_t owner[128],label[128];TOKEN_USER*u=(TOKEN_USER*)b;
 if(!token_info(token,TokenType,&type,4,&used)||used!=4||type!=TokenPrimary||!token_info(token,TokenElevation,&elevation,4,&used)||used!=4||!!elevation!=!!elevated)return fail("ACTUAL_PRIMARY_ELEVATION",0);
 if(!token_info(token,TokenUser,b,sizeof(b),&used)||!sid_text_bounded(u->User.Sid,b,used,owner,128)||wcscmp(owner,OWNER_SID))return fail("ACTUAL_TOKEN_OWNER",0);
 if(!token_info(token,TokenIntegrityLevel,b,sizeof(b),&used)||!sid_text_bounded(((TOKEN_MANDATORY_LABEL*)b)->Label.Sid,b,used,label,128))return fail("ACTUAL_INTEGRITY",0);
 {wchar_t*last=wcsrchr(label,L'-');if(!last)return FALSE;*integrity=(DWORD)wcstoul(last+1,NULL,10);}C.last_token_type=type;C.last_token_elevation=elevation;return TRUE;
}
static BOOL prepare_authority(void){HANDLE original=NULL,linked=NULL,imp=NULL;TOKEN_LINKED_TOKEN info={0};DWORD used=0,integrity=0;BOOL ok=FALSE;
 if(!CALL(O_TOKEN_OPEN,0,0,OpenProcessToken((HANDLE)(LONG_PTR)-1,TOKEN_QUERY|TOKEN_DUPLICATE,&original)))return fail("ADMIN_PRIMARY_OPEN",C.last_error);hold(original,"admin_token");
 if(!token_identity(original,TRUE,&integrity)||integrity<SECURITY_MANDATORY_HIGH_RID)goto end;C.self_type=C.last_token_type;C.self_elevation=C.last_token_elevation;C.self_integrity=integrity;C.self_role_verified=TRUE;
 {FILETIME born={0},gone={0},kernel={0},user={0};DWORD count=PATH_CAP;C.self.pid=(DWORD)CALL(O_PID,4,0,GetProcessId((HANDLE)(LONG_PTR)-1));if(!C.self.pid||!CALL(O_TIMES,32,0,GetProcessTimes((HANDLE)(LONG_PTR)-1,&born,&gone,&kernel,&user))||!CALL(O_IMAGE,sizeof(C.self.image),0,QueryFullProcessImageNameW((HANDLE)(LONG_PTR)-1,0,C.self.image,&count))||count>=PATH_CAP||_wcsicmp(C.self.image,C.self_path))goto end;C.self.created=((uint64_t)born.dwHighDateTime<<32)|born.dwLowDateTime;}
 if(!CALL(O_TOKEN_LINK,sizeof(info),0,GetTokenInformation(original,TokenLinkedToken,&info,sizeof(info),&used)))goto end;
 linked=hold(info.LinkedToken,"linked_ordinary");
 {BYTE data[512];DWORD elevation=1;wchar_t label[128];if(!token_info(linked,TokenType,&C.linked_type,4,&used)||C.linked_type!=TokenImpersonation||!token_info(linked,TokenElevation,&elevation,4,&used)||elevation!=0||!token_info(linked,TokenImpersonationLevel,&C.linked_level,4,&used)||C.linked_level!=SecurityIdentification||!token_info(linked,TokenIntegrityLevel,data,sizeof(data),&used)||!sid_text_bounded(((TOKEN_MANDATORY_LABEL*)data)->Label.Sid,data,used,label,128)||wcscmp(label,L"S-1-16-8192"))goto end;C.peer_integrity_rid=SECURITY_MANDATORY_MEDIUM_RID;}
 if(!CALL(O_TOKEN_DUP,0,0,DuplicateTokenEx(linked,TOKEN_QUERY,NULL,SecurityIdentification,TokenImpersonation,&imp)))goto end;
 C.ordinary=hold(imp,"ordinary_access_and_peer_token");ok=TRUE;
end:
 if(linked&&!close_held(linked))ok=FALSE;if(original&&!close_held(original))ok=FALSE;
 return ok?TRUE:fail("ACTUAL_ADMIN_AND_ORDINARY_AUTHORITY",C.last_error);
}
#include "g2_token_restriction_flag_v1.h"

static BOOL make_lua(void){HANDLE original=NULL,filtered=NULL,token=NULL;PSID admin=NULL;SID_AND_ATTRIBUTES disabled;DWORD used=0,integrity=0;BYTE groups[4096],privs[256],logons[1024],defaults[1024];wchar_t sid[128],logon[128],sddl[512];PSECURITY_DESCRIPTOR sd=NULL;PACL acl=NULL;BOOL present=FALSE,defaulted=FALSE,ok=FALSE;DWORD i;LUID change;TOKEN_GROUPS*g=(TOKEN_GROUPS*)groups;TOKEN_PRIVILEGES*p=(TOKEN_PRIVILEGES*)privs;BOOL admin_found=FALSE;
 if(!CALL(O_TOKEN_OPEN,0,0,OpenProcessToken((HANDLE)(LONG_PTR)-1,TOKEN_QUERY|TOKEN_DUPLICATE,&original)))goto end;hold(original,"restriction_source");
 if(!CALL(O_SDDL,0,0,ConvertStringSidToSidW(L"S-1-5-32-544",&admin)))goto end;disabled.Sid=admin;disabled.Attributes=0;
 if(!CALL(O_TOKEN_RESTRICT,0,0,CreateRestrictedToken(original,DISABLE_MAX_PRIVILEGE|LUA_TOKEN,1,&disabled,0,NULL,0,NULL,&filtered)))goto end;hold(filtered,"filtered_primary");
 if(!CALL(O_TOKEN_DUP,0,0,DuplicateTokenEx(filtered,TOKEN_ALL_ACCESS,NULL,SecurityImpersonation,TokenPrimary,&token)))goto end;C.lua=hold(token,"ordinary_creation_primary");
 if(!token_identity(token,FALSE,&integrity)||integrity!=SECURITY_MANDATORY_HIGH_RID)goto end;C.integrity_rid=integrity;C.ordinary_elevation=0;
 {BOOL restrictions=FALSE;if(!g2_read_token_restriction(token,&restrictions,NULL)||!restrictions)goto end;}
 if(!token_info(token,TokenGroups,groups,sizeof(groups),&used)||g->GroupCount>128||used<offsetof(TOKEN_GROUPS,Groups)+(size_t)g->GroupCount*sizeof(SID_AND_ATTRIBUTES))goto end;
 for(i=0;i<g->GroupCount;i++){if(!sid_text_bounded(g->Groups[i].Sid,groups,used,sid,128))goto end;if(!wcscmp(sid,L"S-1-5-32-544")){admin_found=TRUE;if(!(g->Groups[i].Attributes&SE_GROUP_USE_FOR_DENY_ONLY)||(g->Groups[i].Attributes&SE_GROUP_ENABLED))goto end;}}
 if(!admin_found||!token_info(token,TokenPrivileges,privs,sizeof(privs),&used)||used<sizeof(TOKEN_PRIVILEGES)||p->PrivilegeCount!=1)goto end;
 if(!CALL(O_LOOKUP,sizeof(change),0,LookupPrivilegeValueW(NULL,SE_CHANGE_NOTIFY_NAME,&change))||memcmp(&change,&p->Privileges[0].Luid,sizeof(change))||!(p->Privileges[0].Attributes&SE_PRIVILEGE_ENABLED))goto end;
 if(!token_info(token,TokenLogonSid,logons,sizeof(logons),&used)||((TOKEN_GROUPS*)logons)->GroupCount!=1||!sid_text_bounded(((TOKEN_GROUPS*)logons)->Groups[0].Sid,logons,used,logon,128))goto end;
 if(swprintf_s(sddl,512,L"D:(A;;GA;;;%s)(A;;GA;;;SY)(A;;GRGX;;;%s)",OWNER_SID,logon)<0)goto end;
 if(!CALL(O_SDDL,0,0,ConvertStringSecurityDescriptorToSecurityDescriptorW(sddl,1,&sd,NULL))||!CALL(O_SD_DACL,0,0,GetSecurityDescriptorDacl(sd,&present,&acl,&defaulted))||!present||!acl||acl->AclSize>256)goto end;
 {TOKEN_DEFAULT_DACL value;BYTE expected[256];WORD length=acl->AclSize;value.DefaultDacl=acl;memcpy(expected,acl,length);if(!CALL(O_TOKEN_DEFAULT,0,0,SetTokenInformation(token,TokenDefaultDacl,&value,sizeof(value)))||!token_info(token,TokenDefaultDacl,defaults,sizeof(defaults),&used))goto end;
  {PACL returned=((TOKEN_DEFAULT_DACL*)defaults)->DefaultDacl;const BYTE*q=(BYTE*)returned;if(q<defaults||q+length>defaults+used||returned->AclSize!=length||memcmp(q,expected,length))goto end;}}
 ok=TRUE;
end:
 if(sd&&!free_local(sd))ok=FALSE;if(admin&&!free_local(admin))ok=FALSE;if(filtered&&!close_held(filtered))ok=FALSE;if(original&&!close_held(original))ok=FALSE;
 return ok?TRUE:fail("ACTUAL_LUA_PRIMARY_PREREQUISITE",C.last_error);
}
static BOOL make_medium_comparison(void){HANDLE primary=NULL,imp=NULL;DWORD used=0,integrity=0;BOOL ok=FALSE;struct {TOKEN_MANDATORY_LABEL label;BYTE sid[12];} m;
 if(!CALL(O_TOKEN_DUP,0,0,DuplicateTokenEx(C.lua,TOKEN_ALL_ACCESS,NULL,SecurityImpersonation,TokenPrimary,&primary)))goto end;hold(primary,"owned_LUA_medium_primary_copy");
 ZeroMemory(&m,sizeof(m));m.sid[0]=1;m.sid[1]=1;m.sid[7]=16;m.sid[9]=32;m.label.Label.Sid=m.sid;m.label.Label.Attributes=SE_GROUP_INTEGRITY;
 if(!CALL(O_TOKEN_INTEGRITY,0,0,SetTokenInformation(primary,TokenIntegrityLevel,&m,(DWORD)sizeof(m)))||!token_identity(primary,FALSE,&integrity)||integrity!=SECURITY_MANDATORY_MEDIUM_RID)goto end;C.comparison_integrity=integrity;
 if(!CALL(O_TOKEN_DUP,0,0,DuplicateTokenEx(primary,TOKEN_QUERY|TOKEN_IMPERSONATE,NULL,SecurityImpersonation,TokenImpersonation,&imp)))goto end;C.peer=hold(imp,"derived_own_LUA_medium_comparison");
 if(!token_info(imp,TokenType,&C.comparison_type,4,&used)||C.comparison_type!=TokenImpersonation||!token_info(imp,TokenImpersonationLevel,&C.comparison_level,4,&used)||C.comparison_level!=SecurityImpersonation)goto end;ok=TRUE;
end:if(primary&&!close_held(primary))ok=FALSE;return ok?TRUE:fail("OWN_MEDIUM_COMPARISON_PREREQUISITE",C.last_error);}
static BOOL guardian(void){HANDLE privilege=NULL;TOKEN_PRIVILEGES enabled,previous;DWORD size=0;BOOL changed=FALSE,ok=FALSE;JOBOBJECT_EXTENDED_LIMIT_INFORMATION info,actual;DWORD returned=0;
 ZeroMemory(&enabled,sizeof(enabled));ZeroMemory(&previous,sizeof(previous));
 C.guardian=hold((HANDLE)(ULONG_PTR)CALL(O_JOB_CREATE,0,0,CreateJobObjectW(NULL,NULL)),"external_guardian_G");if(!C.guardian)return fail("GUARDIAN_CREATE",C.last_error);
 if(!CALL(O_TOKEN_OPEN,0,0,OpenProcessToken((HANDLE)(LONG_PTR)-1,TOKEN_QUERY|TOKEN_ADJUST_PRIVILEGES,&privilege)))goto end;hold(privilege,"own_quota_privilege");
 enabled.PrivilegeCount=1;enabled.Privileges[0].Attributes=SE_PRIVILEGE_ENABLED;
 if(!CALL(O_LOOKUP,sizeof(LUID),0,LookupPrivilegeValueW(NULL,SE_INC_BASE_PRIORITY_NAME,&enabled.Privileges[0].Luid)))goto end;
 if(!CALL(O_PRIVILEGE,sizeof(previous),0,AdjustTokenPrivileges(privilege,FALSE,&enabled,sizeof(previous),&previous,&size))||C.last_error!=ERROR_SUCCESS)goto end;changed=TRUE;
 ZeroMemory(&info,sizeof(info));ZeroMemory(&actual,sizeof(actual));info.BasicLimitInformation.LimitFlags=JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE|JOB_OBJECT_LIMIT_ACTIVE_PROCESS|JOB_OBJECT_LIMIT_PROCESS_MEMORY|JOB_OBJECT_LIMIT_JOB_MEMORY|JOB_OBJECT_LIMIT_WORKINGSET;
 info.BasicLimitInformation.ActiveProcessLimit=4;info.BasicLimitInformation.MinimumWorkingSetSize=C.ws_min;info.BasicLimitInformation.MaximumWorkingSetSize=C.ws_max;info.ProcessMemoryLimit=C.commit_process;info.JobMemoryLimit=C.commit_tree;memcpy(C.guard_submitted,&info,sizeof(info));
 if(!CALL(O_JOB_SET,0,0,SetInformationJobObject(C.guardian,JobObjectExtendedLimitInformation,&info,sizeof(info)))||!CALL(O_JOB_QUERY,sizeof(actual),0,QueryInformationJobObject(C.guardian,JobObjectExtendedLimitInformation,&actual,sizeof(actual),&returned)))goto end;
 memcpy(C.guard_observed,&actual,sizeof(actual));if(returned!=sizeof(actual)||actual.BasicLimitInformation.LimitFlags!=info.BasicLimitInformation.LimitFlags||actual.BasicLimitInformation.ActiveProcessLimit!=4||actual.BasicLimitInformation.MinimumWorkingSetSize!=C.ws_min||actual.BasicLimitInformation.MaximumWorkingSetSize!=C.ws_max||actual.ProcessMemoryLimit!=C.commit_process||actual.JobMemoryLimit!=C.commit_tree)goto end;C.guard_verified=TRUE;ok=TRUE;
end:
 if(changed){if(!CALL(O_PRIVILEGE,0,0,AdjustTokenPrivileges(privilege,FALSE,&previous,0,NULL,NULL))||C.last_error!=ERROR_SUCCESS)ok=FALSE;}
 if(privilege&&!close_held(privilege))ok=FALSE;return ok?TRUE:fail("GUARDIAN_EXACT_LIMITS_OR_RESTORE",C.last_error);
}
static BOOL guardian_account(void){JOBOBJECT_BASIC_AND_IO_ACCOUNTING_INFORMATION a={0};DWORD n=0,index=(DWORD)C.trace_count;
 C.guardian_io_latest_ok=FALSE;if(!C.guardian)return FALSE;
 if(!CALL(O_JOB_QUERY,sizeof(a),0,QueryInformationJobObject(C.guardian,JobObjectBasicAndIoAccountingInformation,&a,sizeof(a),&n))||n!=sizeof(a))return fail("GUARDIAN_ACCOUNT",C.last_error);
 memcpy(C.guard_account,&a.BasicInfo,sizeof(a.BasicInfo));C.guardian_total=a.BasicInfo.TotalProcesses;C.guardian_active=a.BasicInfo.ActiveProcesses;
 C.guardian_io=a.IoInfo;C.guardian_io_trace_index=index;C.guardian_io_captured=TRUE;C.guardian_io_latest_ok=TRUE;return TRUE;}
static BOOL stop_guardian(void){if(!C.guardian||C.stop_issued)return C.stop_issued;C.stop_issued=TRUE;return CALL(O_JOB_STOP,0,0,TerminateJobObject(C.guardian,125))?TRUE:fail("GUARDIAN_STOP_RETURN_UNKNOWN",C.last_error);}
static BOOL sink_create(Sink*s,const wchar_t*path,DWORD cap){DWORD flags=0;ZeroMemory(s,sizeof(*s));wcscpy_s(s->path,PATH_CAP,path);s->cap=cap;s->lock.Offset=cap;
 s->guard=open_file(path,GENERIC_READ|GENERIC_WRITE|READ_CONTROL,FILE_SHARE_READ|FILE_SHARE_WRITE,CREATE_NEW,FALSE,FALSE,C.create_sd);if(!s->guard)return FALSE;
 if(!file_identity(s->guard,path,&s->initial,FALSE)||s->initial.bytes||s->initial.links!=1||!acl_read_only(s->guard,TRUE,&s->ordinary_mask))return fail("RAW_ORIGINAL_AUTHORITY",0);
 if(!CALL(O_LOCK,0,0,LockFileEx(s->guard,LOCKFILE_EXCLUSIVE_LOCK|LOCKFILE_FAIL_IMMEDIATELY,0,1,0,&s->lock)))return fail("RAW_CAP_LOCK",C.last_error);s->locked=TRUE;
 s->writer=open_file(path,FILE_APPEND_DATA|SYNCHRONIZE|READ_CONTROL|FILE_READ_ATTRIBUTES,FILE_SHARE_READ|FILE_SHARE_WRITE,OPEN_EXISTING,FALSE,TRUE,C.create_sd);if(!s->writer)return FALSE;
 {Identity writer;if(!file_identity(s->writer,path,&writer,FALSE)||memcmp(&writer,&s->initial,sizeof(writer)))return fail("RAW_SAME_WRITER_OBJECT",0);}
 if(!CALL(O_HANDLE_INFO,4,0,GetHandleInformation(s->writer,&flags))||!(flags&HANDLE_FLAG_INHERIT))return fail("RAW_INHERIT_FLAG",C.last_error);
 if(C.raw_reservation+cap+C.write_requests>C.write_cap)return fail("RAW_RESERVATION",0);C.raw_reservation+=cap;return TRUE;
}
static BOOL sink_finalize(Sink*s,BOOL all_writers_terminal){HANDLE reader;char digest[65];if(!s->guard)return TRUE;if(!all_writers_terminal)return fail("RAW_WRITER_TERMINAL_UNKNOWN",0);if(s->writer&&!close_held(s->writer))return FALSE;s->writer=NULL;
 if(!s->locked||!file_identity(s->guard,s->path,&s->final_id,FALSE)||memcmp(s->initial.id,s->final_id.id,24)||s->final_id.bytes<0||(uint64_t)s->final_id.bytes>s->cap)return fail("RAW_FINAL_ID_OR_CAP",0);
 if(!CALL(O_UNLOCK,0,0,UnlockFileEx(s->guard,0,1,0,&s->lock)))return fail("RAW_UNLOCK_UNKNOWN",C.last_error);s->locked=FALSE;
 if(!CALL(O_FLUSH,0,0,FlushFileBuffers(s->guard))||!close_held(s->guard))return fail("RAW_SYNC_CLOSE",C.last_error);s->guard=NULL;
 reader=open_file(s->path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);if(!reader)return FALSE;
 {Identity id;if(!file_identity(reader,s->path,&id,FALSE)||memcmp(&id,&s->final_id,sizeof(id))||!hash_handle(reader,&id,digest,NULL,0)||!close_held(reader))return fail("RAW_INDEPENDENT_SAME_OBJECT",0);}
 strcpy_s(s->sha,sizeof(s->sha),digest);s->eof=TRUE;s->finalized=TRUE;return TRUE;
}
static uint64_t ft64(FILETIME t){return((uint64_t)t.dwHighDateTime<<32)|t.dwLowDateTime;}
static BOOL process_identity(HANDLE h,ProcessIdentity*id,BOOL final){FILETIME create={0},exit={0},kernel={0},user={0};DWORD n=PATH_CAP,pid=(DWORD)CALL(O_PID,4,0,GetProcessId(h));if(!pid)return fail("ORIGINAL_PROCESS_ID",C.last_error);if(!CALL(O_TIMES,32,0,GetProcessTimes(h,&create,&exit,&kernel,&user)))return fail("ORIGINAL_PROCESS_TIMES",C.last_error);if(final){if(pid!=id->pid||ft64(create)!=id->created||!ft64(exit))return fail("ORIGINAL_PROCESS_TERMINAL_ID",0);id->exited=ft64(exit);id->terminal=TRUE;}else{ZeroMemory(id,sizeof(*id));id->pid=pid;id->created=ft64(create);if(!CALL(O_IMAGE,sizeof(id->image),0,QueryFullProcessImageNameW(h,0,id->image,&n))||n>=PATH_CAP||_wcsicmp(id->image,PYTHON_PATH))return fail("ORIGINAL_PROCESS_IMAGE",C.last_error);}return TRUE;}
static BOOL object_high_label(HANDLE object,BYTE*out,DWORD*length){DWORD used=0,offset;WORD control,size,count;size_t p;unsigned i;BOOL found=FALSE;if(!CALL(O_SECURITY,256,0,GetKernelObjectSecurity(object,LABEL_SECURITY_INFORMATION,(PSECURITY_DESCRIPTOR)out,256,&used))||used<20||used>256)return fail("ACTUAL_OBJECT_LABEL_READ",C.last_error);memcpy(&control,out+2,2);memcpy(&offset,out+12,4);if(!(control&SE_SELF_RELATIVE)||!(control&SE_SACL_PRESENT)||offset>used||used-offset<8)return fail("ACTUAL_OBJECT_SACL_SHAPE",0);memcpy(&size,out+offset+2,2);memcpy(&count,out+offset+4,2);if(size<8||size>used-offset||count>8)return fail("ACTUAL_OBJECT_SACL_BOUND",0);p=offset+8;for(i=0;i<count;i++){WORD n;DWORD mask,rid;if(p+4>offset+size)return FALSE;memcpy(&n,out+p+2,2);if(n<4||p+n>offset+size)return FALSE;if(out[p]==SYSTEM_MANDATORY_LABEL_ACE_TYPE){if(found||n<20)return fail("ACTUAL_OBJECT_LABEL_ACE",0);memcpy(&mask,out+p+4,4);memcpy(&rid,out+p+16,4);if(!(mask&SYSTEM_MANDATORY_LABEL_NO_WRITE_UP)||out[p+8]!=1||out[p+9]!=1||memcmp(out+p+10,"\0\0\0\0\0\x10",6)||rid!=SECURITY_MANDATORY_HIGH_RID)return fail("ACTUAL_OBJECT_HIGH_NO_WRITE_UP",0);found=TRUE;}p+=n;}*length=used;return found?TRUE:fail("ACTUAL_OBJECT_LABEL_MISSING",0);}
static BOOL peer_probe(void){HANDLE p=NULL,t=NULL;BOOL impersonated=FALSE,ok=TRUE;DWORD pe=0,te=0;unsigned i;static const DWORD pm[]={PROCESS_VM_WRITE,PROCESS_VM_OPERATION,PROCESS_CREATE_THREAD,WRITE_DAC};static const DWORD tm[]={THREAD_SET_CONTEXT,THREAD_SET_INFORMATION,WRITE_DAC};
 if(!object_high_label(C.process,C.process_label,&C.process_label_bytes)||!object_high_label(C.thread,C.thread_label,&C.thread_label_bytes))return FALSE;
 if(!CALL(O_IMPERSONATE,0,0,SetThreadToken(NULL,C.peer)))return fail("PEER_IMPERSONATION",C.last_error);impersonated=TRUE;
 for(i=0;i<4;i++){p=(HANDLE)(ULONG_PTR)CALL(O_PEER_OPEN_PROCESS,0,0,OpenProcess(pm[i],FALSE,C.child.pid));pe=C.last_error;C.peer_process_errors[i]=pe;if(p){hold(p,"unexpected_peer_process_access");if(!close_held(p))ok=FALSE;}if(p||pe!=ERROR_ACCESS_DENIED)ok=FALSE;}
 for(i=0;i<3;i++){t=(HANDLE)(ULONG_PTR)CALL(O_PEER_OPEN_THREAD,0,0,OpenThread(tm[i],FALSE,C.original_thread_id));te=C.last_error;C.peer_thread_errors[i]=te;if(t){hold(t,"unexpected_peer_thread_access");if(!close_held(t))ok=FALSE;}if(t||te!=ERROR_ACCESS_DENIED)ok=FALSE;}
 C.peer_process_error=pe;C.peer_thread_error=te;p=t=NULL;
 if(impersonated&&!CALL(O_REVERT,0,0,RevertToSelf())){C.uncertain=TRUE;return fail("PEER_REVERT_UNKNOWN",C.last_error);}if(p&&!close_held(p))ok=FALSE;if(t&&!close_held(t))ok=FALSE;
 return ok?TRUE:fail("ACTUAL_MEDIUM_PEER_WRITE_ACCESS",0);
}

static BOOL set_and_verify_ws(HANDLE process,SIZE_T minimum,SIZE_T maximum,WorkingSetWitness*out){
 ZeroMemory(out,sizeof(*out));
 if(!CALL(O_WORKING_SET_SET,0,0,SetProcessWorkingSetSizeEx(process,minimum,maximum,QUOTA_LIMITS_HARDWS_MAX_ENABLE)))return fail("HARD_WS_SET",C.last_error);
 if(!CALL(O_WORKING_SET_GET,2*sizeof(SIZE_T)+sizeof(DWORD),0,GetProcessWorkingSetSizeEx(process,&out->minimum,&out->maximum,&out->flags)))return fail("HARD_WS_READBACK",C.last_error);
 if(out->minimum!=minimum||out->maximum!=maximum||!(out->flags&QUOTA_LIMITS_HARDWS_MAX_ENABLE)||(out->flags&QUOTA_LIMITS_HARDWS_MAX_DISABLE))return fail("HARD_WS_EFFECTIVE_STATE",0);
 out->verified=TRUE;return TRUE;
}
static BOOL root_decimal(const wchar_t*s,uint64_t*out){uint64_t n=0;size_t i,len=wcslen(s);if(!len||len>20)return FALSE;for(i=0;i<len;i++){unsigned d=(unsigned)(s[i]-L'0');if(d>9||n>(UINT64_MAX-d)/10)return FALSE;n=n*10+d;}if(!n||n==UINT64_MAX)return FALSE;*out=n;return TRUE;}
static BOOL root_arguments(int argc,wchar_t**argv){uint64_t parent,job,pid,born;
 if(argc!=12||wcscmp(argv[4],L"--root-parent")||wcscmp(argv[6],L"--root-job")||wcscmp(argv[8],L"--root-pid")||wcscmp(argv[10],L"--root-created")||!root_decimal(argv[5],&parent)||!root_decimal(argv[7],&job)||!root_decimal(argv[9],&pid)||pid>MAXDWORD||!root_decimal(argv[11],&born)||parent==job)return fail("ROOT_BINDING_ARGUMENTS",0);
 RB.parent=hold((HANDLE)(ULONG_PTR)parent,"inherited_ROOT_query_wait");RB.job=hold((HANDLE)(ULONG_PTR)job,"inherited_Y_query_wait");RB.expected_pid=(DWORD)pid;RB.expected_created=born;return RB.parent&&RB.job;
}
static BOOL root_query_handle(HANDLE h,DWORD expected,DWORD*out){BYTE basic[56];ULONG used=0;DWORD flags=0;
 ZeroMemory(basic,sizeof(basic));
 if((LONG)CALL(O_ROOT_OBJECT,sizeof(basic),0,NtQueryObject(h,0,basic,sizeof(basic),&used))!=0||used!=sizeof(basic))return fail("ROOT_HANDLE_ACCESS_QUERY",C.last_error);
 memcpy(out,basic+4,sizeof(DWORD));if(*out!=expected)return fail("ROOT_HANDLE_NOT_QUERY_ONLY",0);
 if(!CALL(O_HANDLE_INFO,sizeof(flags),0,GetHandleInformation(h,&flags))||!(flags&HANDLE_FLAG_INHERIT)||!CALL(O_INHERIT,0,0,SetHandleInformation(h,HANDLE_FLAG_INHERIT,0))||!CALL(O_HANDLE_INFO,sizeof(flags),0,GetHandleInformation(h,&flags))||(flags&HANDLE_FLAG_INHERIT))return fail("ROOT_HANDLE_INHERITANCE_CLEAR",C.last_error);
 return TRUE;
}
/* The caller owns an independently acquired observer process original.
 * The pipe server PID identifies its creator, not exclusive ownership of the
 * server handle. Protected source and no-duplicate custody remain separate. */
#define G2_RECEIPT_SERVER_PID ((Op)(O_LAST + 75))
static BOOL supervisor_bind_receipt_sender(HANDLE reader, HANDLE observer)
{
    FILETIME born = {0}, ended = {0}, kernel = {0}, user = {0};
    ULONG server_pid = 0;
    DWORD access = 0, actual_pid;
    ZeroMemory(&g2_receipt_sender, sizeof(g2_receipt_sender));
    if (!reader || reader == INVALID_HANDLE_VALUE || !observer || observer == INVALID_HANDLE_VALUE ||
        !RB.verified || !RB.parent ||
        !root_query_handle(observer, PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE, &access))
        return fail("S_RECEIPT_SENDER_HANDLE", C.last_error);
    actual_pid = (DWORD)CALL(O_PID, sizeof(DWORD), 0, GetProcessId(observer));
    if (!actual_pid || actual_pid == RB.expected_pid || actual_pid == C.self.pid ||
        !CALL(O_TIMES, 32, 0, GetProcessTimes(observer, &born, &ended, &kernel, &user)) ||
        !ft64(born) || ft64(ended) || ft64(born) > RB.expected_created ||
        (DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(observer, 0)) != WAIT_TIMEOUT ||
        !CALL(G2_RECEIPT_SERVER_PID, sizeof(server_pid), 0, GetNamedPipeServerProcessId(reader, &server_pid)) ||
        server_pid != actual_pid || C.issue[0] || C.uncertain)
        return fail("S_RECEIPT_SENDER_ORIGINAL_MISMATCH", C.last_error);
    g2_receipt_sender.original = observer;
    g2_receipt_sender.reader = reader;
    g2_receipt_sender.pid = actual_pid;
    g2_receipt_sender.created = ft64(born);
    g2_receipt_sender.verified = TRUE;
    return TRUE;
}

/* Wire existing receipt binding; writer qualification remains independent and closed. */
static BOOL supervisor_attach_receipt_argv(int argc, wchar_t **argv, HANDLE *reader_out)
{
    uint64_t reader_value=0,observer_value=0; DWORD flags=0;
    HANDLE reader,observer;
    *reader_out=NULL;
    if(argc!=46||wcscmp(argv[42],L"--receipt-reader")||wcscmp(argv[44],L"--receipt-observer")||
       !root_decimal(argv[43],&reader_value)||!root_decimal(argv[45],&observer_value)||
       reader_value==observer_value||reader_value==(uint64_t)(ULONG_PTR)RB.parent||reader_value==(uint64_t)(ULONG_PTR)RB.job||
       observer_value==(uint64_t)(ULONG_PTR)RB.parent||observer_value==(uint64_t)(ULONG_PTR)RB.job)
        return fail("S_RECEIPT_ARGUMENTS",0);
    reader=hold((HANDLE)(ULONG_PTR)reader_value,"inherited_receipt_reader");
    observer=hold((HANDLE)(ULONG_PTR)observer_value,"inherited_receipt_observer");
    if(!reader||!observer||C.issue[0]||C.uncertain||
       !CALL(O_HANDLE_INFO,sizeof(flags),0,GetHandleInformation(reader,&flags))||!(flags&HANDLE_FLAG_INHERIT)||
       !CALL(O_INHERIT,0,0,SetHandleInformation(reader,HANDLE_FLAG_INHERIT,0))||
       !CALL(O_HANDLE_INFO,sizeof(flags),0,GetHandleInformation(reader,&flags))||(flags&HANDLE_FLAG_INHERIT)||
       !supervisor_bind_receipt_sender(reader,observer))
        return fail("S_RECEIPT_BINDING",C.last_error);
    *reader_out=reader;
    return TRUE;
}

#include "g2_external_raw_grants_v1.h"
#include "g2_deferred_receipt_publication_v1.h"
static BOOL deferred_receipt;
static G2RawGrant external_p_lanes[2];
static G2ExternalRawSnapshot external_p_snapshots[2];

static BOOL root_binding_admit(void){FILETIME born={0},gone={0},kernel={0},user={0};DWORD length=PATH_CAP,exit_code=0,used=0;HANDLE token=NULL,source=NULL;wchar_t expected[PATH_CAP];char id[49],wanted[49];uint64_t bytes;JOBOBJECT_EXTENDED_LIMIT_INFORMATION limits;JOBOBJECT_BASIC_ACCOUNTING_INFORMATION accounting;
 if(!root_query_handle(RB.parent,PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE,&RB.parent_access)||!root_query_handle(RB.job,JOB_OBJECT_QUERY|SYNCHRONIZE,&RB.job_access))return FALSE;
 RB.original.pid=(DWORD)CALL(O_PID,sizeof(DWORD),0,GetProcessId(RB.parent));
 if(RB.original.pid!=RB.expected_pid||!CALL(O_TIMES,32,0,GetProcessTimes(RB.parent,&born,&gone,&kernel,&user))||ft64(born)!=RB.expected_created||ft64(gone))return fail("ROOT_ORIGINAL_PARENT_ID",C.last_error);RB.original.created=ft64(born);
 if(!CALL(O_IMAGE,sizeof(RB.original.image),0,QueryFullProcessImageNameW(RB.parent,0,RB.original.image,&length))||length>=PATH_CAP||_wcsicmp(RB.original.image,L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_outer_entry_v654.exe"))return fail("ROOT_ORIGINAL_PARENT_IMAGE",C.last_error);
 if(CALL(O_WAIT,0,0,WaitForSingleObject(RB.parent,0))!=WAIT_TIMEOUT||!CALL(O_EXIT,sizeof(exit_code),0,GetExitCodeProcess(RB.parent,&exit_code))||exit_code!=STILL_ACTIVE)return fail("ROOT_PARENT_NOT_LIVE",C.last_error);
 if(!CALL(O_TOKEN_OPEN,0,0,OpenProcessToken(RB.parent,TOKEN_QUERY,&token)))return fail("ROOT_PRIMARY_QUERY",C.last_error);hold(token,"ROOT_primary_query");
 if(!token_identity(token,TRUE,&RB.root_integrity)||RB.root_integrity<SECURITY_MANDATORY_HIGH_RID||!close_held(token))return fail("ROOT_ACTUAL_PRIMARY",0);
 {int r=member(&C.mj,0,"root_entry");if(!wide_string(&C.mj,member(&C.mj,r,"path"),expected,PATH_CAP)||_wcsicmp(expected,RB.original.image)||!number_member(&C.mj,r,"bytes",&bytes)||!ascii(&C.mj,member(&C.mj,r,"sha256"),RB.expected_sha,65)||!valid_digest(RB.expected_sha)||!ascii(&C.mj,member(&C.mj,0,"root_immutable_file_id"),wanted,49))return fail("ROOT_PROTECTED_CODE_REFERENCE",0);}
 source=open_file(expected,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);
 if(!source||!file_identity(source,expected,&RB.source,FALSE)||RB.source.bytes<0||(uint64_t)RB.source.bytes!=bytes||!acl_read_only(source,TRUE,NULL))return fail("ROOT_PROTECTED_CODE_ID_AUTHORITY",C.last_error);
 identity_text(RB.source.id,id);if(strcmp(id,wanted))return fail("ROOT_PUBLISHER_ID_BINDING",0);
 ZeroMemory(&limits,sizeof(limits));ZeroMemory(&accounting,sizeof(accounting));
 if(!CALL(O_JOB_QUERY,sizeof(limits),0,QueryInformationJobObject(RB.job,JobObjectExtendedLimitInformation,&limits,sizeof(limits),&used))||used!=sizeof(limits))return fail("ROOT_Y_LIMIT_QUERY",C.last_error);
 memcpy(RB.limits,&limits,sizeof(limits));
 if(limits.BasicLimitInformation.LimitFlags!=(JOB_OBJECT_LIMIT_ACTIVE_PROCESS|JOB_OBJECT_LIMIT_PROCESS_MEMORY|JOB_OBJECT_LIMIT_JOB_MEMORY|JOB_OBJECT_LIMIT_WORKINGSET)||limits.BasicLimitInformation.ActiveProcessLimit!=6||limits.BasicLimitInformation.MinimumWorkingSetSize!=204800||limits.BasicLimitInformation.MaximumWorkingSetSize!=67108864||limits.ProcessMemoryLimit!=134217728||limits.JobMemoryLimit!=805306368)return fail("ROOT_Y_EXACT_LIMITS",0);
 if(!CALL(O_JOB_MEMBER,sizeof(BOOL),0,IsProcessInJob(RB.parent,RB.job,&RB.root_member))||!RB.root_member||!CALL(O_JOB_MEMBER,sizeof(BOOL),0,IsProcessInJob((HANDLE)(LONG_PTR)-1,RB.job,&RB.self_member))||!RB.self_member)return fail("ROOT_Y_SAME_JOB",C.last_error);
 if(!CALL(O_JOB_QUERY,sizeof(accounting),0,QueryInformationJobObject(RB.job,JobObjectBasicAccountingInformation,&accounting,sizeof(accounting),&used))||used!=sizeof(accounting)||accounting.TotalProcesses!=2||accounting.ActiveProcesses!=2)return fail("ROOT_Y_BIRTH_ACTORS",C.last_error);memcpy(RB.accounting,&accounting,sizeof(accounting));
 if(!CALL(O_WORKING_SET_GET,2*sizeof(SIZE_T)+sizeof(DWORD),0,GetProcessWorkingSetSizeEx((HANDLE)(LONG_PTR)-1,&RB.self_ws.minimum,&RB.self_ws.maximum,&RB.self_ws.flags))||RB.self_ws.minimum!=204800||RB.self_ws.maximum!=67108864||!(RB.self_ws.flags&QUOTA_LIMITS_HARDWS_MAX_ENABLE)||(RB.self_ws.flags&QUOTA_LIMITS_HARDWS_MAX_DISABLE))return fail("ROOT_S_HARD_WS_BINDING",C.last_error);RB.self_ws.verified=TRUE;
 RB.verified=TRUE;return TRUE;
}
static void appendf(const char*format,...);
static void wide_json(const wchar_t*s);
static void root_binding_json(void){char id[49],limits[289],account[97];identity_text(RB.source.id,id);hex(RB.limits,144,limits);hex(RB.accounting,48,account);
 appendf("\"ROOT_binding\":{\"inspect_only\":%s,\"verified\":%s,\"parent_handle\":\"%llu\",\"job_handle\":\"%llu\",\"parent_access\":%lu,\"job_access\":%lu,\"pid\":%lu,\"created\":\"%llu\",\"integrity\":%lu,\"image\":",RB.inspect?"true":"false",RB.verified?"true":"false",(unsigned long long)(ULONG_PTR)RB.parent,(unsigned long long)(ULONG_PTR)RB.job,RB.parent_access,RB.job_access,RB.original.pid,(unsigned long long)RB.original.created,RB.root_integrity);wide_json(RB.original.image);
 appendf(",\"source_identity\":\"%s\",\"publisher_sha256_expected\":\"%s\",\"body_hashed_by_S\":false,\"Root_body_hash_by_Root_required\":true,\"Root_member\":%s,\"S_member\":%s,\"Y_limits_hex\":\"%s\",\"Y_accounting_hex\":\"%s\",\"S_hard_ws\":[%llu,%llu,%lu,%s],\"P_hard_ws\":[%llu,%llu,%lu,%s]},",id,RB.expected_sha,RB.root_member?"true":"false",RB.self_member?"true":"false",limits,account,(unsigned long long)RB.self_ws.minimum,(unsigned long long)RB.self_ws.maximum,RB.self_ws.flags,RB.self_ws.verified?"true":"false",(unsigned long long)RB.P_ws.minimum,(unsigned long long)RB.P_ws.maximum,RB.P_ws.flags,RB.P_ws.verified?"true":"false");
}

static BOOL create_child(wchar_t*command){SIZE_T bytes=0;STARTUPINFOEXW si;HANDLE inherited[3],jobs[1];SECURITY_ATTRIBUTES sa={sizeof(sa),NULL,TRUE};BOOL member_g=FALSE;HANDLE token=NULL;DWORD integrity=0;
 if(!CALL(O_PIPE,0,0,CreatePipe(&C.stdin_read,&C.stdin_write,&sa,4096)))return fail("STDIN_PIPE",C.last_error);hold(C.stdin_read,"stdin_child");hold(C.stdin_write,"stdin_parent");
 if(!CALL(O_INHERIT,0,0,SetHandleInformation(C.stdin_write,HANDLE_FLAG_INHERIT,0)))return fail("STDIN_INHERITANCE",C.last_error);
 if(CALL(O_ATTRIBUTE_SIZE,sizeof(bytes),0,InitializeProcThreadAttributeList(NULL,2,0,&bytes))||C.last_error!=ERROR_INSUFFICIENT_BUFFER||bytes==0||bytes>sizeof(attribute_storage))return fail("ATTRIBUTE_SIZE",C.last_error);
 if(!CALL(O_ATTRIBUTE_INIT,0,0,InitializeProcThreadAttributeList((LPPROC_THREAD_ATTRIBUTE_LIST)attribute_storage,2,0,&bytes)))return fail("ATTRIBUTE_INIT",C.last_error);C.attributes_initialized=TRUE;
 inherited[0]=C.stdin_read;inherited[1]=C.sinks[0].writer;inherited[2]=C.sinks[1].writer;jobs[0]=C.guardian;
 if(!CALL(O_ATTRIBUTE_UPDATE,0,0,UpdateProcThreadAttribute((LPPROC_THREAD_ATTRIBUTE_LIST)attribute_storage,0,PROC_THREAD_ATTRIBUTE_HANDLE_LIST,inherited,sizeof(inherited),NULL,NULL))||!CALL(O_ATTRIBUTE_UPDATE,0,0,UpdateProcThreadAttribute((LPPROC_THREAD_ATTRIBUTE_LIST)attribute_storage,0,PROC_THREAD_ATTRIBUTE_JOB_LIST,jobs,sizeof(jobs),NULL,NULL)))return fail("BIRTH_ATTRIBUTE_BINDING",C.last_error);
 ZeroMemory(&si,sizeof(si));si.StartupInfo.cb=sizeof(si);si.StartupInfo.dwFlags=STARTF_USESTDHANDLES;si.StartupInfo.hStdInput=inherited[0];si.StartupInfo.hStdOutput=inherited[1];si.StartupInfo.hStdError=inherited[2];si.lpAttributeList=(LPPROC_THREAD_ATTRIBUTE_LIST)attribute_storage;ZeroMemory(&C.pi,sizeof(C.pi));
 {wchar_t environment[]=L"SystemRoot=C:\\Windows\0WINDIR=C:\\Windows\0\0";
 creation_returned=(BOOL)CALL(O_CREATE,0,0,(C.create_issued=TRUE,CreateProcessAsUserW(C.lua,PYTHON_PATH,command,NULL,NULL,TRUE,CREATE_SUSPENDED|DETACHED_PROCESS|EXTENDED_STARTUPINFO_PRESENT|CREATE_UNICODE_ENVIRONMENT,environment,PROJECT_PATH,&si.StartupInfo,&C.pi)));creation_result_known=C.create_issued;creation_error=C.last_error;
 if(!creation_returned){if(C.create_issued)C.uncertain=TRUE;return fail("CREATE_RETURN_OR_OWNERSHIP_UNKNOWN",C.last_error);}}
 C.process=hold(C.pi.hProcess,"original_P");C.thread=hold(C.pi.hThread,"original_P_thread");
 C.original_thread_id=(DWORD)CALL(O_TID,4,0,GetThreadId(C.thread));if(!C.original_thread_id||C.original_thread_id!=C.pi.dwThreadId)return fail("ORIGINAL_MAIN_THREAD_ID",C.last_error);
 if(!process_identity(C.process,&C.child,FALSE)||C.child.pid!=C.pi.dwProcessId||!CALL(O_JOB_MEMBER,4,0,IsProcessInJob(C.process,C.guardian,&member_g))||!member_g)return fail("BIRTH_GUARDIAN_MEMBERSHIP",C.last_error);
 if(!CALL(O_TOKEN_OPEN,0,0,OpenProcessToken(C.process,TOKEN_QUERY,&token)))return fail("CHILD_PRIMARY_QUERY",C.last_error);hold(token,"child_primary_query");
 {BOOL restricted=FALSE;if(!token_identity(token,FALSE,&integrity)||integrity!=C.integrity_rid||!g2_read_token_restriction(token,&restricted,NULL)||!restricted){close_held(token);return fail("CHILD_ACTUAL_PRIMARY",0);}}C.child_type=C.last_token_type;C.child_elevation=C.last_token_elevation;if(!close_held(token))return FALSE;
 if(!set_and_verify_ws(C.process,C.ws_min,C.ws_max,&RB.P_ws))return FALSE;
 return peer_probe();
}
static BOOL resume_child(void){if(!close_held(C.stdin_read)||!close_held(C.stdin_write)||!close_held(C.sinks[0].writer)||!close_held(C.sinks[1].writer))return FALSE;C.stdin_read=C.stdin_write=NULL;C.sinks[0].writer=C.sinks[1].writer=NULL;
 if(C.resumed)return fail("RESUME_ALREADY_ISSUED",0);if(CALL(O_RESUME,0,0,ResumeThread(C.thread))!=1)return fail("RESUME_COUNT_UNKNOWN",C.last_error);C.resumed=TRUE;if(!close_held(C.thread))return FALSE;C.thread=NULL;return TRUE;}
#include "../g2_bounded_native_wait_v1.h"

static BOOL wait_terminal(DWORD milliseconds,double cutoff){DWORD wait=g2_wait_original_until(C.process,cutoff,milliseconds);if(wait==WAIT_TIMEOUT)return FALSE;if(wait!=WAIT_OBJECT_0){fail("ORIGINAL_WAIT_UNKNOWN",C.last_error);C.uncertain=TRUE;return FALSE;}if(!CALL(O_EXIT,4,0,GetExitCodeProcess(C.process,&C.child.exit)))return fail("ORIGINAL_EXIT_QUERY_UNKNOWN",C.last_error);if(C.child.exit==STILL_ACTIVE)return fail("ORIGINAL_EXIT_STILL_ACTIVE_AFTER_SIGNAL",0);if(!process_identity(C.process,&C.child,TRUE))return FALSE;
 {PROCESS_MEMORY_COUNTERS_EX m;ZeroMemory(&m,sizeof(m));m.cb=sizeof(m);if(!CALL(O_MEMORY,sizeof(m),0,K32GetProcessMemoryInfo(C.process,(PROCESS_MEMORY_COUNTERS*)&m,sizeof(m))))return fail("ORIGINAL_LIFETIME_MEMORY",C.last_error);C.peak_working=m.PeakWorkingSetSize;C.peak_commit=m.PeakPagefileUsage;C.P_memory_sampled=TRUE;}return TRUE;}
static void appendf(const char*format,...){va_list ap;int n;if(C.report_overflow)return;va_start(ap,format);n=vsnprintf(C.report+C.report_used,sizeof(C.report)-C.report_used,format,ap);va_end(ap);if(n<0||(size_t)n>=sizeof(C.report)-C.report_used){C.report_overflow=TRUE;return;}C.report_used+=(size_t)n;}
static void string_json(const char*s){const unsigned char*p=(const unsigned char*)s;appendf("\"");while(*p){unsigned c=*p++;if(c=='"'||c=='\\')appendf("\\%c",c);else if(c<32||c>=128)appendf("\\u%04x",c);else appendf("%c",c);}appendf("\"");}
static void wide_json(const wchar_t*s){size_t n=0,i;
 if(!s){C.uncertain=TRUE;fail("NATIVE_WIDE_OUTPUT_NULL",ERROR_INVALID_DATA);appendf("{\"state\":\"UNKNOWN_NATIVE_TEXT\",\"raw_available\":false}");return;}
 while(n<PATH_CAP&&s[n])n++;
 if(n==PATH_CAP){char raw[PATH_CAP*sizeof(wchar_t)*2+1];hex((const BYTE*)s,PATH_CAP*sizeof(wchar_t),raw);C.uncertain=TRUE;fail("NATIVE_WIDE_OUTPUT_UNTERMINATED",ERROR_INVALID_DATA);appendf("{\"state\":\"UNKNOWN_UNTERMINATED_UTF16\",\"capacity_units\":%u,\"raw_utf16le_hex\":\"%s\"}",(unsigned)PATH_CAP,raw);return;}
 appendf("\"");for(i=0;i<n;i++){unsigned c=(unsigned)s[i];if(c=='"'||c=='\\')appendf("\\%c",c);else if(c<32||c>=127)appendf("\\u%04x",c);else appendf("%c",c);}appendf("\"");
}
static void trace_json(void){size_t i;appendf("\"call_columns\":[\"api\",\"tail\",\"stage\",\"read_request\",\"write_request\",\"raw_return\",\"last_error\",\"transferred\",\"qpc_before\",\"qpc_after\",\"object\"],\"calls\":[");for(i=0;i<C.trace_count;i++){Trace*t=&C.trace[i];if(i)appendf(",");appendf("[%u,%u,%u,%lu,%lu,\"%llu\",%lu,%lu,\"%llu\",\"%llu\",\"%llu\"]",t->op,t->tail,t->stage,t->read,t->write,(unsigned long long)t->returned,t->error,t->transferred,(unsigned long long)t->before,(unsigned long long)t->after,(unsigned long long)t->object);}appendf("],\"api_names\":[");for(i=0;i<sizeof(op_names)/sizeof(op_names[0]);i++){if(i)appendf(",");string_json(op_names[i]);}appendf("]");}

static BOOL anchor_chain(const wchar_t*path){wchar_t part[PATH_CAP];size_t i,n=wcslen(path);for(i=3;i<=n;i++){HANDLE h;Identity id;if(i!=3&&i!=n&&path[i]!=L'\\')continue;if(i>=PATH_CAP||C.anchor_count>=24)return fail("ANCHOR_CHAIN_BOUND",0);memcpy(part,path,i*sizeof(wchar_t));part[i]=0;
 h=open_file(part,FILE_READ_ATTRIBUTES|READ_CONTROL,FILE_SHARE_READ|FILE_SHARE_WRITE,OPEN_EXISTING,TRUE,FALSE,NULL);if(!h||!file_identity(h,part,&id,TRUE))return FALSE;C.anchors[C.anchor_count++]=h;}return TRUE;}
static BOOL root_prepare(BOOL component){wchar_t parent[PATH_CAP],*slash;HANDLE root;Identity id;wcscpy_s(parent,PATH_CAP,C.root);slash=wcsrchr(parent,L'\\');if(!slash||!beneath(C.root,RESEARCH_PATH))return fail("CONTROL_ROOT_SCOPE",0);*slash=0;if(!anchor_chain(parent))return FALSE;
 if(component){SECURITY_ATTRIBUTES sa={sizeof(sa),C.create_sd,FALSE};if(!CALL(O_MKDIR,0,0,CreateDirectoryW(C.root,&sa)))return fail("COMPONENT_ROOT_CREATE_NEW",C.last_error);}
 root=open_file(C.root,FILE_READ_ATTRIBUTES|READ_CONTROL|FILE_LIST_DIRECTORY,FILE_SHARE_READ|FILE_SHARE_WRITE,OPEN_EXISTING,TRUE,FALSE,NULL);if(!root||!file_identity(root,C.root,&id,TRUE)||!acl_read_only(root,TRUE,NULL))return FALSE;C.root_ready=TRUE;return TRUE;
}
static BOOL load_manifest(const wchar_t*path,const char*digest){HANDLE h;Pin*p;Identity id;if(!safe_path(path)||!beneath(path,RESEARCH_PATH)||!valid_digest(digest))return fail("MANIFEST_ARGUMENT_SCOPE",0);h=open_file(path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);if(!h)return FALSE;
 if(!file_identity(h,path,&id,FALSE)||id.bytes<1||id.bytes>=DOC_CAP||!acl_read_only(h,TRUE,NULL)||C.pin_count==PIN_CAP)return fail("MANIFEST_AUTHORITY_OR_BOUND",0);
 p=&C.pins[C.pin_count++];p->handle=h;p->identity=id;wcscpy_s(p->path,PATH_CAP,path);
 if(!hash_handle(h,&id,p->sha,C.manifest,sizeof(C.manifest))||strcmp(p->sha,digest)||!parse(&C.mj,C.manifest,(size_t)id.bytes,C.mt))return fail("MANIFEST_DIGEST_OR_JSON",0);
 wcscpy_s(C.manifest_path,PATH_CAP,path);strcpy_s(C.manifest_sha,sizeof(C.manifest_sha),digest);C.manifest_authenticated=TRUE;return TRUE;
}
#include "../g2_manifest_qpc_window_v1.h"

static BOOL configure(void){uint64_t n;int limits=member(&C.mj,0,"external_limits"),r2=member(&C.mj,limits,"R2"),r6=member(&C.mj,limits,"R6");
 if(!jeq(&C.mj,member(&C.mj,r2,"read_bytes_metric"),"READFILE_INPUT_REQUESTED_BYTES_V1")||!jeq(&C.mj,member(&C.mj,r2,"metadata_cost_dimension"),"R2_API_CALLS_AND_R3_BUFFERS"))return fail("EXPLICIT_READ_DIMENSIONS_REQUIRED",0);
 if(!number_member(&C.mj,r2,"work_calls",&n)||!n||n>TRACE_CAP)return fail("EXTERNAL_WORK_CALLS",0);C.work_cap=(DWORD)n;
 if(!number_member(&C.mj,r2,"tail_calls",&n)||n<2||n>TRACE_CAP||n+C.work_cap>TRACE_CAP)return fail("EXTERNAL_TAIL_CALLS",0);C.tail_cap=(DWORD)n-1;
 {uint64_t a,b;if(!number_member(&C.mj,r2,"work_read_bytes",&a)||!number_member(&C.mj,r2,"tail_read_bytes",&b)||a>SOURCE_CAP||b>SOURCE_CAP-a)return fail("EXTERNAL_READ_LIMIT",0);C.read_cap=a+b;C.work_read_cap=a;C.tail_read_cap=b;}
 if(!number_member(&C.mj,r6,"write_bytes",&n)||!n||n>PAYLOAD_CAP)return fail("EXTERNAL_PAYLOAD_LIMIT",0);C.write_cap=n;
 if(C.work_calls>C.work_cap||C.source_read_requests>C.read_cap||C.write_requests>C.write_cap)return fail("BOOTSTRAP_IMPORT_EXCEEDS_EXTERNAL_LIMIT",0);
 if(!number_member(&C.mj,r2,"work_native_calls",&n)||!n||n>1000000||C.native_work>n)return fail("NATIVE_WORK_ALLOCATION",0);C.native_work_cap=n;
 if(!number_member(&C.mj,r2,"tail_native_calls",&n)||n<2||n>1000000||C.native_tail>n)return fail("NATIVE_TAIL_ALLOCATION",0);C.native_tail_cap=n-1;custody_reserved=TRUE;
 {int r1=member(&C.mj,limits,"R1"),r3=member(&C.mj,limits,"R3");if(!number_member(&C.mj,r1,"clock_reads_per_process",&n)||!n||n>40000||C.clocks+C.freq_calls>n)return fail("CLOCK_ALLOCATION",0);C.clock_cap=(DWORD)n;if(!number_member(&C.mj,r3,"handles",&n)||!n||n>HANDLE_CAP||C.live>n)return fail("HANDLE_ALLOCATION",0);C.handle_cap=(DWORD)n;if(!number_member(&C.mj,r3,"named_bytes",&n)||n<NATIVE_STORAGE_BYTES+1048576)return fail("STATIC_STORAGE_AND_STACK_ALLOCATION",0);}

 if(!number_member(&C.mj,0,"working_set_min_bytes",&n)||!n)return fail("WS_MIN",0);C.ws_min=(SIZE_T)n;
 if(!number_member(&C.mj,0,"working_set_max_bytes",&n)||n<C.ws_min)return fail("WS_MAX",0);C.ws_max=(SIZE_T)n;
 if(!number_member(&C.mj,0,"guard_process_commit_bytes",&n)||!n)return fail("COMMIT_PROCESS",0);C.commit_process=(SIZE_T)n;
 if(!number_member(&C.mj,0,"guard_job_commit_bytes",&n)||n<C.commit_process)return fail("COMMIT_TREE",0);C.commit_tree=(SIZE_T)n;
 if(!number_member(&C.mj,0,"outer_stdout_cap",&n)||n>PAYLOAD_CAP)return fail("STDOUT_CAP",0);C.stdout_cap=(DWORD)n;
 if(!number_member(&C.mj,0,"outer_stderr_cap",&n)||n>PAYLOAD_CAP)return fail("STDERR_CAP",0);C.stderr_cap=(DWORD)n;
 if((uint64_t)C.stdout_cap+C.stderr_cap>C.write_cap)return fail("RAW_RESERVATION_SUM",0);
 if(!wide_string(&C.mj,member(&C.mj,0,"control_root"),C.root,PATH_CAP)||!beneath(C.root,RESEARCH_PATH))return fail("CONTROL_ROOT_ARGUMENT",0);
 if(!number_member(&C.mj,0,"runs",&n)||n!=1||!number_member(&C.mj,0,"automatic_reruns",&n)||n!=0)return fail("ONE_ATTEMPT_SCOPE",0);
 return TRUE;
}
static BOOL common_sources(void){Pin*self,*python;wchar_t path[PATH_CAP];
 if(!wide_string(&C.mj,member(&C.mj,member(&C.mj,0,"supervisor"),"path"),path,PATH_CAP)||_wcsicmp(path,C.self_path)||!beneath(path,CODE_PATH))return fail("EXACT_SELF_SOURCE_PATH",0);
 self=reference(&C.mj,member(&C.mj,0,"supervisor"),TRUE,NULL,0);if(!self)return fail("SELF_PHYSICAL_SOURCE",0);strcpy_s(C.self_sha,sizeof(C.self_sha),self->sha);
 if(!wide_string(&C.mj,member(&C.mj,member(&C.mj,0,"python"),"path"),path,PATH_CAP)||_wcsicmp(path,PYTHON_PATH))return fail("EXACT_INTERPRETER_PATH",0);
 python=reference(&C.mj,member(&C.mj,0,"python"),TRUE,NULL,0);if(!python||strcmp(python->sha,"50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"))return fail("EXACT_INTERPRETER_SOURCE",0);return TRUE;
}
static BOOL capture_images(BOOL require_pinned){HMODULE modules[96];DWORD needed=0,i;C.image_count=0;
 if(!CALL(O_MODULES,sizeof(modules),0,K32EnumProcessModulesEx((HANDLE)(LONG_PTR)-1,modules,sizeof(modules),&needed,LIST_MODULES_ALL))||needed>sizeof(modules)||needed%sizeof(HMODULE))return fail("ACTUAL_IMAGE_SET_BOUND",C.last_error);
 for(i=0;i<needed/sizeof(HMODULE);i++){Pin*image=&C.images[C.image_count];HANDLE file;DWORD n;size_t k;BOOL matched=FALSE;ZeroMemory(image,sizeof(*image));n=(DWORD)CALL(O_MODULE_NAME,sizeof(image->path),0,K32GetModuleFileNameExW((HANDLE)(LONG_PTR)-1,modules[i],image->path,PATH_CAP));if(!n||n>=PATH_CAP)return fail("ACTUAL_IMAGE_PATH",C.last_error);
 file=open_file(image->path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ|FILE_SHARE_WRITE,OPEN_EXISTING,FALSE,FALSE,NULL);if(!file||!file_identity(file,image->path,&image->identity,FALSE)||!close_held(file))return FALSE;C.image_count++;
 for(k=0;k<C.pin_count;k++)if(!_wcsicmp(image->path,C.pins[k].path)&&!memcmp(image->identity.id,C.pins[k].identity.id,24)&&image->identity.bytes==C.pins[k].identity.bytes){matched=TRUE;strcpy_s(image->sha,65,C.pins[k].sha);break;}
 if(require_pinned){size_t previous;for(previous=0;previous+1<C.image_count;previous++)if(!_wcsicmp(image->path,C.images[previous].path))return fail("ACTUAL_SUPERVISOR_IMAGE_DUPLICATE_PATH",0);}
 if(require_pinned&&!matched)return fail("ACTUAL_SUPERVISOR_IMAGE_WITHOUT_SOURCE_PIN",0);
 }return TRUE;
}
static BOOL doc(Json*j,int ref){Pin*p=reference(j,ref,TRUE,C.document,sizeof(C.document));return p&&parse(&C.dj,C.document,(size_t)p->identity.bytes,C.dt)?TRUE:fail("PROTECTED_DOCUMENT",0);}
static BOOL serialized_same(Json*a,int ai,Json*b,int bi){int an,bn;if(ai<0||bi<0)return FALSE;an=a->tokens[ai].end-a->tokens[ai].start;bn=b->tokens[bi].end-b->tokens[bi].start;return an==bn&&!memcmp(a->s+a->tokens[ai].start,b->s+b->tokens[bi].start,(size_t)an);}
static int nth(Json*j,int array,unsigned n){int p;if(array<0||j->tokens[array].type!=JT_ARRAY)return-1;p=array+1;while(n--){if(p>=j->tokens[array].next)return-1;p=j->tokens[p].next;}return p<j->tokens[array].next?p:-1;}
static BOOL source_namespace(void){
 static const wchar_t*const paths[]={L"D:\\",CODE_PATH,L"D:\\G2-CC02-FormalHostCode-V1\\G2_PY312_MINZIP_V1",L"D:\\G2-CC02-FormalHostCode-V1\\G2_PY312_MINZIP_V1\\DLLs",L"C:\\",L"C:\\Windows",L"C:\\Windows\\System32"};size_t i;
 for(i=0;i<sizeof(paths)/sizeof(paths[0]);i++){NamespacePin*p;if(namespace_count>=8)return fail("SOURCE_NAMESPACE_VECTOR",0);p=&namespace_pins[namespace_count];wcscpy_s(p->path,PATH_CAP,paths[i]);p->handle=open_file(paths[i],FILE_LIST_DIRECTORY|FILE_READ_ATTRIBUTES|READ_CONTROL,FILE_SHARE_READ|FILE_SHARE_WRITE,OPEN_EXISTING,TRUE,FALSE,NULL);if(!p->handle||!file_identity(p->handle,paths[i],&p->id,TRUE))return FALSE;
  if(i!=0&&i!=4&&!acl_read_only(p->handle,i<4,&p->ordinary_mask))return FALSE;namespace_count++;
 }return TRUE;
}
/* Issuer digest reuse is conditional on independently qualified custody.
   An inherited metadata handle alone is never authority for the digest. */
static Pin *g2_s_reuse_provider(size_t slot, const wchar_t *path, const char *digest, uint64_t bytes)
{
    Identity identity;
    char id[49];
    HANDLE handle;
    Pin *pin;
    size_t i, pin_index;
    BOOL held = FALSE;
    if (!g2_s_provider_bound || !g2_s_issuer_actual_verified)
        { fail("S_PROVIDER_ISSUER_UNQUALIFIED", 0); return NULL; }
    if (slot >= G2_FORMAL_PROVIDER_COUNT || _wcsicmp(path, g2_formal_providers[slot].path) ||
        bytes != g2_formal_providers[slot].bytes || strcmp(digest, g2_formal_providers[slot].sha256) ||
        C.pin_count >= PIN_CAP || C.pin_count >= _countof(g2_s_reused_pins))
        { fail("S_PROVIDER_REFERENCE_MISMATCH", 0); return NULL; }
    handle = g2_root_providers.handles[2 * slot];
    for (i = 0; i < C.held_count; ++i)
        if (!C.held[i].closed && C.held[i].value == handle) { held = TRUE; break; }
    if (!held || !file_identity(handle, path, &identity, FALSE))
        { fail("S_PROVIDER_HANDLE_UNAVAILABLE", 0); return NULL; }
    identity_text(identity.id, id);
    if (strcmp(id, g2_formal_providers[slot].id) || identity.bytes < 0 ||
        (uint64_t)identity.bytes != bytes || !acl_read_only(handle, FALSE, NULL) ||
        !same_file_end(handle, &identity))
        { fail("S_PROVIDER_ID_OR_ACL", 0); return NULL; }
    pin_index = C.pin_count;
    pin = &C.pins[pin_index]; ZeroMemory(pin, sizeof(*pin));
    pin->handle = handle; pin->identity = identity;
    wcscpy_s(pin->path, PATH_CAP, path); strcpy_s(pin->sha, sizeof(pin->sha), digest);
    g2_s_reused_pins[pin_index] = 1; ++C.pin_count;
    return pin;
}

static Pin*catalog_reference(Json*j,int r){wchar_t path[PATH_CAP];char digest[65];uint64_t bytes;BOOL data=FALSE;HANDLE h;Pin*p;
 if(!wide_string(j,member(j,r,"path"),path,PATH_CAP)||!ascii(j,member(j,r,"sha256"),digest,65)||!number_member(j,r,"bytes",&bytes))return NULL;
 if(C.formal){size_t slot;for(slot=0;slot<G2_FORMAL_PROVIDER_COUNT;slot++)
  if(!_wcsicmp(path,g2_formal_providers[slot].path))return g2_s_reuse_provider(slot,path,digest,bytes);}
 if(!_wcsicmp(path,L"D:\\\u6bd5\u4e1a\u8bbe\u8ba1\\research_g2_dsat_implementation\\2026-11-18_r61\\R61_CC01_DECISION_RECORD.json")&&bytes==8792&&!strcmp(digest,"073acf19fef7ea98ae655cb0ff191597bdeddb13fce8c3bafda92b22eefe9824"))data=TRUE;
 if(!_wcsicmp(path,L"C:\\Users\\a1887\\.codex\\attachments\\2ef5dfc9-9c38-4ebf-8dab-cc4d78d7f0eb\\\u5df2\u7c98\u8d34\u7684\u6587\u672c.txt")&&bytes==24555&&!strcmp(digest,"866c30950d8f97577c036d7a7911d94ed8b74d9e9694c0b75ff14b1e89abf607"))data=TRUE;
 if(!data)return reference(j,r,FALSE,NULL,0);
 if(C.pin_count==PIN_CAP||!valid_digest(digest))return NULL;
 h=open_file(path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);if(!h)return NULL;
 p=&C.pins[C.pin_count++];ZeroMemory(p,sizeof(*p));p->handle=h;wcscpy_s(p->path,PATH_CAP,path);
 if(!file_identity(h,path,&p->identity,FALSE)||p->identity.bytes<0||(uint64_t)p->identity.bytes!=bytes||!hash_handle(h,&p->identity,p->sha,NULL,0)||strcmp(p->sha,digest))return NULL;
 {HANDLE attempt=(HANDLE)(ULONG_PTR)CALL(O_OPEN,0,0,CreateFileW(path,GENERIC_WRITE,FILE_SHARE_READ|FILE_SHARE_WRITE,NULL,OPEN_EXISTING,FILE_FLAG_OPEN_REPARSE_POINT,NULL));DWORD error=C.last_error;if(attempt&&attempt!=INVALID_HANDLE_VALUE){hold(attempt,"unexpected_data_write_open");close_held(attempt);fail("DATA_LEASE_WRITE_EXCLUSION_FAILED",0);return NULL;}if(error!=ERROR_SHARING_VIOLATION){fail("DATA_LEASE_WRITE_PROBE_UNKNOWN",error);return NULL;}}
 data_lease_count++;return p;
}
static BOOL inspect_catalog(void){int refs,r;Pin*program;
 if(!boolean_member(&C.mj,0,"origin_inspection_authorized")||!jeq(&C.mj,member(&C.mj,0,"origin_component"),"FIXED_G4_CATALOG_NO_P_V1"))return fail("FIXED_SOURCE_COMPONENT_AUTHORITY",0);
 if(!source_namespace())return FALSE;
 program=reference(&C.mj,member(&C.mj,0,"program"),TRUE,NULL,0);if(!program||strcmp(program->sha,"7668a341d4ac3e6b716e8877342e809217a053cce5542d64848f205926529c63"))return fail("SOURCE_COMPONENT_FIXED_P14",0);
 if(!doc(&C.mj,member(&C.mj,0,"joint_proof")))return FALSE;
 refs=member(&C.dj,0,"physical_source_refs");if(refs<0||C.dj.tokens[refs].type!=JT_ARRAY)return fail("SOURCE_COMPONENT_REFERENCE_SET",0);
 for(r=refs+1;r<C.dj.tokens[refs].next;r=C.dj.tokens[r].next)if(!catalog_reference(&C.dj,r))return fail("SOURCE_COMPONENT_REFERENCE",0);
 return capture_images(TRUE);
}
/* A detached receipt must be authenticated by the caller against the independently
 * retained original object before it reaches this predicate. The formal entry
 * keeps the pointer null until that transport is qualified. */
#include "../g2_bound_issuer_v1.h"

static BOOL supervisor_qualify_writer_source(void)
{
    g2_receipt_exclusive_writer_qualified=FALSE;
    if(C.issue[0] || C.tail || C.uncertain || !C.formal || !RB.verified ||
       !RB.parent || !g2_s_provider_bound || !g2_receipt_sender.verified ||
       !g2_receipt_sender.original || !g2_receipt_sender.reader ||
       _wcsicmp(RB.original.image,CODE_PATH L"\\g2_native_outer_entry_v654.exe"))
        return fail("S_ISSUER_PARENT_PATH_UNQUALIFIED",0);
    if(!g2_bind_issuer_from_parent(RB.parent,RB.expected_pid,RB.expected_created,
         RB.original.image,g2_receipt_sender.original,g2_receipt_sender.pid,
         g2_receipt_sender.created,&supervisor_issuer_source))
        return FALSE;
    g2_receipt_exclusive_writer_qualified=supervisor_issuer_source.verified;
    return g2_receipt_exclusive_writer_qualified;
}

static BOOL supervisor_source_custody_qualified(Json *observed)
{
    const int proof = member(&C.dj, 0, "supervisor_provider_custody");
    const int expected_root = member(&C.mj, 0, "root_entry");
    const int refs = member(&C.dj, proof, "ordered_provider_refs");
    const int joint = member(&C.mj, 0, "joint_proof");
    uint64_t root_pid, root_born, self_pid, self_born, observer_pid, observer_born;
    wchar_t birth[32];
    char root_id[49], root_sha[65], actual[65], expected[65];
    size_t i = 0;
    int item;

    g2_s_issuer_actual_verified = FALSE;
    if (!g2_s_provider_bound || !RB.verified || !RB.parent ||
        !boolean_member(&C.mj, 0, "approved") ||
        !boolean_member(&C.dj, 0, "approved") ||
        !boolean_member(&C.dj, proof, "source_read_credit_approved") ||
        member(&C.dj, proof, "root_pid") >= 0 || member(&C.dj, proof, "root_created") >= 0 ||
        member(&C.dj, proof, "independent_issuer_and_root_custody_confirmed") >= 0 ||
        member(&C.dj, proof, "original_provider_guards_held_through_S_binding") >= 0 ||
        !ascii(&C.dj, member(&C.dj, proof, "root_file_id"), root_id, sizeof(root_id)) ||
        !ascii(&C.mj, member(&C.mj, 0, "root_immutable_file_id"), expected, sizeof(expected)) ||
        strlen(expected) != 48 || strcmp(root_id, expected) ||
        !ascii(&C.dj, member(&C.dj, proof, "root_sha256"), root_sha, sizeof(root_sha)) ||
        !ascii(&C.mj, member(&C.mj, expected_root, "sha256"), expected, sizeof(expected)) ||
        !valid_digest(expected) || strcmp(root_sha, expected) ||
        refs < 0 || C.dj.tokens[refs].type != JT_ARRAY || C.issue[0])
        return fail("S_STATIC_SOURCE_CUSTODY_PROOF", 0);
    for (item = refs + 1; item < C.dj.tokens[refs].next; item = C.dj.tokens[item].next) {
        wchar_t path[PATH_CAP];
        uint64_t bytes;
        if (i >= G2_FORMAL_PROVIDER_COUNT ||
            !wide_string(&C.dj, member(&C.dj, item, "path"), path, PATH_CAP) ||
            _wcsicmp(path, g2_formal_providers[i].path) ||
            !number_member(&C.dj, item, "bytes", &bytes) ||
            bytes != g2_formal_providers[i].bytes ||
            !ascii(&C.dj, member(&C.dj, item, "identity"), actual, sizeof(actual)) ||
            strcmp(actual, g2_formal_providers[i].id) ||
            !ascii(&C.dj, member(&C.dj, item, "sha256"), actual, sizeof(actual)) ||
            strcmp(actual, g2_formal_providers[i].sha256))
            return fail("S_SOURCE_CUSTODY_PROVIDER_VECTOR", 0);
        ++i;
    }
    if (i != G2_FORMAL_PROVIDER_COUNT)
        return fail("S_SOURCE_CUSTODY_PROVIDER_VECTOR", 0);
    if (!observed)
        return fail("S_DETACHED_ROOT_CUSTODY_RECEIPT_PENDING", 0);
    if (!g2_receipt_sender.verified || !g2_receipt_sender.original ||
        (DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(g2_receipt_sender.original, 0)) != WAIT_TIMEOUT)
        return fail("S_RECEIPT_SENDER_NOT_LIVE_OR_UNBOUND", C.last_error);
    if (!g2_receipt_exclusive_writer_qualified)
        return fail("S_EXCLUSIVE_WRITER_CUSTODY_PENDING", 0);
    if (!jeq(observed, member(observed, 0, "schema"), "g2-independent-root-custody/1") ||
        !jeq(observed, member(observed, 0, "scope"), SCENARIO) ||
        !boolean_member(observed, 0, "independent_issuer_and_root_custody_confirmed") ||
        !boolean_member(observed, 0, "original_provider_guards_held_through_S_binding") ||
        !boolean_member(observed, 0, "original_process_handles_observed") ||
        !number_member(observed, 0, "root_pid", &root_pid) || !root_pid || root_pid != RB.expected_pid ||
        !wide_string(observed, member(observed, 0, "root_created"), birth, _countof(birth)) ||
        !root_decimal(birth, &root_born) || !root_born || root_born != RB.expected_created ||
        !number_member(observed, 0, "supervisor_pid", &self_pid) || !self_pid || self_pid != C.self.pid ||
        !wide_string(observed, member(observed, 0, "supervisor_created"), birth, _countof(birth)) ||
        !root_decimal(birth, &self_born) || self_born != C.self.created || self_born < root_born ||
        !number_member(observed, 0, "observer_pid", &observer_pid) || !observer_pid ||
        observer_pid > MAXDWORD || observer_pid == root_pid || observer_pid == self_pid ||
        observer_pid != g2_receipt_sender.pid ||
        !wide_string(observed, member(observed, 0, "observer_created"), birth, _countof(birth)) ||
        !root_decimal(birth, &observer_born) || !observer_born || observer_born > root_born ||
        observer_born != g2_receipt_sender.created ||
        !ascii(observed, member(observed, 0, "root_file_id"), actual, sizeof(actual)) ||
        strcmp(actual, root_id) ||
        !ascii(observed, member(observed, 0, "root_sha256"), actual, sizeof(actual)) ||
        strcmp(actual, root_sha) ||
        !ascii(observed, member(observed, 0, "manifest_sha256"), actual, sizeof(actual)) ||
        !valid_digest(C.manifest_sha) || strcmp(actual, C.manifest_sha) ||
        !ascii(&C.mj, member(&C.mj, joint, "sha256"), expected, sizeof(expected)) ||
        !valid_digest(expected) ||
        !ascii(observed, member(observed, 0, "joint_proof_sha256"), actual, sizeof(actual)) ||
        strcmp(actual, expected) || C.issue[0])
        return fail("S_DETACHED_ROOT_CUSTODY_MISMATCH", 0);
    g2_s_issuer_actual_verified = TRUE;
    return TRUE;
}

#include "detached_frame_transport.h"

/* Authenticate and retain the independent reader before calling this function. */
static BOOL supervisor_check_custody_delivery(HANDLE reader, char body[G2_S_FRAME_CAP], DWORD *length)
{
    Json witness;
    BOOL framed, accepted;
    ULONG server_pid = 0;
    FILETIME born = {0}, ended = {0}, kernel = {0}, user = {0};
    g2_s_issuer_actual_verified = FALSE;
    ZeroMemory(&s_detached_receipt, sizeof(s_detached_receipt));
    *length = 0;
    if (!reader) {
        s_detached_receipt.state = S_RECEIPT_NO_READER;
        return supervisor_source_custody_qualified(NULL);
    }
    if (!g2_receipt_sender.verified || g2_receipt_sender.reader != reader ||
        (DWORD)CALL(O_PID, sizeof(DWORD), 0, GetProcessId(g2_receipt_sender.original)) != g2_receipt_sender.pid ||
        !CALL(O_TIMES, 32, 0, GetProcessTimes(g2_receipt_sender.original, &born, &ended, &kernel, &user)) ||
        ft64(born) != g2_receipt_sender.created || ft64(ended) ||
        !CALL(G2_RECEIPT_SERVER_PID, sizeof(server_pid), 0, GetNamedPipeServerProcessId(reader, &server_pid)) ||
        server_pid != g2_receipt_sender.pid || C.issue[0] || C.uncertain) {
        s_detached_receipt.state = S_RECEIPT_CARRIER_REFUSED;
        return fail("S_RECEIPT_SENDER_RECHECK", C.last_error);
    }
    if(!supervisor_qualify_writer_source()) {
        s_detached_receipt.state=S_RECEIPT_CARRIER_REFUSED;
        return FALSE;
    }
    framed = g2_s_detached_frame(reader, body, length);
    if (*length && *length <= G2_S_FRAME_CAP) {
        s_detached_receipt.bytes = *length;
        hash_memory(body, *length, s_detached_receipt.sha256);
    }
    if (!framed) {
        s_detached_receipt.state = S_RECEIPT_CARRIER_REFUSED;
        return FALSE;
    }
    s_detached_receipt.eof = TRUE;
    /* C.pt is scratch until the approved policy parse. No Json escapes. */
    if (!parse(&witness, body, *length, C.pt)) {
        s_detached_receipt.state = S_RECEIPT_JSON_REFUSED;
        return fail("S_DETACHED_ROOT_CUSTODY_JSON", ERROR_INVALID_DATA);
    }
    accepted = supervisor_source_custody_qualified(&witness);
    s_detached_receipt.state = accepted ? S_RECEIPT_ACCEPTED : S_RECEIPT_CUSTODY_REFUSED;
    return accepted;
}

static BOOL formal_proofs(HANDLE authenticated_reader){static const char*const gates[]={"G4_bootstrap_to_shutdown","ordinary_role_and_peer_access","full_B_H_capacity","R1_R8_all_reachable_paths","precise_R5_contract","outer_terminal_and_tail","source_namespace_authority","remaining_one_attempt","all_external_costs_charged","external_guardian_scope_approved"};
 size_t i;char expected[65],observed[65],scope[65];int refs,p,streams;uint64_t n;Pin*program;wchar_t path[PATH_CAP];
 if(!jeq(&C.mj,member(&C.mj,0,"schema"),"g2-supervised-native-attempt/1"))return fail("FORMAL_MANIFEST_SCHEMA",0);
 if(!wide_string(&C.mj,member(&C.mj,member(&C.mj,0,"program"),"path"),path,PATH_CAP)||_wcsicmp(path,PROGRAM_PATH))return fail("FORMAL_PROGRAM_PATH",0);
 program=reference(&C.mj,member(&C.mj,0,"program"),TRUE,NULL,0);if(!program||strcmp(program->sha,"7668a341d4ac3e6b716e8877342e809217a053cce5542d64848f205926529c63"))return fail("FROZEN_FORMAL_PROGRAM",0);
 if(!doc(&C.mj,member(&C.mj,0,"joint_proof")))return FALSE;
 for(i=0;i<sizeof(gates)/sizeof(gates[0]);i++)if(!boolean_member(&C.dj,0,gates[i]))return fail(gates[i],0);
 if(!ascii(&C.dj,member(&C.dj,0,"source_sha256"),observed,sizeof(observed))||strcmp(observed,program->sha)||!ascii(&C.dj,member(&C.dj,0,"supervisor_sha256"),observed,sizeof(observed))||strcmp(observed,C.self_sha))return fail("PROOF_CODE_BINDING",0);
 if(!ascii(&C.dj,member(&C.dj,0,"approved_scope_sha256"),scope,sizeof(scope))||!valid_digest(scope)||!ascii(&C.dj,member(&C.dj,0,"policy_template_sha256"),expected,sizeof(expected))||!ascii(&C.mj,member(&C.mj,member(&C.mj,0,"policy_template"),"sha256"),observed,sizeof(observed))||strcmp(expected,observed))return fail("PROOF_SCOPE_TEMPLATE_BINDING",0);
 if(!serialized_same(&C.dj,member(&C.dj,0,"external_limits"),&C.mj,member(&C.mj,0,"external_limits"))||!serialized_same(&C.dj,member(&C.dj,0,"reserved_from_P"),&C.mj,member(&C.mj,0,"reserved_from_P")))return fail("PROOF_EXACT_EXTERNAL_ALLOCATION",0);
 {int limits=member(&C.dj,0,"approved_limits");if(limits<0||C.dj.tokens[limits].type!=JT_ARRAY)return fail("PROOF_APPROVED_LIMITS",0);C.proof_limits_length=(size_t)(C.dj.tokens[limits].end-C.dj.tokens[limits].start);if(C.proof_limits_length>=sizeof(C.proof_limits))return fail("PROOF_LIMITS_BOUND",0);memcpy(C.proof_limits,C.document+C.dj.tokens[limits].start,C.proof_limits_length);}
 streams=member(&C.dj,0,"outer_streams");if(!jeq(&C.dj,member(&C.dj,streams,"layout"),G2_RAW_LAYOUT)||!boolean_member(&C.dj,streams,"complete_normal_failure_implicit_output_demand_proved")||!boolean_member(&C.dj,streams,"single_object_authority_and_writer_lifetime_proved")||!boolean_member(&C.dj,streams,"accepted_bytes_are_R6_unit")||!number_member(&C.dj,streams,"stdout_cap",&n)||n!=C.stdout_cap||!number_member(&C.dj,streams,"stderr_cap",&n)||n!=C.stderr_cap)return fail("COMPLETE_RAW_STREAM_PROOF",0);
 {int external=member(&C.dj,0,"external_R3"),joint=member(&C.dj,0,"joint_R3");if(!number_member(&C.dj,external,"jobs",&n)||n!=1||!number_member(&C.dj,joint,"jobs",&n)||n!=4||!number_member(&C.dj,external,"processes",&n)||n!=1||!number_member(&C.dj,joint,"processes",&n)||n!=5)return fail("EXACT_JOINT_GUARDIAN_SCOPE",0);}
 {char frame[G2_S_FRAME_CAP];DWORD frame_length;
  if(!source_namespace() || !supervisor_check_custody_delivery(authenticated_reader,frame,&frame_length))return FALSE;}
 if ((DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(RB.parent, 0)) != WAIT_TIMEOUT)
     return fail("S_CUSTODY_ROOT_TERMINAL_OR_UNKNOWN", C.last_error);
 refs=member(&C.dj,0,"physical_source_refs");if(refs<0||C.dj.tokens[refs].type!=JT_ARRAY)return fail("PHYSICAL_SOURCE_REFERENCE_SET",0);for(p=refs+1;p<C.dj.tokens[refs].next;p=C.dj.tokens[p].next)if(!catalog_reference(&C.dj,p))return fail("PHYSICAL_SOURCE_REFERENCE",0);
 if(!doc(&C.mj,member(&C.mj,0,"authorization_record"))||!boolean_member(&C.dj,0,"approved")||!jeq(&C.dj,member(&C.dj,0,"action"),SCENARIO)||!number_member(&C.dj,0,"runs",&n)||n!=1||!number_member(&C.dj,0,"automatic_reruns",&n)||n!=0||!ascii(&C.dj,member(&C.dj,0,"approved_scope_sha256"),observed,sizeof(observed))||strcmp(observed,scope))return fail("REAL_SOURCE_BOUND_AUTHORIZATION",0);
 {Pin*t=reference(&C.mj,member(&C.mj,0,"policy_template"),TRUE,C.policy,sizeof(C.policy));if(!t||!parse(&C.pj,C.policy,(size_t)t->identity.bytes,C.pt))return fail("POLICY_TEMPLATE",0);}
 if(!boolean_member(&C.pj,0,"approved")||!boolean_member(&C.pj,0,"execution_authorized")||!boolean_member(&C.pj,0,"native_probe_authorized")||!jeq(&C.pj,member(&C.pj,0,"scenario"),SCENARIO))return fail("EXACT_NATIVE_POLICY_AUTHORITY",0);
 {int resources=member(&C.pj,0,"resources"),super=member(&C.pj,0,"supervision");C.report_used=0;C.report_overflow=FALSE;appendf("[");for(i=0;i<8;i++){int row=nth(&C.pj,resources,(unsigned)i),value=member(&C.pj,row,"approved_limit");size_t length;if(value<0||!jeq(&C.pj,member(&C.pj,row,"approval_status"),"APPROVED"))return fail("EIGHT_APPROVED_ROWS",0);length=(size_t)(C.pj.tokens[value].end-C.pj.tokens[value].start);if(i)appendf(",");if(C.report_used+length>=sizeof(C.report))return fail("LIMITS_RENDER_BOUND",0);memcpy(C.report+C.report_used,C.policy+C.pj.tokens[value].start,length);C.report_used+=length;}appendf("]");if(C.report_overflow||C.report_used!=C.proof_limits_length||memcmp(C.report,C.proof_limits,C.proof_limits_length))return fail("POLICY_APPROVED_LIMITS_BINDING",0);
 if(!serialized_same(&C.pj,member(&C.pj,super,"reserved_from_P"),&C.mj,member(&C.mj,0,"reserved_from_P"))||!ascii(&C.pj,member(&C.pj,super,"supervisor_source_sha256"),observed,sizeof(observed))||strcmp(observed,C.self_sha))return fail("POLICY_SUPERVISOR_RESERVATION_BINDING",0);
 {int reserve=member(&C.mj,0,"reserved_from_P");if(!number_member(&C.mj,reserve,"io",&n)||n<C.work_cap+C.tail_cap||!number_member(&C.mj,reserve,"native",&n)||n<C.native_work_cap+C.native_tail_cap||!number_member(&C.mj,reserve,"read_bytes",&n)||n<C.read_cap||!number_member(&C.mj,reserve,"payload",&n)||n<C.write_cap)return fail("SUPERVISOR_PRICED_FROM_P",0);}}
 if(!wide_string(&C.pj,member(&C.pj,member(&C.pj,0,"source"),"path"),path,PATH_CAP)||_wcsicmp(path,PROGRAM_PATH)||!wide_string(&C.pj,member(&C.pj,0,"output"),path,PATH_CAP)||_wcsicmp(path,OUTPUT_PATH))return fail("POLICY_FIXED_SOURCE_OUTPUT",0);
 {int resources=member(&C.pj,0,"resources"),memory=nth(&C.pj,resources,4),per;static const char*const roles[]={"P","H_s","L_s","W_s"};memory=member(&C.pj,memory,"approved_limit");per=member(&C.pj,memory,"per_role");if(nth(&C.pj,resources,7)<0||nth(&C.pj,resources,8)>=0)return fail("EIGHT_RESOURCES_REQUIRED",0);for(i=0;i<4;i++){
 uint64_t commit_limit,working_limit;int role=member(&C.pj,per,roles[i]);
 if(!number_member(&C.pj,role,"commit_bytes",&commit_limit)||commit_limit<C.commit_process||
    !number_member(&C.pj,role,"working_set_bytes",&working_limit)||working_limit<C.ws_max)
     return fail("GUARD_EXCEEDS_ROLE_MEMORY",0);
 if(i==0){C.approved_P_commit=commit_limit;C.approved_P_working=working_limit;}
 }if(!number_member(&C.pj,memory,"tree_commit_bytes",&n)||n<C.commit_tree)return fail("GUARD_EXCEEDS_TREE_COMMIT",0);}
 return TRUE;
}
static BOOL policy_clock_from_tick(uint64_t tick,double*out){int64_t ns;volatile double d;
 if(tick<1000||tick>((uint64_t)INT64_MAX)/1000000)return FALSE;
 ns=(int64_t)(tick*1000000);
 if(ns%1000000000==0)d=(double)(ns/1000000000);else{d=(double)ns;d/=1e9;}
 *out=d;return TRUE;
}
static BOOL capture_policy_clock(void){uint64_t tick=(uint64_t)CALL(O_TICK_MS,8,0,GetTickCount64());
 if(C.issue[0]||!C.active||!policy_clock_from_tick(tick,&policy_monotonic_epoch))return fail("POLICY_GETTICKCOUNT64_RANGE_OR_CAPTURE",C.last_error);
 policy_tick_ms=tick;policy_tick_qpc_before=C.active->before;policy_tick_qpc_after=C.active->after;policy_clock_captured=TRUE;return TRUE;
}
static BOOL policy_instance(wchar_t*policy_path,wchar_t*approval_path){
 if(!policy_clock_captured)return fail("POLICY_CLOCK_SOURCE_UNBOUND",0);int epoch=member(&C.pj,0,"external_start_monotonic"),super=member(&C.pj,0,"supervision"),nonce=member(&C.pj,super,"nonce"),pid=member(&C.pj,super,"supervisor_pid");char e[64],p[32];BYTE random[32];struct Replacement{int start,end;const char*value;size_t length;}r[3],tmp;size_t i,k,used=0,prior=0;uint64_t n;DWORD own=(DWORD)CALL(O_PID,4,0,GetProcessId((HANDLE)(LONG_PTR)-1));
 if(epoch<0||nonce<0||pid<0||C.pj.tokens[nonce].type!=JT_STRING||C.pj.tokens[nonce].end-C.pj.tokens[nonce].start!=64||!integer(&C.pj,epoch,&n)||n!=0||!integer(&C.pj,pid,&n)||n!=0)return fail("EXPLICIT_INSTANCE_SLOTS",0);
 for(i=(size_t)C.pj.tokens[nonce].start;i<(size_t)C.pj.tokens[nonce].end;i++)if(C.policy[i]!='0')return fail("NONCE_TEMPLATE_SLOT",0);
 if((NTSTATUS)(LONG_PTR)CALL(O_RNG,sizeof(random),0,BCryptGenRandom(NULL,random,sizeof(random),BCRYPT_USE_SYSTEM_PREFERRED_RNG))!=0)return fail("INSTANCE_NONCE",C.last_error);hex(random,sizeof(random),C.nonce);
 if(sprintf_s(e,sizeof(e),"%.17g",policy_monotonic_epoch)<0||sprintf_s(p,sizeof(p),"%lu",own)<0)return fail("INSTANCE_SCALAR_ENCODING",0);
 r[0]=(struct Replacement){C.pj.tokens[epoch].start,C.pj.tokens[epoch].end,e,strlen(e)};r[1]=(struct Replacement){C.pj.tokens[nonce].start,C.pj.tokens[nonce].end,C.nonce,64};r[2]=(struct Replacement){C.pj.tokens[pid].start,C.pj.tokens[pid].end,p,strlen(p)};
 for(i=0;i<3;i++)for(k=i+1;k<3;k++)if(r[k].start<r[i].start){tmp=r[i];r[i]=r[k];r[k]=tmp;}
 for(i=0;i<3;i++){size_t length=(size_t)r[i].start-prior;if(used+length+r[i].length>=sizeof(C.document))return fail("POLICY_INSTANCE_CAP",0);memcpy(C.document+used,C.policy+prior,length);used+=length;memcpy(C.document+used,r[i].value,r[i].length);used+=r[i].length;prior=(size_t)r[i].end;}
 if(used+C.pj.length-prior>=sizeof(C.document))return fail("POLICY_INSTANCE_CAP",0);memcpy(C.document+used,C.policy+prior,C.pj.length-prior);used+=C.pj.length-prior;C.document[used]=0;
 if(!join(policy_path,C.root,L"policy.json")||!publish(policy_path,(const BYTE*)C.document,used))return FALSE;hash_memory(C.document,used,C.policy_sha);
 C.report_used=0;appendf("{\"action\":\"%s\",\"approved\":true,\"automatic_reruns\":0,\"policy_sha256\":\"%s\",\"runs\":1}\n",SCENARIO,C.policy_sha);
 if(C.report_overflow||used+C.report_used>128000||!join(approval_path,C.root,L"approval.json"))return fail("CC01_RAW_INPUT_DOMAIN",0);hash_memory(C.report,C.report_used,C.approval_sha);if(!publish(approval_path,(const BYTE*)C.report,C.report_used))return FALSE;
 return TRUE;
}
static BOOL consume_attempt(void){wchar_t path[PATH_CAP];char raw[512];int n=sprintf_s(raw,sizeof(raw),"{\"automatic_reruns\":0,\"nonce\":\"%s\",\"state\":\"CONSUMED_BEFORE_CREATE\",\"supervisor_sha256\":\"%s\"}\n",C.nonce,C.self_sha);HANDLE directory;if(n<0||!join(path,C.root,L"attempt_consumed.json")||!publish(path,(BYTE*)raw,(size_t)n))return FALSE;
 /* The directory barrier is a real prerequisite. An unsupported filesystem
    stops here, before creation; a readable file alone is insufficient. */
 directory=open_file(C.root,GENERIC_READ|GENERIC_WRITE|READ_CONTROL,FILE_SHARE_READ|FILE_SHARE_WRITE,OPEN_EXISTING,TRUE,FALSE,NULL);if(!directory)return FALSE;if(!CALL(O_FLUSH,0,0,FlushFileBuffers(directory))||!close_held(directory))return fail("ATTEMPT_DIRECTORY_DURABILITY",C.last_error);return TRUE;
}
static BOOL collect_artifacts(void){size_t i;int caps=member(&C.mj,0,"artifact_caps");for(i=0;i<8;i++){wchar_t path[PATH_CAP];HANDLE h;Identity id;char key[96],digest[65];uint64_t cap;size_t z;for(z=0;artifact_names[i][z];z++)key[z]=(char)artifact_names[i][z];key[z]=0;
 if(!number_member(&C.mj,caps,key,&cap)||!cap||cap>PAYLOAD_CAP||!join(path,OUTPUT_PATH,artifact_names[i]))return fail("ARTIFACT_SCOPE_OR_CAP",0);h=open_file(path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);if(!h||!file_identity(h,path,&id,FALSE)||id.bytes<0||(uint64_t)id.bytes>cap)return fail("ARTIFACT_PHYSICAL_BOUND",0);
 if(i==4){if(id.bytes>=DOC_CAP||!hash_handle(h,&id,digest,C.document,sizeof(C.document))||!parse(&C.dj,C.document,(size_t)id.bytes,C.dt)||!boolean_member(&C.dj,0,"local_observations_ok")||!boolean_member(&C.dj,member(&C.dj,0,"exit"),"CLEANUP_CONFIRMED")||!boolean_member(&C.dj,member(&C.dj,0,"exit"),"JOB_EMPTY_CONFIRMED"))return fail("ACTUAL_NATIVE_LOCAL_CLEANUP",0);}else if(!hash_handle(h,&id,digest,NULL,0))return FALSE;
 /* The original object remains retained. This JSON adds identity and digest,
    never a transformed replacement for any of the eight raw artifacts. */
 C.artifacts[i].identity=id;wcscpy_s(C.artifacts[i].path,PATH_CAP,path);strcpy_s(C.artifacts[i].sha,65,digest);
 if(!close_held(h))return FALSE;
 }return TRUE;
}
static BOOL setup_sinks(void){wchar_t p[PATH_CAP];if(!join(p,C.root,L"outer_stdout.raw")||!sink_create(&C.sinks[0],p,C.stdout_cap))return FALSE;if(!join(p,C.root,L"outer_stderr.raw")||!sink_create(&C.sinks[1],p,C.stderr_cap))return FALSE;return TRUE;}
static BOOL root_parent_still_live(void){
 if(!RB.verified)return C.formal?fail("ROOT_LIVE_BINDING_REQUIRED",0):TRUE;
 if(CALL(O_WAIT,0,0,WaitForSingleObject(RB.parent,0))!=WAIT_TIMEOUT)return fail("ROOT_PARENT_TERMINAL_OR_QUERY_UNKNOWN",C.last_error);
 return TRUE;
}
static BOOL attach_external_p_lanes(void)
{
    return g2_adopt_raw_lane(&external_p_lanes[0], &C.sinks[0], C.root,
                             L"outer_stdout.raw", C.stdout_cap, TRUE) &&
           g2_adopt_raw_lane(&external_p_lanes[1], &C.sinks[1], C.root,
                             L"outer_stderr.raw", C.stderr_cap, TRUE);
}

static BOOL verify_P_terminal_memory(void)
{
    /* The independently observed peaks have a separate acceptance role. */
    if(!C.child.terminal||!C.P_memory_sampled||!C.approved_P_working||!C.approved_P_commit||
       !C.peak_working||!C.peak_commit)
        return fail("P_TERMINAL_MEMORY_UNCONFIRMED",0);
    if(C.peak_working>C.approved_P_working)return fail("P_PEAK_WORKING_SET_OVER_LIMIT",0);
    if(C.peak_commit>C.approved_P_commit)return fail("P_PEAK_COMMIT_OVER_LIMIT",0);
    return TRUE;
}

static BOOL run_subject(BOOL component){wchar_t command[8192],policy_path[PATH_CAP],approval_path[PATH_CAP];double until;
 if(!custody_reserved)return fail("S_CUSTODY_RESERVATION_REQUIRED",0);
 if(!root_parent_still_live())return FALSE;
 if(!make_lua()||!make_medium_comparison()||!guardian()||!(component?setup_sinks():attach_external_p_lanes()))return FALSE;
 if(component){BYTE random[32];Pin*script;wchar_t expected[PATH_CAP];
 if(C.stdout_cap!=8192||C.stderr_cap!=8192||!jeq(&C.mj,member(&C.mj,0,"component"),"zip-native-constructor"))return fail("FIXED_ZIP_CONSTRUCTOR_SCOPE",0);
 script=reference(&C.mj,member(&C.mj,0,"component_program"),TRUE,NULL,0);
 if(!script||!wide_string(&C.mj,member(&C.mj,member(&C.mj,0,"component_program"),"path"),expected,PATH_CAP)||_wcsicmp(expected,L"D:\\G2-CC02-FormalHostCode-V1\\g2_zip_guarded_loader_component_v1.py")||strcmp(script->sha,"bb06b3fa75549d2933d37b7502998778fbe0e09b7ab8ba19d11bb9389741e7dc"))return fail("FIXED_ZIP_COMPONENT_SOURCE",0);
 if((NTSTATUS)(LONG_PTR)CALL(O_RNG,sizeof(random),0,BCryptGenRandom(NULL,random,sizeof(random),BCRYPT_USE_SYSTEM_PREFERRED_RNG))!=0)return fail("COMPONENT_NONCE",0);hex(random,32,C.nonce);if(!consume_attempt())return FALSE;
 if(swprintf_s(command,8192,L"\"%s\" -I -S -B -u -X utf8 -X \"pycache_prefix=%s\" \"%s\"",PYTHON_PATH,CACHE_PATH,expected)<0)return fail("ZIP_COMPONENT_COMMAND_BOUND",0);
 }else{if(!policy_instance(policy_path,approval_path)||!consume_attempt())return FALSE;if(swprintf_s(command,8192,L"\"%s\" -I -S -B -u -X utf8 -X \"pycache_prefix=%s\" \"%s\" --role P --policy \"%s\" --approval \"%s\" --approval-sha256 %S",PYTHON_PATH,CACHE_PATH,PROGRAM_PATH,policy_path,approval_path,C.approval_sha)<0)return fail("FORMAL_COMMAND_BOUND",0);}
 if(!root_parent_still_live()||!create_child(command)||C.issue[0]||!capture_images(!component)||!root_parent_still_live()||!resume_child())return FALSE;
 until=C.formal?g2_s_manifest_collection_until:C.epoch+115;while(!C.child.terminal&&now()<until){if(!root_parent_still_live())return FALSE;if(wait_terminal(1000,until))break;if(C.issue[0])return FALSE;}
 if(!C.child.terminal)return fail("OUTER_COLLECTION_CUTOFF",WAIT_TIMEOUT);C.tail=TRUE;
 if(!guardian_account()||C.guardian_active!=0||C.guardian_total!=(component?1u:4u)||C.child.exit!=0)return fail("ACTUAL_WHOLE_TREE_TERMINAL",0);
 if(component){
  if(!sink_finalize(&C.sinks[0],TRUE)||!sink_finalize(&C.sinks[1],TRUE))return FALSE;
 }else if(!g2_take_raw_snapshot(&external_p_lanes[0],&C.sinks[0],TRUE,&external_p_snapshots[0])||
           !g2_take_raw_snapshot(&external_p_lanes[1],&C.sinks[1],TRUE,&external_p_snapshots[1]))return FALSE;
 if(component){HANDLE h;Identity id;char digest[65];
 h=open_file(C.sinks[0].path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);if(!h||!file_identity(h,C.sinks[0].path,&id,FALSE)||memcmp(id.id,C.sinks[0].final_id.id,24)||id.bytes<=0||id.bytes>8192||!hash_handle(h,&id,digest,C.document,sizeof(C.document))||!close_held(h)||!parse(&C.dj,C.document,(size_t)id.bytes,C.dt)||!jeq(&C.dj,member(&C.dj,0,"state"),"PASS_ZIP_LOADER_AND_GUARDED_NATIVE_CONSTRUCTOR"))return fail("ACTUAL_ZIP_CONSTRUCTOR_RESULT",0);
 if(C.sinks[1].final_id.bytes)return fail("ZIP_CONSTRUCTOR_STDERR_PRESENT",0);
 }else{if(C.sinks[1].final_id.bytes>8192)return fail("SUCCESS_STDERR_COLLECTION_DOMAIN",0);if(!collect_artifacts())return FALSE;}if(!capture_images(!component))return FALSE;
 if(!component&&!verify_P_terminal_memory())return FALSE;
 C.complete_local=TRUE;return TRUE;
}
static BOOL cleanup_subject(void){size_t i;BOOL safe=!C.create_issued;C.tail=TRUE;
 if(C.attributes_initialized){if(CALL(O_ATTRIBUTE_DELETE,0,0,(DeleteProcThreadAttributeList((LPPROC_THREAD_ATTRIBUTE_LIST)attribute_storage),1)))C.attributes_initialized=FALSE;}
 if(C.create_issued){
  if(C.guardian&&(!C.process||!C.child.terminal)&&!C.stop_issued)if(!stop_guardian())C.uncertain=TRUE;
  if(C.process&&!C.child.terminal)if(!wait_terminal((DWORD)((C.deadline-now())>5?5000:0),C.deadline))C.uncertain=TRUE;
  if(C.guardian){unsigned poll;BOOL account_known=guardian_account();if(!account_known)C.uncertain=TRUE;else{
   if(C.guardian_active&&!C.stop_issued)if(!stop_guardian())C.uncertain=TRUE;
   for(poll=0;C.guardian_active&&poll<20&&now()<C.deadline;poll++){CALL(O_SLEEP,0,0,(Sleep(25),1));account_known=guardian_account();if(!account_known){C.uncertain=TRUE;break;}}
   safe=account_known&&!C.guardian_active&&(!C.process||C.child.terminal);
  }}else safe=FALSE;
 }
 custody_safe=safe;
 for(i=0;i<2;i++)if(C.sinks[i].guard&&!C.sinks[i].finalized){if(!safe||!sink_finalize(&C.sinks[i],TRUE))C.uncertain=TRUE;}
 if(safe){if(C.process&&!close_held(C.process))C.uncertain=TRUE;if(C.thread&&!close_held(C.thread)&&C.held_count)C.uncertain=TRUE;}
 return safe&&!C.uncertain;
}

static void safety_json(void){size_t i;char id[49];
 appendf("\"S_safety\":{\"creation_return_known\":%s,\"creation_returned\":%s,\"creation_error\":%lu,\"raw_creation_slots\":[\"%llu\",\"%llu\",%lu,%lu],\"FALSE_slots_ownership\":\"UNKNOWN_NOT_ADOPTED\",\"custody_safe\":%s,\"custody_reserved\":%s,\"origin_inspect_only\":%s,\"data_leases\":%lu,\"namespace\":[",creation_result_known?"true":"false",creation_returned?"true":"false",creation_error,(unsigned long long)(ULONG_PTR)C.pi.hProcess,(unsigned long long)(ULONG_PTR)C.pi.hThread,C.pi.dwProcessId,C.pi.dwThreadId,custody_safe?"true":"false",custody_reserved?"true":"false",source_inspect?"true":"false",data_lease_count);
 for(i=0;i<namespace_count;i++){NamespacePin*p=&namespace_pins[i];if(i)appendf(",");identity_text(p->id.id,id);appendf("{\"path\":");wide_json(p->path);appendf(",\"identity\":\"%s\",\"ordinary_mask\":%lu}",id,p->ordinary_mask);}appendf("],\"policy_clock\":{\"captured\":%s,\"source\":\"CPYTHON312_GETTICKCOUNT64_SECONDS\",\"tick_ms\":\"%llu\",\"qpc_before\":\"%llu\",\"qpc_after\":\"%llu\",\"epoch_seconds\":%.17g}},",policy_clock_captured?"true":"false",(unsigned long long)policy_tick_ms,(unsigned long long)policy_tick_qpc_before,(unsigned long long)policy_tick_qpc_after,policy_monotonic_epoch);
}
static void guardian_io_json(void){appendf(",\"guardian_io\":{\"captured\":%s,\"latest_query_ok\":%s,\"last_success_trace_index\":%lu,\"information_class\":8,\"read_ops\":%llu,\"write_ops\":%llu,\"other_ops\":%llu,\"read_transfer_bytes\":%llu,\"write_transfer_bytes\":%llu,\"other_transfer_bytes\":%llu,\"transfer_bytes_are_requested_source_bytes\":false}",C.guardian_io_captured?"true":"false",C.guardian_io_latest_ok?"true":"false",C.guardian_io_trace_index,(unsigned long long)C.guardian_io.ReadOperationCount,(unsigned long long)C.guardian_io.WriteOperationCount,(unsigned long long)C.guardian_io.OtherOperationCount,(unsigned long long)C.guardian_io.ReadTransferCount,(unsigned long long)C.guardian_io.WriteTransferCount,(unsigned long long)C.guardian_io.OtherTransferCount);}

static void detached_frame_api_json(void)
{
    appendf(",\"extended_api_names\":{\"%u\":\"GetFileType\",\"%u\":\"GetNamedPipeHandleStateW\","
            "\"%u\":\"PeekNamedPipe\",\"%u\":\"GetNamedPipeServerProcessId\"}",
            (unsigned)G2_S_FRAME_FILE_TYPE, (unsigned)G2_S_FRAME_PIPE_STATE, (unsigned)G2_S_FRAME_PIPE_PEEK,
            (unsigned)G2_RECEIPT_SERVER_PID);
}

static void detached_receipt_json(void)
{
    static const char *const states[] = {
        "UNOBSERVED","NO_READER","CARRIER_REFUSED","JSON_REFUSED","CUSTODY_REFUSED","ACCEPTED"
    };
    appendf(",\"detached_receipt\":{\"state\":\"%s\",\"captured_bytes\":%lu,\"single_frame_eof_confirmed\":%s,\"captured_sha256\":",
            states[s_detached_receipt.state], s_detached_receipt.bytes, s_detached_receipt.eof ? "true" : "false");
    if (s_detached_receipt.bytes)
        appendf("\"%s\"}", s_detached_receipt.sha256);
    else
        appendf("null}");
}

static void report(BOOL component,size_t predicted_size){size_t i;
 size_t claim=deferred_receipt?g2_readback_claim_width(predicted_size):0;
 uint64_t post_calls=(deferred_receipt?27u:16u)+(predicted_size+8191)/8192+
      (deferred_receipt?0u:(predicted_size+HASH_CHUNK-1)/HASH_CHUNK)+C.live+(C.create_sd?1:0);
 uint64_t post_source=(deferred_receipt?claim:predicted_size)+1;
 uint64_t post_read=post_source+(deferred_receipt?3360u:2224u);
 C.report_used=0;C.report_overflow=FALSE;appendf("{\"schema\":\"g2-native-Win32-supervisor-receipt/1\",\"scope\":\"%s\",\"status\":\"%s\",\"issue\":",source_inspect?"ORIGIN_CATALOG_INSPECT":RB.inspect?"ROOT_Y_S_BINDING_INSPECT":component?"FIXED_STDIO_COMPONENT":"FORMAL_NATIVE",source_inspect&&C.complete_local&&!C.issue[0]&&!C.uncertain?"PASS_ORIGIN_CATALOG_ONLY":RB.inspect&&RB.verified&&!C.issue[0]&&!C.uncertain?"PASS_BINDING_ONLY":C.complete_local&&!C.issue[0]&&!C.uncertain?"LOCAL_EXPECTATIONS_COLLECTED":"INCOMPLETE");string_json(C.issue);appendf(",\"last_error\":%lu,\"supervisor_sha256\":\"%s\",\"manifest_sha256\":\"%s\",\"formal_P_create_issued\":%s,\"component_child_create_issued\":%s,\"credentials_read\":0,\"automatic_reruns\":0,\"child\":{\"pid\":%lu,\"created\":\"%llu\",\"exited\":\"%llu\",\"exit\":%lu,\"terminal\":%s,\"same_original_handle\":%s,\"integrity_rid\":%lu,\"elevation\":%lu,\"medium_peer_integrity_rid\":%lu,\"peer_process_write_error\":%lu,\"peer_thread_write_error\":%lu,\"peak_working\":%llu,\"peak_commit\":%llu},\"guardian\":{\"total\":%lu,\"active\":%lu},\"raw_streams\":[",C.issue_error,C.self_sha,C.manifest_sha,C.create_issued&&!component?"true":"false",C.create_issued&&component?"true":"false",C.child.pid,(unsigned long long)C.child.created,(unsigned long long)C.child.exited,C.child.exit,C.child.terminal?"true":"false",C.child.terminal?"true":"false",C.integrity_rid,C.ordinary_elevation,C.peer_integrity_rid,C.peer_process_error,C.peer_thread_error,(unsigned long long)C.peak_working,(unsigned long long)C.peak_commit,C.guardian_total,C.guardian_active);
 for(i=0;i<2;i++){Sink*s=&C.sinks[i];char identity[49];if(i)appendf(",");identity_text(s->final_id.id,identity);appendf("{\"path\":");wide_json(s->path);appendf(",\"identity\":\"%s\",\"bytes\":%llu,\"sha256\":\"%s\",\"cap\":%lu,\"finalized\":%s,\"eof\":%s,\"eof_basis\":\"%s\",\"physical_raw_objects\":1,\"ordinary_path_access\":%lu,\"locked\":%s",identity,(unsigned long long)s->final_id.bytes,s->sha,s->cap,s->finalized?"true":"false",s->eof?"true":"false",C.formal?"EXTERNAL_KEEPER_TERMINAL_READ_REQUIRED":"REGULAR_FILE_EOF_AFTER_WRITER_TERMINAL",s->ordinary_mask,s->locked?"true":"false");g2_raw_snapshot_json(&external_p_snapshots[i]);appendf("}");}
 {char ph[513],th[513];hex(C.process_label,C.process_label_bytes,ph);hex(C.thread_label,C.thread_label_bytes,th);appendf("],\"actual_object_labels\":{\"original_thread_id\":%lu,\"process_label_raw_hex\":\"%s\",\"thread_label_raw_hex\":\"%s\",\"process_probe_masks\":[32,8,2,262144],\"process_probe_errors\":[%lu,%lu,%lu,%lu],\"thread_probe_masks\":[16,32,262144],\"thread_probe_errors\":[%lu,%lu,%lu]},\"loaded_images\":[",C.original_thread_id,ph,th,C.peer_process_errors[0],C.peer_process_errors[1],C.peer_process_errors[2],C.peer_process_errors[3],C.peer_thread_errors[0],C.peer_thread_errors[1],C.peer_thread_errors[2]);}
 for(i=0;i<C.image_count;i++){Pin*p=&C.images[i];char identity[49];identity_text(p->identity.id,identity);if(i)appendf(",");appendf("{\"path\":");wide_json(p->path);appendf(",\"identity\":\"%s\",\"bytes\":%llu,\"source_pin_sha256\":\"%s\"}",identity,(unsigned long long)p->identity.bytes,p->sha);}
 appendf("],\"source_pins\":[");for(i=0;i<C.pin_count;i++){Pin*p=&C.pins[i];char identity[49];identity_text(p->identity.id,identity);if(i)appendf(",");appendf("{\"path\":");wide_json(p->path);appendf(",\"identity\":\"%s\",\"bytes\":%llu,\"sha256\":\"%s\",\"sha_origin\":\"%s\"}",identity,(unsigned long long)p->identity.bytes,p->sha,g2_s_reused_pins[i]?"issuer":"local");}
 appendf("],\"artifacts\":[");for(i=0;i<8;i++){Pin*p=&C.artifacts[i];char identity[49];if(!p->path[0])continue;identity_text(p->identity.id,identity);if(i)appendf(",");appendf("{\"path\":");wide_json(p->path);appendf(",\"identity\":\"%s\",\"bytes\":%llu,\"sha256\":\"%s\"}",identity,(unsigned long long)p->identity.bytes,p->sha);}
 appendf("],\"ordinary_token_sources\":{\"linked_type\":%lu,\"linked_level\":%lu,\"linked_integrity_rid\":%lu,\"comparison_type\":%lu,\"comparison_level\":%lu,\"comparison_integrity_rid\":%lu,\"comparison_provenance\":\"DERIVED_OWN_LUA_MEDIUM_COMPARISON_TOKEN\"},\"before_own_report\":{",C.linked_type,C.linked_level,C.peer_integrity_rid,C.comparison_type,C.comparison_level,C.comparison_integrity);

 {char submitted[289],observed[289],account[97];hex(C.guard_submitted,144,submitted);hex(C.guard_observed,144,observed);hex(C.guard_account,48,account);appendf("\"native_work\":%llu,\"native_tail\":%llu,\"status_capture_calls\":%llu,\"frequency_queries\":%llu,",(unsigned long long)C.native_work,(unsigned long long)C.native_tail,(unsigned long long)C.status_calls,(unsigned long long)C.freq_calls);
  appendf("\"self\":{\"pid\":%lu,\"created\":\"%llu\",\"image\":",C.self.pid,(unsigned long long)C.self.created);wide_json(C.self.image);appendf(",\"type\":%lu,\"elevation\":%lu,\"integrity\":%lu,\"role_verified\":%s,\"pre_report_peak_working\":%llu,\"pre_report_peak_commit\":%llu,\"lifecycle_peak_source\":\"REQUIRES_OUTER_ORIGINAL_HANDLE\"},\"child_primary_type\":%lu,\"child_primary_elevation\":%lu,\"child_image\":",C.self_type,C.self_elevation,C.self_integrity,C.self_role_verified?"true":"false",(unsigned long long)C.self_peak_working,(unsigned long long)C.self_peak_commit,C.child_type,C.child_elevation);wide_json(C.child.image);
  appendf(",\"clock\":{\"frequency\":\"%llu\",\"epoch_qpc\":\"%llu\",\"last_qpc\":\"%llu\",\"epoch_seconds\":%.17g},\"guardian_raw\":{\"verified_enabled_fields\":%s,\"submitted_hex\":\"%s\",\"observed_hex\":\"%s\",\"accounting_hex\":\"%s\"},",(unsigned long long)C.frequency.QuadPart,(unsigned long long)C.start_qpc,(unsigned long long)C.last_qpc,C.epoch,C.guard_verified?"true":"false",submitted,observed,account);}
 appendf("\"work_calls\":%llu,\"tail_calls\":%llu,\"read_requests\":%llu,\"work_read_requests\":%llu,\"tail_read_requests\":%llu,\"write_requests\":%llu,\"accepted_own_writes\":%llu,\"raw_reservation\":%llu,\"clock_reads\":%llu,\"live_handles\":%llu,\"peak_handles\":%llu,\"native_context_bytes\":%llu},\"finalization_tariff\":{\"own_report_bytes\":%llu,\"post_snapshot_selected_calls\":%llu,\"post_snapshot_native_calls\":%llu,\"post_snapshot_read_requests\":%llu,\"post_snapshot_write_requests\":%llu,\"readback_owner\":\"%s\",\"post_snapshot_clock_reads\":%llu,\"known_handles_final_if_original_S_exit0\":0,\"basis\":\"EXACT_SUCCESS_PATH_DERIVED_ONLY_WHEN_INDEPENDENT_ORIGINAL_S_EXIT0\"},\"retained_unknown\":%s,\"post_supervisor_exit_guard_custody\":\"UNKNOWN_IF_WRITERS_NOT_TERMINAL\",\"whole_goal_complete\":false,",(unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,(unsigned long long)C.read_requests,(unsigned long long)C.work_read,(unsigned long long)C.tail_read,(unsigned long long)C.write_requests,(unsigned long long)C.returned_writes,(unsigned long long)C.raw_reservation,(unsigned long long)C.clocks,(unsigned long long)C.live,(unsigned long long)C.peak,(unsigned long long)NATIVE_STORAGE_BYTES,(unsigned long long)predicted_size,(unsigned long long)post_calls,(unsigned long long)(6*post_calls),(unsigned long long)post_read,(unsigned long long)(predicted_size+claim),
           deferred_receipt?"OUTER_KEEPER":"PRODUCER",(unsigned long long)(3*post_calls),C.uncertain?"true":"false");appendf("\"read_request_dimensions\":{\"guard_metric\":\"READFILE_INPUT_REQUESTED_BYTES_V1\",\"source_file_requests\":%llu,\"metadata_return_buffer_requests\":%llu,\"source_work_requests\":%llu,\"source_tail_requests\":%llu,\"metadata_cost_dimension\":\"R2_API_CALLS_AND_R3_BUFFERS\",\"post_snapshot_source_file_requests\":%llu,\"post_snapshot_metadata_buffer_requests\":%llu},",(unsigned long long)C.source_read_requests,(unsigned long long)(C.read_requests-C.source_read_requests),(unsigned long long)C.source_work_read,(unsigned long long)C.source_tail_read,(unsigned long long)post_source,(unsigned long long)(post_read-post_source));appendf("\"issuer_source_binding\":");g2_issuer_source_json(&supervisor_issuer_source);appendf(",");root_binding_json();safety_json();trace_json();detached_frame_api_json();detached_receipt_json();guardian_io_json();appendf("}\n");
}
static BOOL release_all(void){size_t i;BOOL good=TRUE;C.tail=TRUE;for(i=C.held_count;i>0;i--){Held*h=&C.held[i-1];if(!h->closed&&!h->issued){if(!close_held(h->value))good=FALSE;}}if(C.create_sd){if(!free_local(C.create_sd))good=FALSE;C.create_sd=NULL;}return good&&C.live==0&&!C.uncertain;}
static BOOL sha_vectors(void){static const struct{size_t n;const char*hash;}v[]={{0,"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"},{55,"9f4390f8d30c2dd92ec9f095b65e2b9ae9b0a925a5258e241c9f1e910f734318"},{56,"b35439a4ac6f0948b6d6f9e3c6af0f5f590ce20f1bde7090ef7970686ec6738a"},{63,"7d3e74a05d7db15bce4ad9ec0658ea98e3f06eeecf16b4c6fff2da457ddc2f34"},{64,"ffe054fe7ae0cb6dc65c3af9b61d5209f439851db43d0ba5997337df154668eb"},{65,"635361c48bb9eab14198e76ea8ab7f1a41685d6ad62aa9146d301d4f17eb0ae0"},{1000000,"cdc76e5c9914fb9281a1c7e284d73e67f1809a48a497200e046d39ccc7112cd0"}};size_t i,k;BYTE block[128];char digest[65];memset(block,'a',sizeof(block));for(i=0;i<sizeof(v)/sizeof(v[0]);i++){Sha x;sha_init(&x);for(k=0;k<v[i].n;){size_t n=v[i].n-k;if(n>sizeof(block))n=sizeof(block);sha_update(&x,block,n);k+=n;}sha_final(&x,digest);if(strcmp(digest,v[i].hash))return FALSE;}return TRUE;}
static BOOL selftest(void){char digest[65];Tok tokens[128];Json j;uint64_t number;wchar_t path[64];static const char*const bad[]={"{\"a\":1,}","[1,]","01","trueX","{\"a\":}","\"\\q\"","{\"x\":1,\"x\":2}","{\"x\":1,\"nested\":{\"z\":0,\"z\":1}}","{\"\\u0078\":1}"};size_t i;hash_memory("abc",3,digest);if(strcmp(digest,"ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"))return FALSE;
 {const char*good="{\"x\":18446744073709551615,\"p\":\"D:\\\\a\\u6bd5\"}";if(!parse(&j,good,strlen(good),tokens))return FALSE;}
 if(!integer(&j,member(&j,0,"x"),&number)||number!=UINT64_MAX||!wide_string(&j,member(&j,0,"p"),path,64)||wcscmp(path,L"D:\\a毕"))return FALSE;
 for(i=0;i<sizeof(bad)/sizeof(bad[0]);i++){BOOL accepted=parse(&j,bad[i],strlen(bad[i]),tokens);if(accepted)return FALSE;}
 return !safe_path(L"D:\\a\\..\\b")&&!safe_path(L"D:\\a.\\b")&&safe_path(L"D:\\毕业设计\\a.json")&&!safe_path(L"D:\\CON.raw")&&!safe_path(L"D:\\a\\LPT1.txt");
}
static int census(const wchar_t*target){HMODULE modules[96];DWORD needed=0,i;HANDLE output;Identity id;C.report_used=0;if(!beneath(target,RESEARCH_PATH))return 2;
 if(!CALL(O_MODULES,sizeof(modules),0,K32EnumProcessModulesEx((HANDLE)(LONG_PTR)-1,modules,sizeof(modules),&needed,LIST_MODULES_ALL))||needed>sizeof(modules)||needed%sizeof(HMODULE))return 2;
 appendf("{\"schema\":\"g2-native-supervisor-actual-cold-image-census/1\",\"native_context_bytes\":%llu,\"formal_P_create_issued\":false,\"credentials_read\":0,\"mapped_images\":[",(unsigned long long)NATIVE_STORAGE_BYTES);
 for(i=0;i<needed/sizeof(HMODULE);i++){wchar_t path[PATH_CAP];DWORD n=(DWORD)CALL(O_MODULE_NAME,sizeof(path),0,K32GetModuleFileNameExW((HANDLE)(LONG_PTR)-1,modules[i],path,PATH_CAP));HANDLE file;char identity[49];if(!n||n>=PATH_CAP)return 2;file=open_file(path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ|FILE_SHARE_WRITE,OPEN_EXISTING,FALSE,FALSE,NULL);if(!file||!file_identity(file,path,&id,FALSE))return 2;identity_text(id.id,identity);if(i)appendf(",");appendf("{\"path\":");wide_json(path);appendf(",\"bytes\":%llu,\"identity\":\"%s\"}",(unsigned long long)id.bytes,identity);if(!close_held(file))return 2;}
 appendf("],\"body_hashes\":\"NOT_READ_BY_CENSUS\",\"before_own_output\":{\"work_calls\":%llu,\"read_requests\":%llu}}\n",(unsigned long long)C.work_calls,(unsigned long long)C.read_requests);if(C.report_overflow)return 2;
 output=open_file(target,GENERIC_READ|GENERIC_WRITE,FILE_SHARE_READ,CREATE_NEW,FALSE,FALSE,NULL);if(!output)return 2;for(i=0;i<C.report_used;){DWORD k=(DWORD)((C.report_used-i)>8192?8192:C.report_used-i);if(!write_bytes(output,(BYTE*)C.report+i,k))return 2;i+=k;}if(!CALL(O_FLUSH,0,0,FlushFileBuffers(output))||!close_held(output))return 2;return release_all()?0:2;
}

static BOOL meter_selftest(void){uint64_t native=C.native_work,clock=C.clocks,status=C.status_calls,selected=C.work_calls;DWORD result;uint64_t saved_cap;DWORD saved_clock;
 result=(DWORD)CALL(O_PID,4,0,GetProcessId((HANDLE)(LONG_PTR)-1));if(!result||C.native_work-native!=6||C.clocks-clock!=3||C.status_calls-status!=2||C.work_calls-selected!=1)return FALSE;
 native=C.native_work;clock=C.clocks;selected=C.work_calls;saved_cap=C.native_work_cap;C.native_work_cap=native+5;
 result=(DWORD)CALL(O_PID,4,0,GetProcessId((HANDLE)(LONG_PTR)-1));if(result||C.native_work!=native||C.clocks!=clock||C.work_calls!=selected||strcmp(C.issue,"NATIVE_ENTRY_OPERATION_RESERVE"))return FALSE;
 C.native_work_cap=saved_cap;C.issue[0]=0;C.issue_error=0;saved_clock=C.clock_cap;C.clock_cap=(DWORD)(C.clocks+C.freq_calls+2);
 result=(DWORD)CALL(O_PID,4,0,GetProcessId((HANDLE)(LONG_PTR)-1));if(result||C.native_work!=native||C.clocks!=clock||C.work_calls!=selected||strcmp(C.issue,"CLOCK_OPERATION_RESERVE"))return FALSE;
 C.clock_cap=saved_clock;C.issue[0]=0;C.issue_error=0;C.tail=TRUE;C.native_tail_cap=6;
 result=(DWORD)CALL(O_PID,4,0,GetProcessId((HANDLE)(LONG_PTR)-1));return result&&C.native_tail==6&&C.tail_calls==1;
}
#include "g2_native_role_source_chain_v1.h"
#include "g2_formal_provider_root_v3.h"
static BOOL g2_formal_supervisor_accept(wchar_t **argv)
{
    size_t i;
    Pin *self_pin = NULL;
    HANDLE mapping;
    BOOL ok;
    if (wcscmp(argv[19], L"--formal-providers") || !g2_formal_provider_accept(argv + 20, &g2_root_providers))
        return FALSE;
    for (i = 0; i < C.pin_count; ++i)
        if (!_wcsicmp(C.pins[i].path, C.self_path) && !strcmp(C.pins[i].sha, C.self_sha)) {
            if (self_pin) return fail("SUPERVISOR_SELF_PIN_AMBIGUOUS", 0);
            self_pin = &C.pins[i];
        }
    if (!self_pin || !self_pin->handle) return fail("SUPERVISOR_SELF_PIN_MISSING", 0);
    mapping = g2_source_map_grant(self_pin->handle);
    if (!mapping) return FALSE;
    if (!CALL(O_INHERIT, 0, 0, SetHandleInformation(mapping, HANDLE_FLAG_INHERIT, 0))) return FALSE;
    ok = g2_formal_provider_bind(&g2_root_providers, self_pin->handle, mapping);
    if (!close_held(mapping)) return FALSE;
    return ok;
}


int wmain(int argc,wchar_t**argv){
 if(argc>=2&&!wcscmp(argv[1],L"--formal-provider-component"))return g2_formal_provider_component(argc,argv);
 if(argc>=2&&!wcscmp(argv[1],L"--formal-provider-forward-component"))return g2_formal_provider_forward_component(argc,argv);
 if(argc>=2&&!wcscmp(argv[1],G2_CHAIN_S_MODE))return g2_chain_role(argc,argv,FALSE);
 if(argc>=2&&!wcscmp(argv[1],G2_ROLE_SOURCE_INSPECT))return g2_role_source_inspect(argc,argv);
BOOL component=FALSE,ok=FALSE,cleanup_ok=FALSE,persisted=FALSE;wchar_t receipt[PATH_CAP];char digest[65];size_t i; HANDLE receipt_reader=NULL;
 ZeroMemory(&C,sizeof(C));C.native_work_cap=7500;C.native_tail_cap=2500;C.clock_cap=8192;C.handle_cap=HANDLE_CAP;if(!native_take(1))return 2;C.freq_calls=1;if(!QueryPerformanceFrequency(&C.frequency)||C.frequency.QuadPart<=0)return 2;C.work_cap=1200;C.tail_cap=336;C.read_cap=SOURCE_CAP;C.work_read_cap=SOURCE_CAP;C.tail_read_cap=SOURCE_CAP;C.write_cap=PAYLOAD_CAP;C.deadline=1e100;C.epoch=now();C.start_qpc=C.last_qpc;C.deadline=C.epoch+120;
 if(argc==2&&!wcscmp(argv[1],L"--selftest")){if(!selftest()||!sha_vectors())return 2;printf("{\"selftest\":\"PASS\",\"context_bytes\":%llu,\"trace_record_bytes\":%llu,\"formal_P_create_issued\":false}\n",(unsigned long long)NATIVE_STORAGE_BYTES,(unsigned long long)sizeof(Trace));return 0;}
 if(argc==2&&!wcscmp(argv[1],L"--meter-selftest")){if(!meter_selftest())return 2;printf("{\"meter_selftest\":\"PASS\",\"successful_operation_native_entries\":6,\"insufficient_native_primary_calls\":0,\"insufficient_clock_primary_calls\":0,\"tail_exact_native_entries\":6,\"formal_P_create_issued\":false}\n");return 0;}
 if(argc==3&&!wcscmp(argv[1],L"--census"))return census(argv[2]);
 if(argc==4&&!wcscmp(argv[1],L"--component"))component=TRUE;else if((argc==46&&!wcscmp(argv[1],L"--run"))||(argc==12&&(!wcscmp(argv[1],L"--root-binding-inspect")||!wcscmp(argv[1],L"--root-origin-inspect")))){source_inspect=!wcscmp(argv[1],L"--root-origin-inspect");RB.inspect=source_inspect||!wcscmp(argv[1],L"--root-binding-inspect");}else return 2;C.formal=!component&&!RB.inspect;
 if(wcslen(argv[3])!=64)return 2;for(i=0;i<64;i++){if(argv[3][i]>127)return 2;digest[i]=(char)argv[3][i];}digest[64]=0;
 if(!capture_policy_clock())goto finish;
 if(!component&&!root_arguments(12,argv))goto finish;
 if(!CALL(O_SELF_IMAGE,sizeof(C.self_path),0,GetModuleFileNameW(NULL,C.self_path,PATH_CAP)))goto finish;
 if(!prepare_authority()||!create_descriptor()||!load_manifest(argv[2],digest))goto finish;
 if(C.formal){
  g2_s_manifest_collection_until=C.epoch+115;
  if(!g2_manifest_qpc_window(&C.mj,G2_QPC_SUPERVISOR,&g2_s_manifest_collection_until))goto finish;
 }
 if(!configure()||!common_sources()||!root_prepare(component))goto finish;
 if(!component&&!root_binding_admit())goto finish;
 if(!component&&!RB.inspect){
  if(!g2_formal_supervisor_accept(argv))goto finish;
  g2_s_provider_bound=TRUE;

 }
 if(source_inspect){ok=inspect_catalog();C.complete_local=ok;goto finish;}
 if(RB.inspect){if(!jeq(&C.mj,member(&C.mj,0,"binding_component"),"FIXED_ROOT_Y_S_BINDING_V1")||!boolean_member(&C.mj,0,"binding_component_authorized")){fail("FIXED_BINDING_COMPONENT_AUTHORITY",0);goto finish;}ok=TRUE;goto finish;}
 if(!component&&!RB.inspect && !supervisor_attach_receipt_argv(argc,argv,&receipt_reader))goto finish;
 if(component){if(!jeq(&C.mj,member(&C.mj,0,"schema"),"g2-native-supervisor-component/1"))goto finish;}else if(!formal_proofs(receipt_reader)||!g2_parse_raw_grants(19,argv,12,external_p_lanes,2))goto finish;
 ok=run_subject(component);
finish:
 cleanup_ok=cleanup_subject();if(!cleanup_ok)ok=FALSE;
 {PROCESS_MEMORY_COUNTERS_EX memory;ZeroMemory(&memory,sizeof(memory));memory.cb=sizeof(memory);if(CALL(O_MEMORY,sizeof(memory),0,K32GetProcessMemoryInfo((HANDLE)(LONG_PTR)-1,(PROCESS_MEMORY_COUNTERS*)&memory,sizeof(memory)))){C.self_peak_working=memory.PeakWorkingSetSize;C.self_peak_commit=memory.PeakPagefileUsage;}else ok=FALSE;}
 deferred_receipt=C.formal&&ok&&cleanup_ok&&C.root_ready&&C.complete_local&&!C.issue[0]&&!C.uncertain;
 {size_t predicted=0;unsigned iteration;for(iteration=0;iteration<8;iteration++){report(component,predicted);if(C.report_used==predicted)break;predicted=C.report_used;}if(iteration==8){fail("FINAL_REPORT_FIXED_POINT",0);ok=FALSE;}}
 if(C.root_ready&&!C.report_overflow&&join(receipt,C.root,L"supervisor_receipt.json"))
  persisted=deferred_receipt?g2_publish_deferred_receipt(receipt,(const BYTE*)C.report,C.report_used,C.manifest_sha)
                           :publish(receipt,(BYTE*)C.report,C.report_used);
 else if(!C.report_overflow&&safe_path(argv[2])&&beneath(argv[2],RESEARCH_PATH)&&wcslen(argv[2])+14<PATH_CAP&&swprintf_s(receipt,PATH_CAP,L"%s.startup.json",argv[2])>0)persisted=publish(receipt,(BYTE*)C.report,C.report_used);
 if(C.create_issued&&!custody_safe){C.tail_calls++;C.native_tail++;Sleep(INFINITE);return 2;}
 if(!release_all())ok=FALSE;
 return ok&&persisted&&!C.issue[0]&&!C.uncertain?0:2;
}
