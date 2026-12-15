#define wmain g2_unused_production_main
#include "supervisor_candidate.c"
#undef wmain
#include "issuer_carrier.h"
#include "g2_root_release_ack_v1.h"
#include "g2_ack_reader_identity_v1.h"

typedef enum {
    VALID, EMPTY, WRONG_S_BIRTH, WRONG_RECEIPT, WRONG_MANIFEST, ACK_SHORT, ACK_LONG, EXTRA, WRITER_OPEN
} Case;

typedef struct {
    DWORD bytes, available, remainder, error;
    BOOL returned;
} Peek;

static Peek observe_peek(HANDLE reader, char *bytes, DWORD cap)
{
    Peek result = {0};
    result.returned = (BOOL)CALL(G2_S_FRAME_PIPE_PEEK, cap + 12U, 0,
        PeekNamedPipe(reader, bytes, cap, &result.bytes, &result.available, &result.remainder));
    result.error = result.returned ? 0 : C.last_error;
    return result;
}

static BOOL fixture_write(HANDLE handle, const BYTE *body, DWORD size)
{
    DWORD returned = 0;
    return CALL_IO(O_WRITE, 0, size, WriteFile(handle, body, size, &returned, NULL), returned) && returned == size;
}

static BOOL fixture_carrier(G2IssuerCarrier *carrier, unsigned slot, unsigned lane)
{
    wchar_t name[128];
    if (swprintf_s(name, _countof(name), L"\\\\.\\pipe\\g2-issuer-v537-%lu-%u-%u",
                   GetCurrentProcessId(), slot, lane) <= 0)
        return FALSE;
    return g2_issuer_carrier_prepare(carrier, name, C.create_sd);
}

static BOOL same_peek(Peek a, Peek b)
{
    return a.returned == b.returned && a.bytes == b.bytes &&
           a.available == b.available && a.remainder == b.remainder && a.error == b.error;
}

