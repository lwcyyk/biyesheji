#define wmain embedded_source_keeper_supervisor
#include "g2_native_supervisor_v29.c"
#undef wmain
#pragma warning(push)
#pragma warning(disable:4505)
#include "g2_formal_provider_root_v3.h"
#pragma warning(pop)

#ifndef G2_KEEPER_RELEASE
#define G2_KEEPER_RELEASE 0
#endif
#define G2_KEEPER_PROTECTED_IMAGE CODE_PATH L"\\g2_native_source_keeper_v1.exe"

typedef struct {
    Pin self, provider[G2_FORMAL_PROVIDER_COUNT];
    HANDLE grants[2 * G2_FORMAL_PROVIDER_COUNT];
    DWORD providers_bound;
    BOOL self_backing_verified, source_final_verified, no_job_checked;
    BOOL runtime_backing_verified, search_known, search_expected, search_reset;
    DWORD search_before_chars;
} G2SourceKeeper;
static G2SourceKeeper keeper;

static BOOL g2_keeper_component_token(void)
{
    HANDLE primary = NULL, ordinary = NULL;
    if (!CALL(O_TOKEN_OPEN, 0, 0, OpenProcessToken((HANDLE)(LONG_PTR)-1, TOKEN_QUERY | TOKEN_DUPLICATE, &primary))) return FALSE;
    hold(primary, "keeper_component_primary");
    if (!CALL(O_TOKEN_DUP, 0, 0, DuplicateTokenEx(primary, TOKEN_QUERY, NULL,
              SecurityImpersonation, TokenImpersonation, &ordinary))) return FALSE;
    C.ordinary = hold(ordinary, "keeper_component_ordinary");
    return C.ordinary != NULL;
}

static BOOL g2_keeper_self_source(BOOL protected_mode, const char *expected_sha)
{
    DWORD chars;
    HANDLE mapping;
    HMODULE image;
    LONG status = 0;
    Pin *pin = &keeper.self;
    chars = (DWORD)CALL(O_SELF_IMAGE, sizeof(C.self_path), 0, GetModuleFileNameW(NULL, C.self_path, PATH_CAP));
    if (!chars || chars >= PATH_CAP || !safe_path(C.self_path) ||
        (protected_mode && _wcsicmp(C.self_path, G2_KEEPER_PROTECTED_IMAGE)))
        return fail("KEEPER_SELF_PATH", C.last_error);
    wcscpy_s(pin->path, PATH_CAP, C.self_path);
    pin->handle = open_file(pin->path, GENERIC_READ | READ_CONTROL, FILE_SHARE_READ, OPEN_EXISTING, FALSE, FALSE, NULL);
    if (!pin->handle || !file_identity(pin->handle, pin->path, &pin->identity, FALSE) || pin->identity.links != 1 ||
        (protected_mode && !acl_read_only(pin->handle, TRUE, NULL)) ||
        !hash_handle(pin->handle, &pin->identity, pin->sha, NULL, 0) ||
        (protected_mode && (!valid_digest(expected_sha) || strcmp(pin->sha, expected_sha))))
        return fail("KEEPER_SELF_SOURCE", C.last_error);
    mapping = g2_source_map_grant(pin->handle);
    image = (HMODULE)(ULONG_PTR)CALL(G2_OP_MODULE_HOLD, 0, 0, GetModuleHandleW(NULL));
    if (!mapping || !image || !g2_map_same_backing(image, mapping, &status) || status != 0 || !close_held(mapping))
        return fail("KEEPER_SELF_BACKING", (DWORD)status);
    keeper.self_backing_verified = TRUE;
    return TRUE;
}

