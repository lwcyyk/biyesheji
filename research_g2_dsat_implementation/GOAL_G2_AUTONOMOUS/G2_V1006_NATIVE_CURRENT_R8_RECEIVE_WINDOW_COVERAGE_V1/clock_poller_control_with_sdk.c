#include <stdio.h>
#include "g2_post_commit_poll_v1.h"

int main(void)
{
    G2StartPollRoom commit, approval;
    if (g2_start_poll_room(2,1,7.0,11.0,&commit)) return 1;
    if (!g2_start_poll_room(17,250,7.0,11.0,&commit)) return 2;
    if (g2_start_poll_room(17,250,6.999,11.0,&commit)) return 3;
    if (!g2_start_poll_room(37,250,12.0,21.0,&approval)) return 4;
    if (g2_start_poll_room(37,250,21.0,21.0,&approval)) return 5;
    if (g2_start_poll_delay(250, 7.0, 11.0) != 250 || g2_start_poll_delay(250, 11.0, 11.0) != 0) return 6;
    printf("{\"commit_selected_calls\":%llu,\"approval_selected_calls\":%llu,"
           "\"commit_source_input_max\":%llu,\"approval_source_input_max\":%llu,"
           "\"commit_meta_requests\":%llu,\"approval_meta_requests\":%llu}\n",
           (unsigned long long)commit.selected_calls,(unsigned long long)approval.selected_calls,
           (unsigned long long)commit.input_read,(unsigned long long)approval.input_read,
           (unsigned long long)commit.metadata_read,(unsigned long long)approval.metadata_read);
    return 0;
}
