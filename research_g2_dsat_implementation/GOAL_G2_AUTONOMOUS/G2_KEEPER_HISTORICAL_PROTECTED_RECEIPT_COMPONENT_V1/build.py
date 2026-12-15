from pathlib import Path
import hashlib,json,os,subprocess

r=Path(__file__).resolve().parent;base=r.parent
entry=base/'G2_ROOT_KEEPER_RECEIPT_CONTRACT_CANDIDATE_V1'
cfg=json.loads((entry/'builds.json').read_bytes())['entry'][0]
source=r/'probe.c';exe=r/'probe.exe';obj=r/'probe.obj'
args=[x.replace(str(entry/'entry_contract_candidate.c'),str(source)).replace(str(entry/'diagnostic.obj'),str(obj))
        .replace(str(entry/'diagnostic.exe'),str(exe)) for x in cfg['args']]
args.insert(0,'/I'+str(entry));args.append('/ENTRY:mainCRTStartup')
compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


p=subprocess.run([str(compiler)]+args,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
fresh(r/'compiler.stdout.raw',p.stdout);fresh(r/'compiler.stderr.raw',p.stderr)
res={'compile_exit':p.returncode,'args':args,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
     'exe_sha256':hashlib.sha256(exe.read_bytes()).hexdigest() if exe.exists() else None,'formal_starts':0}
fresh(r/'build.json',(json.dumps(res,indent=2)+'\n').encode());print(json.dumps(res));print(p.stderr.decode(errors='replace'))
