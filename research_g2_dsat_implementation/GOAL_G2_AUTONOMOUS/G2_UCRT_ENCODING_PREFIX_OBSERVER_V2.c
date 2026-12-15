/* Read-only UCRT buffer observation; no project Native/Job entry. */
#define WIN32_LEAN_AND_MEAN
#define UNICODE
#define _UNICODE
#include <windows.h>
#include <stdio.h>
#include <io.h>
#include <fcntl.h>
#include <share.h>
#include <stdint.h>
#include <string.h>
static const unsigned char expected[]={34,34,34,82,53,56,32,115,121,110,116,104,101,116,105,99,32,74,111,98,32,113,117,97,108,105,102,105,99,97,116,105,111,110,32,115,111,117,114,99,101,46,32,83,116,97,116,105,99,32,97,115,115,101,109,98,108,121,32,111,110,108,121,59,32,110,111,32,114,117,110,32,103,114,97,110,116,101,100,46,13,10,13,10,79,110,101,32,102,117,116,117,114,101,32,115,99,101,110,97,114,105,111,44,32,116,104,114,101,101,32,74,111,98,115,44,32,116,104,114,101,101,32,115,121,110,116,104,101,116,105,99,32,99,104,105,108,100,114,101,110,46,32,65,108,108,32,105,109,112,111,114,116,115,44,32,114,101,97,100,115,44,13,10,78,97,116,105,118,101,32,108,111,97,100,105,110,103,32,97,110,100,32,101,120,101,99,117,116,105,111,110,32,97,114,101,32,98,101,104,105,110,100,32,109,97,105,110,46,32,84,104,105,115,32,109,111,100,117,108,101,32,104,97,115,32,110,111,32,112,121,116,101,115,116,32,99,97,115,101,115,46,13,10,67,111,110,116,114,111,108,108,101,114,32,111,98,115,101,114,118,97,116,105,111,110,115,32,97,110,100,32,99,104,105,108,100,32,112,114,111,116,111,99,111,108,32,115,116,97,116,101,109,101,110,116,115,32,114,101,116,97,105,110,32,115,101,112,97,114,97,116,101,32,112,114,111,118,101,110,97,110,99,101,46,13,10,34,34,34,13,10};
int wmain(void){
 int fd=-1,copy=-1,rc=2,closed_file=-1,closed_fd=-1;FILE*f=NULL;
 HANDLE h=NULL,dh=NULL;FILE_ID_INFO first={0},other={0},last={0};
 LARGE_INTEGER zero={0},position={0};FILE_STANDARD_INFO size={0};
 char **base=NULL,**pointer=NULL;int *left=NULL;size_t consumed=0,capacity=0;
 wchar_t module[512]={0};BOOL same=FALSE,identity=FALSE,path_ok=FALSE,position_ok=FALSE;
 const char*issue="OPEN";HMODULE ucrt=GetModuleHandleW(L"ucrtbase.dll");
 if(_wsopen_s(&fd,L"D:\\毕业设计\\auth-lifecycle\\tests\\test_job_membership_native_qualification_zip_source_view_v12.py",_O_RDONLY|_O_BINARY|_O_NOINHERIT,_SH_DENYWR,0)!=0)goto finish;
 h=(HANDLE)_get_osfhandle(fd);
 issue="SOURCE_IDENTITY";
 if(!GetFileInformationByHandleEx(h,FileIdInfo,&first,sizeof(first))||!GetFileInformationByHandleEx(h,FileStandardInfo,&size,sizeof(size))||size.EndOfFile.QuadPart!=98088||size.Directory||size.DeletePending)goto finish;
 copy=_dup(fd);if(copy<0)goto finish;dh=(HANDLE)_get_osfhandle(copy);
 if(!GetFileInformationByHandleEx(dh,FileIdInfo,&other,sizeof(other)))goto finish;
 same=memcmp(&first,&other,sizeof(first))==0;if(!same)goto finish;
 issue="FDOPEN";f=_fdopen(copy,"r");if(!f)goto finish;copy=-1;
 issue="EXACT_PREFIX";
 for(consumed=0;consumed<sizeof(expected);consumed++){int value=fgetc(f);if(value==EOF||value!=expected[consumed])goto finish;}
 issue="BUFFER_POINTERS";
 if(_get_stream_buffer_pointers(f,&base,&pointer,&left)!=0||!base||!pointer||!left||!*base||!*pointer||*left<0)goto finish;
 capacity=(size_t)(*pointer-*base)+(size_t)*left;
 issue="REGULAR_FILE_POSITION";position_ok=SetFilePointerEx(h,zero,&position,FILE_CURRENT);if(!position_ok)goto finish;
 issue="END_IDENTITY";identity=GetFileInformationByHandleEx(h,FileIdInfo,&last,sizeof(last))&&memcmp(&first,&last,sizeof(first))==0;if(!identity)goto finish;
 path_ok=ucrt&&GetModuleFileNameW(ucrt,module,512)>0&&_wcsicmp(module,L"C:\\Windows\\System32\\ucrtbase.dll")==0;
 issue="OBSERVED_BUFFER_SHAPE";if(!path_ok||capacity!=4096||position.QuadPart!=4096)goto finish;
 rc=0;issue=NULL;
finish:
 if(f){closed_file=fclose(f);f=NULL;if(closed_file!=0){rc=2;issue="FILE_CLOSE";}}
 if(copy>=0){if(_close(copy)!=0){rc=2;issue="UNADOPTED_COPY_CLOSE";}copy=-1;}
 if(fd>=0){closed_fd=_close(fd);fd=-1;if(closed_fd!=0){rc=2;issue="ORIGINAL_FD_CLOSE";}}
 printf("{\"schema\":\"g2-ucrt-fdopen-existing-prefix-observation/1\",\"state\":\"%s\",\"issue\":",rc==0?"PASS_OBSERVED_FIXED_PREFIX":"INCOMPLETE");
 if(issue)printf("\"%s\"",issue);else printf("null");
 printf(",\"source_prefix_bytes\":%llu,\"consumed\":%llu,\"source_bytes\":%lld,\"buffer_span\":%llu,\"kernel_position\":%lld,\"same_dup_file_id\":%s,\"end_id_equal\":%s,\"ucrt_system32\":%s,\"FILE_close_return\":%d,\"original_fd_close_return\":%d,\"original_file_id_raw_hex\":\"",(unsigned long long)sizeof(expected),(unsigned long long)consumed,(long long)size.EndOfFile.QuadPart,(unsigned long long)capacity,(long long)position.QuadPart,same?"true":"false",identity?"true":"false",path_ok?"true":"false",closed_file,closed_fd);
 {size_t i;const unsigned char*p=(const unsigned char*)&first;for(i=0;i<sizeof(first);i++)printf("%02x",p[i]);}
 printf("\",\"direct_ReadFile_dispatch_count_observed\":false,\"original_C_tokenizer_called\":false,\"formal_Native_starts\":0,\"Jobs_created\":0}\n");
 return rc;
}
