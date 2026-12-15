#include "entry_candidate_embedded.c"
#include "g2_native_entry_plan_sender_v1.h"
#include "g2_issuer_entry_status_grants_v1.h"
#include <fcntl.h>
#include <io.h>

/* These fixtures only reserve occupancy. The offer-width occupant is not
   parsed as a ROOT offer or used as proof of any role. */
static const char banner[] =
    "{\"state\":\"NATIVE_ENTRY_AWAITING_PROTECTED_PLAN\",\"pid\":4294967295,"
    "\"created\":\"18446744073709551615\",\"formal_starts\":0}\r\n";
static char offer_occupant[G2_ENTRY_ROOT_OFFER_MAX - 1U];
static const char terminal_start[] = "{\"fixture\":\"V561\",\"terminal\":\"";
static const char terminal_end[] = "\"}\n";

typedef struct {
    unsigned reads, more_data, boundaries;
    uint64_t requests, bytes;
    BOOL eof;
} StatusCapture;

static BOOL write_prefix(HANDLE writer, const char *frame, DWORD size)
{
    DWORD returned = 0;
    return CALL_IO_H(O_WRITE, 0, size, writer, WriteFile(writer, frame, size, &returned, NULL), returned) &&
        returned == size;
}

static void load_terminal(void)
{
    const size_t limit = G2_ENTRY_SUMMARY_CAP - 2U;
    const size_t suffix = sizeof(terminal_end) - 1;
    memcpy(C.report, terminal_start, sizeof(terminal_start) - 1);
    for (size_t i = sizeof(terminal_start) - 1; i < limit - suffix; ++i)
        C.report[i] = (char)('a' + i % 26);
    memcpy(C.report + limit - suffix, terminal_end, suffix);
    C.report_used = limit;
}

static BOOL capture_frame(HANDLE reader, const char *expected, size_t size, StatusCapture *capture)
{
    char block[4096];
    size_t offset = 0;
    while (offset < size) {
        DWORD got = 0;
        BOOL ok;
        ++capture->reads;
        capture->requests += sizeof(block);
        ok = (BOOL)CALL_IO_H(O_READ, sizeof(block), 0, reader,
            ReadFile(reader, block, sizeof(block), &got, NULL), got);
        if (!got || got > sizeof(block) || fwrite(block, 1, got, stdout) != got) return FALSE;
        if (got > size - offset || memcmp(block, expected + offset, got)) return FALSE;
        offset += got;
        capture->bytes += got;
        if (ok) {
            if (offset != size) return FALSE;
            ++capture->boundaries;
        } else {
            if (C.last_error != ERROR_MORE_DATA || offset == size) return FALSE;
            ++capture->more_data;
        }
    }
    return TRUE;
}

static BOOL capture_eof(HANDLE reader, StatusCapture *capture)
{
    char extra = 0;
    DWORD got = 0;
    ++capture->reads;
    ++capture->requests;
    capture->eof = !CALL_IO_H(O_READ, 1, 0, reader, ReadFile(reader, &extra, 1, &got, NULL), got) &&
        !got && C.last_error == ERROR_BROKEN_PIPE;
    return capture->eof;
}

