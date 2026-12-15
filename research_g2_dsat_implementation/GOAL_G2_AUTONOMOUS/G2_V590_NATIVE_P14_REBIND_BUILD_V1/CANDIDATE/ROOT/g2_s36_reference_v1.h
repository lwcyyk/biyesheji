#define G2_FIXED_S_IMAGE L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_supervisor_v590.exe"
#define G2_FIXED_S_BYTES 278016ULL
#define G2_FIXED_S_SHA "fa975a0276861a378e0acf8f9be6e1ca3f85193632e9d0933ddf46db66a944d6"

static BOOL root_matches_supervisor(const wchar_t *path, uint64_t bytes, const char *digest)
{
    return !_wcsicmp(path,G2_FIXED_S_IMAGE) && bytes==G2_FIXED_S_BYTES && !strcmp(digest,G2_FIXED_S_SHA);
}
