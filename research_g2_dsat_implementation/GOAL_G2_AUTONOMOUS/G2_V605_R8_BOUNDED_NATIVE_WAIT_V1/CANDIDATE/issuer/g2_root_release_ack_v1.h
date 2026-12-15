#ifndef G2_ROOT_RELEASE_ACK_V1_H
#define G2_ROOT_RELEASE_ACK_V1_H

/* Ordinary component contract. The caller separately qualifies the sender
   and the relationship of the observed endpoint to the protected issuer. */
#define G2_ROOT_RELEASE_ACK_BYTES 172U

typedef struct {
    DWORD pid;
    uint64_t created;
} G2AckProcessRef;

typedef struct {
    G2AckProcessRef issuer, root, supervisor;
    char manifest_sha[65], receipt_sha[65];
} G2RootReleaseBinding;

static void g2_ack_put_le(BYTE *dst, uint64_t value, size_t width)
{
    for (size_t i = 0; i < width; ++i)
        dst[i] = (BYTE)(value >> (i * 8));
}

static BOOL g2_ack_encode(const G2RootReleaseBinding *binding, BYTE out[G2_ROOT_RELEASE_ACK_BYTES])
{
    static const BYTE magic[] = "G2SACK1\n";
    const G2AckProcessRef bound_roles[] = {binding->issuer, binding->root, binding->supervisor};
    size_t used = sizeof(magic) - 1;
    _Static_assert(sizeof(magic) - 1 + 3 * (4 + 8) + 2 * 64 == G2_ROOT_RELEASE_ACK_BYTES, "ack frame layout");
    if (!bound_roles[0].pid || !bound_roles[1].pid || !bound_roles[2].pid ||
        bound_roles[0].pid == bound_roles[1].pid || bound_roles[0].pid == bound_roles[2].pid || bound_roles[1].pid == bound_roles[2].pid ||
        !bound_roles[0].created || bound_roles[0].created > bound_roles[1].created || bound_roles[1].created > bound_roles[2].created ||
        binding->manifest_sha[64] != 0 || binding->receipt_sha[64] != 0 ||
        !valid_digest(binding->manifest_sha) || !valid_digest(binding->receipt_sha))
        return FALSE;
    memcpy(out, magic, used);
    for (size_t i = 0; i < _countof(bound_roles); ++i) {
        g2_ack_put_le(out + used, bound_roles[i].pid, 4);
        g2_ack_put_le(out + used + 4, bound_roles[i].created, 8);
        used += 12;
    }
    memcpy(out + used, binding->manifest_sha, 64);
    memcpy(out + used + 64, binding->receipt_sha, 64);
    return TRUE;
}

static BOOL g2_ack_matches(const G2RootReleaseBinding *expected, const char *body, DWORD bytes)
{
    BYTE canonical[G2_ROOT_RELEASE_ACK_BYTES];
    return bytes == G2_ROOT_RELEASE_ACK_BYTES &&
           g2_ack_encode(expected, canonical) && !memcmp(body, canonical, sizeof(canonical));
}
#endif
