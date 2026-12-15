#ifndef G2_ACK_READER_IDENTITY_V1_H
#define G2_ACK_READER_IDENTITY_V1_H

/* The sender process and write authority require independent evidence.
   These operations check the local received endpoint and reject aliases. */
#define G2_ACK_LOOKUP_MODULE ((Op)(O_LAST + 120))
#define G2_ACK_LOOKUP_COMPARE ((Op)(O_LAST + 121))
#define G2_ACK_COMPARE_OBJECT ((Op)(O_LAST + 122))
#define G2_ACK_PIPE_INFO ((Op)(O_LAST + 123))
typedef BOOL (WINAPI *G2CompareObjectHandles)(HANDLE, HANDLE);

static BOOL g2_ack_reader_identity(HANDLE ack, HANDLE receipt, DWORD sender,
                                   Op type_op, Op mode_op, Op server_op)
{
    DWORD access = 0, mode = 0, flags = 0;
    ULONG server = 0;
    HMODULE base;
    G2CompareObjectHandles compare;
    BOOL same;

    if (!ack || !receipt || ack == receipt || !sender ||
        !root_query_handle(ack, FILE_GENERIC_READ, &access) ||
        (DWORD)CALL(type_op, 0, 0, GetFileType(ack)) != FILE_TYPE_PIPE ||
        !CALL(mode_op, sizeof(mode), 0, GetNamedPipeHandleStateW(ack, &mode, NULL, NULL, NULL, NULL, 0)) ||
        (mode & (PIPE_NOWAIT | PIPE_READMODE_MESSAGE)) != (PIPE_NOWAIT | PIPE_READMODE_MESSAGE) ||
        !CALL(G2_ACK_PIPE_INFO, sizeof(flags), 0, GetNamedPipeInfo(ack, &flags, NULL, NULL, NULL)) ||
        (flags & PIPE_SERVER_END) != PIPE_CLIENT_END || (flags & PIPE_TYPE_MESSAGE) != PIPE_TYPE_MESSAGE ||
        !CALL(server_op, sizeof(server), 0, GetNamedPipeServerProcessId(ack, &server)) ||
        server != sender || C.issue[0] || C.uncertain)
        return fail("ACK_READER_CARRIER_UNBOUND", C.last_error);

    /* KernelBase is already loaded and is part of the existing source inventory. */
    base = (HMODULE)(ULONG_PTR)CALL(G2_ACK_LOOKUP_MODULE, 0, 0, GetModuleHandleW(L"KERNELBASE.dll"));
    if (!base)
        return fail("ACK_COMPARE_MODULE", C.last_error);
    compare = (G2CompareObjectHandles)(ULONG_PTR)CALL(G2_ACK_LOOKUP_COMPARE, 0, 0, GetProcAddress(base, "CompareObjectHandles"));
    if (!compare)
        return fail("ACK_COMPARE_EXPORT", C.last_error);
    same = (BOOL)CALL(G2_ACK_COMPARE_OBJECT, 0, 0, compare(ack, receipt));
    if (same || C.last_error != ERROR_NOT_SAME_OBJECT || C.issue[0] || C.uncertain)
        return fail("ACK_AND_RECEIPT_OBJECT_NOT_DISTINCT", C.last_error);
    return TRUE;
}
#endif
