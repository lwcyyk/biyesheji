#include "entry_candidate_embedded.c"

static BOOL pin_local_source(Pin *pin, const wchar_t *path)
{
    if (wcscpy_s(pin->path, PATH_CAP, path)) return FALSE;
    pin->handle = open_file(path, GENERIC_READ | READ_CONTROL, FILE_SHARE_READ,
        OPEN_EXISTING, FALSE, FALSE, NULL);
    return pin->handle && file_identity(pin->handle, path, &pin->identity, FALSE) &&
        hash_handle(pin->handle, &pin->identity, pin->sha, NULL, 0);
}

static void reset_expected_issue(void)
{
    C.issue[0] = 0;
    C.issue_error = 0;
}

int wmain(void)
{
    Pin self = {0}, root = {0}, wrong_self;
    G2RootSourceGrant parent = {0}, child = {0}, wrong_parent;
    EntryFile expected = {0};
    HANDLE wrong_mapping = NULL;
    wchar_t image[PATH_CAP];
    uint64_t reads_before = 0, before = 0, normal_calls = 0, wrong_id_calls = 0, wrong_map_calls = 0;
    BOOL same = FALSE, wrong_id = FALSE, wrong_backing = FALSE, authority = FALSE, flags_ok = TRUE, closed;
    unsigned flag_queries = 0;
    const char *stage = "SOURCE_PINS";
    if (!g2_chain_open_meter(1048576, 32)) return 2;
    C.tail_read_cap = 1048576;
    if (!GetModuleFileNameW(NULL, image, PATH_CAP) ||
        !pin_local_source(&self, image) ||
        !pin_local_source(&root,
            RESEARCH_PATH L"\\G2_V563_ROOT_PENDING_AND_PROVIDER_INTEGRATION_V1\\ROOT\\root.exe") ||
        !g2_issue_root_source_grant(&self, &parent) || !g2_issue_root_source_grant(&root, &child))
        goto finish;
    wrong_mapping = g2_source_map_grant(root.handle);
    if (!wrong_mapping) goto finish;
    wcscpy_s(expected.path, PATH_CAP, root.path);
    identity_text(root.identity.id, expected.identity);
    strcpy_s(expected.sha, sizeof(expected.sha), root.sha);
    expected.bytes = (uint64_t)root.identity.bytes;
    stage = "ACTUAL_SELF_MAPPING_AND_ROOT_METADATA";
    reads_before = C.source_read_requests;
    before = C.work_calls;
    same = entry_check_parent_source_grants(&self, &expected, &parent, &child);
    normal_calls = C.work_calls - before;
    if (!same || C.source_read_requests != reads_before) goto finish;
    {
        HANDLE handles[] = {parent.metadata, parent.mapping, child.metadata, child.mapping};
        for (size_t i = 0; i < _countof(handles); ++i) {
            DWORD flags = 0;
            ++flag_queries;
            if (!GetHandleInformation(handles[i], &flags) || flags != HANDLE_FLAG_INHERIT)
                flags_ok = FALSE;
        }
    }
    if (!flags_ok) goto finish;
    stage = "WRONG_EXPECTED_FILE_ID";
    wrong_self = self;
    wrong_self.identity.id[0] ^= 1;
    before = C.work_calls;
    wrong_id = !entry_check_parent_source_grants(&wrong_self, &expected, &parent, &child) &&
        !strcmp(C.issue, "ENTRY_PARENT_GRANT_SOURCE_OBJECT");
    wrong_id_calls = C.work_calls - before;
    if (!wrong_id || C.uncertain || C.tail) goto finish;
    reset_expected_issue();
    stage = "WRONG_ACTUAL_MAPPING_BACKING";
    wrong_parent = parent;
    wrong_parent.mapping = wrong_mapping;
    before = C.work_calls;
    wrong_backing = !entry_check_parent_source_grants(&self, &expected, &wrong_parent, &child) &&
        !strcmp(C.issue, "ENTRY_PARENT_SOURCE_BACKING") && C.issue_error == 0xC00000D4UL;
    wrong_map_calls = C.work_calls - before;
    if (!wrong_backing || C.uncertain || C.tail) goto finish;
    reset_expected_issue();
    stage = "MISSING_INDEPENDENT_AUTHORITY";
    before = C.work_calls;
    authority = !entry_qualify_root_parent_handoff() &&
        !strcmp(C.issue, "ENTRY_PARENT_INDEPENDENT_AUTHORITY_PENDING") &&
        !entry_root_parent_binding_qualified && C.work_calls == before &&
        C.source_read_requests == reads_before;
    if (!authority) goto finish;
    reset_expected_issue();
finish:
    closed = release_all();
    printf("{\"state\":\"%s\",\"stage\":\"%s\",\"issue\":\"%s\",\"normal_calls\":%llu,"
        "\"wrong_id_calls\":%llu,\"wrong_mapping_calls\":%llu,\"check_body_requests\":%llu,"
        "\"actual_source_grants_match\":%s,\"wrong_expected_id_refused\":%s,"
        "\"wrong_actual_backing_refused\":%s,\"missing_independent_authority_refused\":%s,"
        "\"inheritance_preserved\":%s,\"direct_flag_queries\":%u,\"work_calls\":%llu,"
        "\"tail_calls\":%llu,\"known_handles_closed\":%s,\"formal_starts\":0}\n",
        same && wrong_id && wrong_backing && authority && flags_ok && closed ?
            "PASS_ACTUAL_PARENT_GRANTS_AND_PRESERVED_ISSUER_GATE" : "CONTROL_UNCONFIRMED",
        stage, C.issue, (unsigned long long)normal_calls, (unsigned long long)wrong_id_calls,
        (unsigned long long)wrong_map_calls,
        (unsigned long long)(reads_before ? C.source_read_requests - reads_before : 0),
        same ? "true" : "false", wrong_id ? "true" : "false", wrong_backing ? "true" : "false",
        authority ? "true" : "false", flags_ok ? "true" : "false", flag_queries,
        (unsigned long long)C.work_calls, (unsigned long long)C.tail_calls, closed ? "true" : "false");
    return same && wrong_id && wrong_backing && authority && flags_ok && closed &&
        fflush(stdout) == 0 ? 0 : 2;
}
