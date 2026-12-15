#include <windows.h>
#include <bcrypt.h>
#include <cstdio>
#include <string>
#include <utility>

struct Counters { int file=0,crypto=0,close=0; DWORD bytes=0; } counts;

#define COUNTED(Api,Member) \
    template<typename... A> static auto sample_##Api(A&&... args){ \
        ++counts.Member; return ::Api(std::forward<A>(args)...); \
    }
COUNTED(CreateFileW,file)
COUNTED(GetFileInformationByHandleEx,file)
COUNTED(GetFinalPathNameByHandleW,file)
COUNTED(GetFileSizeEx,file)
COUNTED(BCryptOpenAlgorithmProvider,crypto)
COUNTED(BCryptGetProperty,crypto)
COUNTED(BCryptCreateHash,crypto)
COUNTED(BCryptHashData,crypto)
COUNTED(BCryptFinishHash,crypto)
COUNTED(BCryptDestroyHash,crypto)
COUNTED(BCryptCloseAlgorithmProvider,crypto)
COUNTED(BCryptHash,crypto)
COUNTED(CloseHandle,close)

static BOOL sample_ReadFile(HANDLE file,LPVOID out,DWORD width,LPDWORD got,LPOVERLAPPED io)
{
    ++counts.file;counts.bytes+=width;return ::ReadFile(file,out,width,got,io);
}

#define CreateFileW sample_CreateFileW
#define GetFileInformationByHandleEx sample_GetFileInformationByHandleEx
#define GetFinalPathNameByHandleW sample_GetFinalPathNameByHandleW
#define GetFileSizeEx sample_GetFileSizeEx
#define ReadFile sample_ReadFile
#define BCryptOpenAlgorithmProvider sample_BCryptOpenAlgorithmProvider
#define BCryptGetProperty sample_BCryptGetProperty
#define BCryptCreateHash sample_BCryptCreateHash
#define BCryptHashData sample_BCryptHashData
#define BCryptFinishHash sample_BCryptFinishHash
#define BCryptDestroyHash sample_BCryptDestroyHash
#define BCryptCloseAlgorithmProvider sample_BCryptCloseAlgorithmProvider
#define BCryptHash sample_BCryptHash
#define CloseHandle sample_CloseHandle
#define wmain excluded_actual_host_main
#if CC02_NEW_PIN
#include "CC02_FOUR_PHASE_HOSTED_RUNNER_ENTRY_EMBEDDED_TPA_V6.cpp"
#else
#include "CC02_FOUR_PHASE_HOSTED_RUNNER_ENTRY_EMBEDDED_TPA_V5.cpp"
#endif
#undef wmain

int wmain(int argc,wchar_t** argv)
{
    if(argc!=4)return 2;
    std::string expected=utf8(argv[3]);
    wchar_t* tail=nullptr;
    unsigned long width=wcstoul(argv[2],&tail,10);
    if(!tail||*tail||width>65536||expected.size()!=64)return 3;
    std::string body;
    bool accepted=false;
    {
        ReadLease original;
        accepted=pinned_bytes(argv[1],static_cast<DWORD>(width),expected.c_str(),original,body);
    }
    std::printf("{\"accepted\":%s,\"fileCalls\":%d,\"cryptoCalls\":%d,\"closeCalls\":%d,\"requestedRead\":%lu}\n",
        accepted?"true":"false",counts.file,counts.crypto,counts.close,
        static_cast<unsigned long>(counts.bytes));
    return 0;
}
