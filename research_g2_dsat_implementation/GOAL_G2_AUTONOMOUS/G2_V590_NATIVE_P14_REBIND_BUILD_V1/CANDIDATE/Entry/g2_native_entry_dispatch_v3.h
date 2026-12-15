#ifndef G2_NATIVE_ENTRY_DISPATCH_V3_H
#define G2_NATIVE_ENTRY_DISPATCH_V3_H

#include "g2_native_entry_consume_v3.h"
#include "g2_native_keeper_claimed_receipts_v1.h"

#define G2_ENTRY_Y_ACTIVE_LIMIT 6U
#define G2_ENTRY_Y_WS_MIN 204800U
#define G2_ENTRY_Y_WS_MAX 67108864U
#define G2_ENTRY_Y_PROCESS_COMMIT 134217728U
#define G2_ENTRY_Y_TREE_COMMIT 805306368U
#define G2_ENTRY_STOP_EXIT 1128476724UL
#define G2_ENTRY_THREAD_TOKEN_QUERY ((Op)(O_LAST + 64))
#define G2_ENTRY_OFFER_STDOUT ((Op)(O_LAST+127))
#define G2_ENTRY_OFFER_FILE_TYPE ((Op)(O_LAST+128))
#define G2_ENTRY_OFFER_SERVER_PID ((Op)(O_LAST+129))
#define G2_ENTRY_OFFER_PIPE_MODE ((Op)(O_LAST+130))
#include "g2_entry_root_offer_v1.h"

typedef struct {
    G2EntrySlot slot;
    G2EntryClaim claim;
    G2RootBirth birth;
    G2NativeRawKeeper keeper;
    G2KeeperReceiptEvidence receipts;
    Sink lanes[G2_KEEPER_LANES];
    HANDLE job, input_reader, issuer_raw_reader;
    Identity issuer_raw_initial;
    BOOL root_offer_issued,root_offer_committed;
    DWORD root_offer_written;
    JOBOBJECT_EXTENDED_LIMIT_INFORMATION job_limits;
    JOBOBJECT_BASIC_AND_IO_ACCOUNTING_INFORMATION final_y;
    BOOL stop_issued, stop_returned, terminal, retained;
    BOOL leases_rechecked, retention_reserved, raw_launch_release_attempted;
    BOOL root_terminal_memory_observed;
    SIZE_T root_terminal_peak_working, root_terminal_peak_commit;
} G2EntryDispatch;

