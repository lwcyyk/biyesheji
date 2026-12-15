from pathlib import Path
import hashlib,json,os,struct,subprocess

r=Path(__file__).resolve().parent;base=r.parent
v174=base/'G2_ENTRY_ROOT_S_BINDING_REBUILD_V1'
root_old=base/'G2_ROOT_BACKING_STATUS_REPORT_COMPONENT_V1'
entry_old=base/'G2_ENTRY_PARENT_SOURCE_WIRING_CANDIDATE_V1'
compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


def once(s,a,b):
    assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)


def build(label,source,oldcfg,oldsource,oldobj,oldexe,d):
    exe=d/(label+'.exe');obj=d/(label+'.obj')
    args=[x.replace(str(oldsource),str(source)).replace(str(oldobj),str(obj)).replace(str(oldexe),str(exe)) for x in oldcfg['args']]
    args.insert(args.index('/link'),'/showIncludes')
    p=subprocess.run([str(compiler)]+args,cwd=d,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    fresh(d/(label+'.compiler.stdout.raw'),p.stdout);fresh(d/(label+'.compiler.stderr.raw'),p.stderr)
    row={'label':label,'exit':p.returncode,'args':args}
    if exe.exists():
        data=exe.read_bytes();off=struct.unpack_from('<I',data,0x3c)[0]
        assert data[:2]==b'MZ' and data[off:off+4]==b'PE\0\0'
        row.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),image_extent=struct.unpack_from('<I',data,off+24+56)[0])
    fresh(d/(label+'.build.json'),(json.dumps(row,indent=2)+'\n').encode())
    if p.returncode:raise RuntimeError(label+' compile failed')
    return row


for name in ('supervisor','root','entry'):(r/name).mkdir(exist_ok=False)
sd=r/'supervisor';oldsd=v174/'supervisor';old_s=oldsd/'supervisor_v34_candidate.c'
s=old_s.read_text(encoding='utf8');s=once(s,'g2_native_outer_entry_v30.exe','g2_native_outer_entry_v31.exe')
sp=sd/'supervisor_v35_candidate.c';fresh(sp,s.encode())
sv=build('supervisor',sp,json.loads((oldsd/'supervisor.build.json').read_bytes()),old_s,oldsd/'supervisor_v34.obj',oldsd/'supervisor_v34.exe',sd)

rd=r/'root'
for name,source in {
 'core_root_pending_diagnostic.c':base/'G2_ROOT_PENDING_INTEGRATION_DIAGNOSTIC_V1'/'core_root_pending_diagnostic.c',
 'root_pending_custody_v2.h':base/'G2_ROOT_PENDING_CLOCK_GUARD_COMPONENT_V1'/'root_pending_custody_v2.h',
 'root_inherited_vector_v1.h':base/'G2_ROOT_INHERITED_VECTOR_COMPONENT_V1'/'root_inherited_vector_v1.h',
 'g2_parent_source_transfer_candidate_v2.h':base/'G2_PARENT_SOURCE_TRANSFER_HELPER_BUILD_V2'/'g2_parent_source_transfer_candidate_v2.h',
 'g2_formal_provider_root_v3.h':root_old/'g2_formal_provider_root_v3.h'
}.items():fresh(rd/name,source.read_bytes())
rs=(root_old/'root_backing_status_diagnostic.c').read_text(encoding='utf8')
rs=once(rs,'#include <io.h>\n#include <fcntl.h>\n','')
a=rs.index('static int root_pending_fixture(');b=rs.index('int wmain(',a);rs=rs[:a]+rs[b:]
for branch in ('combined','raw-pending','provider-pending','config','pending'):
    line=next(x for x in rs.splitlines(True) if 'L"--'+branch+'-component"' in x)
    rs=once(rs,line,'')
rs=once(rs,'g2_native_entry_authority_v3.exe','g2_native_entry_authority_v4.exe')
rs=once(rs,'g2_native_supervisor_v34.exe','g2_native_supervisor_v35.exe')
rs=once(rs,'c7cf8fb74e35e7c8445da16b5a1f90a2ac7d47a564e9477a4baeb8432892b0c0',sv['sha256'])
rs=once(rs,'bytes!=302080','bytes!='+str(sv['bytes']))
rp=rd/'root_v31_candidate.c';fresh(rp,rs.encode())
root_cfg=json.loads((v174/'root'/'root.build.json').read_bytes())
rv=build('root',rp,root_cfg,v174/'root'/'root_v30_candidate.c',v174/'root'/'root_v30.obj',v174/'root'/'root_v30.exe',rd)

