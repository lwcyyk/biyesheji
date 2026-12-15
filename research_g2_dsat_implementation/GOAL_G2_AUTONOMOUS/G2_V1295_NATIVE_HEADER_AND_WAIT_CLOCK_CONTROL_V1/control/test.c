#include <stdio.h>
#include "g2_issuer_clock_bound_v1.h"
#include "g2_qpc_window_v1.h"
#include "g2_post_commit_poll_v1.h"
/* Numerical boundaries only. No role entry or process dispatch. */
int main(void) {
    G2IssuerClock ic={10000000,10000000,1160000000,780000000,790000000,775000000};
    G2QpcWindow qw={10000000,10000000,1160000000,790000000,
                   {{770000000,775000000},{760000000,765000000},{750000000,755000000}}};
    G2StartPollRoom co,ap;
    double work,hard;
    if (!g2_bound_issuer_clock(&ic,10000000,61000000,62000000,90.0,95.0,1.0,&work,&hard)) return 1;
    if (!(work>77.999 && work<=78.0 && hard>78.999 && hard<=79.0)) return 2;
    if (g2_bound_issuer_clock(&ic,10000000,61000000,62000000,90.0,95.0,1.5,&work,&hard)) return 3;
    if (g2_bound_issuer_clock(&ic,10000000,61000000,62000000,90.0,95.0,5.0,&work,&hard)) return 4;
    for (unsigned i=0;i<3;i++) {
        if (!g2_project_qpc_window(&qw,i,10000000,440000000,741000000,90,95,&work,&hard)) return 5;
        if (!(work>74.999 && work<hard)) return 6;
        if (g2_project_qpc_window(&qw,i,10000000,440000000,qw.roles[i].work,90,95,&work,&hard)) return 7;
    }
    if (!g2_start_poll_room(17,250,7,11,&co) || !g2_start_poll_room(37,1000,7,43,&ap)) return 8;
    if (g2_start_poll_room(36,1000,7,43,&ap) || g2_start_poll_room(17,250,6.999,11,&co)) return 9;
    if (g2_start_poll_delay(1000,43,43)!=0 || g2_start_poll_delay(1000,20,43)!=1000) return 10;
    unsigned int count=0;
    for (unsigned int i=1; i<=5000;i++) {
        int eligible=g2_bound_issuer_clock(&ic,10000000,61000000,62000000,90.0,95.0,(double)i/1000.0,&work,&hard);
        if (eligible!=(i<1500U)) return 11;
        if (eligible) count++;
    }
    printf("%u %u %u\n",count,3U,1500U);
    return 0;
}
