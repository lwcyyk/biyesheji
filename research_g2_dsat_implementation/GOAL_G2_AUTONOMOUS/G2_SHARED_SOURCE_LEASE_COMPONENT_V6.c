/* Read-only component for eight Origin15 objects and the observed V6 kernel.appcore object. */
#define wmain embedded_supervisor_main
#include "g2_native_supervisor_v22.c"
#undef wmain
#include "g2_source_lease_v1.h"
#include "g2_source_image_binding_v1.h"

static const struct {
    const wchar_t *path;
    const char *identity;
    uint64_t bytes;
    const char *sha256;
} providers[] = {
    { L"C:\\Windows\\SYSTEM32\\ntdll.dll", "5eecea8decea5eb1e5592200000001000000000000000000", 2575008, "a0f81bf5c610c0ff0a550adc020a58446f214790c748057bb575042e972e6a34" },
    { L"C:\\Windows\\System32\\KERNEL32.DLL", "5eecea8decea5eb1cb532200000001000000000000000000", 862016, "970e5e15eed7d53c8b88e06ddc71884c31804f1cb5286abf01fbce39b7f0e29f" },
    { L"C:\\Windows\\System32\\KERNELBASE.dll", "5eecea8decea5eb1dd532200000001000000000000000000", 4288152, "9eb6768c3020992f8f616f7edfead6254dd6d4c6042d1468d790ec3004cb4bbc" },
    { L"C:\\Windows\\SYSTEM32\\apphelp.dll", "5eecea8decea5eb16e422200000001000000000000000000", 678520, "055a5f86aae369ab44d0deebac7cc2104b4ab328718f3c028625bd63984cba32" },
    { L"C:\\Windows\\System32\\ADVAPI32.dll", "5eecea8decea5eb11a422200000001000000000000000000", 795272, "85dcf04481d8362bc3b47b9a63db52d7ed9d5af90a28cf3532d9354e568d26a6" },
    { L"C:\\Windows\\System32\\msvcrt.dll", "5eecea8decea5eb1b36d1b00000045000000000000000000", 716104, "fc1447db4e4814cbcb002179a8003a41f383fc417879f628727043cab8c25093" },
    { L"C:\\Windows\\System32\\sechost.dll", "5eecea8decea5eb1bb5f2200000001000000000000000000", 716136, "bfba167e580dd8ceecc0ebf6087fc6dfac4e3a0d5fe53494ae26e7313df00878" },
    { L"C:\\Windows\\System32\\RPCRT4.dll", "5eecea8decea5eb1c75e2200000001000000000000000000", 1182928, "35fa5f92f985cba9b33bc5f17968211d84ebb910d639ba2db8f35596befca6a6" },
    { L"C:\\Windows\\System32\\kernel.appcore.dll", "5eecea8decea5eb1ca532200000001000000000000000000", 132512, "5da68e8d50b02fb8c90cf3bcd3c511723fc433612d0a441071b6e31f9544cf8d" },
};

#define PROVIDER_COUNT (sizeof(providers) / sizeof(providers[0]))
#define FIXED_READ_REQUESTS 11946657

static Pin leases[PROVIDER_COUNT];
static HANDLE observers[2 * PROVIDER_COUNT];
static DWORD access[PROVIDER_COUNT];
#include "G2_SHARED_SOURCE_IMAGE_HANDOFF_V3.h"

