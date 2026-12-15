#ifndef G2_EXTERNAL_RAW_SNAPSHOT_V1_H
#define G2_EXTERNAL_RAW_SNAPSHOT_V1_H

/* Body and EOF are reserved for the external keeper's terminal receipt.
   The caller must supply the authenticated attempt and original lane identity. */
#pragma warning(push)
#pragma warning(disable:4505)
#include "g2_source_lease_v1.h"
#pragma warning(pop)

typedef struct {
    Identity file;
    DWORD cap;
    BOOL writer_terminal;
    wchar_t path[PATH_CAP];
    char attempt[65];
} G2ExternalRawSnapshot;

static BOOL g2_raw_snapshot_matches(const G2ExternalRawSnapshot *snapshot,
                                    const Sink *sealed, const char *attempt)
{
    if (!snapshot->writer_terminal || !valid_digest(attempt) ||
        strcmp(snapshot->attempt, attempt) != 0 ||
        _wcsicmp(snapshot->path, sealed->path) != 0 ||
        sealed->cap != snapshot->cap || !sealed->finalized || !sealed->eof ||
        sealed->locked || sealed->guard || sealed->writer || !valid_digest(sealed->sha))
        return FALSE;
    return snapshot->file.bytes == sealed->final_id.bytes &&
           snapshot->file.links == sealed->final_id.links &&
           snapshot->file.attributes == sealed->final_id.attributes &&
           memcmp(snapshot->file.id, sealed->final_id.id, sizeof(snapshot->file.id)) == 0;
}

static BOOL g2_observe_locked_raw(HANDLE metadata, const wchar_t *path, const Identity *created,
                                  DWORD cap, BOOL writer_terminal, const char *attempt,
                                  G2ExternalRawSnapshot *snapshot)
{
    Identity file = {0};
    DWORD granted = 0;

    if (snapshot->writer_terminal || !writer_terminal || !valid_digest(attempt) ||
        !safe_path(path) || wcslen(path) >= PATH_CAP || cap > PAYLOAD_CAP)
        return fail("EXTERNAL_RAW_SNAPSHOT_SCOPE", 0);
    if (!g2_source_observer_identity(metadata, path, &file, &granted))
        return FALSE;
    if (created->bytes != 0 || created->links != 1 || file.links != 1 ||
        file.bytes < 0 || (uint64_t)file.bytes > cap ||
        memcmp(created->id, file.id, sizeof(file.id)) != 0)
        return fail("EXTERNAL_RAW_SNAPSHOT_ORIGINAL_OBJECT", 0);
    snapshot->file = file;
    snapshot->cap = cap;
    wcscpy_s(snapshot->path, PATH_CAP, path);
    strcpy_s(snapshot->attempt, sizeof(snapshot->attempt), attempt);
    snapshot->writer_terminal = TRUE;
    return TRUE;
}

#endif
