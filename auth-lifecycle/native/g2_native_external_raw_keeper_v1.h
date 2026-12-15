#ifndef G2_NATIVE_EXTERNAL_RAW_KEEPER_V1_H
#define G2_NATIVE_EXTERNAL_RAW_KEEPER_V1_H

#pragma warning(push)
#pragma warning(disable:4505)
#include "g2_external_raw_grants_v1.h"

#define G2_KEEPER_LANES 6

typedef struct {
    Sink *lanes;
    G2RawGrant to_root[4];
    HANDLE job, root;
    DWORD root_pid, root_exit;
    uint64_t root_created, root_exited;
    char attempt[65];
    BOOL issuance_started;
    BOOL prebirth_ready;
    BOOL root_bound;
    BOOL grants_closed;
    BOOL finish_issued;
    BOOL all_sealed;
} G2NativeRawKeeper;

static BOOL g2_keeper_bind_lanes(G2NativeRawKeeper *keeper, Sink *owned_lanes,
                                const char *attempt, HANDLE job)
{
    BOOL is_member = TRUE;
    size_t index, prior;

    if (keeper->issuance_started || !valid_digest(attempt) || !job ||
        !CALL(O_JOB_MEMBER, 4, 0, IsProcessInJob((HANDLE)(LONG_PTR)-1, job, &is_member)) ||
        is_member)
        return fail("EXTERNAL_KEEPER_DOMAIN", C.last_error);
    for (index = 0; index < G2_KEEPER_LANES; ++index) {
        const Sink *lane = &owned_lanes[index];
        if (!lane->guard || !lane->writer || !lane->locked || !safe_path(lane->path) ||
            lane->initial.bytes != 0 || lane->initial.links != 1 || lane->cap > PAYLOAD_CAP)
            return fail("EXTERNAL_KEEPER_ORIGINAL_LANE", 0);
        for (prior = 0; prior < index; ++prior)
            if (_wcsicmp(lane->path, owned_lanes[prior].path) == 0 ||
                memcmp(lane->initial.id, owned_lanes[prior].initial.id, sizeof(lane->initial.id)) == 0)
                return fail("EXTERNAL_KEEPER_LANE_ALIAS", 0);
    }
    keeper->issuance_started = TRUE;
    for (index = 0; index < _countof(keeper->to_root); ++index) {
        const Sink *lane = &owned_lanes[index + 2];
        G2RawGrant *grant = &keeper->to_root[index];
        grant->writer = lane->writer;
        grant->metadata = g2_source_observer_duplicate(lane->guard, TRUE);
        if (!grant->metadata)
            return FALSE;
        identity_text(lane->initial.id, grant->identity);
    }
    keeper->lanes = owned_lanes;
    keeper->job = job;
    strcpy_s(keeper->attempt, sizeof(keeper->attempt), attempt);
    keeper->prebirth_ready = TRUE;
    return TRUE;
}

/* The caller first authenticates and pins both protected control directories.
   sink_create applies the existing BA/SYSTEM owner and ordinary-access checks. */
static BOOL g2_keeper_prepare_protected(G2NativeRawKeeper *keeper, Sink owned_lanes[G2_KEEPER_LANES],
                                       const wchar_t *root_dir, const wchar_t *s_dir,
                                       const DWORD caps[G2_KEEPER_LANES], const char *attempt,
                                       HANDLE job)
{
    const wchar_t *names[] = {L"ENTRY_ROOT_STDOUT.raw", L"ENTRY_ROOT_STDERR.raw",
                             L"ROOT_S_STDOUT.raw", L"ROOT_S_STDERR.raw",
                             L"outer_stdout.raw", L"outer_stderr.raw"};
    wchar_t path[PATH_CAP];
    uint64_t reserve = C.raw_reservation + C.write_requests;
    size_t index;

    if (keeper->prebirth_ready || !C.create_sd || !C.ordinary || !valid_digest(attempt) ||
        !beneath(root_dir, RESEARCH_PATH) || !beneath(s_dir, RESEARCH_PATH) ||
        _wcsicmp(root_dir, s_dir) == 0)
        return fail("EXTERNAL_KEEPER_PROTECTED_DIRECTORIES", 0);
    for (index = 0; index < G2_KEEPER_LANES; ++index) {
        if (owned_lanes[index].guard || caps[index] > PAYLOAD_CAP)
            return fail("EXTERNAL_KEEPER_CAP_VECTOR", 0);
        reserve += caps[index];
    }
    if (reserve > C.write_cap)
        return fail("EXTERNAL_KEEPER_GLOBAL_RAW_RESERVATION", 0);
    for (index = 0; index < G2_KEEPER_LANES; ++index) {
        if (!join(path, index < 4 ? root_dir : s_dir, names[index]) ||
            !sink_create(&owned_lanes[index], path, caps[index]))
            return FALSE;
    }
    return g2_keeper_bind_lanes(keeper, owned_lanes, attempt, job);
}

