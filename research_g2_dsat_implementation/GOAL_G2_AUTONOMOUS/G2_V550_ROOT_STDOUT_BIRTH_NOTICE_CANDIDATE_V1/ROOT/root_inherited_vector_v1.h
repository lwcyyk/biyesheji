#ifndef G2_ROOT_INHERITED_VECTOR_V1_H
#define G2_ROOT_INHERITED_VECTOR_V1_H

/* Pure shape validation only. A successful result does not attest that a
   value names a live handle, its rights, source, owner, or close outcome. */
#include <stdint.h>
#include <stddef.h>
#include <wchar.h>

enum { G2_ROOT_VECTOR_COUNT = 41, G2_ROOT_PROVIDER_HANDLES = 22, G2_ROOT_OBSERVE_ARGC = 60 };
typedef struct { uintptr_t handles[G2_ROOT_VECTOR_COUNT]; size_t count; } G2RootVector;

static int g2_root_vector_decimal(const wchar_t *s, uintptr_t *out)
{
    uint64_t value = 0;
    size_t i;
    if (!s || !*s || !out) return 0;
    for (i = 0; s[i]; ++i) {
        unsigned d;
        if (i >= 20 || s[i] < L'0' || s[i] > L'9') return 0;
        d = (unsigned)(s[i] - L'0');
        if (value > (UINT64_MAX - d) / 10) return 0;
        value = value * 10 + d;
    }
    if (!value || value > (uint64_t)(UINTPTR_MAX - 16)) return 0;
    *out = (uintptr_t)value;
    return 1;
}

static int g2_root_stdout_id_shape(const wchar_t *id)
{
    size_t i=0;
    if(!id)return 0;
    for(;i<48;++i)
        if(!((id[i]>=L'0'&&id[i]<=L'9')||(id[i]>=L'a'&&id[i]<=L'f')))return 0;
    return id[i]==0;
}
static int g2_root_vector_shape(int argc, const wchar_t *const *argv,
                                const uintptr_t standard[3], G2RootVector *out)
{
    static const int indices[] = {5,7,13,14,16,17,19,20,22,23,26,27};
    G2RootVector candidate = {{0}, 0};
    size_t i, j;
    if (!out) return 0;
    *out = candidate;
    if (!argv || !standard || argc != G2_ROOT_OBSERVE_ARGC ||
        !argv[1] || wcscmp(argv[1], L"--observe") ||
        !argv[4] || wcscmp(argv[4], L"--root-parent") ||
        !argv[6] || wcscmp(argv[6], L"--root-job") ||
        !argv[8] || wcscmp(argv[8], L"--root-pid") ||
        !argv[10] || wcscmp(argv[10], L"--root-created") ||
        !argv[12] || wcscmp(argv[12], L"--external-raw") ||
        !argv[25] || wcscmp(argv[25], L"--root-source") ||
        !argv[28] || wcscmp(argv[28], L"--formal-providers") ||
        !argv[51] || wcscmp(argv[51], L"--parent-source") ||
        !argv[54] || wcscmp(argv[54], L"--receipt-reader") ||
        !argv[56] || wcscmp(argv[56], L"--receipt-observer") ||
        !argv[58] || wcscmp(argv[58], L"--root-stdout-id") ||
        !g2_root_stdout_id_shape(argv[59])) return 0;
    for (i = 0; i < 3; ++i) candidate.handles[candidate.count++] = standard[i];
    for (i = 0; i < sizeof(indices) / sizeof(indices[0]); ++i)
        if (!g2_root_vector_decimal(argv[indices[i]], &candidate.handles[candidate.count++])) return 0;
    for (i = 29; i < 51; ++i)
        if (!g2_root_vector_decimal(argv[i], &candidate.handles[candidate.count++])) return 0;
    for (i = 52; i < 54; ++i)
        if (!g2_root_vector_decimal(argv[i], &candidate.handles[candidate.count++])) return 0;
    if (!g2_root_vector_decimal(argv[55], &candidate.handles[candidate.count++]) ||
        !g2_root_vector_decimal(argv[57], &candidate.handles[candidate.count++])) return 0;
    if (candidate.count != G2_ROOT_VECTOR_COUNT) return 0;
    for (i = 0; i < candidate.count; ++i) {
        if (!candidate.handles[i] || candidate.handles[i] > UINTPTR_MAX - 16) return 0;
        for (j = 0; j < i; ++j) if (candidate.handles[j] == candidate.handles[i]) return 0;
    }
    *out = candidate;
    return 1;
}
#endif
