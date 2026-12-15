#define wmain embedded_supervisor_main
#include "g2_native_supervisor_v22.c"
#undef wmain
#pragma warning(push)
#pragma warning(disable:4505)
#include "g2_native_role_source_chain_v3.h"
#pragma warning(pop)

static const wchar_t *const role_paths[] = { RESEARCH_PATH L"\\G2_FORMAL_PROVIDER_FORWARD_BUILD_V1\\root_forward_candidate.exe" };
static Pin providers[G2_PROVIDER_COUNT], images[_countof(role_paths)];
static HANDLE provider_grants[2 * G2_PROVIDER_COUNT];
static HANDLE image_grants[_countof(role_paths)][2];

static G2ChainTerminal receivers[2];


static BOOL hold_provider_sources(void)
{
    size_t i;
    for (i = 0; i < G2_PROVIDER_COUNT; ++i) {
        const wchar_t *path = g2_system_providers[i].path;
        if (!g2_source_lease_acquire(&providers[i], path, g2_system_providers[i].id,
                                     g2_system_providers[i].bytes, g2_system_providers[i].sha256))
            return FALSE;
        provider_grants[2 * i] = g2_source_observer_duplicate(providers[i].handle, TRUE);
        provider_grants[2 * i + 1] = g2_source_map_grant(providers[i].handle);
        if (!provider_grants[2 * i] || !provider_grants[2 * i + 1])
            return FALSE;
    }
    return TRUE;
}

static BOOL hold_inspection_image(size_t role, const wchar_t *expected)
{
    size_t i;
    char sha[65];
    const wchar_t *path = role_paths[role];
    Pin *image = &images[role];
    if (wcslen(expected) != 64)
        return fail("INSPECTION_IMAGE_DIGEST_LENGTH", 0);
    for (i = 0; i < 64; ++i) {
        if (expected[i] > 127)
            return fail("INSPECTION_IMAGE_DIGEST_ASCII", 0);
        sha[i] = (char)expected[i];
    }
    sha[64] = 0;
    if (!valid_digest(sha))
        return fail("INSPECTION_IMAGE_DIGEST_VALUE", 0);
    image->handle = open_file(path, GENERIC_READ | READ_CONTROL, FILE_SHARE_READ,
                              OPEN_EXISTING, FALSE, FALSE, NULL);
    if (!image->handle || !file_identity(image->handle, path, &image->identity, FALSE))
        return FALSE;
    if (image->identity.bytes < 4096 || image->identity.bytes > 1048576 ||
        !hash_handle(image->handle, &image->identity, image->sha, NULL, 0) ||
        strcmp(sha, image->sha) != 0)
        return fail("INSPECTION_IMAGE_BINDING", 0);
    image_grants[role][0] = g2_source_observer_duplicate(image->handle, TRUE);
    image_grants[role][1] = g2_source_map_grant(image->handle);
    return image_grants[role][0] && image_grants[role][1];
}



