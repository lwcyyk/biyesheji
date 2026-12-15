/* Existing Win32 debug-register observation of one owned fixed cold component.
 * Fixed P13 pre-admission main only; no arbitrary PID or executable-memory patch.
 * The target command and CREATE_NEW outputs are generated frozen constants.
 * This is instrumentation of a generic baseline, no research mechanism.
 */
#define WIN32_LEAN_AND_MEAN
#define UNICODE
#define _UNICODE
#define _WIN32_WINNT 0x0A00
#define PSAPI_VERSION 2
#include <windows.h>
#include <psapi.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <wchar.h>

#include "G2_P13_ORIGINAL_REJECT_NATIVE_CONSTANTS_V1.h"
#define THREAD_MAX 64U
#define READ_MAX 256U
#define SOURCE_PATH_CHARS 768U

typedef struct {DWORD tid;HANDLE held;BOOL closed;} Thread;
typedef struct {
 DWORD sequence,tid,phase,requested,type,error;ULONG_PTR original;
 BOOL duplicated,path_observed,id_observed,closed;char file_id[49];
 wchar_t path[SOURCE_PATH_CHARS];
} Read;
static struct {
 Thread threads[THREAD_MAX];DWORD thread_count;
 Read reads[READ_MAX];DWORD read_count,phase,events,unknown_exceptions,breakpoints;
 PROCESS_INFORMATION pi;HANDLE retained,input_read,input_write,out_writer,err_writer,out_reader;
 HANDLE debug_process,debug_thread;BOOL created,original_terminal,debug_exit,debug_detached;
 BOOL B_issued,G_issued,B_returned,G_returned,stop_issued,stop_returned,retained_closed;
 BOOL pi_process_closed,pi_thread_closed,source_file_writers_closed,attributes_ready;
 DWORD exit_code,debug_exit_code,issue_error;
 ULONGLONG created_ticks,exited_ticks,start,ntdll_base,ntread_address,ntread_rva;
 BYTE local_stub[64],remote_stub[64];BOOL stub_equal,armed;
 IO_COUNTERS before_B,before_G,final_io;BOOL before_B_ok,before_G_ok,final_io_ok;
 wchar_t image[SOURCE_PATH_CHARS],ntdll_path[SOURCE_PATH_CHARS];
 DWORD primary_type,primary_elevation;BOOL primary_verified,in_job,job_observed,live_image_verified;
 const char *issue;
} C;
static __declspec(align(16)) BYTE attributes[4096];
static const char marker[]="G2_COLD_BOOTSTRAP_READY\n";

