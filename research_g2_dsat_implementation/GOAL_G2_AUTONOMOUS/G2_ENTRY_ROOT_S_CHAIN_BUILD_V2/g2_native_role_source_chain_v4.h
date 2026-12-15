#ifndef G2_NATIVE_ROLE_SOURCE_CHAIN_V4_H
#define G2_NATIVE_ROLE_SOURCE_CHAIN_V4_H

#pragma warning(push)
#pragma warning(disable:4505)
#include "g2_native_role_source_inspect_v2.h"

#define G2_CHAIN_BUILD RESEARCH_PATH L"\\G2_ENTRY_ROOT_S_CHAIN_BUILD_V2"
#define G2_CHAIN_ROOT G2_CHAIN_BUILD L"\\g2_native_outer_entry_v26.exe"
#define G2_CHAIN_S G2_CHAIN_BUILD L"\\g2_native_supervisor_v30.exe"
#define G2_CHAIN_HOLDER G2_CHAIN_BUILD L"\\g2_native_role_source_chain_holder.exe"
#define G2_CHAIN_ENTRY G2_CHAIN_BUILD L"\\entry_receiver.exe"
#define G2_CHAIN_ENTRY_MODE L"--shared-source-chain-entry"
#define G2_ENTRY_RESULT_TAG 0x4b000000UL
#define G2_CHAIN_ROOT_MODE L"--shared-source-chain-root"
#define G2_CHAIN_S_MODE L"--shared-source-chain-supervisor"
#define G2_CHAIN_SOURCE_COUNT (2 * G2_ROLE_SOURCE_SLOTS)
#define G2_CHAIN_RESULT_TAG 0x48000000UL
#define G2_CHAIN_RESULT_BITS ((1UL << G2_ROLE_SOURCE_SLOTS) - 1UL)
_Static_assert(2 * G2_ROLE_SOURCE_SLOTS <= 24, "chain status masks overlap result tag");
#define G2_CHAIN_PARENT_DENIED 4
#define G2_CHAIN_DESCENDANT_DENIED 5
#define G2_CHAIN_CREATE_OP ((Op)(O_LAST + 20))
#define G2_CHAIN_STOP_OP ((Op)(O_LAST + 21))
#define G2_CHAIN_RESULT_READ_OP ((Op)(O_LAST + 22))
#define G2_CHAIN_KIND_OP ((Op)(O_LAST + 23))

typedef struct {
    DWORD pid, outcome;
    uint64_t created, exited;
} G2ChainTerminal;

static BOOL g2_chain_open_meter(uint64_t source_limit, DWORD handle_limit)
{
    C.native_work_cap = 5000;
    C.native_tail_cap = 900;
    C.clock_cap = 3000;
    C.handle_cap = handle_limit;
    C.work_cap = 680;
    C.tail_cap = 130;
    C.read_cap = C.work_read_cap = source_limit;
    C.deadline = 1e100;
    if (!native_take(1) || !QueryPerformanceFrequency(&C.frequency) || C.frequency.QuadPart <= 0)
        return FALSE;
    C.freq_calls = 1;
    C.deadline = now() + 30;
    return TRUE;
}

static BOOL g2_chain_accept_parent(wchar_t **argv, const wchar_t *expected_path, HANDLE *parent)
{
    uint64_t number, pid, created;
    DWORD granted, chars = PATH_CAP;
    FILETIME born = {0}, exited = {0}, kernel = {0}, user = {0};
    wchar_t path[PATH_CAP];

    if (!root_decimal(argv[2], &pid) || pid > MAXDWORD ||
        !root_decimal(argv[3], &created) || !root_decimal(argv[4], &number))
        return fail("CHAIN_PARENT_ARGUMENTS", 0);
    *parent = (HANDLE)(UINT_PTR)number;
    if (!root_query_handle(*parent, PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE, &granted))
        return FALSE;
    hold(*parent, "chain_original_parent_query");
    if ((DWORD)CALL(O_PID, 4, 0, GetProcessId(*parent)) != (DWORD)pid ||
        !CALL(O_TIMES, 32, 0, GetProcessTimes(*parent, &born, &exited, &kernel, &user)) ||
        ft64(born) != created || ft64(exited) ||
        (DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(*parent, 0)) != WAIT_TIMEOUT ||
        !CALL(O_IMAGE, sizeof(path), 0, QueryFullProcessImageNameW(*parent, 0, path, &chars)) ||
        chars >= PATH_CAP || _wcsicmp(expected_path, path))
        return fail("CHAIN_PARENT_IDENTITY", C.last_error);
    return TRUE;
}

