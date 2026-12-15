/* Fixture exports the exact candidate adoption helper, preserving acquired
   originals until the parent verifies actual child terminal state. */
#define wmain unused_fixture_embedded_role
#include "supervisor_candidate.c"
#undef wmain
#include "g2_issuer_entry_offer_adopt_v1.h"

static G2IssuerAdoptedOffer state;

__declspec(dllexport) int __cdecl AdoptFixtureOffer(HANDLE original,DWORD pid,uint64_t born,
        const wchar_t *entry,const wchar_t *root,const wchar_t *raw,
        const char *frame,size_t count,char *output,size_t cap)
{
    char wanted[65],wrong[65],id[49];
    uint64_t work;
    int n;
    if(state.root || state.raw_reader || !output || cap<256U || !g2_chain_open_meter(65536,16))return 2;
    memset(wanted,'a',64);wanted[64]=0;
    memcpy(wrong,wanted,sizeof(wanted));wrong[0]='b';
    work=C.work_calls;
    if(issuer_adopt_entry_offer(original,pid,born,entry,root,raw,wrong,frame,count,&state) ||
       state.root || state.raw_reader || C.work_calls!=work || strcmp(C.issue,"ISSUER_ENTRY_OFFER_SCOPE"))
        return 3;
    C.issue[0]=0;
    if(!issuer_adopt_entry_offer(original,pid,born,entry,root,raw,wanted,frame,count,&state))return 4;
    identity_text(state.raw.id,id);
    n=snprintf(output,cap,
        "{\"root_pid\":%lu,\"root_created\":\"%llu\",\"raw_file_id\":\"%s\",\"raw_bytes\":%llu,"
        "\"wrong_manifest_calls\":0,\"work_calls\":%llu,\"actual_entry_handle_bound\":true}",
        state.root_pid,(unsigned long long)state.root_created,id,(unsigned long long)state.raw.bytes,
        (unsigned long long)(C.work_calls-work));
    return n>0&&(size_t)n<cap ? 0:5;
}

__declspec(dllexport) int __cdecl ObserveFixtureOfferEnd(char *output,size_t cap)
{
    DWORD exit_code=0,pid;
    FILETIME b={0},e={0},k={0},u={0};
    BOOL closed;
    int n;
    if(!state.root || !state.raw_reader || !output || cap<256U)return 2;
    C.tail=TRUE;C.tail_read_cap=65536;
    if((DWORD)CALL(O_WAIT,0,0,WaitForSingleObject(state.root,1000))!=WAIT_OBJECT_0 ||
       !CALL(O_TIMES,32,0,GetProcessTimes(state.root,&b,&e,&k,&u)) ||
       (pid=(DWORD)CALL(O_PID,4,0,GetProcessId(state.root)))!=state.root_pid ||
       ft64(b)!=state.root_created || ft64(e)<ft64(b) ||
       !CALL(O_EXIT,4,0,GetExitCodeProcess(state.root,&exit_code)) || exit_code!=86 ||
       !same_file_end(state.raw_reader,&state.raw))return 3;
    closed=release_all();
    n=snprintf(output,cap,"{\"root_pid\":%lu,\"root_exited\":\"%llu\",\"root_exit\":%lu,"
          "\"original_terminal\":true,\"source_end_matches\":true,\"all_handles_closed\":%s,\"tail_calls\":%llu}",
          pid,(unsigned long long)ft64(e),exit_code,closed?"true":"false",(unsigned long long)C.tail_calls);
    return closed && n>0 && (size_t)n<cap ? 0:4;
}
