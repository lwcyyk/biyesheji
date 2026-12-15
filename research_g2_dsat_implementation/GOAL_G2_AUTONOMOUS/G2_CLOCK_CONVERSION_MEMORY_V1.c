
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
static BOOL policy_clock_from_tick(uint64_t tick,double*out){int64_t ns;volatile double d;
 if(tick<1000||tick>((uint64_t)INT64_MAX)/1000000)return FALSE;
 ns=(int64_t)(tick*1000000);
 if(ns%1000000000==0)d=(double)(ns/1000000000);else{d=(double)ns;d/=1e9;}
 *out=d;return TRUE;
}

int main(void){uint64_t cases[]={0,1,999,1000,1001,15625,184159484,9007199254ULL,9007199255ULL,9223372036854ULL,9223372036855ULL,UINT64_MAX};unsigned i;double d;
 for(i=0;i<sizeof(cases)/sizeof(cases[0]);i++){uint64_t bits=0;BOOL ok=policy_clock_from_tick(cases[i],&d);if(ok)memcpy(&bits,&d,8);printf("{\"tick\":\"%llu\",\"valid\":%s,\"bits\":\"%016llx\",\"value\":%.17g}\n",(unsigned long long)cases[i],ok?"true":"false",(unsigned long long)bits,ok?d:0);}
 {ULONGLONG tick=GetTickCount64();uint64_t bits; if(!policy_clock_from_tick(tick,&d))return 2;memcpy(&bits,&d,8);printf("{\"actual_tick\":\"%llu\",\"bits\":\"%016llx\",\"value\":%.17g}\n",tick,(unsigned long long)bits,d);}return 0;
}
