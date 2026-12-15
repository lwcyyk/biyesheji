from hashlib import sha256
import json
import os
from pathlib import Path


def digest(data):
    return sha256(data).hexdigest()


def ref(path, data):
    return {"path": str(path.resolve()), "bytes": len(data), "sha256": digest(data)}


def checked(path, expected):
    data = path.read_bytes()
    assert digest(data) == expected, path
    return ref(path, data)


def read(info):
    path = Path(info["path"])
    body = path.read_bytes()
    assert all(info[k] == v for k, v in ref(path, body).items()), path
    return body


def doc(info):
    return json.loads(read(info))


def encode(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def create(path, data):
    with path.open("xb") as stream:
        assert stream.write(data) == len(data)
        stream.flush()
        os.fsync(stream.fileno())
    assert path.read_bytes() == data


ROOT=Path(__file__).resolve().parent.parent
HERE=Path(__file__).resolve().parent
ledger=checked(ROOT/"G2_V1385_PARTIAL_LEDGER_V1.json","28f11ffda2d478d3b7666379f623cf28aac5fc417c31be1ad66c6973b3ffcf03")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1385'
assert prior['acceptance']['sha256']=='2b086e42d59fea9c5083cf86068cac05fc65601e85709bdba6ab698c00588cce'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
def acc(key):
    x,=[t for k,t in a.items() if key in k]
    return x
def d(n):
    p,=[p for p in ROOT.glob('G2_V'+str(n)+'_*') if p.is_dir()]
    return p
def at(v,name):return (d(v)/name).read_text('utf8')
def make(p):return ref(p,p.read_bytes())
def show(s,i,j):print('\n'.join(f'{n} {t[:190]}' for n,t in enumerate(s.splitlines(),1)if i<=n<=j))
def match(s,terms,lim=13):return [(i,t.strip()[:140])for i,t in enumerate(s.splitlines(),1) if any(k in t for k in terms)][:lim]
def functions(s):return [(x.lineno,x.name)for x in ast.walk(ast.parse(s)) if isinstance(x,(ast.FunctionDef,ast.ClassDef))]

j=acc("r56_V1336")
cat=doc(j['catalogue'])
candidate=doc(j['candidate'])
files={Path(r['path']).name:r for r in candidate['files']}
def code(name):return read(files[name+'.py']).decode()
Ldr,WH,W,Rp=[code(n) for n in ['direct_loader','trusted_h','targeted_validator','root_provider']]
pr=acc("r56_V1310")
win=doc(pr['inputs'])

corrected=acc("r56_V1355")
book=doc(corrected["catalogue"])
prior_group=acc("r56_V1357")
records=doc(prior_group["ordinary"])
roster=doc(doc(corrected["actual"])["originals"])[:111]
assert len(roster)==111 and sum(t['bytes']+1 for t in roster)==24732458

pair=acc('r56_V1371')
verify=acc('r56_V1373')
tree=acc('r56_V1376')
driver=acc('r56_V1378')
sdk=acc('r56_V1382')
receipts=[doc(ref)for ref in (pair['independent'],verify['independent'],tree['independent'],driver['lookup'],driver['independent'],sdk['independent'])]
p72,p75,p77,p79,p81,p83=receipts
catalogue=doc(driver['catalogue'])
primary=p79['current_physical']
assert len(primary)==114 and not catalogue['approved'] and not catalogue['execution_authorized']

import sys,types,ctypes,time,subprocess,traceback,zlib,struct
from ctypes import wintypes
from contextlib import ExitStack
def compact(data):return json.dumps(data,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')
def method(src,k):return next(t for t in ast.parse(src).body if getattr(t,'name',None)==k)
def raw_reference(item):return {k:item[k]for k in ('path','bytes','identity','sha256')}
def unique_load(x,name):
    candidate=types.ModuleType(name)
    candidate.__file__=x['path']
    exec(compile(read(x),candidate.__file__,'exec',dont_inherit=True),candidate.__dict__)
    return candidate
assert __debug__ and not ctypes.windll.shell32.IsUserAnAdmin()
helper=win['helper']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert win['owner']['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
mod=unique_load(helper,'_held')
exec(compile(ast.Module([method(read(win['owner']),k) for k in ('Handles','stamp','guard','recheck')],type_ignores=[]),'<fixed-custody>','exec'),globals())
api=ctypes.WinDLL('kernel32.dll',use_last_error=True)
api.GetProcessTimes.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(ctypes.c_ulonglong)]*4
api.GetProcessTimes.restype=wintypes.BOOL
api.GetProcessId.argtypes=[wintypes.HANDLE];api.GetProcessId.restype=wintypes.DWORD
clock=time.perf_counter_ns
previous_assembly=doc(p72['inputs'])
groups=previous_assembly['group_inputs']
assert p72['checker']['sha256']=='f5d658498cb21c4492d70c895f37b9a3be26a1558115a7614ed2976458a2ff14'
codec=unique_load(p72['checker'],'_verification_only')
index={t['path']:t for t in primary}
for k,v in groups.items():
    codec.validate(k,v)
    assert all(index[row['path']]['links']==1 and raw_reference(index[row['path']])==row for row in v)
    assert digest(compact(v))==codec.PROFILES[k][4]
assert set(groups)=={'A','B'} and sum(len(v)for v in groups.values())==79
prices={k:p72['streams'][k]['stream']['bytes'] for k in groups}
weights={k:1+len([role for role,g in previous_assembly['members'].items()if k in g])for k in groups}
assert weights=={'A':5,'B':4} and prices=={'A':429436,'B':45213}
cap=33554432
assert p83['terms']['conditional_total']-cap==71828
assert p83['terms']['plus_earlier_fallback_gap']==240788

ref90=checked(ROOT/'G2_V1390_R56_SAME_W_PROVIDERS_AND_ORIGINALS_V1'/'independent.json','a342931a0a1ac3120a5093e7c88bcdf4168410b0334133874c4f4073723f603e')
latest=doc(ref90)
assert latest['anchor']==ledger and latest['state']=='ORDINARY_INTEGRATED_SAME_W_20_AND_TERMINAL_CUSTODY_VERIFIED'
assert latest['ordinary_remaining']==0 and not latest['formal_R56_starts'] and not latest['approved']
current_source=doc(latest['source'])
subject=latest['witness'];base=Path(subject['path']).parent
archive={Path(t['path']):t for t in latest['inventory']if Path(t['path']).parent.parent==base}
assert len(archive)==76 and sum(t['bytes'] for t in archive.values())==57243
scope91=checked(ROOT/'G2_V1391_R56_CURRENT_ROOT_OUTPUT_ORACLE_V1'/'SCOPE.md','c7444e6153ff1f592c995ca2a68f907c387bf892441d52d5b144e05edf592ee0')
assert p83['component']['sha256']=='6a45f495955952b44aa68a227b66ee0a9bd18cb1f95b9035041558b8fe07d970'
assert p83['caller']['sha256']=='258ba2b44a14e273919bea89b2f2ac7dca7670836cadd0b528f1bdf19402943a'
abi=files['g2_platform_abi.cp312-win_amd64.pyd']
sources={k:files[k+'.py']for k in ('r56_descriptor','file_facade','process_facade','direct_sdk')}
captured_root=files['root_provider.py']
root_function=method(Rp,'independent_artifacts')
end_nodes=[x for x in root_function.body if 757<=x.lineno<=808]
assert end_nodes[0].lineno==757 and end_nodes[-1].end_lineno==808
assert len(end_nodes)==6
assert all(isinstance(x,(ast.For,ast.Expr,ast.Assign))for x in end_nodes)
assert method(Rp,'need').lineno==37
expected=[t['case'] for t in latest['oracle_rows']]
assert len(expected)==20 and expected==[q['variant_id']for q in map(json.loads,read(subject).splitlines())]

end="    import ast,hashlib\n    src=ast.parse(fetch(plan['root']))\n    check=next(k for k in src.body if getattr(k,'name',None)=='independent_artifacts')\n    need=next(k for k in src.body if getattr(k,'name',None)=='need')\n    selected=[x for x in check.body if 757<=x.lineno<=808]\n    assert len(selected)==6 and selected[0].lineno==757 and selected[-1].end_lineno==808\n    case=ast.parse(\"def check_files(base,protection,witness,results):\\n    return files\").body[0]\n    case.body=selected+case.body\n    ns=dict(json=json,hashlib=hashlib)\n    exec(compile(ast.fix_missing_locations(ast.Module([need,case],type_ignores=[])),'<original-output-predicates>','exec'),ns)\n    records=[json.loads(line)for line in fetch(plan['journal']).splitlines()]\n    assert len(records)==20 and [t['variant_id'] for t in records]==plan['order']\n    body=dict(variants=[t['witness']for t in records])\n    results=dict(variants=[t['result']for t in records])\n    assert all(x['variant_id']==y['variant_id']==k for x,y,k in zip(body['variants'],results['variants'],plan['order'],strict=True))\n    paths=plan['targets']\n    root=Path(plan['journal']['path']).parent\n    enclosed=[]\n    actual_reader=api.file_bytes\n    def original(path,ceiling):\n        key=str(path)\n        ref=paths[key]\n        assert key==ref['path'] and path.parent.parent==root and ref['bytes']<=ceiling\n        facts,data=actual_reader(path,ceiling,expected_id=ref['identity'])\n        assert len(data)==ref['bytes'] and sha256(data).hexdigest()==ref['sha256']\n        enclosed.append(key)\n        return facts,data\n    api.file_bytes=original\n    entries=ns['check_files'](root,types.SimpleNamespace(api=api),body,results)\n    assert set(enclosed)==set(paths) and len(entries)==len(enclosed)==len(paths)==76\n    assert len(api.records)==192 and not api.owned and not meter.retained and not api.files.pending and not meter.live_handles\n    result=dict(request=msg,checked=entries,calls=meter.n,charges=meter.all,total=meter.bytes,peak=meter.peak_handles,\n        live=meter.live_handles,path_sequence=enclosed,states=[q['state']for q in api.records],completed=api.files.completed,\n        role_starts=0,formal_R56_starts=0,formal_native_starts=0,ended=time.perf_counter_ns())\n    raw=(json.dumps(result,ensure_ascii=True,separators=(',',':'))+'\\n').encode('ascii')\n    assert len(raw)<=262144 and sys.stdout.buffer.write(raw)==len(raw)\n    sys.stdout.buffer.flush()\nif __name__=='__main__':main()\n"

source=read(p83['component']).decode()
reader=source[:source.index('    observed=[]')]+end
compile(reader,'probe.py','exec')
subject_ref=ref(HERE/'probe.py',reader.encode())
owner=read(p83['caller']).decode()
setup=Path(__file__).read_text('utf8').split('\nend=')[0]+f"""
script=checked(HERE/'probe.py','{subject_ref['sha256']}')
scope=scope91
current=ref90
live=HERE/'actual'
"""
setup+=owner[owner.index('def save(name,'):owner.index('                for t in [*rows,')].replace('--one-existing-output-read','--read-current-artifacts-once')
setup+="""                for t in [*primary,*archive.values(),owner,scope,script,helper,win['owner'],current,subject]:
                    guard(stack,held,Path(t['path']),t)
                stored={Path(t['path']):t for _,_,t in held}
                data=save('config.json',dict(approved=False,role_starts=0,python=win['python'],root=captured_root,order=expected,
                    targets={str(p):simple(stored[p])for p in archive},journal=subject,abi=abi,tools=sources,data_only=True))
"""
setup+=owner[owner.index("                guard(stack,held,Path(data['path']),data)"):].replace("==207","==198").replace("len(evidence['observed'])==21","len(evidence['checked'])==76").replace("ARCHIVED_ARTIFACT_DIRECT_SDK_READS_ONLY","CURRENT_VARIANT_ORACLE_AND_SDK_CHECKS_ONLY")
assert len(primary)+len(archive)+7+1==198
compile(setup,'owner.py','exec')
create(HERE/'probe.py',reader.encode())
create(HERE/'owner.py',setup.encode())
print(subject_ref,make(HERE/'owner.py'))
