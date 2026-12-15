#define G2_FIXED_S_IMAGE L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_supervisor_v654.exe"
#define G2_FIXED_S_BYTES 281088ULL
#define G2_FIXED_S_SHA "2679d06a2d657fe8d062549201ad7fe327ea022113deafb1441ffbae1973ed07"

static BOOL root_matches_supervisor(const wchar_t *path, uint64_t bytes, const char *digest)
{
    return !_wcsicmp(path,G2_FIXED_S_IMAGE) && bytes==G2_FIXED_S_BYTES && !strcmp(digest,G2_FIXED_S_SHA);
}
