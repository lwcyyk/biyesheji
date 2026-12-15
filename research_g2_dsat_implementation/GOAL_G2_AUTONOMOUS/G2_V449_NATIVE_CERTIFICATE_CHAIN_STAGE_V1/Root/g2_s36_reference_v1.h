#define G2_FIXED_S_IMAGE L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_supervisor_v449.exe"
#define G2_FIXED_S_BYTES 265216ULL
#define G2_FIXED_S_SHA "41edf2c0a055f86b43a18219223d5e9bdbc8f2665f8c7e754edf1c3ac9541326"

static BOOL root_matches_supervisor(const wchar_t *path, uint64_t bytes, const char *digest)
{
    return !_wcsicmp(path,G2_FIXED_S_IMAGE) && bytes==G2_FIXED_S_BYTES && !strcmp(digest,G2_FIXED_S_SHA);
}
