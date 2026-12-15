#ifndef G2_BOUNDED_NATIVE_WAIT_V1_H
#define G2_BOUNDED_NATIVE_WAIT_V1_H

static DWORD g2_wait_original_until(HANDLE original, double cutoff, DWORD maximum_ms)
{
    Trace *trace = start_call(O_WAIT, 0, 0);
    double remaining_ms;
    DWORD requested_ms = 0;
    DWORD observed, error;

    if (!trace || !primary_charge())
        return WAIT_FAILED;

    if (C.deadline < cutoff)
        cutoff = C.deadline;
    remaining_ms = (cutoff - (double)trace->before / (double)C.frequency.QuadPart) * 1000.0;
    if (remaining_ms > 0.0)
        requested_ms = remaining_ms >= (double)maximum_ms ? maximum_ms : (DWORD)remaining_ms;

    trace->object = (uint64_t)(ULONG_PTR)original;
    SetLastError(0);
    observed = WaitForSingleObject(original, requested_ms);
    error = capture_error();
    return (DWORD)end_call(observed, error, 0);
}

#endif
