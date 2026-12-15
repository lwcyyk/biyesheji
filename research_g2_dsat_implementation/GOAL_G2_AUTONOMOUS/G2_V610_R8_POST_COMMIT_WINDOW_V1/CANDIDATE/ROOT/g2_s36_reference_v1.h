#define G2_FIXED_S_IMAGE L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_supervisor_v610.exe"
#define G2_FIXED_S_BYTES 281088ULL
#define G2_FIXED_S_SHA "6b40e4da15dc42faa2996cd4ff22bb40d8f9c96a4598a6ab8cdc71a7546c169d"

static BOOL root_matches_supervisor(const wchar_t *path, uint64_t bytes, const char *digest)
{
    return !_wcsicmp(path,G2_FIXED_S_IMAGE) && bytes==G2_FIXED_S_BYTES && !strcmp(digest,G2_FIXED_S_SHA);
}
