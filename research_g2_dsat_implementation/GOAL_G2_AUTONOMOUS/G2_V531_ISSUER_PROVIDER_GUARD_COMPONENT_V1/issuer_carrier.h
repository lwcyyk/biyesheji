#ifndef G2_ISSUER_CARRIER_COMPONENT_V1_H
#define G2_ISSUER_CARRIER_COMPONENT_V1_H

/* Transport only. The caller must separately qualify issuer authority,
   content provenance, process handles and every writer's lifetime. */
#define G2_ISSUER_PIPE_CREATE ((Op)(O_LAST+120))
#define G2_ISSUER_PIPE_CONNECT ((Op)(O_LAST+121))
#define G2_ISSUER_PIPE_MODE ((Op)(O_LAST+122))
#define G2_ISSUER_PIPE_SERVER ((Op)(O_LAST+123))
#define G2_ISSUER_PIPE_CLIENT ((Op)(O_LAST+124))
#define G2_ISSUER_FRAME_CAP 2048U

typedef struct {
    HANDLE writer,reader;
    BOOL prepared,write_issued,write_returned,writer_closed,unknown;
    DWORD bytes_written;
} G2IssuerCarrier;

static BOOL g2_issuer_carrier_prepare(G2IssuerCarrier *carrier,const wchar_t *name,
                                      PSECURITY_DESCRIPTOR descriptor)
{
    SECURITY_ATTRIBUTES attr={sizeof(attr),descriptor,FALSE};
    DWORD flags=0,mode=PIPE_READMODE_MESSAGE|PIPE_NOWAIT,pid=0;
    ULONG server=0,client=0;
    BOOL connected;
    if(!carrier || carrier->prepared || carrier->writer || carrier->reader || !descriptor ||
       !name || wcsncmp(name,L"\\\\.\\pipe\\g2-issuer-",19) || wcslen(name)>=128)
        return fail("ISSUER_CARRIER_ARGUMENTS",0);
    carrier->writer=hold((HANDLE)(ULONG_PTR)CALL(G2_ISSUER_PIPE_CREATE,0,0,
        CreateNamedPipeW(name,PIPE_ACCESS_OUTBOUND|FILE_FLAG_FIRST_PIPE_INSTANCE,
        PIPE_TYPE_MESSAGE|PIPE_REJECT_REMOTE_CLIENTS,1,4096,4096,0,&attr)),"issuer_private_writer");
    if(!carrier->writer)return fail("ISSUER_CARRIER_CREATE",C.last_error);
    if(!CALL(O_HANDLE_INFO,sizeof(flags),0,GetHandleInformation(carrier->writer,&flags)) ||
       (flags&(HANDLE_FLAG_INHERIT|HANDLE_FLAG_PROTECT_FROM_CLOSE)))
        return fail("ISSUER_WRITER_FLAGS",C.last_error);
    carrier->reader=hold((HANDLE)(ULONG_PTR)CALL(O_OPEN,0,0,
        CreateFileW(name,GENERIC_READ|FILE_WRITE_ATTRIBUTES,0,NULL,OPEN_EXISTING,0,NULL)),"issuer_reader_grant");
    if(!carrier->reader)return fail("ISSUER_READER_OPEN",C.last_error);
    connected=(BOOL)CALL(G2_ISSUER_PIPE_CONNECT,0,0,ConnectNamedPipe(carrier->writer,NULL));
    if(!connected && C.last_error!=ERROR_PIPE_CONNECTED)return fail("ISSUER_PIPE_CONNECT",C.last_error);
    if(!CALL(G2_ISSUER_PIPE_MODE,sizeof(mode),0,SetNamedPipeHandleState(carrier->reader,&mode,NULL,NULL)) ||
       !(pid=(DWORD)CALL(O_PID,sizeof(pid),0,GetProcessId((HANDLE)(LONG_PTR)-1))) ||
       !CALL(G2_ISSUER_PIPE_SERVER,sizeof(server),0,GetNamedPipeServerProcessId(carrier->reader,&server)) ||
       !CALL(G2_ISSUER_PIPE_CLIENT,sizeof(client),0,GetNamedPipeClientProcessId(carrier->writer,&client)) ||
       server!=pid || client!=pid ||
       !CALL(O_INHERIT,0,0,SetHandleInformation(carrier->reader,HANDLE_FLAG_INHERIT,HANDLE_FLAG_INHERIT)) ||
       !CALL(O_HANDLE_INFO,sizeof(flags),0,GetHandleInformation(carrier->reader,&flags)) ||
       (flags&(HANDLE_FLAG_INHERIT|HANDLE_FLAG_PROTECT_FROM_CLOSE))!=HANDLE_FLAG_INHERIT || C.issue[0] || C.uncertain)
        return fail("ISSUER_CARRIER_BIND",C.last_error);
    carrier->prepared=TRUE;
    return TRUE;
}

/* A failed/short write or close is UNKNOWN; the function never retries it.
   The caller must retain the owning process and affected handles until an
   independent terminal/ownership decision exists. */
static BOOL g2_issuer_carrier_send_once(G2IssuerCarrier *carrier,const BYTE *body,DWORD bytes)
{
    DWORD written=0; BOOL result;
    if(!carrier || !carrier->prepared || carrier->write_issued || !carrier->writer ||
       !body || !bytes || bytes>G2_ISSUER_FRAME_CAP || carrier->unknown)
        return fail("ISSUER_CARRIER_SEND_SCOPE",0);
    carrier->write_issued=TRUE;
    result=(BOOL)CALL_IO(O_WRITE,0,bytes,WriteFile(carrier->writer,body,bytes,&written,NULL),written);
    if(!result || written!=bytes){carrier->unknown=TRUE;C.uncertain=TRUE;return fail("ISSUER_CARRIER_WRITE_UNKNOWN",C.last_error);}
    carrier->write_returned=TRUE;carrier->bytes_written=written;
    if(!close_held(carrier->writer)){carrier->unknown=TRUE;C.uncertain=TRUE;return FALSE;}
    carrier->writer=NULL;carrier->writer_closed=TRUE;
    return TRUE;
}
#endif
