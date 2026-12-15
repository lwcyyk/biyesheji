/* Nonformal: native parent creates four import-only children, never target main. */
#include <wchar.h>
#include "commands.h"

static BYTE role_out[65536], role_err[65536];
static char role_json[180000];
static ULONGLONG role_process_starts, role_results, role_emit_bytes, role_poll_calls;

static ULONGLONG filetime_value(const FILETIME *value) {
    return ((ULONGLONG)value->dwHighDateTime << 32) | value->dwLowDateTime;
}

static int role_close(HANDLE *value) {
    HANDLE saved = *value;
    if (!saved || saved == INVALID_HANDLE_VALUE) { *value = NULL; return 1; }
    *value = NULL; /* A failed CloseHandle is an unknown effect; never retry it. */
    if (!charge_close() || !CloseHandle(saved)) { if (!problem) problem = GetLastError(); return 0; }
    return 1;
}

static int pipe_drain(HANDLE pipe, BYTE *data, DWORD *length, BOOL *eof) {
    DWORD available = 0, received = 0, request;
    if (*eof) return 1;
    ++role_poll_calls;
    if (!charge(sizeof(available))) return 0;
    if (!PeekNamedPipe(pipe, NULL, 0, NULL, &available, NULL)) {
        if (GetLastError() == ERROR_BROKEN_PIPE) { *eof = TRUE; return 1; }
        problem = GetLastError(); return 0;
    }
    if (!available) return 1;
    if (*length == 65536) { problem = ERROR_BUFFER_OVERFLOW; return 0; }
    request = available < 4096 ? available : 4096;
    if (request > 65536 - *length) request = 65536 - *length;
    if (!charge(request)) return 0;
    if (!ReadFile(pipe, data + *length, request, &received, NULL) || !received || received > request) {
        problem = GetLastError(); if (!problem) problem = ERROR_INVALID_DATA; return 0;
    }
    *length += received;
    return 1;
}

