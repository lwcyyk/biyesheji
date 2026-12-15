#include <stdio.h>
#include "g2_post_commit_poll_v1.h"

int main(void)
{
    G2StartPollRoom room;

    if (g2_start_poll_room(128, 25, 0.0, 6.0, &room))
        return 1;
    if (!g2_start_poll_room(128, 50, 0.0, 6.0, &room) ||
        !g2_start_poll_room(128, 50, 4.0, 6.0, &room))
        return 2;
    if (g2_start_poll_room(128, 50, 6.0, 6.0, &room) ||
        g2_start_poll_room(128, 50, 6.001, 6.0, &room) ||
        g2_start_poll_room(129, 50, 0.0, 6.0, &room) ||
        g2_start_poll_room(128, 0, 0.0, 6.0, &room))
        return 3;
    if (!g2_start_poll_room(128, 50, 4.0, 6.0, &room))
        return 4;
    printf("{\"old_last_nominal_ms\":3175,\"fixture_COMMIT_ms\":4000,\"candidate_cutoff_ms\":6000,"
           "\"selected_calls\":%llu,\"native_calls\":%llu,\"clocks\":%llu,"
           "\"metadata_read_bytes\":%llu,\"body_request_cap\":%llu}\n",
           (unsigned long long)room.selected_calls,(unsigned long long)room.native_calls,
           (unsigned long long)room.clocks,(unsigned long long)room.metadata_read,
           (unsigned long long)room.input_read);
    return fflush(stdout) == 0 ? 0 : 5;
}
