#ifndef G2_ISSUER_ENTRY_PLAN_SENDER_V1_H
#define G2_ISSUER_ENTRY_PLAN_SENDER_V1_H
#include "issuer_carrier.h"

#define G2_ISSUER_PLAN_FLAG_QUERY ((Op)(O_LAST+135))
#define G2_ISSUER_PLAN_BUFFER_QUERY ((Op)(O_LAST+136))
#define G2_ISSUER_PLAN_UTF8 ((Op)(O_LAST+137))
#define G2_ISSUER_PLAN_CAP 4096U
#define G2_ISSUER_PLAN_PREFIX "G2NATIVE1\n"

/* Entry inherits an inbound message reader. The issuer has exactly one
   local client writer with read-attributes for state and buffer queries. */
static BOOL g2_issuer_entry_plan_prepare(G2IssuerCarrier *carrier,const wchar_t *name,
                                         PSECURITY_DESCRIPTOR descriptor)
{
    SECURITY_ATTRIBUTES sa={sizeof(sa),descriptor,FALSE};
    DWORD flags=0,pid;
    ULONG server=0,client=0;
    BOOL connected;
    if(!carrier || carrier->reader || carrier->writer || carrier->prepared ||
       !descriptor || !name || wcsncmp(name,L"\\\\.\\pipe\\g2-issuer-",19) || wcslen(name)>=128)
        return fail("ISSUER_ENTRY_PLAN_CARRIER_SCOPE",0);
    carrier->reader=hold((HANDLE)(ULONG_PTR)CALL(G2_ISSUER_PIPE_CREATE,0,0,
        CreateNamedPipeW(name,PIPE_ACCESS_INBOUND|FILE_FLAG_FIRST_PIPE_INSTANCE,
          PIPE_TYPE_MESSAGE|PIPE_READMODE_MESSAGE|PIPE_NOWAIT|PIPE_REJECT_REMOTE_CLIENTS,
          1,0,G2_ISSUER_PLAN_CAP,0,&sa)),"issuer_entry_plan_inbound_reader");
    if(!carrier->reader)return fail("ISSUER_ENTRY_PLAN_READER_CREATE",C.last_error);
    carrier->writer=hold((HANDLE)(ULONG_PTR)CALL(O_OPEN,0,0,
        CreateFileW(name,GENERIC_WRITE|FILE_READ_ATTRIBUTES,0,NULL,OPEN_EXISTING,0,NULL)),
        "issuer_entry_plan_client_writer");
    if(!carrier->writer)return fail("ISSUER_ENTRY_PLAN_WRITER_OPEN",C.last_error);
    connected=(BOOL)CALL(G2_ISSUER_PIPE_CONNECT,0,0,ConnectNamedPipe(carrier->reader,NULL));
    if(!connected && C.last_error!=ERROR_PIPE_CONNECTED)
        return fail("ISSUER_ENTRY_PLAN_CONNECTION",C.last_error);
    pid=(DWORD)CALL(O_PID,sizeof(pid),0,GetProcessId((HANDLE)(LONG_PTR)-1));
    if(!pid || !CALL(G2_ISSUER_PIPE_SERVER,sizeof(server),0,GetNamedPipeServerProcessId(carrier->writer,&server)) ||
       !CALL(G2_ISSUER_PIPE_CLIENT,sizeof(client),0,GetNamedPipeClientProcessId(carrier->reader,&client)) ||
       server!=pid || client!=pid ||
       !CALL(O_HANDLE_INFO,sizeof(flags),0,GetHandleInformation(carrier->writer,&flags)) ||
       (flags&(HANDLE_FLAG_INHERIT|HANDLE_FLAG_PROTECT_FROM_CLOSE)) ||
       !CALL(O_INHERIT,0,0,SetHandleInformation(carrier->reader,HANDLE_FLAG_INHERIT,HANDLE_FLAG_INHERIT)) ||
       !CALL(O_HANDLE_INFO,sizeof(flags),0,GetHandleInformation(carrier->reader,&flags)) ||
       (flags&(HANDLE_FLAG_INHERIT|HANDLE_FLAG_PROTECT_FROM_CLOSE))!=HANDLE_FLAG_INHERIT ||
       C.issue[0] || C.uncertain)
        return fail("ISSUER_ENTRY_PLAN_TWO_ENDPOINTS",C.last_error);
    carrier->prepared=TRUE;
    return TRUE;
}

