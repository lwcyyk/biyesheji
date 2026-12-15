from pathlib import Path
import hashlib,json,os,subprocess

r=Path(__file__).resolve().parent;base=r.parent
prior=base/'G2_ROOT_COMBINED_REPORT_COMPONENT_V1'
src=(prior/'root_combined_report_diagnostic.c').read_text(encoding='utf8')
cfg=json.loads((prior/'build.json').read_bytes())


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


old=' appendf("],\\\"handle_ledger\\\":[");'
new=r''' appendf("],\"native_backing_returns\":{\"source_op\":%u,\"parent_op\":%u,\"rows\":[",
          (unsigned)G2_OP_SAME_BACKING,(unsigned)G2_PARENT_SAME_BACKING);
 {BOOL first=TRUE;for(i=0;i<C.trace_count;i++){Trace*t=&C.trace[i];
  if(t->op==G2_OP_SAME_BACKING||t->op==G2_PARENT_SAME_BACKING){
   if(!first)appendf(",");first=FALSE;
   appendf("[%u,%u,%u,\"%llu\",%lu,\"%llu\",\"%llu\",\"%llu\",%lu]",
    t->op,t->tail,t->stage,(unsigned long long)t->returned,t->error,
    (unsigned long long)t->before,(unsigned long long)t->after,(unsigned long long)t->object,(DWORD)t->returned);
  }}}
 appendf("]},\"handle_ledger\":[");'''
# The source token contains C escape sequences. Construct with ordinary strings
# so the replacement matches the exact previous renderer.
old=' appendf("],\\"handle_ledger\\":[");'
new=new.replace('\\\\\\"','\\"')
assert src.count(old)==1,(old,src.count(old))
src=src.replace(old,new,1)
fresh(r/'g2_formal_provider_root_v3.h',(prior/'g2_formal_provider_root_v3.h').read_bytes())
source=r/'root_backing_status_diagnostic.c';fresh(source,src.encode())
exe=r/'root_backing_status_diagnostic.exe';obj=r/'root_backing_status_diagnostic.obj'
args=[x.replace(str(prior/'root_combined_report_diagnostic.c'),str(source))
        .replace(str(prior/'root_combined_report_diagnostic.obj'),str(obj))
        .replace(str(prior/'root_combined_report_diagnostic.exe'),str(exe)) for x in cfg['args']]
compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']
p=subprocess.run([str(compiler)]+args,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
fresh(r/'compiler.stdout.raw',p.stdout);fresh(r/'compiler.stderr.raw',p.stderr)
res={'compile_exit':p.returncode,'args':args,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
     'exe_sha256':hashlib.sha256(exe.read_bytes()).hexdigest() if exe.exists() else None,'formal_starts':0}
fresh(r/'build.json',(json.dumps(res,indent=2)+'\n').encode());print(json.dumps(res));print(p.stdout.decode(errors='replace'));print(p.stderr.decode(errors='replace'))