static size_t encode64(char *target, size_t capacity, const BYTE *data, DWORD size) {
    static const char alphabet[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    size_t used = 0; DWORD i;
    for (i = 0; i < size; i += 3) {
        unsigned remain = size - i, a = data[i], b = remain > 1 ? data[i + 1] : 0, c = remain > 2 ? data[i + 2] : 0;
        if (used + 4 >= capacity) return 0;
        target[used++] = alphabet[a >> 2];
        target[used++] = alphabet[((a & 3) << 4) | (b >> 4)];
        target[used++] = remain > 1 ? alphabet[((b & 15) << 2) | (c >> 6)] : '=';
        target[used++] = remain > 2 ? alphabet[c & 63] : '=';
    }
    return used;
}

static int emit_role(unsigned index, DWORD pid, ULONGLONG created, ULONGLONG exited, DWORD exit_code,
                     BOOL out_eof, BOOL err_eof, DWORD out_len, DWORD err_len, int ok) {
    int prefix; size_t pos, amount; DWORD written = 0;
    prefix = snprintf(role_json, sizeof(role_json),
        "{\"phase\":\"ROLE_RESULT\",\"role\":\"%ls\",\"state\":\"%s\",\"pid\":%lu,"
        "\"created\":\"%llu\",\"exited\":\"%llu\",\"exit\":%lu,\"stdout_eof\":%s,\"stderr_eof\":%s,\"stdout_b64\":\"",
        ROLE_NAMES[index], ok ? "PASS" : "UNKNOWN", (unsigned long)pid, created, exited,
        (unsigned long)exit_code, out_eof ? "true" : "false", err_eof ? "true" : "false");
    if (prefix < 0 || (size_t)prefix >= sizeof(role_json)) return 0;
    pos = (size_t)prefix;
    amount = encode64(role_json + pos, sizeof(role_json) - pos, role_out, out_len);
    if (out_len && !amount) return 0;
    pos += amount;
    if (pos + 17 >= sizeof(role_json)) return 0;
    memcpy(role_json + pos, "\",\"stderr_b64\":\"", 16); pos += 16;
    amount = encode64(role_json + pos, sizeof(role_json) - pos, role_err, err_len);
    if (err_len && !amount) return 0;
    pos += amount;
    if (pos + 3 >= sizeof(role_json)) return 0;
    memcpy(role_json + pos, "\"}\n", 3); pos += 3;
    if (role_emit_bytes + pos > 1048576ULL || !charge(0)) return 0;
    role_emit_bytes += pos;
    if (!WriteFile(GetStdHandle(STD_OUTPUT_HANDLE), role_json, (DWORD)pos, &written, NULL) || written != pos) return 0;
    return 1;
}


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

static int run_role(unsigned index) {
    static const WCHAR target[] = L"D:\\G2-CC02-FormalHostCode-V1\\G2_R56_PY312_V2\\python.exe";
    HANDLE duplicates[20] = {0}, out_r = NULL, out_w = NULL, err_r = NULL, err_w = NULL, null_in = NULL, receipt_w = NULL;
    HANDLE inherited[23];
    unsigned section_count = index == 3 ? 20 : 18;
    PROCESS_INFORMATION process = {0};
    STARTUPINFOEXW startup;
    SECURITY_ATTRIBUTES sa = {sizeof(SECURITY_ATTRIBUTES), NULL, TRUE};
    LPPROC_THREAD_ATTRIBUTE_LIST attributes = NULL;
    SIZE_T attribute_size = 0;
    WCHAR command[32768], image[1024];
    DWORD image_width = 1024, out_len = 0, err_len = 0, exit_code = STILL_ACTIVE;
    char receipt[8192]; int receipt_len; DWORD receipt_written = 0;
    FILETIME created = {0}, exited = {0}, kernel = {0}, user = {0}, created_end = {0};
    BOOL out_eof = FALSE, err_eof = FALSE, terminal = FALSE, attributes_initialized = FALSE;
    ULONGLONG begin; unsigned i; size_t used; int ok = 0, created_process = 0, closed = 1;
    memset(&startup, 0, sizeof(startup));
    stage = "ROLE_DUPLICATE";
    for (i = 0; i < section_count; ++i) {
        if (!charge(0) || !DuplicateHandle(GetCurrentProcess(), sections[i], GetCurrentProcess(), &duplicates[i], 4, TRUE, 0)) {
            if (!problem) problem = GetLastError();
            goto done;
        }
        inherited[i] = duplicates[i];
    }
    stage = "ROLE_PIPES";
    if (!charge(0) || !CreatePipe(&out_r, &out_w, &sa, 0) || !charge(0) || !CreatePipe(&err_r, &err_w, &sa, 0)) {
        if (!problem) problem = GetLastError();
        goto done;
    }
    if (!charge(0) || !SetHandleInformation(out_r, HANDLE_FLAG_INHERIT, 0) ||
        !charge(0) || !SetHandleInformation(err_r, HANDLE_FLAG_INHERIT, 0)) {
        if (!problem) problem = GetLastError();
        goto done;
    }
    if (!receipt_plan_matches()) { problem = ERROR_INVALID_DATA; goto done; }
    if (!charge(0)) goto done;
    if (!CreatePipe(&null_in, &receipt_w, &sa, 8192))
        receipt_retain_unknown("PIPE_CREATE_OUTPUT_SLOTS", GetLastError());
    if (!charge(0) || !SetHandleInformation(receipt_w, HANDLE_FLAG_INHERIT, 0)) {
        if (!problem) problem = GetLastError();
        goto done;
    }
    inherited[section_count] = out_w; inherited[section_count + 1] = err_w; inherited[section_count + 2] = null_in;
    stage = "ROLE_ATTRIBUTE_LIST";
    if (!charge(0)) goto done;
    InitializeProcThreadAttributeList(NULL, 1, 0, &attribute_size);
    if (!attribute_size || attribute_size > 65536) { problem = ERROR_INSUFFICIENT_BUFFER; goto done; }
    attributes = HeapAlloc(GetProcessHeap(), 0, attribute_size);
    if (!attributes) { problem = ERROR_OUTOFMEMORY; goto done; }
    if (!charge(0) || !InitializeProcThreadAttributeList(attributes, 1, 0, &attribute_size)) {
        if (!problem) problem = GetLastError();
        goto done;
    }
    attributes_initialized = TRUE;
    if (!charge(0) || !UpdateProcThreadAttribute(attributes, 0, PROC_THREAD_ATTRIBUTE_HANDLE_LIST,
                                                 inherited, (section_count + 3) * sizeof(inherited[0]), NULL, NULL)) {
        if (!problem) problem = GetLastError();
        goto done;
    }
    startup.StartupInfo.cb = sizeof(startup);
    startup.StartupInfo.dwFlags = STARTF_USESTDHANDLES;
    startup.StartupInfo.hStdInput = null_in;
    startup.StartupInfo.hStdOutput = out_w;
    startup.StartupInfo.hStdError = err_w;
    startup.lpAttributeList = attributes;
    used = wcslen(ROLE_COMMANDS[index]);
    if (used >= 32000) { problem = ERROR_BUFFER_OVERFLOW; goto done; }
    memcpy(command, ROLE_COMMANDS[index], (used + 1) * sizeof(WCHAR));
    for (i = 0; i < section_count; ++i) {
        int n = swprintf(command + used, 32768 - used, L" %llu", (unsigned long long)(uintptr_t)duplicates[i]);
        if (n <= 0 || (size_t)n >= 32768 - used) { problem = ERROR_BUFFER_OVERFLOW; goto done; }
        used += (size_t)n;
    }
    stage = "ROLE_CREATE";
    if (!charge(0)) goto done;
    ++role_process_starts;
    if (!CreateProcessW(target, command, NULL, NULL, TRUE, CREATE_SUSPENDED | EXTENDED_STARTUPINFO_PRESENT | CREATE_NO_WINDOW,
                        NULL, NULL, &startup.StartupInfo, &process)) { problem = GetLastError(); goto done; }
    created_process = 1;
    stage = "ROLE_INITIAL_IDENTITY";
    if (!charge(sizeof(FILETIME) * 4) || !GetProcessTimes(process.hProcess, &created, &exited, &kernel, &user) ||
        !charge(sizeof(image)) || !QueryFullProcessImageNameW(process.hProcess, 0, image, &image_width) ||
        _wcsicmp(image, target) != 0 || filetime_value(&created) == 0 || filetime_value(&exited) != 0) {
        if (!problem) problem = GetLastError();
        goto done;
    }
    for (i = 0; i < section_count; ++i) if (!role_close(&duplicates[i])) { closed = 0; goto done; }
    if (!role_close(&out_w) || !role_close(&err_w)) { closed = 0; goto done; }
    stage = "NONFORMAL_RECEIPT_WRITE";
    receipt_len = snprintf(receipt, sizeof(receipt),
        "{\"schema\":\"r56-nonformal-guard-receipt/1\",\"role\":\"%ls\",\"pid\":%lu,"
        "\"created\":\"%llu\",\"plan_sha256\":\"%s\",\"records\":%s}",
        ROLE_NAMES[index], (unsigned long)process.dwProcessId, filetime_value(&created), RECEIPT_PLAN_SHA, RECEIPT_RECORDS);
    if (receipt_len <= 0 || receipt_len > 4096 ||
        !receipt_bounded_write(receipt_w, receipt, (DWORD)receipt_len, &receipt_written) || receipt_written != (DWORD)receipt_len) {
        if (!problem) problem = GetLastError() ? GetLastError() : ERROR_INVALID_DATA;
        goto done;
    }
    if (!role_close(&receipt_w) || !role_close(&null_in)) { closed = 0; goto done; }
    printf("{\"phase\":\"RECEIPT_SENT\",\"role\":\"%ls\",\"pid\":%lu,\"created\":\"%llu\",\"bytes\":%lu}\n",
           ROLE_NAMES[index], (unsigned long)process.dwProcessId, filetime_value(&created), (unsigned long)receipt_written);
    if (fflush(stdout) != 0) { problem = ERROR_WRITE_FAULT; goto done; }
    stage = "ROLE_RESUME";
    if (!charge(0) || ResumeThread(process.hThread) != 1) { if (!problem) problem = GetLastError(); goto done; }
    begin = GetTickCount64(); ++clock_calls;
    stage = "ROLE_DRAIN";
    while (!terminal || !out_eof || !err_eof) {
        DWORD wait;
        if (!pipe_drain(out_r, role_out, &out_len, &out_eof) || !pipe_drain(err_r, role_err, &err_len, &err_eof)) goto done;
        if (!charge(0)) goto done;
        wait = WaitForSingleObject(process.hProcess, 0);
        if (wait == WAIT_OBJECT_0) terminal = TRUE;
        else if (wait != WAIT_TIMEOUT) { problem = GetLastError(); goto done; }
        ++clock_calls;
        if (GetTickCount64() - begin > 30000ULL) { problem = ERROR_TIMEOUT; goto done; }
        if (!terminal || !out_eof || !err_eof) Sleep(10);
    }
    stage = "ROLE_TERMINAL_IDENTITY";
    if (!charge(sizeof(FILETIME) * 4) || !GetProcessTimes(process.hProcess, &created_end, &exited, &kernel, &user) ||
        !charge(sizeof(exit_code)) || !GetExitCodeProcess(process.hProcess, &exit_code) ||
        filetime_value(&created_end) != filetime_value(&created) || filetime_value(&exited) <= filetime_value(&created) || exit_code != 0) {
        if (!problem) problem = GetLastError();
        goto done;
    }
    ok = 1;
done:
    if (created_process && !terminal) {
        DWORD wait;
        if (!charge_close() || !TerminateProcess(process.hProcess, 0xCC020001UL)) {
            /* Preserve all guards if ownership/termination cannot be confirmed. */
            for (;;) Sleep(30000);
        }
        if (!charge_close()) for (;;) Sleep(30000);
        wait = WaitForSingleObject(process.hProcess, INFINITE);
        if (wait != WAIT_OBJECT_0) for (;;) Sleep(30000);
        terminal = TRUE;
    }
    if (attributes) {
        if (attributes_initialized) DeleteProcThreadAttributeList(attributes);
        if (!HeapFree(GetProcessHeap(), 0, attributes)) closed = 0;
    }
    for (i = 0; i < section_count; ++i) if (!role_close(&duplicates[i])) closed = 0;
    if (!role_close(&out_w) || !role_close(&err_w) || !role_close(&null_in) || !role_close(&receipt_w)) closed = 0;
    if (!role_close(&out_r) || !role_close(&err_r)) closed = 0;
    if (!role_close(&process.hThread) || !role_close(&process.hProcess)) closed = 0;
    if (!closed) ok = 0;
    if (!emit_role(index, process.dwProcessId, filetime_value(&created), filetime_value(&exited), exit_code,
                   out_eof, err_eof, out_len, err_len, ok)) ok = 0;
    ++role_results;
    return ok;
}
