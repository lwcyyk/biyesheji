#ifndef G2_ROOT_SOURCE_GRANT_V2_H
#define G2_ROOT_SOURCE_GRANT_V2_H

#pragma warning(push)
#pragma warning(disable:4505)
#include "g2_source_lease_v1.h"
#include "g2_source_image_binding_v1.h"

#define G2_ROOT_SOURCE_FLAG L"--root-source"

typedef struct {
    HANDLE metadata;
    HANDLE mapping;
} G2RootSourceGrant;

/* verified must be the same held source used in the complete hash check.
   The issuer keeps that original handle until the Job is terminal. */
static BOOL g2_issue_root_source_grant(const Pin *verified, G2RootSourceGrant *grant)
{
    if (!verified || !verified->handle || verified->identity.bytes < G2_MAP_SIZE ||
        verified->identity.links != 1 || !safe_path(verified->path) ||
        !valid_digest(verified->sha) || grant->metadata || grant->mapping ||
        !same_file_end(verified->handle, &verified->identity))
        return fail("ROOT_ISSUER_VERIFIED_SOURCE", 0);
    grant->metadata = g2_source_observer_duplicate(verified->handle, TRUE);
    if (!grant->metadata)
        return FALSE;
    grant->mapping = g2_source_map_grant(verified->handle);
    return grant->mapping != NULL;
}

static BOOL g2_parse_root_source_grant(int argc, wchar_t **argv, int first,
                                       G2RootSourceGrant *grant)
{
    uint64_t metadata, mapping;
    if (argc != first + 3 || wcscmp(argv[first], G2_ROOT_SOURCE_FLAG) ||
        !root_decimal(argv[first + 1], &metadata) ||
        !root_decimal(argv[first + 2], &mapping) || metadata == mapping)
        return fail("ROOT_SOURCE_GRANT_ARGS", 0);
    grant->metadata = (HANDLE)(UINT_PTR)metadata;
    grant->mapping = (HANDLE)(UINT_PTR)mapping;
    return TRUE;
}

static BOOL g2_append_root_source_grant(wchar_t *line, size_t capacity,
                                        const G2RootSourceGrant *grant)
{
    size_t width = wcsnlen(line, capacity);
    return width < capacity && grant->metadata && grant->mapping &&
           grant->metadata != grant->mapping &&
           swprintf_s(line + width, capacity - width, L" %s %llu %llu", G2_ROOT_SOURCE_FLAG,
                       (unsigned long long)(UINT_PTR)grant->metadata,
                       (unsigned long long)(UINT_PTR)grant->mapping) > 0;
}

/* The protected manifest and original issuer process are checked by the
   caller. The reason for inheriting both views is to avoid re-reading the
   body under that verified, uninterrupted source custody interval. */
static BOOL g2_accept_root_source_grant(const G2RootSourceGrant *grant, const wchar_t *path,
                                        uint64_t bytes, const char *expected_id,
                                        const char *expected_sha, Pin *observed)
{
    char id[49];
    DWORD granted = 0;
    HMODULE image;
    LONG status = 0;

    if (!grant->metadata || !grant->mapping || grant->metadata == grant->mapping ||
        !safe_path(path) || wcslen(path) >= PATH_CAP || bytes < G2_MAP_SIZE ||
        bytes > SOURCE_CAP || strlen(expected_id) != 48 || !valid_digest(expected_sha))
        return fail("ROOT_SOURCE_GRANT_SCOPE", 0);
    if (!root_query_handle(grant->metadata, G2_SOURCE_OBSERVER_ACCESS, &granted))
        return FALSE;
    hold(grant->metadata, "original_root_metadata_grant");
    if (!root_query_handle(grant->mapping, SECTION_MAP_READ, &granted))
        return FALSE;
    hold(grant->mapping, "same_root_read_only_section");
    if (!file_identity(grant->metadata, path, &observed->identity, FALSE))
        return FALSE;
    identity_text(observed->identity.id, id);
    if (strcmp(id, expected_id) || observed->identity.bytes < 0 ||
        (uint64_t)observed->identity.bytes != bytes || observed->identity.links != 1)
        return fail("ROOT_SOURCE_GRANT_IDENTITY", 0);
    image = (HMODULE)(ULONG_PTR)CALL(G2_OP_MODULE_HOLD, 0, 0, GetModuleHandleW(NULL));
    if (!image || !g2_map_same_backing(image, grant->mapping, &status) || status != 0)
        return fail("ROOT_SOURCE_GRANT_BACKING", (DWORD)status);
    /* Retain the verified mapping through the additional provider bind. */
    wcscpy_s(observed->path, PATH_CAP, path);
    strcpy_s(observed->sha, sizeof(observed->sha), expected_sha);
    observed->handle = grant->metadata;
    return TRUE;
}

#pragma warning(pop)
#endif
