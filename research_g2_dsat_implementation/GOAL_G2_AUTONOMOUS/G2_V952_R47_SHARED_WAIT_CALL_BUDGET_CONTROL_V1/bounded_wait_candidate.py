"""Wait on a caller-owned original event within a shared call reservation."""

WAIT_SIGNALED = 0
WAIT_TIMEOUT = 258


def observe_event(handle, *, counter, wait, reserve, due_qpc, frequency_hz):
    """Reserve each OS call before issuing it, without releasing custody."""
    if type(frequency_hz) is not int or frequency_hz <= 0 or type(due_qpc) is not int:
        raise ValueError("R47_ARCHIVE_WAIT_CLOCK")

    wait_calls = 0
    sampled = None
    reason = "R47_ARCHIVE_WAIT_CALL_BUDGET"
    while reserve("QueryPerformanceCounter") is True:
        sampled = counter()
        if sampled >= due_qpc:
            reason = "R47_ARCHIVE_WAIT_DEADLINE"
            break

        if reserve("WaitForSingleObject") is not True:
            break
        remaining_ms = (due_qpc - sampled) * 1000 // frequency_hz
        status = wait(handle, min(remaining_ms, 1000))
        wait_calls += 1

        if reserve("QueryPerformanceCounter") is not True:
            break
        sampled = counter()
        if status == WAIT_SIGNALED and sampled < due_qpc:
            return {"state": "SIGNAL_OBSERVED_BEFORE_DUE", "reason": None,
                    "signaled_before_due": True, "observed_qpc": sampled,
                    "wait_calls": wait_calls}
        if sampled >= due_qpc:
            reason = "R47_ARCHIVE_WAIT_DEADLINE"
            break
        if status != WAIT_TIMEOUT:
            reason = "R47_ARCHIVE_WAIT_RESULT_UNCONFIRMED"
            break

    return {"state": "UNKNOWN_NO_RETRY", "reason": reason,
            "signaled_before_due": False, "observed_qpc": sampled,
            "wait_calls": wait_calls}
