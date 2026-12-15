#define wmain v503_formal_entry_inaccessible
#include "../G2_V503_NATIVE_RECEIPT_INGRESS_WIRING_V1/supervisor_candidate.c"
#undef wmain

static BOOL args_case(int argc, const wchar_t *flag1, const wchar_t *one,
                      const wchar_t *flag2, const wchar_t *two,
                      HANDLE parent, HANDLE job)
{
    wchar_t *args[46] = {0};
    HANDLE received = (HANDLE)(ULONG_PTR)1;
    BOOL result;
    ZeroMemory(&C, sizeof(C));
    ZeroMemory(&RB, sizeof(RB));
    RB.parent = parent; RB.job = job;
    args[42] = (wchar_t *)flag1; args[43] = (wchar_t *)one;
    args[44] = (wchar_t *)flag2; args[45] = (wchar_t *)two;
    result = supervisor_attach_receipt_argv(argc, args, &received);
    return !result && !received && !strcmp(C.issue, "S_RECEIPT_ARGUMENTS") && C.held_count == 0;
}

int wmain(void)
{
    BOOL tests[7]; HANDLE reader = NULL, writer = NULL, received = NULL;
    SECURITY_ATTRIBUTES attrs = {sizeof(attrs), NULL, FALSE};
    wchar_t first[32], second[32], *args[46] = {0};
    BOOL rejected = FALSE, cleaned = FALSE;
    size_t i;
    tests[0] = args_case(45, L"--receipt-reader", L"2", L"--receipt-observer", L"3", NULL, NULL);
    tests[1] = args_case(46, L"--bad", L"2", L"--receipt-observer", L"3", NULL, NULL);
    tests[2] = args_case(46, L"--receipt-reader", L"0", L"--receipt-observer", L"3", NULL, NULL);
    tests[3] = args_case(46, L"--receipt-reader", L"18446744073709551616", L"--receipt-observer", L"3", NULL, NULL);
    tests[4] = args_case(46, L"--receipt-reader", L"3", L"--receipt-observer", L"3", NULL, NULL);
    tests[5] = args_case(46, L"--receipt-reader", L"2", L"--receipt-observer", L"3", (HANDLE)(ULONG_PTR)2, NULL);
    tests[6] = args_case(46, L"--receipt-reader", L"2", L"--receipt-observer", L"3", NULL, (HANDLE)(ULONG_PTR)3);
    ZeroMemory(&C, sizeof(C)); ZeroMemory(&RB, sizeof(RB));
    C.handle_cap = HANDLE_CAP; C.work_cap = C.tail_cap = 100;
    C.native_work_cap = C.native_tail_cap = 800; C.clock_cap = 512;
    C.read_cap = C.work_read_cap = C.tail_read_cap = 4096; C.deadline = 1e100;
    if (!QueryPerformanceFrequency(&C.frequency) || !CreatePipe(&reader, &writer, &attrs, 0)) return 2;
    if (swprintf_s(first, _countof(first), L"%llu", (unsigned long long)(UINT_PTR)reader) <= 0 ||
        swprintf_s(second, _countof(second), L"%llu", (unsigned long long)(UINT_PTR)writer) <= 0) return 3;
    args[42] = L"--receipt-reader"; args[43] = first;
    args[44] = L"--receipt-observer"; args[45] = second;
    rejected = !supervisor_attach_receipt_argv(46, args, &received) && !received &&
               !strcmp(C.issue, "S_RECEIPT_BINDING") && !g2_receipt_sender.verified;
    cleaned = release_all();
    printf("{\"schema\":\"g2-v504-receipt-ingress-negative-control/1\",\"arguments\":[");
    for (i = 0; i < _countof(tests); ++i) printf("%s%s", i ? "," : "", tests[i] ? "true" : "false");
    printf("],\"noninherited_rejected\":%s,\"handles_released\":%s,\"formal_starts\":0}\n",
           rejected ? "true" : "false", cleaned ? "true" : "false");
    if (!rejected || !cleaned) return 4;
    for (i = 0; i < _countof(tests); ++i) if (!tests[i]) return 5;
    return 0;
}
