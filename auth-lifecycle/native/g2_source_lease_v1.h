#ifndef G2_SOURCE_LEASE_V1_H
#define G2_SOURCE_LEASE_V1_H

/* This component uses the existing Win32 file helpers and operation meter.
   The caller authenticates the expected reference and qualifies the holder. */
#define G2_SOURCE_OBSERVER_ACCESS (FILE_READ_ATTRIBUTES | READ_CONTROL | SYNCHRONIZE)

static BOOL g2_source_identity_matches(const Identity *actual,
                                       const char *expected_id, uint64_t expected_bytes)
{
    char id[49];
    identity_text(actual->id, id);
    return actual->bytes >= 0 && (uint64_t)actual->bytes == expected_bytes &&
           strcmp(id, expected_id) == 0;
}

/* On failure the guard, if opened, stays in the caller's handle ledger. */
static BOOL g2_source_lease_acquire(Pin *lease, const wchar_t *path,
                                    const char *id, uint64_t bytes, const char *sha)
{
    if (!safe_path(path) || wcslen(path) >= PATH_CAP || strlen(id) != 48 ||
        !bytes || bytes > SOURCE_CAP || !valid_digest(sha) || lease->handle)
        return fail("SHARED_SOURCE_REFERENCE", 0);

    lease->handle = open_file(path, GENERIC_READ | READ_CONTROL, FILE_SHARE_READ,
                              OPEN_EXISTING, FALSE, FALSE, NULL);
    if (!lease->handle)
        return FALSE;
    wcscpy_s(lease->path, PATH_CAP, path);
    if (!file_identity(lease->handle, path, &lease->identity, FALSE))
        return FALSE;
    if (!g2_source_identity_matches(&lease->identity, id, bytes))
        return fail("SHARED_SOURCE_ID_OR_LENGTH", 0);
    if (!hash_handle(lease->handle, &lease->identity, lease->sha, NULL, 0))
        return FALSE;
    if (strcmp(lease->sha, sha) != 0)
        return fail("SHARED_SOURCE_SHA256", 0);
    return TRUE;
}

static BOOL g2_source_observer_identity(HANDLE observer, const wchar_t *path,
                                        Identity *actual, DWORD *granted)
{
    BYTE basic[56] = {0};
    ULONG used = 0;

    if ((LONG)CALL(O_ROOT_OBJECT, sizeof(basic), 0,
                   NtQueryObject(observer, 0, basic, sizeof(basic), &used)) != 0 ||
        used != sizeof(basic))
        return fail("SHARED_SOURCE_OBSERVER_ACCESS_QUERY", C.last_error);
    memcpy(granted, basic + sizeof(DWORD), sizeof(*granted));
    if (*granted != G2_SOURCE_OBSERVER_ACCESS)
        return fail("SHARED_SOURCE_OBSERVER_NOT_METADATA_ONLY", 0);
    return file_identity(observer, path, actual, FALSE);
}

/* A read-only view of the original object. This helper does not transfer ownership
   of the guard or authenticate a claim that came from another execution role. */
static HANDLE g2_source_observer_duplicate(HANDLE guard, BOOL inheritable)
{
    HANDLE self = (HANDLE)(LONG_PTR)-1;
    HANDLE observer = NULL;

    if (!CALL(O_DUPLICATE_HANDLE, 0, 0,
              DuplicateHandle(self, guard, self, &observer, G2_SOURCE_OBSERVER_ACCESS,
                              inheritable, 0))) {
        if (observer)
            C.uncertain = TRUE;
        fail("SHARED_SOURCE_OBSERVER_DUPLICATE", C.last_error);
        return NULL;
    }
    return hold(observer, "shared_source_metadata");
}

#endif
