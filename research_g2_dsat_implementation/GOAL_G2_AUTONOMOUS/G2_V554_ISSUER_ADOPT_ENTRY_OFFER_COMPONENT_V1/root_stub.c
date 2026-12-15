#include <windows.h>
int wmain(void)
{
    HANDLE mark=CreateFileW(L"ROOT_STUB_ENTERED.marker",GENERIC_WRITE,FILE_SHARE_READ,NULL,CREATE_NEW,0,NULL);
    if(mark!=INVALID_HANDLE_VALUE)CloseHandle(mark);
    return 99;
}