static HANDLE g2_chain_duplicate(HANDLE value, DWORD rights)
{
    HANDLE self = (HANDLE)(LONG_PTR)-1, result = NULL;
    if (!CALL(O_DUPLICATE_HANDLE, 0, 0,
              DuplicateHandle(self, value, self, &result, rights, TRUE, 0))) {
        if (result)
            C.uncertain = TRUE;
        fail("CHAIN_DUPLICATE_GRANT", C.last_error);
        return NULL;
    }
    return hold(result, "chain_child_launch_grant");
}

static BOOL g2_chain_spawn(const wchar_t *path, const wchar_t *mode, const HANDLE *sources,
                           size_t count, BOOL reopen_erased_flags, BOOL wrong_birth,
                           G2ChainTerminal *terminal)
{
    HANDLE self = (HANDLE)(LONG_PTR)-1;
    HANDLE grants[G2_CHAIN_SOURCE_COUNT + 8];
    STARTUPINFOEXW startup = {0};
    PROCESS_INFORMATION process = {0};
    FILETIME parent_created = {0}, born = {0}, exited = {0}, kernel = {0}, user = {0};
    PPROC_THREAD_ATTRIBUTE_LIST attrs = (PPROC_THREAD_ATTRIBUTE_LIST)attribute_storage;
    SIZE_T space = 0;
    DWORD pid, chars = PATH_CAP;
    wchar_t command[PATH_CAP + 760], actual_path[PATH_CAP];
    int length, added;
    size_t index, duplicated = 0;
    BOOL ok = FALSE, attributes_ready = FALSE, child_created = FALSE;

    if (!count || count > _countof(grants) - 1)
        return fail("CHAIN_GRANT_COUNT", 0);
    pid = (DWORD)CALL(O_PID, 4, 0, GetProcessId(self));
    if (!pid || !CALL(O_TIMES, 32, 0, GetProcessTimes(self, &parent_created, &exited, &kernel, &user)))
        return fail("CHAIN_SELF_IDENTITY", C.last_error);
    grants[0] = g2_chain_duplicate(self, PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE);
    if (!grants[0])
        return FALSE;
    for (index = 0; index < count; ++index) {
        grants[index + 1] = sources[index];
        if (reopen_erased_flags) {
            if (!wcscmp(mode, G2_CHAIN_ROOT_MODE) && index + 1 == count) {
                HANDLE duplicate = NULL;
                if (!CALL(O_DUPLICATE_HANDLE, 0, 0,
                          DuplicateHandle(self, sources[index], self, &duplicate, 0, TRUE, DUPLICATE_SAME_ACCESS)))
                    goto finish;
                grants[index + 1] = hold(duplicate, "chain_root_receipt_grant");
            } else {
                grants[index + 1] = g2_chain_duplicate(sources[index],
                              index % 2 ? SECTION_MAP_READ : G2_SOURCE_OBSERVER_ACCESS);
            }
            if (!grants[index + 1])
                goto finish;
            duplicated++;
        }
    }
    length = swprintf_s(command, _countof(command), L"\"%s\" %s %lu %llu", path, mode, pid,
                       (unsigned long long)(ft64(parent_created) + (wrong_birth ? 1U : 0U)));
    if (length < 0)
        goto finish;
    for (index = 0; index <= count; ++index) {
        added = swprintf_s(command + length, _countof(command) - (size_t)length, L" %llu",
                           (unsigned long long)(UINT_PTR)grants[index]);
        if (added < 0)
            goto finish;
        length += added;
    }

    if (CALL(O_ATTRIBUTE_SIZE, sizeof(space), 0, InitializeProcThreadAttributeList(NULL, 1, 0, &space)) ||
        C.last_error != ERROR_INSUFFICIENT_BUFFER || !space || space > sizeof(attribute_storage)) {
        fail("CHAIN_ATTRIBUTE_SIZE", C.last_error);
        goto finish;
    }
    if (!CALL(O_ATTRIBUTE_INIT, 0, 0, InitializeProcThreadAttributeList(attrs, 1, 0, &space))) {
        fail("CHAIN_ATTRIBUTE_INIT", C.last_error);
        goto finish;
    }
    attributes_ready = TRUE;
    if (!CALL(O_ATTRIBUTE_UPDATE, 0, 0,
              UpdateProcThreadAttribute(attrs, 0, PROC_THREAD_ATTRIBUTE_HANDLE_LIST,
                                        grants, sizeof(HANDLE) * (count + 1), NULL, NULL))) {
        fail("CHAIN_HANDLE_LIST", C.last_error);
        goto finish;
    }
    startup.StartupInfo.cb = sizeof(startup);
    startup.lpAttributeList = attrs;
    if (!CALL(G2_CHAIN_CREATE_OP, 0, 0, CreateProcessW(path, command, NULL, NULL, TRUE,
              CREATE_SUSPENDED | CREATE_NO_WINDOW | EXTENDED_STARTUPINFO_PRESENT, NULL,
              G2_CHAIN_BUILD, &startup.StartupInfo, &process))) {
        fail("CHAIN_CREATE_SUSPENDED", C.last_error);
        goto finish;
    }
    hold(process.hProcess, "chain_original_child");
    hold(process.hThread, "chain_original_initial_thread");
    child_created = TRUE;
    terminal->pid = (DWORD)CALL(O_PID, 4, 0, GetProcessId(process.hProcess));
    if (!terminal->pid || terminal->pid != process.dwProcessId ||
        !CALL(O_TIMES, 32, 0, GetProcessTimes(process.hProcess, &born, &exited, &kernel, &user)) ||
        !ft64(born) || ft64(exited) ||
        !CALL(O_IMAGE, sizeof(actual_path), 0,
              QueryFullProcessImageNameW(process.hProcess, 0, actual_path, &chars)) ||
        chars >= PATH_CAP || _wcsicmp(actual_path, path)) {
        fail("CHAIN_CHILD_BIRTH_OR_PATH", C.last_error);
        goto finish;
    }
    terminal->created = ft64(born);
    if ((DWORD)CALL(O_RESUME, 0, 0, ResumeThread(process.hThread)) != 1 ||
        !close_held(process.hThread)) {
        fail("CHAIN_RESUME_RETURN", C.last_error);
        goto finish;
    }
    if ((DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(process.hProcess, 5000)) != WAIT_OBJECT_0 ||
        !CALL(O_EXIT, 4, 0, GetExitCodeProcess(process.hProcess, &terminal->outcome)) ||
        !CALL(O_TIMES, 32, 0, GetProcessTimes(process.hProcess, &born, &exited, &kernel, &user)) ||
        terminal->created != ft64(born) || ft64(exited) < terminal->created) {
        fail("CHAIN_CHILD_TERMINAL_UNKNOWN", C.last_error);
        goto finish;
    }
    terminal->exited = ft64(exited);
    ok = close_held(process.hProcess);

finish:
    if (!ok) {
        C.tail = TRUE;
        if (child_created && !terminal->exited) {
            DWORD observed = (DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(process.hProcess, 0));
            if (observed == WAIT_TIMEOUT) {
                if (!CALL(G2_CHAIN_STOP_OP, 0, 0, TerminateProcess(process.hProcess, 2)))
                    C.uncertain = TRUE;
                observed = (DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(process.hProcess, 5000));
            }
            if (observed == WAIT_OBJECT_0 &&
                CALL(O_TIMES, 32, 0, GetProcessTimes(process.hProcess, &born, &exited, &kernel, &user)) &&
                ft64(born) && ft64(exited) >= ft64(born) &&
                CALL(O_EXIT, 4, 0, GetExitCodeProcess(process.hProcess, &terminal->outcome)) &&
                (DWORD)CALL(O_PID, 4, 0, GetProcessId(process.hProcess)) == process.dwProcessId) {
                terminal->pid = process.dwProcessId;
                terminal->created = ft64(born);
                terminal->exited = ft64(exited);
            } else {
                C.uncertain = TRUE;
            }
        }
    }
    if (attributes_ready && !CALL(O_ATTRIBUTE_DELETE, 0, 0, (DeleteProcThreadAttributeList(attrs), 1)))
        ok = FALSE;
    for (index = 0; index <= duplicated; ++index)
        if (!close_held(grants[index]))
            ok = FALSE;
    return ok;
}

