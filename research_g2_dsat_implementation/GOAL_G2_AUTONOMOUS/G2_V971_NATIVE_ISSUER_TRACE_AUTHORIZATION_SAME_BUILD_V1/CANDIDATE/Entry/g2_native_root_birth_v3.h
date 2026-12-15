#ifndef G2_NATIVE_ROOT_BIRTH_V3_H
#define G2_NATIVE_ROOT_BIRTH_V3_H

#include "g2_native_external_raw_keeper_v1.h"
#include "g2_root_source_grant_v1.h"

#define G2_ROOT_BIRTH_HANDLES (19U + 2U * G2_FORMAL_PROVIDER_COUNT)
#define G2_ROOT_BIRTH_CREATE ((Op)(O_LAST + 60))
#define G2_ROOT_BIRTH_THREAD_PROCESS ((Op)(O_LAST + 61))

typedef struct {
    HANDLE job, parent_query, job_query;
    HANDLE inherited[G2_ROOT_BIRTH_HANDLES];
    STARTUPINFOEXW startup;
    JOBOBJECT_EXTENDED_LIMIT_INFORMATION expected_limits;
    wchar_t image[PATH_CAP];
    wchar_t command[4096];
    PROCESS_INFORMATION raw_slots;
    HANDLE process, main_thread;
    DWORD create_error, integrity, token_type, token_elevation;
    WorkingSetWitness working_set;
    BOOL attributes_live, attributes_delete_issued;
    BOOL prepared, create_issued, create_result_known, create_returned, verified;
    BOOL resume_issued, resume_verified;
} G2RootBirth;

/* Issuer must retain original full-file guards through the complete child tree.
   This consumes each local narrow grant only after its inheritable replacement is known. */
static BOOL g2_root_birth_move_providers(G2FormalProviders *providers, HANDLE *out)
{
    HANDLE self = (HANDLE)(LONG_PTR)-1;
    size_t i;
    if (!providers || !out) return fail("ROOT_PROVIDER_MOVE_ARGUMENTS", 0);
    for (i = 0; i < _countof(providers->handles); ++i) {
        HANDLE from = providers->handles[i];
        DWORD flags = 0;
        BOOL ok;
        out[i] = NULL;
        if (!from || C.live >= C.handle_cap) return fail("ROOT_PROVIDER_MOVE_RESERVATION", 0);
        ok = (BOOL)CALL(O_DUPLICATE_HANDLE, 0, 0,
             DuplicateHandle(self, from, self, &out[i],
                             i % 2 ? SECTION_MAP_READ : G2_SOURCE_OBSERVER_ACCESS, TRUE, 0));
        if (out[i]) hold(out[i], "root_provider_moved_launch_grant");
        if (!ok || !out[i]) { C.uncertain = TRUE; return fail("ROOT_PROVIDER_MOVE_DUPLICATE", C.last_error); }
        if (!CALL(O_HANDLE_INFO, sizeof(flags), 0, GetHandleInformation(out[i], &flags)) ||
            (flags & (HANDLE_FLAG_INHERIT | HANDLE_FLAG_PROTECT_FROM_CLOSE)) != HANDLE_FLAG_INHERIT) {
            C.uncertain = TRUE; return fail("ROOT_PROVIDER_MOVE_FLAGS", C.last_error);
        }
        if (!g2_entry_pending_close(from)) return FALSE;
        providers->handles[i] = NULL;
    }
    return TRUE;
}

static BOOL g2_root_birth_query_grant(HANDLE from, DWORD access, HANDLE *to, const char *kind)
{
    HANDLE result = NULL;
    if (!CALL(O_DUPLICATE_HANDLE, 0, 0, DuplicateHandle((HANDLE)(LONG_PTR)-1, from,
              (HANDLE)(LONG_PTR)-1, &result, access, TRUE, 0)))
        return fail("ROOT_BIRTH_QUERY_GRANT", C.last_error);
    *to = hold(result, kind);
    return *to != NULL && !C.uncertain;
}

/* Make an inheritable copy while keeping the incoming read end guarded. */
static BOOL g2_root_birth_receipt_copy(HANDLE from,HANDLE *to)
{
    BOOL ok; *to=NULL;
    if(!from || C.live>=C.handle_cap)return fail("ROOT_BIRTH_RECEIPT_RESERVATION",0);
    ok=(BOOL)CALL(O_DUPLICATE_HANDLE,0,0,DuplicateHandle((HANDLE)(LONG_PTR)-1,from,
        (HANDLE)(LONG_PTR)-1,to,0,TRUE,DUPLICATE_SAME_ACCESS));
    if(*to)hold(*to,"entry_receipt_reader_launch_copy");
    if(!ok || !*to || C.uncertain){C.uncertain=TRUE;return fail("ROOT_BIRTH_RECEIPT_DUPLICATE_UNKNOWN",C.last_error);}
    return TRUE;
}

