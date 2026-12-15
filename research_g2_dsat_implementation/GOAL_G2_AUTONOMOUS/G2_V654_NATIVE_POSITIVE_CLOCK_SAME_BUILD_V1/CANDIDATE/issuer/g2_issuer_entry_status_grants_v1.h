#ifndef G2_ISSUER_ENTRY_STATUS_GRANTS_V1_H
#define G2_ISSUER_ENTRY_STATUS_GRANTS_V1_H

#define G2_ENTRY_ISSUER_QUERY_WAIT (PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE)
#define G2_ISSUER_STATUS_PIPE_CAP 4096U
#define G2_ISSUER_STATUS_REQUEST_CEILING (G2_ENTRY_SUMMARY_CAP + G2_ISSUER_STATUS_PIPE_CAP)

/* Existing Entry endpoint requirements. The issuer PID must come from
   the caller's already authenticated process reference. */
static BOOL g2_issuer_status_endpoint(HANDLE writer, DWORD issuer)
{
    DWORD mode = 0;
    ULONG server = 0;
    return writer && writer != INVALID_HANDLE_VALUE && issuer &&
        (DWORD)CALL(G2_ENTRY_OFFER_FILE_TYPE, 0, 0, GetFileType(writer)) == FILE_TYPE_PIPE &&
        CALL(G2_ENTRY_OFFER_PIPE_MODE, sizeof(mode), 0,
            GetNamedPipeHandleStateW(writer, &mode, NULL, NULL, NULL, NULL, 0)) &&
        (mode & PIPE_NOWAIT) &&
        CALL(G2_ENTRY_OFFER_SERVER_PID, sizeof(server), 0, GetNamedPipeServerProcessId(writer, &server)) &&
        server == issuer && !C.issue[0] && !C.uncertain;
}

/* Only the issuer's own local endpoints. Nothing here creates a process
   or establishes the issuer's protected identity. */
static BOOL g2_issuer_prepare_entry_status(const wchar_t *name, PSECURITY_DESCRIPTOR descriptor,
                                          DWORD requested_capacity, DWORD *observed_capacity,
                                          HANDLE *reader, HANDLE *writer)
{
    SECURITY_ATTRIBUTES attr = {sizeof(attr), descriptor, FALSE};
    DWORD mode = PIPE_NOWAIT, flags = 0, cap = 0, pid;
    ULONG client = 0;
    BOOL connected;
    if (!name || wcsncmp(name, L"\\\\.\\pipe\\g2-issuer-", 19) || wcslen(name) >= 128 ||
        !descriptor || !reader || !writer || *reader || *writer || !observed_capacity ||
        requested_capacity < G2_ISSUER_STATUS_PIPE_CAP ||
        requested_capacity > G2_ISSUER_STATUS_REQUEST_CEILING)
        return fail("ISSUER_STATUS_ARGUMENTS", 0);
    *reader = hold((HANDLE)(UINT_PTR)CALL(G2_ISSUER_PIPE_CREATE, 0, 0,
        CreateNamedPipeW(name, PIPE_ACCESS_INBOUND | FILE_FLAG_FIRST_PIPE_INSTANCE,
            PIPE_TYPE_MESSAGE | PIPE_READMODE_MESSAGE | PIPE_NOWAIT | PIPE_REJECT_REMOTE_CLIENTS,
            1, 0, requested_capacity, 0, &attr)), "issuer_local_status_reader");
    if (!*reader) return fail("ISSUER_STATUS_READER", C.last_error);
    *writer = hold((HANDLE)(UINT_PTR)CALL(O_OPEN, 0, 0,
        CreateFileW(name, GENERIC_WRITE | FILE_READ_ATTRIBUTES, 0, NULL, OPEN_EXISTING, 0, NULL)),
        "issuer_entry_status_writer");
    if (!*writer) return fail("ISSUER_STATUS_WRITER", C.last_error);
    connected = (BOOL)CALL(G2_ISSUER_PIPE_CONNECT, 0, 0, ConnectNamedPipe(*reader, NULL));
    pid = GetCurrentProcessId();
    if ((!connected && C.last_error != ERROR_PIPE_CONNECTED) ||
        !CALL(G2_ISSUER_PIPE_MODE, sizeof(mode), 0, SetNamedPipeHandleState(*writer, &mode, NULL, NULL)) ||
        !g2_issuer_status_endpoint(*writer, pid) ||
        !CALL(G2_ISSUER_PIPE_CLIENT, sizeof(client), 0, GetNamedPipeClientProcessId(*reader, &client)) ||
        client != pid ||
        !CALL(G2_ISSUER_PLAN_BUFFER_QUERY, sizeof(flags) + sizeof(cap), 0,
            GetNamedPipeInfo(*writer, &flags, NULL, &cap, NULL)) ||
        (flags & PIPE_SERVER_END) != PIPE_CLIENT_END || !(flags & PIPE_TYPE_MESSAGE) ||
        cap < requested_capacity ||
        !CALL(O_HANDLE_INFO, sizeof(flags), 0, GetHandleInformation(*reader, &flags)) || flags ||
        !CALL(O_INHERIT, 0, 0, SetHandleInformation(*writer, HANDLE_FLAG_INHERIT, HANDLE_FLAG_INHERIT)) ||
        !CALL(O_HANDLE_INFO, sizeof(flags), 0, GetHandleInformation(*writer, &flags)) ||
        flags != HANDLE_FLAG_INHERIT || C.issue[0] || C.uncertain)
        return fail("ISSUER_STATUS_BOUND_ENDPOINTS", C.last_error);
    *observed_capacity = cap;
    return TRUE;
}

static BOOL g2_issuer_prepare_entry_query_wait(HANDLE *grant)
{
    HANDLE self = GetCurrentProcess();
    if (!grant || *grant) return fail("ISSUER_QUERY_WAIT_ARGUMENTS", 0);
    if (!CALL(O_DUPLICATE_HANDLE, 0, 0,
        DuplicateHandle(self, self, self, grant, G2_ENTRY_ISSUER_QUERY_WAIT, TRUE, 0)) ||
        !hold(*grant, "issuer_entry_query_wait"))
        return fail("ISSUER_QUERY_WAIT_DUPLICATE", C.last_error);
    return TRUE;
}

#endif
