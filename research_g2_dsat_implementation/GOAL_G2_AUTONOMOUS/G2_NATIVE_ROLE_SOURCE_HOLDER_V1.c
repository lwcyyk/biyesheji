#define wmain embedded_supervisor_main
#include "g2_native_supervisor_v22.c"
#undef wmain
#pragma warning(push)
#pragma warning(disable:4505)
#include "g2_native_role_source_inspect_v1.h"
#pragma warning(pop)

#define ROLE_BUILD_PATH RESEARCH_PATH L"\\G2_NATIVE_ROLE_SOURCE_INSPECT_BUILD_V1"

static const wchar_t *const role_paths[] = {
    ROLE_BUILD_PATH L"\\g2_native_outer_entry_v20.exe",
    ROLE_BUILD_PATH L"\\g2_native_supervisor_v23.exe"
};
static Pin providers[G2_PROVIDER_COUNT], images[_countof(role_paths)];
static HANDLE provider_grants[2 * G2_PROVIDER_COUNT];
static HANDLE image_grants[_countof(role_paths)][2];

typedef struct {
    DWORD pid, exit;
    uint64_t created, exited;
} RoleExit;
static RoleExit cases[3];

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

static BOOL inspect_role(size_t role, BOOL wrong_section, RoleExit *result)
{
    HANDLE inherited[2 * G2_ROLE_SOURCE_SLOTS];
    const wchar_t *path = role_paths[role];
    wchar_t command[PATH_CAP + 450];
    int chars, extra;
    size_t index;
    STARTUPINFOEXW startup = {0};
    PROCESS_INFORMATION process = {0};
    LPPROC_THREAD_ATTRIBUTE_LIST attrs = (LPPROC_THREAD_ATTRIBUTE_LIST)attribute_storage;
    SIZE_T needed = 0;
    FILETIME born = {0}, gone = {0}, kernel = {0}, user = {0};
    BOOL ok = FALSE;

    memcpy(inherited, provider_grants, sizeof(provider_grants));
    memcpy(inherited + _countof(provider_grants), image_grants[role], sizeof(image_grants[role]));
    if (wrong_section) {
        inherited[1] = provider_grants[3];
        inherited[3] = provider_grants[1];
    }
    chars = swprintf_s(command, _countof(command), L"\"%s\" %s", path, G2_ROLE_SOURCE_INSPECT);
    if (chars < 0)
        return fail("INSPECTION_COMMAND", 0);
    for (index = 0; index < _countof(inherited); ++index) {
        extra = swprintf_s(command + chars, _countof(command) - (size_t)chars, L" %llu",
                           (unsigned long long)(UINT_PTR)inherited[index]);
        if (extra < 0)
            return fail("INSPECTION_COMMAND", 0);
        chars += extra;
    }
    if (CALL(O_ATTRIBUTE_SIZE, sizeof(needed), 0, InitializeProcThreadAttributeList(NULL, 1, 0, &needed)) ||
        C.last_error != ERROR_INSUFFICIENT_BUFFER || !needed || needed > sizeof(attribute_storage))
        return fail("INSPECTION_ATTRIBUTES_SIZE", C.last_error);
    if (!CALL(O_ATTRIBUTE_INIT, 0, 0, InitializeProcThreadAttributeList(attrs, 1, 0, &needed)))
        return fail("INSPECTION_ATTRIBUTES_INIT", C.last_error);
    if (!CALL(O_ATTRIBUTE_UPDATE, 0, 0,
              UpdateProcThreadAttribute(attrs, 0, PROC_THREAD_ATTRIBUTE_HANDLE_LIST, inherited,
                                        sizeof(inherited), NULL, NULL))) {
        fail("INSPECTION_ATTRIBUTES_LIST", C.last_error);
        goto finish;
    }
    startup.StartupInfo.cb = sizeof(startup);
    startup.lpAttributeList = attrs;
    if (!CALL(O_CREATE, 0, 0, CreateProcessW(path, command, NULL, NULL, TRUE,
                      EXTENDED_STARTUPINFO_PRESENT | CREATE_NO_WINDOW, NULL, ROLE_BUILD_PATH,
                      &startup.StartupInfo, &process))) {
        fail("INSPECTION_CREATE", C.last_error);
        goto finish;
    }
    hold(process.hProcess, "inspection_original_process");
    hold(process.hThread, "inspection_original_primary_thread");
    result->pid = (DWORD)CALL(O_PID, sizeof(result->pid), 0, GetProcessId(process.hProcess));
    if (!result->pid || result->pid != process.dwProcessId ||
        !CALL(O_TIMES, 32, 0, GetProcessTimes(process.hProcess, &born, &gone, &kernel, &user))) {
        fail("INSPECTION_BIRTH", C.last_error);
        goto finish;
    }
    result->created = ft64(born);
    if (!close_held(process.hThread))
        goto finish;
    if ((DWORD)CALL(O_WAIT, 0, 0, WaitForSingleObject(process.hProcess, 5000)) != WAIT_OBJECT_0 ||
        !CALL(O_EXIT, sizeof(result->exit), 0, GetExitCodeProcess(process.hProcess, &result->exit)) ||
        !CALL(O_TIMES, 32, 0, GetProcessTimes(process.hProcess, &born, &gone, &kernel, &user)) ||
        !result->created || result->created != ft64(born) || result->created > ft64(gone)) {
        fail("INSPECTION_TERMINAL_OBSERVATION", C.last_error);
        goto finish;
    }
    result->exited = ft64(gone);
    ok = close_held(process.hProcess);
finish:
    if (!ok)
        C.tail = TRUE;
    if (!CALL(O_ATTRIBUTE_DELETE, 0, 0, (DeleteProcThreadAttributeList(attrs), 1)))
        return FALSE;
    return ok;
}

