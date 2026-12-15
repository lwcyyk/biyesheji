#define _WIN32_WINNT 0x0A00
#include <windows.h>
#include <winternl.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
enum { RET_BOOL=2, EFFECT_NONE=0, EFFECT_OWNED_VIEW=4 };
typedef struct { volatile LONG stage; int opcode,kind,effect,handle_count; uint64_t value,handles[2]; DWORD error,pid,tid,transferred; volatile LONG access_step; DWORD descriptor_ok,descriptor_error,descriptor_required,descriptor_match; DWORD access_reason,access_status,access_granted,privileges_required; volatile LONG create_step; DWORD conversion_ok,conversion_error,create_reason,local_free_error; uint64_t local_memory,local_free_result,create_information; LONG create_io_status; } ReturnFrame;
typedef struct { HANDLE h[10]; void *p[10]; } Parameters;
static int mode;
static NTSTATUS mock_query(HANDLE h,OBJECT_INFORMATION_CLASS kind,PVOID buffer,ULONG size,PULONG out){
 (void)h;(void)kind;(void)size;memset(buffer,0,56);*(DWORD*)((BYTE*)buffer+4)=mode==1?6:4;*out=56;if(mode==2)return (NTSTATUS)0xC0000008UL;return 0;
}
static PVOID mock_map(HANDLE h,DWORD access,DWORD high,DWORD low,SIZE_T size){
 (void)h;(void)access;(void)high;(void)low;(void)size;if(mode==3){SetLastError(ERROR_INVALID_HANDLE);return NULL;}return (PVOID)(uintptr_t)0x12345000;
}
static BOOL mock_unmap(PVOID view){(void)view;if(mode==5||mode==6){SetLastError(ERROR_ACCESS_DENIED);return FALSE;}return TRUE;}
static void mock_copy(void *out,const void *view,size_t size){(void)view;if(mode==4||mode==6)RaiseException(EXCEPTION_IN_PAGE_ERROR,0,0,NULL);memset(out,0x5a,size);}
#define NtQueryObject mock_query
#define MapViewOfFile mock_map
#define UnmapViewOfFile mock_unmap
static void dispatch_sdk_section_copy(ReturnFrame *f, Parameters *p) {
    union { BYTE data[56]; ULONG_PTR alignment; } basic;
    ULONG returned = 0;
    DWORD access = 0, error = 0, fault = 0;
    NTSTATUS status;
    PVOID view = NULL;
    BOOL unmapped = FALSE;
    f->kind = RET_BOOL; f->value = 0; f->effect = EFFECT_NONE;
    memset(basic.data, 0, sizeof(basic.data));
    InterlockedExchange(&f->access_step, 1);
    status = NtQueryObject(p->h[0], ObjectBasicInformation, basic.data, sizeof(basic.data), &returned);
    f->descriptor_error = (DWORD)status; f->descriptor_required = returned;
    memcpy(&access, basic.data + 4, sizeof(access)); f->access_granted = access;
    InterlockedExchange(&f->access_step, 2);
    if (status != 0 || returned != sizeof(basic.data) || access != 4) {
        f->access_reason = 1; f->error = ERROR_ACCESS_DENIED;
        InterlockedExchange(&f->stage, 2); return;
    }
    InterlockedExchange(&f->access_step, 3); SetLastError(ERROR_SUCCESS);
    view = MapViewOfFile(p->h[0], FILE_MAP_READ, 0, 0, 187148);
    error = GetLastError(); f->conversion_error = error;
    f->local_memory = (uint64_t)(uintptr_t)view;
    if (!view) {
        f->access_reason = 2; f->error = error ? error : ERROR_INVALID_HANDLE;
        InterlockedExchange(&f->stage, 2); return;
    }
    f->effect = EFFECT_OWNED_VIEW; InterlockedExchange(&f->access_step, 4);
    __try {
        mock_copy(p->p[1], view, 187148);
    } __except(EXCEPTION_EXECUTE_HANDLER) {
        fault = GetExceptionCode();
    }
    f->create_reason = fault;
    InterlockedExchange(&f->access_step, 5); SetLastError(ERROR_SUCCESS);
    unmapped = UnmapViewOfFile(view); error = GetLastError();
    f->local_free_result = (uint64_t)(uint32_t)unmapped; f->local_free_error = error;
    if (unmapped) { f->local_memory = 0; f->effect = EFFECT_NONE; }
    InterlockedExchange(&f->access_step, 6);
    if (!unmapped) { f->access_reason = 4; f->error = error ? error : ERROR_INVALID_ADDRESS; }
    else if (fault) { f->access_reason = 3; f->error = fault; }
    else { f->access_reason = 0; f->error = 0; f->value = 1; f->transferred = 187148; }
    InterlockedExchange(&f->stage, 2);
}

static int check(int which){ReturnFrame f;Parameters p;static BYTE buffer[187148];memset(&f,0,sizeof(f));memset(&p,0,sizeof(p));memset(buffer,0,sizeof(buffer));mode=which;p.h[0]=(HANDLE)(uintptr_t)1;p.p[1]=buffer;dispatch_sdk_section_copy(&f,&p);
 switch(which){
 case 0:return f.stage==2&&f.value==1&&f.effect==EFFECT_NONE&&f.transferred==187148&&f.access_step==6&&f.create_reason==0&&f.local_free_result==1&&buffer[0]==0x5a;
 case 1:return f.stage==2&&f.value==0&&f.effect==EFFECT_NONE&&f.access_reason==1&&f.access_granted==6;
 case 2:return f.stage==2&&f.value==0&&f.access_reason==1&&f.descriptor_error==0xC0000008UL;
 case 3:return f.stage==2&&f.value==0&&f.access_reason==2&&f.local_memory==0&&f.error==ERROR_INVALID_HANDLE;
 case 4:return f.stage==2&&f.value==0&&f.access_reason==3&&f.create_reason==EXCEPTION_IN_PAGE_ERROR&&f.local_free_result==1&&f.local_memory==0;
 case 5:return f.stage==2&&f.value==0&&f.access_reason==4&&f.create_reason==0&&f.effect==EFFECT_OWNED_VIEW&&f.local_memory==0x12345000&&f.local_free_error==ERROR_ACCESS_DENIED;
 case 6:return f.stage==2&&f.value==0&&f.access_reason==4&&f.create_reason==EXCEPTION_IN_PAGE_ERROR&&f.effect==EFFECT_OWNED_VIEW&&f.local_memory==0x12345000&&f.local_free_error==ERROR_ACCESS_DENIED;
 }return 0;}
int main(void){int ok[7],all=1;for(int i=0;i<7;i++){ok[i]=check(i);all&=ok[i];}printf("{\"success\":%s,\"writable_rejected\":%s,\"query_error\":%s,\"map_error\":%s,\"copy_fault\":%s,\"unmap_failure\":%s,\"both_faults_preserved\":%s}\n",ok[0]?"true":"false",ok[1]?"true":"false",ok[2]?"true":"false",ok[3]?"true":"false",ok[4]?"true":"false",ok[5]?"true":"false",ok[6]?"true":"false");return all?0:1;}