static BOOL bad(const char*issue){if(!C.issue){C.issue=issue;C.issue_error=GetLastError();}return FALSE;}
static ULONGLONG ticks(FILETIME a){return ((ULONGLONG)a.dwHighDateTime<<32)|a.dwLowDateTime;}
static BOOL exact_process(BOOL terminal){FILETIME born={0},gone={0},kernel={0},user={0};DWORD n=SOURCE_PATH_CHARS,exit_code=0;BOOL any_job=FALSE;
 if(GetProcessId(C.retained)!=C.pi.dwProcessId||!GetProcessTimes(C.retained,&born,&gone,&kernel,&user))return bad("ORIGINAL_PROCESS_ID");
 if(C.created_ticks&&C.created_ticks!=ticks(born))return bad("ORIGINAL_CREATION_CHANGED");C.created_ticks=ticks(born);
 if(!GetExitCodeProcess(C.retained,&exit_code))return bad("ORIGINAL_EXIT_QUERY");C.exit_code=exit_code;
 if(terminal){
  if(!C.live_image_verified||!ticks(gone)||WaitForSingleObject(C.retained,0)!=WAIT_OBJECT_0||exit_code==STILL_ACTIVE)return bad("ORIGINAL_TERMINAL_UNKNOWN");
  C.exited_ticks=ticks(gone);C.original_terminal=TRUE;
  return TRUE;
 }
 if(ticks(gone)||WaitForSingleObject(C.retained,0)!=WAIT_TIMEOUT||exit_code!=STILL_ACTIVE)return bad("ORIGINAL_NOT_LIVE");
 if(!QueryFullProcessImageNameW(C.retained,0,C.image,&n)||n>=SOURCE_PATH_CHARS||_wcsicmp(C.image,CHILD_IMAGE))return bad("FIXED_CHILD_IMAGE");
 C.live_image_verified=TRUE;
 C.job_observed=IsProcessInJob(C.retained,NULL,&any_job);if(C.job_observed)C.in_job=any_job;
 return TRUE;
}
static BOOL primary(void){HANDLE t=NULL;DWORD used=0;BOOL ok=FALSE;
 if(!OpenProcessToken(C.retained,TOKEN_QUERY,&t))return bad("PRIMARY_TOKEN_OPEN");
 ok=GetTokenInformation(t,TokenType,&C.primary_type,4,&used)&&used==4&&GetTokenInformation(t,TokenElevation,&C.primary_elevation,4,&used)&&used==4;
 if(!CloseHandle(t))return bad("PRIMARY_TOKEN_CLOSE");
 if(!ok||C.primary_type!=TokenPrimary||C.primary_elevation!=0)return bad("ORDINARY_PRIMARY_REQUIRED");C.primary_verified=TRUE;return TRUE;
}
static Thread*thread_find(DWORD tid){DWORD i;for(i=0;i<C.thread_count;i++)if(C.threads[i].tid==tid&&!C.threads[i].closed)return &C.threads[i];return NULL;}
static BOOL thread_adopt(DWORD tid,HANDLE h){Thread*t;
 if(thread_find(tid))return TRUE;if(C.thread_count==THREAD_MAX)return bad("THREAD_OBSERVER_BOUND");
 t=&C.threads[C.thread_count];t->tid=tid;
 if(!DuplicateHandle(GetCurrentProcess(),h,GetCurrentProcess(),&t->held,0,FALSE,DUPLICATE_SAME_ACCESS))return bad("THREAD_HANDLE_DUPLICATE");C.thread_count++;return TRUE;
}
static BOOL arm(Thread*t){CONTEXT ctx;ZeroMemory(&ctx,sizeof(ctx));ctx.ContextFlags=CONTEXT_DEBUG_REGISTERS;
 if(!GetThreadContext(t->held,&ctx))return bad("THREAD_DEBUG_CONTEXT_QUERY");
 /* Preserve all other register state. The owned debuggee has one observer. */
 if((ctx.Dr7&0xffU)&&!C.armed)return bad("PREEXISTING_CHILD_DEBUG_REGISTERS");
 ctx.Dr0=(DWORD64)C.ntread_address;ctx.Dr6=0;ctx.Dr7=(ctx.Dr7&~(DWORD64)(3U|(15U<<16)))|1U;
 if(!SetThreadContext(t->held,&ctx))return bad("THREAD_DEBUG_CONTEXT_SET");return TRUE;
}
static BOOL same_stub(ULONG_PTR base){HMODULE local=GetModuleHandleW(L"ntdll.dll");union {FARPROC f;ULONG_PTR p;} entry;SIZE_T got=0;DWORD i;
 entry.f=GetProcAddress(local,"NtReadFile");if(!local||!entry.f)return bad("LOCAL_NTDLL_ENTRY");
 C.ntread_rva=(ULONGLONG)(entry.p-(ULONG_PTR)local);C.ntdll_base=(ULONGLONG)base;C.ntread_address=(ULONGLONG)base+C.ntread_rva;
 memcpy(C.local_stub,(const void*)entry.p,sizeof(C.local_stub));
 if(!ReadProcessMemory(C.retained,(const void*)(ULONG_PTR)C.ntread_address,C.remote_stub,sizeof(C.remote_stub),&got)||got!=sizeof(C.remote_stub)||memcmp(C.local_stub,C.remote_stub,sizeof(C.local_stub)))return bad("REMOTE_NTDLL_STUB_DISAGREEMENT");
 C.stub_equal=TRUE;for(i=0;i<C.thread_count;i++)if(!C.threads[i].closed&&!arm(&C.threads[i]))return FALSE;C.armed=TRUE;return TRUE;
}
static BOOL load_dll(DEBUG_EVENT*e){wchar_t path[SOURCE_PATH_CHARS]={0};DWORD n;BOOL ok=TRUE;
 n=K32GetMappedFileNameW(C.retained,e->u.LoadDll.lpBaseOfDll,path,SOURCE_PATH_CHARS);
 if(n&&n<SOURCE_PATH_CHARS){const wchar_t*leaf=wcsrchr(path,L'\\');if(leaf&&!_wcsicmp(leaf,L"\\ntdll.dll")){wcscpy_s(C.ntdll_path,SOURCE_PATH_CHARS,path);ok=same_stub((ULONG_PTR)e->u.LoadDll.lpBaseOfDll);}}
 if(e->u.LoadDll.hFile&&!CloseHandle(e->u.LoadDll.hFile))ok=bad("DLL_EVENT_FILE_CLOSE");return ok;
}
static BOOL read_entry(Thread*t,CONTEXT*ctx){Read*r;DWORD n=0;SIZE_T got=0;HANDLE copy=NULL;
 if(C.read_count==READ_MAX)return bad("READ_OBSERVER_BOUND");
 if(!ReadProcessMemory(C.retained,(const void*)(ULONG_PTR)(ctx->Rsp+0x38),&n,sizeof(n),&got)||got!=sizeof(n))return bad("READ_REQUEST_STACK");
 r=&C.reads[C.read_count];ZeroMemory(r,sizeof(*r));r->sequence=++C.read_count;r->tid=t->tid;r->phase=C.phase;r->requested=n;r->original=(ULONG_PTR)ctx->Rcx;
 /* Duplicate only the current owned debuggee's file handle; metadata only. */
 r->duplicated=DuplicateHandle(C.retained,(HANDLE)r->original,GetCurrentProcess(),&copy,0,FALSE,DUPLICATE_SAME_ACCESS);
 if(r->duplicated){FILE_ID_INFO id;DWORD count;r->type=GetFileType(copy);
  count=GetFinalPathNameByHandleW(copy,r->path,SOURCE_PATH_CHARS,FILE_NAME_NORMALIZED|VOLUME_NAME_DOS);
  r->path_observed=count>0&&count<SOURCE_PATH_CHARS;if(!r->path_observed){r->path[0]=0;r->error=GetLastError();}
  ZeroMemory(&id,sizeof(id));r->id_observed=GetFileInformationByHandleEx(copy,FileIdInfo,&id,sizeof(id));
  if(r->id_observed){DWORD i;const BYTE*p=(const BYTE*)&id;for(i=0;i<sizeof(id);i++)sprintf_s(r->file_id+2*i,3,"%02x",p[i]);}
  r->closed=CloseHandle(copy);if(!r->closed)return bad("READ_METADATA_COPY_CLOSE");
 }else r->error=GetLastError();
 ctx->Dr6=0;ctx->EFlags|=0x10000U; /* RF prevents re-triggering this instruction. */
 if(!SetThreadContext(t->held,ctx))return bad("READ_CONTEXT_RESUME");return TRUE;
}
static BOOL exception(DEBUG_EVENT*e,DWORD*status){DWORD code=e->u.Exception.ExceptionRecord.ExceptionCode;Thread*t=thread_find(e->dwThreadId);CONTEXT ctx;
 if(code==EXCEPTION_SINGLE_STEP&&t){ZeroMemory(&ctx,sizeof(ctx));ctx.ContextFlags=CONTEXT_CONTROL|CONTEXT_INTEGER|CONTEXT_DEBUG_REGISTERS;
  if(!GetThreadContext(t->held,&ctx))return bad("READ_CONTEXT_QUERY");
  if((ctx.Dr6&1U)&&ctx.Rip==C.ntread_address){*status=DBG_CONTINUE;return read_entry(t,&ctx);}
 }
 if(code==EXCEPTION_BREAKPOINT&&e->u.Exception.dwFirstChance&&C.breakpoints++==0){*status=DBG_CONTINUE;return TRUE;}
 C.unknown_exceptions++;*status=DBG_EXCEPTION_NOT_HANDLED;return bad("UNEXPECTED_DEBUG_EXCEPTION");
}
static HANDLE fresh_output(const wchar_t*path){SECURITY_ATTRIBUTES sa={sizeof(sa),NULL,TRUE};return CreateFileW(path,GENERIC_WRITE,FILE_SHARE_READ|FILE_SHARE_WRITE,&sa,CREATE_NEW,FILE_ATTRIBUTE_NORMAL,NULL);}
static BOOL gates(void){FILE_STANDARD_INFO info;LARGE_INTEGER pos;DWORD got=0,wrote=0;char p[sizeof(marker)]={0};
 if(!C.out_reader){C.out_reader=CreateFileW(CHILD_STDOUT,GENERIC_READ,FILE_SHARE_READ|FILE_SHARE_WRITE,NULL,OPEN_EXISTING,FILE_ATTRIBUTE_NORMAL,NULL);if(C.out_reader==INVALID_HANDLE_VALUE){C.out_reader=NULL;return bad("STDOUT_READER");}}
 if(!GetFileInformationByHandleEx(C.out_reader,FileStandardInfo,&info,sizeof(info)))return bad("STDOUT_SIZE");
 if(info.EndOfFile.QuadPart>131072+(LONGLONG)strlen(marker))return bad("STDOUT_COMPONENT_BOUND");
 if(!C.B_issued&&info.EndOfFile.QuadPart>=(LONGLONG)strlen(marker)){
  pos.QuadPart=0;if(!SetFilePointerEx(C.out_reader,pos,NULL,FILE_BEGIN)||!ReadFile(C.out_reader,p,(DWORD)strlen(marker),&got,NULL)||got!=strlen(marker)||memcmp(p,marker,strlen(marker)))return bad("INITIAL_MARKER");
  if(!C.armed||!C.stub_equal)return bad("NTDLL_OBSERVER_NOT_ARMED");if(!exact_process(FALSE)||!primary())return FALSE;
  C.before_B_ok=GetProcessIoCounters(C.retained,&C.before_B);if(!C.before_B_ok)return bad("PRE_RUNTIME_IO");C.phase=1;C.B_issued=TRUE;
  C.B_returned=WriteFile(C.input_write,"B",1,&wrote,NULL)&&wrote==1;if(!C.B_returned)return bad("B_CONTROL_WRITE");
 }else if(C.B_returned&&!C.G_issued&&info.EndOfFile.QuadPart>(LONGLONG)strlen(marker)){
  char last;pos.QuadPart=-1;if(!SetFilePointerEx(C.out_reader,pos,NULL,FILE_END)||!ReadFile(C.out_reader,&last,1,&got,NULL)||got!=1)return bad("RESULT_LAST_BYTE");
  if(last=='\n'){if(!exact_process(FALSE))return FALSE;C.before_G_ok=GetProcessIoCounters(C.retained,&C.before_G);if(!C.before_G_ok)return bad("POST_RUNTIME_IO");C.phase=2;C.G_issued=TRUE;
   C.G_returned=WriteFile(C.input_write,"G",1,&wrote,NULL)&&wrote==1;if(!C.G_returned)return bad("G_CONTROL_WRITE");}
 }
 return TRUE;
}
static BOOL start(void){STARTUPINFOEXW si;SECURITY_ATTRIBUTES sa={sizeof(sa),NULL,TRUE};SIZE_T needed=0;HANDLE inherited[3];wchar_t command[16000];BOOL ok;
 ZeroMemory(&si,sizeof(si));si.StartupInfo.cb=sizeof(si);C.out_writer=fresh_output(CHILD_STDOUT);if(C.out_writer==INVALID_HANDLE_VALUE){C.out_writer=NULL;return bad("STDOUT_CREATE_NEW");}
 C.err_writer=fresh_output(CHILD_STDERR);if(C.err_writer==INVALID_HANDLE_VALUE){C.err_writer=NULL;return bad("STDERR_CREATE_NEW");}
 if(!CreatePipe(&C.input_read,&C.input_write,&sa,0)||!SetHandleInformation(C.input_write,HANDLE_FLAG_INHERIT,0))return bad("CONTROL_PIPE");
 InitializeProcThreadAttributeList(NULL,1,0,&needed);if(needed>sizeof(attributes)||!needed)return bad("ATTRIBUTE_STORAGE");
 si.lpAttributeList=(LPPROC_THREAD_ATTRIBUTE_LIST)attributes;if(!InitializeProcThreadAttributeList(si.lpAttributeList,1,0,&needed))return bad("ATTRIBUTE_INITIALIZE");C.attributes_ready=TRUE;
 inherited[0]=C.input_read;inherited[1]=C.out_writer;inherited[2]=C.err_writer;
 if(!UpdateProcThreadAttribute(si.lpAttributeList,0,PROC_THREAD_ATTRIBUTE_HANDLE_LIST,inherited,sizeof(inherited),NULL,NULL))return bad("EXACT_HANDLE_LIST");
 si.StartupInfo.dwFlags=STARTF_USESTDHANDLES;si.StartupInfo.hStdInput=inherited[0];si.StartupInfo.hStdOutput=inherited[1];si.StartupInfo.hStdError=inherited[2];
 if(wcscpy_s(command,16000,CHILD_COMMAND))return bad("COMMAND_WIDTH");
 ok=CreateProcessW(CHILD_IMAGE,command,NULL,NULL,TRUE,DEBUG_ONLY_THIS_PROCESS|CREATE_NO_WINDOW|EXTENDED_STARTUPINFO_PRESENT,NULL,CHILD_CWD,&si.StartupInfo,&C.pi);
 DeleteProcThreadAttributeList(si.lpAttributeList);C.attributes_ready=FALSE;if(!ok)return bad("OWN_CHILD_DEBUG_CREATE");C.created=TRUE;
 if(!DuplicateHandle(GetCurrentProcess(),C.pi.hProcess,GetCurrentProcess(),&C.retained,0,FALSE,DUPLICATE_SAME_ACCESS))return bad("ORIGINAL_PROCESS_RETAIN");
 if(!CloseHandle(C.input_read))return bad("PARENT_INPUT_READ_CLOSE");C.input_read=NULL;
 if(!CloseHandle(C.out_writer))return bad("PARENT_STDOUT_WRITER_CLOSE");C.out_writer=NULL;
 if(!CloseHandle(C.err_writer))return bad("PARENT_STDERR_WRITER_CLOSE");C.err_writer=NULL;C.source_file_writers_closed=TRUE;
 return exact_process(FALSE)&&primary();
}
static void wide_json(const wchar_t*s){size_t i;putchar('"');for(i=0;s[i];i++){unsigned c=s[i];if(c=='"'||c=='\\')printf("\\%c",c);else if(c<32||c>=127)printf("\\u%04x",c);else putchar((int)c);}putchar('"');}
static void io_json(const IO_COUNTERS*v,BOOL ok){printf("{\"observed\":%s,\"read_operations\":%llu,\"read_transferred\":%llu,\"write_operations\":%llu,\"write_transferred\":%llu,\"other_operations\":%llu,\"other_transferred\":%llu}",ok?"true":"false",v->ReadOperationCount,v->ReadTransferCount,v->WriteOperationCount,v->WriteTransferCount,v->OtherOperationCount,v->OtherTransferCount);}
static void report(BOOL ok){DWORD i;ULONGLONG requested[3]={0,0,0};for(i=0;i<C.read_count;i++)if(C.reads[i].phase<3)requested[C.reads[i].phase]+=C.reads[i].requested;
 printf("{\"schema\":\"g2-owned-cold-NtReadFile-debug-register-trace/1\",\"state\":\"%s\",\"issue\":",ok?"PASS_OBSERVED_ORIGINAL_PREWRITER_REFUSAL_TRACE":"INCOMPLETE");if(C.issue)printf("\"%s\"",C.issue);else printf("null");
 printf(",\"issue_error\":%lu,\"pid\":%lu,\"created\":\"%llu\",\"exited\":\"%llu\",\"exit\":%lu,\"debug_exit\":%lu,\"debug_exit_seen\":%s,\"original_terminal\":%s,\"original_handle_closed\":%s,\"primary_type\":%lu,\"primary_elevation\":%lu,\"primary_verified\":%s,\"in_job\":%s,\"B_issued\":%s,\"B_returned\":%s,\"G_issued\":%s,\"G_returned\":%s,\"stop_issued\":%s,\"stop_returned\":%s,\"events\":%lu,\"breakpoint_events\":%lu,\"unknown_exceptions\":%lu,\"ntdll_rva\":%llu,\"remote_stub_equal_local\":%s,\"ntdll_path\":",C.issue_error,C.pi.dwProcessId,C.created_ticks,C.exited_ticks,C.exit_code,C.debug_exit_code,C.debug_exit?"true":"false",C.original_terminal?"true":"false",C.retained_closed?"true":"false",C.primary_type,C.primary_elevation,C.primary_verified?"true":"false",C.in_job?"true":"false",C.B_issued?"true":"false",C.B_returned?"true":"false",C.G_issued?"true":"false",C.G_returned?"true":"false",C.stop_issued?"true":"false",C.stop_returned?"true":"false",C.events,C.breakpoints,C.unknown_exceptions,C.ntread_rva,C.stub_equal?"true":"false");wide_json(C.ntdll_path);
 printf(",\"before_B\":");io_json(&C.before_B,C.before_B_ok);printf(",\"before_G\":");io_json(&C.before_G,C.before_G_ok);printf(",\"final_IO\":");io_json(&C.final_io,C.final_io_ok);
 printf(",\"requested_by_phase\":[%llu,%llu,%llu],\"reads\":[",requested[0],requested[1],requested[2]);
 for(i=0;i<C.read_count;i++){Read*r=&C.reads[i];if(i)putchar(',');printf("{\"sequence\":%lu,\"tid\":%lu,\"phase\":%lu,\"requested\":%lu,\"handle\":\"%llu\",\"type\":%lu,\"duplicated\":%s,\"path_observed\":%s,\"identity_observed\":%s,\"metadata_copy_closed\":%s,\"path\":",r->sequence,r->tid,r->phase,r->requested,(unsigned long long)r->original,r->type,r->duplicated?"true":"false",r->path_observed?"true":"false",r->id_observed?"true":"false",r->closed?"true":"false");wide_json(r->path);printf(",\"file_id_raw_hex\":\"%s\",\"metadata_error\":%lu}",r->file_id,r->error);}
 printf("],\"mutated_executable_bytes\":0,\"new_Jobs\":0,\"original_admit_calls\":1,\"original_Native_ctor_calls\":0,\"original_main_calls\":1,\"formal_Native_starts\":0,\"formal_quota_consumed\":0}\n");
}
int wmain(void){DEBUG_EVENT e;BOOL ok=TRUE;DWORD i;C.start=GetTickCount64();
 if(!start())ok=FALSE;
 while(C.created&&!C.debug_exit){DWORD status=DBG_CONTINUE;BOOL observed;
  if(!C.issue&&GetTickCount64()-C.start>30000){SetLastError(WAIT_TIMEOUT);bad("COMPONENT_DEADLINE");ok=FALSE;}
  if(C.issue&&!C.stop_issued){C.stop_issued=TRUE;C.stop_returned=TerminateProcess(C.retained?C.retained:C.pi.hProcess,1128476724);}
  ZeroMemory(&e,sizeof(e));observed=WaitForDebugEvent(&e,50);
  if(!observed){if(GetLastError()!=ERROR_SEM_TIMEOUT){bad("WAIT_DEBUG_EVENT");ok=FALSE;if(WaitForSingleObject(C.retained?C.retained:C.pi.hProcess,0)==WAIT_OBJECT_0)break;}if(!C.issue&&!NO_GATES&&!gates())ok=FALSE;continue;}
  C.events++;
  if(e.dwProcessId!=C.pi.dwProcessId){bad("FOREIGN_DEBUG_EVENT");ok=FALSE;status=DBG_EXCEPTION_NOT_HANDLED;}
  else switch(e.dwDebugEventCode){
   case CREATE_PROCESS_DEBUG_EVENT:C.debug_process=e.u.CreateProcessInfo.hProcess;C.debug_thread=e.u.CreateProcessInfo.hThread;
    if(!thread_adopt(e.dwThreadId,e.u.CreateProcessInfo.hThread))ok=FALSE;
    if(e.u.CreateProcessInfo.hFile&&!CloseHandle(e.u.CreateProcessInfo.hFile)){bad("PROCESS_EVENT_FILE_CLOSE");ok=FALSE;}break;
   case CREATE_THREAD_DEBUG_EVENT:if(!thread_adopt(e.dwThreadId,e.u.CreateThread.hThread))ok=FALSE;else if(C.armed&&!arm(thread_find(e.dwThreadId)))ok=FALSE;break;
   case LOAD_DLL_DEBUG_EVENT:if(!load_dll(&e))ok=FALSE;break;
   case EXCEPTION_DEBUG_EVENT:if(!exception(&e,&status))ok=FALSE;break;
   case EXIT_THREAD_DEBUG_EVENT:{Thread*t=thread_find(e.dwThreadId);if(t){t->closed=TRUE;if(!CloseHandle(t->held)){bad("THREAD_DUPLICATE_CLOSE");ok=FALSE;}}}break;
   case EXIT_PROCESS_DEBUG_EVENT:C.debug_exit=TRUE;C.debug_exit_code=e.u.ExitProcess.dwExitCode;break;
   case UNLOAD_DLL_DEBUG_EVENT:case OUTPUT_DEBUG_STRING_EVENT:case RIP_EVENT:break;
   default:bad("UNEXPECTED_DEBUG_EVENT_KIND");ok=FALSE;break;
  }
  if(!ContinueDebugEvent(e.dwProcessId,e.dwThreadId,status)){bad("DEBUG_CONTINUE");ok=FALSE;}
 }
 if(C.created){
  /* Retain the original object through a real termination signal. */
  while(WaitForSingleObject(C.retained?C.retained:C.pi.hProcess,1000)==WAIT_TIMEOUT){}
  if(C.retained){if(!exact_process(TRUE))ok=FALSE;C.final_io_ok=GetProcessIoCounters(C.retained,&C.final_io);if(!C.final_io_ok)ok=FALSE;}
 }
 for(i=0;i<C.thread_count;i++)if(!C.threads[i].closed){C.threads[i].closed=TRUE;if(!CloseHandle(C.threads[i].held)){bad("FINAL_THREAD_DUPLICATE_CLOSE");ok=FALSE;}}
 if(C.pi.hThread&&C.pi.hThread!=C.debug_thread){C.pi_thread_closed=CloseHandle(C.pi.hThread);if(!C.pi_thread_closed){bad("PI_THREAD_CLOSE");ok=FALSE;}}
 if(C.pi.hProcess&&C.pi.hProcess!=C.debug_process){C.pi_process_closed=CloseHandle(C.pi.hProcess);if(!C.pi_process_closed){bad("PI_PROCESS_CLOSE");ok=FALSE;}}
 if(C.retained){C.retained_closed=CloseHandle(C.retained);if(!C.retained_closed){bad("RETAINED_PROCESS_CLOSE");ok=FALSE;}}
 if(C.input_write&&!CloseHandle(C.input_write)){bad("CONTROL_WRITER_CLOSE");ok=FALSE;}
 if(C.input_read&&!CloseHandle(C.input_read)){bad("EARLY_CONTROL_READ_CLOSE");ok=FALSE;}
 if(C.out_writer&&!CloseHandle(C.out_writer)){bad("EARLY_OUTPUT_WRITER_CLOSE");ok=FALSE;}
 if(C.err_writer&&!CloseHandle(C.err_writer)){bad("EARLY_ERROR_WRITER_CLOSE");ok=FALSE;}
 if(C.out_reader&&!CloseHandle(C.out_reader)){bad("OUTPUT_READER_CLOSE");ok=FALSE;}
 if(C.attributes_ready)DeleteProcThreadAttributeList((LPPROC_THREAD_ATTRIBUTE_LIST)attributes);
 ok=ok&&!C.issue&&C.debug_exit&&C.original_terminal&&C.exit_code==EXPECTED_CHILD_EXIT&&C.debug_exit_code==EXPECTED_CHILD_EXIT&&(NO_GATES||(C.B_returned&&C.G_returned))&&C.retained_closed&&!C.stop_issued&&C.stub_equal;
 report(ok);return ok?0:2;
}
