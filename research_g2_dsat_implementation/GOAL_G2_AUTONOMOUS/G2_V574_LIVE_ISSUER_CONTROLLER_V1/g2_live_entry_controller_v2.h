#ifndef G2_LIVE_ENTRY_CONTROLLER_V2_H
#define G2_LIVE_ENTRY_CONTROLLER_V2_H

/* Existing Windows creation/streaming method. The caller supplies admitted
   sources and independently authenticated commit/start evidence. */
#define G2_LIVE_PIPE_PEEK ((Op)(O_LAST+150))
#define G2_LIVE_STOP ((Op)(O_LAST+151))
#define G2_LIVE_STREAM_BLOCK 4096U

typedef struct {
    PROCESS_INFORMATION original;
    STARTUPINFOEXW startup;
    union { SIZE_T alignment; BYTE bytes[4096]; } attributes;
    SIZE_T attribute_bytes;
    uint64_t born, ended;
    DWORD exit_code, resume_previous;
    unsigned creates, resumes, stops;
    BOOL attributes_ready, create_issued, create_returned;
    BOOL copies_closed, observer_bound, plan_closed, resumed;
    BOOL terminal, uncertain, originals_released;
} G2LiveEntry;

typedef struct {
    HANDLE reader, raw;
    Sha digest;
    uint64_t bytes, requests, reads, polls;
    DWORD cap;
    BOOL eof, digest_done;
    char sha256[65];
} G2LiveStream;

static BOOL g2_live_identity(G2LiveEntry *live, const wchar_t *image, BOOL terminal)
{
    FILETIME born={0},gone={0},kernel={0},user={0};
    wchar_t actual[PATH_CAP];
    DWORD width=PATH_CAP, wait;
    if(!live || !live->create_returned || !live->original.hProcess ||
       (DWORD)CALL(O_PID,sizeof(DWORD),0,GetProcessId(live->original.hProcess))!=live->original.dwProcessId ||
       !CALL(O_TIMES,32,0,GetProcessTimes(live->original.hProcess,&born,&gone,&kernel,&user)) ||
       !ft64(born) || (live->born && live->born!=ft64(born)))
        return fail("LIVE_ENTRY_ORIGINAL_IDENTITY",C.last_error);
    wait=(DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(live->original.hProcess,0));
    if(terminal ? (wait!=WAIT_OBJECT_0 || !ft64(gone)) : (wait!=WAIT_TIMEOUT || ft64(gone)))
        return fail("LIVE_ENTRY_ORIGINAL_LIFETIME",C.last_error);
    /* Query the image while live; terminal provenance uses that same original. */
    if(!live->born && (!image || !CALL(O_IMAGE,sizeof(actual),0,
         QueryFullProcessImageNameW(live->original.hProcess,0,actual,&width)) ||
         !width || width>=PATH_CAP || _wcsicmp(actual,image)))
        return fail("LIVE_ENTRY_ORIGINAL_IMAGE",C.last_error);
    live->born=ft64(born);
    if(terminal) {
        if(!CALL(O_EXIT,sizeof(live->exit_code),0,
                 GetExitCodeProcess(live->original.hProcess,&live->exit_code)))return FALSE;
        live->ended=ft64(gone);
        live->terminal=TRUE;
    }
    return !C.uncertain;
}

