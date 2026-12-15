#define G2_FIXED_S_IMAGE L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_supervisor_v640.exe"
#define G2_FIXED_S_BYTES 281088ULL
#define G2_FIXED_S_SHA "d99d53de6da56fe1d06758bb68867fd3f3ba623e1f1474d265856802bf4dc123"

static BOOL root_matches_supervisor(const wchar_t *path, uint64_t bytes, const char *digest)
{
    return !_wcsicmp(path,G2_FIXED_S_IMAGE) && bytes==G2_FIXED_S_BYTES && !strcmp(digest,G2_FIXED_S_SHA);
}
