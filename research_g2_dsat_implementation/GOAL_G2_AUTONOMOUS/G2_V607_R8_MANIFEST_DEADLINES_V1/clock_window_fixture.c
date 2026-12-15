#include <stdio.h>
#include "CANDIDATE/g2_qpc_window_v1.h"

static int rejects(const G2QpcWindow *window, uint64_t frequency, uint64_t own_start,
                   uint64_t sampled, double local_work, double local_hard)
{
    double work = -1.0, hard = -1.0;
    return !g2_project_qpc_window(window, G2_QPC_ROOT, frequency, own_start, sampled,
                                  local_work, local_hard, &work, &hard) &&
           work == -1.0 && hard == -1.0;
}

int main(void)
{
    G2QpcWindow base = {100, 1000, 13000, 12500, {{10500,12000},{8500,10000},{7000,8000}}};
    G2QpcWindow changed = base;
    double work, hard, late_work, late_hard, retained_work, retained_hard;
    int shared = g2_project_qpc_window(&base, G2_QPC_ROOT, 100, 2000, 2400, 110.0, 140.0,
                                       &work, &hard) && work <= 85.0 && work > 84.999 && hard <= 100.0;
    int later = g2_project_qpc_window(&base, G2_QPC_ROOT, 100, 3000, 3500, 120.0, 150.0,
                                      &late_work, &late_hard) && shared && late_work == work && late_hard == hard;
    int tighter = g2_project_qpc_window(&base, G2_QPC_ROOT, 100, 2000, 2400, 80.0, 88.0,
                                        &retained_work, &retained_hard) && retained_work == 80.0 && retained_hard == 88.0;
    int expired = rejects(&base, 100, 2000, 8500, 110.0, 140.0);
    int future_epoch = rejects(&base, 100, 999, 2400, 110.0, 140.0);
    int frequency_mismatch = rejects(&base, 101, 2000, 2400, 110.0, 140.0);
    int no_parent_tail, no_outer_tail, expired_local;
    changed.roles[G2_QPC_ROOT].hard = base.roles[G2_QPC_ENTRY].work;
    no_parent_tail = rejects(&changed, 100, 2000, 2400, 110.0, 140.0);
    changed = base;
    changed.outer_hard = changed.issuer_hard;
    no_outer_tail = rejects(&changed, 100, 2000, 2400, 110.0, 140.0);
    expired_local = rejects(&base, 100, 2000, 2400, 24.0, 140.0);

    {
        int passed = shared + later + tighter + expired + future_epoch + frequency_mismatch +
                     no_parent_tail + no_outer_tail + expired_local;
        printf("{\"pass\":%s,\"cases\":%d,\"same_cutoff_late_start\":%d,"
               "\"tighter_local_preserved\":%d,\"zero_margin_refused\":%d,"
               "\"expired_refused\":%d,\"wrong_clock_or_epoch_refused\":%d,"
               "\"root_work_seconds\":%.17g,\"root_hard_seconds\":%.17g}\n",
               passed == 9 ? "true" : "false", passed, later, tighter, no_parent_tail + no_outer_tail,
               expired + expired_local, frequency_mismatch + future_epoch,
               shared ? work : 0.0, shared ? hard : 0.0);
        return passed == 9 ? 0 : 2;
    }
}
