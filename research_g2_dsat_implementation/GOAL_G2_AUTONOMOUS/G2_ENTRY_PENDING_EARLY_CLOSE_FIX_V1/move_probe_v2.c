#include "entry_test_snapshot.c"
int main(int argc,char **argv){
 wchar_t text[23][64],*wargv[29];G2FormalProviders providers={0};HANDLE out[22]={0};
 size_t i,early=0,forwarded=0,remaining=0;uint64_t before,delta=0;BOOL captured,accepted,moved=FALSE,registered,released,ok,budget=FALSE;
 if(argc!=25||(!strcmp(argv[1],"good")?(budget=FALSE,0):(!strcmp(argv[1],"budget")?(budget=TRUE,0):1))||!g2_chain_open_meter(0,64))return 2;
 for(i=0;i<29;i++)wargv[i]=L"fixture";
 for(i=0;i<23;i++){if(!MultiByteToWideChar(CP_UTF8,MB_ERR_INVALID_CHARS,argv[2+i],-1,text[i],64))return 2;wargv[i?6+i:5]=text[i];}
 captured=g2_pending_capture(wargv,FALSE);accepted=captured&&g2_formal_provider_accept(wargv+7,&providers);
 if(!accepted)goto finish;
 before=C.work_calls;if(budget)C.work_cap=(DWORD)C.work_calls+1;
 moved=g2_root_birth_move_providers(&providers,out);delta=C.work_calls-before;
 for(i=0;i<23;i++)if(entry_pending.early_closed[i])early++;
 for(i=0;i<22;i++){if(out[i])forwarded++;if(providers.handles[i])remaining++;}
finish:
 if(!accepted){moved=FALSE;delta=0;}
 registered=g2_pending_register_remaining();released=release_all();g2_pending_count_closed();
 ok=captured&&accepted&&entry_pending.count==23&&entry_pending.closed==23&&entry_pending.unresolved==0&&C.live==0&&
   ((!budget&&moved&&registered&&released&&!C.uncertain&&early==22&&forwarded==22&&remaining==0&&delta==66)||
    (budget&&!moved&&!registered&&!released&&C.uncertain&&early==0&&forwarded==1&&remaining==22&&delta==1));
 printf("{\"state\":\"%s\",\"mode\":\"%s\",\"captured\":%s,\"accepted\":%s,\"moved\":%s,\"registered\":%s,\"released\":%s,\"early_confirmed\":%zu,\"forwarded\":%zu,\"remaining\":%zu,\"work_delta\":%llu,\"pending_closed\":%lu,\"pending_unresolved\":%lu,\"uncertain\":%s,\"live\":%zu,\"peak\":%zu,\"issue\":\"%s\",\"formal_starts\":0}\n",ok?"PASS_EXPECTED_MOVE":"FAIL",argv[1],captured?"true":"false",accepted?"true":"false",moved?"true":"false",registered?"true":"false",released?"true":"false",early,forwarded,remaining,(unsigned long long)delta,entry_pending.closed,entry_pending.unresolved,C.uncertain?"true":"false",C.live,C.peak,C.issue);
 return ok?0:5;
}
