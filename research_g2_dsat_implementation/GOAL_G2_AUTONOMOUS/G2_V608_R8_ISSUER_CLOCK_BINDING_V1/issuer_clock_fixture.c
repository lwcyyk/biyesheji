#include <stdio.h>
#include "CANDIDATE/g2_issuer_clock_bound_v1.h"

static int refused(const G2IssuerClock *clock, uint64_t frequency,
                   uint64_t sampled, double reserve)
{
    double work = -1.0, hard = -1.0;
    return !g2_bound_issuer_clock(clock, frequency, 1500, sampled, 65.0, 75.0, reserve, &work, &hard) &&
           work == -1.0 && hard == -1.0;
}

int main(void)
{
    G2IssuerClock clock = {100, 1000, 8000, 6200, 7000, 5900};
    double work, hard, work_late, hard_late, work_reserve, hard_reserve;
    int common = g2_bound_issuer_clock(&clock, 100, 1500, 1600, 65.0, 75.0, 5.0, &work, &hard) &&
                 work <= 62.0 && work > 61.999 && hard <= 70.0;
    int delayed = g2_bound_issuer_clock(&clock, 100, 1700, 1900, 67.0, 77.0, 5.0,
                                       &work_late, &hard_late) &&
                  common && work_late == work && hard_late == hard;
    int shortened = g2_bound_issuer_clock(&clock, 100, 1500, 1600, 65.0, 75.0, 9.0,
                                         &work_reserve, &hard_reserve) &&
                    work_reserve <= 61.0 && work_reserve > 60.999 && hard_reserve - work_reserve >= 9.0;
    int impossible = refused(&clock, 100, 1600, 12.0);
    int expired = refused(&clock, 100, 6200, 5.0);
    int frequency = refused(&clock, 101, 1600, 5.0);
    int child_late;
    int cases;
    clock.entry_hard = clock.work;
    child_late = refused(&clock, 100, 1600, 5.0);
    cases = common + delayed + shortened + impossible + expired + frequency + child_late;
    printf("{\"pass\":%s,\"cases\":%d,\"normal_work\":%.17g,\"reserve_work\":%.17g,"
           "\"delayed_start_invariant\":%d,\"impossible_reserve_refused\":%d,"
           "\"expired_refused\":%d,\"wrong_clock_refused\":%d,\"child_equal_work_refused\":%d}\n",
           cases == 7 ? "true" : "false", cases, common ? work : 0.0,
           shortened ? work_reserve : 0.0, delayed, impossible, expired, frequency, child_late);
    return cases == 7 ? 0 : 2;
}
