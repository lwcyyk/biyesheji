from pathlib import Path
import hashlib,json,os,struct,subprocess

r=Path(__file__).resolve().parent;base=r.parent
triplet=base/'G2_ENTRY_ROOT_S_PARENT_BINDING_REBUILD_V1'
old=triplet/'entry';root=base/'G2_ROOT_SIZE_OPTIMIZATION_COMPONENT_V1'
roots=json.loads((root/'builds.json').read_bytes());rv=next(x for x in roots['builds'] if x['name']=='root_o1')
assert rv['exit']==0 and hashlib.sha256((root/'root_o1.exe').read_bytes()).hexdigest()==rv['sha256']


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


for name in ('g2_native_supervisor_v29.c','g2_formal_provider_root_v3.h','g2_native_entry_consume_v3.h',
             'g2_native_root_birth_v3.h','g2_native_entry_dispatch_v3.h'):
    fresh(r/name,(old/name).read_bytes())
src=(old/'entry_v25_candidate.c').read_text(encoding='utf8')
for before,after in [('45c58fe97f4381b1fba1e29da02a0c7311b6ba8df0c4ab66028ea33a3b845aaa',rv['sha256']),
                     ('#define G2_ROOT_BYTES 265216ULL','#define G2_ROOT_BYTES '+str(rv['bytes'])+'ULL')]:
    assert src.count(before)==1,(before,src.count(before));src=src.replace(before,after,1)
source=r/'entry_o1_root_candidate.c';fresh(source,src.encode())
compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH'];rows=[]
for name in ('diagnostic','release'):
    cfg=json.loads((old/(name+'.build.json')).read_bytes());exe=r/(name+'.exe');obj=r/(name+'.obj')
    args=[x.replace(str(old/'entry_v25_candidate.c'),str(source)).replace(str(old/(name+'.obj')),str(obj))
            .replace(str(old/(name+'.exe')),str(exe)) for x in cfg['args']]
    p=subprocess.run([str(compiler)]+args,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    fresh(r/(name+'.compiler.stdout.raw'),p.stdout);fresh(r/(name+'.compiler.stderr.raw'),p.stderr)
    row={'name':name,'exit':p.returncode,'args':args}
    if exe.exists():
        data=exe.read_bytes();off=struct.unpack_from('<I',data,0x3c)[0]
        assert data[:2]==b'MZ' and data[off:off+4]==b'PE\0\0'
        row.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),image_extent=struct.unpack_from('<I',data,off+24+56)[0])
    rows.append(row)
    if p.returncode:break
checks={'root31_path':'g2_native_outer_entry_v31.exe' in src,'entry4_path':'g2_native_entry_authority_v4.exe' in src,
        'root_sha':rv['sha256'] in src,'root_bytes':('#define G2_ROOT_BYTES '+str(rv['bytes'])+'ULL') in src,
        'issuer_gate':'ENTRY_PROVIDER_ISSUER_PENDING' in src,'successor_gate':'ENTRY_PARENT_ROOT_SUCCESSOR_BINDING_PENDING' in src}
assert all(checks.values())
result={'state':'BUILT_UNPUBLISHED_GATES_CLOSED','builds':rows,'root':rv,'checks':checks,'formal_starts':0}
fresh(r/'builds.json',(json.dumps(result,indent=2)+'\n').encode());print(json.dumps(result))