static BOOL g2_live_create(G2LiveEntry *live,const wchar_t *image,wchar_t *command,
        const wchar_t *directory,HANDLE *allow,size_t count,PSECURITY_DESCRIPTOR descriptor)
{
    SECURITY_ATTRIBUTES security={sizeof(security),descriptor,FALSE};
    wchar_t environment[]=L"SystemRoot=C:\\Windows\0WINDIR=C:\\Windows\0\0";
    BOOL result;
    if(!live || live->create_issued || live->original.hProcess || !safe_path(image) ||
       !safe_path(directory) || !command || !allow || count<3 || count>64 ||
       C.live>C.handle_cap || 2U>C.handle_cap-C.live || C.issue[0] || C.uncertain || C.tail)
        return fail("LIVE_ENTRY_CREATE_ADMISSION",0);
    for(size_t i=0;i<count;++i) {
        DWORD flags=0;
        if(!allow[i] || allow[i]==INVALID_HANDLE_VALUE ||
           !CALL(O_HANDLE_INFO,sizeof(flags),0,GetHandleInformation(allow[i],&flags)) ||
           flags!=HANDLE_FLAG_INHERIT)return fail("LIVE_ENTRY_CLOSED_ALLOWLIST",C.last_error);
        for(size_t j=0;j<i;++j)if(allow[i]==allow[j])return fail("LIVE_ENTRY_ALLOW_ALIAS",0);
    }
    if(CALL(O_ATTRIBUTE_SIZE,sizeof(live->attribute_bytes),0,
         InitializeProcThreadAttributeList(NULL,1,0,&live->attribute_bytes)) ||
       C.last_error!=ERROR_INSUFFICIENT_BUFFER || !live->attribute_bytes ||
       live->attribute_bytes>sizeof(live->attributes.bytes))
        return fail("LIVE_ENTRY_ATTRIBUTE_SIZE",C.last_error);
    live->startup.lpAttributeList=(LPPROC_THREAD_ATTRIBUTE_LIST)live->attributes.bytes;
    if(!CALL(O_ATTRIBUTE_INIT,0,0,InitializeProcThreadAttributeList(
         live->startup.lpAttributeList,1,0,&live->attribute_bytes)))return FALSE;
    live->attributes_ready=TRUE;
    if(!CALL(O_ATTRIBUTE_UPDATE,0,0,UpdateProcThreadAttribute(live->startup.lpAttributeList,0,
         PROC_THREAD_ATTRIBUTE_HANDLE_LIST,allow,count*sizeof(HANDLE),NULL,NULL)))return FALSE;
    live->startup.StartupInfo.cb=sizeof(live->startup);
    live->startup.StartupInfo.dwFlags=STARTF_USESTDHANDLES;
    live->startup.StartupInfo.hStdInput=allow[0];
    live->startup.StartupInfo.hStdOutput=allow[1];
    live->startup.StartupInfo.hStdError=allow[2];
    result=(BOOL)CALL(O_CREATE,0,0,(live->create_issued=TRUE,++live->creates,
         CreateProcessW(image,command,descriptor?&security:NULL,descriptor?&security:NULL,TRUE,
         CREATE_SUSPENDED|CREATE_NO_WINDOW|CREATE_UNICODE_ENVIRONMENT|EXTENDED_STARTUPINFO_PRESENT,
         environment,directory,&live->startup.StartupInfo,&live->original)));
    live->create_returned=result;
    if(!result || !live->original.hProcess || !live->original.hThread) {
        /* PI outputs on an unconfirmed return are raw custody, never owned
           closeable grants. Preserve their storage and the creating process. */
        if(live->create_issued){live->uncertain=TRUE;C.uncertain=TRUE;}
        return fail("LIVE_ENTRY_CREATE_RETURN_UNKNOWN",C.last_error);
    }
    hold(live->original.hProcess,"issuer_original_Entry_process");
    hold(live->original.hThread,"issuer_original_Entry_thread");
    return g2_live_identity(live,image,FALSE);
}

/* This closes only the issuer's launch copies. Source guards remain held. */
static BOOL g2_live_close_launch_copies(G2LiveEntry *live,HANDLE *allow,size_t count)
{
    if(!live || !live->create_returned || live->copies_closed || live->resumes)
        return fail("LIVE_ENTRY_COPY_CLOSE_SCOPE",0);
    for(size_t i=0;i<count;++i)if(!close_held(allow[i]))return FALSE;
    live->copies_closed=TRUE;
    return TRUE;
}

/* The acknowledgement is accepted only by an authenticated observer channel
   after that observer acquired and checked its own query/wait reference. */
static BOOL g2_live_observer_ack(G2LiveEntry *live,DWORD pid,uint64_t born)
{
    if(!live || !live->create_returned || live->observer_bound || !live->copies_closed ||
       live->resumes || pid!=live->original.dwProcessId || born!=live->born ||
       !g2_live_identity(live,NULL,FALSE))return fail("LIVE_ENTRY_OBSERVER_ACK",0);
    live->observer_bound=TRUE;
    return TRUE;
}

static BOOL g2_live_resume(G2LiveEntry *live,G2IssuerCarrier *plan,
                          BOOL committed,BOOL independent_start_approved)
{
    if(!live || !plan || !live->observer_bound || !live->copies_closed || live->resumes ||
       !committed || !independent_start_approved || !plan->write_returned ||
       !plan->writer_closed || plan->writer || plan->unknown || C.issue[0] || C.uncertain ||
       !g2_live_identity(live,NULL,FALSE))return fail("LIVE_ENTRY_POST_COMMIT_START_ADMISSION",0);
    live->plan_closed=TRUE;
    live->resume_previous=(DWORD)CALL(O_RESUME,0,0,
        (++live->resumes,ResumeThread(live->original.hThread)));
    if(live->resume_previous!=1) {
        live->uncertain=TRUE;C.uncertain=TRUE;
        return fail("LIVE_ENTRY_RESUME_UNKNOWN",C.last_error);
    }
    live->resumed=TRUE;
    return TRUE;
}

