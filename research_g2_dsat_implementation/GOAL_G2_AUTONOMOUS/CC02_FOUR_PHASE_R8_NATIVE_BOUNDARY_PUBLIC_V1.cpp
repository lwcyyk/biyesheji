#define wmain CC02HiddenProductionEntry
#include "CC02_FOUR_PHASE_HOSTED_RUNNER_ENTRY_R8_BOUNDARY_DRAFT_V1.cpp"
#undef wmain

int wmain(int argc,wchar_t** argv)
{
    if(argc!=2)return 90;
    std::string ticket=utf8(argv[1]);
    bool accepted=bind_clock(ticket);
    if(!accepted){std::printf("{\"accepted\":false,\"sourceIoCalls\":0}\n");return 0;}
    bool timely=before(WorkUntil);
    HANDLE saved=INVALID_HANDLE_VALUE;
    bool pinned=false;
    {
        ReadLease original;
        std::string bytes;
        pinned=pinned_bytes(Managed,38912,"c77880ef68504e4f2d6a4bea1e5acedd70e094dbd82d3bd8f1849df04a378808",original,bytes);
        saved=original.handle;
    }
    DWORD flags=1;
    bool held=pinned&&GetHandleInformation(saved,&flags)&&flags==0;
    LARGE_INTEGER now{};QueryPerformanceCounter(&now);
    WorkUntil=now.QuadPart-1;TailUntil=now.QuadPart-1;
    ReadLease denied;
    std::string data;
    bool rejected=!pinned_bytes(Managed,38912,"c77880ef68504e4f2d6a4bea1e5acedd70e094dbd82d3bd8f1849df04a378808",denied,data)&&
        denied.handle==INVALID_HANDLE_VALUE&&data.empty()&&!before(TailUntil);
    bool released=saved==INVALID_HANDLE_VALUE||CloseHandle(saved);
    std::printf("{\"accepted\":true,\"timely\":%s,\"pinned\":%s,\"heldAfterScope\":%s,\"nonInherited\":%s,\"expiredBeforeSourceOpen\":%s,\"expiredFailureOutputDenied\":%s,\"fixtureReleased\":%s}\n",
        timely?"true":"false",pinned?"true":"false",held?"true":"false",flags==0?"true":"false",
        rejected?"true":"false",!before(TailUntil)?"true":"false",released?"true":"false");
    return timely&&pinned&&held&&rejected&&released?0:91;
}
