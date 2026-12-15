from pathlib import Path
import difflib,hashlib,json,os,struct,subprocess

r=Path(__file__).resolve().parent;base=r.parent
entry=base/'G2_ENTRY_ROOT_S_BINDING_REBUILD_V1'/'entry'
provider=base/'G2_ELEVEN_PROVIDER_CANDIDATES_BUILD_V1'
fixture=base/'G2_ENTRY_PARENT_SOURCE_BIRTH_COMPONENT_V1'


def once(s,a,b):
    assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


for p in [entry/'g2_native_supervisor_v29.c',entry/'g2_formal_provider_root_v3.h',
          provider/'g2_native_entry_consume_v3.h',fixture/'g2_native_root_birth_v3.h']:
    fresh(r/p.name,p.read_bytes())

dispatch=(provider/'g2_native_entry_dispatch_v3.h').read_text(encoding='utf8')
dispatch=once(dispatch,'const Pin *issuer, const Pin *plan, const G2RootSourceGrant *source, G2FormalProviders *providers, double work_deadline)',
              'const Pin *issuer, const Pin *plan, const G2RootSourceGrant *source, const G2RootSourceGrant *parent_source, G2FormalProviders *providers, double work_deadline)')
dispatch=once(dispatch,'!source->metadata || !source->mapping || !valid_digest(s_sha) ||',
              '!source->metadata || !source->mapping || !parent_source || !parent_source->metadata || !parent_source->mapping || !valid_digest(s_sha) ||')
dispatch=once(dispatch,'g2_prepare_root_birth(&dispatch->birth, &dispatch->keeper, source, providers, dispatch->input_reader,',
              'g2_prepare_root_birth(&dispatch->birth, &dispatch->keeper, source, parent_source, providers, dispatch->input_reader,')
fresh(r/'g2_native_entry_dispatch_v3.h',dispatch.encode())

original=(entry/'entry_v24_candidate.c').read_text(encoding='utf8')
src=once(original,'static G2RootSourceGrant prepared_root_source;',
         'static G2RootSourceGrant prepared_root_source,prepared_parent_source;\nstatic BOOL entry_root_parent_binding_qualified;')
src=once(src,'sizeof(dispatch_state) + sizeof(entry_issuer) + sizeof(entry_plan) + sizeof(entry_issuer_actual_verified)',
         'sizeof(dispatch_state) + sizeof(prepared_parent_source) + sizeof(entry_root_parent_binding_qualified) + sizeof(entry_issuer) + sizeof(entry_plan) + sizeof(entry_issuer_actual_verified)')
src=once(src,'    return g2_dispatch_protected_entry(&dispatch_state, admission.root_dir, admission.root_dir_id,',
         '    if (!entry_root_parent_binding_qualified) return fail("ENTRY_PARENT_ROOT_SUCCESSOR_BINDING_PENDING",0);\n'
         '    return g2_dispatch_protected_entry(&dispatch_state, admission.root_dir, admission.root_dir_id,')
src=once(src,'&entry_issuer, &entry_plan, &prepared_root_source, &g2_root_providers, C.epoch + G2_ENTRY_WORK_SECONDS);',
         '&entry_issuer, &entry_plan, &prepared_root_source, &prepared_parent_source, &g2_root_providers, C.epoch + G2_ENTRY_WORK_SECONDS);')
src=once(src,'        if (!entry_issuer_actual_verified) { ok = fail("ENTRY_PROVIDER_ISSUER_PENDING", 0); goto finish; }\n        ok = entry_run_formal_transition();',
         '        if (!entry_issuer_actual_verified) { ok = fail("ENTRY_PROVIDER_ISSUER_PENDING", 0); goto finish; }\n'
         '        if (!g2_issue_root_source_grant(&entry_issuer,&prepared_parent_source)) { ok=FALSE; goto finish; }\n'
         '        ok = entry_run_formal_transition();')
source=r/'entry_parent_source_candidate.c';fresh(source,src.encode())
fresh(r/'entry.diff',''.join(difflib.unified_diff(original.splitlines(True),src.splitlines(True),fromfile='entry_v24',tofile='candidate')).encode())

compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']
results=[]
for name in ('diagnostic','release'):
    cfg=json.loads((entry/(name+'.build.json')).read_bytes());exe=r/(name+'.exe');obj=r/(name+'.obj')
    args=[x.replace(str(entry/'entry_v24_candidate.c'),str(source))
            .replace(str(entry/(name+'.obj')),str(obj)).replace(str(entry/(name+'.exe')),str(exe)) for x in cfg['args']]
    p=subprocess.run([str(compiler)]+args,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    fresh(r/(name+'.compiler.stdout.raw'),p.stdout);fresh(r/(name+'.compiler.stderr.raw'),p.stderr)
    row={'name':name,'exit':p.returncode,'args':args}
    if exe.exists():
        data=exe.read_bytes();off=struct.unpack_from('<I',data,0x3c)[0]
        assert data[:2]==b'MZ' and data[off:off+4]==b'PE\0\0'
        row.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),image_extent=struct.unpack_from('<I',data,off+24+56)[0])
    results.append(row)
    if p.returncode:break
res={'builds':results,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
     'birth_header_sha256':hashlib.sha256((r/'g2_native_root_birth_v3.h').read_bytes()).hexdigest(),'formal_starts':0}
fresh(r/'builds.json',(json.dumps(res,indent=2)+'\n').encode());print(json.dumps(res))
