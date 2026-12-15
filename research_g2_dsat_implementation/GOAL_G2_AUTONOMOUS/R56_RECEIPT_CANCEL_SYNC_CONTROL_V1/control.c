/* Standalone synthetic control; no formal roles or project inputs. */
#define _WIN32_WINNT 0x0601
#include <windows.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef struct {
    HANDLE pipe;
    BYTE *buffer;
    DWORD length;
    DWORD written;
    DWORD error;
    BOOL ok;
} write_context;

static DWORD WINAPI writer_main(LPVOID parameter) {
    write_context *context = (write_context *)parameter;
    SetLastError(ERROR_SUCCESS);
    context->ok = WriteFile(context->pipe, context->buffer, context->length,
                            &context->written, NULL);
    context->error = context->ok ? ERROR_SUCCESS : GetLastError();
    return 0;
}

static void preserve_unknown(const char *stage, DWORD error) {
    printf("{\"state\":\"UNKNOWN_RETAINED\",\"stage\":\"%s\",\"error\":%lu}\n",
           stage, (unsigned long)error);
    fflush(stdout);
    for (;;) Sleep(30000);
}

static int run_case(const char *name, DWORD length, int expect_block) {
    HANDLE reader = NULL, writer = NULL, thread = NULL;
    DWORD wait, after_cancel = 0, cancel_error = 0, thread_exit = STILL_ACTIVE;
    BOOL cancel_called = FALSE, cancel_ok = FALSE, reader_closed, writer_closed, thread_closed;
    write_context context;
    memset(&context, 0, sizeof(context));
    context.length = length;
    context.buffer = (BYTE *)HeapAlloc(GetProcessHeap(), 0, length);
    if (!context.buffer) return 0;
    memset(context.buffer, 'X', length);
    if (!CreatePipe(&reader, &writer, NULL, 1024))
        preserve_unknown("PIPE_CREATE_OUTPUT_SLOTS", GetLastError());
    context.pipe = writer;
    thread = CreateThread(NULL, 0, writer_main, &context, 0, NULL);
    if (!thread) {
        DWORD error = GetLastError();
        reader_closed = CloseHandle(reader);
        writer_closed = CloseHandle(writer);
        HeapFree(GetProcessHeap(), 0, context.buffer);
        printf("{\"state\":\"THREAD_CREATE_FAIL\",\"case\":\"%s\",\"error\":%lu,\"reader_closed\":%s,\"writer_closed\":%s}\n",
               name, (unsigned long)error, reader_closed ? "true" : "false", writer_closed ? "true" : "false");
        if (!reader_closed || !writer_closed) preserve_unknown("PIPE_CLOSE_UNCONFIRMED", 0);
        return 0;
    }
    wait = WaitForSingleObject(thread, 250);
    if (wait != WAIT_OBJECT_0) {
        cancel_called = TRUE;
        SetLastError(ERROR_SUCCESS);
        cancel_ok = CancelSynchronousIo(thread);
        cancel_error = cancel_ok ? ERROR_SUCCESS : GetLastError();
        after_cancel = WaitForSingleObject(thread, 3000);
        if (after_cancel != WAIT_OBJECT_0)
            preserve_unknown("WRITER_TERMINAL_UNCONFIRMED", after_cancel);
    }
    if (!GetExitCodeThread(thread, &thread_exit) || thread_exit == STILL_ACTIVE)
        preserve_unknown("WRITER_EXIT_UNCONFIRMED", GetLastError());
    thread_closed = CloseHandle(thread);
    reader_closed = CloseHandle(reader);
    writer_closed = CloseHandle(writer);
    if (!HeapFree(GetProcessHeap(), 0, context.buffer))
        preserve_unknown("BUFFER_RELEASE_UNCONFIRMED", GetLastError());
    printf("{\"case\":\"%s\",\"length\":%lu,\"initial_wait\":%lu,"
           "\"cancel_called\":%s,\"cancel_ok\":%s,\"cancel_error\":%lu,"
           "\"after_cancel_wait\":%lu,\"write_ok\":%s,\"written\":%lu,\"write_error\":%lu,"
           "\"thread_exit\":%lu,\"thread_closed\":%s,\"reader_closed\":%s,\"writer_closed\":%s}\n",
           name, (unsigned long)length, (unsigned long)wait, cancel_called ? "true" : "false",
           cancel_ok ? "true" : "false", (unsigned long)cancel_error, (unsigned long)after_cancel,
           context.ok ? "true" : "false", (unsigned long)context.written, (unsigned long)context.error,
           (unsigned long)thread_exit, thread_closed ? "true" : "false", reader_closed ? "true" : "false",
           writer_closed ? "true" : "false");
    fflush(stdout);
    if (!thread_closed || !reader_closed || !writer_closed) preserve_unknown("CLOSE_UNCONFIRMED", 0);
    if (!expect_block)
        return wait == WAIT_OBJECT_0 && context.ok && context.written == length;
    return wait == WAIT_TIMEOUT && cancel_called && cancel_ok && after_cancel == WAIT_OBJECT_0 &&
           !context.ok && context.error == ERROR_OPERATION_ABORTED;
}

int main(void) {
    int normal = run_case("small", 7, 0);
    if (!normal) {
        printf("{\"state\":\"UNKNOWN_OR_FAIL\",\"formal_native_starts\":0}\n");
        fflush(stdout);
        return 1;
    }
    int blocked = run_case("blocked_cancel", 1048576, 1);
    printf("{\"state\":\"%s\",\"formal_native_starts\":0}\n",
           normal && blocked ? "PASS_SCOPED_CONTROL" : "UNKNOWN_OR_FAIL");
    fflush(stdout);
    return normal && blocked ? 0 : 1;
}
