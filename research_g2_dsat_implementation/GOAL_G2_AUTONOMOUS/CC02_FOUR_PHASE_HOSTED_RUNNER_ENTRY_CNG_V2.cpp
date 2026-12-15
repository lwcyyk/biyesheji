
#include <windows.h>
#include <bcrypt.h>
#include <cstdio>
#include <string>

static const wchar_t Root[] =
L"C:\\Program Files\\WindowsApps\\OpenAI.CodexPrimaryRuntime.v26-1116-1210-0_26.1116.1210.0_x64__3k8sg7r9htsxt\\dependencies\\native\\powershell";

typedef int (WINAPI *initialize_fn)(const char*,const char*,int,const char**,const char**,void**,unsigned*);
typedef int (WINAPI *execute_fn)(void*,unsigned,int,const char**,const char*,unsigned*);
typedef int (WINAPI *shutdown_fn)(void*,unsigned);

static std::string utf8(const std::wstring& s)
{
    int n=WideCharToMultiByte(CP_UTF8,WC_ERR_INVALID_CHARS,s.data(),static_cast<int>(s.size()),nullptr,0,nullptr,nullptr);
    if(n<=0)return {};
    std::string out(n,'\0');
    if(WideCharToMultiByte(CP_UTF8,WC_ERR_INVALID_CHARS,s.data(),static_cast<int>(s.size()),out.data(),n,nullptr,nullptr)!=n)return {};
    return out;
}


static const wchar_t Manifest[]=L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_FOUR_PHASE_R5_PUBLIC_CORECLR_TPA_V1.txt";
static const wchar_t Managed[]=L"D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\CC02_FOUR_PHASE_HOSTED_RUNNER_ENTRY_V1.dll";

struct ReadLease
{
    HANDLE handle=INVALID_HANDLE_VALUE;
    ~ReadLease(){if(handle!=INVALID_HANDLE_VALUE)CloseHandle(handle);}
    ReadLease()=default;
    ReadLease(const ReadLease&)=delete;
    ReadLease& operator=(const ReadLease&)=delete;
};

static bool pinned_bytes(const wchar_t* path,DWORD width,const char* expected,ReadLease& lease,std::string& body)
{
    lease.handle=CreateFileW(path,GENERIC_READ,FILE_SHARE_READ,nullptr,OPEN_EXISTING,FILE_FLAG_OPEN_REPARSE_POINT,nullptr);
    if(lease.handle==INVALID_HANDLE_VALUE)return false;
    FILE_ATTRIBUTE_TAG_INFO attrs{};
    if(!GetFileInformationByHandleEx(lease.handle,FileAttributeTagInfo,&attrs,sizeof attrs)||
        (attrs.FileAttributes&(FILE_ATTRIBUTE_REPARSE_POINT|FILE_ATTRIBUTE_DIRECTORY))!=0)return false;
    const std::wstring final=std::wstring(L"\\\\?\\")+path;
    std::wstring read(final.size()+1,L'\0');
    DWORD length=GetFinalPathNameByHandleW(lease.handle,read.data(),static_cast<DWORD>(read.size()),0);
    if(length!=final.size()||read.compare(0,length,final)!=0)return false;

    LARGE_INTEGER size{};
    if(!GetFileSizeEx(lease.handle,&size)||size.QuadPart!=width)return false;
    body.resize(width);
    DWORD got=0;
    if(!ReadFile(lease.handle,body.data(),width,&got,nullptr)||got!=width)return false;
    BCRYPT_ALG_HANDLE algorithm=nullptr;
    if(BCryptOpenAlgorithmProvider(&algorithm,BCRYPT_SHA256_ALGORITHM,nullptr,0)!=0)return false;

    DWORD objectSize=0,propertySize=0;
    NTSTATUS status=BCryptGetProperty(algorithm,BCRYPT_OBJECT_LENGTH,
        reinterpret_cast<PUCHAR>(&objectSize),sizeof objectSize,&propertySize,0);
    if(status!=0||propertySize!=sizeof objectSize||objectSize==0||objectSize>4096){
        BCryptCloseAlgorithmProvider(algorithm,0);
        return false;
    }
    std::string object(objectSize,'\0');
    BCRYPT_HASH_HANDLE hash=nullptr;
    status=BCryptCreateHash(algorithm,&hash,reinterpret_cast<PUCHAR>(object.data()),objectSize,nullptr,0,0);
    UCHAR sha[32];
    if(status==0)status=BCryptHashData(hash,reinterpret_cast<PUCHAR>(body.data()),width,0);
    if(status==0)status=BCryptFinishHash(hash,sha,sizeof sha,0);
    if(hash)BCryptDestroyHash(hash);
    BCryptCloseAlgorithmProvider(algorithm,0);
    if(status!=0)return false;
    static const char hex[]="0123456789abcdef";
    char digest[65]{};
    for(unsigned i=0;i<sizeof sha;i++){digest[2*i]=hex[sha[i]>>4];digest[2*i+1]=hex[sha[i]&15];}
    return std::string(digest)==expected;
}