int wmain(int argc, wchar_t **argv)
{
    HANDLE reader = NULL, writer = NULL;
    wchar_t name[128];
    StatusCapture capture = {0};
    BOOL large, sent = FALSE, closed, matched = FALSE, writer_closed = FALSE, expected_write = FALSE;
    DWORD request, observed = 0, queued = 0, observed_terminal = 0;
    const size_t prefix_bytes = sizeof(banner) - 1 + sizeof(offer_occupant);
    uint64_t before_requests, before_returns, body_requests = 0, body_returns = 0;
    const char *stage = "ARGUMENTS";
    int report;
    if (argc != 2 || (wcscmp(argv[1], L"--small") && wcscmp(argv[1], L"--bounded"))) return 2;
    large = !wcscmp(argv[1], L"--bounded");
    request = large ? G2_ISSUER_STATUS_REQUEST_CEILING : G2_ISSUER_STATUS_PIPE_CAP;
    if (_setmode(_fileno(stdout), _O_BINARY) < 0 || !g2_chain_open_meter(1048576, 16)) return 2;
    C.write_cap = G2_ISSUER_STATUS_REQUEST_CEILING;
    C.tail_read_cap = C.read_cap;
    stage = "STATUS_ENDPOINT";
    if (!CALL(O_SDDL, 0, 0, ConvertStringSecurityDescriptorToSecurityDescriptorW(
            L"D:P(A;;GA;;;SY)(A;;GA;;;" OWNER_SID L")", 1, &C.create_sd, NULL)) ||
        swprintf_s(name, _countof(name), L"\\\\.\\pipe\\g2-issuer-v561-%lu", GetCurrentProcessId()) <= 0 ||
        !g2_issuer_prepare_entry_status(name, C.create_sd, request, &observed, &reader, &writer))
        goto finish;
    stage = "STATUS_PREFIX";
    memset(offer_occupant, 'O', sizeof(offer_occupant) - 1);
    offer_occupant[sizeof(offer_occupant) - 1] = '\n';
    if (!write_prefix(writer, banner, sizeof(banner) - 1) ||
        !write_prefix(writer, offer_occupant, sizeof(offer_occupant))) goto finish;

    stage = "TERMINAL_NATIVE_WRITE";
    load_terminal();
    entry_summary_target = writer;
    before_requests = C.write_requests;
    before_returns = C.returned_writes;
    sent = entry_emit_terminal_summary();
    body_requests = C.write_requests - before_requests;
    body_returns = C.returned_writes - before_returns;
    expected_write = entry_terminal_write_issued && body_requests == G2_ENTRY_SUMMARY_CAP - 1U &&
        (large ? sent && body_returns == body_requests :
            !sent && !body_returns && !strcmp(C.issue, "ENTRY_STDOUT_SHORT_WRITE")) && !C.uncertain;

    stage = "CLOSE_AND_CAPTURE_RAW";
    C.tail = TRUE;
    if (!CALL(G2_ENTRY_PIPE_PEEK, sizeof(queued), 0, PeekNamedPipe(reader, NULL, 0, NULL, &queued, NULL)) ||
        queued < prefix_bytes || queued - prefix_bytes >= G2_ENTRY_SUMMARY_CAP || !close_held(writer)) goto finish;
    writer_closed = TRUE;
    observed_terminal = (DWORD)(queued - prefix_bytes);
    matched = capture_frame(reader, banner, sizeof(banner) - 1, &capture) &&
        capture_frame(reader, offer_occupant, sizeof(offer_occupant), &capture) &&
        (!observed_terminal || capture_frame(reader, C.report, observed_terminal, &capture)) &&
        capture_eof(reader, &capture) && fflush(stdout) == 0;

finish:
    closed = release_all();
    expected_write = expected_write && observed_terminal == body_returns;
    report = fprintf(stderr, "{\"state\":\"%s\",\"fixture\":\"%s\",\"stage\":\"%s\","
        "\"issue\":\"%s\",\"error\":%lu,\"capacity_requested\":%lu,\"capacity_observed\":%lu,"
        "\"banner_bytes\":%zu,\"offer_occupant_bytes\":%zu,\"write_issued\":%s,\"write_success\":%s,"
        "\"terminal_write_requests\":%llu,\"terminal_write_returns\":%llu,\"queued_before_drain\":%lu,"
        "\"writer_closed_before_drain\":%s,\"read_calls\":%u,\"read_requests\":%llu,"
        "\"read_bytes\":%llu,\"more_data\":%u,\"message_boundaries\":%u,\"eof\":%s,"
        "\"same_raw\":%s,\"known_handles_closed\":%s,\"work_calls\":%llu,\"tail_calls\":%llu,"
        "\"formal_starts\":0}\n",
        matched && closed && expected_write ? (large ? "PASS_BOUNDED_FULL_TERMINAL" : "PASS_SMALL_CAPACITY_REFUSAL") :
            "FIXTURE_UNCONFIRMED", large ? "bounded" : "small", stage, C.issue, C.issue_error,
        request, observed, sizeof(banner) - 1, sizeof(offer_occupant),
        entry_terminal_write_issued ? "true" : "false", sent ? "true" : "false",
        (unsigned long long)body_requests, (unsigned long long)body_returns, queued,
        writer_closed ? "true" : "false", capture.reads, (unsigned long long)capture.requests,
        (unsigned long long)capture.bytes, capture.more_data, capture.boundaries,
        capture.eof ? "true" : "false", matched ? "true" : "false", closed ? "true" : "false",
        (unsigned long long)C.work_calls, (unsigned long long)C.tail_calls);
    return report > 0 && fflush(stderr) == 0 && matched && closed && expected_write ? 0 : 2;
}
