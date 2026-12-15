#include "issuer/g2_observer_ack_event_v1.h"

int main(void)
{
    char frame[G2_OBSERVER_ACK_EVENT_CAP];
    int bytes;

    if (g2_format_observer_ack_event(frame, sizeof(frame), 0, 1, 2, 3) != 0)
        return 1;
    if (g2_format_observer_ack_event(frame, 4, 1, 2, 3, 4) != 0)
        return 2;
    bytes = g2_format_observer_ack_event(frame, sizeof(frame), UINT32_MAX, UINT64_MAX,
                                         UINT32_MAX - 1, UINT64_MAX - 1);
    if (bytes <= 0 || (unsigned)bytes >= G2_OBSERVER_ACK_EVENT_CAP || frame[bytes-1] != '\n')
        return 3;
    return fputs(frame, stdout) < 0 || fflush(stdout) != 0 ? 4 : 0;
}
