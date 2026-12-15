from pathlib import Path
import hashlib,json,os,struct,subprocess

r=Path(__file__).resolve().parent;base=r.parent
sdir=base/'G2_S_SIZE_OPTIMIZATION_COMPONENT_V1';scfg=json.loads((sdir/'builds.json').read_bytes())
sv=next(x for x in scfg['builds'] if x['name']=='supervisor_o1')
assert sv['exit']==0 and hashlib.sha256((sdir/'supervisor_o1.exe').read_bytes()).hexdigest()==sv['sha256']
oldroot=base/'G2_ROOT_TRACE_RESERVE_COMPONENT_V2';oldentry=base/'G2_ENTRY_ROOT_S_O1_BINDING_CANDIDATE_V1'
rootcfg=next(x for x in json.loads((base/'G2_ROOT_SIZE_OPTIMIZATION_COMPONENT_V1'/'builds.json').read_bytes())['builds'] if x['name']=='root_o1')
compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


def once(s,a,b):
    assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)


def compile_one(label,source,args,d):
    p=subprocess.run([str(compiler)]+args,cwd=d,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    fresh(d/(label+'.compiler.stdout.raw'),p.stdout);fresh(d/(label+'.compiler.stderr.raw'),p.stderr)
    exe=d/(label+'.exe');row={'name':label,'exit':p.returncode,'args':args}
    if exe.exists():
        data=exe.read_bytes();off=struct.unpack_from('<I',data,0x3c)[0]
        assert data[:2]==b'MZ' and data[off:off+4]==b'PE\0\0'
        row.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),image_extent=struct.unpack_from('<I',data,off+24+56)[0])
    fresh(d/(label+'.build.json'),(json.dumps(row,indent=2)+'\n').encode())
    if p.returncode:raise RuntimeError(label+' compile failed')
    return row


for name in ('root','entry'):(r/name).mkdir(exist_ok=False)
rd=r/'root'
for name in ('core_trace_guard_diagnostic.c','root_pending_custody_v2.h','root_inherited_vector_v1.h',
             'g2_parent_source_transfer_candidate_v2.h','g2_formal_provider_root_v3.h'):
    fresh(rd/name,(oldroot/name).read_bytes())
rs=(oldroot/'root_trace_guard_diagnostic.c').read_text(encoding='utf8')
rs=once(rs,'500424399c6e8470a47aaefa5e47872a1aa58f85a20e2af3868e1b0c3597f3e0',sv['sha256'])
rs=once(rs,'bytes!=302080','bytes!='+str(sv['bytes']))
rp=rd/'root_trace_o1_candidate.c';fresh(rp,rs.encode())
oldsrc=base/'G2_ENTRY_ROOT_S_PARENT_BINDING_REBUILD_V1'/'root'/'root_v31_candidate.c'
oldobj=base/'G2_ROOT_SIZE_OPTIMIZATION_COMPONENT_V1'/'root_o1.obj'
oldexe=base/'G2_ROOT_SIZE_OPTIMIZATION_COMPONENT_V1'/'root_o1.exe'
args=[x.replace(str(oldsrc),str(rp)).replace(str(oldobj),str(rd/'root.obj')).replace(str(oldexe),str(rd/'root.exe')) for x in rootcfg['args']]
rv=compile_one('root',rp,args,rd)

ed=r/'entry'
for name in ('g2_native_supervisor_v29.c','g2_formal_provider_root_v3.h','g2_native_entry_consume_v3.h',
             'g2_native_root_birth_v3.h','g2_native_entry_dispatch_v3.h'):
    fresh(ed/name,(oldentry/name).read_bytes())
es=(oldentry/'entry_o1_root_candidate.c').read_text(encoding='utf8')
es=once(es,'5112ba14ec51793aeb1ab03f807db1ecb0c7f2b4cb02266e11a72873c91308d8',rv['sha256'])
es=once(es,'#define G2_ROOT_BYTES 239104ULL','#define G2_ROOT_BYTES '+str(rv['bytes'])+'ULL')
ep=ed/'entry_trace_o1_candidate.c';fresh(ep,es.encode())
ecfg=json.loads((oldentry/'builds.json').read_bytes());ev=[]
for name in ('diagnostic','release'):
    prior=next(x for x in ecfg['builds'] if x['name']==name)
    args=[x.replace(str(oldentry/'entry_o1_root_candidate.c'),str(ep))
            .replace(str(oldentry/(name+'.obj')),str(ed/(name+'.obj')))
            .replace(str(oldentry/(name+'.exe')),str(ed/(name+'.exe'))) for x in prior['args']]
    ev.append(compile_one(name,ep,args,ed))
checks={'S_checks_Root31':'g2_native_outer_entry_v31.exe' in (base/'G2_ENTRY_ROOT_S_PARENT_BINDING_REBUILD_V1'/'supervisor'/'supervisor_v35_candidate.c').read_text(encoding='utf8'),
        'Root_checks_S35':'g2_native_supervisor_v35.exe' in rs and sv['sha256'] in rs,
        'Root_checks_Entry4':'g2_native_entry_authority_v4.exe' in rs,
        'Entry_checks_Root31':'g2_native_outer_entry_v31.exe' in es and rv['sha256'] in es,
        'Root_trace_caps':'G2_ROOT_PRE_REPORT_TRACE_CAP' in (rd/'core_trace_guard_diagnostic.c').read_text(encoding='utf8'),
        'Root_report_cap_unchanged':'#define ROOT_RECEIPT_CAP 107520U' in rs,
        'issuer_gates_closed':all(x in rs for x in ('ROOT_PENDING_INTEGRATION_QUALIFICATION_PENDING','ROOT_PARENT_SOURCE_QUALIFICATION_PENDING')) and
                              all(x in es for x in ('ENTRY_PROVIDER_ISSUER_PENDING','ENTRY_PARENT_ROOT_SUCCESSOR_BINDING_PENDING'))}
assert all(checks.values()),checks
res={'state':'BUILT_UNPUBLISHED_GATES_CLOSED','supervisor':sv,'root':rv,'entry':ev,'checks':checks,'formal_starts':0}
fresh(r/'builds.json',(json.dumps(res,indent=2)+'\n').encode());print(json.dumps(res))
