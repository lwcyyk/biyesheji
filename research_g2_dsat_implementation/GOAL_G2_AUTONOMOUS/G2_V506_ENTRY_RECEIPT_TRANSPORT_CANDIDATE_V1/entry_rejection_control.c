#include "entry_control_embedded.c"

int wmain(void)
{
    SECURITY_ATTRIBUTES attributes = {sizeof(attributes), NULL, FALSE};
    HANDLE reader = NULL, writer = NULL;
    wchar_t reader_text[32], *argv[31] = {0};
    BOOL rejected, cleaned;
    ZeroMemory(&C, sizeof(C)); ZeroMemory(&provider_issuer, sizeof(provider_issuer));
    C.handle_cap = HANDLE_CAP; C.work_cap = C.tail_cap = 100;
    C.native_work_cap = C.native_tail_cap = 800; C.clock_cap = 512;
    C.read_cap = C.work_read_cap = C.tail_read_cap = 4096; C.deadline = 1e100;
    if (!QueryPerformanceFrequency(&C.frequency) || !CreatePipe(&reader, &writer, &attributes, 0)) return 2;
    if (swprintf_s(reader_text, _countof(reader_text), L"%llu", (unsigned long long)(UINT_PTR)reader) <= 0) return 3;
    provider_issuer.process = writer; provider_issuer.live_checked = TRUE; provider_issuer.pid = 12345;
    argv[29] = L"--receipt-reader"; argv[30] = reader_text;
    rejected = !g2_entry_adopt_receipt_reader(31, argv) && !strcmp(C.issue, "ENTRY_RECEIPT_CARRIER_UNBOUND");
    cleaned = release_all() && CloseHandle(writer);
    printf("{\"schema\":\"g2-v506-entry-receipt-rejection/1\",\"noninherited_rejected\":%s,"
           "\"handles_released\":%s,\"formal_starts\":0}\n", rejected ? "true" : "false", cleaned ? "true" : "false");
    return rejected && cleaned ? 0 : 4;
}