static void g2_live_stream_init(G2LiveStream *stream,HANDLE reader,HANDLE raw,DWORD cap)
{
    ZeroMemory(stream,sizeof(*stream));
    stream->reader=reader;stream->raw=raw;stream->cap=cap;
    sha_init(&stream->digest);
}

/* At most one bounded chunk per lane before returning to the other lane and
   the process wait. PIPE_NOWAIT is optional: ReadFile follows positive peek. */
static BOOL g2_live_stream_step(G2LiveStream *stream)
{
    BYTE block[G2_LIVE_STREAM_BLOCK];
    DWORD available=0,got=0,request;
    BOOL ready,result;
    if(!stream || !stream->reader || !stream->raw || !stream->cap)
        return fail("LIVE_STREAM_SCOPE",0);
    if(stream->eof)return TRUE;
    ++stream->polls;
    ready=(BOOL)CALL(G2_LIVE_PIPE_PEEK,sizeof(available),0,
        PeekNamedPipe(stream->reader,NULL,0,NULL,&available,NULL));
    if(C.uncertain)return FALSE;
    if(!ready) {
        if(C.last_error!=ERROR_BROKEN_PIPE)return fail("LIVE_STREAM_PEEK",C.last_error);
        ++stream->reads;++stream->requests;
        result=(BOOL)CALL_IO_H(O_READ,1,0,stream->reader,
            ReadFile(stream->reader,block,1,&got,NULL),got);
        if(result || got || C.last_error!=ERROR_BROKEN_PIPE)
            return fail("LIVE_STREAM_EOF_UNCONFIRMED",C.last_error);
        stream->eof=TRUE;
        sha_final(&stream->digest,stream->sha256);stream->digest_done=TRUE;
        return TRUE;
    }
    if(!available)return TRUE;
    request=available>sizeof(block)?sizeof(block):available;
    if(stream->bytes>stream->cap || request>stream->cap-stream->bytes)
        return fail("LIVE_STREAM_CAPACITY",ERROR_NOT_ENOUGH_QUOTA);
    ++stream->reads;stream->requests+=request;
    result=(BOOL)CALL_IO_H(O_READ,request,0,stream->reader,
        ReadFile(stream->reader,block,request,&got,NULL),got);
    if((!result && C.last_error!=ERROR_MORE_DATA) || !got || got>request)
        return fail("LIVE_STREAM_READ",C.last_error);
    if(!write_bytes(stream->raw,block,got))return FALSE;
    sha_update(&stream->digest,block,got);stream->bytes+=got;
    return TRUE;
}

static BOOL g2_live_wait_step(G2LiveEntry *live)
{
    DWORD wait;
    if(!live || !live->create_returned)return FALSE;
    if(live->terminal)return TRUE;
    wait=(DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(live->original.hProcess,0));
    if(wait==WAIT_TIMEOUT)return TRUE;
    if(wait!=WAIT_OBJECT_0)return fail("LIVE_ENTRY_WAIT_UNKNOWN",C.last_error);
    return g2_live_identity(live,NULL,TRUE);
}

/* Only a confirmed never-resumed owned creation can be stopped here. After
   resume a caller retains originals until its tree and streams are known. */
static BOOL g2_live_dispose_suspended(G2LiveEntry *live,DWORD code,DWORD timeout)
{
    if(!live || !live->create_returned || live->resumes || live->stops || live->uncertain)
        return fail("LIVE_ENTRY_SUSPENDED_DISPOSITION_SCOPE",0);
    if(!CALL(G2_LIVE_STOP,0,0,(++live->stops,TerminateProcess(live->original.hProcess,code))) ||
       (DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(live->original.hProcess,timeout))!=WAIT_OBJECT_0) {
        live->uncertain=TRUE;C.uncertain=TRUE;
        return fail("LIVE_ENTRY_SUSPENDED_DISPOSITION_UNKNOWN",C.last_error);
    }
    if(!g2_live_identity(live,NULL,TRUE)) {
        live->uncertain=TRUE;C.uncertain=TRUE;
        return FALSE;
    }
    return TRUE;
}

static BOOL g2_live_release(G2LiveEntry *live,BOOL stdout_eof,BOOL stderr_eof,BOOL nested_terminal)
{
    if(!live || live->originals_released || !live->terminal || !stdout_eof || !stderr_eof ||
       !nested_terminal || live->uncertain)return fail("LIVE_ENTRY_RELEASE_REQUIRES_TERMINAL_EOF",0);
    if(live->attributes_ready) {
        if(!CALL(O_ATTRIBUTE_DELETE,0,0,
            (DeleteProcThreadAttributeList(live->startup.lpAttributeList),1)))return FALSE;
        live->attributes_ready=FALSE;
    }
    if(!close_held(live->original.hThread) || !close_held(live->original.hProcess))return FALSE;
    live->originals_released=TRUE;
    return TRUE;
}
#endif
