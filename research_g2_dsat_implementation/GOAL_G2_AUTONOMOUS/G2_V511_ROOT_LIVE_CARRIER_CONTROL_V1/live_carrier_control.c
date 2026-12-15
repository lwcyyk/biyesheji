#include "root_control_embedded.c"

int wmain(int argc, wchar_t **input)
{
    static const int prefix[] = {5,7,13,14,16,17,19,20,22,23,26,27};
    uintptr_t handles[41], standard[3]; wchar_t *argv[58] = {0};
    FILETIME born={0},gone={0},kernel={0},user={0};
    size_t i,j; BOOL captured,adopted=FALSE,cleaned=FALSE;
    if (argc != 42) return 2;
    ZeroMemory(&C,sizeof(C)); ZeroMemory(&root_pending,sizeof(root_pending));
    C.handle_cap=HANDLE_CAP; C.work_cap=C.tail_cap=1000;
    C.native_work_cap=C.native_tail_cap=8000; C.clock_cap=12000;
    C.read_cap=C.work_read_cap=C.tail_read_cap=4096; C.deadline=1e100;
    if (!QueryPerformanceFrequency(&C.frequency) ||
        !GetProcessTimes(GetCurrentProcess(),&born,&gone,&kernel,&user) || !ft64(born) || ft64(gone)) return 3;
    C.self.pid=GetCurrentProcessId(); C.self.created=ft64(born);
    printf("{\"stage\":\"READY\",\"pid\":%lu}\n",C.self.pid);
    if (fflush(stdout) || getchar()!='G') return 6;
    for(i=0;i<_countof(handles);++i) if(!g2_root_vector_decimal(input[i+1],&handles[i])) return 4;
    for(i=0;i<3;++i) standard[i]=handles[i];
    argv[1]=L"--observe"; argv[4]=L"--root-parent"; argv[6]=L"--root-job";
    argv[8]=L"--root-pid"; argv[10]=L"--root-created"; argv[12]=L"--external-raw";
    argv[25]=L"--root-source"; argv[28]=L"--formal-providers"; argv[51]=L"--parent-source";
    argv[54]=L"--receipt-reader"; argv[56]=L"--receipt-observer";
    for(i=0;i<_countof(prefix);++i) argv[prefix[i]]=input[4+i];
    for(i=0;i<22;++i) argv[29+i]=input[16+i];
    argv[52]=input[38]; argv[53]=input[39]; argv[55]=input[40]; argv[57]=input[41];
    captured=g2_root_pending_capture_v2(58,(const wchar_t *const *)argv,standard,&root_pending) &&
             root_pending.verified && root_pending.registered==41 && C.live==41 &&
             root_pending.vector.handles[39]==handles[39] && root_pending.vector.handles[40]==handles[40];
    if(captured){
        adopted=root_adopt_receipt_inputs(58,argv) && root_pending.claimed[39] && root_pending.claimed[40];
        C.tail=TRUE; cleaned=release_all() && C.live==0;
        for(j=0;j<C.held_count;++j) if(!C.held[j].closed) cleaned=FALSE;
    }
    printf("{\"schema\":\"g2-v511-root-live-carrier/1\",\"captured_41\":%s,\"creator_bound\":%s,"
           "\"all_41_closed\":%s,\"formal_starts\":0,\"issuer_qualified\":false,\"issue\":\"%s\"}\n",
           captured?"true":"false",adopted?"true":"false",cleaned?"true":"false",C.issue);
    return captured && adopted && cleaned ? 0 : 5;
}