static BOOL g2_entry_make_y(G2EntryDispatch *dispatch)
{
    HANDLE token = NULL, isolated = NULL, prior = NULL;
    TOKEN_PRIVILEGES requested = {0};
    BOOL switched = FALSE, ok = FALSE, tail = C.tail;

    dispatch->job = hold((HANDLE)(UINT_PTR)CALL(O_JOB_CREATE, 0, 0, CreateJobObjectW(NULL, NULL)), "entry_full_Y");
    if (!dispatch->job || !CALL(O_TOKEN_OPEN, 0, 0, OpenProcessToken((HANDLE)(LONG_PTR)-1,
                                 TOKEN_QUERY | TOKEN_DUPLICATE, &token)))
        return fail("ENTRY_Y_OR_QUOTA_TOKEN", C.last_error);
    hold(token, "entry_Y_primary_query_duplicate");
    if (CALL(G2_ENTRY_THREAD_TOKEN_QUERY, 0, 0, OpenThreadToken((HANDLE)(LONG_PTR)-2, TOKEN_QUERY, TRUE, &prior)) ||
        C.last_error != ERROR_NO_TOKEN) {
        if (prior)
            hold(prior, "unexpected_entry_thread_token");
        goto restore;
    }
    if (!CALL(O_TOKEN_DUP, 0, 0, DuplicateTokenEx(token, TOKEN_ADJUST_PRIVILEGES | TOKEN_QUERY | TOKEN_IMPERSONATE,
                                  NULL, SecurityImpersonation, TokenImpersonation, &isolated)))
        goto restore;
    hold(isolated, "entry_Y_scoped_quota_token");
    requested.PrivilegeCount = 1;
    requested.Privileges[0].Attributes = SE_PRIVILEGE_ENABLED;
    if (!CALL(O_LOOKUP, sizeof(LUID), 0, LookupPrivilegeValueW(NULL, SE_INC_BASE_PRIORITY_NAME,
                                             &requested.Privileges[0].Luid)))
        goto restore;
    if (!CALL(O_PRIVILEGE, 0, 0, AdjustTokenPrivileges(isolated, FALSE, &requested, 0, NULL, NULL)) ||
        C.last_error != ERROR_SUCCESS)
        goto restore;
    switched = (BOOL)CALL(O_IMPERSONATE, 0, 0, SetThreadToken(NULL, isolated));
    if (!switched)
        goto restore;
    dispatch->job_limits.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_WORKINGSET |
        JOB_OBJECT_LIMIT_ACTIVE_PROCESS | JOB_OBJECT_LIMIT_PROCESS_MEMORY | JOB_OBJECT_LIMIT_JOB_MEMORY;
    dispatch->job_limits.BasicLimitInformation.ActiveProcessLimit = G2_ENTRY_Y_ACTIVE_LIMIT;
    dispatch->job_limits.BasicLimitInformation.MinimumWorkingSetSize = G2_ENTRY_Y_WS_MIN;
    dispatch->job_limits.BasicLimitInformation.MaximumWorkingSetSize = G2_ENTRY_Y_WS_MAX;
    dispatch->job_limits.ProcessMemoryLimit = G2_ENTRY_Y_PROCESS_COMMIT;
    dispatch->job_limits.JobMemoryLimit = G2_ENTRY_Y_TREE_COMMIT;
    ok = CALL(O_JOB_SET, 0, 0, SetInformationJobObject(dispatch->job, JobObjectExtendedLimitInformation,
                               &dispatch->job_limits, sizeof(dispatch->job_limits))) != 0;
restore:
    C.tail = TRUE;
    if (switched && !CALL(O_REVERT, 0, 0, RevertToSelf())) {
        C.uncertain = TRUE;
        ok = FALSE;
    }
    if (!close_held(prior) || !close_held(isolated) || !close_held(token))
        ok = FALSE;
    C.tail = tail;
    return ok ? TRUE : fail("ENTRY_Y_LIMITS_OR_PRIVILEGE_RESTORE", C.last_error);
}

static BOOL g2_entry_prepare_root_ack_reader(G2EntryDispatch *dispatch)
{
    if (!entry_ack_reader || dispatch->input_reader)
        return fail("ENTRY_ROOT_ACK_READER_REQUIRED", 0);
    return g2_root_birth_query_grant(entry_ack_reader, FILE_GENERIC_READ,
                                    &dispatch->input_reader, "entry_Root_ack_reader_launch_copy");
}

static BOOL g2_entry_release_raw_launch_once(G2EntryDispatch *dispatch)
{
    if (dispatch->keeper.grants_closed)
        return TRUE;
    if (dispatch->raw_launch_release_attempted)
        return FALSE;
    dispatch->raw_launch_release_attempted = TRUE;
    return g2_keeper_close_launch_grants(&dispatch->keeper);
}

static BOOL g2_entry_close_launch(G2EntryDispatch *dispatch, const G2RootSourceGrant *source)
{
    size_t index;
    if (!g2_close_root_birth_preparation(&dispatch->birth) || !g2_entry_release_raw_launch_once(dispatch) ||
        !close_held(dispatch->input_reader) || !close_held(source->metadata) || !close_held(source->mapping)) return FALSE;
    for (index = 15; index < _countof(dispatch->birth.inherited); ++index)
        if (!close_held(dispatch->birth.inherited[index])) return FALSE;
    return TRUE;
}

