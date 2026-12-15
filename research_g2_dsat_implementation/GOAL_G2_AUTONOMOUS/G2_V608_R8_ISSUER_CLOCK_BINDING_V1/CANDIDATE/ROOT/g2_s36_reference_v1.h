#define G2_FIXED_S_IMAGE L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_supervisor_v608.exe"
#define G2_FIXED_S_BYTES 281088ULL
#define G2_FIXED_S_SHA "0783bbbb76c2f4f54bb44c10c19d27ca1d69780b36d51b1928b72b186c33c133"

static BOOL root_matches_supervisor(const wchar_t *path, uint64_t bytes, const char *digest)
{
    return !_wcsicmp(path,G2_FIXED_S_IMAGE) && bytes==G2_FIXED_S_BYTES && !strcmp(digest,G2_FIXED_S_SHA);
}
