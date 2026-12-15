"""Derive new source files without changing frozen predecessors."""
from pathlib import Path
import shutil

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
old=BASE/'G2_V562_LIVE_ENTRY_OFFER_AND_TERMINAL_JOIN_V1'
target=HERE/'CONTROL'
target.mkdir()
for path in old.iterdir():
    if path.suffix in ('.h','.c') and path.name!='control.c':
        shutil.copyfile(path,target/path.name)
source=(old/'control.c').read_text(encoding='utf-8')
source=source.replace('G2_V562_LIVE_ENTRY_OFFER_AND_TERMINAL_JOIN_V1',
                      'G2_V574_LIVE_ISSUER_CONTROLLER_V1\\\\CONTROL')
source=source.replace('#define FIXTURE_POLL_COUNT 500U',
                      '#define FIXTURE_POLL_COUNT 500U\n#include "g2_live_entry_controller_v1.h"')
start=source.index('static int send_fixture(BOOL inject_refusal)')
end=source.index('\nint wmain(',start)
sender=r'''
static int send_fixture(BOOL inject_refusal)
{
    static const BYTE plan_bytes[]="{\"approved\":false,\"scope\":\"V574 ordinary fixture\"}\n";
    const wchar_t *dir=inject_refusal?FIXTURE_DIR L"\\refusal":FIXTURE_DIR L"\\normal";
    HANDLE allow[G2_ISSUER_ENTRY_HANDLES],out=NULL,err=NULL,unused=NULL;
    G2IssuerEntryLaunchGrants grants={0};
    G2IssuerCarrier plan_lane={0},receipt={0},ack={0};
    Pin pins[G2_FORMAL_PROVIDER_COUNT]={0},plan={0};
    G2LiveEntry live={0};
    G2LiveStream streams[2];
    G2IssuerAdoptedOffer adopted={0};
    JoinedStatus prefix={0};
    Json parsed;
    BYTE block[G2_MAP_SIZE]={0};
    wchar_t path[PATH_CAP],image[PATH_CAP],command[G2_ISSUER_ENTRY_CMD_CAP],pipe[128];
    char observer[96],extra=0,banner[512],offer[G2_ENTRY_ROOT_OFFER_MAX];
    uint64_t issuer_born=0,ended=0,observer_pid=0,observer_born=0,root_born=0,root_gone=0;
    unsigned long ack_pid=0;unsigned long long ack_born=0;
    DWORD width=0,capacity=0,root_exit=MAXDWORD;
    BOOL success=FALSE,closed=FALSE,same=FALSE,root_terminal=FALSE,refused=FALSE,observed=FALSE;
    BOOL stream_ok=FALSE;
    const char *stage="ORDINARY_ADMISSION";
    ZeroMemory(streams,sizeof(streams));
    if(!ordinary() || !g2_chain_open_meter(1048576,128))goto finish;
    C.work_cap=1100;C.tail_cap=420;C.native_work_cap=7000;C.native_tail_cap=2600;
    C.clock_cap=6000;C.write_cap=1048576;C.tail_read_cap=1048576;
    if(!FIXTURE_CALL(GetModuleFileNameW(NULL,image,PATH_CAP)) || _wcsicmp(image,FIXTURE_EXE) ||
       !CALL(O_SDDL,0,0,ConvertStringSecurityDescriptorToSecurityDescriptorW(
          L"D:P(A;;GA;;;SY)(A;;GA;;;" OWNER_SID L")",1,&C.create_sd,NULL)))goto finish;
    stage="SYNTHETIC_PROVIDER_AND_PLAN_SOURCES";
    for(size_t i=0;i<_countof(pins);++i) {
        block[0]=(BYTE)('A'+i);
        if(swprintf_s(path,PATH_CAP,L"%s\\synthetic-provider-%02zu.raw",dir,i)<=0 ||
           !write_source(&pins[i],path,block,sizeof(block)))goto finish;
        grants.providers[2*i]=g2_source_observer_duplicate(pins[i].handle,TRUE);
        grants.providers[2*i+1]=g2_source_map_grant(pins[i].handle);
        if(!grants.providers[2*i] || !grants.providers[2*i+1])goto finish;
    }
    if(swprintf_s(path,PATH_CAP,L"%s\\execution_plan.json",dir)<=0 ||
       !write_source(&plan,path,plan_bytes,sizeof(plan_bytes)-1) ||
       !hash_handle(plan.handle,&plan.identity,plan.sha,NULL,0))goto finish;
    if(swprintf_s(path,PATH_CAP,L"%s\\entry.status.raw",dir)<=0)goto finish;
    prefix.raw=open_file(path,GENERIC_READ|GENERIC_WRITE|READ_CONTROL,FILE_SHARE_READ,
                         CREATE_NEW,FALSE,FALSE,C.create_sd);
    if(!prefix.raw || swprintf_s(path,PATH_CAP,L"%s\\entry.stderr.raw",dir)<=0)goto finish;
    unused=open_file(path,GENERIC_READ|GENERIC_WRITE|READ_CONTROL,FILE_SHARE_READ,
                     CREATE_NEW,FALSE,FALSE,C.create_sd);
    if(!unused)goto finish;
    sha_init(&prefix.digest);
    stage="EXACT_28_HANDLE_ABI";
    if(swprintf_s(pipe,_countof(pipe),L"\\\\.\\pipe\\g2-issuer-v574-%lu-plan",GetCurrentProcessId())<=0 ||
       !g2_issuer_entry_plan_prepare(&plan_lane,pipe,C.create_sd) ||
       !reader_grant(&receipt,L"receipt",&grants.receipt_reader) ||
       !reader_grant(&ack,L"ack",&grants.ack_reader) ||
       !capture_pipe(&err,&grants.stderr_writer) ||
       !issuer_times(GetCurrentProcess(),&issuer_born,&ended) || ended ||
       swprintf_s(pipe,_countof(pipe),L"\\\\.\\pipe\\g2-issuer-v574-%lu-status",GetCurrentProcessId())<=0 ||
       !g2_issuer_prepare_entry_status(pipe,C.create_sd,G2_ISSUER_STATUS_REQUEST_CEILING,
            &capacity,&out,&grants.stdout_writer) ||
       !g2_issuer_prepare_entry_query_wait(&grants.issuer_query))goto finish;
    grants.stdin_reader=plan_lane.reader;
    if(!g2_issuer_entry_launch_command(image,GetCurrentProcessId(),issuer_born,&grants,allow,command))goto finish;
    stage="SHARED_SUSPENDED_CREATE";
    if(!g2_live_create(&live,image,command,dir,allow,_countof(allow),NULL) ||
       !g2_live_close_launch_copies(&live,allow,_countof(allow)))goto finish;
    /* The external observer duplicates from this actual original handle. */
    printf("{\"event\":\"ENTRY_BORN_SUSPENDED\",\"pid\":%lu,\"created\":\"%llu\","
           "\"original_handle\":\"%llu\",\"formal_starts\":0}\n",
           live.original.dwProcessId,(unsigned long long)live.born,
           (unsigned long long)(UINT_PTR)live.original.hProcess);
    if(fflush(stdout) || !fgets(observer,sizeof(observer),stdin) ||
       sscanf_s(observer,"ACK %lu %llu %c",&ack_pid,&ack_born,&extra,1u)!=2 ||
       !g2_live_observer_ack(&live,(DWORD)ack_pid,(uint64_t)ack_born))goto finish;
    observed=TRUE;
    stage="SOURCE_BOUND_PLAN_AND_FIRST_REFUSAL";
    if(inject_refusal)plan.identity.id[sizeof(plan.identity.id)-1]^=1;
    success=g2_issuer_send_entry_plan(&plan_lane,&plan);
    if(inject_refusal)plan.identity.id[sizeof(plan.identity.id)-1]^=1;
    if(inject_refusal) {
        refused=!success && !strcmp(C.issue,"SOURCE_CHANGED") && !plan_lane.write_issued && !plan_lane.unknown;
        C.tail=TRUE;
        if(!refused || !close_held(plan_lane.writer))goto finish;
        plan_lane.writer=NULL;
        if(!g2_live_dispose_suspended(&live,FIXTURE_ABORT_CODE,3000))goto finish;
        root_terminal=TRUE;
    } else {
        /* These values only describe this synthetic plan and observer ACK. */
        if(!success || !g2_live_resume(&live,&plan_lane,TRUE,observed))goto finish;
        stage="LIVE_OFFER_ORIGINAL_ADOPTION";
        if(!live_status_message(out,&prefix,banner,sizeof(banner),&width) ||
           !parse(&parsed,banner,width,C.pt) ||
           !jeq(&parsed,member(&parsed,0,"state"),"NATIVE_ENTRY_AWAITING_PROTECTED_PLAN") ||
           !number_member(&parsed,0,"pid",&observer_pid) || observer_pid!=live.original.dwProcessId ||
           !issuer_offer_decimal(&parsed,"created",&observer_born) || observer_born!=live.born ||
           !live_status_message(out,&prefix,offer,sizeof(offer),&width) ||
           !issuer_adopt_entry_offer(live.original.hProcess,live.original.dwProcessId,live.born,
                image,image,FIXTURE_RAW_PATH,plan.sha,offer,width,&adopted) ||
           !g2_issuer_carrier_send_once(&receipt,(const BYTE *)"F",1))goto finish;
    }
    stage="SHARED_DUAL_DRAIN_AND_ORIGINAL_TERMINAL";
    g2_live_stream_init(&streams[0],out,prefix.raw,capacity);
    streams[0].bytes=prefix.bytes;streams[0].requests=prefix.requests;
    streams[0].reads=prefix.reads;streams[0].digest=prefix.digest;
    g2_live_stream_init(&streams[1],err,unused,RAW_CAP);
    for(unsigned poll=0;poll<256;++poll) {
        if(!g2_live_stream_step(&streams[0]) || !g2_live_stream_step(&streams[1]) ||
           !g2_live_wait_step(&live))goto finish;
        if(live.terminal && streams[0].eof && streams[1].eof){stream_ok=TRUE;break;}
        if(!CALL(O_SLEEP,0,0,(Sleep(10),1)))goto finish;
    }
    C.tail=TRUE;
    if(!stream_ok)goto finish;
    if(!inject_refusal) {
        root_terminal=(DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(adopted.root,0))==WAIT_OBJECT_0 &&
            issuer_times(adopted.root,&root_born,&root_gone) && root_born==adopted.root_created &&
            root_gone>=root_born && FIXTURE_CALL(GetExitCodeProcess(adopted.root,&root_exit)) && root_exit==86;
    }
    same=same_file_end(plan.handle,&plan.identity);
    for(size_t i=0;i<_countof(pins)&&same;++i)same=same_file_end(pins[i].handle,&pins[i].identity);
    if(adopted.raw_reader)same=same && same_file_end(adopted.raw_reader,&adopted.raw);
    if(!same || !root_terminal || !g2_live_release(&live,streams[0].eof,streams[1].eof,root_terminal))goto finish;
    success=inject_refusal ? refused && live.exit_code==FIXTURE_ABORT_CODE :
        live.exit_code==0 && streams[0].bytes==prefix.bytes+G2_ENTRY_SUMMARY_CAP-1;
finish:
    C.tail=TRUE;
    if(live.create_returned && !live.terminal) {
        if(!live.resumes && !live.stops && !live.uncertain)
            g2_live_dispose_suspended(&live,FIXTURE_ABORT_CODE,3000);
        if(!live.terminal) {
            fprintf(stderr,"V574_ORIGINALS_RETAINED_UNKNOWN %s %s\n",stage,C.issue);
            fflush(stderr);Sleep(INFINITE);return 3;
        }
    }
    if(live.attributes_ready) {
        CALL(O_ATTRIBUTE_DELETE,0,0,(DeleteProcThreadAttributeList(live.startup.lpAttributeList),1));
        live.attributes_ready=FALSE;
    }
    closed=release_all();
    success=success && closed && live.originals_released && stream_ok;
    printf("{\"state\":\"%s\",\"stage\":\"%s\",\"issue\":\"%s\",\"work_calls\":%llu,"
      "\"tail_calls\":%llu,\"native_work\":%llu,\"native_tail\":%llu,\"clocks\":%llu,"
      "\"direct_work_calls\":%u,\"direct_tail_calls\":%u,\"source_requests\":%llu,\"write_requests\":%llu,"
      "\"peak_handles\":%zu,\"create_calls\":%u,\"resume_calls\":%u,\"stop_calls\":%u,"
      "\"child_pid\":%lu,\"child_created\":\"%llu\",\"child_exited\":\"%llu\",\"child_exit\":%lu,"
      "\"original_terminal\":%s,\"originals_released\":%s,\"observer_bound\":%s,"
      "\"plan_write_issued\":%s,\"refusal_observed\":%s,\"root_terminal\":%s,\"sources_final\":%s,"
      "\"stdout_bytes\":%llu,\"stdout_requests\":%llu,\"stdout_eof\":%s,\"stdout_sha256\":\"%s\","
      "\"stderr_bytes\":%llu,\"stderr_requests\":%llu,\"stderr_eof\":%s,\"stderr_sha256\":\"%s\","
      "\"selected_stream_reads\":[%llu,%llu],\"known_handles_closed\":%s,"
      "\"extra_report_c_stdio_calls\":6,\"extra_observer_input_c_stdio_calls\":2,"
      "\"formal_starts\":0,\"authority_scope\":\"ORDINARY_FIXTURE_ONLY\"}\n",
      success?(inject_refusal?"PASS_SHARED_SOURCE_FIRST_REFUSAL":"PASS_SHARED_LIVE_ENTRY_JOIN"):"UNKNOWN_NO_RETRY",
      stage,C.issue,(unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,
      (unsigned long long)C.native_work,(unsigned long long)C.native_tail,
      (unsigned long long)(C.clocks+C.freq_calls),direct_work_calls,direct_tail_calls,
      (unsigned long long)C.source_read_requests,(unsigned long long)C.write_requests,C.peak,
      live.creates,live.resumes,live.stops,live.original.dwProcessId,(unsigned long long)live.born,
      (unsigned long long)live.ended,live.exit_code,live.terminal?"true":"false",
      live.originals_released?"true":"false",observed?"true":"false",plan_lane.write_issued?"true":"false",
      refused?"true":"false",root_terminal?"true":"false",same?"true":"false",
      (unsigned long long)streams[0].bytes,(unsigned long long)streams[0].requests,
      streams[0].eof?"true":"false",streams[0].sha256,(unsigned long long)streams[1].bytes,
      (unsigned long long)streams[1].requests,streams[1].eof?"true":"false",streams[1].sha256,
      (unsigned long long)streams[0].reads,(unsigned long long)streams[1].reads,closed?"true":"false");
    return fflush(stdout)==0 && success?0:2;
}
'''
source=source[:start]+sender+source[end:]
with (target/'control.c').open('x',encoding='utf-8',newline='\n') as out:out.write(source)
for label in ('normal','refusal'):(target/label).mkdir()
