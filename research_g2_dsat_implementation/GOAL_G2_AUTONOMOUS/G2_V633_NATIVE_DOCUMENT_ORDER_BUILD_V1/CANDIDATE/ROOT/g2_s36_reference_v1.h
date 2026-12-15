#define G2_FIXED_S_IMAGE L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_supervisor_v633.exe"
#define G2_FIXED_S_BYTES 281088ULL
#define G2_FIXED_S_SHA "e2c5ef6fc156b503218f04642edddddcac372700f6b0ddfca90c3ed52fc801aa"

static BOOL root_matches_supervisor(const wchar_t *path, uint64_t bytes, const char *digest)
{
    return !_wcsicmp(path,G2_FIXED_S_IMAGE) && bytes==G2_FIXED_S_BYTES && !strcmp(digest,G2_FIXED_S_SHA);
}
