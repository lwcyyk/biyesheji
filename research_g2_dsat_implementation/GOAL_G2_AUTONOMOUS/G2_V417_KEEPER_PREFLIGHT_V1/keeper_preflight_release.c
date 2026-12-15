#define wmain embedded_source_keeper_supervisor
#include "g2_native_supervisor_v29.c"
#undef wmain
#pragma warning(push)
#pragma warning(disable:4505)
#include "g2_formal_provider_root_v3.h"
#include "g2_issuer_pe_hash_bound_v1.h"
#pragma warning(pop)

#ifndef G2_KEEPER_RELEASE
#define G2_KEEPER_RELEASE 0
#endif
#define G2_KEEPER_PROTECTED_IMAGE CODE_PATH L"\\g2_native_source_keeper_v1.exe"

typedef struct {
    Pin self, provider[G2_FORMAL_PROVIDER_COUNT];
    HANDLE grants[2 * G2_FORMAL_PROVIDER_COUNT];
    DWORD providers_bound;
    BOOL self_backing_verified, source_final_verified, no_job_checked;
    BOOL runtime_backing_verified, search_known, search_expected, search_reset;
    DWORD search_before_chars;
    HANDLE entry_process, entry_thread;
    DWORD entry_pid, entry_exit;
    uint64_t entry_created, entry_exited, entry_pe_extent;
    BOOL entry_create_issued, entry_create_returned, entry_terminal, entry_launch_copies_closed;
    BOOL plan_peers_matched, plan_sender_closed;
    DWORD plan_writes, plan_bytes;
} G2SourceKeeper;
static G2SourceKeeper keeper;
/* Storage remains present for truthful zero-valued release diagnostics. */
static Sink entry_lanes[2];

static BOOL g2_keeper_component_token(void)
{
    HANDLE primary = NULL, ordinary = NULL;
    if (!CALL(O_TOKEN_OPEN, 0, 0, OpenProcessToken((HANDLE)(LONG_PTR)-1, TOKEN_QUERY | TOKEN_DUPLICATE, &primary))) return FALSE;
    hold(primary, "keeper_component_primary");
    if (!CALL(O_TOKEN_DUP, 0, 0, DuplicateTokenEx(primary, TOKEN_QUERY, NULL,
              SecurityImpersonation, TokenImpersonation, &ordinary))) return FALSE;
    C.ordinary = hold(ordinary, "keeper_component_ordinary");
    return C.ordinary != NULL;
}

static BOOL g2_keeper_self_source(BOOL protected_mode, const char *expected_sha)
{
    DWORD chars;
    HANDLE mapping;
    HMODULE image;
    LONG status = 0;
    Pin *pin = &keeper.self;
    chars = (DWORD)CALL(O_SELF_IMAGE, sizeof(C.self_path), 0, GetModuleFileNameW(NULL, C.self_path, PATH_CAP));
    if (!chars || chars >= PATH_CAP || !safe_path(C.self_path) ||
        (protected_mode && _wcsicmp(C.self_path, G2_KEEPER_PROTECTED_IMAGE)))
        return fail("KEEPER_SELF_PATH", C.last_error);
    wcscpy_s(pin->path, PATH_CAP, C.self_path);
    pin->handle = open_file(pin->path, GENERIC_READ | READ_CONTROL, FILE_SHARE_READ, OPEN_EXISTING, FALSE, FALSE, NULL);
    if (!pin->handle || !file_identity(pin->handle, pin->path, &pin->identity, FALSE) || pin->identity.links != 1 ||
        (protected_mode && !acl_read_only(pin->handle, TRUE, NULL)) ||
        !hash_handle(pin->handle, &pin->identity, pin->sha, NULL, 0) ||
        (protected_mode && (!valid_digest(expected_sha) || strcmp(pin->sha, expected_sha))))
        return fail("KEEPER_SELF_SOURCE", C.last_error);
    mapping = g2_source_map_grant(pin->handle);
    image = (HMODULE)(ULONG_PTR)CALL(G2_OP_MODULE_HOLD, 0, 0, GetModuleHandleW(NULL));
    if (!mapping || !image || !g2_map_same_backing(image, mapping, &status) || status != 0 || !close_held(mapping))
        return fail("KEEPER_SELF_BACKING", (DWORD)status);
    keeper.self_backing_verified = TRUE;
    return TRUE;
}

