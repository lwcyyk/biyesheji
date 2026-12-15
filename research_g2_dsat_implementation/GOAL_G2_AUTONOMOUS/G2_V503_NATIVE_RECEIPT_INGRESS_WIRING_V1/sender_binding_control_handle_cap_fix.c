#define wmain v482_formal_entry_inaccessible
#include "supervisor_candidate.c"
#undef wmain

#define ROOT_ID "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
#define ROOT_SHA "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"
static char frozen[16384];
static BOOL proof_set(char joint_sha[65], char manifest[512])
{
    int len;
    C.report_used = 0;
    appendf("{\"approved\":true,\"supervisor_provider_custody\":{\"source_read_credit_approved\":true,"
            "\"root_file_id\":\"" ROOT_ID "\",\"root_sha256\":\"" ROOT_SHA "\",\"ordered_provider_refs\":[");
    for (size_t i = 0; i < G2_FORMAL_PROVIDER_COUNT; ++i) {
        appendf("%s{\"path\":", i ? "," : "");
        wide_json(g2_formal_providers[i].path);
        appendf(",\"bytes\":%llu,\"identity\":\"%s\",\"sha256\":\"%s\"}",
                (unsigned long long)g2_formal_providers[i].bytes, g2_formal_providers[i].id,
                g2_formal_providers[i].sha256);
    }
    appendf("]}}");
    if (C.report_overflow || C.report_used >= sizeof(frozen))
        return FALSE;
    memcpy(frozen, C.report, C.report_used);
    hash_memory(frozen, C.report_used, joint_sha);
    if (!parse(&C.dj, frozen, C.report_used, C.dt))
        return FALSE;
    len = sprintf_s(manifest, 512,
        "{\"approved\":true,\"root_immutable_file_id\":\"" ROOT_ID "\","
        "\"root_entry\":{\"sha256\":\"" ROOT_SHA "\"},\"joint_proof\":{\"sha256\":\"%s\"}}", joint_sha);
    if (len <= 0)
        return FALSE;
    hash_memory(manifest, (size_t)len, C.manifest_sha);
    return parse(&C.mj, manifest, (size_t)len, C.mt);
}


int wmain(int argc, wchar_t **argv)
{
    uint64_t pipe_value, observer_value;
    HANDLE pipe, observer;
    FILETIME ob = {0}, oe = {0}, ok = {0}, ou = {0};
    FILETIME sb = {0}, se = {0}, sk = {0}, su = {0};
    char joint[65], manifest[512], body[G2_S_FRAME_CAP];
    DWORD length = 0, observer_pid;
    BOOL bound = FALSE, accepted = FALSE, closed_pipe, closed_observer;
    int ack;
    if (argc != 4 || (wcscmp(argv[1], L"--bound") && wcscmp(argv[1], L"--unbound")) ||
        !root_decimal(argv[2], &pipe_value) || !root_decimal(argv[3], &observer_value)) return 70;
    pipe = (HANDLE)(UINT_PTR)pipe_value;
    observer = (HANDLE)(UINT_PTR)observer_value;
    if (pipe == observer || !GetProcessTimes(observer, &ob, &oe, &ok, &ou) ||
        !GetProcessTimes(GetCurrentProcess(), &sb, &se, &sk, &su) ||
        !(observer_pid = GetProcessId(observer)) || !ft64(ob) || ft64(oe) || ft64(se) ||
        ft64(sb) <= ft64(ob) + 1) return 71;
    ZeroMemory(&C, sizeof(C));
    if (!proof_set(joint, manifest)) return 72;
    C.self.pid = GetCurrentProcessId();
    C.self.created = ft64(sb);
    RB.parent = (HANDLE)(UINT_PTR)7;
    RB.verified = TRUE;
    RB.expected_pid = 0xfffffffcUL;
    RB.expected_created = ft64(ob) + 1;
    g2_s_provider_bound = TRUE;
    C.handle_cap = HANDLE_CAP;
    C.work_cap = 100; C.native_work_cap = 800; C.clock_cap = 512;
    C.read_cap = C.work_read_cap = 4096; C.deadline = 1e100;
    if (!QueryPerformanceFrequency(&C.frequency) || C.frequency.QuadPart <= 0) return 73;
    C.epoch = now(); C.deadline = C.epoch + 5.0;
    printf("{\"stage\":\"READY\",\"pid\":%lu,\"created\":\"%llu\","
           "\"observer_pid\":%lu,\"observer_created\":\"%llu\","
           "\"root_pid\":%lu,\"root_created\":\"%llu\","
           "\"manifest\":\"%s\",\"joint\":\"%s\"}\n",
           C.self.pid, (unsigned long long)C.self.created, observer_pid, (unsigned long long)ft64(ob),
           RB.expected_pid, (unsigned long long)RB.expected_created, C.manifest_sha, joint);
    if (fflush(stdout)) return 74;
    ack = getchar();
    if (ack != 'R') return 75;
    if (!wcscmp(argv[1], L"--bound")) {
        wchar_t *adapted[46] = {0}; HANDLE admitted = NULL;
        adapted[42] = L"--receipt-reader"; adapted[43] = argv[2];
        adapted[44] = L"--receipt-observer"; adapted[45] = argv[3];
        bound = supervisor_attach_receipt_argv(46, adapted, &admitted) && admitted == pipe;
    }
    if (bound || !wcscmp(argv[1], L"--unbound"))
        accepted = supervisor_check_custody_delivery(pipe, body, &length);
    closed_pipe = CloseHandle(pipe);
    closed_observer = CloseHandle(observer);
    printf("{\"stage\":\"RESULT\",\"bound\":%s,\"accepted\":%s,"
           "\"issue\":\"%s\",\"receipt_bytes\":%lu,\"pipe_closed\":%s,"
           "\"observer_closed\":%s,\"selected_calls\":%llu,\"native_calls\":%llu}\n",
           bound?"true":"false", accepted?"true":"false", C.issue, length,
           closed_pipe?"true":"false", closed_observer?"true":"false",
           (unsigned long long)C.work_calls, (unsigned long long)C.native_work);
    return fflush(stdout) == 0 && closed_pipe && closed_observer ? 0 : 76;
}