static BOOL exercise(void)
{
    size_t index;
    uint64_t reads;

    for (index = 0; index < PROVIDER_COUNT; ++index) {
        if (!g2_source_lease_acquire(&leases[index], providers[index].path,
                                     providers[index].identity, providers[index].bytes,
                                     providers[index].sha256))
            return FALSE;
    }
    if (C.source_read_requests != FIXED_READ_REQUESTS)
        return fail("FIXED_SINGLE_BODY_READ_VECTOR", 0);
    reads = C.source_read_requests;

    for (index = 0; index < PROVIDER_COUNT; ++index) {
        Identity observed;
        unsigned next = (unsigned)((index + 1) % PROVIDER_COUNT);

        observers[index] = g2_source_observer_duplicate(leases[index].handle, TRUE);
        if (!observers[index] ||
            !g2_source_observer_identity(observers[index], providers[index].path,
                                         &observed, &access[index]))
            return FALSE;
        if (!g2_source_identity_matches(&observed, providers[index].identity, providers[index].bytes) ||
            g2_source_identity_matches(&observed, providers[next].identity, providers[index].bytes) ||
            g2_source_identity_matches(&observed, providers[index].identity, providers[index].bytes + 1))
            return fail("SHARED_SOURCE_OBSERVER_IDENTITY", 0);
        observers[PROVIDER_COUNT + index] = g2_source_map_grant(leases[index].handle);
        if (!observers[PROVIDER_COUNT + index])
            return FALSE;
    }

    if (!observer_handoff())
        return FALSE;
    if (C.live != PROVIDER_COUNT)
        return fail("ORIGINAL_GUARDS_NOT_RETAINED", 0);
    for (index = 0; index < PROVIDER_COUNT; ++index) {
        if (!same_file_end(leases[index].handle, &leases[index].identity))
            return FALSE;
    }
    return C.source_read_requests == reads;
}

int wmain(int argc, wchar_t **argv)
{
    size_t body_calls = 0, index;
    BOOL ok, closed;
    BOOL child = argc >= 2 && wcscmp(argv[1], L"--observe") == 0;
    if (!child && argc != 1)
        return 2;
    C.native_work_cap = 2400;
    C.native_tail_cap = 640;
    C.clock_cap = 1600;
    C.handle_cap = 29;
    C.work_cap = 400;
    C.tail_cap = 100;
    C.read_cap = C.work_read_cap = child ? 0 : FIXED_READ_REQUESTS;
    C.tail_read_cap = C.write_cap = 0;
    C.deadline = 1e100;
    if (!native_take(1) || !QueryPerformanceFrequency(&C.frequency) || C.frequency.QuadPart <= 0)
        return 2;
    C.freq_calls = 1;
    C.deadline = now() + 30;

    if (child) {
        DWORD observed = observer_image_child(argc, argv);
        closed = release_all();
        return observed && closed ? (int)observed : 2;
    }
    ok = exercise();
    closed = release_all();
    for (index = 0; index < C.trace_count; ++index)
        if (C.trace[index].op == O_READ)
            body_calls++;

    appendf("{\"passed\":%s,\"first_issue\":", ok && closed ? "true" : "false");
    string_json(C.issue);
    appendf(",\"issue_error\":%lu,\"source_requested_bytes\":%llu,\"source_read_calls\":%zu,"
            "\"body_reads_in_tail\":%llu,\"work_calls\":%llu,\"tail_calls\":%llu,"
            "\"peak_held_handles\":%zu,\"live_handles\":%zu,\"originals_closed\":%s,"
            "\"formal_starts\":0,\"fixture_image_mask\":%lu,\"fixture_natural_image_mask\":%lu,\"fixture_different_object_rejected\":%s,\"observer\":{\"pid\":%lu,\"created\":\"%llu\",\"exited\":\"%llu\",\"exit\":%lu},\"providers\":[",
            C.issue_error, (unsigned long long)C.source_read_requests, body_calls,
            (unsigned long long)C.source_tail_read, (unsigned long long)C.work_calls,
            (unsigned long long)C.tail_calls, C.peak, C.live, closed ? "true" : "false", fixture_image_mask, fixture_natural_image_mask,
            fixture_image_mask ? "true" : "false", observer_pid,
            (unsigned long long)observer_created, (unsigned long long)observer_exited, observer_exit);
    for (index = 0; index < PROVIDER_COUNT; ++index) {
        char identity[49];
        identity_text(leases[index].identity.id, identity);
        appendf("%s{\"path\":", index ? "," : "");
        wide_json(providers[index].path);
        appendf(",\"identity\":\"%s\",\"bytes\":%lld,\"sha256\":\"%s\",\"metadata_mask\":%lu}",
                identity, (long long)leases[index].identity.bytes, leases[index].sha, access[index]);
    }
    appendf("]}\n");
    fputs(C.report, stdout);
    return ok && closed && !C.report_overflow ? 0 : 2;
}