static BOOL g2_entry_wait_root(G2EntryDispatch *dispatch, double work_deadline)
{
    double current;
    while ((current = now()) < work_deadline) {
        double left = (work_deadline - current) * 1000.0;
        DWORD wait = (DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(dispatch->birth.process,
                                                  (DWORD)(left > 1000.0 ? 1000.0 : left)));
        if (C.issue[0] || C.uncertain || (wait != WAIT_OBJECT_0 && wait != WAIT_TIMEOUT))
            return fail("ENTRY_ORIGINAL_ROOT_WAIT_UNKNOWN", C.last_error);
        if (wait == WAIT_OBJECT_0)
            return TRUE;
    }
    return fail("ENTRY_ORIGINAL_ROOT_WORK_DEADLINE", WAIT_TIMEOUT);
}

static BOOL g2_entry_observe_terminal(G2EntryDispatch *dispatch)
{
    DWORD length = 0;
    dispatch->terminal = g2_keeper_terminal_domain(&dispatch->keeper) &&
        CALL(O_JOB_QUERY, sizeof(dispatch->final_y), 0, QueryInformationJobObject(dispatch->job,
             JobObjectBasicAndIoAccountingInformation, &dispatch->final_y, sizeof(dispatch->final_y), &length)) &&
        length == sizeof(dispatch->final_y) && dispatch->final_y.BasicInfo.ActiveProcesses == 0;
    return dispatch->terminal;
}

static BOOL g2_entry_stop_once(G2EntryDispatch *dispatch)
{
    double left;
    if (dispatch->stop_issued || !dispatch->job)
        return FALSE;
    dispatch->stop_returned = (BOOL)CALL(O_JOB_STOP, 0, 0, (dispatch->stop_issued = TRUE,
                                      TerminateJobObject(dispatch->job, G2_ENTRY_STOP_EXIT)));
    if (!dispatch->birth.create_returned || !dispatch->birth.process)
        return FALSE;
    left = (C.deadline - now()) * 1000.0;
    if (CALL(O_WAIT, 0, 0, WaitForSingleObject(dispatch->birth.process,
                          left <= 0.0 ? 0 : (DWORD)(left > 5000.0 ? 5000.0 : left))) != WAIT_OBJECT_0)
        return FALSE;
    return g2_entry_observe_terminal(dispatch);
}

static BOOL g2_entry_recheck_leases(G2EntryDispatch *dispatch, const Pin *issuer, const Pin *plan)
{
    size_t index;
    if (!same_file_end(dispatch->claim.original, &dispatch->claim.identity) ||
        !same_file_end(issuer->handle, &issuer->identity) || !same_file_end(plan->handle, &plan->identity))
        return FALSE;
    for (index = 0; index < C.pin_count; ++index)
        if (!same_file_end(C.pins[index].handle, &C.pins[index].identity))
            return FALSE;
    dispatch->leases_rechecked = TRUE;
    return TRUE;
}

static BOOL g2_entry_finish_terminal_custody(G2EntryDispatch *dispatch,
                                              const Pin *issuer, const Pin *plan)
{
    BOOL leases, sealed;

    if (!dispatch->terminal || !g2_entry_release_raw_launch_once(dispatch)) {
        dispatch->retained = TRUE;
        return fail("ENTRY_TERMINAL_LAUNCH_GRANTS_UNCONFIRMED", 0);
    }
    if(dispatch->issuer_raw_reader) {
        if(!close_held(dispatch->issuer_raw_reader)) {
            dispatch->retained=TRUE;
            return fail("ENTRY_OFFER_READER_CLOSE_UNKNOWN",C.last_error);
        }
        dispatch->issuer_raw_reader=NULL;
    }
    leases = g2_entry_recheck_leases(dispatch, issuer, plan);
    sealed = g2_keeper_finish(&dispatch->keeper);
    if (!leases || !sealed) {
        dispatch->retained = TRUE;
        return fail("ENTRY_TERMINAL_SEAL_INCOMPLETE", 0);
    }
    return TRUE;
}