static BOOL g2_keeper_sources(void)
{
    size_t i;
    for (i = 0; i < G2_FORMAL_PROVIDER_COUNT; ++i) {
        DWORD metadata_access = 0, mapping_access = 0, flags = 0;
        Identity metadata;
        if (!g2_source_lease_acquire(&keeper.provider[i], g2_formal_providers[i].path,
              g2_formal_providers[i].id, g2_formal_providers[i].bytes, g2_formal_providers[i].sha256) ||
            !acl_read_only(keeper.provider[i].handle, FALSE, NULL)) return FALSE;
        keeper.grants[2 * i] = g2_source_observer_duplicate(keeper.provider[i].handle, TRUE);
        keeper.grants[2 * i + 1] = g2_source_map_grant(keeper.provider[i].handle);
        if (!keeper.grants[2 * i] || !keeper.grants[2 * i + 1] ||
            !g2_source_observer_identity(keeper.grants[2 * i], g2_formal_providers[i].path, &metadata, &metadata_access) ||
            !g2_source_identity_matches(&metadata, g2_formal_providers[i].id, g2_formal_providers[i].bytes)) return FALSE;
        if (!root_query_handle(keeper.grants[2 * i + 1], SECTION_MAP_READ, &mapping_access) ||
            !CALL(O_INHERIT, 0, 0, SetHandleInformation(keeper.grants[2 * i + 1], HANDLE_FLAG_INHERIT, HANDLE_FLAG_INHERIT)) ||
            !CALL(O_HANDLE_INFO, sizeof(flags), 0, GetHandleInformation(keeper.grants[2 * i + 1], &flags)) ||
            !(flags & HANDLE_FLAG_INHERIT)) return FALSE;
        ++keeper.providers_bound;
    }
    return keeper.providers_bound == G2_FORMAL_PROVIDER_COUNT;
}



