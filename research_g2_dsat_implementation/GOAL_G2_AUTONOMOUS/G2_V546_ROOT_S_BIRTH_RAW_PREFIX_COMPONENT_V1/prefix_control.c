/* Exercise the existing raw sink access pattern on one owned fixture file. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdio.h>
#include "g2_s_birth_prefix_v1.h"

#define SHARE_LIVE (FILE_SHARE_READ|FILE_SHARE_WRITE)
#define CAPACITY 8192U

typedef struct {
    FILE_ID_INFO id;
    FILE_STANDARD_INFO standard;
} FileFacts;

static BOOL facts(HANDLE h,FileFacts *out)
{
    return GetFileInformationByHandleEx(h,FileIdInfo,&out->id,sizeof(out->id)) &&
           GetFileInformationByHandleEx(h,FileStandardInfo,&out->standard,sizeof(out->standard)) &&
           !out->standard.Directory && !out->standard.DeletePending && out->standard.NumberOfLinks==1;
}

static BOOL equal_id(const FileFacts *a,const FileFacts *b)
{
    return !memcmp(&a->id,&b->id,sizeof(a->id));
}

static BOOL read_prefix(HANDLE reader,BYTE body[G2_BIRTH_NOTICE_BYTES],DWORD *n)
{
    LARGE_INTEGER zero={0};
    return SetFilePointerEx(reader,zero,NULL,FILE_BEGIN) &&
           ReadFile(reader,body,G2_BIRTH_NOTICE_BYTES,n,NULL);
}

int wmain(void)
{
    HANDLE guard=INVALID_HANDLE_VALUE,writer=INVALID_HANDLE_VALUE,reader=INVALID_HANDLE_VALUE;
    HANDLE terminal_reader=INVALID_HANDLE_VALUE;
    const wchar_t *file=L"root-stdout-fixture.raw";
    FileFacts begin={0}, writer_id={0}, reader_id={0}, final={0};
    OVERLAPPED cap={0};
    DWORD reopened_error=0,writer_error=0,n=0,first=0,partial=0,complete=0;
    BOOL locked=FALSE,ok=FALSE,closed=TRUE,frame_ok=FALSE,prefix_not_terminal=FALSE;
    BYTE wire[G2_BIRTH_NOTICE_BYTES], actual[G2_BIRTH_NOTICE_BYTES];
    G2BirthNotice expected={0}, decoded={0}, wrong={0};
    const char *step="create_owned_fixture";

    _Static_assert(sizeof(FILE_ID_INFO)==24,"File ID ABI");
    guard=CreateFileW(file,GENERIC_READ|GENERIC_WRITE|READ_CONTROL,SHARE_LIVE,NULL,CREATE_NEW,0,NULL);
    if(guard==INVALID_HANDLE_VALUE||!facts(guard,&begin)||begin.standard.EndOfFile.QuadPart)
        goto done;
    cap.Offset=CAPACITY;
    step="lock_and_append_access";
    if(!LockFileEx(guard,LOCKFILE_EXCLUSIVE_LOCK|LOCKFILE_FAIL_IMMEDIATELY,0,1,0,&cap))
        goto done;
    locked=TRUE;
    writer=CreateFileW(file,FILE_APPEND_DATA|SYNCHRONIZE|READ_CONTROL|FILE_READ_ATTRIBUTES,
                       SHARE_LIVE,NULL,OPEN_EXISTING,0,NULL);
    if(writer==INVALID_HANDLE_VALUE||!facts(writer,&writer_id)||!equal_id(&begin,&writer_id))
        goto done;

    step="terminal_share_refusal";
    terminal_reader=CreateFileW(file,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,NULL,OPEN_EXISTING,0,NULL);
    if(terminal_reader!=INVALID_HANDLE_VALUE)
        goto done;
    reopened_error=GetLastError();
    if(reopened_error!=ERROR_SHARING_VIOLATION)
        goto done;

    step="live_reader";
    reader=CreateFileW(file,GENERIC_READ|READ_CONTROL,SHARE_LIVE,NULL,OPEN_EXISTING,0,NULL);
    if(reader==INVALID_HANDLE_VALUE||!facts(reader,&reader_id)||!equal_id(&begin,&reader_id))
        goto done;
    if(WriteFile(reader,"X",1,&n,NULL))
        goto done;
    writer_error=GetLastError();
    if(writer_error!=ERROR_ACCESS_DENIED)
        goto done;
    if(!read_prefix(reader,actual,&first)||first!=0)
        goto done;

    /* Deliberate fixture references. No process handle is adopted here. */
    expected.root_pid=11;expected.child_pid=22;
    expected.root_created=100;expected.child_created=101;expected.root_local_child_handle=0x120;
    memset(expected.manifest_sha,'a',64);
    memcpy(expected.raw_file_id,&begin.id,sizeof(expected.raw_file_id));
    step="partial_prefix";
    if(!g2_notice_encode(&expected,wire)||
       !WriteFile(writer,wire,57,&n,NULL)||n!=57||
       !read_prefix(reader,actual,&partial)||partial!=57||
       g2_notice_decode(actual,partial,&decoded))
        goto done;

    step="complete_prefix_before_writer_close";
    if(!WriteFile(writer,wire+57,G2_BIRTH_NOTICE_BYTES-57,&n,NULL)||n!=G2_BIRTH_NOTICE_BYTES-57||
       !read_prefix(reader,actual,&complete)||complete!=G2_BIRTH_NOTICE_BYTES||
       !facts(reader,&final)||!equal_id(&reader_id,&final)||final.standard.EndOfFile.QuadPart!=G2_BIRTH_NOTICE_BYTES||
       !g2_notice_decode(actual,complete,&decoded)||
       !g2_notice_matches(&expected,actual,complete))
        goto done;
    wrong=expected;
    wrong.child_created++;
    if(g2_notice_matches(&wrong,actual,complete))
        goto done;
    wrong=expected;
    wrong.raw_file_id[0]^=1;
    if(g2_notice_matches(&wrong,actual,complete))
        goto done;
    frame_ok=TRUE;
    prefix_not_terminal=TRUE; /* Writer and write-capable guard both still live. */
    ok=TRUE;
done:
    if(reader!=INVALID_HANDLE_VALUE && !CloseHandle(reader))closed=FALSE;
    if(terminal_reader!=INVALID_HANDLE_VALUE && !CloseHandle(terminal_reader))closed=FALSE;
    if(writer!=INVALID_HANDLE_VALUE && !CloseHandle(writer))closed=FALSE;
    if(locked && !UnlockFileEx(guard,0,1,0,&cap))closed=FALSE;
    if(guard!=INVALID_HANDLE_VALUE && !CloseHandle(guard))closed=FALSE;
    printf("{\"state\":\"%s\",\"stage\":\"%s\",\"terminal_open_win32\":%lu,\"readonly_write_win32\":%lu,"
           "\"prefix_bytes\":[%lu,%lu,%lu],\"frame_matches\":%s,\"original_writer_live_at_observation\":%s,"
           "\"all_fixture_handles_closed\":%s,\"preclose_flush_issued\":false,\"formal_starts\":0}\n",
           ok&&closed?"PASS_LIVE_APPEND_PREFIX":"REFUSED_OR_UNKNOWN",step,reopened_error,writer_error,
           first,partial,complete,frame_ok?"true":"false",prefix_not_terminal?"true":"false",closed?"true":"false");
    return fflush(stdout)==0&&ok&&closed ? 0:2;
}
