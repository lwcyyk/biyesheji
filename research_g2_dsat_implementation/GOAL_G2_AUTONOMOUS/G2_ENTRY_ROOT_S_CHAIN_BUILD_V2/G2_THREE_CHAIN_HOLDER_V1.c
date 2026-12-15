#define wmain embedded_supervisor_main
#include "g2_native_supervisor_v22.c"
#undef wmain
#pragma warning(push)
#pragma warning(disable:4505)
#include "g2_native_role_source_chain_v4.h"
#pragma warning(pop)

static const wchar_t *const role_paths[] = { G2_CHAIN_ENTRY, G2_CHAIN_ROOT, G2_CHAIN_S };
static Pin providers[G2_PROVIDER_COUNT], images[_countof(role_paths)];
static HANDLE provider_grants[2 * G2_PROVIDER_COUNT];
static HANDLE image_grants[_countof(role_paths)][2];

static G2ChainTerminal entries[5], roots[5], supervisors[5];
static BOOL root_eof[5], entry_eof[5];

static BOOL hold_provider_sources(void)
{
    size_t i;
    for (i = 0; i < G2_PROVIDER_COUNT; ++i) {
        const wchar_t *path = g2_system_providers[i].path;
        if (!g2_source_lease_acquire(&providers[i], path, g2_system_providers[i].id,
                                     g2_system_providers[i].bytes, g2_system_providers[i].sha256))
            return FALSE;
        provider_grants[2 * i] = g2_source_observer_duplicate(providers[i].handle, TRUE);
        provider_grants[2 * i + 1] = g2_source_map_grant(providers[i].handle);
        if (!provider_grants[2 * i] || !provider_grants[2 * i + 1])
            return FALSE;
    }
    return TRUE;
}

static BOOL hold_inspection_image(size_t role, const wchar_t *expected)
{
    size_t i;
    char sha[65];
    const wchar_t *path = role_paths[role];
    Pin *image = &images[role];
    if (wcslen(expected) != 64)
        return fail("INSPECTION_IMAGE_DIGEST_LENGTH", 0);
    for (i = 0; i < 64; ++i) {
        if (expected[i] > 127)
            return fail("INSPECTION_IMAGE_DIGEST_ASCII", 0);
        sha[i] = (char)expected[i];
    }
    sha[64] = 0;
    if (!valid_digest(sha))
        return fail("INSPECTION_IMAGE_DIGEST_VALUE", 0);
    image->handle = open_file(path, GENERIC_READ | READ_CONTROL, FILE_SHARE_READ,
                              OPEN_EXISTING, FALSE, FALSE, NULL);
    if (!image->handle || !file_identity(image->handle, path, &image->identity, FALSE))
        return FALSE;
    if (image->identity.bytes < 4096 || image->identity.bytes > 1048576 ||
        !hash_handle(image->handle, &image->identity, image->sha, NULL, 0) ||
        strcmp(sha, image->sha) != 0)
        return fail("INSPECTION_IMAGE_BINDING", 0);
    image_grants[role][0] = g2_source_observer_duplicate(image->handle, TRUE);
    image_grants[role][1] = g2_source_map_grant(image->handle);
    return image_grants[role][0] && image_grants[role][1];
}



static BOOL receive_record(HANDLE reader, G2ChainTerminal *out, BOOL expect, BOOL *eof)
{
    DWORD bytes = 0;
    BYTE extra = 0;
    if (expect && (!CALL_IO(G2_CHAIN_RESULT_READ_OP, sizeof(*out), 0,
                   ReadFile(reader, out, sizeof(*out), &bytes, NULL), bytes) || bytes != sizeof(*out)))
        return fail("THREE_CHAIN_RECEIPT", C.last_error);
    if (CALL_IO(G2_CHAIN_RESULT_READ_OP, 1, 0, ReadFile(reader, &extra, 1, &bytes, NULL), bytes) ||
        C.last_error != ERROR_BROKEN_PIPE || bytes) return fail("THREE_CHAIN_EOF", C.last_error);
    *eof = TRUE;
    return close_held(reader);
}

static BOOL run_three(size_t variant)
{
    HANDLE grants[G2_CHAIN_SOURCE_COUNT + 6], readers[2] = {0}, writers[2] = {0}, wrong = NULL;
    SECURITY_ATTRIBUTES security = {sizeof(security), NULL, TRUE};
    size_t i;
    memcpy(grants, provider_grants, sizeof(provider_grants));
    memcpy(grants + _countof(provider_grants), image_grants, sizeof(image_grants));
    if (variant >= 1 && variant <= 3) {
        wrong = g2_chain_duplicate(provider_grants[1], SECTION_MAP_READ);
        if (!wrong) return FALSE;
        grants[G2_CHAIN_SOURCE_COUNT - 1 + 2 * (variant - 1)] = wrong;
    }
    for (i = 0; i < 2; ++i) {
        if (!CALL(O_PIPE, 0, 0, CreatePipe(&readers[i], &writers[i], &security, 4096))) return FALSE;
        hold(readers[i], "three_chain_receipt_read");
        hold(writers[i], "three_chain_receipt_write");
        if (!CALL(O_INHERIT, 0, 0, SetHandleInformation(readers[i], HANDLE_FLAG_INHERIT, 0))) return FALSE;
        grants[G2_CHAIN_SOURCE_COUNT + 4 + i] = writers[i];
    }
    if (!g2_chain_spawn(G2_CHAIN_ENTRY, G2_CHAIN_ENTRY_MODE, grants, _countof(grants),
                        FALSE, variant == 4, &entries[variant])) return FALSE;
    for (i = 0; i < 2; ++i) if (!close_held(writers[i])) return FALSE;
    if (wrong && !close_held(wrong)) return FALSE;
    if (!receive_record(readers[0], &supervisors[variant], variant == 0 || variant == 3, &root_eof[variant]) ||
        !receive_record(readers[1], &roots[variant], variant == 0 || variant == 2 || variant == 3, &entry_eof[variant])) return FALSE;
    return TRUE;
}

