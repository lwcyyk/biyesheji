#ifndef G2_EXTERNAL_RAW_GRANTS_V1_H
#define G2_EXTERNAL_RAW_GRANTS_V1_H

#pragma warning(push)
#pragma warning(disable:4505)
#include "g2_external_raw_snapshot_v1.h"

#define G2_RAW_LAYOUT "EXTERNAL_KEEPER_APPEND_CUSTODY_V1"
#define G2_RAW_GRANT_FLAG L"--external-raw"
#define G2_APPEND_ONLY_MASK (FILE_APPEND_DATA | FILE_READ_ATTRIBUTES | READ_CONTROL | SYNCHRONIZE)

static void appendf(const char *format, ...);

typedef struct {
    HANDLE writer;
    HANDLE metadata;
    char identity[49];
} G2RawGrant;

static BOOL g2_parse_raw_grants(int argc, wchar_t **argv, int first,
                                G2RawGrant *rows, size_t count)
{
    size_t index, part, prior;
    uint64_t writer, metadata;

    if (!count || count > 4 || argc != first + 1 + (int)(3 * count) ||
        wcscmp(argv[first], G2_RAW_GRANT_FLAG))
        return fail("EXTERNAL_RAW_GRANT_ARGUMENTS", 0);
    for (index = 0; index < count; ++index) {
        int base = first + 1 + (int)(3 * index);
        if (!root_decimal(argv[base], &writer) ||
            !root_decimal(argv[base + 1], &metadata) || writer == metadata ||
            wcslen(argv[base + 2]) != 48)
            return fail("EXTERNAL_RAW_GRANT_VALUE", 0);
        for (prior = 0; prior < index; ++prior)
            if ((UINT_PTR)rows[prior].writer == writer ||
                (UINT_PTR)rows[prior].metadata == writer ||
                (UINT_PTR)rows[prior].writer == metadata ||
                (UINT_PTR)rows[prior].metadata == metadata)
                return fail("EXTERNAL_RAW_GRANT_ALIAS", 0);
        for (part = 0; part < 48; ++part) {
            wchar_t c = argv[base + 2][part];
            if ((c < L'0' || c > L'9') && (c < L'a' || c > L'f'))
                return fail("EXTERNAL_RAW_GRANT_FILE_ID", 0);
            rows[index].identity[part] = (char)c;
        }
        rows[index].identity[48] = 0;
        rows[index].writer = (HANDLE)(UINT_PTR)writer;
        rows[index].metadata = (HANDLE)(UINT_PTR)metadata;
    }
    return TRUE;
}

static BOOL g2_attach_raw_grant(const G2RawGrant *row, Sink *sink,
                                const wchar_t *path, DWORD cap)
{
    DWORD granted = 0;
    Identity writer = {0};
    char identity[49];

    if (!row->writer || !row->metadata || row->writer == row->metadata ||
        sink->writer || sink->guard || cap > PAYLOAD_CAP || !safe_path(path) ||
        wcslen(path) >= PATH_CAP)
        return fail("EXTERNAL_RAW_ATTACH_SCOPE", 0);
    if (!root_query_handle(row->writer, G2_APPEND_ONLY_MASK, &granted))
        return FALSE;
    hold(row->writer, "externally_capped_append_grant");
    if (!root_query_handle(row->metadata, G2_SOURCE_OBSERVER_ACCESS, &granted))
        return FALSE;
    hold(row->metadata, "external_raw_metadata_grant");
    if (!file_identity(row->writer, path, &writer, FALSE) ||
        !file_identity(row->metadata, path, &sink->initial, FALSE))
        return FALSE;
    identity_text(sink->initial.id, identity);
    if (strcmp(row->identity, identity) || sink->initial.bytes != 0 ||
        sink->initial.links != 1 || memcmp(&writer, &sink->initial, sizeof(writer)))
        return fail("EXTERNAL_RAW_GRANT_PHYSICAL_OBJECT", 0);
    sink->writer = row->writer;
    sink->cap = cap;
    wcscpy_s(sink->path, PATH_CAP, path);
    return TRUE;
}

static BOOL g2_set_raw_inheritable(HANDLE grant)
{
    return CALL(O_INHERIT, 0, 0, SetHandleInformation(grant, HANDLE_FLAG_INHERIT,
                                                     HANDLE_FLAG_INHERIT)) != 0;
}

static BOOL g2_adopt_raw_lane(const G2RawGrant *row, Sink *sink, const wchar_t *dir,
                              const wchar_t *leaf, DWORD cap, BOOL charge_here)
{
    wchar_t path[PATH_CAP];
    if (!join(path, dir, leaf) || !g2_attach_raw_grant(row, sink, path, cap) ||
        !acl_read_only(row->metadata, TRUE, &sink->ordinary_mask) ||
        !g2_set_raw_inheritable(row->writer))
        return FALSE;
    if (charge_here) {
        if (C.raw_reservation + cap + C.write_requests > C.write_cap)
            return fail("EXTERNAL_RAW_PAYLOAD_RESERVATION", 0);
        C.raw_reservation += cap;
    }
    return TRUE;
}

static BOOL g2_take_raw_snapshot(const G2RawGrant *row, Sink *sink, BOOL writers_terminal,
                                 G2ExternalRawSnapshot *snapshot)
{
    if (snapshot->writer_terminal)
        return TRUE;
    if (!g2_observe_locked_raw(row->metadata, sink->path, &sink->initial, sink->cap,
                               writers_terminal, C.manifest_sha, snapshot))
        return FALSE;
    sink->final_id = snapshot->file;
    return TRUE;
}

static void g2_raw_snapshot_json(const G2ExternalRawSnapshot *entry)
{
    appendf(",\"external_terminal_snapshot\":");
    if (!entry->writer_terminal) {
        appendf("null");
        return;
    }
    appendf("{\"attempt_sha256\":\"%s\",\"writer_terminal\":true,"
            "\"observed_links\":%lu,\"observed_attributes\":%lu,"
            "\"final_EOF_authority\":\"OUTER_KEEPER_AFTER_WHOLE_JOB_TERMINAL\"}",
            entry->attempt, entry->file.links, entry->file.attributes);
}

#pragma warning(pop)
#endif
