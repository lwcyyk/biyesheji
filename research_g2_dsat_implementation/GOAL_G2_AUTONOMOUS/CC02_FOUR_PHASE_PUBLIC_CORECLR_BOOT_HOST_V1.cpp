
#include <windows.h>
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

static std::string read_manifest(const wchar_t* path)
{
    HANDLE handle=CreateFileW(path,GENERIC_READ,FILE_SHARE_READ,nullptr,OPEN_EXISTING,FILE_FLAG_OPEN_REPARSE_POINT,nullptr);
    if(handle==INVALID_HANDLE_VALUE)return {};
    LARGE_INTEGER size{};
    std::string out;
    if(GetFileSizeEx(handle,&size)&&size.QuadPart>0&&size.QuadPart<131072){
        out.resize(static_cast<size_t>(size.QuadPart));
        DWORD got=0;
        if(!ReadFile(handle,out.data(),static_cast<DWORD>(out.size()),&got,nullptr)||got!=out.size())out.clear();
    }
    CloseHandle(handle);
    return out;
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
    if(argc!=4)return 2;
    std::string root=utf8(Root);
    std::string list=read_manifest(argv[1]);
    if(!local_manifest(list,root))return 3;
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
    std::string selfPath=utf8(std::wstring(self,count)),assembly=utf8(argv[2]);
    std::string publicScript=utf8(argv[3]); if(selfPath.empty()||assembly.empty()||publicScript.empty()||publicScript.size()>15900)return 7;
    const char* keys[]={"TRUSTED_PLATFORM_ASSEMBLIES","APP_PATHS","NATIVE_DLL_SEARCH_DIRECTORIES"};
    const char* values[]={list.c_str(),root.c_str(),root.c_str()};
    void* instance=nullptr;
    unsigned domain=0;
    int hr=start(selfPath.c_str(),"CC02PublicRunnerResidency",3,keys,values,&instance,&domain);
    if(hr<0){std::fprintf(stderr,"CoreCLR init 0x%08x\n",(unsigned)hr);return 8;}
    unsigned managedExit=99;
    const char* forwarded[]={publicScript.c_str()}; hr=execute(instance,domain,1,forwarded,assembly.c_str(),&managedExit);
    int term=shutdown(instance,domain);
    if(hr<0||term<0){std::fprintf(stderr,"CoreCLR execute/shutdown 0x%08x/0x%08x\n",(unsigned)hr,(unsigned)term);return 9;}
    return static_cast<int>(managedExit);
}
