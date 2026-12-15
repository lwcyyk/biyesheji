#ifndef G2_S_DETACHED_FRAME_TRANSPORT_V1_H
#define G2_S_DETACHED_FRAME_TRANSPORT_V1_H

#define G2_S_FRAME_CAP 2048U
#define G2_S_FRAME_POLLS 8U
#define G2_S_FRAME_DELAY_MS 10U
#define G2_S_FRAME_FILE_TYPE ((Op)(O_LAST + 72))
#define G2_S_FRAME_PIPE_STATE ((Op)(O_LAST + 73))
#define G2_S_FRAME_PIPE_PEEK ((Op)(O_LAST + 74))

/* The caller must already hold an authenticated, exclusive receipt reader.
 * This function supplies framing, budget and EOF checks on that same object. */
static BOOL g2_detached_frame_bounded(HANDLE pipe, char *body, DWORD capacity,
                                      BOOL exact, DWORD *length)
{
    DWORD mode = 0, available, first, returned, error;
    BOOL read_body = FALSE, poked;
    unsigned poll = 0;

    *length = 0;
    if (!body || !capacity || capacity > G2_S_FRAME_CAP)
        return fail("S_DETACHED_FRAME_CAPACITY", ERROR_INVALID_PARAMETER);
    if (!pipe || pipe == INVALID_HANDLE_VALUE ||
        CALL(G2_S_FRAME_FILE_TYPE, 0, 0, GetFileType(pipe)) != FILE_TYPE_PIPE ||
        !CALL(G2_S_FRAME_PIPE_STATE, sizeof(mode), 0,
              GetNamedPipeHandleStateW(pipe, &mode, NULL, NULL, NULL, NULL, 0)) ||
        (mode & (PIPE_NOWAIT | PIPE_READMODE_MESSAGE)) != (PIPE_NOWAIT | PIPE_READMODE_MESSAGE) ||
        C.issue[0] || C.uncertain)
        return fail("S_DETACHED_FRAME_MODE", C.last_error);
    while (poll < G2_S_FRAME_POLLS) {
        first = available = 0;
        poked = (BOOL)CALL(G2_S_FRAME_PIPE_PEEK, sizeof(first) + sizeof(available), 0,
                          PeekNamedPipe(pipe, NULL, 0, NULL, &available, &first));
        error = C.last_error;
        if (C.issue[0] || C.uncertain)
            return FALSE;
        if (!poked) {
            if (error == ERROR_BROKEN_PIPE && read_body)
                return TRUE;
            return fail(error == ERROR_BROKEN_PIPE ? "S_DETACHED_FRAME_MISSING" : "S_DETACHED_FRAME_PEEK",
                        error);
        }
        if (available) {
            if (read_body || first != available)
                return fail("S_DETACHED_FRAME_EXTRA_MESSAGE", ERROR_INVALID_DATA);
            if (first > capacity || (exact && first != capacity))
                return fail("S_DETACHED_FRAME_WIDTH", ERROR_INSUFFICIENT_BUFFER);
            returned = 0;
            if (!CALL_IO(O_READ, first, 0, ReadFile(pipe, body, first, &returned, NULL), returned) ||
                returned != first || C.issue[0] || C.uncertain)
                return fail("S_DETACHED_FRAME_READ", C.last_error);
            read_body = TRUE;
            poll = 0;
            *length = returned;
            continue;
        }
        ++poll;
        if (poll < G2_S_FRAME_POLLS && !CALL(O_SLEEP, 0, 0, (Sleep(G2_S_FRAME_DELAY_MS), 1)))
            return FALSE;
    }
    return fail(read_body ? "S_DETACHED_FRAME_EOF_TIMEOUT" : "S_DETACHED_FRAME_TIMEOUT", WAIT_TIMEOUT);
}

static BOOL g2_s_detached_frame(HANDLE pipe, char body[G2_S_FRAME_CAP], DWORD *length)
{
    return g2_detached_frame_bounded(pipe, body, G2_S_FRAME_CAP, FALSE, length);
}
#endif
