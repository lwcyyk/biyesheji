#ifndef G2_QPC_WINDOW_V1_H
#define G2_QPC_WINDOW_V1_H

#include <math.h>
#include <stdint.h>

enum { G2_QPC_ENTRY, G2_QPC_ROOT, G2_QPC_SUPERVISOR, G2_QPC_ROLES };

typedef struct {
    uint64_t work;
    uint64_t hard;
} G2QpcRole;

typedef struct {
    uint64_t frequency, epoch, outer_hard, issuer_hard;
    G2QpcRole roles[G2_QPC_ROLES];
} G2QpcWindow;

static double g2_earlier_qpc_seconds(uint64_t value, uint64_t frequency)
{
    double point = (double)value / (double)frequency;
    /* Round towards an earlier deadline after converting into the existing
       seconds interface. The checked frequency is exactly representable. */
    return nextafter(nextafter(point, 0.0), 0.0);
}

static int g2_project_qpc_window(const G2QpcWindow *window, unsigned role,
        uint64_t actual_frequency, uint64_t own_start, uint64_t sampled,
        double prior_work, double prior_hard, double *work, double *hard)
{
    uint64_t parent_work;
    double now_seconds, work_bound, hard_bound;
    unsigned i;

    if (role >= G2_QPC_ROLES || !actual_frequency || actual_frequency > (UINT64_C(1) << 53) ||
        window->frequency != actual_frequency || !window->epoch || window->epoch > own_start ||
        own_start > sampled || window->outer_hard > INT64_MAX || window->issuer_hard >= window->outer_hard)
        return 0;

    parent_work = window->issuer_hard;
    for (i = 0; i < G2_QPC_ROLES; ++i) {
        const G2QpcRole *row = &window->roles[i];
        if (!(window->epoch < row->work && row->work < row->hard && row->hard < parent_work))
            return 0;
        parent_work = row->work;
    }

    if (sampled >= window->roles[role].work)
        return 0;
    now_seconds = (double)sampled / (double)actual_frequency;
    work_bound = g2_earlier_qpc_seconds(window->roles[role].work, actual_frequency);
    hard_bound = g2_earlier_qpc_seconds(window->roles[role].hard, actual_frequency);
    if (prior_work < work_bound)
        work_bound = prior_work;
    if (prior_hard < hard_bound)
        hard_bound = prior_hard;
    if (!(now_seconds < work_bound && work_bound < hard_bound))
        return 0;

    *work = work_bound;
    *hard = hard_bound;
    return 1;
}

#endif
