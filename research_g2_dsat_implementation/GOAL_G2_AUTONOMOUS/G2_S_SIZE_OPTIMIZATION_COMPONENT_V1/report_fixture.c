#include <fcntl.h>
#include <io.h>
#include "supervisor_v35_candidate.c"

int main(void)
{
 size_t predicted=0;unsigned i;
 if(_setmode(_fileno(stdout),_O_BINARY)==-1)return 2;
 ZeroMemory(&C,sizeof(C));ZeroMemory(&RB,sizeof(RB));
 C.trace_count=3;C.trace[0].op=O_PID;C.trace[0].stage=2;C.trace[0].returned=123;
 C.trace[1].op=O_READ;C.trace[1].stage=2;C.trace[1].read=4096;C.trace[1].transferred=13;C.trace[1].returned=1;
 C.trace[2].op=O_CLOSE;C.trace[2].stage=2;C.trace[2].tail=1;C.trace[2].returned=1;
 C.work_calls=2;C.tail_calls=1;C.source_read_requests=4096;C.read_requests=4096;C.source_work_read=4096;C.work_read=4096;
 for(i=0;i<8;++i){report(FALSE,predicted);if(C.report_used==predicted)break;predicted=C.report_used;}
 if(i==8||C.report_overflow)return 3;
 if(fwrite(C.report,1,C.report_used,stdout)!=C.report_used)return 4;
 return fflush(stdout)?5:0;
}
