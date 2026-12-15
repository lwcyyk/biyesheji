from pathlib import Path
import hashlib,json,os,struct,subprocess

r=Path(__file__).resolve().parent;base=r.parent
old=base/'G2_S_O1_ROOT_TRACE_ENTRY_BINDING_V1';oldroot=old/'root';oldentry=old/'entry'
cfg=json.loads((old/'builds.json').read_bytes())
compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH']


def once(s,a,b):
    assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


def build(name,args,cwd):
    p=subprocess.run([str(compiler)]+args,cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    fresh(cwd/(name+'.compiler.stdout.raw'),p.stdout);fresh(cwd/(name+'.compiler.stderr.raw'),p.stderr)
    exe=cwd/(name+'.exe');row={'name':name,'exit':p.returncode,'args':args}
    if exe.exists():
        b=exe.read_bytes();off=struct.unpack_from('<I',b,0x3c)[0]
        assert b[:2]==b'MZ' and b[off:off+4]==b'PE\0\0'
        row.update(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),image_extent=struct.unpack_from('<I',b,off+24+56)[0])
    fresh(cwd/(name+'.build.json'),(json.dumps(row,indent=2)+'\n').encode())
    if p.returncode:raise RuntimeError(name+' compile failed')
    return row


for name in ('root','entry'):(r/name).mkdir(exist_ok=False)
rd=r/'root';ed=r/'entry';shared=b'#ifndef G2_ROOT_RECEIPT_BUDGET_V1_H\n#define G2_ROOT_RECEIPT_BUDGET_V1_H\n#define G2_ROOT_RECEIPT_CAP 131072U\n#endif\n'
for d in (rd,ed):fresh(d/'g2_root_receipt_budget_v1.h',shared)
for name in ('core_trace_guard_diagnostic.c','root_pending_custody_v2.h','root_inherited_vector_v1.h',
             'g2_parent_source_transfer_candidate_v2.h','g2_formal_provider_root_v3.h'):
    fresh(rd/name,(oldroot/name).read_bytes())
rs=(oldroot/'root_trace_o1_candidate.c').read_text(encoding='utf8')
rs=once(rs,'#define ROOT_RECEIPT_CAP 107520U','#include "g2_root_receipt_budget_v1.h"\n#define ROOT_RECEIPT_CAP G2_ROOT_RECEIPT_CAP')
rp=rd/'root_cap_candidate.c';fresh(rp,rs.encode())
rcfg=cfg['root'];args=[x.replace(str(oldroot/'root_trace_o1_candidate.c'),str(rp))
                         .replace(str(oldroot/'root.obj'),str(rd/'root.obj')).replace(str(oldroot/'root.exe'),str(rd/'root.exe')) for x in rcfg['args']]
rv=build('root',args,rd)

for name in ('g2_native_supervisor_v29.c','g2_formal_provider_root_v3.h','g2_native_entry_consume_v3.h',
             'g2_native_root_birth_v3.h','g2_native_entry_dispatch_v3.h'):
    fresh(ed/name,(oldentry/name).read_bytes())
keeper=Path('D:/毕业设计/auth-lifecycle/native/g2_native_keeper_claimed_receipts_v1.h').read_text(encoding='utf8')
keeper=once(keeper,'#include "g2_deferred_receipt_publication_v1.h"',
            '#include "g2_deferred_receipt_publication_v1.h"\n#include "g2_root_receipt_budget_v1.h"')
marker='/* Successful reports have a protected original-identity and hash claim. */'
helper='''static BOOL g2_keeper_receipt_length_valid(const Identity *id,DWORD cap)
{
    return id && id->links==1 && id->bytes>0 && (uint64_t)id->bytes<=cap;
}

'''
keeper=once(keeper,marker,helper+marker)
keeper=once(keeper,'DWORD cap = index == 0 ? 107520u : REPORT_CAP - 1;',
            'DWORD cap = index == 0 ? G2_ROOT_RECEIPT_CAP : REPORT_CAP - 1;')
keeper=once(keeper,'id->links != 1 || id->bytes <= 0 || (uint64_t)id->bytes > cap ||',
            '!g2_keeper_receipt_length_valid(id,cap) ||')
fresh(ed/'g2_native_keeper_claimed_receipts_v1.h',keeper.encode())
es=(oldentry/'entry_trace_o1_candidate.c').read_text(encoding='utf8')
es=once(es,cfg['root']['sha256'],rv['sha256'])
es=once(es,'#define G2_ROOT_BYTES '+str(cfg['root']['bytes'])+'ULL',
        '#define G2_ROOT_BYTES '+str(rv['bytes'])+'ULL')
ep=ed/'entry_cap_candidate.c';fresh(ep,es.encode());ev=[]
for name in ('diagnostic','release'):
    ecfg=next(x for x in cfg['entry'] if x['name']==name)
    args=[x.replace(str(oldentry/'entry_trace_o1_candidate.c'),str(ep))
            .replace(str(oldentry/(name+'.obj')),str(ed/(name+'.obj')))
            .replace(str(oldentry/(name+'.exe')),str(ed/(name+'.exe'))) for x in ecfg['args']]
    ev.append(build(name,args,ed))
checks={'root_cap_shared':'#define ROOT_RECEIPT_CAP G2_ROOT_RECEIPT_CAP' in rs,
        'keeper_cap_shared':'index == 0 ? G2_ROOT_RECEIPT_CAP' in keeper,
        'shared_bytes_identical':(rd/'g2_root_receipt_budget_v1.h').read_bytes()==(ed/'g2_root_receipt_budget_v1.h').read_bytes(),
        'root_bound_to_s':cfg['supervisor']['sha256'] in rs,
        'entry_bound_to_root':rv['sha256'] in es,
        'formal_gates_closed':all(x in rs for x in ('ROOT_PENDING_INTEGRATION_QUALIFICATION_PENDING','ROOT_PARENT_SOURCE_QUALIFICATION_PENDING')) and
                              all(x in es for x in ('ENTRY_PROVIDER_ISSUER_PENDING','ENTRY_PARENT_ROOT_SUCCESSOR_BINDING_PENDING'))}
for label,path,names in [('Root',rd/'root.compiler.stdout.raw',['g2_root_receipt_budget_v1.h']),
                         ('Entry',ed/'release.compiler.stdout.raw',['g2_native_keeper_claimed_receipts_v1.h','g2_root_receipt_budget_v1.h'])]:
    text=path.read_bytes().decode('utf8',errors='replace').casefold();d=rd if label=='Root' else ed
    for name in names:checks[label+'_include_'+name]=str(d/name).casefold() in text
assert all(checks.values()),checks
res={'state':'BUILT_UNPUBLISHED_SHARED_REPORT_CAP','root':rv,'entry':ev,'supervisor':cfg['supervisor'],
     'checks':checks,'root_receipt_cap_candidate':131072,'whole_evidence_budget':2097152,'formal_starts':0}
fresh(r/'builds.json',(json.dumps(res,indent=2)+'\n').encode());print(json.dumps(res))
