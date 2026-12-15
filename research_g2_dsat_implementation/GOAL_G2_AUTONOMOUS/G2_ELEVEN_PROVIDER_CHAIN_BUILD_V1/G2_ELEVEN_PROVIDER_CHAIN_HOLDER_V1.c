#define wmain embedded_supervisor_main
#include "g2_native_supervisor_v22.c"
#undef wmain
#include "g2_formal_provider_types_v1.h"
static G2FormalProviders g2_root_providers;
static BOOL g2_formal_provider_forward(G2FormalProviders *, HANDLE *);
#pragma warning(push)
#pragma warning(disable:4505)
#include "g2_native_role_source_chain_v5.h"
#include "g2_formal_provider_root_v3.h"
#pragma warning(pop)

static const wchar_t *const role_paths[] = { G2_CHAIN_ROOT, G2_CHAIN_S };
static Pin providers[G2_PROVIDER_COUNT], images[_countof(role_paths)];
static HANDLE provider_grants[2 * G2_PROVIDER_COUNT];
static HANDLE image_grants[_countof(role_paths)][2];

static G2ChainTerminal roots[3], supervisors[3];
static BOOL pipe_eof[3];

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


static BOOL run_chain(size_t variant)
{
    HANDLE grants[G2_CHAIN_SOURCE_COUNT + 3], reader = NULL, writer = NULL, wrong = NULL;
    SECURITY_ATTRIBUTES security = {sizeof(security), NULL, TRUE};
    DWORD bytes = 0;
    BYTE extra = 0;

    memcpy(grants, provider_grants, sizeof(provider_grants));
    memcpy(grants + _countof(provider_grants), image_grants, sizeof(image_grants));
    if (variant == 1) {
        wrong = g2_chain_duplicate(image_grants[0][1], SECTION_MAP_READ);
        if (!wrong)
            return FALSE;
        grants[G2_CHAIN_SOURCE_COUNT + 1] = wrong;
    }
    if (!CALL(O_PIPE, 0, 0, CreatePipe(&reader, &writer, &security, 4096)))
        return fail("CHAIN_RECEIPT_PIPE", C.last_error);
    hold(reader, "chain_receipt_read");
    hold(writer, "chain_receipt_write");
    if (!CALL(O_INHERIT, 0, 0, SetHandleInformation(reader, HANDLE_FLAG_INHERIT, 0)))
        return fail("CHAIN_RECEIPT_READ_NOT_INHERITABLE", C.last_error);
    grants[_countof(grants) - 1] = writer;
    if (!g2_chain_spawn(G2_CHAIN_ROOT, G2_CHAIN_ROOT_MODE, grants, _countof(grants),
                        FALSE, variant == 2, &roots[variant]) || !close_held(writer) ||
        (wrong && !close_held(wrong)))
        return FALSE;
    if (variant != 2) {
        if (!CALL_IO(G2_CHAIN_RESULT_READ_OP, sizeof(supervisors[variant]), 0,
                     ReadFile(reader, &supervisors[variant], sizeof(supervisors[variant]),
                              &bytes, NULL), bytes) || bytes != sizeof(supervisors[variant]))
            return fail("CHAIN_RECEIPT_READ", C.last_error);
    }
    if (CALL_IO(G2_CHAIN_RESULT_READ_OP, 1, 0, ReadFile(reader, &extra, 1, &bytes, NULL), bytes) ||
        C.last_error != ERROR_BROKEN_PIPE || bytes)
        return fail("CHAIN_RECEIPT_EOF", C.last_error);
    pipe_eof[variant] = TRUE;
    return close_held(reader);
}

