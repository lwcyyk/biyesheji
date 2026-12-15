#define main previous_report_fixture_main
#include "report_fixture.c"
#undef main

_Static_assert(sizeof(MEMORY_BASIC_INFORMATION) == 48, "x64 ABI width differs");

static BOOL stress(BOOL deferred)
{
    size_t i;
    fill_renderer_inputs(3, deferred);
    /* One feasible call-count shape, with deliberately pessimistic error and
       timestamps. These records are synthetic encoder inputs, not OS calls. */
    for (i = 0; i < 264; ++i) {
        Trace *t = &C.trace[i];
        ZeroMemory(t, sizeof(*t));
        t->stage = 2;
        t->error = UINT32_MAX;
        t->before = t->after = UINT64_MAX;
        if (i < 258) {
            t->op = O_LAST + 113;
            t->read = (DWORD)sizeof(MEMORY_BASIC_INFORMATION);
            t->returned = sizeof(MEMORY_BASIC_INFORMATION);
        } else {
            static const uint16_t ops[] = { O_LAST + 110, O_LAST + 111, O_LAST + 112,
                                            O_LAST + 114, O_LAST + 115, O_LAST + 115 };
            t->op = ops[i - 258];
            t->returned = i == 261 ? 0 : UINT64_MAX;
        }
    }
    root_report(4194303);
    if (C.report_overflow || C.report_used > 107519 ||
        !strstr(C.report, "{\"api\":\"ParentQuery\",\"work\":[258,12384,0,0,258],\"tail\":[0,0,0,0,0]}"))
        return FALSE;
    printf("{\"stress\":\"PASS\",\"deferred\":%s,\"rows\":%zu,\"parent_rows\":264,"
           "\"report_bytes\":%zu,\"conditional_upper\":107519,\"receipt_cap\":%u}\n",
           deferred ? "true" : "false", C.trace_count, C.report_used, ROOT_RECEIPT_CAP);
    return TRUE;
}

int main(void)
{
    return stress(FALSE) && stress(TRUE) ? 0 : 2;
}
