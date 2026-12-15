#include <fcntl.h>
#include <io.h>
#include "root_capture_bound_diagnostic.c"

static BOOL emit(unsigned mode)
{
 Pin *p;DWORD n=0;size_t i,predicted=0;unsigned iteration;BOOL accepted;
 ZeroMemory(&C,sizeof(C));C.image_count=0;root_image_capture_failed=FALSE;root_failed_metadata_known=FALSE;
 root_failed_image_index=0;root_failed_path_state=0;p=&C.images[0];
 if(mode==0||mode==4){wcscpy_s(p->path,PATH_CAP,L"C:\\Windows\\System32\\x.dll");n=(DWORD)wcslen(p->path);}
 else if(mode==1){p->path[0]=L'D';p->path[1]=L':';p->path[2]=L'\\';
  for(i=3;i<203;++i)p->path[i]=L'A';p->path[203]=0;n=203;}
 else if(mode==2){p->path[0]=L'Q';p->path[1]=L'Z';n=0;}
 else if(mode==5){p->path[0]=L'Q';p->path[1]=L'Z';n=1;}
 else{for(i=0;i<PATH_CAP;++i)p->path[i]=L'X';n=PATH_CAP;}
 accepted=root_capture_path_admit(p,n);
 if(mode==0&&(!accepted||root_image_capture_failed))return FALSE;
 if(((mode>=1&&mode<=3)||mode==5)&&(accepted||!root_image_capture_failed))return FALSE;
 if(mode==4){if(!accepted)return FALSE;root_image_capture_failed=TRUE;root_failed_metadata_known=TRUE;
  root_failed_image_index=0;root_failed_path_state=1;p->identity.bytes=7;p->identity.links=1;p->identity.attributes=32;}
 for(iteration=0;iteration<8;++iteration){root_report(predicted);if(C.report_used==predicted)break;predicted=C.report_used;}
 if(iteration==8||C.report_overflow)return FALSE;
 return fwrite(C.report,1,C.report_used,stdout)==C.report_used;
}

int main(void)
{
 unsigned i;if(_setmode(_fileno(stdout),_O_BINARY)==-1)return 2;
 for(i=0;i<6;++i)if(!emit(i))return 3;
 return fflush(stdout)?4:0;
}
