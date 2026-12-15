#define wmain v521_formal_supervisor_inaccessible
#include "../G2_V510_CHAIN_PRESERVE_PARENT_PROOF_V1/S/supervisor_candidate.c"
#undef wmain
#include "issuer_carrier.h"

int wmain(void)
{
    static const BYTE payload[7]={'G','2','T','E','S','T','\n'};
    G2IssuerCarrier carrier={0}; LARGE_INTEGER nonce={0};
    wchar_t name[128]; char received[G2_S_FRAME_CAP]; DWORD length=0;
    uint64_t before; DWORD prepare_error; char prepare_issue[128]; BOOL prepared,sent,framed,duplicate_refused,closed;
    ZeroMemory(&C,sizeof(C)); C.handle_cap=64; C.work_cap=C.tail_cap=200;
    C.native_work_cap=C.native_tail_cap=1500; C.clock_cap=1200;
    C.read_cap=C.work_read_cap=C.tail_read_cap=8192; C.write_cap=8192; C.deadline=1e100;
    if(!QueryPerformanceFrequency(&C.frequency) || !QueryPerformanceCounter(&nonce) ||
       !ConvertStringSecurityDescriptorToSecurityDescriptorW(
         L"D:P(A;;GA;;;SY)(A;;GA;;;" OWNER_SID L")",1,&C.create_sd,NULL) ||
       swprintf_s(name,_countof(name),L"\\\\.\\pipe\\g2-issuer-%lu-%llu",
                  GetCurrentProcessId(),(unsigned long long)nonce.QuadPart)<=0) return 2;
    prepared=g2_issuer_carrier_prepare(&carrier,name,C.create_sd);
    prepare_error=C.last_error;strcpy_s(prepare_issue,sizeof(prepare_issue),C.issue);
    sent=prepared && g2_issuer_carrier_send_once(&carrier,payload,sizeof(payload));
    framed=sent && g2_s_detached_frame(carrier.reader,received,&length) &&
           length==sizeof(payload) && !memcmp(received,payload,sizeof(payload));
    before=C.work_calls;
    duplicate_refused=framed && !g2_issuer_carrier_send_once(&carrier,payload,sizeof(payload)) &&
                      C.work_calls==before && !strcmp(C.issue,"ISSUER_CARRIER_SEND_SCOPE");
    if(carrier.unknown || C.uncertain){
        puts("{\"state\":\"ORIGINAL_HANDLES_RETAINED_UNKNOWN\",\"formal_starts\":0}");
        fflush(stdout);Sleep(INFINITE);return 4;
    }
    C.tail=TRUE;closed=release_all();
    printf("{\"schema\":\"g2-v521-issuer-carrier-component/1\",\"prepared\":%s,"
           "\"single_write_closed\":%s,\"frame_and_eof\":%s,\"repeat_refused_before_api\":%s,"
           "\"handles_and_descriptor_released\":%s,\"prepare_issue\":\"%s\",\"prepare_error\":%lu,\"work_calls\":%llu,\"tail_calls\":%llu,"
           "\"native_work\":%llu,\"native_tail\":%llu,\"formal_starts\":0,"
           "\"formal_issuer_qualified\":false}\n",prepared?"true":"false",
           sent&&carrier.writer_closed&&carrier.bytes_written==sizeof(payload)?"true":"false",
           framed?"true":"false",duplicate_refused?"true":"false",closed?"true":"false",prepare_issue,prepare_error,
           (unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,
           (unsigned long long)C.native_work,(unsigned long long)C.native_tail);
    return prepared&&sent&&framed&&duplicate_refused&&closed?0:3;
}