ed=r/'entry'
for name in ('g2_native_supervisor_v29.c','g2_formal_provider_root_v3.h','g2_native_entry_consume_v3.h',
             'g2_native_root_birth_v3.h','g2_native_entry_dispatch_v3.h'):
    fresh(ed/name,(entry_old/name).read_bytes())
es=(entry_old/'entry_parent_source_candidate.c').read_text(encoding='utf8')
for before,after in [('g2_native_entry_authority_v3.exe','g2_native_entry_authority_v4.exe'),
                     ('g2_native_outer_entry_v30.exe','g2_native_outer_entry_v31.exe'),
                     ('6a8c2130f4fb26ff4acf9483e61b057b11111e48d66bbedf0c811bd8b9c66261',rv['sha256']),
                     ('#define G2_ROOT_BYTES 255488ULL','#define G2_ROOT_BYTES '+str(rv['bytes'])+'ULL')]:es=once(es,before,after)
ep=ed/'entry_v25_candidate.c';fresh(ep,es.encode());ev=[]
for name in ('diagnostic','release'):
    cfg=json.loads((v174/'entry'/(name+'.build.json')).read_bytes())
    ev.append(build(name,ep,cfg,v174/'entry'/'entry_v24_candidate.c',v174/'entry'/(name+'.obj'),v174/'entry'/(name+'.exe'),ed))

checks={
 'S_checks_Root31': 'g2_native_outer_entry_v31.exe' in s,
 'Root_checks_Entry4': 'g2_native_entry_authority_v4.exe' in rs,
 'Root_checks_S35': 'g2_native_supervisor_v35.exe' in rs and sv['sha256'] in rs,
 'Entry_checks_Root31': 'g2_native_outer_entry_v31.exe' in es and rv['sha256'] in es,
 'Entry_issuer_gate_closed': 'ENTRY_PROVIDER_ISSUER_PENDING' in es,
 'Entry_successor_gate_closed': 'ENTRY_PARENT_ROOT_SUCCESSOR_BINDING_PENDING' in es,
 'Root_pending_gate_closed': 'ROOT_PENDING_INTEGRATION_QUALIFICATION_PENDING' in rs,
 'Root_issuer_gate_closed': 'ROOT_PARENT_SOURCE_QUALIFICATION_PENDING' in rs,
 'S_issuer_gate_closed': 'FORMAL_PROVIDER_ISSUER_AND_BUDGET_PENDING' in s,
 'Root_parent_arg_count': '(argc==54&&!wcscmp(argv[1],L"--observe"))' in rs,
 'Root_report_budget_unchanged': '#define ROOT_RECEIPT_CAP 107520U' in rs}
for name in ('root_pending_fixture','root_config_fixture','root_provider_pending_fixture','root_raw_pending_fixture','root_combined_fixture'):
    checks['no_'+name]=name not in rs
for label,path,required in [
 ('Root',rd/'root.compiler.stdout.raw',['core_root_pending_diagnostic.c','root_pending_custody_v2.h','root_inherited_vector_v1.h','g2_parent_source_transfer_candidate_v2.h','g2_formal_provider_root_v3.h']),
 ('Entry',ed/'release.compiler.stdout.raw',['g2_native_supervisor_v29.c','g2_native_entry_dispatch_v3.h','g2_native_entry_consume_v3.h','g2_native_root_birth_v3.h','g2_formal_provider_root_v3.h'])]:
    text=path.read_bytes().decode('utf8',errors='replace').casefold()
    for name in required:checks[label+'_include_'+name]=str((rd if label=='Root' else ed)/name).casefold() in text
assert all(checks.values()),[x for x,y in checks.items() if not y]
result={'state':'BUILT_UNPUBLISHED_FORMAL_GATES_CLOSED','supervisor':sv,'root':rv,'entry':ev,'checks':checks,
        'proposed_paths':{'entry':'D:\\G2-CC02-FormalHostCode-V1\\g2_native_entry_authority_v4.exe',
                          'root':'D:\\G2-CC02-FormalHostCode-V1\\g2_native_outer_entry_v31.exe',
                          'supervisor':'D:\\G2-CC02-FormalHostCode-V1\\g2_native_supervisor_v35.exe'},
        'formal_Native_starts':0,'issuer_qualified':False}
fresh(r/'builds.json',(json.dumps(result,indent=2)+'\n').encode());print(json.dumps(result))