static BOOL g2_keeper_sources(void)
{
    size_t i;
    for (i = 0; i < G2_FORMAL_PROVIDER_COUNT; ++i) {
        DWORD metadata_access = 0, mapping_access = 0, flags = 0;
        Identity metadata;
        if (!g2_source_lease_acquire(&keeper.provider[i], g2_formal_providers[i].path,
              g2_formal_providers[i].id, g2_formal_providers[i].bytes, g2_formal_providers[i].sha256) ||
            !acl_read_only(keeper.provider[i].handle, FALSE, NULL)) return FALSE;
        keeper.grants[2 * i] = g2_source_observer_duplicate(keeper.provider[i].handle, TRUE);
        keeper.grants[2 * i + 1] = g2_source_map_grant(keeper.provider[i].handle);
        if (!keeper.grants[2 * i] || !keeper.grants[2 * i + 1] ||
            !g2_source_observer_identity(keeper.grants[2 * i], g2_formal_providers[i].path, &metadata, &metadata_access) ||
            !g2_source_identity_matches(&metadata, g2_formal_providers[i].id, g2_formal_providers[i].bytes)) return FALSE;
        if (!root_query_handle(keeper.grants[2 * i + 1], SECTION_MAP_READ, &mapping_access) ||
            !CALL(O_INHERIT, 0, 0, SetHandleInformation(keeper.grants[2 * i + 1], HANDLE_FLAG_INHERIT, HANDLE_FLAG_INHERIT)) ||
            !CALL(O_HANDLE_INFO, sizeof(flags), 0, GetHandleInformation(keeper.grants[2 * i + 1], &flags)) ||
            !(flags & HANDLE_FLAG_INHERIT)) return FALSE;
        ++keeper.providers_bound;
    }
    return keeper.providers_bound == G2_FORMAL_PROVIDER_COUNT;
}


#define G2_KEEPER_DLLDIR_SET ((Op)(O_LAST + 81))
#define G2_KEEPER_DLLDIR_GET ((Op)(O_LAST + 82))
static BOOL g2_keeper_runtime_backing(void)
{
    HANDLE mapping;
    HMODULE module;
    LONG status = 0;
    BOOL matched, closed;
    if (G2_FORMAL_PROVIDER_COUNT != 11 || keeper.providers_bound != G2_FORMAL_PROVIDER_COUNT ||
        _wcsicmp(g2_formal_providers[10].path, CODE_PATH L"\\G2_PY312_MINZIP_V1\\VCRUNTIME140.dll"))
        return fail("KEEPER_RUNTIME_REFERENCE", 0);
    mapping = g2_source_map_grant(keeper.provider[10].handle);
    module = (HMODULE)(ULONG_PTR)CALL(G2_OP_MODULE_HOLD, 0, 0, GetModuleHandleW(L"VCRUNTIME140.dll"));
    if (!mapping || !module) return fail("KEEPER_RUNTIME_MODULE", C.last_error);
    matched = g2_map_same_backing(module, mapping, &status) && status == 0;
    if (!matched) C.tail = TRUE;
    closed = close_held(mapping);
    if (!matched || !closed) return fail("KEEPER_RUNTIME_BACKING", (DWORD)status);
    keeper.runtime_backing_verified = TRUE;
    return TRUE;
}
static BOOL g2_keeper_reset_search(void)
{
    wchar_t buffer[PATH_CAP];
    DWORD chars;
    size_t before;
    before = C.trace_count;
    chars = (DWORD)CALL(G2_KEEPER_DLLDIR_GET, sizeof(buffer), 0, GetDllDirectoryW(PATH_CAP, buffer));
    if (C.issue[0] && !C.tail) return FALSE;
    if (C.trace_count != before + 1 || C.trace[before].stage != 2 || chars >= PATH_CAP ||
        (!chars && C.last_error != ERROR_SUCCESS)) return fail("KEEPER_DLLDIR_QUERY_UNKNOWN", C.last_error);
    keeper.search_known = TRUE; keeper.search_before_chars = chars;
    keeper.search_expected = !chars || !_wcsicmp(buffer, CODE_PATH L"\\G2_PY312_MINZIP_V1");
    if (!keeper.search_expected) return fail("KEEPER_DLLDIR_UNEXPECTED", 0);
    if (!CALL(G2_KEEPER_DLLDIR_SET, 0, 0, SetDllDirectoryW(NULL))) return fail("KEEPER_DLLDIR_RESET", C.last_error);
    before = C.trace_count;
    chars = (DWORD)CALL(G2_KEEPER_DLLDIR_GET, sizeof(buffer), 0, GetDllDirectoryW(PATH_CAP, buffer));
    if (C.trace_count != before + 1 || C.trace[before].stage != 2 || chars || C.last_error != ERROR_SUCCESS)
        return fail("KEEPER_DLLDIR_RESET_UNKNOWN", C.last_error);
    keeper.search_reset = TRUE;
    return TRUE;
}

