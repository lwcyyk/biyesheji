from pathlib import Path
import hashlib,json,os,struct,subprocess

r=Path(__file__).resolve().parent;base=r.parent
old=base/'G2_ENTRY_ROOT_S_PARENT_BINDING_REBUILD_V1'/'supervisor'
source=old/'supervisor_v35_candidate.c';cfg=json.loads((old/'supervisor.build.json').read_bytes())
compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


def build(name,args):
    p=subprocess.run([str(compiler)]+args,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    fresh(r/(name+'.compiler.stdout.raw'),p.stdout);fresh(r/(name+'.compiler.stderr.raw'),p.stderr)
    exe=r/(name+'.exe');row={'name':name,'exit':p.returncode,'args':args}
    if exe.exists():
        b=exe.read_bytes();off=struct.unpack_from('<I',b,0x3c)[0]
        assert b[:2]==b'MZ' and b[off:off+4]==b'PE\0\0'
        row.update(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),image_extent=struct.unpack_from('<I',b,off+24+56)[0])
    return row


rows=[]
for name,opt,fixture in [('supervisor_o1','/O1',False),('report_o2','/O2',True),('report_o1','/O1',True)]:
    args=[x.replace(str(old/'supervisor.obj'),str(r/(name+'.obj'))).replace(str(old/'supervisor.exe'),str(r/(name+'.exe'))) for x in cfg['args']]
    assert args.count('/O2')==1;args[args.index('/O2')]=opt
    if fixture:
        args=[x.replace(str(source),str(r/'report_fixture.c')) for x in args]
        args.insert(0,'/I'+str(old));args.append('/ENTRY:mainCRTStartup')
    rows.append(build(name,args))
    if rows[-1]['exit']!=0:break
res={'builds':rows,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'formal_starts':0}
fresh(r/'builds.json',(json.dumps(res,indent=2)+'\n').encode());print(json.dumps(res))
