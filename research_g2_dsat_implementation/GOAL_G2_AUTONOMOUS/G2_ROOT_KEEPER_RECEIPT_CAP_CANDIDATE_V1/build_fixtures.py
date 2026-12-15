from pathlib import Path
import hashlib,json,os,subprocess

r=Path(__file__).resolve().parent;base=r.parent;cfg=json.loads((r/'builds.json').read_bytes())
compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


old=base/'G2_ROOT_TRACE_RESERVE_COMPONENT_V2'/'report_trace_bound.c'
s=old.read_text(encoding='utf8');assert s.count('#include "root_trace_guard_diagnostic.c"')==1
source=r/'report_cap_bound.c';fresh(source,s.replace('#include "root_trace_guard_diagnostic.c"','#include "root_cap_candidate.c"',1).encode())
jobs=[('report_cap_bound',source,cfg['root'],r/'root'/'root_cap_candidate.c',r/'root'/'root.obj',r/'root'/'root.exe',r/'root'),
      ('keeper_boundary',r/'keeper_boundary.c',cfg['entry'][0],r/'entry'/'entry_cap_candidate.c',r/'entry'/'diagnostic.obj',r/'entry'/'diagnostic.exe',r/'entry')]
rows=[]
for name,src,c,oldsrc,oldobj,oldexe,inc in jobs:
    obj=r/(name+'.obj');exe=r/(name+'.exe')
    args=[x.replace(str(oldsrc),str(src)).replace(str(oldobj),str(obj)).replace(str(oldexe),str(exe)) for x in c['args']]
    args.insert(0,'/I'+str(inc));args.append('/ENTRY:mainCRTStartup')
    p=subprocess.run([str(compiler)]+args,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    fresh(r/(name+'.compiler.stdout.raw'),p.stdout);fresh(r/(name+'.compiler.stderr.raw'),p.stderr)
    row={'name':name,'exit':p.returncode,'args':args,'exe_sha256':hashlib.sha256(exe.read_bytes()).hexdigest() if exe.exists() else None}
    rows.append(row)
    if p.returncode:break
res={'builds':rows,'formal_starts':0};fresh(r/'fixture_builds.json',(json.dumps(res,indent=2)+'\n').encode());print(json.dumps(res))
