#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <wchar.h>
#include "g2_s36_reference_v1.h"

int wmain(void)
{
    const char *old = "76a25a6b3152aed0a960e5db3ed7cadaaa3203647f730c214576635de9f45749";
    const wchar_t *old_path = L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_supervisor_v35.exe";
    if (!root_matches_supervisor(G2_FIXED_S_IMAGE, G2_FIXED_S_BYTES, G2_FIXED_S_SHA) ||
        root_matches_supervisor(old_path, G2_FIXED_S_BYTES, G2_FIXED_S_SHA) ||
        root_matches_supervisor(G2_FIXED_S_IMAGE, 263168ULL, G2_FIXED_S_SHA) ||
        root_matches_supervisor(G2_FIXED_S_IMAGE, G2_FIXED_S_BYTES, old) ||
        root_matches_supervisor(old_path, 263168ULL, old))
        return 2;
    puts("{\"accepted_new\":1,\"rejected_mixed_or_old\":4,\"formal_starts\":0}");
    return 0;
}
