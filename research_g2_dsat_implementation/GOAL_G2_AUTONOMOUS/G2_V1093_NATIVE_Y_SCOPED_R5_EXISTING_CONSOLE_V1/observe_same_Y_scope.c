#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdio.h>
#include <string.h>

#define G2_ENTRY_Y_ACTIVE_LIMIT 6U
#define G2_ENTRY_Y_WS_MIN 204800U
#define G2_ENTRY_Y_WS_MAX 67108864U
#define G2_ENTRY_Y_PROCESS_COMMIT 134217728U
#define G2_ENTRY_Y_TREE_COMMIT 805306368U

typedef enum { O_JOB_CREATE, O_TOKEN_OPEN, G2_ENTRY_THREAD_TOKEN_QUERY, O_TOKEN_DUP, O_LOOKUP,
               O_PRIVILEGE, O_IMPERSONATE, O_JOB_SET, O_REVERT, CALL_COUNT } Op;
typedef struct { HANDLE job; JOBOBJECT_EXTENDED_LIMIT_INFORMATION job_limits; } G2EntryDispatch;
static struct { DWORD last_error; BOOL tail, uncertain; } C;
static UINT_PTR call_result;
static UINT call_counts[CALL_COUNT], shown_failures, handles_held, handles_closed;
static char const *issue;
static BOOL scoped_set, scoped_reverted;
static BOOL baseline_applied, plain_returned, plain_unchanged;
static DWORD plain_error, scoped_set_error;

static UINT_PTR observe_call(Op op, UINT_PTR value, DWORD error)
{
    ++call_counts[op];
    C.last_error = error;
    if(op == O_JOB_SET) {
        scoped_set = value != 0;
        scoped_set_error = error;
    }
    if(op == O_REVERT) scoped_reverted = value != 0;
    return value;
}
#define CALL(op,read_bytes,write_bytes,call) \
    (SetLastError(ERROR_SUCCESS), call_result = (UINT_PTR)(call), observe_call(op,call_result,GetLastError()))

static HANDLE hold(HANDLE handle, const char *label)
{
    (void)label;
    if(handle) ++handles_held;
    return handle;
}
static BOOL close_held(HANDLE handle)
{
    if(!handle) return TRUE;
    if(!CloseHandle(handle)) return FALSE;
    ++handles_closed;
    return TRUE;
}
static BOOL fail(const char *label, DWORD error)
{
    ++shown_failures;
    issue = label;
    (void)error;
    return FALSE;
}

static BOOL job_settings(HANDLE job, JOBOBJECT_EXTENDED_LIMIT_INFORMATION *settings)
{
    JOBOBJECT_BASIC_ACCOUNTING_INFORMATION accounting = {0};
    ZeroMemory(settings,sizeof(*settings));
    return QueryInformationJobObject(job,JobObjectExtendedLimitInformation,settings,sizeof(*settings),NULL) &&
           QueryInformationJobObject(job,JobObjectBasicAccountingInformation,&accounting,sizeof(accounting),NULL) &&
           accounting.TotalProcesses == 0 && accounting.ActiveProcesses == 0;
}

static BOOL expected_fields(const JOBOBJECT_EXTENDED_LIMIT_INFORMATION *obs,
                            const JOBOBJECT_EXTENDED_LIMIT_INFORMATION *expected)
{
    return obs->BasicLimitInformation.LimitFlags == expected->BasicLimitInformation.LimitFlags &&
           obs->BasicLimitInformation.ActiveProcessLimit == expected->BasicLimitInformation.ActiveProcessLimit &&
           obs->BasicLimitInformation.MinimumWorkingSetSize == expected->BasicLimitInformation.MinimumWorkingSetSize &&
           obs->BasicLimitInformation.MaximumWorkingSetSize == expected->BasicLimitInformation.MaximumWorkingSetSize &&
           obs->ProcessMemoryLimit == expected->ProcessMemoryLimit && obs->JobMemoryLimit == expected->JobMemoryLimit;
}

static HANDLE create_comparison_job(LPSECURITY_ATTRIBUTES attributes, LPCWSTR name)
{
    HANDLE job = CreateJobObjectW(attributes,name);
    JOBOBJECT_EXTENDED_LIMIT_INFORMATION baseline = {0}, changed = {0}, actual;
    if(!job) return NULL;
    baseline.BasicLimitInformation.LimitFlags =
        JOB_OBJECT_LIMIT_ACTIVE_PROCESS | JOB_OBJECT_LIMIT_PROCESS_MEMORY | JOB_OBJECT_LIMIT_JOB_MEMORY;
    baseline.BasicLimitInformation.ActiveProcessLimit = G2_ENTRY_Y_ACTIVE_LIMIT;
    baseline.ProcessMemoryLimit = G2_ENTRY_Y_PROCESS_COMMIT;
    baseline.JobMemoryLimit = G2_ENTRY_Y_TREE_COMMIT;
    baseline_applied = SetInformationJobObject(job,JobObjectExtendedLimitInformation,&baseline,sizeof(baseline)) &&
                       job_settings(job,&actual) && expected_fields(&actual,&baseline);
    if(!baseline_applied) return job;

    changed = baseline;
    changed.BasicLimitInformation.LimitFlags |= JOB_OBJECT_LIMIT_WORKINGSET;
    changed.BasicLimitInformation.MinimumWorkingSetSize = G2_ENTRY_Y_WS_MIN;
    changed.BasicLimitInformation.MaximumWorkingSetSize = G2_ENTRY_Y_WS_MAX;
    SetLastError(ERROR_SUCCESS);
    plain_returned = SetInformationJobObject(job,JobObjectExtendedLimitInformation,&changed,sizeof(changed));
    plain_error = GetLastError();
    plain_unchanged = job_settings(job,&actual) && expected_fields(&actual,&baseline);
    return job;
}
#define CreateJobObjectW create_comparison_job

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

