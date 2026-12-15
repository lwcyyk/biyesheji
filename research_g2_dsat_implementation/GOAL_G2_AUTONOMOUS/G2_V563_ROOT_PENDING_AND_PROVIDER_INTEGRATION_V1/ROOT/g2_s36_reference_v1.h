#define G2_FIXED_S_IMAGE L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_supervisor_v510.exe"
#define G2_FIXED_S_BYTES 271360ULL
#define G2_FIXED_S_SHA "8d4b526dc2f0ecd64530e60d5851d82064c9a668b3ece3af81bb2534575ee2c2"

static BOOL root_matches_supervisor(const wchar_t *path, uint64_t bytes, const char *digest)
{
    return !_wcsicmp(path,G2_FIXED_S_IMAGE) && bytes==G2_FIXED_S_BYTES && !strcmp(digest,G2_FIXED_S_SHA);
}
