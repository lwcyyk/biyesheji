#define WIN32_LEAN_AND_MEAN
#define _WIN32_WINNT 0x0A00
#define _CRT_SECURE_NO_WARNINGS
#include <windows.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdarg.h>
typedef struct {HANDLE guardian;DWORD guardian_total,guardian_active;BYTE guard_account[48];size_t trace_count;DWORD last_error,issue_error;char issue[160];IO_COUNTERS guardian_io;BOOL guardian_io_captured,guardian_io_latest_ok;DWORD guardian_io_trace_index;} MemoryContext;
static MemoryContext C;static unsigned query_calls;static DWORD last_size;static int mode;static char output[8192];static size_t used;
static JOBOBJECT_BASIC_AND_IO_ACCOUNTING_INFORMATION expected;
static BOOL fail(const char*code,DWORD error){if(!C.issue[0]){strcpy_s(C.issue,sizeof(C.issue),code);C.issue_error=error;}return FALSE;}
static void appendf(const char*format,...){va_list ap;int n;va_start(ap,format);n=vsnprintf(output+used,sizeof(output)-used,format,ap);va_end(ap);if(n<0||(size_t)n>=sizeof(output)-used){fputs("MODEL_OUTPUT_BOUND\n",stderr);return;}used+=(size_t)n;}
static BOOL memory_query(HANDLE job,JOBOBJECTINFOCLASS klass,LPVOID data,DWORD size,LPDWORD returned){
 query_calls++;last_size=size;if(!job||klass!=JobObjectBasicAndIoAccountingInformation||size!=96){C.last_error=87;return FALSE;}
 if(mode==1){C.last_error=5;*returned=0;return FALSE;}
 memcpy(data,&expected,sizeof(expected));*returned=mode==2?95:96;C.last_error=0;return TRUE;
}
#define QueryInformationJobObject memory_query
#define O_JOB_QUERY 1
#define CALL(OP,RD,WR,EXPR) ((void)(OP),(void)(RD),(void)(WR),C.trace_count++,(EXPR))

static BOOL guardian_account(void){JOBOBJECT_BASIC_AND_IO_ACCOUNTING_INFORMATION a={0};DWORD n=0,index=(DWORD)C.trace_count;
 C.guardian_io_latest_ok=FALSE;if(!C.guardian)return FALSE;
 if(!CALL(O_JOB_QUERY,sizeof(a),0,QueryInformationJobObject(C.guardian,JobObjectBasicAndIoAccountingInformation,&a,sizeof(a),&n))||n!=sizeof(a))return fail("GUARDIAN_ACCOUNT",C.last_error);
 memcpy(C.guard_account,&a.BasicInfo,sizeof(a.BasicInfo));C.guardian_total=a.BasicInfo.TotalProcesses;C.guardian_active=a.BasicInfo.ActiveProcesses;
 C.guardian_io=a.IoInfo;C.guardian_io_trace_index=index;C.guardian_io_captured=TRUE;C.guardian_io_latest_ok=TRUE;return TRUE;}
static void guardian_io_json(void){appendf(",\"guardian_io\":{\"captured\":%s,\"latest_query_ok\":%s,\"last_success_trace_index\":%lu,\"information_class\":8,\"read_ops\":%llu,\"write_ops\":%llu,\"other_ops\":%llu,\"read_transfer_bytes\":%llu,\"write_transfer_bytes\":%llu,\"other_transfer_bytes\":%llu,\"transfer_bytes_are_requested_source_bytes\":false}",C.guardian_io_captured?"true":"false",C.guardian_io_latest_ok?"true":"false",C.guardian_io_trace_index,(unsigned long long)C.guardian_io.ReadOperationCount,(unsigned long long)C.guardian_io.WriteOperationCount,(unsigned long long)C.guardian_io.OtherOperationCount,(unsigned long long)C.guardian_io.ReadTransferCount,(unsigned long long)C.guardian_io.WriteTransferCount,(unsigned long long)C.guardian_io.OtherTransferCount);}

