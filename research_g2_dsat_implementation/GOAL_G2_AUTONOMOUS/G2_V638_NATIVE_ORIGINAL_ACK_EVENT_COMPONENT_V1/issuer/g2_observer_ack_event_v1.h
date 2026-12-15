#ifndef G2_OBSERVER_ACK_EVENT_V1_H
#define G2_OBSERVER_ACK_EVENT_V1_H

#include <inttypes.h>
#include <stdio.h>

#define G2_OBSERVER_ACK_EVENT_CAP 192U

static int g2_format_observer_ack_event(char *frame, size_t capacity,
                                        uint32_t issuer_pid, uint64_t issuer_created,
                                        uint32_t entry_pid, uint64_t entry_created)
{
    int bytes;

    if (!issuer_pid || !issuer_created || !entry_pid || !entry_created)
        return 0;
    bytes = snprintf(frame, capacity,
                     "{\"event\":\"ENTRY_ORIGINAL_ACK_VERIFIED\",\"issuer_pid\":%" PRIu32
                     ",\"issuer_created\":\"%" PRIu64 "\",\"entry_pid\":%" PRIu32
                     ",\"entry_created\":\"%" PRIu64 "\"}\n",
                     issuer_pid, issuer_created, entry_pid, entry_created);
    return bytes > 0 && (size_t)bytes < capacity ? bytes : 0;
}

#endif
