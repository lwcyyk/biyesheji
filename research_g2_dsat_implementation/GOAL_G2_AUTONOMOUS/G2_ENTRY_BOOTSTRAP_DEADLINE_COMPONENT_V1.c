#include "g2_native_entry_authority_v6.c"

int main(void)
{
    double current, epoch;
    DWORD result;
    BOOL old_gate_rejected, full_gate_admitted, full_deadline_rejected;
    uint64_t before;
    if (!g2_chain_open_meter(SOURCE_CAP, HANDLE_CAP))
        return 2;
    current = now();
    epoch = current - 31.0;
    C.epoch = epoch;
    C.deadline = epoch + 30.0;
    before = C.trace_count;
    result = (DWORD)CALL(O_PID, 4, 0, GetCurrentProcessId());
    old_gate_rejected = !result && C.trace_count == before && strcmp(C.issue, "ADMISSION_DEADLINE") == 0;
    C.issue[0] = 0;
    C.deadline = epoch + G2_ENTRY_DEADLINE_SECONDS;
    before = C.trace_count;
    result = (DWORD)CALL(O_PID, 4, 0, GetCurrentProcessId());
    full_gate_admitted = result == GetCurrentProcessId() && C.trace_count == before + 1 && !C.issue[0];
    C.deadline = current - 1.0;
    before = C.trace_count;
    result = (DWORD)CALL(O_PID, 4, 0, GetCurrentProcessId());
    full_deadline_rejected = !result && C.trace_count == before && strcmp(C.issue, "ADMISSION_DEADLINE") == 0;
    printf("{\"old_30s_denied_at_31s\":%s,\"120s_admitted_at_31s\":%s,"
           "\"120s_denied_after_deadline\":%s,\"formal_starts\":0}\n",
           old_gate_rejected ? "true" : "false", full_gate_admitted ? "true" : "false",
           full_deadline_rejected ? "true" : "false");
    return old_gate_rejected && full_gate_admitted && full_deadline_rejected ? 0 : 2;
}
