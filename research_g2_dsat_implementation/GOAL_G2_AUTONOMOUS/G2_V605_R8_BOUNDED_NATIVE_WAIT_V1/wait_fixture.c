#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdint.h>
#include <stdio.h>

typedef enum { O_WAIT } Op;
typedef struct {
    uint64_t before;
    uint64_t object;
} Trace;

static struct {
    double deadline;
    LARGE_INTEGER frequency;
} C;

static Trace row;
static BOOL allow_start, allow_primary;
static DWORD request, native_calls, recorded;
static HANDLE event_handle;

static Trace *start_call(Op op, DWORD read, DWORD write)
{
    return allow_start && op == O_WAIT && read == 0 && write == 0 ? &row : NULL;
}

static BOOL primary_charge(void) { return allow_primary; }
static DWORD capture_error(void) { return GetLastError(); }

static DWORD end_call(DWORD result, DWORD error, DWORD transferred)
{
    if (error || transferred || row.object != (uint64_t)(ULONG_PTR)event_handle)
        return WAIT_FAILED;
    ++recorded;
    return result;
}

static DWORD measured_wait(HANDLE original, DWORD milliseconds)
{
    ++native_calls;
    request = milliseconds;
    return WaitForSingleObject(original, milliseconds);
}

#define WaitForSingleObject measured_wait
#include "CANDIDATE/g2_bounded_native_wait_v1.h"
#undef WaitForSingleObject

static BOOL check_case(const char *name, double cutoff, DWORD quantum,
                       DWORD expected_request, DWORD expected_result, BOOL emit_comma)
{
    DWORD before = native_calls, records_before = recorded, result;
    request = MAXDWORD;
    row.object = 0;
    result = g2_wait_original_until(event_handle, cutoff, quantum);
    if (request != expected_request || result != expected_result ||
        native_calls - before != (request == MAXDWORD ? 0U : 1U) ||
        recorded - records_before != native_calls - before)
        return FALSE;
    printf("%s{\"name\":\"%s\",\"request_ms\":", emit_comma ? "," : "", name);
    if (request == MAXDWORD)
        printf("null");
    else
        printf("%lu", request);
    printf(",\"raw_return\":%lu,\"native_calls\":%lu}", result, native_calls - before);
    return TRUE;
}

int main(void)
{
    BOOL ok, closed;
    C.deadline = 3.0;
    C.frequency.QuadPart = 1000000;
    row.before = 1000000;
    event_handle = CreateEventW(NULL, TRUE, FALSE, NULL);
    if (!event_handle)
        return 2;

    printf("{\"rows\":[");
    allow_start = FALSE;
    allow_primary = TRUE;
    ok = check_case("admission_refused", 2.0, 1000, MAXDWORD, WAIT_FAILED, FALSE);
    allow_start = TRUE;
    allow_primary = FALSE;
    ok = ok && check_case("primary_charge_refused", 2.0, 1000, MAXDWORD, WAIT_FAILED, TRUE);
    allow_primary = TRUE;
    ok = ok && check_case("less_than_one_millisecond_remains", 1.0005, 1000, 0, WAIT_TIMEOUT, TRUE);
    ok = ok && check_case("stage_cutoff", 1.03125, 1000, 31, WAIT_TIMEOUT, TRUE);
    C.deadline = 1.015625;
    ok = ok && check_case("hard_cutoff", 2.0, 1000, 15, WAIT_TIMEOUT, TRUE);
    C.deadline = 3.0;
    ok = ok && check_case("quantum_cap", 2.0, 7, 7, WAIT_TIMEOUT, TRUE);
    ok = ok && SetEvent(event_handle) && check_case("signal_at_zero_wait", 1.0, 1000, 0, WAIT_OBJECT_0, TRUE);
    closed = CloseHandle(event_handle);
    printf("],\"pass\":%s,\"cases\":7,\"native_wait_calls\":%lu,\"close_returned\":%s}\n",
           ok && closed ? "true" : "false", native_calls, closed ? "true" : "false");
    return ok && closed ? 0 : 2;
}