static BOOL g2_root_birth_job_matches(HANDLE job, const JOBOBJECT_EXTENDED_LIMIT_INFORMATION *expected,
                                     DWORD active, DWORD pid)
{
    JOBOBJECT_EXTENDED_LIMIT_INFORMATION limits = {0};
    JOBOBJECT_BASIC_ACCOUNTING_INFORMATION account = {0};
    struct { DWORD assigned, count; ULONG_PTR pids[6]; } list = {0};
    DWORD length = 0;

    if (!CALL(O_JOB_QUERY, sizeof(limits), 0, QueryInformationJobObject(job,
              JobObjectExtendedLimitInformation, &limits, sizeof(limits), &length)) ||
        length != sizeof(limits) ||
        limits.BasicLimitInformation.LimitFlags != expected->BasicLimitInformation.LimitFlags ||
        limits.BasicLimitInformation.ActiveProcessLimit != expected->BasicLimitInformation.ActiveProcessLimit ||
        limits.BasicLimitInformation.MinimumWorkingSetSize != expected->BasicLimitInformation.MinimumWorkingSetSize ||
        limits.BasicLimitInformation.MaximumWorkingSetSize != expected->BasicLimitInformation.MaximumWorkingSetSize ||
        limits.ProcessMemoryLimit != expected->ProcessMemoryLimit || limits.JobMemoryLimit != expected->JobMemoryLimit)
        return fail("ROOT_BIRTH_EXACT_JOB_LIMITS", C.last_error);
    length = 0;
    if (!CALL(O_JOB_QUERY, sizeof(account), 0, QueryInformationJobObject(job,
              JobObjectBasicAccountingInformation, &account, sizeof(account), &length)) ||
        length != sizeof(account) || account.TotalProcesses != active || account.ActiveProcesses != active)
        return fail("ROOT_BIRTH_JOB_ACCOUNT", C.last_error);
    length = 0;
    if (!CALL(O_JOB_QUERY, sizeof(list), 0, QueryInformationJobObject(job,
              JobObjectBasicProcessIdList, &list, sizeof(list), &length)) ||
        length < sizeof(DWORD) * 2 + active * sizeof(ULONG_PTR) || length > sizeof(list) ||
        list.assigned != active || list.count != active || (active && list.pids[0] != pid))
        return fail("ROOT_BIRTH_JOB_PID_LIST", C.last_error);
    return TRUE;
}

static BOOL g2_root_birth_vector(const G2RootBirth *birth)
{
    size_t index, prior;
    for (index = 0; index < _countof(birth->inherited); ++index) {
        HANDLE current = birth->inherited[index];
        DWORD flags = 0;
        if (!current || current == INVALID_HANDLE_VALUE || current == birth->job)
            return fail("ROOT_BIRTH_INHERITANCE_SCOPE", 0);
        for (prior = 0; prior < index; ++prior)
            if (birth->inherited[prior] == current)
                return fail("ROOT_BIRTH_INHERITANCE_ALIAS", 0);
        if (!CALL(O_HANDLE_INFO, sizeof(flags), 0, GetHandleInformation(current, &flags)) ||
            (flags & (HANDLE_FLAG_INHERIT | HANDLE_FLAG_PROTECT_FROM_CLOSE)) != HANDLE_FLAG_INHERIT)
            return fail("ROOT_BIRTH_INHERITANCE_FLAGS", C.last_error);
    }
    return TRUE;
}

