#include <fcntl.h>
#include <io.h>
#include <float.h>
#include "supervisor_v35_candidate.c"

int main(void)
{
    size_t i;
    if(_setmode(_fileno(stdout),_O_BINARY)==-1)return 2;
    ZeroMemory(&C,sizeof(C));ZeroMemory(&RB,sizeof(RB));
    C.native_work=C.native_tail=C.status_calls=C.freq_calls=UINT64_MAX;
    C.self.pid=MAXDWORD;C.self.created=UINT64_MAX;
    C.self_type=C.self_elevation=C.self_integrity=MAXDWORD;
    C.child_type=C.child_elevation=MAXDWORD;
    C.self_peak_working=C.self_peak_commit=SIZE_MAX;
    for(i=0;i<PATH_CAP-1;i++){C.self.image[i]=(wchar_t)0x0800;C.child.image[i]=(wchar_t)0x0800;}
    C.self.image[PATH_CAP-1]=0;C.child.image[PATH_CAP-1]=0;
    C.frequency.QuadPart=-1;C.start_qpc=C.last_qpc=UINT64_MAX;C.epoch=-DBL_MAX;
    memset(C.guard_submitted,0xff,sizeof(C.guard_submitted));
    memset(C.guard_observed,0xff,sizeof(C.guard_observed));
    memset(C.guard_account,0xff,sizeof(C.guard_account));
    C.work_calls=C.tail_calls=C.read_requests=C.work_read=C.tail_read=UINT64_MAX;
    C.write_requests=C.returned_writes=C.raw_reservation=C.clocks=UINT64_MAX;
    C.live=C.peak=SIZE_MAX;
    report(FALSE,0);
    if(C.report_overflow||!C.report_used)return 3;
    if(fwrite(C.report,1,C.report_used,stdout)!=C.report_used)return 4;
    return fflush(stdout)?5:0;
}