static BOOL run_receiver(size_t variant)
{
    HANDLE grants[G2_CHAIN_SOURCE_COUNT], wrong = NULL;
    STARTUPINFOEXW startup = {0};
    PROCESS_INFORMATION process = {0};
    FILETIME born = {0}, ended = {0}, kernel = {0}, user = {0};
    SIZE_T bytes = 0;
    wchar_t command[PATH_CAP + 640];
    int used, added;
    size_t i;
    BOOL attrs = FALSE, created = FALSE, ok = FALSE;
    DWORD waited;
    memcpy(grants, provider_grants, sizeof(provider_grants));
    memcpy(grants + _countof(provider_grants), image_grants[0], sizeof(image_grants[0]));
    if (variant == 1) {
        wrong = g2_chain_duplicate(provider_grants[1], SECTION_MAP_READ);
        if (!wrong) return FALSE;
        grants[G2_CHAIN_SOURCE_COUNT - 1] = wrong;
    }
    used = swprintf_s(command, _countof(command), L"\"%s\" %s", role_paths[0], L"--formal-provider-forward-component");
    if (used < 0) goto finish;
    for (i = 0; i < _countof(grants); ++i) {
        added = swprintf_s(command + used, _countof(command) - (size_t)used,
                           L" %llu", (unsigned long long)(UINT_PTR)grants[i]);
        if (added < 0) goto finish;
        used += added;
    }
    if (CALL(O_ATTRIBUTE_SIZE, sizeof(bytes), 0, InitializeProcThreadAttributeList(NULL, 1, 0, &bytes)) ||
        C.last_error != ERROR_INSUFFICIENT_BUFFER || !bytes || bytes > sizeof(attribute_storage)) goto finish;
    startup.lpAttributeList = (LPPROC_THREAD_ATTRIBUTE_LIST)attribute_storage;
    if (!CALL(O_ATTRIBUTE_INIT, 0, 0, InitializeProcThreadAttributeList(startup.lpAttributeList, 1, 0, &bytes))) goto finish;
    attrs = TRUE;
    if (!CALL(O_ATTRIBUTE_UPDATE, 0, 0, UpdateProcThreadAttribute(startup.lpAttributeList, 0,
              PROC_THREAD_ATTRIBUTE_HANDLE_LIST, grants, sizeof(grants), NULL, NULL))) goto finish;
    startup.StartupInfo.cb = sizeof(startup);
    if (!CALL(G2_CHAIN_CREATE_OP, 0, 0, CreateProcessW(role_paths[0], command, NULL, NULL, TRUE,
          CREATE_SUSPENDED | CREATE_NO_WINDOW | EXTENDED_STARTUPINFO_PRESENT, NULL, NULL,
          &startup.StartupInfo, &process))) goto finish;
    hold(process.hProcess, "entry_original_process");
    hold(process.hThread, "entry_original_thread");
    created = TRUE;
    receivers[variant].pid = (DWORD)CALL(O_PID, 4, 0, GetProcessId(process.hProcess));
    if (receivers[variant].pid != process.dwProcessId ||
        !CALL(O_TIMES, 32, 0, GetProcessTimes(process.hProcess, &born, &ended, &kernel, &user)) ||
        !ft64(born) || ft64(ended)) goto finish;
    receivers[variant].created = ft64(born);
    if ((DWORD)CALL(O_RESUME, 0, 0, ResumeThread(process.hThread)) != 1 || !close_held(process.hThread)) goto finish;
    waited = (DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(process.hProcess, 5000));
    if (waited != WAIT_OBJECT_0 ||
        !CALL(O_EXIT, 4, 0, GetExitCodeProcess(process.hProcess, &receivers[variant].outcome)) ||
        !CALL(O_TIMES, 32, 0, GetProcessTimes(process.hProcess, &born, &ended, &kernel, &user)) ||
        ft64(born) != receivers[variant].created || ft64(ended) < ft64(born)) goto finish;
    receivers[variant].exited = ft64(ended);
    ok = close_held(process.hProcess);
finish:
    if (!ok && created && !receivers[variant].exited) {
        C.tail = TRUE;
        if ((DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(process.hProcess, 0)) == WAIT_TIMEOUT) {
            if (!CALL(G2_CHAIN_STOP_OP, 0, 0, TerminateProcess(process.hProcess, 2)) ||
                (DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(process.hProcess, 5000)) != WAIT_OBJECT_0)
                C.uncertain = TRUE;
        }
    }
    if (attrs && !CALL(O_ATTRIBUTE_DELETE, 0, 0, (DeleteProcThreadAttributeList(startup.lpAttributeList), 1))) ok = FALSE;
    if (wrong && !close_held(wrong)) ok = FALSE;
    return ok;
}

int wmain(int argc, wchar_t **argv)
{
    size_t i, reads = 0;
    BOOL ok, closed;
    DWORD mask;
    if (argc != 2 || !g2_chain_open_meter(SOURCE_CAP, 48)) return 2;
    ok = hold_provider_sources() && hold_inspection_image(0, argv[1]) && run_receiver(0) && run_receiver(1);
    mask = receivers[0].outcome & G2_CHAIN_RESULT_BITS;
    if (ok && ((receivers[0].outcome & ~G2_CHAIN_RESULT_BITS) != G2_ROLE_SOURCE_TAG ||
               !(mask & G2_ROLE_SELF_BIT) || (mask & 7U) != 7U || receivers[1].outcome != 3))
        ok = fail("ENTRY_RECEIVER_CASE_OUTCOMES", 0);
    C.tail = TRUE;
    for (i = 0; i < G2_PROVIDER_COUNT; ++i)
        if (!same_file_end(providers[i].handle, &providers[i].identity)) ok = FALSE;
    if (!same_file_end(images[0].handle, &images[0].identity)) ok = FALSE;
    closed = release_all();
    for (i = 0; i < C.trace_count; ++i) if (C.trace[i].op == O_READ) reads++;
    appendf("{\"passed\":%s,\"issue\":", ok && closed ? "true" : "false");
    string_json(C.issue);
    appendf(",\"body_requests\":%llu,\"read_calls\":%zu,\"work_calls\":%llu,\"tail_calls\":%llu,"
            "\"peak_handles\":%zu,\"live_handles\":%zu,\"formal_starts\":0,\"cases\":[",
            (unsigned long long)C.source_read_requests, reads, (unsigned long long)C.work_calls,
            (unsigned long long)C.tail_calls, C.peak, C.live);
    for (i = 0; i < _countof(receivers); ++i)
        appendf("%s{\"pid\":%lu,\"created\":\"%llu\",\"exited\":\"%llu\",\"exit\":%lu}",
            i ? "," : "", receivers[i].pid, (unsigned long long)receivers[i].created,
            (unsigned long long)receivers[i].exited, receivers[i].outcome);
    appendf("]}\n"); fputs(C.report, stdout);
    return ok && closed && !C.report_overflow ? 0 : 2;
}
