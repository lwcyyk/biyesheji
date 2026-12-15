#ifndef G2_POST_COMMIT_POLL_V1_H
#define G2_POST_COMMIT_POLL_V1_H

#include <stdint.h>

#define G2_START_MAX_POLLS 128U
#define G2_START_MAX_INTERVAL_MS 1000U
#define G2_START_MAX_MESSAGE 4095U

typedef struct {
    uint64_t selected_calls, native_calls, clocks, metadata_read, input_read;
} G2StartPollRoom;

static int g2_start_poll_room(unsigned polls, unsigned interval_ms, double now, double cutoff,
                              G2StartPollRoom *room)
{
    if (!polls || polls > G2_START_MAX_POLLS || !interval_ms ||
        interval_ms > G2_START_MAX_INTERVAL_MS || !(now < cutoff) ||
        (cutoff - now) * 1000.0 > (double)(polls - 1U) * interval_ms)
        return 0;
    /* GetStdHandle once, up to five calls per poll, and up to polls-1 sleeps. */
    room->selected_calls = 6ULL * polls;
    room->native_calls = 6ULL * room->selected_calls;
    room->clocks = 3ULL * room->selected_calls;
    room->metadata_read = 40ULL * polls;
    room->input_read = G2_START_MAX_MESSAGE;
    return 1;
}

static unsigned g2_start_poll_delay(unsigned interval_ms, double sampled, double cutoff)
{
    double left = (cutoff - sampled) * 1000.0;
    if (!(left > 0.0))
        return 0;
    return left >= interval_ms ? interval_ms : (unsigned)left;
}

#endif
