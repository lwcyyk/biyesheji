#define WIN32_LEAN_AND_MEAN
#include <windows.h>
int wmain(void)
{
    HANDLE marker=CreateFileW(L"fixture_entered.marker",GENERIC_WRITE,FILE_SHARE_READ,NULL,
                              CREATE_NEW,FILE_ATTRIBUTE_NORMAL,NULL);
    if(marker!=INVALID_HANDLE_VALUE)CloseHandle(marker);
    return 99;
}
