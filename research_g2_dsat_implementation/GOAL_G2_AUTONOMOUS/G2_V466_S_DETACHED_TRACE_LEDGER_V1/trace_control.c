#define wmain v466_formal_entry_not_used
#include "supervisor_candidate.c"
#undef wmain

int main(void)
{
    const Op operations[] = {G2_S_FRAME_FILE_TYPE, G2_S_FRAME_PIPE_STATE, G2_S_FRAME_PIPE_PEEK};
    if (operations[0] < O_LAST || operations[1] <= operations[0] || operations[2] <= operations[1])
        return 2;
    for (size_t i = 0; i < _countof(operations); ++i) {
        Trace row;
        ZeroMemory(&row, sizeof(row));
        row.op = (uint16_t)operations[i];
        row.stage = 2;
        row.read = i == 0 ? 0U : i == 1 ? 4U : 8U;
        row.returned = 1;
        row.before = UINT64_MAX;
        row.after = UINT64_MAX;
        C.trace[C.trace_count++] = row;
    }
    appendf("{");
    trace_json();
    detached_frame_api_json();
    appendf("}\n");
    if (C.report_overflow || fwrite(C.report, 1, C.report_used, stdout) != C.report_used || fflush(stdout))
        return 3;
    return 0;
}
