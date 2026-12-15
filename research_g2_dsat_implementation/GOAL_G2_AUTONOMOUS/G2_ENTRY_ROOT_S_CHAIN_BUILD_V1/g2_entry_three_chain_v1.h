#ifndef G2_ENTRY_THREE_CHAIN_V1_H
#define G2_ENTRY_THREE_CHAIN_V1_H

static int g2_entry_chain_role(int argc, wchar_t **argv)
{
    HANDLE sources[G2_CHAIN_SOURCE_COUNT + 4], forward[G2_CHAIN_SOURCE_COUNT + 3];
    HANDLE parent = NULL, root_pipe = NULL, entry_pipe = NULL;
    DWORD granted, matched = 0, result = 2, flags, written = 0;
    size_t index, prior;
    uint64_t value;
    BOOL entry_pipe_ready = FALSE;
    G2ChainTerminal below = {0};

    if (argc != 5 + (int)G2_CHAIN_SOURCE_COUNT + 6 || !g2_chain_open_meter(0, 64))
        return 2;
    if (!g2_chain_accept_parent(argv, G2_CHAIN_HOLDER, &parent)) {
        result = G2_CHAIN_PARENT_DENIED;
        goto finish;
    }
    if (!g2_role_accept_handles(2 + (int)G2_CHAIN_SOURCE_COUNT, argv + 3, sources) ||
        !g2_role_bind_modules(sources, &matched)) {
        if (!strcmp(C.issue, "ROLE_SOURCE_WRONG_BACKING") && C.issue_error == 0xC00000D4UL)
            result = 3;
        goto finish;
    }
    for (index = G2_CHAIN_SOURCE_COUNT; index < _countof(sources); ++index) {
        if (!root_decimal(argv[5 + index], &value)) goto finish;
        sources[index] = (HANDLE)(UINT_PTR)value;
        if (sources[index] == parent) goto finish;
        for (prior = 0; prior < index; ++prior)
            if (sources[index] == sources[prior]) goto finish;
        if (!root_query_handle(sources[index], index % 2 ? SECTION_MAP_READ : G2_SOURCE_OBSERVER_ACCESS,
                               &granted)) goto finish;
        hold(sources[index], "entry_descendant_image_grant");
    }
    for (index = 0; index < 2; ++index) {
        HANDLE pipe;
        if (!root_decimal(argv[5 + _countof(sources) + index], &value)) goto finish;
        pipe = (HANDLE)(UINT_PTR)value;
        if (pipe == parent || (index && pipe == root_pipe)) goto finish;
        for (prior = 0; prior < _countof(sources); ++prior)
            if (pipe == sources[prior]) goto finish;
        flags = 0;
        if ((DWORD)CALL(G2_CHAIN_KIND_OP, 0, 0, GetFileType(pipe)) != FILE_TYPE_PIPE ||
            !CALL(O_HANDLE_INFO, 4, 0, GetHandleInformation(pipe, &flags)) ||
            !(flags & HANDLE_FLAG_INHERIT) ||
            !CALL(O_INHERIT, 0, 0, SetHandleInformation(pipe, HANDLE_FLAG_INHERIT, 0))) goto finish;
        hold(pipe, "entry_fixed_receipt_pipe");
        if (!index) root_pipe = pipe;
        else { entry_pipe = pipe; entry_pipe_ready = TRUE; }
    }
    for (index = 0; index < G2_CHAIN_SOURCE_COUNT - 2; ++index) forward[index] = sources[index];
    forward[G2_CHAIN_SOURCE_COUNT - 2] = sources[G2_CHAIN_SOURCE_COUNT];
    forward[G2_CHAIN_SOURCE_COUNT - 1] = sources[G2_CHAIN_SOURCE_COUNT + 1];
    forward[G2_CHAIN_SOURCE_COUNT] = sources[G2_CHAIN_SOURCE_COUNT + 2];
    forward[G2_CHAIN_SOURCE_COUNT + 1] = sources[G2_CHAIN_SOURCE_COUNT + 3];
    forward[G2_CHAIN_SOURCE_COUNT + 2] = root_pipe;
    if (!g2_chain_spawn(G2_CHAIN_ROOT, G2_CHAIN_ROOT_MODE, forward, _countof(forward), TRUE, FALSE, &below))
        goto finish;
    if ((below.outcome & 0xff000000UL) != G2_CHAIN_RESULT_TAG ||
        !((below.outcome >> G2_ROLE_SOURCE_SLOTS) & G2_ROLE_SELF_BIT) ||
        !(below.outcome & G2_ROLE_SELF_BIT)) goto finish;
    result = G2_ENTRY_RESULT_TAG | matched;
finish:
    if (entry_pipe_ready) {
        C.tail = TRUE;
        C.write_cap = sizeof(below);
        if (!CALL_IO(O_WRITE, 0, sizeof(below),
                     WriteFile(entry_pipe, &below, sizeof(below), &written, NULL), written) ||
            written != sizeof(below)) result = 2;
    }
    if (!release_all() || C.source_read_requests) result = 2;
    return (int)result;
}
#endif