static BOOL exercise(const wchar_t *root_sha, const wchar_t *supervisor_sha)
{
    size_t i;
    if (!hold_provider_sources() || !hold_inspection_image(0, root_sha) ||
        !hold_inspection_image(1, supervisor_sha))
        return FALSE;
    if (!inspect_role(0, FALSE, &cases[0]) || !inspect_role(1, FALSE, &cases[1]) ||
        !inspect_role(0, TRUE, &cases[2]))
        return FALSE;
    for (i = 0; i < 2; ++i)
        if ((cases[i].exit & ~1023UL) != G2_ROLE_SOURCE_TAG || !(cases[i].exit & G2_ROLE_SELF_BIT))
            return fail("INSPECTION_POSITIVE_ROLE_EXIT", cases[i].exit);
    if (cases[2].exit != 3)
        return fail("INSPECTION_WRONG_SECTION_NOT_REJECTED", cases[2].exit);
    C.tail = TRUE;
    for (i = 0; i < G2_PROVIDER_COUNT; ++i)
        if (!same_file_end(providers[i].handle, &providers[i].identity))
            return FALSE;
    for (i = 0; i < _countof(images); ++i)
        if (!same_file_end(images[i].handle, &images[i].identity))
            return FALSE;
    return TRUE;
}

int wmain(int argc, wchar_t **argv)
{
    size_t i, reads = 0;
    BOOL ok, closed;
    if (argc != 3)
        return 2;
    C.native_work_cap = 5000;
    C.native_tail_cap = 900;
    C.clock_cap = 3000;
    C.handle_cap = 40;
    C.work_cap = 680;
    C.tail_cap = 130;
    C.read_cap = C.work_read_cap = SOURCE_CAP;
    C.deadline = 1e100;
    if (!native_take(1) || !QueryPerformanceFrequency(&C.frequency) || C.frequency.QuadPart <= 0)
        return 2;
    C.freq_calls = 1;
    C.deadline = now() + 30;
    ok = exercise(argv[1], argv[2]);
    closed = release_all();
    for (i = 0; i < C.trace_count; ++i)
        if (C.trace[i].op == O_READ)
            reads++;
    appendf("{\"passed\":%s,\"issue\":", ok && closed ? "true" : "false");
    string_json(C.issue);
    appendf(",\"issue_error\":%lu,\"body_requests\":%llu,\"read_calls\":%zu,"
            "\"work_calls\":%llu,\"tail_calls\":%llu,\"peak_handles\":%zu,\"live_handles\":%zu,"
            "\"formal_starts\":0,\"cases\":[",
            C.issue_error, (unsigned long long)C.source_read_requests, reads,
            (unsigned long long)C.work_calls, (unsigned long long)C.tail_calls, C.peak, C.live);
    for (i = 0; i < _countof(cases); ++i)
        appendf("%s{\"pid\":%lu,\"created\":\"%llu\",\"exited\":\"%llu\",\"exit\":%lu}",
                i ? "," : "", cases[i].pid, (unsigned long long)cases[i].created,
                (unsigned long long)cases[i].exited, cases[i].exit);
    appendf("]}\n");
    fputs(C.report, stdout);
    return ok && closed && !C.report_overflow ? 0 : 2;
}
