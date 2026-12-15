#define wmain CC02FrozenHostMain
#include "CC02_FOUR_PHASE_HOSTED_RUNNER_ENTRY_EMBEDDED_TPA_V15.cpp"
#undef wmain
#include <cstdlib>

int wmain(int argc,wchar_t** argv)
{
    if(argc!=4)return 2;
    const DWORD width=static_cast<DWORD>(std::wcstoul(argv[2],nullptr,10));
    const std::string digest=utf8(argv[3]);
    std::string bytes;
    ReadLease lease;
    if(!pinned_bytes(argv[1],width,digest.c_str(),lease,bytes))return 3;
    const size_t used=bytes.size(),before=bytes.capacity();
    bytes.clear();
    const size_t retained=bytes.capacity();
    std::string().swap(bytes);
    const size_t released=bytes.capacity();
    FILE_STANDARD_INFO info{};
    const bool original=GetFileInformationByHandleEx(lease.handle,FileStandardInfo,&info,sizeof info)!=0&&
        info.EndOfFile.QuadPart==width;
    if(!original||used!=width||retained<static_cast<size_t>(width)+1||released>retained)return 4;
    std::printf("{\"schema\":\"cc02-native-bootstrap-buffer-capacity-v1\",\"sourceBytes\":%llu,"
        "\"beforeCapacity\":%llu,\"afterClearCapacity\":%llu,\"afterEmptySwapCapacity\":%llu,"
        "\"sourcePinRetained\":true,\"oldImageArrayBytes\":%llu,\"formalStarts\":0,\"remaining\":1}\n",
        static_cast<unsigned long long>(used),static_cast<unsigned long long>(before),
        static_cast<unsigned long long>(retained),static_cast<unsigned long long>(released),
        static_cast<unsigned long long>(sizeof(wchar_t)*32768));
    return 0;
}