static BOOL g2_prepare_root_birth(G2RootBirth *birth, const G2NativeRawKeeper *keeper,
                                 const G2RootSourceGrant *source, const G2RootSourceGrant *parent_source, G2FormalProviders *providers, HANDLE input,
                                 const wchar_t *image, const wchar_t *manifest,
                                 const JOBOBJECT_EXTENDED_LIMIT_INFORMATION *expected)
{
    SIZE_T bytes = 0;
    size_t index;

    if (!source || !parent_source || !parent_source->metadata || !parent_source->mapping ||
        parent_source->metadata==parent_source->mapping || birth->job || birth->create_issued || !keeper->prebirth_ready || keeper->root_bound ||
        !keeper->job || !keeper->lanes || !C.self.pid || !C.self.created ||
        !valid_digest(keeper->attempt) || !safe_path(image) || wcslen(image) >= PATH_CAP ||
        !beneath(manifest, RESEARCH_PATH) || !expected)
        return fail("ROOT_BIRTH_PREPARATION_SCOPE", 0);
    birth->job = keeper->job;
    birth->expected_limits = *expected;
    wcscpy_s(birth->image, PATH_CAP, image);
    if (!g2_root_birth_job_matches(birth->job, &birth->expected_limits, 0, 0) ||
        !g2_root_birth_query_grant((HANDLE)(LONG_PTR)-1, PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE,
                                  &birth->parent_query, "entry_parent_query_wait") ||
        !g2_root_birth_query_grant(birth->job, JOB_OBJECT_QUERY | SYNCHRONIZE,
                                  &birth->job_query, "entry_Y_query_wait"))
        return FALSE;

    birth->inherited[0] = input;
    birth->inherited[1] = keeper->lanes[0].writer;
    birth->inherited[2] = keeper->lanes[1].writer;
    birth->inherited[3] = birth->parent_query;
    birth->inherited[4] = birth->job_query;
    for (index = 0; index < _countof(keeper->to_root); ++index) {
        birth->inherited[5 + 2 * index] = keeper->to_root[index].writer;
        birth->inherited[6 + 2 * index] = keeper->to_root[index].metadata;
    }
    birth->inherited[13] = source->metadata;
    birth->inherited[14] = source->mapping;
    if (!g2_root_birth_move_providers(providers, birth->inherited + 15)) return FALSE;
    birth->inherited[15+2*G2_FORMAL_PROVIDER_COUNT]=parent_source->metadata;
    birth->inherited[16+2*G2_FORMAL_PROVIDER_COUNT]=parent_source->mapping;
    if (!g2_root_birth_receipt_copy(entry_receipt_reader,&birth->inherited[17+2*G2_FORMAL_PROVIDER_COUNT]) ||
        !g2_root_birth_query_grant(entry_receipt_observer,PROCESS_QUERY_LIMITED_INFORMATION|SYNCHRONIZE,
          &birth->inherited[18+2*G2_FORMAL_PROVIDER_COUNT],"entry_observer_launch_copy")) return FALSE;
    if (!g2_root_birth_vector(birth))
        return FALSE;
    if (swprintf_s(birth->command, _countof(birth->command),
          L"\"%s\" --observe \"%s\" %S --root-parent %llu --root-job %llu --root-pid %lu --root-created %llu",
          image, manifest, keeper->attempt, (unsigned long long)(UINT_PTR)birth->parent_query,
          (unsigned long long)(UINT_PTR)birth->job_query, C.self.pid,
          (unsigned long long)C.self.created) <= 0 ||
        !g2_keeper_append_root_grants(keeper, birth->command, _countof(birth->command)) ||
        !g2_append_root_source_grant(birth->command, _countof(birth->command), source))
        return fail("ROOT_BIRTH_COMMAND_WIDTH", 0);
    {
        size_t used = wcsnlen(birth->command, _countof(birth->command));
        int added;
        if (used >= _countof(birth->command)) return fail("ROOT_PROVIDER_COMMAND_WIDTH", 0);
        added = swprintf_s(birth->command + used, _countof(birth->command) - used, L" --formal-providers");
        if (added < 0) return fail("ROOT_PROVIDER_COMMAND_WIDTH", 0);
        used += (size_t)added;
        for (index = 15; index < 15+2*G2_FORMAL_PROVIDER_COUNT; ++index) {
            added = swprintf_s(birth->command + used, _countof(birth->command) - used, L" %llu",
                               (unsigned long long)(UINT_PTR)birth->inherited[index]);
            if (added < 0) return fail("ROOT_PROVIDER_COMMAND_WIDTH", 0);
            used += (size_t)added;
        }
    }

    {
        size_t used=wcsnlen(birth->command,_countof(birth->command));
        if(used>=_countof(birth->command)||
           swprintf_s(birth->command+used,_countof(birth->command)-used,L" --parent-source %llu %llu",
            (unsigned long long)(UINT_PTR)parent_source->metadata,
            (unsigned long long)(UINT_PTR)parent_source->mapping)<=0)
            return fail("ROOT_PARENT_SOURCE_COMMAND_WIDTH",0);
    }
    {
        size_t used=wcsnlen(birth->command,_countof(birth->command));
        if(used>=_countof(birth->command)||swprintf_s(birth->command+used,_countof(birth->command)-used,
           L" --receipt-reader %llu --receipt-observer %llu",
           (unsigned long long)(UINT_PTR)birth->inherited[17+2*G2_FORMAL_PROVIDER_COUNT],
           (unsigned long long)(UINT_PTR)birth->inherited[18+2*G2_FORMAL_PROVIDER_COUNT])<=0)
            return fail("ROOT_RECEIPT_COMMAND_WIDTH",0);
    }
    {
        char id[49];
        size_t used=wcsnlen(birth->command,_countof(birth->command));
        identity_text(keeper->lanes[0].initial.id,id);
        if(!keeper->lanes[0].guard || birth->inherited[1]!=keeper->lanes[0].writer ||
           keeper->lanes[0].cap<128U || used>=_countof(birth->command) ||
           swprintf_s(birth->command+used,_countof(birth->command)-used,
                      L" --root-stdout-id %S",id)<=0)
            return fail("ROOT_STDOUT_NOTICE_COMMAND_WIDTH_OR_SCOPE",0);
    }

    if (CALL(O_ATTRIBUTE_SIZE, sizeof(bytes), 0, InitializeProcThreadAttributeList(NULL, 2, 0, &bytes)) ||
        C.last_error != ERROR_INSUFFICIENT_BUFFER || !bytes || bytes > sizeof(attribute_storage))
        return fail("ROOT_BIRTH_ATTRIBUTE_WIDTH", C.last_error);
    birth->startup.lpAttributeList = (LPPROC_THREAD_ATTRIBUTE_LIST)attribute_storage;
    if (!CALL(O_ATTRIBUTE_INIT, 0, 0, InitializeProcThreadAttributeList(birth->startup.lpAttributeList, 2, 0, &bytes)))
        return fail("ROOT_BIRTH_ATTRIBUTE_INIT", C.last_error);
    birth->attributes_live = TRUE;
    if (!CALL(O_ATTRIBUTE_UPDATE, 0, 0, UpdateProcThreadAttribute(birth->startup.lpAttributeList, 0,
              PROC_THREAD_ATTRIBUTE_HANDLE_LIST, birth->inherited, sizeof(birth->inherited), NULL, NULL)) ||
        !CALL(O_ATTRIBUTE_UPDATE, 0, 0, UpdateProcThreadAttribute(birth->startup.lpAttributeList, 0,
              PROC_THREAD_ATTRIBUTE_JOB_LIST, &birth->job, sizeof(birth->job), NULL, NULL)))
        return fail("ROOT_BIRTH_ATTRIBUTE_BINDING", C.last_error);
    birth->startup.StartupInfo.cb = sizeof(birth->startup);
    birth->startup.StartupInfo.dwFlags = STARTF_USESTDHANDLES;
    birth->startup.StartupInfo.hStdInput = birth->inherited[0];
    birth->startup.StartupInfo.hStdOutput = birth->inherited[1];
    birth->startup.StartupInfo.hStdError = birth->inherited[2];
    birth->prepared = TRUE;
    return TRUE;
}

