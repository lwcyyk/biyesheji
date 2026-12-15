#define G2_FIXED_S_IMAGE L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_supervisor_v572.exe"
#define G2_FIXED_S_BYTES 278016ULL
#define G2_FIXED_S_SHA "b1c31f7ddba93d17cc4cad6621db5218a760a10acf9f8c5d345dcc647a35f142"

static BOOL root_matches_supervisor(const wchar_t *path, uint64_t bytes, const char *digest)
{
    return !_wcsicmp(path,G2_FIXED_S_IMAGE) && bytes==G2_FIXED_S_BYTES && !strcmp(digest,G2_FIXED_S_SHA);
}
