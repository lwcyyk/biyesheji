#ifndef G2_NATIVE_ROLE_SOURCE_INSPECT_V2_H
#define G2_NATIVE_ROLE_SOURCE_INSPECT_V2_H

/* Read-only inspection mode for the Root and S successors. */
#pragma warning(push)
#pragma warning(disable:4505)
#include "g2_source_lease_v1.h"
#include "g2_source_image_binding_v1.h"
#pragma warning(pop)
#include "g2_native_system_provider_catalog_v2.h"

#define G2_ROLE_SOURCE_INSPECT L"--shared-source-inspect"
#define G2_ROLE_SOURCE_SLOTS (G2_PROVIDER_COUNT + 1)
#define G2_ROLE_SOURCE_TAG 0x47000000UL
#define G2_ROLE_SELF_BIT (1UL << G2_PROVIDER_COUNT)

static BOOL g2_role_accept_handles(int argc, wchar_t **argv, HANDLE *handles)
{
    size_t index, prior;
    uint64_t number;
    DWORD granted;

    if (argc != 2 + 2 * (int)G2_ROLE_SOURCE_SLOTS)
        return fail("ROLE_SOURCE_ARGUMENT_COUNT", 0);
    for (index = 0; index < 2 * G2_ROLE_SOURCE_SLOTS; ++index) {
        if (!root_decimal(argv[index + 2], &number))
            return fail("ROLE_SOURCE_HANDLE_VALUE", 0);
        handles[index] = (HANDLE)(UINT_PTR)number;
        for (prior = 0; prior < index; ++prior)
            if (handles[prior] == handles[index])
                return fail("ROLE_SOURCE_DUPLICATE_HANDLE", 0);
        if (!root_query_handle(handles[index],
                               index % 2 ? SECTION_MAP_READ : G2_SOURCE_OBSERVER_ACCESS,
                               &granted))
            return FALSE;
        hold(handles[index], "role_source_observer_grant");
    }
    return TRUE;
}

static BOOL g2_role_snapshot(HMODULE *modules, DWORD capacity, DWORD *count)
{
    DWORD bytes = 0;
    HANDLE self = (HANDLE)(LONG_PTR)-1;

    if (!CALL(O_MODULES, capacity * (DWORD)sizeof(*modules), 0,
              K32EnumProcessModulesEx(self, modules, capacity * (DWORD)sizeof(*modules),
                                      &bytes, LIST_MODULES_ALL)) ||
        bytes == 0 || bytes > capacity * sizeof(*modules) || bytes % sizeof(*modules))
        return fail("ROLE_SOURCE_MODULE_SNAPSHOT", C.last_error);
    *count = bytes / (DWORD)sizeof(*modules);
    return TRUE;
}

static BOOL g2_role_bind_modules(HANDLE *handles, DWORD *matched)
{
    HMODULE modules[16], final[16];
    DWORD count, end_count, index, other, chars;
    wchar_t self_path[PATH_CAP], path[PATH_CAP];
    HANDLE self = (HANDLE)(LONG_PTR)-1;

    chars = (DWORD)CALL(O_SELF_IMAGE, sizeof(self_path), 0,
                        GetModuleFileNameW(NULL, self_path, PATH_CAP));
    if (!chars || chars >= PATH_CAP || !safe_path(self_path))
        return fail("ROLE_SOURCE_SELF_PATH", C.last_error);
    if (!g2_role_snapshot(modules, _countof(modules), &count))
        return FALSE;

    for (index = 0; index < count; ++index) {
        size_t slot = 0;
        Identity observed;
        HMODULE retained = NULL;
        LONG status = 0;
        BOOL bound, released;

        chars = (DWORD)CALL(O_MODULE_NAME, sizeof(path), 0,
                            K32GetModuleFileNameExW(self, modules[index], path, PATH_CAP));
        if (!chars || chars >= PATH_CAP)
            return fail("ROLE_SOURCE_MODULE_PATH", C.last_error);
        if (_wcsicmp(path, self_path) == 0) {
            slot = G2_PROVIDER_COUNT;
        } else {
            while (slot < G2_PROVIDER_COUNT && _wcsicmp(path, g2_system_providers[slot].path) != 0)
                slot++;
            if (slot == G2_PROVIDER_COUNT)
                return fail("ROLE_SOURCE_MODULE_UNKNOWN", 0);
        }
        if ((*matched & (1UL << slot)) != 0)
            return fail("ROLE_SOURCE_DUPLICATE_MODULE", 0);
        if (!file_identity(handles[2 * slot], path, &observed, FALSE) || observed.bytes <= 0)
            return FALSE;
        if (slot < G2_PROVIDER_COUNT &&
            !g2_source_identity_matches(&observed, g2_system_providers[slot].id,
                                        g2_system_providers[slot].bytes))
            return fail("ROLE_SOURCE_FILE_ID_OR_LENGTH", 0);
        if (slot == G2_PROVIDER_COUNT) {
            retained = (HMODULE)(ULONG_PTR)CALL(G2_OP_MODULE_HOLD, 0, 0, GetModuleHandleW(NULL));
        } else if (!CALL(G2_OP_MODULE_HOLD, 0, 0,
                         GetModuleHandleExW(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS,
                                           (LPCWSTR)modules[index], &retained))) {
            return fail("ROLE_SOURCE_IMAGE_RETAIN", C.last_error);
        }
        bound = retained == modules[index] &&
                g2_map_same_backing(retained, handles[2 * slot + 1], &status) && status == 0;
        if (!bound)
            C.tail = TRUE;
        released = slot == G2_PROVIDER_COUNT ||
                   CALL(G2_OP_MODULE_RELEASE, 0, 0, FreeLibrary(retained)) != 0;
        if (!released)
            return fail("ROLE_SOURCE_IMAGE_RELEASE", C.last_error);
        if (!bound)
            return fail("ROLE_SOURCE_WRONG_BACKING", (DWORD)status);
        *matched |= 1UL << slot;
    }
    if (!(*matched & G2_ROLE_SELF_BIT) || !g2_role_snapshot(final, _countof(final), &end_count) ||
        count != end_count)
        return fail("ROLE_SOURCE_SET_CHANGED", 0);
    for (index = 0; index < count; ++index) {
        for (other = 0; other < end_count && modules[index] != final[other]; ++other)
            ;
        if (other == end_count)
            return fail("ROLE_SOURCE_SET_CHANGED", 0);
    }
    return TRUE;
}

static int g2_role_source_inspect(int argc, wchar_t **argv)
{
    HANDLE handles[2 * G2_ROLE_SOURCE_SLOTS];
    DWORD matched = 0;
    BOOL ok, closed;

    C.native_work_cap = 3000;
    C.native_tail_cap = 600;
    C.clock_cap = 1900;
    C.handle_cap = (DWORD)_countof(handles);
    C.work_cap = 450;
    C.tail_cap = 90;
    C.deadline = 1e100;
    if (!native_take(1) || !QueryPerformanceFrequency(&C.frequency) || C.frequency.QuadPart <= 0)
        return 2;
    C.freq_calls = 1;
    C.deadline = now() + 30;

    ok = g2_role_accept_handles(argc, argv, handles) && g2_role_bind_modules(handles, &matched);
    closed = release_all();
    if (ok && closed && !C.source_read_requests && !C.issue[0])
        return (int)(G2_ROLE_SOURCE_TAG | matched);
    if (closed && !strcmp(C.issue, "ROLE_SOURCE_WRONG_BACKING") && C.issue_error == 0xC00000D4UL)
        return 3;
    return 2;
}

#endif