#undef CreateJobObjectW

static BOOL privilege_attributes(HANDLE token, DWORD *attrs)
{
    union { BYTE bytes[8192]; TOKEN_PRIVILEGES aligned; } buf = {0};
    DWORD size = 0;
    const DWORD offset = (DWORD)FIELD_OFFSET(TOKEN_PRIVILEGES,Privileges);
    LUID luid;
    if(!LookupPrivilegeValueW(NULL,SE_INC_BASE_PRIORITY_NAME,&luid) ||
       !GetTokenInformation(token,TokenPrivileges,buf.bytes,sizeof(buf.bytes),&size) ||
       size < offset || buf.aligned.PrivilegeCount > (size - offset)/sizeof(LUID_AND_ATTRIBUTES))
        return FALSE;
    for(DWORD i=0;i<buf.aligned.PrivilegeCount;++i) {
        const LUID_AND_ATTRIBUTES *p = &buf.aligned.Privileges[i];
        if(p->Luid.HighPart == luid.HighPart && p->Luid.LowPart == luid.LowPart) {
            *attrs = p->Attributes;
            return TRUE;
        }
    }
    return FALSE;
}

static BOOL thread_clear(void)
{
    HANDLE token;
    if(OpenThreadToken(GetCurrentThread(),TOKEN_QUERY,TRUE,&token)) {
        CloseHandle(token);
        return FALSE;
    }
    return GetLastError() == ERROR_NO_TOKEN;
}

int main(void)
{
    HANDLE primary = NULL;
    DWORD attrs_before = 0, attrs_after = 0, used = 0, job_error = 0;
    TOKEN_ELEVATION elevated = {0};
    BOOL in_job = TRUE;
    G2EntryDispatch dispatch = {0};
    JOBOBJECT_EXTENDED_LIMIT_INFORMATION actual = {0};
    BOOL exact_result = FALSE, restored, primary_same, primary_close, job_closed;

    if(!OpenProcessToken(GetCurrentProcess(),TOKEN_QUERY,&primary) ||
       !GetTokenInformation(primary,TokenElevation,&elevated,sizeof(elevated),&used) ||
       !elevated.TokenIsElevated || !IsProcessInJob(GetCurrentProcess(),NULL,&in_job) || in_job ||
       !thread_clear() || !privilege_attributes(primary,&attrs_before) || (attrs_before & SE_PRIVILEGE_ENABLED)) {
        if(primary) CloseHandle(primary);
        puts("{\"state\":\"V1093_EXPECTED_SCOPED_ADMIN_HOST_REQUIRED\",\"job_created\":false,\"formal_native_starts\":0}");
        return 2;
    }

    BOOL returned = g2_entry_make_y(&dispatch);
    job_error = C.last_error;
    restored = thread_clear();
    primary_same = privilege_attributes(primary,&attrs_after) && attrs_after == attrs_before;
    primary_close = CloseHandle(primary);
    if(dispatch.job) exact_result = job_settings(dispatch.job,&actual) && expected_fields(&actual,&dispatch.job_limits);
    job_closed = close_held(dispatch.job);
    BOOL acceptable = baseline_applied && !plain_returned && plain_error == ERROR_PRIVILEGE_NOT_HELD &&
                      plain_unchanged && returned && scoped_set && scoped_reverted && !C.uncertain &&
                      restored && primary_same && primary_close && exact_result && job_closed &&
                      handles_held == handles_closed && shown_failures == 0;
    printf("{\"state\":\"%s\",\"pid\":%lu,\"baseline_applied\":%u,\"plain_returned\":%u,\"plain_error\":%lu,"
           "\"plain_baseline_unchanged\":%u,\"scoped_set\":%u,\"scoped_returned\":%u,\"scoped_set_error\":%lu,"
           "\"scoped_set_calls\":%u,\"routine_final_error\":%lu,"
           "\"scoped_matching_readback_on_empty_original\":%u,\"restored\":%u,\"primary_privilege_attributes_unchanged\":%u,"
           "\"primary_token_query_closed\":%u,\"original_job_closed\":%u,\"held\":%u,\"closed\":%u,"
           "\"actual\":{\"flags\":%lu,\"active_limit\":%lu,\"working_set_min\":%llu,\"working_set_max\":%llu,"
           "\"process_commit\":%llu,\"job_commit\":%llu},\"issue\":\"%s\",\"child_starts\":0,\"formal_native_starts\":0}\n",
           acceptable ? "PASS_V1093_SAME_Y_JOB_SCOPED_WORKING_SET_SETTINGS_ONLY" : "UNKNOWN_NO_RETRY",
           GetCurrentProcessId(), (unsigned)baseline_applied, (unsigned)plain_returned, plain_error,
           (unsigned)plain_unchanged, (unsigned)scoped_set, (unsigned)returned, scoped_set_error,
           call_counts[O_JOB_SET], job_error,
           (unsigned)exact_result, (unsigned)restored, (unsigned)primary_same, (unsigned)primary_close,
           (unsigned)job_closed, handles_held, handles_closed, actual.BasicLimitInformation.LimitFlags,
           actual.BasicLimitInformation.ActiveProcessLimit,
           (unsigned long long)actual.BasicLimitInformation.MinimumWorkingSetSize,
           (unsigned long long)actual.BasicLimitInformation.MaximumWorkingSetSize,
           (unsigned long long)actual.ProcessMemoryLimit, (unsigned long long)actual.JobMemoryLimit, issue ? issue : "");
    return acceptable && fflush(stdout) == 0 ? 0 : 2;
}