static BOOL run_case(Case fault, const char *name, const char *framing_issue)
{
    static const BYTE receipt[] = {'s','y','n','0','0','0','1'};
    G2IssuerCarrier ack = {0}, original = {0};
    G2RootReleaseBinding expected = {{10,100}, {20,200}, {30,300}, {0}, {0}}, sent;
    BYTE frame[G2_ROOT_RELEASE_ACK_BYTES+1] = {0};
    char ack_body[G2_ROOT_RELEASE_ACK_BYTES], receipt_body[G2_S_FRAME_CAP];
    char open_body[sizeof(receipt)] = {0}, closed_body[sizeof(receipt)] = {0};
    char issue[96] = {0};
    DWORD ack_len = 0, receipt_len = 0;
    uint64_t start_calls = 0, start_reads = 0, frame_calls = 0, frame_reads = 0;
    Peek open_peek = {0}, closed_peek = {0};
    BOOL framed = FALSE, bound = FALSE, receipt_ok = FALSE, closed = FALSE, pass = FALSE;

    ZeroMemory(&C, sizeof(C));
    C.work_cap = 128;
    C.tail_cap = 32;
    C.handle_cap = 8;
    C.clock_cap = 700;
    C.native_work_cap = 768;
    C.native_tail_cap = 192;
    C.read_cap = C.work_read_cap = C.tail_read_cap = 8192;
    C.write_cap = 1024;
    C.deadline = 2.0;
    if (!QueryPerformanceFrequency(&C.frequency) || C.frequency.QuadPart <= 0)
        goto done;
    C.epoch = now();
    C.deadline = C.epoch + 2.0;
    if (!CALL(O_SDDL, 0, 0, ConvertStringSecurityDescriptorToSecurityDescriptorW(
           L"D:P(A;;GA;;;SY)(A;;GA;;;" OWNER_SID L")", 1, &C.create_sd, NULL)) ||
        !fixture_carrier(&original, (unsigned)fault, 0) || !fixture_carrier(&ack, (unsigned)fault, 1))
        goto done;
    if (original.reader == ack.reader || original.writer == ack.writer ||
        !fixture_write(original.writer, receipt, sizeof(receipt)))
        goto done;
    open_peek = observe_peek(original.reader, open_body, sizeof(open_body));
    if (!close_held(original.writer))
        goto done;
    original.writer = NULL;
    closed_peek = observe_peek(original.reader, closed_body, sizeof(closed_body));
    if (!open_peek.returned || !closed_peek.returned ||
        open_peek.bytes != sizeof(receipt) || closed_peek.bytes != sizeof(receipt) ||
        memcmp(open_body, receipt, sizeof(receipt)) || memcmp(closed_body, receipt, sizeof(receipt)))
        goto done;

    hash_memory("synthetic-manifest", 18, expected.manifest_sha);
    hash_memory(closed_body, sizeof(closed_body), expected.receipt_sha);
    sent = expected;
    if (fault == WRONG_S_BIRTH) ++sent.supervisor.created;
    if (fault == WRONG_RECEIPT) sent.receipt_sha[0] = sent.receipt_sha[0] == '0' ? '1' : '0';
    if (fault == WRONG_MANIFEST) sent.manifest_sha[0] = sent.manifest_sha[0] == '0' ? '1' : '0';
    if (!g2_ack_encode(&sent, frame))
        goto done;
    if (fault != EMPTY && !fixture_write(ack.writer, frame, G2_ROOT_RELEASE_ACK_BYTES - (fault == ACK_SHORT ? 1U : 0U) + (fault == ACK_LONG ? 1U : 0U)))
        goto done;
    if (fault == EXTRA && !fixture_write(ack.writer, frame, 1))
        goto done;
    if (fault != WRITER_OPEN) {
        if (!close_held(ack.writer))
            goto done;
        ack.writer = NULL;
    }
    start_calls = C.work_calls;
    start_reads = C.source_read_requests;
    framed = g2_detached_frame_bounded(ack.reader, ack_body, sizeof(ack_body), TRUE, &ack_len);
    frame_calls = C.work_calls - start_calls;
    frame_reads = C.source_read_requests - start_reads;
    strcpy_s(issue, sizeof(issue), C.issue);
    bound = framed && g2_ack_matches(&expected, ack_body, ack_len);
    if (fault == VALID) {
        receipt_ok = g2_s_detached_frame(original.reader, receipt_body, &receipt_len) &&
                     receipt_len == sizeof(receipt) && !memcmp(receipt_body, receipt, sizeof(receipt));
    }
    pass = same_peek(open_peek, closed_peek) &&
           framed == (framing_issue == NULL) && bound == (fault == VALID) &&
           !strcmp(issue, framing_issue ? framing_issue : "") &&
           (fault != VALID || receipt_ok);
done:
    closed = release_all();
    printf("{\"case\":\"%s\",\"same_peek_before_after_writer_close\":%s,\"before_available\":%lu,"
           "\"after_available\":%lu,\"framed\":%s,\"bound\":%s,\"ack_bytes\":%lu,\"receipt_bytes_after_ack\":%lu,"
           "\"receipt_eof\":%s,\"issue\":\"%s\",\"ack_selected\":%llu,\"ack_requested_read\":%llu,"
           "\"total_work\":%llu,\"total_tail\":%llu,\"closed\":%s,\"pass\":%s}\n",
           name, same_peek(open_peek,closed_peek)?"true":"false", open_peek.available, closed_peek.available,
           framed?"true":"false", bound?"true":"false", ack_len, receipt_len, receipt_ok?"true":"false",
           issue[0]?issue:C.issue,(unsigned long long)frame_calls,(unsigned long long)frame_reads,
           (unsigned long long)C.work_calls,(unsigned long long)C.tail_calls,
           closed?"true":"false", (pass&&closed)?"true":"false");
    return pass && closed;
}


