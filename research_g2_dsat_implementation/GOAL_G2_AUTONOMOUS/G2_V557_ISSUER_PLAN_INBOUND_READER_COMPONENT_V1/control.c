#include "entry_candidate_embedded.c"
#include "g2_native_entry_plan_sender_v1.h"
#include "g2_issuer_entry_launch_command_v1.h"
#include <shellapi.h>

static BOOL command_control(void)
{
    G2IssuerEntryLaunchGrants g={0};
    HANDLE allow[G2_ISSUER_ENTRY_HANDLES];
    wchar_t command[G2_ISSUER_ENTRY_CMD_CAP];
    int argc=0;
    wchar_t **argv;
    BOOL ok;
    g.stdin_reader=(HANDLE)(UINT_PTR)11;g.stdout_writer=(HANDLE)(UINT_PTR)12;
    g.stderr_writer=(HANDLE)(UINT_PTR)13;g.issuer_query=(HANDLE)(UINT_PTR)14;
    for(size_t i=0;i<_countof(g.providers);++i)g.providers[i]=(HANDLE)(UINT_PTR)(30+i);
    g.receipt_reader=(HANDLE)(UINT_PTR)100;g.ack_reader=(HANDLE)(UINT_PTR)101;
    if(!g2_issuer_entry_launch_command(G2_ENTRY_IMAGE,123,456,&g,allow,command))
        return FALSE;
    argv=CommandLineToArgvW(command,&argc);
    if(!argv)return FALSE;
    ok=argc==G2_ENTRY_DISPATCH_ARGC&&argc==33&&G2_ISSUER_ENTRY_HANDLES==28&&
       !wcscmp(argv[0],G2_ENTRY_IMAGE)&&!wcscmp(argv[1],L"--dispatch-protected-plan")&&
       !wcscmp(argv[2],L"--source-issuer")&&!wcscmp(argv[5],L"14")&&!wcscmp(argv[6],L"--formal-providers")&&
       !wcscmp(argv[7],L"30")&&!wcscmp(argv[28],L"51")&&
       !wcscmp(argv[29],L"--receipt-reader")&&!wcscmp(argv[30],L"100")&&
       !wcscmp(argv[31],L"--release-ack-reader")&&!wcscmp(argv[32],L"101");
    LocalFree(argv);
    if(!ok)return FALSE;
    g.ack_reader=g.receipt_reader;
    if(g2_issuer_entry_launch_command(G2_ENTRY_IMAGE,123,456,&g,allow,command))return FALSE;
    puts("{\"command_fields\":33,\"inheritance_allowlist\":28,\"alias_refused\":true}");
    return TRUE;
}

int wmain(void)
{
    static const char tiny[]="{\"approved\":false,\"scope\":\"v556 transport fixture only\"}\n";
    wchar_t path[PATH_CAP],pipe[128],got_path[PATH_CAP];
    char got_sha[65];
    DWORD chars;
    Pin plan={0};
    G2IssuerCarrier carrier={0};
    HANDLE saved=GetStdHandle(STD_INPUT_HANDLE);
    BOOL accepted=FALSE,second_refused=FALSE,closed=FALSE;
    uint64_t before=0,read_delta=0,send_start=0,send_delta=0,repeat_start=0;
    char status[96]={0};
    if(!command_control() || !g2_chain_open_meter(1048576,32))return 2;
    C.write_cap=65536;
    C.tail_read_cap=65536;
    chars=GetFullPathNameW(L"execution_plan.json",PATH_CAP,path,NULL);
    if(!chars || chars>=PATH_CAP || !beneath(path,RESEARCH_PATH) ||
       !CALL(O_SDDL,0,0,ConvertStringSecurityDescriptorToSecurityDescriptorW(
              L"D:P(A;;GA;;;SY)(A;;GA;;;" OWNER_SID L")",1,&C.create_sd,NULL)))
        return 2;

    plan.handle=open_file(path,GENERIC_READ|GENERIC_WRITE|READ_CONTROL,FILE_SHARE_READ,CREATE_NEW,FALSE,FALSE,C.create_sd);
    if(!plan.handle || !write_bytes(plan.handle,(const BYTE *)tiny,sizeof(tiny)-1) ||
       !close_held(plan.handle))goto done;
    plan.handle=open_file(path,GENERIC_READ|READ_CONTROL,FILE_SHARE_READ,OPEN_EXISTING,FALSE,FALSE,NULL);
    if(!plan.handle || wcscpy_s(plan.path,PATH_CAP,path) ||
       !file_identity(plan.handle,path,&plan.identity,FALSE) ||
       !hash_handle(plan.handle,&plan.identity,plan.sha,NULL,0) ||
       swprintf_s(pipe,_countof(pipe),L"\\\\.\\pipe\\g2-issuer-v557-offer-%lu",GetCurrentProcessId())<=0 ||
       !g2_issuer_entry_plan_prepare(&carrier,pipe,C.create_sd))
        goto done;

    send_start=C.work_calls;
    if(!g2_issuer_send_entry_plan(&carrier,&plan) || !carrier.writer_closed)goto done;
    send_delta=C.work_calls-send_start;
    if(!SetStdHandle(STD_INPUT_HANDLE,carrier.reader))goto done;
    before=C.source_read_requests;
    accepted=entry_receive_dispatch_plan(got_path,got_sha) &&
             !_wcsicmp(got_path,path) && !strcmp(got_sha,plan.sha);
    read_delta=C.source_read_requests-before;
    if(!accepted)goto done;
    repeat_start=C.work_calls;
    second_refused=!g2_issuer_send_entry_plan(&carrier,&plan) && C.work_calls==repeat_start;
    if(!second_refused)goto done;
done:
    strcpy_s(status,sizeof(status),C.issue);
    if(!SetStdHandle(STD_INPUT_HANDLE,saved))return 3;
    closed=release_all();
    printf("{\"state\":\"%s\",\"parser_accepted_after_close\":%s,\"sender_writer_closed\":%s,"
           "\"frame_bytes\":%lu,\"receiver_body_requests\":%llu,\"send_work_calls\":%llu,"
           "\"second_write_refused_without_new_work\":%s,\"known_handles_closed\":%s,\"issue\":\"%s\",\"formal_starts\":0}\n",
           accepted&&second_refused&&closed?"PASS_ONE_SHOT_ISSUER_PLAN":"CONTROL_UNCONFIRMED",
           accepted?"true":"false",carrier.writer_closed?"true":"false",carrier.bytes_written,
           (unsigned long long)read_delta,(unsigned long long)send_delta,second_refused?"true":"false",
           closed?"true":"false",status);
    return fflush(stdout)==0 && accepted && second_refused && closed ? 0:2;
}
