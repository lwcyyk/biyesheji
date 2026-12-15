from pathlib import Path
import hashlib,json,os,subprocess
r=Path(__file__).resolve().parent;root=r.parent;old=root/'G2_ELEVEN_PROVIDER_CANDIDATES_BUILD_V1';eold=root/'G2_ENTRY_SEAL_FLOOR_BUILD_V1';
for name in ['supervisor','root','entry']:(r/name).mkdir(exist_ok=False)
cl=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe');env=os.environ.copy();env['PATH']=str(cl.parent)+os.pathsep+env['PATH']
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def fresh(p,b):
 with p.open('xb') as f:assert f.write(b)==len(b);f.flush();os.fsync(f.fileno())
def compile_one(label,args,exe):
 p=subprocess.run([str(cl)]+args,cwd=exe.parent,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE);fresh(exe.parent/(label+'.compiler.stdout.raw'),p.stdout);fresh(exe.parent/(label+'.compiler.stderr.raw'),p.stderr);v={'label':label,'exit':p.returncode,'args':args,'exe':str(exe),'bytes':exe.stat().st_size if exe.exists() else None,'sha256':digest(exe) if exe.exists() else None};fresh(exe.parent/(label+'.build.json'),(json.dumps(v,indent=2)+'\n').encode());assert p.returncode==0,label;return v
# Dependency direction: S contains the Root path; Root contains S's final hash; Entry contains Root's final hash.
s=(old/'g2_native_supervisor_v33_candidate.c').read_text(encoding='utf8');assert s.count('g2_native_outer_entry_v26.exe')==1;s=s.replace('g2_native_outer_entry_v26.exe','g2_native_outer_entry_v30.exe',1);sp=r/'supervisor'/'supervisor_v34_candidate.c';fresh(sp,s.encode())
sc=json.loads((old/'build_phase1.json').read_bytes())[0];se=r/'supervisor'/'supervisor_v34.exe';args=[x.replace(str(old/'supervisor_v33.obj'),str(r/'supervisor'/'supervisor_v34.obj')).replace(str(old/'supervisor_v33.exe'),str(se)).replace(str(old/'g2_native_supervisor_v33_candidate.c'),str(sp)) for x in sc['arguments']];sv=compile_one('supervisor',args,se)
rs=(old/'g2_native_outer_entry_v29_candidate.c').read_text(encoding='utf8')
for a,b in [('g2_native_entry_authority_v2.exe','g2_native_entry_authority_v3.exe'),('g2_native_supervisor_v33.exe','g2_native_supervisor_v34.exe'),('bd490bd7d5c3c66e5bd4aa8ef9cf5e2596be67a21014964834d68c9de937c02d',sv['sha256']),('bytes!=302080','bytes!='+str(sv['bytes']))]:
 assert rs.count(a)==1,(a,rs.count(a));rs=rs.replace(a,b,1)
rp=r/'root'/'root_v30_candidate.c';fresh(rp,rs.encode());rc=json.loads((old/'build_root.json').read_bytes());re=r/'root'/'root_v30.exe';args=[x.replace(str(old/'root_v29.obj'),str(r/'root'/'root_v30.obj')).replace(str(old/'root_v29.exe'),str(re)).replace(str(old/'g2_native_outer_entry_v29_candidate.c'),str(rp)) for x in rc['arguments']];rv=compile_one('root',args,re)
es=(eold/'entry_seal_floor_v23.c').read_text(encoding='utf8')
for a,b in [('g2_native_outer_entry_v29.exe','g2_native_outer_entry_v30.exe'),('92c996bbdaf1a7bd82a1b7dee001f6ab3e1cc4a755e3ad59d27a87645930167f',rv['sha256']),('#define G2_ROOT_BYTES 255488ULL','#define G2_ROOT_BYTES '+str(rv['bytes'])+'ULL')]:
 assert es.count(a)==1,(a,es.count(a));es=es.replace(a,b,1)
ep=r/'entry'/'entry_v24_candidate.c';fresh(ep,es.encode())
for name in ['g2_native_supervisor_v29.c','g2_formal_provider_root_v3.h']:fresh(r/'entry'/name,(eold/name).read_bytes())
ecs=json.loads((eold/'entry_build_v23.json').read_bytes());ev=[]
for ec in ecs:
 oldlabel=ec['label'];label='diagnostic' if 'diagnostic' in oldlabel else 'release';ee=r/'entry'/(label+'.exe');args=[x.replace(str(eold/(oldlabel+'.obj')),str(r/'entry'/(label+'.obj'))).replace(str(eold/(oldlabel+'.exe')),str(ee)).replace(str(eold/'entry_seal_floor_v23.c'),str(ep)) for x in ec['args']];ev.append(compile_one(label,args,ee))
result={'schema':'g2-isolated-chain-path-rebuild/1','state':'BUILT_UNPUBLISHED','supervisor':sv,'root':rv,'entry':ev,'paths':{'entry':'D:\\G2-CC02-FormalHostCode-V1\\g2_native_entry_authority_v3.exe','root':'D:\\G2-CC02-FormalHostCode-V1\\g2_native_outer_entry_v30.exe','supervisor':'D:\\G2-CC02-FormalHostCode-V1\\g2_native_supervisor_v34.exe'},'formal_Native_starts':0,'issuer_qualified':False}
fresh(r/'builds.json',(json.dumps(result,indent=2,ensure_ascii=False)+'\n').encode('utf8'));print(json.dumps({'state':result['state'],'supervisor':{'bytes':sv['bytes'],'sha256':sv['sha256']},'root':{'bytes':rv['bytes'],'sha256':rv['sha256']},'entry_release':{'bytes':ev[1]['bytes'],'sha256':ev[1]['sha256']}}))
