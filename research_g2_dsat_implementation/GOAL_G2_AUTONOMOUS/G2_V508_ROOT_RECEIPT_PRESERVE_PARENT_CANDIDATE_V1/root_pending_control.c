#include "root_control_embedded.c"

int wmain(void)
{
    static const int prefix[] = {5,7,13,14,16,17,19,20,22,23,26,27};
    SECURITY_ATTRIBUTES attrs = {sizeof(attrs), NULL, FALSE};
    HANDLE base_read = NULL, base_write = NULL, h[41] = {0};
    uintptr_t standard[3]; wchar_t words[41][32], *argv[58] = {0};
    size_t i, j; BOOL captured, refused = FALSE, cleaned = FALSE;
    ZeroMemory(&C, sizeof(C)); ZeroMemory(&root_pending, sizeof(root_pending));
    C.handle_cap = HANDLE_CAP; C.work_cap = C.tail_cap = 1000;
    C.native_work_cap = C.native_tail_cap = 8000; C.clock_cap = 12000;
    C.read_cap = C.work_read_cap = C.tail_read_cap = 4096; C.deadline = 1e100;
    if (!QueryPerformanceFrequency(&C.frequency) || !CreatePipe(&base_read, &base_write, &attrs, 0)) return 2;
    for (i = 0; i < _countof(h); ++i) {
        if (!DuplicateHandle(GetCurrentProcess(), base_read, GetCurrentProcess(), &h[i], 0, TRUE, DUPLICATE_SAME_ACCESS) ||
            swprintf_s(words[i], _countof(words[i]), L"%llu", (unsigned long long)(UINT_PTR)h[i]) <= 0) return 3;
    }
    for (i = 0; i < 3; ++i) standard[i] = (uintptr_t)h[i];
    argv[1] = L"--observe"; argv[4] = L"--root-parent"; argv[6] = L"--root-job";
    argv[8] = L"--root-pid"; argv[10] = L"--root-created"; argv[12] = L"--external-raw";
    argv[25] = L"--root-source"; argv[28] = L"--formal-providers"; argv[51] = L"--parent-source";
    argv[54] = L"--receipt-reader"; argv[56] = L"--receipt-observer";
    for (i = 0; i < _countof(prefix); ++i) argv[prefix[i]] = words[3 + i];
    for (i = 0; i < 22; ++i) argv[29 + i] = words[15 + i];
    argv[52] = words[37]; argv[53] = words[38]; argv[55] = words[39]; argv[57] = words[40];
    captured = g2_root_pending_capture_v2(58, (const wchar_t *const *)argv, standard, &root_pending) &&
               root_pending.verified && root_pending.registered == 41 && C.live == 41 &&
               root_pending.vector.handles[37] == (uintptr_t)h[37] && root_pending.vector.handles[38] == (uintptr_t)h[38] &&
               root_pending.vector.handles[39] == (uintptr_t)h[39] && root_pending.vector.handles[40] == (uintptr_t)h[40];
    if (captured) {
        refused = !root_adopt_receipt_inputs(58, argv) && root_pending.claimed[39] && root_pending.claimed[40];
        C.tail = TRUE; cleaned = release_all() && C.live == 0;
        for (j = 0; j < C.held_count; ++j) if (!C.held[j].closed) cleaned = FALSE;
    }
    if (!CloseHandle(base_read) || !CloseHandle(base_write)) cleaned = FALSE;
    printf("{\"schema\":\"g2-v508-root-pending-control/1\",\"captured_41\":%s,"
           "\"nonprocess_observer_refused\":%s,\"all_41_closed\":%s,\"formal_starts\":0}\n",
           captured ? "true" : "false", refused ? "true" : "false", cleaned ? "true" : "false");
    return captured && refused && cleaned ? 0 : 4;
}
