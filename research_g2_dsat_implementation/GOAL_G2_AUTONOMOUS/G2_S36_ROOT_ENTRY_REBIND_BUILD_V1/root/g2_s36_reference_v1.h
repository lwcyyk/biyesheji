#define G2_FIXED_S_IMAGE L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_supervisor_v36.exe"
#define G2_FIXED_S_BYTES 263680ULL
#define G2_FIXED_S_SHA "d4a4dccf565700f8463bbd5bd778b0cc9da01c82382e8fca1f8600311636043f"

static BOOL root_matches_supervisor(const wchar_t *path, uint64_t bytes, const char *digest)
{
    return !_wcsicmp(path,G2_FIXED_S_IMAGE) && bytes==G2_FIXED_S_BYTES && !strcmp(digest,G2_FIXED_S_SHA);
}
