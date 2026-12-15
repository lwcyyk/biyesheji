#ifndef G2_MANIFEST_QPC_WINDOW_V1_H
#define G2_MANIFEST_QPC_WINDOW_V1_H

#include "g2_qpc_window_v1.h"

/* Call only after verifying the existing protected Manifest binding. */
static BOOL g2_manifest_qpc_window(Json *manifest, unsigned role, double *local_work)
{
    static const char *const names[G2_QPC_ROLES] = {"entry", "root", "supervisor"};
    G2QpcWindow window = {0};
    int record = member(manifest, 0, "r8_qpc_window");
    uint64_t frequency = (uint64_t)C.frequency.QuadPart;
    double work, hard;
    unsigned i;

    if (!jeq(manifest, member(manifest, record, "schema"), "g2-absolute-qpc-window/1") ||
        !number_member(manifest, record, "frequency_hz", &window.frequency) ||
        !number_member(manifest, record, "epoch_qpc", &window.epoch) ||
        !number_member(manifest, record, "outer_hard_qpc", &window.outer_hard) ||
        !number_member(manifest, record, "issuer_hard_qpc", &window.issuer_hard))
        return fail("R8_MANIFEST_QPC_WINDOW_REQUIRED", 0);

    for (i = 0; i < G2_QPC_ROLES; ++i) {
        int row = member(manifest, record, names[i]);
        if (!number_member(manifest, row, "work_until_qpc", &window.roles[i].work) ||
            !number_member(manifest, row, "hard_until_qpc", &window.roles[i].hard))
            return fail("R8_MANIFEST_QPC_ROLE_WINDOW_REQUIRED", 0);
    }

    if (C.frequency.QuadPart <= 0 || now() >= C.deadline ||
        !g2_project_qpc_window(&window, role, frequency, C.start_qpc, C.last_qpc,
                              *local_work, C.deadline, &work, &hard))
        return fail("R8_MANIFEST_QPC_WINDOW_INCONSISTENT_OR_EXPIRED", WAIT_TIMEOUT);

    *local_work = work;
    C.deadline = hard;
    return TRUE;
}

#endif