static bool local_manifest(const std::string& list,const std::string& root)
{
    std::string prefix=root+"\\";
    size_t start=0;
    unsigned count=0;
    while(start<list.size()){
        size_t end=list.find(';',start);
        std::string item=list.substr(start,(end==std::string::npos?list.size():end)-start);
        if(item.compare(0,prefix.size(),prefix)!=0||item.size()<=prefix.size())return false;
        const std::string leaf=item.substr(prefix.size());
        if(leaf.find_first_of("\\/:")!=std::string::npos||leaf.find("..")!=std::string::npos||
            leaf.size()<4||leaf.compare(leaf.size()-4,4,".dll")!=0)return false;
        count++;
        if(end==std::string::npos)break;
        start=end+1;
    }
    return count==279;
}

int wmain(int argc,wchar_t** argv)
{
    if(argc!=2)return 2;
    std::string root=utf8(Root);
    ReadLease tpa,managed;
    std::string list,managedBytes;
    if(!pinned_bytes(Manifest,46683,"f205d8d8704d17bba78a91003b8dcdf6e35fa5162d7c32eed3a1807086e46ee8",tpa,list)||!local_manifest(list,root))return 3;
    if(!pinned_bytes(Managed,35328,"417c3e434adc6c6c76494ae1fe2445888beaefaf7f591fef1dda59b1dbd6b368",managed,managedBytes))return 10;
    managedBytes.clear();
    if(!SetDefaultDllDirectories(LOAD_LIBRARY_SEARCH_SYSTEM32|LOAD_LIBRARY_SEARCH_USER_DIRS))return 4;
    auto cookie=AddDllDirectory(Root);
    if(!cookie)return 4;
    std::wstring image=std::wstring(Root)+L"\\coreclr.dll";
    auto module=LoadLibraryExW(image.c_str(),nullptr,LOAD_LIBRARY_SEARCH_DLL_LOAD_DIR|
        LOAD_LIBRARY_SEARCH_SYSTEM32|LOAD_LIBRARY_SEARCH_USER_DIRS);
    if(!module)return 5;
    auto start=reinterpret_cast<initialize_fn>(GetProcAddress(module,"coreclr_initialize"));
    auto execute=reinterpret_cast<execute_fn>(GetProcAddress(module,"coreclr_execute_assembly"));
    auto shutdown=reinterpret_cast<shutdown_fn>(GetProcAddress(module,"coreclr_shutdown"));
    if(!start||!execute||!shutdown)return 6;
    wchar_t self[32768];
    DWORD count=GetModuleFileNameW(nullptr,self,32768);
    if(!count||count>=32768)return 7;
    std::string selfPath=utf8(std::wstring(self,count)),assembly=utf8(Managed);
    std::string ticket=utf8(argv[1]); if(selfPath.empty()||assembly.empty()||ticket.empty()||ticket.size()>4096)return 7;
    const char* keys[]={"TRUSTED_PLATFORM_ASSEMBLIES","APP_PATHS","NATIVE_DLL_SEARCH_DIRECTORIES"};
    const char* values[]={list.c_str(),root.c_str(),root.c_str()};
    void* instance=nullptr;
    unsigned domain=0;
    int hr=start(selfPath.c_str(),"CC02PublicRunnerResidency",3,keys,values,&instance,&domain);
    if(hr<0){std::fprintf(stderr,"CoreCLR init 0x%08x\n",(unsigned)hr);return 8;}
    unsigned managedExit=99;
    const char* forwarded[]={ticket.c_str()}; hr=execute(instance,domain,1,forwarded,assembly.c_str(),&managedExit);
    int term=shutdown(instance,domain);
    if(hr<0||term<0){std::fprintf(stderr,"CoreCLR execute/shutdown 0x%08x/0x%08x\n",(unsigned)hr,(unsigned)term);return 9;}
    return static_cast<int>(managedExit);
}