static BOOL exercise_three(const wchar_t *entry_sha, const wchar_t *root_sha, const wchar_t *supervisor_sha)
{
    size_t i;
    if (!hold_provider_sources() || !hold_inspection_image(0, entry_sha) ||
        !hold_inspection_image(1, root_sha) || !hold_inspection_image(2, supervisor_sha) ||
        !run_three(0) || !run_three(1) || !run_three(2) || !run_three(3) || !run_three(4)) return FALSE;
    if ((entries[0].outcome & 0xff000000UL) != G2_ENTRY_RESULT_TAG ||
        !(entries[0].outcome & G2_ROLE_SELF_BIT) || entries[1].outcome != 3 ||
        (roots[0].outcome & 0xff000000UL) != G2_CHAIN_RESULT_TAG ||
        (supervisors[0].outcome & ~G2_CHAIN_RESULT_BITS) != G2_ROLE_SOURCE_TAG ||
        !(supervisors[0].outcome & G2_ROLE_SELF_BIT) ||
        entries[2].outcome != 2 || roots[2].outcome != 3 ||
        entries[3].outcome != 2 || roots[3].outcome != G2_CHAIN_DESCENDANT_DENIED || supervisors[3].outcome != 3 ||
        entries[4].outcome != G2_CHAIN_PARENT_DENIED ||
        !(root_eof[0] && entry_eof[0] && root_eof[1] && entry_eof[1] &&
          root_eof[2] && entry_eof[2] && root_eof[3] && entry_eof[3] && root_eof[4] && entry_eof[4]))
        return fail("THREE_CHAIN_CASE_OUTCOMES", 0);
    if (!roots[0].pid || !supervisors[0].pid ||
        roots[0].created < entries[0].created || roots[0].exited > entries[0].exited ||
        supervisors[0].created < roots[0].created || supervisors[0].exited > roots[0].exited ||
        roots[0].exited < roots[0].created || supervisors[0].exited < supervisors[0].created)
        return fail("THREE_CHAIN_NESTED_TERMINAL", 0);
    for (i = 2; i <= 3; ++i)
        if (!roots[i].pid || roots[i].created < entries[i].created || roots[i].exited > entries[i].exited ||
            roots[i].exited < roots[i].created ||
            (i == 3 && (!supervisors[i].pid || supervisors[i].created < roots[i].created ||
                        supervisors[i].exited > roots[i].exited || supervisors[i].exited < supervisors[i].created)))
            return fail("THREE_CHAIN_NEGATIVE_TERMINAL", 0);
    C.tail = TRUE;
    for (i = 0; i < G2_PROVIDER_COUNT; ++i) if (!same_file_end(providers[i].handle, &providers[i].identity)) return FALSE;
    for (i = 0; i < _countof(images); ++i) if (!same_file_end(images[i].handle, &images[i].identity)) return FALSE;
    return TRUE;
}
static void print_one(const G2ChainTerminal *t)
{
    appendf("{\"pid\":%lu,\"created\":\"%llu\",\"exited\":\"%llu\",\"exit\":%lu}", t->pid,
        (unsigned long long)t->created, (unsigned long long)t->exited, t->outcome);
}
int wmain(int argc, wchar_t **argv)
{
    size_t i, reads = 0;
    BOOL ok, closed;
    if (argc != 4 || !g2_chain_open_meter(SOURCE_CAP, 64)) return 2;
    ok = exercise_three(argv[1], argv[2], argv[3]);
    closed = release_all();
    for (i = 0; i < C.trace_count; ++i) if (C.trace[i].op == O_READ) reads++;
    appendf("{\"passed\":%s,\"issue\":", ok && closed ? "true" : "false");
    string_json(C.issue);
    appendf(",\"issue_error\":%lu,\"body_requests\":%llu,\"read_calls\":%zu,\"work_calls\":%llu,"
            "\"tail_calls\":%llu,\"peak_handles\":%zu,\"live_handles\":%zu,\"formal_starts\":0,\"cases\":[",
            C.issue_error, (unsigned long long)C.source_read_requests, reads, (unsigned long long)C.work_calls,
            (unsigned long long)C.tail_calls, C.peak, C.live);
    for (i = 0; i < 5; ++i) {
        appendf("%s{\"entry\":", i ? "," : ""); print_one(&entries[i]);
        appendf(",\"root\":"); print_one(&roots[i]); appendf(",\"S\":"); print_one(&supervisors[i]);
        appendf(",\"root_receipt_eof\":%s,\"entry_receipt_eof\":%s}",root_eof[i]?"true":"false",entry_eof[i]?"true":"false");
    }
    appendf("]}\n"); fputs(C.report, stdout);
    return ok && closed && !C.report_overflow ? 0 : 2;
}
