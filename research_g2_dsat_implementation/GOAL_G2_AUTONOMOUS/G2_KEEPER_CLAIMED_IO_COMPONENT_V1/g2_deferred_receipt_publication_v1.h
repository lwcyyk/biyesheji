#ifndef G2_DEFERRED_RECEIPT_PUBLICATION_V1_H
#define G2_DEFERRED_RECEIPT_PUBLICATION_V1_H

#pragma warning(push)
#pragma warning(disable:4505)

#define G2_READBACK_CLAIM_CAP 384

static int g2_readback_claim(char claim[G2_READBACK_CLAIM_CAP], const char *attempt,
                            const Identity *id, const char *digest)
{
    char file_id[49];
    if (!valid_digest(attempt) || !valid_digest(digest) ||
        id->bytes <= 0 || id->bytes >= REPORT_CAP || id->links != 1)
        return -1;
    identity_text(id->id, file_id);
    return sprintf_s(claim, G2_READBACK_CLAIM_CAP,
        "{\"schema\":\"g2-deferred-receipt-readback/1\",\"manifest_sha256\":\"%s\","
        "\"file_id\":\"%s\",\"bytes\":%lld,\"body_sha256\":\"%s\"}\n",
        attempt, file_id, (long long)id->bytes, digest);
}

static size_t g2_readback_claim_width(size_t bytes)
{
    const char zeros[] = "0000000000000000000000000000000000000000000000000000000000000000";
    Identity width = {0};
    char body[G2_READBACK_CLAIM_CAP];
    int size;
    width.bytes = (LONGLONG)bytes;
    width.links = 1;
    size = g2_readback_claim(body, zeros, &width, zeros);
    return size < 0 ? 0 : (size_t)size;
}

static BOOL g2_readback_claim_path(wchar_t path[PATH_CAP], const wchar_t *receipt)
{
    return safe_path(receipt) && beneath(receipt, RESEARCH_PATH) &&
           wcslen(receipt) + 14 < PATH_CAP &&
           swprintf_s(path, PATH_CAP, L"%s.readback.json", receipt) > 0 &&
           safe_path(path);
}

/* Only the success receipt uses this path. Authority must match the claim
   against one subsequent complete protected file read and its real EOF. */
static BOOL g2_publish_deferred_receipt(const wchar_t *path, const BYTE *raw,
                                       size_t n, const char *attempt)
{
    Identity id = {0};
    wchar_t sidecar[PATH_CAP];
    HANDLE file;
    char digest[65], claim[G2_READBACK_CLAIM_CAP];
    int claim_size;
    size_t offset = 0, reserved = g2_readback_claim_width(n);

    if (!reserved || !valid_digest(attempt) ||
        !g2_readback_claim_path(sidecar, path) || !C.create_sd ||
        n + reserved + C.write_requests + C.raw_reservation > C.write_cap)
        return fail("DEFERRED_RECEIPT_SCOPE_OR_RESERVATION", 0);
    file = open_file(path, GENERIC_READ | GENERIC_WRITE | READ_CONTROL, FILE_SHARE_READ,
                     CREATE_NEW, FALSE, FALSE, C.create_sd);
    if (!file || !file_identity(file, path, &id, FALSE) || id.bytes || id.links != 1)
        return fail("DEFERRED_RECEIPT_CREATE_NEW_OBJECT", 0);
    hash_memory(raw, n, digest);
    id.bytes = (LONGLONG)n;
    claim_size = g2_readback_claim(claim, attempt, &id, digest);
    if (claim_size <= 0 || (size_t)claim_size != reserved)
        return fail("DEFERRED_RECEIPT_CLAIM_SIZE", 0);
    while (offset < n) {
        DWORD size = (DWORD)(n - offset > 8192 ? 8192 : n - offset);
        if (!write_bytes(file, raw + offset, size))
            return FALSE;
        offset += size;
    }
    if (!CALL(O_FLUSH, 0, 0, FlushFileBuffers(file)) || !same_file_end(file, &id) ||
        !close_held(file))
        return fail("DEFERRED_RECEIPT_SYNC_OR_ID_UNKNOWN", C.last_error);
    /* The small protected claim uses the existing readback protocol. */
    return publish(sidecar, (const BYTE *)claim, reserved);
}

static BOOL g2_readback_claim_matches(const char *body, size_t length, const char *attempt,
                                     const Identity *id, const char *digest)
{
    char canonical[G2_READBACK_CLAIM_CAP];
    int expected = g2_readback_claim(canonical, attempt, id, digest);
    return expected > 0 && length == (size_t)expected && !memcmp(body, canonical, length);
}

static BOOL g2_verify_protected_readback_claim(const wchar_t *receipt, const Identity *expected,
                                              const char *attempt, const char *digest)
{
    wchar_t path[PATH_CAP];
    char body[G2_READBACK_CLAIM_CAP], sha[65];
    Identity id = {0};
    HANDLE file;
    if (!g2_readback_claim_path(path, receipt))
        return FALSE;
    file = open_file(path, GENERIC_READ | READ_CONTROL, FILE_SHARE_READ,
                     OPEN_EXISTING, FALSE, FALSE, NULL);
    if (!file || !file_identity(file, path, &id, FALSE) ||
        id.bytes <= 0 || id.bytes >= G2_READBACK_CLAIM_CAP || id.links != 1 ||
        !g2_fixture_acl_only(file, TRUE, NULL) ||
        !hash_handle(file, &id, sha, body, sizeof(body)) ||
        !g2_readback_claim_matches(body, (size_t)id.bytes, attempt, expected, digest) ||
        !close_held(file))
        return fail("EXTERNAL_RECEIPT_DEFERRED_CLAIM", 0);
    return TRUE;
}

#pragma warning(pop)
#endif
