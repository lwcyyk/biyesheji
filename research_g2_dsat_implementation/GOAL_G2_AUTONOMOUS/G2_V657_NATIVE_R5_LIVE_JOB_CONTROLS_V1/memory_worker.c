#include <windows.h>
#include <stdio.h>
#include <string.h>

#define MIB (1024U * 1024U)

int main(void)
{
    SYSTEM_INFO system;
    volatile BYTE *warm;
    void *large;
    char marker = 0;
    DWORD read = 0;
    DWORD issue;

    GetSystemInfo(&system);
    warm = VirtualAlloc(NULL, 8U * MIB, MEM_RESERVE | MEM_COMMIT, PAGE_READWRITE);
    if (!warm)
        return 11;
    for (SIZE_T i = 0; i < 8U * MIB; i += system.dwPageSize)
        warm[i] = 1;
    printf("{\"event\":\"MEMORY_READY\",\"committed_and_touched\":%u}\n", 8U * MIB);
    if (fflush(stdout) != 0)
        return 12;
    if (!ReadFile(GetStdHandle(STD_INPUT_HANDLE), &marker, 1, &read, NULL) || read != 1 || marker != 'T')
        return 13;
    SetLastError(0);
    large = VirtualAlloc(NULL, 64U * MIB, MEM_RESERVE | MEM_COMMIT, PAGE_READWRITE);
    issue = large ? 0 : GetLastError();
    if (large && !VirtualFree(large, 0, MEM_RELEASE))
        return 14;
    if (!VirtualFree((void *)warm, 0, MEM_RELEASE))
        return 15;
    printf("{\"event\":\"LIMIT_RESULT\",\"requested\":%u,\"accepted\":%s,\"win32\":%lu}\n",
           64U * MIB, large ? "true" : "false", issue);
    return fflush(stdout) == 0 ? 0 : 16;
}