static int g2_chain_role(int argc, wchar_t **argv, BOOL root)
{
    BOOL receipt_ready = FALSE;
    HANDLE sources[G2_CHAIN_SOURCE_COUNT + 2], parent = NULL, receipt_pipe = NULL;
    DWORD granted, matched = 0, result = 2, flags = 0, written = 0;
    size_t index, prior;
    uint64_t value;
    G2ChainTerminal below = {0};

    if (argc != 5 + (int)G2_CHAIN_SOURCE_COUNT + (root ? 3 : 0) ||
        !g2_chain_open_meter(0, 52))
        return 2;
    if (!g2_chain_accept_parent(argv, root ? G2_CHAIN_ENTRY : G2_CHAIN_ROOT, &parent)) {
        result = G2_CHAIN_PARENT_DENIED;
        goto finish;
    }
    if (!g2_role_accept_handles(2 + (int)G2_CHAIN_SOURCE_COUNT, argv + 3, sources) ||
        !g2_role_bind_modules(sources, &matched)) {
        if (!strcmp(C.issue, "ROLE_SOURCE_WRONG_BACKING") && C.issue_error == 0xC00000D4UL)
            result = 3;
        goto finish;
    }
    if (!root) {
        result = G2_ROLE_SOURCE_TAG | matched;
        goto finish;
    }
    for (index = G2_CHAIN_SOURCE_COUNT; index < _countof(sources); ++index) {
        if (!root_decimal(argv[5 + index], &value))
            goto finish;
        sources[index] = (HANDLE)(UINT_PTR)value;
        if (sources[index] == parent)
            goto finish;
        for (prior = 0; prior < index; ++prior)
            if (sources[index] == sources[prior])
                goto finish;
        if (!root_query_handle(sources[index], index % 2 ? SECTION_MAP_READ : G2_SOURCE_OBSERVER_ACCESS,
                               &granted))
            goto finish;
        hold(sources[index], "chain_supervisor_image_grant");
    }
    if (!root_decimal(argv[5 + _countof(sources)], &value))
        goto finish;
    receipt_pipe = (HANDLE)(UINT_PTR)value;
    if (receipt_pipe == parent)
        goto finish;
    for (index = 0; index < _countof(sources); ++index)
        if (receipt_pipe == sources[index])
            goto finish;
    if ((DWORD)CALL(G2_CHAIN_KIND_OP, 0, 0, GetFileType(receipt_pipe)) != FILE_TYPE_PIPE ||
        !CALL(O_HANDLE_INFO, 4, 0, GetHandleInformation(receipt_pipe, &flags)) ||
        !(flags & HANDLE_FLAG_INHERIT) ||
        !CALL(O_INHERIT, 0, 0, SetHandleInformation(receipt_pipe, HANDLE_FLAG_INHERIT, 0)))
        goto finish;
    hold(receipt_pipe, "chain_fixed_receipt_pipe");
    receipt_ready = TRUE;
    sources[G2_CHAIN_SOURCE_COUNT - 2] = sources[G2_CHAIN_SOURCE_COUNT];
    sources[G2_CHAIN_SOURCE_COUNT - 1] = sources[G2_CHAIN_SOURCE_COUNT + 1];
    if (!g2_chain_spawn(G2_CHAIN_S, G2_CHAIN_S_MODE, sources, G2_CHAIN_SOURCE_COUNT, TRUE, FALSE, &below))
        goto finish;
    if (below.outcome == 3)
        result = G2_CHAIN_DESCENDANT_DENIED;
    else if ((below.outcome & ~G2_CHAIN_RESULT_BITS) == G2_ROLE_SOURCE_TAG &&
             (below.outcome & G2_ROLE_SELF_BIT))
        result = G2_CHAIN_RESULT_TAG | (matched << G2_ROLE_SOURCE_SLOTS) | (below.outcome & G2_CHAIN_RESULT_BITS);
finish:
    /* Fixed 24-byte child record is attempted even on the Root failure path.
       Zero fields remain UNKNOWN when the original handle could not be checked. */
    if (root && receipt_ready) {
        C.tail = TRUE;
        C.write_cap = sizeof(below);
        if (!CALL_IO(O_WRITE, 0, sizeof(below),
                     WriteFile(receipt_pipe, &below, sizeof(below), &written, NULL), written) ||
            written != sizeof(below))
            result = 2;
    }
    if (!release_all() || C.source_read_requests)
        result = 2;
    if (root && result == 2) {
        DWORD code = !strcmp(C.issue, "DECLARED_HANDLE_PEAK") ? 1 :
                     !strcmp(C.issue, "ROLE_SOURCE_MODULE_UNKNOWN") ? 2 :
                     !strcmp(C.issue, "ROLE_SOURCE_WRONG_BACKING") ? 3 :
                     !strcmp(C.issue, "CHAIN_CHILD_BIRTH_OR_PATH") ? 4 :
                     !strcmp(C.issue, "CHAIN_CHILD_TERMINAL_UNKNOWN") ? 5 :
                     !strcmp(C.issue, "ADMISSION_RESOURCE_LIMIT") ? 6 :
                     !strcmp(C.issue, "CHAIN_CREATE_SUSPENDED") ? 7 : 255;
        return (int)(0x49000000UL | (code << 8) | (DWORD)(C.peak & 255U));
    }
    return (int)result;
}

#pragma warning(pop)
#endif