static BOOL exercise(const wchar_t *root_sha, const wchar_t *supervisor_sha)
{
    size_t i;
    if (!hold_provider_sources() || !hold_inspection_image(0, root_sha) ||
        !hold_inspection_image(1, supervisor_sha))
        return FALSE;
    for (i = 0; i < _countof(roots); ++i)
        if (!run_chain(i))
            return FALSE;
    if ((roots[0].outcome & ~(G2_CHAIN_RESULT_BITS | (G2_CHAIN_RESULT_BITS << G2_ROLE_SOURCE_SLOTS))) != G2_CHAIN_RESULT_TAG ||
        (((roots[0].outcome >> G2_ROLE_SOURCE_SLOTS) & G2_CHAIN_RESULT_BITS) & (G2_ROLE_SELF_BIT | 0xffUL)) != (G2_ROLE_SELF_BIT | 0xffUL) ||
        ((supervisors[0].outcome & G2_CHAIN_RESULT_BITS) & (G2_ROLE_SELF_BIT | 0x1ffUL)) != (G2_ROLE_SELF_BIT | 0x1ffUL) ||
        (supervisors[0].outcome & ~G2_CHAIN_RESULT_BITS) != G2_ROLE_SOURCE_TAG ||
        (roots[0].outcome & G2_CHAIN_RESULT_BITS) != (supervisors[0].outcome & G2_CHAIN_RESULT_BITS) ||
        roots[1].outcome != G2_CHAIN_DESCENDANT_DENIED || supervisors[1].outcome != 3 ||
        roots[2].outcome != G2_CHAIN_PARENT_DENIED)
        return fail("CHAIN_CASE_OUTCOMES", 0);
    for (i = 0; i < 2; ++i)
        if (!supervisors[i].pid || supervisors[i].created < roots[i].created ||
            supervisors[i].exited < supervisors[i].created || supervisors[i].exited > roots[i].exited)
            return fail("CHAIN_DESCENDANT_TERMINAL_INTERVAL", 0);
    C.tail = TRUE;
    for (i = 0; i < G2_PROVIDER_COUNT; ++i)
        if (!same_file_end(providers[i].handle, &providers[i].identity))
            return FALSE;
    for (i = 0; i < _countof(images); ++i)
        if (!same_file_end(images[i].handle, &images[i].identity))
            return FALSE;
    return TRUE;
}

static void print_terminal(const G2ChainTerminal *terminal)
{
    appendf("{\"pid\":%lu,\"created\":\"%llu\",\"exited\":\"%llu\",\"exit\":%lu}",
            terminal->pid, (unsigned long long)terminal->created,
            (unsigned long long)terminal->exited, terminal->outcome);
}

int wmain(int argc, wchar_t **argv)
{
    size_t i, reads = 0;
    BOOL ok, closed;
    if (argc != 3 || !g2_chain_open_meter(SOURCE_CAP, 48))
        return 2;
    ok = exercise(argv[1], argv[2]);
    closed = release_all();
    for (i = 0; i < C.trace_count; ++i)
        if (C.trace[i].op == O_READ)
            reads++;
    appendf("{\"passed\":%s,\"issue\":", ok && closed ? "true" : "false");
    string_json(C.issue);
    appendf(",\"issue_error\":%lu,\"body_requests\":%llu,\"read_calls\":%zu,"
            "\"work_calls\":%llu,\"tail_calls\":%llu,\"peak_handles\":%zu,\"live_handles\":%zu,"
            "\"formal_starts\":0,\"cases\":[",
            C.issue_error, (unsigned long long)C.source_read_requests, reads,
            (unsigned long long)C.work_calls, (unsigned long long)C.tail_calls, C.peak, C.live);
    for (i = 0; i < _countof(roots); ++i) {
        appendf("%s{\"root\":", i ? "," : "");
        print_terminal(&roots[i]);
        appendf(",\"S\":");
        print_terminal(&supervisors[i]);
        appendf(",\"receipt_eof\":%s}", pipe_eof[i] ? "true" : "false");
    }
    appendf("]}\n");
    fputs(C.report, stdout);
    return ok && closed && !C.report_overflow ? 0 : 2;
}
