from pathlib import Path
import copy,hashlib,json,os,subprocess

r=Path(__file__).resolve().parent;base=r.parent
prior=base/'G2_ROOT_KEEPER_RECEIPT_CAP_CANDIDATE_V1';entry=prior/'entry'
cfg=json.loads((prior/'builds.json').read_bytes())['entry'][0]


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


guard={'limit':704,'backing_limit':18,'backing_count':2,'refused':False,'first_op':0,'phase':0,'reason':0,'count':0,'overflow':False}
row1=[68,0,2,'0',0,'1','2','0',0];row2=[179,0,2,'0',0,'3','4','0',0]
basewire={'trace_guard':guard,'ROOT_image_capture_failure':None,
          'native_backing_returns':{'source_op':68,'parent_op':179,'rows':[row1,row2]},'other':{'x':[1,2]}}
cases=[]
def add(name,obj,expected):cases.append((name,json.dumps(obj,separators=(',',':')),expected))
add('valid',basewire,True)
def mutation(name,fn,expected=False):
    x=copy.deepcopy(basewire);fn(x);add(name,x,expected)
mutation('missing_guard',lambda x:x.pop('trace_guard'))
mutation('refused',lambda x:x['trace_guard'].__setitem__('refused',True))
mutation('count_mismatch',lambda x:x['trace_guard'].__setitem__('backing_count',3))
mutation('nonzero_status',lambda x:x['native_backing_returns']['rows'][1].__setitem__(8,3221225684))
mutation('stage_unknown',lambda x:x['native_backing_returns']['rows'][1].__setitem__(2,1))
mutation('missing_parent',lambda x:x['native_backing_returns']['rows'].pop())
mutation('too_many',lambda x:x['native_backing_returns']['rows'].extend([row1]*17))
mutation('bad_op',lambda x:x['native_backing_returns']['rows'][0].__setitem__(0,999))
mutation('capture_failure',lambda x:x.__setitem__('ROOT_image_capture_failure',{'path':None}))
mutation('last_error_nonzero_allowed',lambda x:x['native_backing_returns']['rows'][0].__setitem__(4,5),True)
mutation('return_not_zero',lambda x:x['native_backing_returns']['rows'][0].__setitem__(3,'1'))
mutation('row_short',lambda x:x['native_backing_returns']['rows'][0].pop())
mutation('wrong_source_opcode',lambda x:x['native_backing_returns'].__setitem__('source_op',69))
mutation('refusal_overflow',lambda x:x['trace_guard'].__setitem__('overflow',True))
mutation('error_not_number',lambda x:x['native_backing_returns']['rows'][0].__setitem__(4,'bad'))
mutation('two_parents',lambda x:x['native_backing_returns']['rows'][0].__setitem__(0,179))
mutation('invalid_time',lambda x:x['native_backing_returns']['rows'][0].__setitem__(5,'bad'))
mutation('overflow_time',lambda x:x['native_backing_returns']['rows'][0].__setitem__(5,'18446744073709551616'))
mutation('noncanonical_time',lambda x:x['native_backing_returns']['rows'][0].__setitem__(6,'01'))
mutation('max_time_allowed',lambda x:x['native_backing_returns']['rows'][0].__setitem__(5,'18446744073709551615'),True)
valid=cases[0][1]
cases.append(('duplicate_top',valid[:-1]+',"trace_guard":{}}',False))
cases.append(('duplicate_nested',valid.replace('"limit":704','"limit":704,"limit":704',1),False))
cases.append(('malformed_unknown',valid[:-1]+',"ignored":[0,]}',False))
rows=[]
for name,wire,expected in cases:
    rows.append('{'+json.dumps(name)+','+json.dumps(wire)+','+('TRUE' if expected else 'FALSE')+'}')
fresh(r/'cases.h',('static const struct {const char *name,*body;BOOL expected;} cases[]={\n'+',\n'.join(rows)+'\n};\n').encode())
fixture=r'''#include "entry_cap_candidate.c"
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
'''
source=r/'contract_fixture.c';fresh(source,fixture.encode())
exe=r/'contract_fixture.exe';obj=r/'contract_fixture.obj'
args=[x.replace(str(entry/'entry_cap_candidate.c'),str(source)).replace(str(entry/'diagnostic.obj'),str(obj))
        .replace(str(entry/'diagnostic.exe'),str(exe)) for x in cfg['args']]
args.insert(0,'/I'+str(entry));args.append('/ENTRY:mainCRTStartup')
compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']
p=subprocess.run([str(compiler)]+args,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
fresh(r/'compiler.stdout.raw',p.stdout);fresh(r/'compiler.stderr.raw',p.stderr)
res={'compile_exit':p.returncode,'args':args,'case_count':len(cases),'formal_starts':0,
     'exe_sha256':hashlib.sha256(exe.read_bytes()).hexdigest() if exe.exists() else None}
if p.returncode==0:
    q=subprocess.run([str(exe)],cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
    fresh(r/'stdout.raw',q.stdout);fresh(r/'stderr.raw',q.stderr)
    res.update({'exit':q.returncode,'actual':json.loads(q.stdout) if q.stdout else None})
fresh(r/'result.json',(json.dumps(res,indent=2)+'\n').encode());print(json.dumps(res));print(p.stderr.decode(errors='replace'))