static BOOL g2_entry_observe_root_terminal_memory(G2EntryDispatch *dispatch)
{
    PROCESS_MEMORY_COUNTERS_EX memory = {0};
    if (!dispatch->terminal || !dispatch->birth.process ||
        dispatch->birth.process != dispatch->keeper.root || !dispatch->keeper.root_exited)
        return FALSE;
    memory.cb = sizeof(memory);
    if (!CALL(O_MEMORY, sizeof(memory), 0, K32GetProcessMemoryInfo(dispatch->birth.process,
              (PROCESS_MEMORY_COUNTERS *)&memory, sizeof(memory))) ||
        !memory.PeakWorkingSetSize || !memory.PeakPagefileUsage)
        return FALSE;
    dispatch->root_terminal_peak_working = memory.PeakWorkingSetSize;
    dispatch->root_terminal_peak_commit = memory.PeakPagefileUsage;
    dispatch->root_terminal_memory_observed = TRUE;
    return TRUE;
}

static BOOL g2_entry_check_original_issuer(HANDLE issuer_process, DWORD issuer_pid,
                                           uint64_t issuer_created)
{
    FILETIME born = {0}, exited = {0}, kernel = {0}, user = {0};
    DWORD status;
    if (!issuer_process || issuer_process == INVALID_HANDLE_VALUE || !issuer_pid || !issuer_created ||
        (DWORD)CALL(O_PID, sizeof(DWORD), 0, GetProcessId(issuer_process)) != issuer_pid ||
        !CALL(O_TIMES, 32, 0, GetProcessTimes(issuer_process, &born, &exited, &kernel, &user)) ||
        ft64(born) != issuer_created)
        return fail("ENTRY_ISSUER_ORIGINAL_IDENTITY_UNCONFIRMED", C.last_error);
    if (ft64(exited))
        return fail("ENTRY_ISSUER_ORIGINAL_TERMINAL", 0);
    status = (DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(issuer_process, 0));
    if (status == WAIT_OBJECT_0)
        return fail("ENTRY_ISSUER_ORIGINAL_TERMINAL", 0);
    if (status != WAIT_TIMEOUT)
        return fail("ENTRY_ISSUER_WAIT_UNCONFIRMED", C.last_error);
    return TRUE;
}

/* Keep a separate file object, so its read offset is not shared with the
   guard or the append writer. Issuer retains the original creator handle. */
static BOOL g2_entry_prepare_issuer_reader(G2EntryDispatch *dispatch)
{
    const Sink *lane=&dispatch->lanes[0];
    if(dispatch->issuer_raw_reader || !dispatch->keeper.prebirth_ready ||
       !lane->guard || !lane->writer || !lane->locked || lane->cap<128U)
        return fail("ENTRY_OFFER_READER_SCOPE",0);
    dispatch->issuer_raw_reader=open_file(lane->path,FILE_GENERIC_READ,
        FILE_SHARE_READ|FILE_SHARE_WRITE,OPEN_EXISTING,FALSE,FALSE,NULL);
    if(!dispatch->issuer_raw_reader ||
       !file_identity(dispatch->issuer_raw_reader,lane->path,&dispatch->issuer_raw_initial,FALSE) ||
       dispatch->issuer_raw_initial.bytes || dispatch->issuer_raw_initial.links!=1 ||
       memcmp(dispatch->issuer_raw_initial.id,lane->initial.id,sizeof(lane->initial.id)))
        return fail("ENTRY_OFFER_READER_ORIGINAL_OBJECT",C.last_error);
    return TRUE;
}

