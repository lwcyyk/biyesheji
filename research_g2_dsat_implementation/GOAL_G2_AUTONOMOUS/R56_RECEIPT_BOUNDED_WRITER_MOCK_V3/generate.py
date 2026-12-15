"""Extract the exact candidate helper and bind Win32 calls to test doubles."""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "R56_NATIVE_GUARD_V19_GUARDED_BOUNDED_WRITE_V1" / "role_spawn.h"
text = SOURCE.read_text(encoding="utf-8")
helper = text[text.index("typedef struct {\n    HANDLE pipe;"):text.index("static int run_role")]
assert "CancelSynchronousIo(thread)" in helper and "receipt_retain_unknown" in helper

prefix = r'''#define _WIN32_WINNT 0x0601
#include <windows.h>
#include <stdio.h>
#include <string.h>
#include <setjmp.h>
static int mode, charge_calls, create_calls, write_calls, wait_calls, cancel_calls, close_calls;
static DWORD problem;
static jmp_buf escape_point;
static int charge(ULONGLONG bytes) {
    (void)bytes;
    ++charge_calls;
    if (mode == 10 && charge_calls == 1) { problem = ERROR_NOT_ENOUGH_QUOTA; return 0; }
    return 1;
}
static int charge_close(void) { return 1; }
static int role_close(HANDLE *value) {
    ++close_calls;
    *value = NULL;
    if (mode == 9) { problem = ERROR_INVALID_HANDLE; return 0; }
    return 1;
}
static BOOL fake_write(HANDLE pipe, LPCVOID data, DWORD length, LPDWORD written, LPOVERLAPPED overlap) {
    (void)pipe; (void)data; (void)overlap;
    ++write_calls;
    if (mode == 5) { SetLastError(ERROR_ACCESS_DENIED); return FALSE; }
    *written = mode == 4 ? length - 1 : length;
    return TRUE;
}
static HANDLE fake_create(LPSECURITY_ATTRIBUTES a, SIZE_T b, LPTHREAD_START_ROUTINE fn,
                          LPVOID arg, DWORD c, LPDWORD d) {
    (void)a; (void)b; (void)c; (void)d;
    ++create_calls;
    if (mode == 6) { SetLastError(ERROR_NOT_ENOUGH_MEMORY); return NULL; }
    if (mode == 0 || mode == 4 || mode == 5 || mode == 8 || mode == 9 || mode == 11) fn(arg);
    return (HANDLE)(ULONG_PTR)123;
}
static DWORD fake_wait(HANDLE thread, DWORD timeout) {
    (void)thread; (void)timeout;
    ++wait_calls;
    if (mode == 1 || mode == 2 || mode == 3 || mode == 7 || mode == 11) {
        if (wait_calls == 1) return mode == 7 ? WAIT_FAILED : WAIT_TIMEOUT;
        if (mode == 3) return WAIT_TIMEOUT;
    }
    return WAIT_OBJECT_0;
}
static BOOL fake_cancel(HANDLE thread) {
    (void)thread;
    ++cancel_calls;
    if (mode == 2 || mode == 11) { SetLastError(ERROR_NOT_FOUND); return FALSE; }
    return TRUE;
}
static BOOL fake_exit(HANDLE thread, LPDWORD code) {
    (void)thread;
    if (mode == 8) { SetLastError(ERROR_ACCESS_DENIED); return FALSE; }
    *code = 0;
    return TRUE;
}
static void fake_sleep(DWORD milliseconds) { (void)milliseconds; longjmp(escape_point, 1); }
#define WriteFile fake_write
#define CreateThread fake_create
#define WaitForSingleObject fake_wait
#define CancelSynchronousIo fake_cancel
#define GetExitCodeThread fake_exit
#define Sleep fake_sleep
'''
suffix = r'''
int main(void) {
    volatile int ok, retained, passed = 0;
    static DWORD written;
    const char value[] = "fixed";
    for (mode = 0; mode < 12; ++mode) {
        charge_calls = create_calls = write_calls = wait_calls = cancel_calls = close_calls = 0;
        problem = 0; written = 0; ok = 0; retained = 0;
        if (setjmp(escape_point) == 0)
            ok = receipt_bounded_write((HANDLE)(ULONG_PTR)456, value, 5, &written);
        else retained = 1;
        switch (mode) {
          case 0: passed += ok && written == 5 && create_calls == 1 && wait_calls == 1 && close_calls == 1; break;
          case 1: case 2: case 7: case 11:
            passed += !ok && !retained && problem == ERROR_TIMEOUT && cancel_calls == 1 && wait_calls == 2 && close_calls == 1; break;
          case 3: passed += retained && cancel_calls == 1 && wait_calls == 2 && close_calls == 0; break;
          case 4: passed += !ok && !retained && problem == ERROR_INVALID_DATA && close_calls == 1; break;
          case 5: passed += !ok && !retained && problem == ERROR_ACCESS_DENIED && close_calls == 1; break;
          case 6: passed += !ok && !retained && create_calls == 1 && wait_calls == 0 && close_calls == 0; break;
          case 8: passed += retained && close_calls == 0; break;
          case 9: passed += retained && close_calls == 1; break;
          case 10: passed += !ok && !retained && create_calls == 0; break;
        }
    }
    printf("{\"state\":\"%s\",\"cases\":12,\"passed\":%d}\n", passed == 12 ? "PASS" : "FAIL", passed);
    return passed == 12 ? 0 : 1;
}
'''

target = HERE / "mock_control.c"
with target.open("x", encoding="utf-8", newline="\n") as stream:
    stream.write(prefix + "\n" + helper + "\n" + suffix)
with (HERE / "generation.json").open("x", encoding="utf-8") as stream:
    json.dump({"schema": "r56-receipt-bounded-writer-mock-generation/1",
               "candidate_role_spawn_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
               "extracted_helper_sha256": hashlib.sha256(helper.encode()).hexdigest(),
               "mock_source_sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
               "cases": 12, "formal_native_starts": 0}, stream, indent=2)
    stream.write("\n")
print("MOCK_SOURCE_STAGED")
