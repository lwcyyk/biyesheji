#include "root_control_embedded.c"

int wmain(void)
{
    SECURITY_ATTRIBUTES attributes = {sizeof(attributes), NULL, FALSE};
    HANDLE reader = NULL, writer = NULL;
    wchar_t reader_text[32], writer_text[32], *argv[55] = {0};
    BOOL rejected, cleaned;
    ZeroMemory(&C, sizeof(C));
    C.handle_cap = 64; C.work_cap = C.tail_cap = 100;
    C.native_work_cap = C.native_tail_cap = 800; C.clock_cap = 512;
    C.read_cap = C.work_read_cap = C.tail_read_cap = 4096; C.deadline = 1e100;
    if (!QueryPerformanceFrequency(&C.frequency) || !CreatePipe(&reader, &writer, &attributes, 0)) return 2;
    if (swprintf_s(reader_text, _countof(reader_text), L"%llu", (unsigned long long)(UINT_PTR)reader) <= 0 ||
        swprintf_s(writer_text, _countof(writer_text), L"%llu", (unsigned long long)(UINT_PTR)writer) <= 0) return 3;
    argv[51] = L"--receipt-reader"; argv[52] = reader_text;
    argv[53] = L"--receipt-observer"; argv[54] = writer_text;
    rejected = !root_adopt_receipt_inputs(55, argv) && !strcmp(C.issue, "ROOT_RECEIPT_INPUT_UNBOUND");
    cleaned = release_all();
    printf("{\"schema\":\"g2-v505-root-receipt-rejection/1\",\"noninherited_rejected\":%s,"
           "\"handles_released\":%s,\"formal_starts\":0}\n", rejected ? "true" : "false", cleaned ? "true" : "false");
    return rejected && cleaned ? 0 : 4;
}