static BOOL g2_entry_emit_root_offer(G2EntryDispatch *dispatch,DWORD issuer_pid,const char *manifest)
{
    G2EntryRootOffer offer={0};
    char frame[G2_ENTRY_ROOT_OFFER_MAX];
    HANDLE output;
    ULONG sender=0;
    DWORD mode=0;
    int n;
    BOOL written;
    if(dispatch->root_offer_issued || !dispatch->birth.verified || dispatch->birth.resume_issued ||
       dispatch->birth.process!=dispatch->keeper.root || !dispatch->keeper.root_bound ||
       !dispatch->issuer_raw_reader || !valid_digest(manifest) || C.tail || C.issue[0] || C.uncertain)
        return fail("ENTRY_ROOT_OFFER_SCOPE",0);

    if(!same_file_end(dispatch->issuer_raw_reader,&dispatch->issuer_raw_initial))
        return FALSE;
    output=(HANDLE)(UINT_PTR)CALL(G2_ENTRY_OFFER_STDOUT,0,0,GetStdHandle(STD_OUTPUT_HANDLE));
    if(!output || output==INVALID_HANDLE_VALUE ||
       (DWORD)CALL(G2_ENTRY_OFFER_FILE_TYPE,0,0,GetFileType(output))!=FILE_TYPE_PIPE ||
       !CALL(G2_ENTRY_OFFER_PIPE_MODE,sizeof(mode),0,GetNamedPipeHandleStateW(output,&mode,NULL,NULL,NULL,NULL,0)) ||
       !(mode&PIPE_NOWAIT) ||
       !CALL(G2_ENTRY_OFFER_SERVER_PID,sizeof(sender),0,GetNamedPipeServerProcessId(output,&sender)) ||
       sender!=issuer_pid || C.issue[0] || C.uncertain)
        return fail("ENTRY_ROOT_OFFER_ISSUER_STATUS_ENDPOINT",C.last_error);

    offer.entry_pid=C.self.pid;
    offer.entry_created=C.self.created;
    offer.root_pid=dispatch->keeper.root_pid;
    offer.root_created=dispatch->keeper.root_created;
    offer.entry_root_process=(uint64_t)(UINT_PTR)dispatch->birth.process;
    offer.entry_raw_reader=(uint64_t)(UINT_PTR)dispatch->issuer_raw_reader;
    strcpy_s(offer.manifest,sizeof(offer.manifest),manifest);
    identity_text(dispatch->issuer_raw_initial.id,offer.raw_file_id);
    n=g2_root_offer_encode(&offer,frame);
    if(n<=0)return fail("ENTRY_ROOT_OFFER_WIDTH",0);
    written=(BOOL)CALL_IO_H(O_WRITE,0,(DWORD)n,output,
                      (dispatch->root_offer_issued=TRUE,
                       WriteFile(output,frame,(DWORD)n,&dispatch->root_offer_written,NULL)),
                      dispatch->root_offer_written);
    if(!written || dispatch->root_offer_written!=(DWORD)n || C.issue[0] || C.uncertain) {
        if(dispatch->root_offer_issued)C.uncertain=TRUE;
        return fail("ENTRY_ROOT_OFFER_WRITE_UNCONFIRMED",C.last_error);
    }
    C.returned_writes+=dispatch->root_offer_written;
    dispatch->root_offer_committed=TRUE;
    return TRUE;
}

