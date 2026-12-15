#ifndef G2_NATIVE_ENTRY_CONSUME_V3_H
#define G2_NATIVE_ENTRY_CONSUME_V3_H

#include "g2_native_root_birth_v3.h"

#define G2_ENTRY_CLAIM_LEAF L"ENTRY_consumed.json"
#define G2_ENTRY_CLAIM_SEEK ((Op)(O_LAST + 63))
#define G2_ENTRY_CLAIM_CAP 640U

typedef struct {
    HANDLE original;
    Identity identity;
    wchar_t path[PATH_CAP];
    BOOL protected_acl;
} G2EntrySlot;

typedef struct {
    HANDLE original;
    Identity identity;
    char digest[65];
    const G2RootBirth *bound_birth;
    DWORD owner_pid, open_error;
    uint64_t owner_created;
    BOOL invoked, open_issued, open_returned, existing;
    BOOL write_returned, file_flushed, readback, directory_flushed, committed;
} G2EntryClaim;

static BOOL g2_pin_entry_slot(G2EntrySlot *slot, const wchar_t *path, const char *id, BOOL protected_acl)
{
    char observed[49];
    if (slot->original || !beneath(path, RESEARCH_PATH) || wcslen(path) >= PATH_CAP ||
        (protected_acl && (!C.create_sd || !C.ordinary)))
        return fail("ENTRY_CONSUME_SLOT_SCOPE", 0);
    slot->original = open_file(path, GENERIC_READ | GENERIC_WRITE | READ_CONTROL,
                              FILE_SHARE_READ | FILE_SHARE_WRITE, OPEN_EXISTING, TRUE, FALSE, NULL);
    if (!slot->original || !file_identity(slot->original, path, &slot->identity, TRUE) ||
        (protected_acl && !acl_read_only(slot->original, TRUE, NULL)))
        return FALSE;
    identity_text(slot->identity.id, observed);
    if (strcmp(id, observed))
        return fail("ENTRY_CONSUME_SLOT_IDENTITY", 0);
    wcscpy_s(slot->path, PATH_CAP, path);
    slot->protected_acl = protected_acl;
    return TRUE;
}

