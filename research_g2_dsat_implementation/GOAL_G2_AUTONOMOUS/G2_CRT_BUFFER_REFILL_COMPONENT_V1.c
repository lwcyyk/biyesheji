#define WIN32_LEAN_AND_MEAN
#define _WIN32_WINNT 0x0A00
#define _CRT_SECURE_NO_WARNINGS
#include <windows.h>
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <wchar.h>
#include <io.h>
#include <share.h>
static const wchar_t input[]=L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_job_zip_control_v12.py";
static int snapshot(HANDLE h,FILE_ID_INFO*id,FILE_STANDARD_INFO*standard){
 return GetFileType(h)==FILE_TYPE_DISK&&GetFileInformationByHandleEx(h,FileIdInfo,id,sizeof(*id))&&GetFileInformationByHandleEx(h,FileStandardInfo,standard,sizeof(*standard));
}
static void identity(const FILE_ID_INFO*id,char out[49]){
 static const char hex[]="0123456789abcdef";unsigned i;
 sprintf(out,"%016llx",(unsigned long long)id->VolumeSerialNumber);
 for(i=0;i<16;i++){out[16+2*i]=hex[id->FileId.Identifier[i]>>4];out[17+2*i]=hex[id->FileId.Identifier[i]&15];}out[48]=0;
}
static int run_case(int tiny){
 FILE*f=_wfsopen(input,L"rb",_SH_DENYWR);HANDLE h;FILE_ID_INFO before={0},after={0};FILE_STANDARD_INFO sb={0},sa={0};
 IO_COUNTERS a={0},b={0};unsigned char small[2];uint64_t bytes=0,sum=0;int ch,problem=0;char id[49];
 if(!f){fprintf(stderr,"SOURCE_OPEN\n");return 2;}
 if(tiny&&setvbuf(f,(char*)small,_IOFBF,sizeof(small))){fprintf(stderr,"STANDARD_SETVBUF\n");fclose(f);return 2;}
 h=(HANDLE)_get_osfhandle(_fileno(f));
 if(h==INVALID_HANDLE_VALUE||!snapshot(h,&before,&sb)||sb.EndOfFile.QuadPart!=98088||sb.Directory||sb.NumberOfLinks!=1){fprintf(stderr,"SOURCE_ID_BEFORE\n");fclose(f);return 2;}
 if(!GetProcessIoCounters(GetCurrentProcess(),&a)){fprintf(stderr,"IO_BEFORE\n");fclose(f);return 2;}
 while((ch=getc(f))!=EOF){bytes++;sum+=(unsigned char)ch;}
 if(!GetProcessIoCounters(GetCurrentProcess(),&b)){fprintf(stderr,"IO_AFTER\n");fclose(f);return 2;}
 if(ferror(f)||!snapshot(h,&after,&sa)||memcmp(&before,&after,sizeof(before))||sa.EndOfFile.QuadPart!=sb.EndOfFile.QuadPart||bytes!=98088)problem=1;
 identity(&before,id);
 if(fclose(f))problem=1;
 printf("{\"mode\":\"%s\",\"source_bytes\":%llu,\"byte_sum\":%llu,\"source_id\":\"%s\",\"same_object_after\":%s,\"read_operations\":%llu,\"read_transfer_bytes\":%llu,\"write_operations\":%llu,\"other_operations\":%llu}\n",
 tiny?"STANDARD_SETVBUF2_ANALOGUE":"DEFAULT_CRT_BUFFER",(unsigned long long)bytes,(unsigned long long)sum,id,problem?"false":"true",
 (unsigned long long)(b.ReadOperationCount-a.ReadOperationCount),(unsigned long long)(b.ReadTransferCount-a.ReadTransferCount),
 (unsigned long long)(b.WriteOperationCount-a.WriteOperationCount),(unsigned long long)(b.OtherOperationCount-a.OtherOperationCount));
 return problem?2:0;
}
int main(void){
 HMODULE crt=GetModuleHandleW(L"ucrtbase.dll");wchar_t path[MAX_PATH]={0};unsigned i;
 if(!crt||!GetModuleFileNameW(crt,path,MAX_PATH)||_wcsicmp(path,L"C:\\Windows\\System32\\ucrtbase.dll")){fprintf(stderr,"CURRENT_SYSTEM_UCRT_BINDING\n");return 2;}
 for(i=0;i<2;i++)if(run_case((int)i))return 2;
 return fflush(stdout)?2:0;
}
