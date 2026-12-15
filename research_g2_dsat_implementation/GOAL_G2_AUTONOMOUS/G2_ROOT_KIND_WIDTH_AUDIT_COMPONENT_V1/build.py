from pathlib import Path
import hashlib,json,os,re,subprocess

r=Path(__file__).resolve().parent;base=r.parent
root=base/'G2_ENTRY_ROOT_S_PARENT_BINDING_REBUILD_V1'/'root'
native=Path('D:/毕业设计/auth-lifecycle/native')
provider=base/'G2_ELEVEN_PROVIDER_CANDIDATES_BUILD_V1'
opt=base/'G2_ROOT_SIZE_OPTIMIZATION_COMPONENT_V1'
logs=(root/'root.compiler.stdout.raw').read_bytes().decode('utf8',errors='replace')
paths=[]
for path in re.findall(r'D:\\[^\r\n]+?\.(?:c|h)(?=\r?$)',logs,re.I|re.M):
    p=Path(path)
    if p not in paths:paths.append(p)
paths.insert(0,root/'root_v31_candidate.c')
assert len(paths)==17 and all(p.is_file() for p in paths)


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


def arg2(s,pos):
    depth=1;quote=None;escaped=False;commas=[]
    for j in range(pos+1,len(s)):
        c=s[j]
        if quote:
            if escaped:escaped=False
            elif c=='\\':escaped=True
            elif c==quote:quote=None
            continue
        if c in "\"'":quote=c;continue
        if c=='(':depth+=1
        elif c==')':
            depth-=1
            if depth==0:return s[commas[0]+1:j].strip() if len(commas)==1 else None
        elif c==',' and depth==1:commas.append(j)
    return None


calls=[];sources=[]
for p in paths:
    b=p.read_bytes();s=b.decode('utf8');sources.append({'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
    for m in re.finditer(r'\bhold\s*\(',s):
        value=arg2(s,s.index('(',m.start()))
        if value is not None:calls.append({'file':str(p),'line':s.count('\n',0,m.start())+1,'kind':' '.join(value.split())})
literals=[x for x in calls if re.fullmatch(r'"[A-Za-z0-9_ -]*"',x['kind'])]
dynamic=[x for x in calls if x not in literals]
assert len(calls)==54 and len(literals)==52 and len(dynamic)==2
assert sorted(x['kind'] for x in dynamic)==['const char *kind','kind']
assert max(len(x['kind'])-2 for x in literals)==33
root_source=(root/'root_v31_candidate.c').read_text(encoding='utf8')
assert root_source.count('root_query_grant(')==3
assert '"ROOT_query_wait_grant"' in root_source and '"Y_query_wait_grant"' in root_source
audit={'state':'PASS_SOURCE_SYNTAX_AUDIT','source_files':sources,'calls':calls,
       'literal_calls':len(literals),'dynamic_calls':dynamic,'maximum_literal_ascii_bytes':33,
       'dynamic_argument':'root_query_grant has two fixed ASCII callers; the other occurrence is hold definition',
       'scope':'current compiler include closure; no runtime memory corruption or formal path completeness proof',
       'formal_starts':0}
fresh(r/'source_audit.json',(json.dumps(audit,indent=2)+'\n').encode())

old=(opt/'report_bound_current.c').read_text(encoding='utf8')
before='A'*64;after='A'*33
assert old.count(before)==2
source=r/'report_bound_kind33.c';fresh(source,old.replace(before,after).encode())
cfg=next(x for x in json.loads((opt/'builds.json').read_bytes())['builds'] if x['name']=='report_o1')
exe=r/'report_kind33.exe';obj=r/'report_kind33.obj'
args=[x.replace(str(opt/'report_bound_current.c'),str(source)).replace(str(opt/'report_o1.obj'),str(obj))
        .replace(str(opt/'report_o1.exe'),str(exe)) for x in cfg['args']]
compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']
p=subprocess.run([str(compiler)]+args,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
fresh(r/'compiler.stdout.raw',p.stdout);fresh(r/'compiler.stderr.raw',p.stderr)
result={'compile_exit':p.returncode,'args':args,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
        'exe_sha256':hashlib.sha256(exe.read_bytes()).hexdigest() if exe.exists() else None,'formal_starts':0}
if p.returncode==0:
    q=subprocess.run([str(exe)],cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
    fresh(r/'stdout.raw',q.stdout);fresh(r/'stderr.raw',q.stderr)
    result.update({'exit':q.returncode,'rows':[json.loads(x) for x in q.stdout.splitlines()]})
fresh(r/'result.json',(json.dumps(result,indent=2)+'\n').encode());print(json.dumps(result));print(p.stderr.decode(errors='replace'))
