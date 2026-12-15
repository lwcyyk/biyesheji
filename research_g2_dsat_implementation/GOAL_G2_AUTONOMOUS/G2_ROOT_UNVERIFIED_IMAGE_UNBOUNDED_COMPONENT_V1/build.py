from pathlib import Path
import hashlib,json,os,subprocess

r=Path(__file__).resolve().parent;base=r.parent
root=base/'G2_ENTRY_ROOT_S_PARENT_BINDING_REBUILD_V1'/'root'
prior=base/'G2_ROOT_UNVERIFIED_IMAGE_WIDTH_COMPONENT_V1'
cfg=json.loads((prior/'result.json').read_bytes())


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


core=(root/'core_root_pending_diagnostic.c').read_text(encoding='utf8')
assert core.count('#define REPORT_CAP 262144')==1
fresh(r/'core_unbounded.c',core.replace('#define REPORT_CAP 262144','#define REPORT_CAP 524288',1).encode())
src=(root/'root_v31_candidate.c').read_text(encoding='utf8')
assert src.count('#include "core_root_pending_diagnostic.c"')==1
fresh(r/'root_unbounded.c',src.replace('#include "core_root_pending_diagnostic.c"','#include "core_unbounded.c"',1).encode())
for name in ('root_pending_custody_v2.h','root_inherited_vector_v1.h','g2_parent_source_transfer_candidate_v2.h','g2_formal_provider_root_v3.h'):
    fresh(r/name,(root/name).read_bytes())
fixture=(prior/'report_long_images.c').read_text(encoding='utf8')
assert fixture.count('#include "root_v31_candidate.c"')==1
source=r/'report_unbounded.c';fresh(source,fixture.replace('#include "root_v31_candidate.c"','#include "root_unbounded.c"',1).encode())
exe=r/'report_unbounded.exe';obj=r/'report_unbounded.obj'
args=[x.replace(str(prior/'report_long_images.c'),str(source))
        .replace(str(prior/'report_long_images.obj'),str(obj))
        .replace(str(prior/'report_long_images.exe'),str(exe)) for x in cfg['args']]
args.insert(0,'/I'+str(r))
compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']
p=subprocess.run([str(compiler)]+args,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
fresh(r/'compiler.stdout.raw',p.stdout);fresh(r/'compiler.stderr.raw',p.stderr)
res={'compile_exit':p.returncode,'args':args,'diagnostic_report_buffer':524288,'original_report_buffer':262144,
     'formal_starts':0,'exe_sha256':hashlib.sha256(exe.read_bytes()).hexdigest() if exe.exists() else None}
if p.returncode==0:
    q=subprocess.run([str(exe)],cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
    fresh(r/'stdout.raw',q.stdout);fresh(r/'stderr.raw',q.stderr)
    res.update({'exit':q.returncode,'rows':[json.loads(x) for x in q.stdout.splitlines()]})
fresh(r/'result.json',(json.dumps(res,indent=2)+'\n').encode());print(json.dumps(res));print(p.stderr.decode(errors='replace'))