typedef struct { const wchar_t *path; const char *id; uint64_t bytes; const char *sha; } G2ProtectedChainRead;
static const G2ProtectedChainRead preflight_chain_refs[] = {
    { L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_entry_authority_v4.exe", "ea66413a66410931b6031c00000001000000000000000000", 248320ULL, "b4b1f0bcae9cfafd07ad1da07fc8138c6de091242ff0481a65c4fcf1e46795ec" },
    { L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_outer_entry_v31.exe", "ea66413a66410931b5031c00000001000000000000000000", 242176ULL, "0783495c858a23184aa4f1f6113fb6ddf07295b613850877515ff5fab96e1436" },
    { L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_supervisor_v36.exe", "ea66413a66410931b4031c00000001000000000000000000", 263680ULL, "d4a4dccf565700f8463bbd5bd778b0cc9da01c82382e8fca1f8600311636043f" }
};
static Pin preflight_chain_pins[_countof(preflight_chain_refs)];
static size_t preflight_chain_count;
static BOOL preflight_chain_final;

static BOOL g2_keeper_protected_chain(void)
{
    size_t i;
    for (i = 0; i < _countof(preflight_chain_refs); ++i) {
        const G2ProtectedChainRead *ref = &preflight_chain_refs[i];
        Pin *p = &preflight_chain_pins[i];
        if (!g2_source_lease_acquire(p,ref->path,ref->id,ref->bytes,ref->sha) ||
            !acl_read_only(p->handle,TRUE,NULL)) return FALSE;
        ++preflight_chain_count;
    }
    return TRUE;
}

#define G2_KEEPER_DLLDIR_SET ((Op)(O_LAST + 81))
#define G2_KEEPER_DLLDIR_GET ((Op)(O_LAST + 82))
static BOOL g2_keeper_runtime_backing(void)
{
    HANDLE mapping;
    HMODULE module;
    LONG status = 0;
    BOOL matched, closed;
    if (G2_FORMAL_PROVIDER_COUNT != 11 || keeper.providers_bound != G2_FORMAL_PROVIDER_COUNT ||
        _wcsicmp(g2_formal_providers[10].path, CODE_PATH L"\\G2_PY312_MINZIP_V1\\VCRUNTIME140.dll"))
        return fail("KEEPER_RUNTIME_REFERENCE", 0);
    mapping = g2_source_map_grant(keeper.provider[10].handle);
    module = (HMODULE)(ULONG_PTR)CALL(G2_OP_MODULE_HOLD, 0, 0, GetModuleHandleW(L"VCRUNTIME140.dll"));
    if (!mapping || !module) return fail("KEEPER_RUNTIME_MODULE", C.last_error);
    matched = g2_map_same_backing(module, mapping, &status) && status == 0;
    if (!matched) C.tail = TRUE;
    closed = close_held(mapping);
    if (!matched || !closed) return fail("KEEPER_RUNTIME_BACKING", (DWORD)status);
    keeper.runtime_backing_verified = TRUE;
    return TRUE;
}
static BOOL g2_keeper_reset_search(void)
{
    wchar_t buffer[PATH_CAP];
    DWORD chars;
    size_t before;
    before = C.trace_count;
    chars = (DWORD)CALL(G2_KEEPER_DLLDIR_GET, sizeof(buffer), 0, GetDllDirectoryW(PATH_CAP, buffer));
    if (C.issue[0] && !C.tail) return FALSE;
    if (C.trace_count != before + 1 || C.trace[before].stage != 2 || chars >= PATH_CAP ||
        (!chars && C.last_error != ERROR_SUCCESS)) return fail("KEEPER_DLLDIR_QUERY_UNKNOWN", C.last_error);
    keeper.search_known = TRUE; keeper.search_before_chars = chars;
    keeper.search_expected = !chars || !_wcsicmp(buffer, CODE_PATH L"\\G2_PY312_MINZIP_V1");
    if (!keeper.search_expected) return fail("KEEPER_DLLDIR_UNEXPECTED", 0);
    if (!CALL(G2_KEEPER_DLLDIR_SET, 0, 0, SetDllDirectoryW(NULL))) return fail("KEEPER_DLLDIR_RESET", C.last_error);
    before = C.trace_count;
    chars = (DWORD)CALL(G2_KEEPER_DLLDIR_GET, sizeof(buffer), 0, GetDllDirectoryW(PATH_CAP, buffer));
    if (C.trace_count != before + 1 || C.trace[before].stage != 2 || chars || C.last_error != ERROR_SUCCESS)
        return fail("KEEPER_DLLDIR_RESET_UNKNOWN", C.last_error);
    keeper.search_reset = TRUE;
    return TRUE;
}

#if !G2_KEEPER_RELEASE
#define G2_KEEPER_COMPONENT_ENTRY RESEARCH_PATH L"\\G2_KEEPER_LINEAGE_REPAIR_CANDIDATE_V1\\diagnostic.exe"
#define G2_KEEPER_COMPONENT_CREATE ((Op)(O_LAST + 83))
#define G2_KEEPER_COMPONENT_STOP ((Op)(O_LAST + 84))
#define JOINT_CREATE_PIPE ((Op)(O_LAST + 90))
#define JOINT_CONNECT_PIPE ((Op)(O_LAST + 91))
#define JOINT_CLIENT_PID ((Op)(O_LAST + 92))
#define JOINT_SERVER_PID ((Op)(O_LAST + 93))
#define JOINT_UTF8 ((Op)(O_LAST + 94))
#define JOINT_FRAME_CAP 4096U
#define JOINT_PLAN_PATH RESEARCH_PATH L"\\G2_KEEPER_PLAN_HANDOFF_BUILD_V1\\fixture-plan.json"
static BOOL joint_input(HANDLE *input, HANDLE *sender)
{
    wchar_t name[128]; SECURITY_ATTRIBUTES inheritable={sizeof(inheritable),NULL,TRUE};
    DWORD self,client=0,server=0,flags=0;
    self=(DWORD)CALL(O_PID,4,0,GetProcessId((HANDLE)(LONG_PTR)-1));
    if (!self || swprintf_s(name,_countof(name),L"\\\\.\\pipe\\G2-Joint-Plan-%lu-%llu",self,(unsigned long long)C.last_qpc)<=0)
        return fail("JOINT_PIPE_NAME",0);
    *input=hold((HANDLE)(UINT_PTR)CALL(JOINT_CREATE_PIPE,0,0,CreateNamedPipeW(name,
        PIPE_ACCESS_INBOUND|FILE_FLAG_FIRST_PIPE_INSTANCE,
        PIPE_TYPE_MESSAGE|PIPE_READMODE_MESSAGE|PIPE_NOWAIT|PIPE_REJECT_REMOTE_CLIENTS,
        1,0,JOINT_FRAME_CAP,1000,&inheritable)),"joint_plan_reader");
    if (!*input) return fail("JOINT_PIPE_CREATE",C.last_error);
    *sender=hold((HANDLE)(UINT_PTR)CALL(O_OPEN,0,0,CreateFileW(name,GENERIC_WRITE,0,NULL,OPEN_EXISTING,0,NULL)),"joint_plan_sender");
    if (!*sender || (!CALL(JOINT_CONNECT_PIPE,0,0,ConnectNamedPipe(*input,NULL)) && C.last_error!=ERROR_PIPE_CONNECTED) ||
        !CALL(JOINT_CLIENT_PID,4,0,GetNamedPipeClientProcessId(*input,&client)) || client!=self ||
        !CALL(JOINT_SERVER_PID,4,0,GetNamedPipeServerProcessId(*sender,&server)) || server!=self ||
        !CALL(O_HANDLE_INFO,4,0,GetHandleInformation(*sender,&flags)) || (flags&HANDLE_FLAG_INHERIT))
        return fail("JOINT_PIPE_PEERS_OR_INHERITANCE",C.last_error);
    keeper.plan_peers_matched=TRUE;return TRUE;
}
static BOOL joint_send_birth_frame(HANDLE sender,DWORD pid,uint64_t born,BOOL wrong_digest)
{
    char stamp[48],digest[65],path[PATH_CAP*3],frame[JOINT_FRAME_CAP];
    DWORD wrote=0;int stamp_bytes,path_bytes,frame_bytes;
    stamp_bytes=snprintf(stamp,sizeof(stamp),"%lu/%llu",pid,(unsigned long long)born);
    if (stamp_bytes<=0 || (size_t)stamp_bytes>=sizeof(stamp)) return fail("JOINT_PLAN_STAMP",0);
    hash_memory(stamp,(size_t)stamp_bytes,digest);
    if (wrong_digest) digest[0]=digest[0]=='0'?'1':'0';
    path_bytes=(int)CALL(JOINT_UTF8,sizeof(path),0,WideCharToMultiByte(CP_UTF8,WC_ERR_INVALID_CHARS,
        JOINT_PLAN_PATH,-1,path,sizeof(path),NULL,NULL));
    if (!path_bytes) return fail("JOINT_PLAN_PATH",C.last_error);
    frame_bytes=snprintf(frame,sizeof(frame),"G2NATIVE1\n%s\n%s\n",digest,path);
    if (frame_bytes<=0 || (size_t)frame_bytes>=sizeof(frame) || keeper.plan_writes) return fail("JOINT_PLAN_FRAME",0);
    ++keeper.plan_writes;
    if (!CALL_IO(O_WRITE,0,(DWORD)frame_bytes,WriteFile(sender,frame,(DWORD)frame_bytes,&wrote,NULL),wrote) || wrote!=(DWORD)frame_bytes) {
        C.uncertain=TRUE;return fail("JOINT_PLAN_WRITE_UNKNOWN",C.last_error);
    }
    keeper.plan_bytes=wrote;
    if (!close_held(sender)) return FALSE;
    keeper.plan_sender_closed=TRUE;return TRUE;
}
static BOOL fixture_entry_lanes(BOOL bad_section)
{
    size_t n;
    const wchar_t *paths[2];
    paths[0] = bad_section ? RESEARCH_PATH L"\\G2_KEEPER_LINEAGE_ISSUER_HANDOFF_COMPONENT_V1\\bad-entry-stdout.raw" : RESEARCH_PATH L"\\G2_KEEPER_LINEAGE_ISSUER_HANDOFF_COMPONENT_V1\\good-entry-stdout.raw";
    paths[1] = bad_section ? RESEARCH_PATH L"\\G2_KEEPER_LINEAGE_ISSUER_HANDOFF_COMPONENT_V1\\bad-entry-stderr.raw" : RESEARCH_PATH L"\\G2_KEEPER_LINEAGE_ISSUER_HANDOFF_COMPONENT_V1\\good-entry-stderr.raw";
    for (n = 0; n < 2; ++n) {
        Sink *sink = &entry_lanes[n]; Identity writer = {0};
        wcscpy_s(sink->path, PATH_CAP, paths[n]); sink->cap = 8192; sink->lock.Offset = sink->cap;
        if (C.raw_reservation + sink->cap + C.write_requests > C.write_cap) return fail("ENTRY_RAW_RESERVATION", 0);
        sink->guard = open_file(sink->path, GENERIC_READ | GENERIC_WRITE | READ_CONTROL,
            FILE_SHARE_READ | FILE_SHARE_WRITE, CREATE_NEW, FALSE, FALSE, NULL);
        if (!sink->guard || !file_identity(sink->guard, sink->path, &sink->initial, FALSE) ||
            sink->initial.bytes || sink->initial.links != 1 ||
            !CALL(O_LOCK, 0, 0, LockFileEx(sink->guard, LOCKFILE_EXCLUSIVE_LOCK | LOCKFILE_FAIL_IMMEDIATELY, 0, 1, 0, &sink->lock)))
            return fail("ENTRY_RAW_CREATE", C.last_error);
        sink->locked = TRUE;
        sink->writer = open_file(sink->path, G2_APPEND_ONLY_MASK, FILE_SHARE_READ | FILE_SHARE_WRITE, OPEN_EXISTING, FALSE, TRUE, NULL);
        if (!sink->writer || !file_identity(sink->writer, sink->path, &writer, FALSE) || memcmp(&writer, &sink->initial, sizeof(writer)))
            return fail("ENTRY_RAW_ID", C.last_error);
        C.raw_reservation += sink->cap;
    }
    return TRUE;
}
static BOOL g2_keeper_component_entry(const char *expected_sha, BOOL bad_section)
{
    Pin image_pin = {0};
    HANDLE meta = NULL, section = NULL, input = NULL, sender = NULL, issuer_handle = NULL;
    HANDLE list[2 * G2_FORMAL_PROVIDER_COUNT + 6];
    STARTUPINFOEXW startup = {0};
    PROCESS_INFORMATION pi = {0};
    FILETIME born = {0}, exited = {0}, kernel = {0}, user = {0};
    FILETIME issuer_born = {0}, issuer_exit = {0}, issuer_kernel = {0}, issuer_user = {0};
    DWORD issuer_pid = 0;
    SIZE_T needed = 0;
    wchar_t command[PATH_CAP + 760], observed[PATH_CAP];
    DWORD chars = PATH_CAP, flags, waited;
    size_t i, j;
    int used, added;
    BOOL attributes_ready = FALSE, ok = FALSE;
    if (!valid_digest(expected_sha)) return fail("KEEPER_COMPONENT_ENTRY_SHA", 0);
    wcscpy_s(image_pin.path, PATH_CAP, G2_KEEPER_COMPONENT_ENTRY);
    image_pin.handle = open_file(image_pin.path, GENERIC_READ | READ_CONTROL, FILE_SHARE_READ, OPEN_EXISTING, FALSE, FALSE, NULL);
    if (!image_pin.handle || !file_identity(image_pin.handle, image_pin.path, &image_pin.identity, FALSE) ||
        image_pin.identity.links != 1 ||
        !g2_issuer_hash_and_pe(&image_pin,expected_sha,1466368,&keeper.entry_pe_extent) ||
        keeper.entry_pe_extent!=1466368) return fail("KEEPER_COMPONENT_ENTRY_PIN", 0);
    meta = g2_source_observer_duplicate(image_pin.handle, TRUE);
    section = g2_source_map_grant(image_pin.handle);
    if (!meta || !section) return FALSE;
    for (i = 0; i < 2 * G2_FORMAL_PROVIDER_COUNT; ++i) list[i] = keeper.grants[i];
    list[2 * G2_FORMAL_PROVIDER_COUNT] = meta;
    list[2 * G2_FORMAL_PROVIDER_COUNT + 1] = section;
    if (!fixture_entry_lanes(bad_section)) return FALSE;
    issuer_pid = (DWORD)CALL(O_PID, sizeof(DWORD), 0, GetProcessId((HANDLE)(LONG_PTR)-1));
    if (!issuer_pid || !CALL(O_TIMES, 32, 0, GetProcessTimes((HANDLE)(LONG_PTR)-1, &issuer_born, &issuer_exit, &issuer_kernel, &issuer_user)) ||
        !ft64(issuer_born) || ft64(issuer_exit) ||
        !CALL(O_DUPLICATE_HANDLE, 0, 0, DuplicateHandle((HANDLE)(LONG_PTR)-1, (HANDLE)(LONG_PTR)-1,
             (HANDLE)(LONG_PTR)-1, &issuer_handle, PROCESS_QUERY_LIMITED_INFORMATION | SYNCHRONIZE, TRUE, 0)) || !issuer_handle)
        return fail("JOINT_ISSUER_HANDLE_CREATE", C.last_error);
    hold(issuer_handle,"joint_fixture_self_query_wait");
    if (!joint_input(&input,&sender)) return FALSE;
    list[2 * G2_FORMAL_PROVIDER_COUNT + 2] = input;
    list[2 * G2_FORMAL_PROVIDER_COUNT + 3] = entry_lanes[0].writer;
    list[2 * G2_FORMAL_PROVIDER_COUNT + 4] = entry_lanes[1].writer;
    list[2 * G2_FORMAL_PROVIDER_COUNT + 5] = issuer_handle;
    for (i = 0; i < _countof(list); ++i) {
        if (!list[i] || list[i] == INVALID_HANDLE_VALUE) return fail("KEEPER_ENTRY_GRANT_INVALID", 0);
        for (j = 0; j < i; ++j) if (list[j] == list[i]) return fail("KEEPER_ENTRY_GRANT_ALIAS", 0);
        flags = 0;
        if (!CALL(O_HANDLE_INFO, sizeof(flags), 0, GetHandleInformation(list[i], &flags)) ||
            (flags & (HANDLE_FLAG_INHERIT | HANDLE_FLAG_PROTECT_FROM_CLOSE)) != HANDLE_FLAG_INHERIT)
            return fail("KEEPER_ENTRY_GRANT_FLAGS", C.last_error);
    }
    used = swprintf_s(command, _countof(command),
        L"\"%s\" --component-shape --source-issuer %lu %llu %llu --formal-providers",
        image_pin.path, issuer_pid, (unsigned long long)ft64(issuer_born), (unsigned long long)(UINT_PTR)issuer_handle);
    if (used < 0) return fail("KEEPER_ENTRY_COMMAND", 0);
    for (i = 0; i < 2 * G2_FORMAL_PROVIDER_COUNT + 2; ++i) {
        added = swprintf_s(command + used, _countof(command) - (size_t)used, L" %llu", (unsigned long long)(UINT_PTR)list[i]);
        if (added < 0) return fail("KEEPER_ENTRY_COMMAND", 0);
        used += added;
    }
    if (CALL(O_ATTRIBUTE_SIZE, sizeof(needed), 0, InitializeProcThreadAttributeList(NULL, 1, 0, &needed)) ||
        C.last_error != ERROR_INSUFFICIENT_BUFFER || !needed || needed > sizeof(attribute_storage))
        return fail("KEEPER_ENTRY_ATTRIBUTE_SIZE", C.last_error);
    startup.lpAttributeList = (LPPROC_THREAD_ATTRIBUTE_LIST)attribute_storage;
    if (!CALL(O_ATTRIBUTE_INIT, 0, 0, InitializeProcThreadAttributeList(startup.lpAttributeList, 1, 0, &needed))) return FALSE;
    attributes_ready = TRUE;
    if (!CALL(O_ATTRIBUTE_UPDATE, 0, 0, UpdateProcThreadAttribute(startup.lpAttributeList, 0,
              PROC_THREAD_ATTRIBUTE_HANDLE_LIST, list, sizeof(list), NULL, NULL))) goto finish;
    startup.StartupInfo.cb = sizeof(startup);
    startup.StartupInfo.dwFlags = STARTF_USESTDHANDLES;
    startup.StartupInfo.hStdInput = input;
    startup.StartupInfo.hStdOutput = entry_lanes[0].writer;
    startup.StartupInfo.hStdError = entry_lanes[1].writer;
    keeper.entry_create_returned = (BOOL)CALL(G2_KEEPER_COMPONENT_CREATE, 0, 0,
        (keeper.entry_create_issued = TRUE, CreateProcessW(image_pin.path, command, NULL, NULL, TRUE,
         CREATE_SUSPENDED | CREATE_NO_WINDOW | EXTENDED_STARTUPINFO_PRESENT, NULL, NULL, &startup.StartupInfo, &pi)));
    if (!keeper.entry_create_returned) { C.uncertain = TRUE; goto finish; }
    if (pi.hProcess) keeper.entry_process = hold(pi.hProcess, "keeper_entry_original_process");
    if (pi.hThread) keeper.entry_thread = hold(pi.hThread, "keeper_entry_original_thread");
    if (!keeper.entry_process || !keeper.entry_thread) { C.uncertain = TRUE; goto finish; }
    keeper.entry_pid = (DWORD)CALL(O_PID, sizeof(DWORD), 0, GetProcessId(keeper.entry_process));
    if (!keeper.entry_pid || keeper.entry_pid != pi.dwProcessId ||
        !CALL(O_TIMES, 32, 0, GetProcessTimes(keeper.entry_process, &born, &exited, &kernel, &user)) ||
        !ft64(born) || ft64(exited) ||
        !CALL(O_IMAGE, sizeof(observed), 0, QueryFullProcessImageNameW(keeper.entry_process, 0, observed, &chars)) ||
        chars >= PATH_CAP || _wcsicmp(observed, image_pin.path)) goto finish;
    keeper.entry_created = ft64(born);
    if (!joint_send_birth_frame(sender,keeper.entry_pid,keeper.entry_created,bad_section) ||
        !keeper.plan_sender_closed || keeper.plan_writes!=1) goto finish;
    sender = NULL;
    if (!CALL(O_ATTRIBUTE_DELETE, 0, 0, (DeleteProcThreadAttributeList(startup.lpAttributeList), 1))) goto finish;
    attributes_ready = FALSE;
    for (i = 0; i < 2 * G2_FORMAL_PROVIDER_COUNT; ++i)
        if (!close_held(keeper.grants[i])) goto finish;
    if (!close_held(meta) || !close_held(section) ||
        !close_held(input) || !close_held(entry_lanes[0].writer) || !close_held(entry_lanes[1].writer) ||
        !close_held(issuer_handle)) goto finish;
    issuer_handle = NULL; input = NULL; entry_lanes[0].writer = NULL; entry_lanes[1].writer = NULL;
    keeper.entry_launch_copies_closed = TRUE;
    if ((DWORD)CALL(O_RESUME, 0, 0, ResumeThread(keeper.entry_thread)) != 1 || !close_held(keeper.entry_thread)) goto finish;
    keeper.entry_thread = NULL;
    waited = (DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(keeper.entry_process, 5000));
    if (waited != WAIT_OBJECT_0 ||
        !CALL(O_EXIT, sizeof(DWORD), 0, GetExitCodeProcess(keeper.entry_process, &keeper.entry_exit)) ||
        !CALL(O_TIMES, 32, 0, GetProcessTimes(keeper.entry_process, &born, &exited, &kernel, &user)) ||
        ft64(born) != keeper.entry_created || ft64(exited) < keeper.entry_created) goto finish;
    keeper.entry_exited = ft64(exited); keeper.entry_terminal = TRUE;
    if (!same_file_end(image_pin.handle, &image_pin.identity)) goto finish;
    if (!sink_finalize(&entry_lanes[0], TRUE) || !sink_finalize(&entry_lanes[1], TRUE)) goto finish;
    if (bad_section ? keeper.entry_exit != 4 :
        ((keeper.entry_exit & 0xff000000UL) != G2_ROLE_SOURCE_TAG ||
         !(keeper.entry_exit & (1UL << G2_FORMAL_PROVIDER_COUNT)))) goto finish;
    ok = TRUE;
finish:
    if (!ok && keeper.entry_process && !keeper.entry_terminal) {
        C.tail = TRUE;
        waited = (DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(keeper.entry_process, 0));
        if (waited == WAIT_TIMEOUT) {
            if (!CALL(G2_KEEPER_COMPONENT_STOP, 0, 0, TerminateProcess(keeper.entry_process, 2))) C.uncertain = TRUE;
            waited = (DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(keeper.entry_process, 5000));
        }
        if (waited == WAIT_OBJECT_0 &&
            CALL(O_EXIT, sizeof(DWORD), 0, GetExitCodeProcess(keeper.entry_process, &keeper.entry_exit)) &&
            CALL(O_TIMES, 32, 0, GetProcessTimes(keeper.entry_process, &born, &exited, &kernel, &user)) &&
            ft64(born) == keeper.entry_created && ft64(exited) >= keeper.entry_created) {
            keeper.entry_exited = ft64(exited); keeper.entry_terminal = TRUE;
        } else C.uncertain = TRUE;
    }
    if (attributes_ready) { C.tail = TRUE; if (!CALL(O_ATTRIBUTE_DELETE, 0, 0, (DeleteProcThreadAttributeList(startup.lpAttributeList), 1))) C.uncertain = TRUE; }
    return ok;
}
#endif

int wmain(int argc, wchar_t **argv)
{
    BOOL component = FALSE;
#if !G2_KEEPER_RELEASE
    BOOL launch_component = FALSE, bad_section = FALSE;
#endif
    BOOL ready = FALSE, finals = TRUE, released, no_job = FALSE, preflight_pass;
    size_t i;
    char expected[65] = {0};
    if (argc < 2) return 2;
#if !G2_KEEPER_RELEASE
    launch_component = argc == 3 && (!wcscmp(argv[1], L"--keeper-entry-good") || !wcscmp(argv[1], L"--keeper-entry-bad"));
    bad_section = launch_component && !wcscmp(argv[1], L"--keeper-entry-bad");
    component = launch_component || (argc == 2 && !wcscmp(argv[1], L"--source-keeper-component"));
    if (launch_component) {
        if (wcslen(argv[2]) != 64) return 2;
        for (i = 0; i < 64; ++i) { if (argv[2][i] > 127) return 2; expected[i] = (char)argv[2][i]; }
    }
#endif
    if (!component) {
        if (argc != 3 || wcscmp(argv[1], L"--keeper-preflight") || wcslen(argv[2]) != 64) return 2;
        for (i = 0; i < 64; ++i) { if (argv[2][i] > 127) return 2; expected[i] = (char)argv[2][i]; }
    }
    if (!g2_chain_open_meter(16777216ULL, 80)) return 2;
    C.write_cap = PAYLOAD_CAP;
    C.tail_read_cap = SOURCE_CAP; C.tail_cap = 240; C.native_tail_cap = 2400;
    if (component) {
        if (!g2_keeper_component_token()) goto finish;
    } else {
        DWORD chars = (DWORD)CALL(O_SELF_IMAGE, sizeof(C.self_path), 0, GetModuleFileNameW(NULL, C.self_path, PATH_CAP));
        BOOL member = TRUE;
        if (!chars || chars >= PATH_CAP || !prepare_authority() ||
            !CALL(O_JOB_MEMBER, sizeof(member), 0, IsProcessInJob((HANDLE)(LONG_PTR)-1, NULL, &member)) || member)
            goto finish;
        no_job = TRUE; keeper.no_job_checked = TRUE;
    }
    if (g2_keeper_self_source(!component, expected) && g2_keeper_sources() &&
        (component || g2_keeper_protected_chain())) {
        BOOL runtime_ok = g2_keeper_runtime_backing();
        BOOL reset_ok;
        if (!runtime_ok) C.tail = TRUE;
        reset_ok = g2_keeper_reset_search();
        ready = runtime_ok && reset_ok;
#if !G2_KEEPER_RELEASE
        if (ready && launch_component) ready = g2_keeper_component_entry(expected, bad_section);
#endif
    }
finish:
    C.tail = TRUE;
    if (!keeper.search_reset && !g2_keeper_reset_search()) C.uncertain = TRUE;
    if (keeper.self.handle && !same_file_end(keeper.self.handle, &keeper.self.identity)) finals = FALSE;
    for (i = 0; i < keeper.providers_bound; ++i)
        if (!same_file_end(keeper.provider[i].handle, &keeper.provider[i].identity)) finals = FALSE;
    preflight_chain_final = preflight_chain_count == _countof(preflight_chain_pins);
    for (i = 0; i < preflight_chain_count; ++i)
        if (!same_file_end(preflight_chain_pins[i].handle, &preflight_chain_pins[i].identity))
            preflight_chain_final = FALSE;
    keeper.source_final_verified = ready && finals && (component || preflight_chain_final);
    if (keeper.entry_create_issued && !keeper.entry_terminal) {
        C.uncertain = TRUE;
        printf("{\"state\":\"UNKNOWN_ORIGINAL_RETAINED\",\"formal_starts\":0}\n");
        fflush(stdout); Sleep(INFINITE); return 2;
    }
    released = release_all();
    preflight_pass = !component && no_job && keeper.source_final_verified &&
        released && !C.live && !C.uncertain && !C.issue[0] && !keeper.entry_create_issued;
    printf("{\"state\":\"%s\",\"issue\":\"%s\",\"component\":%s,\"self_sha256\":\"%s\","
           "\"self_backing\":%s,\"provider_count\":%lu,\"finals\":%s,\"no_job\":%s,"
           "\"runtime_backing\":%s,\"search_known\":%s,\"search_expected\":%s,\"search_reset\":%s,\"search_before_chars\":%lu,"
           "\"source_requests\":%llu,\"metadata_requests\":%llu,\"work_calls\":%llu,\"tail_calls\":%llu,"
           "\"peak_handles\":%zu,\"known_handles\":%zu,\"formal_issuer_qualified\":false,\"protected_chain_count\":%zu,\"protected_chain_rechecked\":%s,"
           "\"entry_starts\":%u,\"entry_pid\":%lu,\"entry_created\":\"%llu\",\"entry_exited\":\"%llu\","
           "\"entry_exit\":%lu,\"entry_terminal\":%s,\"entry_launch_copies_closed\":%s,\"entry_pe_extent\":%llu,"
           "\"plan_peers_matched\":%s,\"plan_sender_closed\":%s,\"plan_writes\":%lu,\"plan_bytes\":%lu,"
           "\"stdout_bytes\":%lld,\"stdout_sha\":\"%s\",\"stdout_eof\":%s,\"stderr_bytes\":%lld,\"stderr_sha\":\"%s\",\"stderr_eof\":%s,\"formal_starts\":0}\n",
           preflight_pass ? "PASS_SOURCE_PREFLIGHT_ONLY" : (component && ready && finals && released ? "PASS_COMPONENT" : "INCOMPLETE"), C.issue,
           component?"true":"false", keeper.self.sha, keeper.self_backing_verified?"true":"false",
           keeper.providers_bound, keeper.source_final_verified?"true":"false", no_job?"true":"false",
           keeper.runtime_backing_verified?"true":"false", keeper.search_known?"true":"false",
           keeper.search_expected?"true":"false", keeper.search_reset?"true":"false", keeper.search_before_chars,
           (unsigned long long)C.source_read_requests, (unsigned long long)(C.read_requests-C.source_read_requests),
           (unsigned long long)C.work_calls, (unsigned long long)C.tail_calls, C.peak, C.live,
           preflight_chain_count, preflight_chain_final?"true":"false",
           keeper.entry_create_issued ? 1U : 0U, keeper.entry_pid,
           (unsigned long long)keeper.entry_created, (unsigned long long)keeper.entry_exited,
           keeper.entry_exit, keeper.entry_terminal?"true":"false", keeper.entry_launch_copies_closed?"true":"false",
           (unsigned long long)keeper.entry_pe_extent,keeper.plan_peers_matched?"true":"false", keeper.plan_sender_closed?"true":"false",keeper.plan_writes,keeper.plan_bytes,
           (long long)entry_lanes[0].final_id.bytes, entry_lanes[0].sha, entry_lanes[0].eof?"true":"false",
           (long long)entry_lanes[1].final_id.bytes, entry_lanes[1].sha, entry_lanes[1].eof?"true":"false");
    return preflight_pass || (component && ready && finals && released) ? 0 : 2;
}
