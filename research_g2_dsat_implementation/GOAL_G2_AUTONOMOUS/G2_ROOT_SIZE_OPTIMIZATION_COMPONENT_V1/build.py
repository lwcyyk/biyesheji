from pathlib import Path
import hashlib,json,os,struct,subprocess

r=Path(__file__).resolve().parent;base=r.parent
rootdir=base/'G2_ENTRY_ROOT_S_PARENT_BINDING_REBUILD_V1'/'root'
source=rootdir/'root_v31_candidate.c';cfg=json.loads((rootdir/'root.build.json').read_bytes())
compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']


def fresh(path,data):
    with path.open('xb') as f:f.write(data);f.flush();os.fsync(f.fileno())


def compile_one(name,args):
    p=subprocess.run([str(compiler)]+args,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    fresh(r/(name+'.compiler.stdout.raw'),p.stdout);fresh(r/(name+'.compiler.stderr.raw'),p.stderr)
    exe=r/(name+'.exe');row={'name':name,'exit':p.returncode,'args':args}
    if exe.exists():
        data=exe.read_bytes();off=struct.unpack_from('<I',data,0x3c)[0]
        assert data[:2]==b'MZ' and data[off:off+4]==b'PE\0\0'
        row.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),image_extent=struct.unpack_from('<I',data,off+24+56)[0])
    return row


args=[x.replace(str(rootdir/'root.obj'),str(r/'root_o1.obj')).replace(str(rootdir/'root.exe'),str(r/'root_o1.exe')) for x in cfg['args']]
assert args.count('/O2')==1;args[args.index('/O2')]='/O1'
rows=[compile_one('root_o1',args)]
old=(base/'G2_ROOT_CURRENT_REPORT_BOUND_COMPONENT_V1'/'report_bound.c').read_text(encoding='utf8')
assert old.count('#include "root_backing_status_diagnostic.c"')==1
fixture=r/'report_bound_current.c';fresh(fixture,old.replace('#include "root_backing_status_diagnostic.c"','#include "root_v31_candidate.c"',1).encode())
for opt in ('O2','O1'):
    name='report_'+opt.lower();fargs=[x.replace(str(source),str(fixture)).replace(str(rootdir/'root.obj'),str(r/(name+'.obj'))).replace(str(rootdir/'root.exe'),str(r/(name+'.exe'))) for x in cfg['args']]
    fargs.insert(0,'/I'+str(rootdir));fargs[fargs.index('/O2')]='/'+opt;fargs.append('/ENTRY:mainCRTStartup')
    rows.append(compile_one(name,fargs))
    if rows[-1]['exit']!=0:break
result={'builds':rows,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'formal_starts':0}
fresh(r/'builds.json',(json.dumps(result,indent=2)+'\n').encode());print(json.dumps(result))
