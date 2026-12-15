#define wmain v525_formal_supervisor_inaccessible
#include "../G2_V510_CHAIN_PRESERVE_PARENT_PROOF_V1/S/supervisor_candidate.c"
#undef wmain
#include "issuer_carrier.h"

static const BYTE fixture_frame[7]={'G','2','T','E','S','T','\n'};

static BOOL setup_meter(void)
{
    ZeroMemory(&C,sizeof(C)); C.handle_cap=64; C.work_cap=400; C.tail_cap=200;
    C.native_work_cap=3000; C.native_tail_cap=1500; C.clock_cap=2000;
    C.read_cap=C.work_read_cap=C.tail_read_cap=8192; C.write_cap=8192; C.deadline=1e100;
    return QueryPerformanceFrequency(&C.frequency) && C.frequency.QuadPart>0;
}

static int retain_unknown(void)
{
    puts("{\"stage\":\"ORIGINAL_HANDLES_RETAINED_UNKNOWN\",\"formal_starts\":0}");
    fflush(stdout); Sleep(INFINITE); return 90;
}

static int creator(void)
{
    G2IssuerCarrier carrier={0}; LARGE_INTEGER nonce={0}; wchar_t name[128]; BOOL closed;
    if(!setup_meter() || !QueryPerformanceCounter(&nonce) ||
       !ConvertStringSecurityDescriptorToSecurityDescriptorW(
          L"D:P(A;;GA;;;SY)(A;;GA;;;" OWNER_SID L")",1,&C.create_sd,NULL) ||
       swprintf_s(name,_countof(name),L"\\\\.\\pipe\\g2-issuer-%lu-%llu",
                  GetCurrentProcessId(),(unsigned long long)nonce.QuadPart)<=0) return 2;
    if(!g2_issuer_carrier_prepare(&carrier,name,C.create_sd)) {
        if(C.uncertain || carrier.unknown)return retain_unknown();
        C.tail=TRUE;closed=release_all();
        printf("{\"stage\":\"PREPARE_FAILED\",\"issue\":\"%s\",\"closed\":%s}\n",C.issue,closed?"true":"false");
        return 3;
    }
    printf("{\"stage\":\"READY\",\"pid\":%lu,\"reader_handle\":\"%llu\","
           "\"writer_private\":true,\"formal_issuer_qualified\":false}\n",GetCurrentProcessId(),
           (unsigned long long)(UINT_PTR)carrier.reader);
    if(fflush(stdout)||getchar()!='C')return retain_unknown();
    if(!close_held(carrier.reader))return retain_unknown(); carrier.reader=NULL;
    if(!g2_issuer_carrier_send_once(&carrier,fixture_frame,sizeof(fixture_frame)))return retain_unknown();
    printf("{\"stage\":\"SENT\",\"bytes\":%lu,\"writer_closed\":%s,\"reader_copy_closed\":true}\n",
           carrier.bytes_written,carrier.writer_closed?"true":"false");
    if(fflush(stdout)||getchar()!='F')return retain_unknown();
    C.tail=TRUE;closed=release_all();
    printf("{\"stage\":\"FINAL\",\"closed\":%s,\"work_calls\":%llu,\"tail_calls\":%llu,"
           "\"native_work\":%llu,\"native_tail\":%llu,\"formal_starts\":0}\n",closed?"true":"false",
           (unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,
           (unsigned long long)C.native_work,(unsigned long long)C.native_tail);
    return closed?0:4;
}

static int receiver(HANDLE reader,HANDLE sender)
{
    FILETIME born={0},gone={0},kernel={0},user={0}; DWORD access=0,length=0,pid; ULONG server=0;
    char body[G2_S_FRAME_CAP],body_hex[15]={0}; BOOL matched,closed;
    if(!setup_meter() || !reader || !sender || reader==sender) return 5;
    hold(reader,"component_inherited_reader");hold(sender,"component_sender_query_wait");
    if(C.uncertain || !root_query_handle(sender,PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE,&access) ||
       !(pid=(DWORD)CALL(O_PID,sizeof(pid),0,GetProcessId(sender))) ||
       !CALL(O_TIMES,32,0,GetProcessTimes(sender,&born,&gone,&kernel,&user)) || !ft64(born) || ft64(gone) ||
       (DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(sender,0))!=WAIT_TIMEOUT ||
       !CALL(G2_ISSUER_PIPE_SERVER,sizeof(server),0,GetNamedPipeServerProcessId(reader,&server)) || server!=pid)
        return retain_unknown();
    printf("{\"stage\":\"READY\",\"pid\":%lu,\"sender_pid\":%lu,\"sender_created\":\"%llu\"}\n",
           GetCurrentProcessId(),pid,(unsigned long long)ft64(born));
    if(fflush(stdout)||getchar()!='R')return retain_unknown();
    matched=g2_s_detached_frame(reader,body,&length) && length==sizeof(fixture_frame) &&
            !memcmp(body,fixture_frame,sizeof(fixture_frame)) &&
            (DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(sender,0))==WAIT_TIMEOUT;
    if(matched)hex((const BYTE *)body,length,body_hex);
    if(C.uncertain)return retain_unknown();
    C.tail=TRUE;closed=release_all();
    printf("{\"stage\":\"FINAL\",\"sender_bound\":true,\"frame_and_eof\":%s,\"closed\":%s,"
           "\"bytes\":%lu,\"body_hex\":\"%s\",\"work_calls\":%llu,\"tail_calls\":%llu,\"native_work\":%llu,"
           "\"native_tail\":%llu,\"formal_issuer_qualified\":false,\"formal_starts\":0}\n",
           matched?"true":"false",closed?"true":"false",length,body_hex,(unsigned long long)C.work_calls,
           (unsigned long long)C.tail_calls,(unsigned long long)C.native_work,(unsigned long long)C.native_tail);
    return matched&&closed?0:6;
}

int wmain(int argc,wchar_t **argv)
{
    uint64_t reader,sender;
    if(argc==2&&!wcscmp(argv[1],L"--creator"))return creator();
    if(argc==4&&!wcscmp(argv[1],L"--receiver")&&root_decimal(argv[2],&reader)&&root_decimal(argv[3],&sender))
        return receiver((HANDLE)(UINT_PTR)reader,(HANDLE)(UINT_PTR)sender);
    return 7;
}
