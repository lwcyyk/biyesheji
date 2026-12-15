#define G2_FIXED_S_IMAGE L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_supervisor_v607.exe"
#define G2_FIXED_S_BYTES 281088ULL
#define G2_FIXED_S_SHA "ad26843c23efe68750bab617ff7ff6ac1c8f1f5ef491b788b7311c13ffcb4260"

static BOOL root_matches_supervisor(const wchar_t *path, uint64_t bytes, const char *digest)
{
    return !_wcsicmp(path,G2_FIXED_S_IMAGE) && bytes==G2_FIXED_S_BYTES && !strcmp(digest,G2_FIXED_S_SHA);
}
