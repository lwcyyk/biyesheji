#include "entry_cap_candidate.c"
#include "g2_root_trace_receipt_contract_v1.h"
#include "cases.h"
int main(void)
{
 size_t i;unsigned accepted=0,rejected=0;
 _Static_assert(G2_OP_SAME_BACKING==68 && O_LAST+114==179,"opcode binding");
 for(i=0;i<_countof(cases);++i){BOOL actual;ZeroMemory(&C,sizeof(C));
  actual=g2_validate_root_trace_receipt(cases[i].body,strlen(cases[i].body));
  if(actual!=cases[i].expected){printf("{\"state\":\"FAIL\",\"case\":\"%s\"}\n",cases[i].name);return 2;}
  if(actual)++accepted;else ++rejected;
 }
 printf("{\"state\":\"PASS\",\"accepted\":%u,\"rejected\":%u,\"formal_starts\":0}\n",accepted,rejected);
 return 0;
}
