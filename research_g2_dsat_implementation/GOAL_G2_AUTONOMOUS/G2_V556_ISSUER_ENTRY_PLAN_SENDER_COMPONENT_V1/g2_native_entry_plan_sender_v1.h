#ifndef G2_ISSUER_ENTRY_PLAN_SENDER_V1_H
#define G2_ISSUER_ENTRY_PLAN_SENDER_V1_H
#include "issuer_carrier.h"

#define G2_ISSUER_PLAN_FLAG_QUERY ((Op)(O_LAST+135))
#define G2_ISSUER_PLAN_BUFFER_QUERY ((Op)(O_LAST+136))
#define G2_ISSUER_PLAN_UTF8 ((Op)(O_LAST+137))
#define G2_ISSUER_PLAN_CAP 4096U
#define G2_ISSUER_PLAN_PREFIX "G2NATIVE1\n"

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
    DWORD bytes=0,written=0,mode=PIPE_NOWAIT,observed=0,out_capacity=0,flags=0;
    BOOL ok;
    if(!carrier || !carrier->prepared || !carrier->writer || carrier->write_issued || carrier->unknown ||
       !g2_issuer_build_entry_plan_notice(plan,frame,&bytes) ||
       !CALL(G2_ISSUER_PIPE_MODE,sizeof(mode),0,SetNamedPipeHandleState(carrier->writer,&mode,NULL,NULL)) ||
       !CALL(G2_ISSUER_PLAN_FLAG_QUERY,sizeof(observed),0,
             GetNamedPipeHandleStateW(carrier->writer,&observed,NULL,NULL,NULL,NULL,0)) ||
       !(observed&PIPE_NOWAIT) ||
       !CALL(G2_ISSUER_PLAN_BUFFER_QUERY,sizeof(out_capacity)+sizeof(flags),0,
             GetNamedPipeInfo(carrier->writer,&flags,&out_capacity,NULL,NULL)) ||
       !(flags&PIPE_SERVER_END) || !(flags&PIPE_TYPE_MESSAGE) || bytes>out_capacity ||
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