static BOOL g2_dispatch_protected_entry(G2EntryDispatch *dispatch, const wchar_t *root_dir,
        const char *root_dir_id, const wchar_t *input_dir, const DWORD caps[G2_KEEPER_LANES],
        const wchar_t *root_image, const wchar_t *manifest, const char *root_sha,
        const char *manifest_sha, const char *plan_sha, const char *s_sha,
        const Pin *issuer, const Pin *plan, const G2RootSourceGrant *source, const G2RootSourceGrant *parent_source, G2FormalProviders *providers, double work_deadline,
        HANDLE issuer_process, DWORD issuer_pid, uint64_t issuer_created)
{
    BOOL observed = FALSE, custody_finished, memory_observed;
    if (!C.self_role_verified || !C.ordinary || C.uncertain || !issuer->handle || !plan->handle ||
        !source->metadata || !source->mapping || !parent_source || !parent_source->metadata || !parent_source->mapping || !valid_digest(s_sha) ||
        !valid_digest(root_sha) || !valid_digest(manifest_sha) || !valid_digest(plan_sha) ||
        work_deadline <= now() || work_deadline >= C.deadline || !C.tail_cap || !C.native_tail_cap)
        return fail("ENTRY_FORMAL_DISPATCH_PRECONDITIONS", 0);

    if (!g2_entry_check_original_issuer(issuer_process, issuer_pid, issuer_created))
        return FALSE;

    if (!create_descriptor() || !g2_pin_entry_slot(&dispatch->slot, root_dir, root_dir_id, TRUE) ||
        !g2_entry_make_y(dispatch) || C.uncertain || !g2_entry_prepare_root_ack_reader(dispatch) ||
        !g2_keeper_prepare_protected(&dispatch->keeper, dispatch->lanes, root_dir, input_dir,
                                    caps, manifest_sha, dispatch->job) ||
        !g2_entry_prepare_issuer_reader(dispatch) ||
        !g2_prepare_root_birth(&dispatch->birth, &dispatch->keeper, source, parent_source, providers, dispatch->input_reader,
                               root_image, manifest, &dispatch->job_limits) ||
        now() >= work_deadline)
        goto finish;

    /* Hold one selected/native operation for emergency resident custody. */
    --C.tail_cap;
    --C.native_tail_cap;
    dispatch->retention_reserved = TRUE;
    if (!g2_entry_check_original_issuer(issuer_process, issuer_pid, issuer_created) ||
        !g2_commit_entry_claim(&dispatch->claim, &dispatch->slot, &dispatch->birth, plan_sha, manifest_sha) ||
        now() >= work_deadline || !g2_create_root_with_entry_claim(&dispatch->birth, &dispatch->claim, CODE_PATH) ||
        !g2_verify_suspended_root(&dispatch->birth, &dispatch->keeper, TRUE, SECURITY_MANDATORY_HIGH_RID,
                                  G2_ENTRY_Y_WS_MIN, G2_ENTRY_Y_WS_MAX) ||
        !g2_entry_close_launch(dispatch, source) ||
        !g2_entry_check_original_issuer(issuer_process, issuer_pid, issuer_created) || now() >= work_deadline ||
        !g2_entry_emit_root_offer(dispatch,issuer_pid,manifest_sha) ||
        !g2_entry_check_original_issuer(issuer_process, issuer_pid, issuer_created) || now() >= work_deadline ||
        !g2_resume_verified_root(&dispatch->birth, &dispatch->keeper))
        goto finish;
    observed = g2_entry_wait_root(dispatch, work_deadline);

finish:
    C.tail = TRUE;
    if (!dispatch->birth.create_issued) {
        if (dispatch->birth.attributes_live)
            g2_close_root_birth_preparation(&dispatch->birth);
        return FALSE;
    }
    observed = observed && g2_entry_observe_terminal(dispatch);
    if (!dispatch->terminal)
        observed = g2_entry_stop_once(dispatch);
    if (!dispatch->terminal) {
        dispatch->retained = TRUE;
        return fail("ENTRY_ORIGINAL_OR_Y_TERMINAL_UNKNOWN", 0);
    }
    custody_finished = g2_entry_finish_terminal_custody(dispatch, issuer, plan);
    memory_observed = g2_entry_observe_root_terminal_memory(dispatch);
    if (!memory_observed)
        (void)fail("ENTRY_ORIGINAL_ROOT_TERMINAL_MEMORY_UNKNOWN", C.last_error);
    if (!custody_finished || !memory_observed)
        return FALSE;
    if (!g2_entry_check_original_issuer(issuer_process, issuer_pid, issuer_created))
        return FALSE;
    if (!observed || dispatch->stop_issued || dispatch->keeper.root_exit != 0 ||
        dispatch->final_y.BasicInfo.TotalProcesses != G2_ENTRY_Y_ACTIVE_LIMIT || C.issue[0] || C.uncertain)
        return fail("ENTRY_EXPECTED_SIX_TERMINAL_ROLES", 0);
    return g2_keeper_join_claimed_receipts(&dispatch->keeper, root_sha, s_sha, &dispatch->receipts);
}

#endif
