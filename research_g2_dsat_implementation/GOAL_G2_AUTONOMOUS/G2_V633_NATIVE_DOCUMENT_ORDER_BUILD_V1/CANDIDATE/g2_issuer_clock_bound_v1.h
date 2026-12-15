#ifndef G2_ISSUER_CLOCK_BOUND_V1_H
#define G2_ISSUER_CLOCK_BOUND_V1_H

#include <math.h>
#include <stdint.h>

typedef struct {
    uint64_t frequency, epoch, outer_hard, work, hard, entry_hard;
} G2IssuerClock;

static int g2_bound_issuer_clock(const G2IssuerClock *clock, uint64_t frequency,
        uint64_t start, uint64_t now, double local_work, double local_hard,
        double tail_reserve, double *work, double *hard)
{
    double work_bound, hard_bound, entry_end, now_seconds;

    if (!frequency || frequency > (UINT64_C(1) << 53) || frequency != clock->frequency ||
        !clock->epoch || clock->epoch > start || start > now || now >= clock->work ||
        !(clock->epoch < clock->entry_hard && clock->entry_hard < clock->work &&
          clock->work < clock->hard && clock->hard < clock->outer_hard && clock->outer_hard <= INT64_MAX) ||
        !(tail_reserve > 0.0))
        return 0;

    work_bound = nextafter(nextafter((double)clock->work / (double)frequency, 0.0), 0.0);
    hard_bound = nextafter(nextafter((double)clock->hard / (double)frequency, 0.0), 0.0);
    entry_end = nextafter(nextafter((double)clock->entry_hard / (double)frequency, INFINITY), INFINITY);
    now_seconds = (double)now / (double)frequency;
    if (local_hard < hard_bound)
        hard_bound = local_hard;
    if (local_work < work_bound)
        work_bound = local_work;
    if (hard_bound - tail_reserve < work_bound)
        work_bound = nextafter(hard_bound - tail_reserve, 0.0);
    if (!(entry_end < work_bound && now_seconds < work_bound && work_bound < hard_bound))
        return 0;

    *work = work_bound;
    *hard = hard_bound;
    return 1;
}

#endif
