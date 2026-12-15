#define G2_FIXED_S_IMAGE L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_supervisor_v971.exe"
#define G2_FIXED_S_BYTES 281088ULL
#define G2_FIXED_S_SHA "4f3c2a087b89130ac4998b9549aa999b596680c227da923dc3e175b5e57904ba"

static BOOL root_matches_supervisor(const wchar_t *path, uint64_t bytes, const char *digest)
{
    return !_wcsicmp(path,G2_FIXED_S_IMAGE) && bytes==G2_FIXED_S_BYTES && !strcmp(digest,G2_FIXED_S_SHA);
}