/* The caller must already have a durable, one-use consumption witness. */
static BOOL g2_create_suspended_root(G2RootBirth *birth, const wchar_t *directory)
{
    wchar_t environment[] = L"SystemRoot=C:\\Windows\0WINDIR=C:\\Windows\0";

    if (!birth->prepared || !birth->attributes_live || birth->create_issued || C.uncertain ||
        !safe_path(directory))
        return fail("ROOT_BIRTH_CREATE_SCOPE", 0);
    birth->create_returned = (BOOL)CALL(G2_ROOT_BIRTH_CREATE, 0, 0,
        (birth->create_issued = TRUE, CreateProcessW(birth->image, birth->command, NULL, NULL, TRUE,
          CREATE_SUSPENDED | DETACHED_PROCESS | EXTENDED_STARTUPINFO_PRESENT | CREATE_UNICODE_ENVIRONMENT,
          environment, directory, &birth->startup.StartupInfo, &birth->raw_slots)));
    birth->create_error = C.last_error;
    birth->create_result_known = birth->create_issued;
    if (!birth->create_returned) {
        /* Windows leaves the failure output slots outside the ownership contract. */
        if (birth->create_issued)
            C.uncertain = TRUE;
        return fail("ROOT_BIRTH_CREATE_NO_OWNED_RESULT", birth->create_error);
    }
    birth->process = hold(birth->raw_slots.hProcess, "entry_original_Root");
    birth->main_thread = hold(birth->raw_slots.hThread, "entry_original_Root_thread");
    if (!birth->process || !birth->main_thread || C.uncertain) {
        C.uncertain = TRUE;
        return fail("ROOT_BIRTH_RETURNED_HANDLE_OWNERSHIP", 0);
    }
    return TRUE;
}

