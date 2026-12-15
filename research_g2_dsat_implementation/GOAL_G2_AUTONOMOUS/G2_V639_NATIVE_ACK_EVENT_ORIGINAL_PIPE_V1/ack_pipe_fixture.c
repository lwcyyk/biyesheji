#include <windows.h>
#include <wchar.h>
#include "g2_observer_ack_event_v1.h"

static BOOL read_marker(HANDLE input, char expected)
{
    DWORD done = 0;
    char marker = 0;
    return ReadFile(input, &marker, 1, &done, NULL) && done == 1 && marker == expected;
}

static BOOL write_frame(HANDLE output, const char *body, DWORD bytes)
{
    DWORD done = 0;
    return WriteFile(output, body, bytes, &done, NULL) && done == bytes;
}

int wmain(int argc, wchar_t **argv)
{
    HANDLE input = GetStdHandle(STD_INPUT_HANDLE);
    static const char note[] = "ordinary ACK fixture stderr\n";
    FILETIME born, ended, kernel, user;
    uint64_t issuer_created, entry_created;
    uint32_t entry_pid;
    char frame[G2_OBSERVER_ACK_EVENT_CAP];
    int width;

    if (argc == 2 && wcscmp(argv[1], L"entry-fixture") == 0)
        return read_marker(input, 'Q') ? 0 : 10;
    if (argc != 4 || (wcscmp(argv[1], L"emit-exact") && wcscmp(argv[1], L"emit-wrong-birth")))
        return 11;
    entry_pid = (uint32_t)wcstoul(argv[2], NULL, 10);
    entry_created = (uint64_t)wcstoull(argv[3], NULL, 10);
    if (wcscmp(argv[1], L"emit-wrong-birth") == 0)
        ++entry_created;
    if (!read_marker(input, 'A') || !GetProcessTimes(GetCurrentProcess(), &born, &ended, &kernel, &user))
        return 12;
    issuer_created = ((uint64_t)born.dwHighDateTime << 32) | born.dwLowDateTime;
    width = g2_format_observer_ack_event(frame, sizeof(frame), GetCurrentProcessId(), issuer_created,
                                        entry_pid, entry_created);
    if (!width || !write_frame(GetStdHandle(STD_OUTPUT_HANDLE), frame, (DWORD)width) ||
        !write_frame(GetStdHandle(STD_ERROR_HANDLE), note, (DWORD)(sizeof(note) - 1)))
        return 13;
    return read_marker(input, 'Q') ? 0 : 14;
}