int wmain(int argc, wchar_t **argv)
{
    BOOL component = FALSE, ready = FALSE, finals = TRUE, released, no_job = FALSE;
    size_t i;
    char expected[65] = {0};
    if (argc < 2) return 2;
#if !G2_KEEPER_RELEASE
    component = argc == 2 && !wcscmp(argv[1], L"--source-keeper-component");
#endif
    if (!component) {
        if (argc != 3 || wcscmp(argv[1], L"--keeper-preflight") || wcslen(argv[2]) != 64) return 2;
        for (i = 0; i < 64; ++i) { if (argv[2][i] > 127) return 2; expected[i] = (char)argv[2][i]; }
    }
    if (!g2_chain_open_meter(SOURCE_CAP, 80)) return 2;
    C.tail_read_cap = SOURCE_CAP; C.tail_cap = 240; C.native_tail_cap = 2400;
    if (component) {
        if (!g2_keeper_component_token()) goto finish;
    } else {
        DWORD chars = (DWORD)CALL(O_SELF_IMAGE, sizeof(C.self_path), 0, GetModuleFileNameW(NULL, C.self_path, PATH_CAP));
        BOOL member = TRUE;
        if (!chars || chars >= PATH_CAP || !prepare_authority() ||
            !CALL(O_JOB_MEMBER, sizeof(member), 0, IsProcessInJob((HANDLE)(LONG_PTR)-1, NULL, &member)) || member)
            goto finish;
        no_job = TRUE; keeper.no_job_checked = TRUE;
    }
    if (g2_keeper_self_source(!component, expected) && g2_keeper_sources()) {
        BOOL runtime_ok = g2_keeper_runtime_backing();
        BOOL reset_ok;
        if (!runtime_ok) C.tail = TRUE;
        reset_ok = g2_keeper_reset_search();
        ready = runtime_ok && reset_ok;
    }
finish:
    C.tail = TRUE;
    if (!keeper.search_reset && !g2_keeper_reset_search()) C.uncertain = TRUE;
    if (keeper.self.handle && !same_file_end(keeper.self.handle, &keeper.self.identity)) finals = FALSE;
    for (i = 0; i < keeper.providers_bound; ++i)
        if (!same_file_end(keeper.provider[i].handle, &keeper.provider[i].identity)) finals = FALSE;
    keeper.source_final_verified = ready && finals;
    released = release_all();
    printf("{\"state\":\"%s\",\"issue\":\"%s\",\"component\":%s,\"self_sha256\":\"%s\","
           "\"self_backing\":%s,\"provider_count\":%lu,\"finals\":%s,\"no_job\":%s,"
           "\"runtime_backing\":%s,\"search_known\":%s,\"search_expected\":%s,\"search_reset\":%s,\"search_before_chars\":%lu,"
           "\"source_requests\":%llu,\"metadata_requests\":%llu,\"work_calls\":%llu,\"tail_calls\":%llu,"
           "\"peak_handles\":%zu,\"known_handles\":%zu,\"formal_issuer_qualified\":false,"
           "\"entry_starts\":0,\"formal_starts\":0}\n",
           component && ready && finals && released ? "PASS_COMPONENT" : "INCOMPLETE", C.issue,
           component?"true":"false", keeper.self.sha, keeper.self_backing_verified?"true":"false",
           keeper.providers_bound, keeper.source_final_verified?"true":"false", no_job?"true":"false",
           keeper.runtime_backing_verified?"true":"false", keeper.search_known?"true":"false",
           keeper.search_expected?"true":"false", keeper.search_reset?"true":"false", keeper.search_before_chars,
           (unsigned long long)C.source_read_requests, (unsigned long long)(C.read_requests-C.source_read_requests),
           (unsigned long long)C.work_calls, (unsigned long long)C.tail_calls, C.peak, C.live);
    return component && ready && finals && released ? 0 : 2;
}