static BOOL g2_verify_suspended_root(G2RootBirth *birth, G2NativeRawKeeper *keeper,
                                    BOOL elevated, DWORD integrity_floor, SIZE_T ws_min, SIZE_T ws_max)
{
    wchar_t actual[PATH_CAP];
    DWORD length = PATH_CAP, tid;
    HANDLE token = NULL;

    if (!birth->create_returned || !birth->process || !birth->main_thread || birth->verified ||
        C.uncertain || keeper->job != birth->job)
        return fail("ROOT_BIRTH_VERIFICATION_SCOPE", 0);
    tid = (DWORD)CALL(O_TID, sizeof(tid), 0, GetThreadId(birth->main_thread));
    if (!tid || tid != birth->raw_slots.dwThreadId ||
        (DWORD)CALL(G2_ROOT_BIRTH_THREAD_PROCESS, sizeof(DWORD), 0, GetProcessIdOfThread(birth->main_thread)) !=
        birth->raw_slots.dwProcessId ||
        !g2_keeper_bind_suspended_root(keeper, birth->process, birth->raw_slots.dwProcessId))
        return fail("ROOT_BIRTH_ORIGINAL_PROCESS_AND_THREAD", C.last_error);
    if (!CALL(O_IMAGE, sizeof(actual), 0, QueryFullProcessImageNameW(birth->process, 0, actual, &length)) ||
        !length || length >= PATH_CAP || _wcsicmp(birth->image, actual))
        return fail("ROOT_BIRTH_ORIGINAL_IMAGE", C.last_error);
    if (!CALL(O_TOKEN_OPEN, 0, 0, OpenProcessToken(birth->process, TOKEN_QUERY, &token)))
        return fail("ROOT_BIRTH_ORIGINAL_TOKEN_OPEN", C.last_error);
    hold(token, "entry_original_Root_primary_query");
    if (!token_identity(token, elevated, &birth->integrity) || birth->integrity < integrity_floor)
        return fail("ROOT_BIRTH_ORIGINAL_PRIMARY", 0);
    birth->token_type = C.last_token_type;
    birth->token_elevation = C.last_token_elevation;
    if (!close_held(token) || !set_and_verify_ws(birth->process, ws_min, ws_max, &birth->working_set) ||
        !g2_root_birth_job_matches(birth->job, &birth->expected_limits, 1, birth->raw_slots.dwProcessId))
        return FALSE;
    birth->verified = !C.uncertain;
    return birth->verified;
}

static BOOL g2_close_root_birth_preparation(G2RootBirth *birth)
{
    if (birth->attributes_live) {
        if (birth->attributes_delete_issued)
            return fail("ROOT_BIRTH_ATTRIBUTE_DELETE_UNKNOWN", 0);
        if (!CALL(O_ATTRIBUTE_DELETE, 0, 0, (birth->attributes_delete_issued = TRUE,
                  DeleteProcThreadAttributeList(birth->startup.lpAttributeList), 1)))
            return FALSE;
        birth->attributes_live = FALSE;
    }
    if (birth->parent_query && !close_held(birth->parent_query))
        return FALSE;
    birth->parent_query = NULL;
    if (birth->job_query && !close_held(birth->job_query))
        return FALSE;
    birth->job_query = NULL;
    return TRUE;
}

static BOOL g2_resume_verified_root(G2RootBirth *birth, const G2NativeRawKeeper *keeper)
{
    size_t index, slot;
    if (!birth->verified || birth->resume_issued || birth->attributes_live ||
        !keeper->grants_closed || keeper->root != birth->process || !birth->main_thread || C.uncertain)
        return fail("ROOT_BIRTH_RESUME_SCOPE", 0);
    for (index = 0; index < _countof(birth->inherited); ++index)
        for (slot = 0; slot < C.held_count; ++slot)
            if (!C.held[slot].closed && C.held[slot].value == birth->inherited[index])
                return fail("ROOT_BIRTH_LAUNCH_COPY_STILL_OWNED", 0);
    if (CALL(O_RESUME, 0, 0, (birth->resume_issued = TRUE, ResumeThread(birth->main_thread))) != 1) {
        if (birth->resume_issued)
            C.uncertain = TRUE;
        return fail("ROOT_BIRTH_RESUME_RETURN_UNKNOWN", C.last_error);
    }
    birth->resume_verified = TRUE;
    if (!close_held(birth->main_thread))
        return FALSE;
    birth->main_thread = NULL;
    return TRUE;
}

#endif
