#define wmain embedded_supervisor_main
#include "g2_native_supervisor_v27.c"
#undef wmain
#include "g2_native_keeper_claimed_receipts_v1.h"

#define READBACK_COMPONENT_PATH RESEARCH_PATH L"\\G2_DEFERRED_RECEIPT_READBACK_BUILD_V1"

static size_t source_bytes, claim_bytes;
static uint64_t legacy_publish, legacy_collect, deferred_publish, deferred_collect;
static unsigned int negative_claims;
static const char attempt[] = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa";
static const char stale_attempt[] = "bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb";

static BOOL collect(const wchar_t *path, Identity *id, char *digest, char *body, size_t capacity)
{
    HANDLE file = open_file(path, GENERIC_READ | READ_CONTROL, FILE_SHARE_READ,
                             OPEN_EXISTING, FALSE, FALSE, NULL);
    return file && file_identity(file, path, id, FALSE) &&
           hash_handle(file, id, digest, body, capacity) && close_held(file);
}

static BOOL exercise(void)
{
    const wchar_t legacy[] = READBACK_COMPONENT_PATH L"\\legacy.json";
    const wchar_t deferred[] = READBACK_COMPONENT_PATH L"\\deferred.json";
    wchar_t sidecar[PATH_CAP];
    char expected[65], observed[65], extra[65], claim[G2_READBACK_CLAIM_CAP];
    Identity legacy_id, file_id, claim_id, wrong;
    uint64_t before;

    if (!CALL(O_SDDL, 0, 0, ConvertStringSecurityDescriptorToSecurityDescriptorW(
                L"D:P(A;;FA;;;SY)(A;;FA;;;" OWNER_SID L")", SDDL_REVISION_1,
                &C.create_sd, NULL)))
        return FALSE;
    appendf("{\"sample\":\"");
    memset(C.report + C.report_used, 'x', 73700);
    C.report_used += 73700;
    appendf("\"}\n");
    source_bytes = C.report_used;
    if (C.report_overflow || source_bytes <= DOC_CAP)
        return FALSE;
    hash_memory(C.report, source_bytes, expected);
    before = C.source_read_requests;
    if (!publish(legacy, (const BYTE *)C.report, source_bytes))
        return FALSE;
    legacy_publish = C.source_read_requests - before;
    before = C.source_read_requests;
    if (!collect(legacy, &legacy_id, observed, NULL, 0) || strcmp(expected, observed))
        return FALSE;
    legacy_collect = C.source_read_requests - before;
    before = C.source_read_requests;
    if (!g2_publish_deferred_receipt(deferred, (const BYTE *)C.report, source_bytes, attempt))
        return FALSE;
    deferred_publish = C.source_read_requests - before;
    before = C.source_read_requests;
    if (!collect(deferred, &file_id, observed, NULL, 0) || strcmp(expected, observed) ||
        !g2_readback_claim_path(sidecar, deferred) ||
        !collect(sidecar, &claim_id, extra, claim, sizeof(claim)) ||
        !g2_readback_claim_matches(claim, (size_t)claim_id.bytes, attempt, &file_id, observed))
        return FALSE;
    deferred_collect = C.source_read_requests - before;
    claim_bytes = (size_t)claim_id.bytes;
    if (memcmp(file_id.id, legacy_id.id, sizeof(file_id.id)) == 0 ||
        (size_t)file_id.bytes != source_bytes || (size_t)legacy_id.bytes != source_bytes ||
        claim_bytes != g2_readback_claim_width(source_bytes))
        return FALSE;
    if (g2_readback_claim_matches(claim, claim_bytes, attempt, &legacy_id, expected))
        return FALSE;
    negative_claims++;
    if (g2_readback_claim_matches(claim, claim_bytes, stale_attempt, &file_id, expected))
        return FALSE;
    negative_claims++;
    wrong = file_id;
    wrong.bytes--;
    if (g2_readback_claim_matches(claim, claim_bytes, attempt, &wrong, expected))
        return FALSE;
    negative_claims++;
    observed[0] = observed[0] == 'a' ? 'b' : 'a';
    if (g2_readback_claim_matches(claim, claim_bytes, attempt, &file_id, observed))
        return FALSE;
    negative_claims++;
    return legacy_publish == source_bytes + 1 && legacy_collect == source_bytes + 1 &&
           deferred_publish == claim_bytes + 1 &&
           deferred_collect == source_bytes + 1 + claim_bytes + 1;
}

int wmain(int argc, wchar_t **argv)
{
    BOOL ok;
    (void)argv;
    if (argc != 1 || !g2_chain_open_meter(400000, 12))
        return 2;
    C.write_cap = 200000;
    ok = exercise();
    if (!release_all())
        ok = FALSE;
    printf("{\"passed\":%s,\"body_bytes\":%zu,\"claim_bytes\":%zu,\"legacy_publish\":%llu,"
           "\"legacy_collect\":%llu,\"deferred_publish\":%llu,\"deferred_collect\":%llu,"
           "\"negative_claims\":%u,\"live_handles\":%zu,\"formal_starts\":0}\n",
           ok ? "true" : "false", source_bytes, claim_bytes, (unsigned long long)legacy_publish,
           (unsigned long long)legacy_collect, (unsigned long long)deferred_publish,
           (unsigned long long)deferred_collect, negative_claims, C.live);
    return ok ? 0 : 2;
}
