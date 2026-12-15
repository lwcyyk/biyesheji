#include "g2_native_entry_authority_v6.c"

static int make_summary(BOOL alternate)
{
    C.trace_count = 1;
    C.work_calls = 1;
    C.native_work = 6;
    C.trace[0].op = alternate ? O_TIMES : O_RESUME;
    C.trace[0].stage = 2;
    C.trace[0].read = alternate ? 32 : 0;
    C.trace[0].returned = 1;
    C.trace[0].before = 10;
    C.trace[0].after = 11;
    return entry_dispatch_summary(FALSE) ? 0 : 2;
}

static int render_trace(unsigned count)
{
    unsigned index;
    if (count > TRACE_CAP)
        return 2;
    C.trace_count = count;
    for (index = 0; index < count; ++index) {
        Trace *record = &C.trace[index];
        record->op = UINT16_MAX;
        record->tail = record->stage = UINT8_MAX;
        record->error = record->read = record->write = record->transferred = UINT32_MAX;
        record->returned = record->before = record->after = record->object = UINT64_MAX;
    }
    C.report_used = 0;
    C.report_overflow = FALSE;
    appendf("{");
    trace_json();
    appendf("}\n");
    if (C.report_overflow)
        return 3;
    return fwrite(C.report, 1, C.report_used, stdout) == C.report_used && fflush(stdout) == 0 ? 0 : 2;
}

int main(int argc, char **argv)
{
    if (argc != 2)
        return 2;
    if (!strcmp(argv[1], "--summary-a"))
        return make_summary(FALSE);
    if (!strcmp(argv[1], "--summary-b"))
        return make_summary(TRUE);
    if (!strcmp(argv[1], "--trace-0"))
        return render_trace(0);
    if (!strcmp(argv[1], "--trace-680"))
        return render_trace(680);
    if (!strcmp(argv[1], "--trace-1536"))
        return render_trace(1536);
    return 2;
}