static BOOL g2_commit_entry_claim(G2EntryClaim *claim, const G2EntrySlot *slot,
                                  const G2RootBirth *birth, const char *plan_sha, const char *manifest_sha)
{
    wchar_t path[PATH_CAP];
    char body[G2_ENTRY_CLAIM_CAP], directory_id[49], intended[65];
    Identity after = {0}, actual_dir = {0};
    SECURITY_ATTRIBUTES attributes = {sizeof(attributes), C.create_sd, FALSE};
    LARGE_INTEGER start = {0};
    HANDLE original;
    int size;

    if (claim->invoked || !slot->original || !slot->path[0] || !C.self.pid || !C.self.created ||
        (C.self_role_verified && !slot->protected_acl) ||
        (birth && (!birth->prepared || birth->create_issued)) ||
        !valid_digest(plan_sha) || !valid_digest(manifest_sha) ||
        !join(path, slot->path, G2_ENTRY_CLAIM_LEAF))
        return fail("ENTRY_CONSUME_PREPARED_SCOPE", 0);
    claim->invoked = TRUE;
    identity_text(slot->identity.id, directory_id);
    size = snprintf(body, sizeof(body),
        "{\"schema\":\"g2-entry-consumption/1\",\"state\":\"ENTRY_CONSUMED_BEFORE_ROOT_CREATE\","
        "\"directory_id\":\"%s\",\"plan_sha256\":\"%s\",\"manifest_sha256\":\"%s\","
        "\"entry_pid\":%lu,\"entry_created\":\"%llu\",\"runs\":1,\"automatic_reruns\":0}\n",
        directory_id, plan_sha, manifest_sha, C.self.pid, (unsigned long long)C.self.created);
    if (size <= 0 || (size_t)size >= sizeof(body))
        return fail("ENTRY_CONSUME_MARKER_WIDTH", 0);
    original = (HANDLE)(UINT_PTR)CALL(O_OPEN, 0, 0, (claim->open_issued = TRUE,
        CreateFileW(path, GENERIC_READ | GENERIC_WRITE | READ_CONTROL, FILE_SHARE_READ,
                    C.create_sd ? &attributes : NULL, CREATE_NEW, FILE_FLAG_OPEN_REPARSE_POINT, NULL)));
    claim->open_error = C.last_error;
    claim->open_returned = claim->open_issued;
    if (!original || original == INVALID_HANDLE_VALUE) {
        claim->existing = claim->open_returned &&
                          (claim->open_error == ERROR_FILE_EXISTS || claim->open_error == ERROR_ALREADY_EXISTS);
        return fail(claim->existing ? "ENTRY_CONSUME_SLOT_ALREADY_OCCUPIED" : "ENTRY_CONSUME_OPEN_UNCONFIRMED",
                    claim->open_error);
    }
    claim->original = hold(original, "entry_consumption_original");
    if (!claim->original || C.uncertain || !file_identity(claim->original, path, &claim->identity, FALSE) ||
        claim->identity.bytes || claim->identity.links != 1 ||
        memcmp(claim->identity.id, slot->identity.id, sizeof(ULONGLONG)) ||
        (slot->protected_acl && !acl_read_only(claim->original, TRUE, NULL)))
        return fail("ENTRY_CONSUME_MARKER_INITIAL_OBJECT", C.last_error);
    if (!write_bytes(claim->original, (const BYTE *)body, (DWORD)size))
        return FALSE;
    claim->write_returned = TRUE;
    if (!CALL(O_FLUSH, 0, 0, FlushFileBuffers(claim->original)))
        return fail("ENTRY_CONSUME_FILE_FLUSH", C.last_error);
    claim->file_flushed = TRUE;
    if (!CALL(G2_ENTRY_CLAIM_SEEK, 0, 0, SetFilePointerEx(claim->original, start, NULL, FILE_BEGIN)) ||
        !file_identity(claim->original, path, &after, FALSE) ||
        memcmp(claim->identity.id, after.id, sizeof(after.id)) || after.links != 1 || after.bytes != size ||
        !hash_handle(claim->original, &after, claim->digest, NULL, 0))
        return fail("ENTRY_CONSUME_SAME_ORIGINAL_READBACK", C.last_error);
    hash_memory(body, (size_t)size, intended);
    if (strcmp(claim->digest, intended))
        return fail("ENTRY_CONSUME_MARKER_CONTENT", 0);
    claim->readback = TRUE;
    if (!CALL(O_FLUSH, 0, 0, FlushFileBuffers(slot->original)))
        return fail("ENTRY_CONSUME_DIRECTORY_FLUSH", C.last_error);
    claim->directory_flushed = TRUE;
    if (!file_identity(slot->original, slot->path, &actual_dir, TRUE) ||
        memcmp(actual_dir.id, slot->identity.id, sizeof(actual_dir.id)) || C.uncertain)
        return fail("ENTRY_CONSUME_DIRECTORY_END_IDENTITY", C.last_error);
    claim->identity = after;
    claim->owner_pid = C.self.pid;
    claim->owner_created = C.self.created;
    claim->bound_birth = birth;
    claim->committed = TRUE;
    return TRUE;
}

static BOOL g2_create_root_with_entry_claim(G2RootBirth *birth, const G2EntryClaim *claim,
                                            const wchar_t *directory)
{
    if (!claim->committed || !claim->original || claim->bound_birth != birth ||
        claim->owner_pid != C.self.pid || claim->owner_created != C.self.created ||
        !same_file_end(claim->original, &claim->identity))
        return fail("ENTRY_CONSUME_COMMIT_REQUIRED", 0);
    return g2_create_suspended_root(birth, directory);
}

#endif