static BOOL g2_keeper_append_root_grants(const G2NativeRawKeeper *keeper, wchar_t *command,
                                         size_t capacity)
{
    size_t index, length = wcsnlen(command, capacity);
    int added;

    if (!keeper->prebirth_ready || keeper->root_bound || length >= capacity)
        return fail("EXTERNAL_KEEPER_FORWARDING_SCOPE", 0);
    added = swprintf_s(command + length, capacity - length, L" %s", G2_RAW_GRANT_FLAG);
    if (added < 0)
        return fail("EXTERNAL_KEEPER_COMMAND_WIDTH", 0);
    length += (size_t)added;
    for (index = 0; index < _countof(keeper->to_root); ++index) {
        const G2RawGrant *entry = &keeper->to_root[index];
        added = swprintf_s(command + length, capacity - length, L" %llu %llu %S",
                  (unsigned long long)(ULONG_PTR)entry->writer,
                  (unsigned long long)(ULONG_PTR)entry->metadata, entry->identity);
        if (added < 0)
            return fail("EXTERNAL_KEEPER_COMMAND_WIDTH", 0);
        length += (size_t)added;
    }
    return TRUE;
}

/* Called on the original process output while the initial thread is suspended. */
static BOOL g2_keeper_bind_suspended_root(G2NativeRawKeeper *keeper, HANDLE root, DWORD expected_pid)
{
    FILETIME created = {0}, exited = {0}, kernel = {0}, user = {0};
    BOOL member = FALSE;
    DWORD pid;

    if (!keeper->prebirth_ready || keeper->root_bound || !root || !expected_pid)
        return fail("EXTERNAL_KEEPER_ROOT_BIND_SCOPE", 0);
    pid = (DWORD)CALL(O_PID, 4, 0, GetProcessId(root));
    if (pid != expected_pid ||
        !CALL(O_TIMES, 32, 0, GetProcessTimes(root, &created, &exited, &kernel, &user)) ||
        !ft64(created) || ft64(exited) ||
        !CALL(O_JOB_MEMBER, 4, 0, IsProcessInJob(root, keeper->job, &member)) || !member)
        return fail("EXTERNAL_KEEPER_ROOT_BIRTH_ID", C.last_error);
    keeper->root = root;
    keeper->root_pid = pid;
    keeper->root_created = ft64(created);
    keeper->root_bound = TRUE;
    return TRUE;
}

static BOOL g2_keeper_close_launch_grants(G2NativeRawKeeper *keeper)
{
    size_t index;
    if (!keeper->root_bound)
        return fail("EXTERNAL_KEEPER_NO_BIRTH_FOR_LAUNCH_RELEASE", 0);
    for (index = 0; index < G2_KEEPER_LANES; ++index) {
        Sink *lane = &keeper->lanes[index];
        if (lane->writer && !close_held(lane->writer))
            return FALSE;
        lane->writer = NULL;
    }
    for (index = 0; index < _countof(keeper->to_root); ++index) {
        G2RawGrant *grant = &keeper->to_root[index];
        if (grant->metadata && !close_held(grant->metadata))
            return FALSE;
        grant->metadata = grant->writer = NULL;
    }
    keeper->grants_closed = TRUE;
    return TRUE;
}

static BOOL g2_keeper_terminal_domain(G2NativeRawKeeper *keeper)
{
    FILETIME created = {0}, exited = {0}, kernel = {0}, user = {0};
    JOBOBJECT_BASIC_ACCOUNTING_INFORMATION account = {0};
    struct {
        DWORD assigned, seen;
        ULONG_PTR pid[16];
    } snapshot = {0};
    DWORD status, length;

    if (!keeper->root_bound)
        return FALSE;
    status = (DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(keeper->root, 0));
    if (status != WAIT_OBJECT_0 ||
        !CALL(O_TIMES, 32, 0, GetProcessTimes(keeper->root, &created, &exited, &kernel, &user)) ||
        ft64(created) != keeper->root_created || ft64(exited) < keeper->root_created ||
        (DWORD)CALL(O_PID, 4, 0, GetProcessId(keeper->root)) != keeper->root_pid ||
        !CALL(O_EXIT, 4, 0, GetExitCodeProcess(keeper->root, &keeper->root_exit)))
        return FALSE;
    length = 0;
    if (!CALL(O_JOB_QUERY, sizeof(account), 0, QueryInformationJobObject(keeper->job,
              JobObjectBasicAccountingInformation, &account, sizeof(account), &length)) ||
        length != sizeof(account) || account.ActiveProcesses != 0)
        return FALSE;
    length = 0;
    if (!CALL(O_JOB_QUERY, sizeof(snapshot), 0, QueryInformationJobObject(keeper->job,
              JobObjectBasicProcessIdList, &snapshot, sizeof(snapshot), &length)) ||
        snapshot.assigned != 0 || snapshot.seen != 0)
        return FALSE;
    keeper->root_exited = ft64(exited);
    return TRUE;
}

/* One-shot per keeper. Preserve guards if the terminal condition is unknown. */
static BOOL g2_keeper_finish(G2NativeRawKeeper *keeper)
{
    size_t index;
    if (!keeper->grants_closed || keeper->finish_issued ||
        !g2_keeper_terminal_domain(keeper))
        return FALSE;
    keeper->finish_issued = TRUE;
    for (index = 0; index < G2_KEEPER_LANES; ++index)
        if (!sink_finalize(&keeper->lanes[index], TRUE))
            return FALSE;
    keeper->all_sealed = TRUE;
    return TRUE;
}

static BOOL g2_keeper_join_inner(const G2NativeRawKeeper *keeper,
                                 const G2ExternalRawSnapshot inner[4])
{
    size_t index;
    if (!keeper->all_sealed)
        return FALSE;
    for (index = 0; index < 4; ++index)
        if (!g2_raw_snapshot_matches(&inner[index], &keeper->lanes[index + 2], keeper->attempt))
            return FALSE;
    return TRUE;
}

#pragma warning(pop)
#endif
