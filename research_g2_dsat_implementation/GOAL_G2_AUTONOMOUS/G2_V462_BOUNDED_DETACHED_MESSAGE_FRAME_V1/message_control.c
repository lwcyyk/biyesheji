#define wmain v460_formal_entry_not_called
#include "supervisor_candidate.c"
#undef wmain
#include "detached_frame_transport.h"

static BOOL scenario(const char *label, unsigned index, const char *expected, DWORD bytes,
                     BOOL second_message, BOOL end_writer, BOOL nonblocking)
{
    LARGE_INTEGER seed;
    wchar_t name[256];
    HANDLE sender = INVALID_HANDLE_VALUE, reader = INVALID_HANDLE_VALUE;
    DWORD flags = PIPE_READMODE_MESSAGE | (nonblocking ? PIPE_NOWAIT : PIPE_WAIT);
    char input[G2_S_FRAME_CAP + 1], output[G2_S_FRAME_CAP];
    DWORD sent = 0, length = 0;
    BOOL closed, call_result, fixture_started = FALSE;
    BOOL pass = FALSE;

    memset(input, 'x', sizeof(input));
    if (!QueryPerformanceCounter(&seed) ||
        swprintf_s(name, _countof(name), L"\\\\.\\pipe\\g2-v462-%lu-%llu-%u",
                   GetCurrentProcessId(), (unsigned long long)seed.QuadPart, index) <= 0)
        return FALSE;
    sender = CreateNamedPipeW(name, PIPE_ACCESS_OUTBOUND | FILE_FLAG_FIRST_PIPE_INSTANCE,
                              PIPE_TYPE_MESSAGE | PIPE_REJECT_REMOTE_CLIENTS, 1, 4096, 4096, 0, NULL);
    if (sender == INVALID_HANDLE_VALUE)
        return FALSE;
    reader = CreateFileW(name, GENERIC_READ | FILE_WRITE_ATTRIBUTES, 0, NULL, OPEN_EXISTING, 0, NULL);
    if (reader == INVALID_HANDLE_VALUE ||
        (!ConnectNamedPipe(sender, NULL) && GetLastError() != ERROR_PIPE_CONNECTED) ||
        !SetNamedPipeHandleState(reader, &flags, NULL, NULL))
        goto done;
    if (bytes && (!WriteFile(sender, input, bytes, &sent, NULL) || sent != bytes))
        goto done;
    if (second_message && (!WriteFile(sender, input, 3, &sent, NULL) || sent != 3))
        goto done;
    if (end_writer) {
        if (!CloseHandle(sender))
            goto done;
        sender = INVALID_HANDLE_VALUE;
    }

    ZeroMemory(&C, sizeof(C));
    C.work_cap = 40; C.native_work_cap = 250; C.clock_cap = 160;
    C.read_cap = C.work_read_cap = 4096; C.deadline = 1e100;
    if (!QueryPerformanceFrequency(&C.frequency) || C.frequency.QuadPart <= 0)
        goto done;
    C.epoch = now(); C.deadline = C.epoch + 2.0;
    fixture_started = TRUE;
    call_result = g2_s_detached_frame(reader, output, &length);
    pass = strcmp(C.issue, expected) == 0 && call_result == (expected[0] == 0) &&
           (!call_result || (length == bytes && memcmp(input, output, length) == 0)) &&
           C.work_calls <= 33 && C.source_read_requests <= G2_S_FRAME_CAP && !C.uncertain;
done:
    closed = TRUE;
    if (reader != INVALID_HANDLE_VALUE && !CloseHandle(reader))
        closed = FALSE;
    if (sender != INVALID_HANDLE_VALUE && !CloseHandle(sender))
        closed = FALSE;
    printf("{\"case\":\"%s\",\"admission_pass\":%s,\"issue\":\"%s\",\"setup_win32\":%lu,"
           "\"frame_body_bytes\":%lu,\"selected_calls\":%llu,\"native_calls_including_clock\":%llu,"
           "\"source_read_request_bytes\":%llu,\"closed\":%s,\"setup_complete\":%s}\n",
           label, pass && closed ? "true" : "false", fixture_started ? C.issue : "FIXTURE_SETUP",
           fixture_started ? 0 : GetLastError(), length,
           fixture_started ? (unsigned long long)C.work_calls : 0ULL,
           fixture_started ? (unsigned long long)C.native_work : 0ULL,
           fixture_started ? (unsigned long long)C.source_read_requests : 0ULL,
           closed ? "true" : "false", fixture_started ? "true" : "false");
    return pass && closed;
}

int main(void)
{
    unsigned passed = 0;
    passed += !!scenario("matched_and_EOF", 1, "", 738, FALSE, TRUE, TRUE);
    passed += !!scenario("body_over_cap", 2, "S_DETACHED_FRAME_WIDTH", 2049, FALSE, TRUE, TRUE);
    passed += !!scenario("two_messages", 3, "S_DETACHED_FRAME_EXTRA_MESSAGE", 738, TRUE, TRUE, TRUE);
    passed += !!scenario("receipt_without_EOF", 4, "S_DETACHED_FRAME_EOF_TIMEOUT", 738, FALSE, FALSE, TRUE);
    passed += !!scenario("empty_and_closed", 5, "S_DETACHED_FRAME_MISSING", 0, FALSE, TRUE, TRUE);
    passed += !!scenario("receipt_after_poll_window", 6, "S_DETACHED_FRAME_TIMEOUT", 0, FALSE, FALSE, TRUE);
    passed += !!scenario("blocking_reader_rejected", 7, "S_DETACHED_FRAME_MODE", 738, FALSE, TRUE, FALSE);
    return passed == 7 && fflush(stdout) == 0 ? 0 : 9;
}
