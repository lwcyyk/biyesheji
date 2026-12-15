from pathlib import Path
import hashlib,json,os,struct,subprocess

r=Path(__file__).resolve().parent;base=r.parent
prior=base/'G2_ROOT_KEEPER_RECEIPT_CAP_CANDIDATE_V1';old=prior/'entry'
cfg=json.loads((prior/'builds.json').read_bytes())


def fresh(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())


def once(s,a,b):
    assert s.count(a)==1,(a,s.count(a));return s.replace(a,b,1)


for name in ('g2_native_supervisor_v29.c','g2_formal_provider_root_v3.h','g2_native_entry_consume_v3.h',
             'g2_native_root_birth_v3.h','g2_native_entry_dispatch_v3.h','g2_root_receipt_budget_v1.h'):
    fresh(r/name,(old/name).read_bytes())
fresh(r/'g2_root_trace_receipt_contract_v1.h',
      (base/'G2_ROOT_TRACE_RECEIPT_CONTRACT_COMPONENT_V2'/'g2_root_trace_receipt_contract_v1.h').read_bytes())
header=(old/'g2_native_keeper_claimed_receipts_v1.h').read_text(encoding='utf8')
header=once(header,'#include "g2_root_receipt_budget_v1.h"',
            '#include "g2_root_receipt_budget_v1.h"\n#include "g2_root_trace_receipt_contract_v1.h"')
header=once(header,'''            !g2_verify_protected_readback_claim(evidence->path[index], id, keeper->attempt,
                                                evidence->sha[index]) ||
            !g2_keeper_parse_role_receipt''',
            '''            !g2_verify_protected_readback_claim(evidence->path[index], id, keeper->attempt,
                                                evidence->sha[index]) ||
            (index==0 && !g2_validate_root_trace_receipt(C.report,(size_t)id->bytes)) ||
            !g2_keeper_parse_role_receipt''')
fresh(r/'g2_native_keeper_claimed_receipts_v1.h',header.encode())
source=r/'entry_contract_candidate.c';fresh(source,(old/'entry_cap_candidate.c').read_bytes())
compiler=Path(r'C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe')
env=os.environ.copy();env['PATH']=str(compiler.parent)+os.pathsep+env['PATH'];rows=[]
for name in ('diagnostic','release'):
    previous=next(x for x in cfg['entry'] if x['name']==name);exe=r/(name+'.exe');obj=r/(name+'.obj')
    args=[x.replace(str(old/'entry_cap_candidate.c'),str(source)).replace(str(old/(name+'.obj')),str(obj))
            .replace(str(old/(name+'.exe')),str(exe)) for x in previous['args']]
    p=subprocess.run([str(compiler)]+args,cwd=r,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    fresh(r/(name+'.compiler.stdout.raw'),p.stdout);fresh(r/(name+'.compiler.stderr.raw'),p.stderr)
    row={'name':name,'exit':p.returncode,'args':args}
    if exe.exists():
        data=exe.read_bytes();off=struct.unpack_from('<I',data,0x3c)[0]
        assert data[:2]==b'MZ' and data[off:off+4]==b'PE\0\0'
        row.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),image_extent=struct.unpack_from('<I',data,off+24+56)[0])
    rows.append(row)
    if p.returncode:break
include=(r/'release.compiler.stdout.raw').read_bytes().decode('utf8',errors='replace').casefold()
checks={'root_cap':cfg['root_receipt_cap_candidate']==131072,'root_bound':cfg['root']['sha256'] in source.read_text(encoding='utf8'),
        'local_keeper':str(r/'g2_native_keeper_claimed_receipts_v1.h').casefold() in include,
        'local_contract':str(r/'g2_root_trace_receipt_contract_v1.h').casefold() in include,
        'formal_gates_closed':all(x in source.read_text(encoding='utf8') for x in ('ENTRY_PROVIDER_ISSUER_PENDING','ENTRY_PARENT_ROOT_SUCCESSOR_BINDING_PENDING'))}
assert all(checks.values()),checks
res={'state':'BUILT_UNPUBLISHED_CONTRACT_PENDING_REAL_PROOF','entry':rows,'root':cfg['root'],'supervisor':cfg['supervisor'],
     'checks':checks,'formal_starts':0}
fresh(r/'builds.json',(json.dumps(res,indent=2)+'\n').encode());print(json.dumps(res))
