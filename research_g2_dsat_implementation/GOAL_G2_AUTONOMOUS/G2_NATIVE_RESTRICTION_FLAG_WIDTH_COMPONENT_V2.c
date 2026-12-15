#define wmain embedded_native_supervisor_main
#include "g2_native_supervisor_v25.c"
#undef wmain

static DWORD widths[3], integrity[3], sid_counts[3];
static BOOL flags[3];

static BOOL inspect_token(HANDLE token, DWORD index)
{
    BYTE buffer[512] = {0};
    DWORD used = 0;

    if (!token_identity(token, FALSE, &integrity[index]) ||
        !g2_read_token_restriction(token, &flags[index], &widths[index]) ||
        !token_info(token, TokenRestrictedSids, buffer, sizeof(buffer), &used) || used < sizeof(DWORD))
        return FALSE;
    memcpy(&sid_counts[index], buffer, sizeof(DWORD));
    return TRUE;
}

static BOOL exercise(PSID *group, PSID *rc)
{
    HANDLE self = (HANDLE)(LONG_PTR)-1, original = NULL, lua = NULL, restricted = NULL;
    SID_AND_ATTRIBUTES disable = {0}, restrict_to = {0};

    if (!CALL(O_TOKEN_OPEN, 0, 0, OpenProcessToken(self, TOKEN_QUERY | TOKEN_DUPLICATE, &original)))
        return FALSE;
    hold(original, "width_component_current_primary");
    if (!inspect_token(original, 0) ||
        !CALL(O_SDDL, 0, 0, ConvertStringSidToSidW(L"S-1-5-32-544", group)) ||
        !CALL(O_SDDL, 0, 0, ConvertStringSidToSidW(L"S-1-5-12", rc)))
        return FALSE;
    disable.Sid = *group;
    restrict_to.Sid = *rc;
    if (!CALL(O_TOKEN_RESTRICT, 0, 0, CreateRestrictedToken(original,
              DISABLE_MAX_PRIVILEGE | LUA_TOKEN, 1, &disable, 0, NULL, 0, NULL, &lua)))
        return FALSE;
    hold(lua, "width_component_self_lua_primary");
    if (!inspect_token(lua, 1) ||
        !CALL(O_TOKEN_RESTRICT, 0, 0, CreateRestrictedToken(original,
              DISABLE_MAX_PRIVILEGE | WRITE_RESTRICTED, 0, NULL, 0, NULL, 1, &restrict_to, &restricted)))
        return FALSE;
    hold(restricted, "width_component_self_write_restricted_primary");
    if (!inspect_token(restricted, 2))
        return FALSE;
    return flags[1] && flags[2] && sid_counts[0] == 0 && sid_counts[1] == 0 && sid_counts[2] == 1;
}

int wmain(int argc, wchar_t **argv)
{
    PSID group = NULL, rc = NULL;
    BOOL ok;
    DWORD i;
    (void)argv;
    if (argc != 1 || !g2_chain_open_meter(0, 12))
        return 2;
    ok = exercise(&group, &rc);
    C.tail = TRUE;
    if (group && !free_local(group))
        ok = FALSE;
    if (rc && !free_local(rc))
        ok = FALSE;
    if (!release_all())
        ok = FALSE;
    printf("{\"passed\":%s,\"live_handles\":%zu,\"formal_starts\":0,\"rows\":[",
           ok ? "true" : "false", C.live);
    for (i = 0; i < 3; ++i)
        printf("%s{\"width\":%lu,\"integrity\":%lu,\"restricted\":%s,\"restricting_sids\":%lu}",
               i ? "," : "", widths[i], integrity[i], flags[i] ? "true" : "false", sid_counts[i]);
    puts("]}");
    return ok ? 0 : 2;
}
