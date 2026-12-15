
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#define RANGE 524288u
static uint8_t digits[RANGE+2226],ceil_chunks[RANGE],delta[RANGE];
static unsigned dec(unsigned n){unsigned d=1;while(n>=10){d++;n/=10;}return d;}
static int audit(unsigned role,unsigned bound){unsigned base_pc,p,max_delta=0,B,d,max_distance=0,wB=0,wPC=0,wSeed=0;uint64_t states=0;
 for(base_pc=16;base_pc<=177;base_pc++){
  unsigned initial=role==0?2+dec(2225)+1+dec(base_pc)+dec(6*base_pc)+dec(3*base_pc):3+dec(base_pc);
  unsigned K=0;
  for(p=0;p<RANGE;p++){
   unsigned pc=base_pc+ceil_chunks[p];unsigned value=role==0?2*digits[p]+digits[p+2225]+digits[p+1]+digits[pc]+digits[6*pc]+digits[3*pc]:2*digits[p]+digits[p+1]+digits[pc];
   if(value<initial)return 2;delta[p]=(uint8_t)(value-initial);if(delta[p]>K)K=delta[p];if(p&&delta[p]<delta[p-1])return 3;
  }
  if(K>=64||bound+K>=RANGE)return 4;if(K>max_delta)max_delta=K;
  for(B=0;B<=bound;B++){
   uint8_t next[64],distance[64];unsigned i;memset(distance,255,sizeof(distance));
   for(d=0;d<=K;d++){next[d]=delta[B+d];if(next[d]>K||(d&&next[d]<next[d-1]))return 5;}
   for(d=0;d<=K;d++)if(distance[d]==255){unsigned path[64],length=0,cur=d;
    while(distance[cur]==255&&next[cur]!=cur){if(length>=K+1)return 6;path[length++]=cur;cur=next[cur];}
    if(distance[cur]==255)distance[cur]=0;
    while(length){unsigned previous=path[--length];distance[previous]=(uint8_t)(distance[cur]+1);cur=previous;}
   }
   for(i=0;i<=K;i++){states++;if(distance[i]>max_distance){max_distance=distance[i];wB=B;wPC=base_pc;wSeed=i;}}
  }
 }
 if(max_distance+3>8)return 7;
 printf("{\"role\":\"%s\",\"base_bound\":%u,\"base_pc_min\":16,\"base_pc_max\":177,\"max_header_delta\":%u,\"states\":%llu,\"max_distance_to_fixed\":%u,\"max_report_calls_with_state_settling\":%u,\"loop_cap\":8,\"witness\":[%u,%u,%u],\"Native_starts\":0}\n",role==0?"S12":"Root8",bound,max_delta,(unsigned long long)states,max_distance,max_distance+3,wB,wPC,wSeed);return 0;
}
int main(void){unsigned p;for(p=0;p<RANGE+2226;p++)digits[p]=(uint8_t)dec(p);for(p=0;p<RANGE;p++)ceil_chunks[p]=(uint8_t)((p+8191)/8192+(p+131071)/131072);if(audit(0,262144))return 2;if(audit(1,262144))return 2;return 0;}