static int emit(const char*name,BOOL ok){used=0;appendf("{\"case\":\"%s\",\"return\":%s,\"query_calls\":%u,\"last_request_bytes\":%lu",name,ok?"true":"false",query_calls,last_size);guardian_io_json();appendf("}\n");return fwrite(output,1,used,stdout)==used?0:2;}
#define CHECK(COND) do{if(!(COND)){fprintf(stderr,"MODEL_CHECK_LINE_%u\n",(unsigned)__LINE__);return 2;}}while(0)
int main(void){BOOL ok;IO_COUNTERS saved;BYTE basic[48];DWORD index;unsigned prior;
 _Static_assert(sizeof(IO_COUNTERS)==48&&sizeof(expected)==96,"SDK_IO_LAYOUT");
 memset(&C,0,sizeof(C));C.trace_count=128;
 ok=guardian_account();CHECK(!ok&&!C.guardian_io_captured&&!C.guardian_io_latest_ok&&query_calls==0);if(emit("NO_GUARD",ok))return 2;
 C.guardian=(HANDLE)(ULONG_PTR)1;expected.BasicInfo.TotalProcesses=4;expected.BasicInfo.ActiveProcesses=0;expected.BasicInfo.TotalPageFaultCount=123;
 expected.IoInfo.ReadOperationCount=50;expected.IoInfo.WriteOperationCount=7;expected.IoInfo.OtherOperationCount=90;expected.IoInfo.ReadTransferCount=1001;expected.IoInfo.WriteTransferCount=600;expected.IoInfo.OtherTransferCount=3;
 mode=0;ok=guardian_account();CHECK(ok&&C.guardian_io_captured&&C.guardian_io_latest_ok&&C.guardian_io_trace_index==128&&last_size==96&&C.guardian_total==4&&C.guardian_active==0);
 CHECK(!memcmp(C.guard_account,&expected.BasicInfo,48)&&!memcmp(&C.guardian_io,&expected.IoInfo,48));if(emit("FIRST_SUCCESS",ok))return 2;
 saved=C.guardian_io;memcpy(basic,C.guard_account,48);index=C.guardian_io_trace_index;
 mode=1;ok=guardian_account();CHECK(!ok&&C.guardian_io_captured&&!C.guardian_io_latest_ok&&C.guardian_io_trace_index==index&&!memcmp(&C.guardian_io,&saved,48)&&!memcmp(C.guard_account,basic,48));if(emit("QUERY_FALSE",ok))return 2;
 mode=2;ok=guardian_account();CHECK(!ok&&C.guardian_io_captured&&!C.guardian_io_latest_ok&&C.guardian_io_trace_index==index&&!memcmp(&C.guardian_io,&saved,48)&&!memcmp(C.guard_account,basic,48));if(emit("SHORT_RETURN",ok))return 2;
 mode=0;expected.IoInfo.ReadOperationCount=77;prior=(unsigned)C.trace_count;ok=guardian_account();CHECK(ok&&C.guardian_io_latest_ok&&C.guardian_io_trace_index==prior&&C.guardian_io.ReadOperationCount==77&&C.issue_error==5);if(emit("LATER_SUCCESS",ok))return 2;
 C.guardian=NULL;prior=query_calls;ok=guardian_account();CHECK(!ok&&C.guardian_io_captured&&!C.guardian_io_latest_ok&&query_calls==prior&&C.guardian_io.ReadOperationCount==77);if(emit("NO_GUARD_AFTER_SUCCESS",ok))return 2;
 memset(&C.guardian_io,255,sizeof(C.guardian_io));C.guardian_io_captured=C.guardian_io_latest_ok=FALSE;C.guardian_io_trace_index=UINT32_MAX;if(emit("TYPE_CORNER",FALSE))return 2;
 return fflush(stdout)?2:0;
}