static BOOL check_reader_identity(unsigned test, const char *issue)
{
    G2IssuerCarrier receipt = {0}, ack = {0};
    HANDLE reader = NULL, source;
    const HANDLE self = (HANDLE)(LONG_PTR)-1;
    BOOL observed = FALSE, pass = FALSE, closed;
    char observed_issue[96] = {0};
    uint64_t start = 0, calls = 0;

    ZeroMemory(&C,sizeof(C));
    C.work_cap=128; C.tail_cap=32; C.handle_cap=8; C.clock_cap=700;
    C.native_work_cap=768; C.native_tail_cap=192;
    C.read_cap=C.work_read_cap=C.tail_read_cap=8192; C.write_cap=1024;
    C.deadline=2.0;
    if(!QueryPerformanceFrequency(&C.frequency) || C.frequency.QuadPart<=0)
        goto done;
    C.epoch=now();
    C.deadline=C.epoch+2.0;
    if(!CALL(O_SDDL,0,0,ConvertStringSecurityDescriptorToSecurityDescriptorW(
           L"D:P(A;;GA;;;SY)(A;;GA;;;" OWNER_SID L")",1,&C.create_sd,NULL)) ||
       !fixture_carrier(&receipt,100+test,0) || !fixture_carrier(&ack,100+test,1))
        goto done;
    source=test==1 ? receipt.reader : ack.reader;
    if(!CALL(O_DUPLICATE_HANDLE,0,0,
          DuplicateHandle(self,source,self,&reader,test==2 ? FILE_GENERIC_READ|FILE_WRITE_ATTRIBUTES : FILE_GENERIC_READ,TRUE,0)) ||
       !hold(reader,"fixture_received_ack"))
        goto done;
    start=C.work_calls;
    observed=g2_ack_reader_identity(reader,receipt.reader,GetCurrentProcessId(),
                                    G2_S_FRAME_FILE_TYPE,G2_S_FRAME_PIPE_STATE,G2_ISSUER_PIPE_SERVER);
    calls=C.work_calls-start;
    strcpy_s(observed_issue,sizeof(observed_issue),C.issue);
    pass=observed==(issue==NULL) && !strcmp(observed_issue,issue?issue:"");
done:
    closed=release_all();
    printf("{\"identity_case\":%u,\"accepted\":%s,\"issue\":\"%s\",\"selected\":%llu,\"closed\":%s,\"pass\":%s}\n",
           test,observed?"true":"false",observed_issue[0]?observed_issue:C.issue,
           (unsigned long long)calls,closed?"true":"false",(closed&&pass)?"true":"false");
    return closed&&pass;
}

int wmain(void)
{
    BOOL ok = TRUE;
    if (!run_case(VALID, "valid", NULL)) ok = FALSE;
    if (!run_case(EMPTY, "missing", "S_DETACHED_FRAME_MISSING")) ok = FALSE;
    if (!run_case(WRONG_S_BIRTH, "wrong_S_birth_same_pid", NULL)) ok = FALSE;
    if (!run_case(WRONG_RECEIPT, "wrong_receipt_sha", NULL)) ok = FALSE;
    if (!run_case(WRONG_MANIFEST, "wrong_manifest_sha", NULL)) ok = FALSE;
    if (!run_case(ACK_SHORT, "short_frame", "S_DETACHED_FRAME_WIDTH")) ok = FALSE;
    if (!run_case(ACK_LONG, "long_frame", "S_DETACHED_FRAME_WIDTH")) ok = FALSE;
    if (!run_case(EXTRA, "extra_message", "S_DETACHED_FRAME_EXTRA_MESSAGE")) ok = FALSE;
    if (!run_case(WRITER_OPEN, "open_ack_writer", "S_DETACHED_FRAME_EOF_TIMEOUT")) ok = FALSE;
    if (!check_reader_identity(0, NULL)) ok = FALSE;
    if (!check_reader_identity(1, "ACK_AND_RECEIPT_OBJECT_NOT_DISTINCT")) ok = FALSE;
    if (!check_reader_identity(2, "ACK_READER_CARRIER_UNBOUND")) ok = FALSE;
    if (fflush(stdout)) return 3;
    return ok ? 0 : 2;
}
