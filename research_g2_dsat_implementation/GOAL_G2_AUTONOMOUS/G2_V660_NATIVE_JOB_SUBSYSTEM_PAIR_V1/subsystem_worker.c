#include <windows.h>

void WINAPI fixture_entry(void)
{
    static const char ready[] = "{\"event\":\"SUBSYSTEM_READY\"}\n";
    DWORD sent = 0;
    DWORD received = 0;
    char marker = 0;

    if (!WriteFile(GetStdHandle(STD_OUTPUT_HANDLE), ready, (DWORD)(sizeof(ready) - 1), &sent, NULL)
        || sent != sizeof(ready) - 1)
        ExitProcess(21);
    if (!ReadFile(GetStdHandle(STD_INPUT_HANDLE), &marker, 1, &received, NULL)
        && GetLastError() != ERROR_BROKEN_PIPE)
        ExitProcess(22);
    ExitProcess(received == 0 ? 0 : 23);
}
