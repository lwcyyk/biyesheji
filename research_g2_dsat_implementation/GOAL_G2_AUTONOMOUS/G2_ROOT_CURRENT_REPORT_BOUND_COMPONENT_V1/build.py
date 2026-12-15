from pathlib import Path
import hashlib,json,os,subprocess

r=Path(__file__).resolve().parent;base=r.parent
prior=base/'G2_ROOT_BACKING_STATUS_REPORT_COMPONENT_V1'
old=base/'G2_ROOT25_REPORT_WIDTH_COMPONENT_V1.c'
cfg=json.loads((prior/'build.json').read_bytes())


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


text=old.read_text(encoding='utf8')
text=text[:text.index('static BOOL check_report_width(')]
assert text.count('#include "g2_native_outer_entry_v25.c"')==1
text=text.replace('#include "g2_native_outer_entry_v25.c"','#include "root_backing_status_diagnostic.c"',1)
test=r'''
static BOOL run_bound(size_t count,size_t held,size_t native_rows,BOOL deferred)
{
 size_t i;const char *start,*end;uint64_t measured,zeros=2,slots=2ULL*(ROOT_STOP+7),tight,upper;
 fill_renderer_inputs(3,deferred);
 if(count>TRACE_CAP||held>HANDLE_CAP||native_rows>count||native_rows<1)return FALSE;
 C.trace_count=count;C.held_count=held;
 for(i=0;i<held;++i){C.held[i].value=(HANDLE)(ULONG_PTR)UINT64_MAX;
  C.held[i].kind="AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA";C.held[i].issued=0;C.held[i].closed=0;}
 for(i=0;i<count;++i){Trace*t=&C.trace[i];ZeroMemory(t,sizeof(*t));t->op=UINT16_MAX;t->stage=2;t->tail=(uint8_t)(i%2);
  t->read=t->write=t->error=UINT32_MAX;t->returned=t->before=t->after=t->object=UINT64_MAX;}
 for(i=0;i<native_rows;++i)C.trace[i].op=(uint16_t)(i+1==native_rows?G2_PARENT_SAME_BACKING:G2_OP_SAME_BACKING);
 root_report(4194303);if(C.report_overflow)return FALSE;
 start=strstr(C.report,"\"API_phase_counts\":[");end=strstr(C.report,"],\"non_success_shaped_return_rows\":[");
 if(!start||!end||end<start)return FALSE;start+=sizeof("\"API_phase_counts\":")-1;measured=(uint64_t)(end+1-start);
 for(i=1;i<=ROOT_STOP+7;++i){char row[256];int n=snprintf(row,sizeof(row),
  "{\"api\":\"%s\",\"work\":[0,0,0,0,0],\"tail\":[0,0,0,0,0]}",root_api(parent_report_op(i)));
  if(n<=0||(size_t)n>=sizeof(row)||!strcmp(root_api(parent_report_op(i)),"UNKNOWN"))return FALSE;
  zeros+=(uint64_t)n+(i>1?1U:0U);}
 tight=zeros+3*decimal_extra_digits(count,slots)+2*decimal_extra_digits(count*(uint64_t)UINT32_MAX,slots);
 if(tight<measured)return FALSE;upper=C.report_used-measured+tight+64;
 printf("{\"rows\":%zu,\"held_slots\":%zu,\"native_rows\":%zu,\"deferred\":%s,"
        "\"sample_bytes\":%zu,\"api_sample_bytes\":%llu,\"api_bound_bytes\":%llu,"
        "\"conditional_upper\":%llu,\"receipt_cap\":%u}\n",count,held,native_rows,
        deferred?"true":"false",C.report_used,(unsigned long long)measured,
        (unsigned long long)tight,(unsigned long long)upper,ROOT_RECEIPT_CAP);
 return TRUE;
}

int main(void)
{
 return run_bound(704,41,18,FALSE)&&run_bound(704,64,18,FALSE)&&
        run_bound(704,160,18,FALSE)&&run_bound(999,160,18,FALSE)&&
        run_bound(1536,160,18,FALSE)?0:2;
}
'''
source=r/'report_bound.c';fresh(source,(text+test).encode())
exe=r/'report_bound.exe';obj=r/'report_bound.obj'
args=[x.replace(str(prior/'root_backing_status_diagnostic.c'),str(source))
        .replace(str(prior/'root_backing_status_diagnostic.obj'),str(obj))
        .replace(str(prior/'root_backing_status_diagnostic.exe'),str(exe)) for x in cfg['args']]
args.insert(0,'/I'+str(prior));args.append('/ENTRY:mainCRTStartup')
compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']
p=subprocess.run([str(compiler)]+args,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
fresh(r/'compiler.stdout.raw',p.stdout);fresh(r/'compiler.stderr.raw',p.stderr)
res={'compile_exit':p.returncode,'args':args,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
     'exe_sha256':hashlib.sha256(exe.read_bytes()).hexdigest() if exe.exists() else None,'formal_starts':0}
if p.returncode==0:
    q=subprocess.run([str(exe)],cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
    fresh(r/'stdout.raw',q.stdout);fresh(r/'stderr.raw',q.stderr)
    res.update({'exit':q.returncode,'rows':[json.loads(x) for x in q.stdout.splitlines()]})
fresh(r/'result.json',(json.dumps(res,indent=2)+'\n').encode());print(json.dumps(res));print(p.stdout.decode(errors='replace'));print(p.stderr.decode(errors='replace'))
