/* Component-local token, descriptor, and access checks. */
#define TEST_RAW_DESCRIPTOR L"O:" OWNER_SID L"D:P(A;;RC;;;OW)(A;;FA;;;SY)(A;;FA;;;" OWNER_SID L")(A;;GRGX;;;RC)"
#define TEST_PATH_PROBE ((Op)(O_LAST + 34))

static DWORD token_integrity, restriction_bytes, launch_access_mask;
static BYTE restriction_value[4];
static DWORD validated_tokens;
static DWORD writer_ready_errors[ROLE_COUNT];

static BOOL check_writer_token(HANDLE token, DWORD *rid)
{
    BYTE buffer[512];
    TOKEN_GROUPS *groups = (TOKEN_GROUPS *)buffer;
    wchar_t text[64];
    DWORD used = 0;

    if (!token_identity(token, FALSE, rid) || *rid != SECURITY_MANDATORY_MEDIUM_RID)
        return fail("TEST_RESTRICTED_TOKEN_IDENTITY", 0);
    ZeroMemory(restriction_value, sizeof(restriction_value));
    if (!token_info(token, TokenHasRestrictions, restriction_value, sizeof(restriction_value),
                    &restriction_bytes) ||
        (restriction_bytes != 1 && restriction_bytes != 4) ||
        restriction_value[0] != 1 || restriction_value[1] || restriction_value[2] ||
        restriction_value[3])
        return fail("TEST_RESTRICTED_TOKEN_FLAG", 0);
    return token_info(token, TokenRestrictedSids, buffer, sizeof(buffer), &used) &&
           used >= offsetof(TOKEN_GROUPS, Groups) + sizeof(SID_AND_ATTRIBUTES) &&
           groups->GroupCount == 1 &&
           sid_text_bounded(groups->Groups[0].Sid, buffer, used, text, _countof(text)) &&
           wcscmp(text, L"S-1-5-12") == 0;
}

static BOOL prepare_restricted_writer(void)
{
    HANDLE parent = NULL, token = NULL;
    PSID sid = NULL;
    SID_AND_ATTRIBUTES restricted = {0};
    SECURITY_ATTRIBUTES security = {sizeof(security), NULL, FALSE};
    BOOL ok = FALSE;
    BYTE token_object[56] = {0};
    ULONG used = 0;
    const DWORD needed = TOKEN_ASSIGN_PRIMARY | TOKEN_DUPLICATE | TOKEN_QUERY;

    if (!CALL(O_TOKEN_OPEN, 0, 0, OpenProcessToken((HANDLE)(LONG_PTR)-1,
                  needed, &parent)))
        return fail("TEST_CALLER_TOKEN_OPEN", C.last_error);
    hold(parent, "component_ordinary_caller_token");
    if (!token_identity(parent, FALSE, &token_integrity) ||
        token_integrity != SECURITY_MANDATORY_MEDIUM_RID ||
        !CALL(O_SDDL, 0, 0, ConvertStringSidToSidW(L"S-1-5-12", &sid)))
        goto end;
    restricted.Sid = sid;
    if (!CALL(O_TOKEN_RESTRICT, 0, 0, CreateRestrictedToken(parent,
                  DISABLE_MAX_PRIVILEGE, 0, NULL, 0, NULL, 1, &restricted, &token)))
        goto end;
    C.lua = hold(token, "component_full_SID_restricted_primary");
    if ((LONG)CALL(O_ROOT_OBJECT, sizeof(token_object), 0,
                   NtQueryObject(C.lua, 0, token_object, sizeof(token_object), &used)) != 0 ||
        used != sizeof(token_object))
        goto end;
    memcpy(&launch_access_mask, token_object + 4, sizeof(launch_access_mask));
    if (launch_access_mask != needed)
        goto end;
    if (!C.lua || !check_writer_token(C.lua, &token_integrity) ||
        !CALL(O_SDDL, 0, 0, ConvertStringSecurityDescriptorToSecurityDescriptorW(
                 TEST_RAW_DESCRIPTOR, SDDL_REVISION_1, &C.create_sd, NULL)))
        goto end;
    security.lpSecurityDescriptor = C.create_sd;
    ok = CALL(O_MKDIR, 0, 0, CreateDirectoryW(case_path, &security)) != 0;
end:
    if (!ok)
        fail("TEST_RESTRICTED_WRITER_PREPARE", C.last_error);
    if (!ok)
        C.tail = TRUE;
    return (!sid || free_local(sid)) && close_held(parent) && ok;
}

static BOOL verify_original_child_primary(HANDLE process)
{
    HANDLE token = NULL;
    DWORD rid = 0;
    BOOL ok;
    if (!CALL(O_TOKEN_OPEN, 0, 0, OpenProcessToken(process, TOKEN_QUERY, &token)))
        return FALSE;
    hold(token, "component_actual_born_primary");
    ok = check_writer_token(token, &rid);
    if (!ok)
        C.tail = TRUE;
    if (!close_held(token) || !ok)
        return FALSE;
    validated_tokens++;
    return TRUE;
}

static BOOL open_rejected(const wchar_t *path, DWORD mask, BOOL directory)
{
    HANDLE probe;
    DWORD error;
    probe = (HANDLE)(ULONG_PTR)CALL(TEST_PATH_PROBE, 0, 0, CreateFileW(path, mask,
            FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE, NULL, OPEN_EXISTING,
            FILE_FLAG_OPEN_REPARSE_POINT | (directory ? FILE_FLAG_BACKUP_SEMANTICS : 0), NULL));
    error = C.last_error;
    if (probe && probe != INVALID_HANDLE_VALUE) {
        hold(probe, "unexpected_path_write_grant");
        close_held(probe);
        return fail("TEST_RESTRICTED_PATH_GRANTED", mask);
    }
    if (error != ERROR_ACCESS_DENIED)
        return fail("TEST_RESTRICTED_PATH_OTHER_ERROR", error);
    return TRUE;
}

static BOOL positive_lane_read(const wchar_t *path, HANDLE append)
{
    HANDLE read = open_file(path, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE,
                            OPEN_EXISTING, FALSE, FALSE, NULL);
    Identity first, second;
    if (!read || !file_identity(read, path, &first, FALSE) ||
        !file_identity(append, path, &second, FALSE) || memcmp(first.id, second.id, sizeof(first.id)))
        return FALSE;
    return close_held(read);
}

static BOOL check_path_isolation(DWORD role, const HANDLE inputs[3])
{
    const DWORD writes[] = {FILE_WRITE_DATA, FILE_APPEND_DATA, FILE_WRITE_EA,
                            FILE_WRITE_ATTRIBUTES, DELETE, WRITE_DAC, WRITE_OWNER};
    const DWORD dir_writes[] = {FILE_ADD_FILE, FILE_ADD_SUBDIRECTORY, FILE_DELETE_CHILD,
                                DELETE, WRITE_DAC, WRITE_OWNER};
    DWORD i, j;
    wchar_t name[32], path[PATH_CAP];

    for (i = 0; i < _countof(dir_writes); ++i)
        if (!open_rejected(case_path, dir_writes[i], TRUE))
            return FALSE;
    for (i = 0; i < 2; ++i) {
        if (swprintf_s(name, _countof(name), L"lane-%lu.raw", 2 * role + i) <= 0 ||
            !join(path, case_path, name) || !positive_lane_read(path, inputs[i]))
            return FALSE;
        for (j = 0; j < _countof(writes); ++j)
            if (!open_rejected(path, writes[j], FALSE))
                return FALSE;
    }
    return TRUE;
}