static BOOL g2_issuer_build_entry_plan_notice(const Pin *plan, BYTE frame[G2_ISSUER_PLAN_CAP], DWORD *width)
{
    const size_t prefix=sizeof(G2_ISSUER_PLAN_PREFIX)-1;
    const size_t start=prefix+65;
    const wchar_t *leaf;
    int utf8;
    if(!plan || !plan->handle || plan->identity.links!=1 ||
       plan->identity.bytes<=0 || plan->identity.bytes>32768 ||
       !valid_digest(plan->sha) || !safe_path(plan->path) || !beneath(plan->path,RESEARCH_PATH) ||
       !(leaf=wcsrchr(plan->path,L'\\')) || wcscmp(leaf+1,L"execution_plan.json") ||
       !same_file_end(plan->handle,&plan->identity))
        return fail("ISSUER_ENTRY_PLAN_NOTICE_PIN",C.last_error);
    memcpy(frame,G2_ISSUER_PLAN_PREFIX,prefix);
    memcpy(frame+prefix,plan->sha,64);
    frame[prefix+64]='\n';
    utf8=(int)CALL(G2_ISSUER_PLAN_UTF8,G2_ISSUER_PLAN_CAP-start,0,
           WideCharToMultiByte(CP_UTF8,WC_ERR_INVALID_CHARS,plan->path,-1,(char *)frame+start,
                              G2_ISSUER_PLAN_CAP-(int)start,NULL,NULL));
    if(utf8<=1 || start+(size_t)utf8>G2_ISSUER_PLAN_CAP || C.issue[0] || C.uncertain)
        return fail("ISSUER_ENTRY_PLAN_NOTICE_WIDTH",C.last_error);
    frame[start+(size_t)utf8-1]='\n';
    *width=(DWORD)(start+(size_t)utf8);
    return TRUE;
}

static BOOL g2_issuer_send_entry_plan(G2IssuerCarrier *carrier,const Pin *plan)
{
    BYTE frame[G2_ISSUER_PLAN_CAP];
    DWORD bytes=0,written=0,mode=PIPE_NOWAIT,observed=0,in_capacity=0,flags=0;
    BOOL ok;
    if(!carrier || !carrier->prepared || !carrier->writer || carrier->write_issued || carrier->unknown ||
       !g2_issuer_build_entry_plan_notice(plan,frame,&bytes) ||
       !CALL(G2_ISSUER_PIPE_MODE,sizeof(mode),0,SetNamedPipeHandleState(carrier->writer,&mode,NULL,NULL)) ||
       !CALL(G2_ISSUER_PLAN_FLAG_QUERY,sizeof(observed),0,
             GetNamedPipeHandleStateW(carrier->writer,&observed,NULL,NULL,NULL,NULL,0)) ||
       !(observed&PIPE_NOWAIT) ||
       !CALL(G2_ISSUER_PLAN_BUFFER_QUERY,sizeof(in_capacity)+sizeof(flags),0,
             GetNamedPipeInfo(carrier->writer,&flags,NULL,&in_capacity,NULL)) ||
       (flags&PIPE_SERVER_END)!=PIPE_CLIENT_END || !(flags&PIPE_TYPE_MESSAGE) || bytes>in_capacity ||
       C.issue[0] || C.uncertain)
        return fail("ISSUER_ENTRY_PLAN_SEND_PRECONDITION",C.last_error);

    ok=(BOOL)CALL_IO(O_WRITE,0,bytes,
                    (carrier->write_issued=TRUE,WriteFile(carrier->writer,frame,bytes,&written,NULL)),written);
    if(!ok || written!=bytes || C.issue[0] || C.uncertain) {
        if(carrier->write_issued){carrier->unknown=TRUE;C.uncertain=TRUE;}
        return fail("ISSUER_ENTRY_PLAN_WRITE_UNCONFIRMED",C.last_error);
    }
    carrier->write_returned=TRUE;carrier->bytes_written=written;
    if(!close_held(carrier->writer)){carrier->unknown=TRUE;return FALSE;}
    carrier->writer=NULL;carrier->writer_closed=TRUE;
    return TRUE;
}
#endif
