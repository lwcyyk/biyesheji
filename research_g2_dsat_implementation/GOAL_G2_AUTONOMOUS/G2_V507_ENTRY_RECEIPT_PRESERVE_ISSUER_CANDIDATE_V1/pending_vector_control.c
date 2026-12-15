#include "entry_control_embedded.c"

int wmain(void)
{
    SECURITY_ATTRIBUTES attrs = {sizeof(attrs), NULL, FALSE};
    HANDLE base_read = NULL, base_write = NULL, copies[24] = {0};
    wchar_t words[24][32], *args[31] = {0};
    size_t i; BOOL captured, rejected = FALSE, closed = FALSE;
    ZeroMemory(&C, sizeof(C)); ZeroMemory(&entry_pending, sizeof(entry_pending));
    C.handle_cap = HANDLE_CAP; C.work_cap = C.tail_cap = 1000;
    C.native_work_cap = C.native_tail_cap = 8000; C.clock_cap = 12000;
    C.read_cap = C.work_read_cap = C.tail_read_cap = 4096; C.deadline = 1e100;
    if (!QueryPerformanceFrequency(&C.frequency) || !CreatePipe(&base_read, &base_write, &attrs, 0)) return 2;
    for (i = 0; i < _countof(copies); ++i) {
        if (!DuplicateHandle(GetCurrentProcess(), base_read, GetCurrentProcess(), &copies[i], 0, TRUE, DUPLICATE_SAME_ACCESS) ||
            swprintf_s(words[i], _countof(words[i]), L"%llu", (unsigned long long)(UINT_PTR)copies[i]) <= 0) return 3;
        if (i == 0) args[5] = words[i];
        else if (i < 23) args[6 + i] = words[i];
        else args[30] = words[i];
    }
    args[29] = L"--receipt-reader";
    captured = g2_pending_capture(args, FALSE) && entry_pending.validated && entry_pending.count == 24 && C.live == 24;
    if (captured) {
        provider_issuer.process = copies[0]; provider_issuer.live_checked = TRUE; provider_issuer.pid = GetCurrentProcessId();
        rejected = !g2_entry_adopt_receipt_reader(31, args) && !strcmp(C.issue, "ENTRY_RECEIPT_CARRIER_UNBOUND");
        C.tail = TRUE; closed = release_all(); g2_pending_count_closed();
        closed = closed && entry_pending.closed == 24 && entry_pending.unresolved == 0 && C.live == 0;
    }
    if (!CloseHandle(base_read) || !CloseHandle(base_write)) closed = FALSE;
    printf("{\"schema\":\"g2-v507-pending-vector-control/1\",\"captured_24\":%s,"
           "\"anonymous_pipe_rejected\":%s,\"all_24_closed\":%s,\"formal_starts\":0}\n",
           captured ? "true" : "false", rejected ? "true" : "false", closed ? "true" : "false");
    return captured && rejected && closed ? 0 : 4;
}
