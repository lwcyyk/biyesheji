#include <fcntl.h>
#include <io.h>
#include "root_trace_guard_diagnostic.c"

static BOOL emit(void)
{
 size_t predicted=0;unsigned i;
 for(i=0;i<8;++i){root_report(predicted);if(C.report_used==predicted)break;predicted=C.report_used;}
 if(i==8||C.report_overflow)return FALSE;
 return fwrite(C.report,1,C.report_used,stdout)==C.report_used;
}
int main(void)
{
 if(_setmode(_fileno(stdout),_O_BINARY)==-1)return 2;
 ZeroMemory(&C,sizeof(C));g2_root_trace_refused=FALSE;g2_root_refusal_count=0;
 if(!emit())return 3;
 g2_root_note_refusal(O_SLEEP,1);C.tail=TRUE;g2_root_note_refusal((Op)(O_LAST+114),2);
 if(!emit())return 4;
 g2_root_refusal_count=MAXDWORD;g2_root_note_refusal(O_CLOSE,1);
 if(!emit())return 5;
 return fflush(stdout)?6:0;
}
