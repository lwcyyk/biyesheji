#define G2_FIXED_S_IMAGE L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_supervisor_v890.exe"
#define G2_FIXED_S_BYTES 281088ULL
#define G2_FIXED_S_SHA "44d9cde3d49bdba89237bfdf469cec213310175fa0f5bd3d12e4abc2317722a4"

static BOOL root_matches_supervisor(const wchar_t *path, uint64_t bytes, const char *digest)
{
    return !_wcsicmp(path,G2_FIXED_S_IMAGE) && bytes==G2_FIXED_S_BYTES && !strcmp(digest,G2_FIXED_S_SHA);
}
