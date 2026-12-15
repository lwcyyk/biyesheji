#include <stdio.h>
#include "CANDIDATE/g2_post_commit_poll_v1.h"

int main(void)
{
    G2StartPollRoom room = {0}, denied = {0};
    const unsigned old_interval = 25;
    const unsigned admitted_interval = 50;
    const double start = 100.0, cutoff = 106.0, reply = 104.0;
    const double old_last = start + 127U * old_interval / 1000.0;
    int baseline_misses = old_last < reply;
    int approved_coverage = g2_start_poll_room(128,admitted_interval,start,cutoff,&room) &&
                            start + 127U*admitted_interval/1000.0 >= reply;
    int charged = room.selected_calls==768 && room.native_calls==4608 &&
                  room.clocks==2304 && room.metadata_read==5120 && room.input_read==4095;
    int insufficient_coverage = !g2_start_poll_room(128,25,start,cutoff,&denied);
    int expired = !g2_start_poll_room(128,50,cutoff,cutoff,&denied);
    int excessive_calls = !g2_start_poll_room(129,50,start,cutoff,&denied);
    int sleep_preserves_deadline = g2_start_poll_delay(50,cutoff-0.0075,cutoff)==7 &&
                                   g2_start_poll_delay(50,cutoff,cutoff)==0 &&
                                   g2_start_poll_delay(50,start,cutoff)==50;
    int invalid_interval = !g2_start_poll_room(128,1001,start,cutoff,&denied);
    int passed = baseline_misses+approved_coverage+charged+insufficient_coverage+expired+
                 excessive_calls+sleep_preserves_deadline+invalid_interval;
    printf("{\"passed\":%d,\"baseline_last_nominal_ms\":3175,\"fixture_reply_ms\":4000,"
           "\"fixture_absolute_cutoff_ms\":6000,\"fixture_poll_interval_ms\":50,"
           "\"selected_calls\":%llu,\"native_calls\":%llu,\"clock_reads\":%llu,"
           "\"metadata_read_bytes\":%llu,\"input_read_bytes\":%llu,\"late_refused\":%d}\n",
           passed,(unsigned long long)room.selected_calls,(unsigned long long)room.native_calls,
           (unsigned long long)room.clocks,(unsigned long long)room.metadata_read,
           (unsigned long long)room.input_read,expired);
    return passed==8 ? 0 : 2;
}
