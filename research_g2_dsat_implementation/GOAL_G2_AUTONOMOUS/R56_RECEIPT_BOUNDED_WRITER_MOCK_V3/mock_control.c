#define _WIN32_WINNT 0x0601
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

typedef struct {
    HANDLE pipe;
    const char *data;
    DWORD length, written, error;
    BOOL ok;
} receipt_write_context;

static DWORD WINAPI receipt_writer_main(LPVOID value) {
    receipt_write_context *context = (receipt_write_context *)value;
    SetLastError(ERROR_SUCCESS);
    context->ok = WriteFile(context->pipe, context->data, context->length, &context->written, NULL);
    context->error = context->ok ? ERROR_SUCCESS : GetLastError();
    return 0;
}

static void receipt_retain_unknown(const char *reason, DWORD error) {
    printf("{\"phase\":\"RECEIPT_UNKNOWN_RETAINED\",\"reason\":\"%s\",\"error\":%lu}\n",
           reason, (unsigned long)error);
    fflush(stdout);
    for (;;) Sleep(30000);
}

static int receipt_bounded_write(HANDLE pipe, const char *data, DWORD length, DWORD *written) {
    receipt_write_context context;
    HANDLE thread;
    DWORD wait = WAIT_FAILED, thread_exit = STILL_ACTIVE;
    memset(&context, 0, sizeof(context));
    context.pipe = pipe; context.data = data; context.length = length;
    /* Reserve the synchronous write and thread creation before dispatch. */
    if (!charge(0) || !charge(0)) return 0;
    thread = CreateThread(NULL, 0, receipt_writer_main, &context, 0, NULL);
    if (!thread) { problem = GetLastError(); return 0; }
    if (charge(0)) wait = WaitForSingleObject(thread, 1500);
    if (wait != WAIT_OBJECT_0) {
        if (!charge_close()) receipt_retain_unknown("CANCEL_BUDGET", problem);
        (void)CancelSynchronousIo(thread);
        if (!charge_close()) receipt_retain_unknown("WAIT_BUDGET", problem);
        wait = WaitForSingleObject(thread, 2000);
        if (wait != WAIT_OBJECT_0) receipt_retain_unknown("WRITER_TERMINAL", wait);
        if (!role_close(&thread)) receipt_retain_unknown("WRITER_CLOSE", problem);
        problem = ERROR_TIMEOUT;
        return 0;
    }
    if (!charge(4) || !GetExitCodeThread(thread, &thread_exit) || thread_exit == STILL_ACTIVE)
        receipt_retain_unknown("WRITER_EXIT", GetLastError());
    if (!role_close(&thread)) receipt_retain_unknown("WRITER_CLOSE", problem);
    if (thread_exit != 0 || !context.ok || context.written != length) {
        problem = context.error ? context.error : ERROR_INVALID_DATA;
        return 0;
    }
    *written = context.written;
    printf("{\"phase\":\"RECEIPT_WRITER_TERMINAL\",\"bytes\":%lu}\n", (unsigned long)*written);
    if (fflush(stdout) != 0) { problem = ERROR_WRITE_FAULT; return 0; }
    return 1;
}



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
