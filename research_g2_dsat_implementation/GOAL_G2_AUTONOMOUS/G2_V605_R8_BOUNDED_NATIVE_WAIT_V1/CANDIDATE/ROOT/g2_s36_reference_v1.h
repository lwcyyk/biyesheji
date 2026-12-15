#define G2_FIXED_S_IMAGE L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_supervisor_v605.exe"
#define G2_FIXED_S_BYTES 278528ULL
#define G2_FIXED_S_SHA "8ad485d58378441ff65f15cc9847d6cb66da0358d18d07850ade215e91eb4816"

static BOOL root_matches_supervisor(const wchar_t *path, uint64_t bytes, const char *digest)
{
    return !_wcsicmp(path,G2_FIXED_S_IMAGE) && bytes==G2_FIXED_S_BYTES && !strcmp(digest,G2_FIXED_S_SHA);
}
