#define main previous_report_fixture_main
#include "report_fixture.c"
#undef main

int main(void)
{
    size_t before, after, i;
    fill_renderer_inputs(3,FALSE);
    root_report(4194303);
    if (C.report_overflow) return 2;
    before=C.report_used;
    for(i=32;i<39;++i) C.held[i]=C.held[0];
    C.held_count=39;
    root_report(4194303);
    if (C.report_overflow) return 3;
    after=C.report_used;
    printf("{\"state\":\"%s\",\"slots_before\":32,\"slots_after\":39,"
           "\"before_bytes\":%zu,\"after_bytes\":%zu,\"extra_bytes\":%zu,"
           "\"synthetic\":true,\"formal_starts\":0}\n",
           after-before==1001?"PASS":"FAIL",before,after,after-before);
    return after-before==1001?0:4;
}
