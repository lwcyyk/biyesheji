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
ledger=checked(ROOT/"G2_V1370_PARTIAL_LEDGER_V1.json","2dad73affe8c5fa83fc46018ba8806b03422e00580ab462f71407bafa1032e25")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1370'
assert prior['acceptance']['sha256']=='8793ea7bfb4e70d4536b245025ae4105904ec542a1ef0cc1d5fbd0e56decc802'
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

dir76=d(1376)
folder=dir76/'observations'
actual=checked(folder/'outside.actual.json','966557ed6bcb2b57aa914bcb3dbb58e008e6b24c77f50654e614672a6414ff52')
observed=doc(actual)
intent=doc(observed['intent'])
spec=doc(intent['inputs'])
subjects={k.split('.')[0]:doc(t)for k,t in observed['reports'].items()}
def getfile(name):return json.loads((folder/name).read_bytes())

def wire(data):return json.dumps(data,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')
last=subjects['W']['origins']
history=acc('r56_V1328')
prior_stream=doc(doc(history['actual'])['terminals']['W'])['stdout']
assert prior_stream in doc(history['independent'])['inventory']
versions=doc(prior_stream)['checks']
def remap(m):
 n,path,cache=m
 if n=='__main__':path=intent['script']['path']
 if n=='_g2_local_module_origin_check':n='_local_prefix'
 if path and 'G2_V1302_R56_' in path:
    assert not cache
    path=files[Path(path).name]['path']
 return [n,path,cache]
old={r[0]:r for r in map(remap,versions[0]['modules'])}
names=list(old)
for key in ('gc','msvcrt','contextlib','_weakrefset','threading'):names.remove(key)
n=names.index('_local_prefix')
names[n:n]=['gc','msvcrt','contextlib','_weakrefset','threading']
initial=[old[q] for q in names]+[['_current_group_data',spec['checker']['path'],''],['zlib','','']]
codec=doc(acc("r56_V1353")['independent'])['new_module']
intermediate=initial+[codec]
def row(k,f):
 p=Path(f)
 return [k,f,str(p.parent/'__pycache__'/(p.stem+'.cpython-312.pyc'))]
more=[row(k,f)for k,f in zip(('struct','base64','importlib.machinery'),last[2]['unlisted_paths'],strict=True)]
more[2][2]=''
extra=versions[1]['modules'][-6:]
tail=[['binascii','',''],['_struct','',''],*more,*extra]
final=intermediate+tail

assert __debug__ and intent['anchor']==observed['anchor']==ledger
assert intent['owner']['sha256']=='45c4a2d389cb1ce2390ac099b16c56e4533337982c861902985f3a1252e00a4b'
assert intent['inputs']['sha256']=='f28f4d58ca2ed16e311b85f9385658af49456253b8a40ed0db1e06a7d33867f1'
assert observed['state']=='UNKNOWN_NO_RETRY' and observed['job_finished']['members']==[]
assert observed['automatic_retries']==observed['ordinary_remaining']==observed['formal_R56_starts']==observed['formal_native_starts']==0
assert not observed['formal_dispatch_allowed'] and observed['formal_native_remaining']==1 and not observed['protected_writes']
for r in (intent['owner'],intent['scope'],intent['script'],spec['builder'],spec['matrix'],spec['archive'],spec['catalogue'],spec['checker']):read(r)
assert spec['checker']['sha256']==doc(doc(spec['reader_qualification'])['inputs'])['checker']['sha256']
assert spec['catalogue']==corrected['catalogue'] and not spec['policy_approved'] and spec['grant']is None
assert spec['limits']['win32']*2==doc(spec['matrix'])['rows'][1]['proposed_limit']['inner_R52_proposal']['parent_win32_calls']==4096
assert doc(spec['matrix'])['rows'][1]['approved_limit'] is None
ready=doc(observed['ready'])
assert ready['limits']==spec['limits'] and ready['intent']==observed['intent']
assert not (folder/'W.at_barrier').exists() and 'EARLY_ROOT_END_W.at_barrier' in observed['issue_at_gate']
assert not (folder/'W.release').exists()
table=doc(observed['held_records'])
assert len(table)==observed['held']==observed['released']==len({r['identity'] for r in table})==141
assert observed['last_identity_ns']<observed['closed_ns']<intent['deadline']
byname={r['path']:r for r in table}
for row in table:
    p=Path(row['path'])
    assert Path(row['path']).resolve()==p
    data=p.read_bytes()
    assert len(data)==row['bytes'] and digest(data)==row['sha256'] and p.stat().st_nlink==row['links']
    assert row['body_and_EOF_requested']==row['bytes']+1
for item in roster:
    assert all(item[k]==byname[item['path']][k] for k in ('identity','bytes','sha256','links'))
assert sum(byname[item['path']]['body_and_EOF_requested']for item in roster)==24732458
arch=doc(observed['archives']);control=doc(ready['group_control'])
assert arch['terminal']=='ORIGINALS_CHECKED_RELEASE_PENDING' and arch['at']<=observed['last_identity_ns']
import zlib
pinned=doc(spec['reader_qualification'])
for key,rec in arch['items'].items():
    assert rec['read_requested']==rec['bytes']+1 and rec['read_returned']==rec['bytes']
    assert rec['has_eof'] and rec['closed'] and rec['bridge_closed'] and rec['sync']
    assert rec['facts']['retained_end']==rec['facts']['read_start']==rec['facts']['read_end']
    assert rec['sha256']==pinned['streams'][key]['stream']['sha256']
    assert rec['identity']!=pinned['streams'][key]['stream']['identity']
    assert all(v['identity']==rec['identity'] for v in rec['facts'].values())
    assert rec['identity']==byname[rec['path']]['identity']==control['archives'][key]['identity']
    raw=read(control['archives'][key]);obj=zlib.decompressobj()
    body=obj.decompress(raw,2097152)
    assert obj.eof and not obj.unused_data and not obj.unconsumed_tail
    at_byte=0
    for member in control['groups'][key]:
        orig=byname[member['path']]
        assert orig['identity']==member['identity'] and orig['links']==1
        assert digest(body[at_byte:at_byte+member['bytes']])==member['sha256']==orig['sha256']
        at_byte+=member['bytes']
    assert at_byte==len(body)
assert sum(r['read_requested'] for r in arch['items'].values())==474651
assert len(subjects)==4 and all(not x['role_main_invocations'] for x in subjects.values())
roles=('ROOT','H','L','W')
prior_owner=intent['holder'];members=[];originals={}
errors=dict(ROOT='CHILD_FAILED_H',H='CHILD_FAILED_L',L='CHILD_FAILED_W',W='IMPORTED_ORIGIN_NOT_PINNED')
last_exit=2**64
term_refs={}
for role in roles:
    z=subjects[role]
    term_ref=make(folder/(role+'.terminal.json'))
    term=doc(term_ref)
    born=doc(term['birth'])
    signed=doc(observed['offers'][role])
    attempt=doc(z['intent'])
    assert born['info']==signed['info']==attempt['info']
    assert born['info']['parent']==prior_owner and born['info']['holder']==intent['holder']
    assert born['ready']==observed['ready']==signed['ready']
    assert signed['attempt']==attempt['attempt']==digest(wire(born['info'])+role.encode()+bytes.fromhex(observed['ready']['sha256']))
    assert signed['member'] and signed['formal_authority']is False
    original=term['original'];pid=original['pid'];members.append(pid)
    assert born['original']=={**original,'exited':'0'}=={**born['info']['recipient'],'exited':'0'}
    assert int(original['created'])>=int(prior_owner['created'])
    assert int(original['created'])<int(original['exited'])<last_exit
    last_exit=int(original['exited'])
    assert sorted(signed['job']['members'])==sorted(members) and signed['ws']['flags']&4
    assert all(spec['job'][key]==signed['job'][key]for key in ('flags','active','per_process','aggregate'))
    assert term['exit']==2 and not term['late'] and term['closed']
    if role=='ROOT':assert term_ref==observed['root_terminal']
    else:assert observed['descendant_stamps'][role]==original
    for lane in ('stdout','stderr'):
        info=term['streams'][lane];raw=read(term[lane])
        assert not info['overflow'] and info['returned']==len(raw) and 0<info['eof']<=term['observed']
        if lane=='stdout':assert json.loads(raw)['receipt']==observed['reports'][role+'.actual.json']
        else:assert not raw
    assert z['state']=='UNKNOWN_NO_RETRY' and z['issue']['message']==errors[role]
    assert z['initial']['opened']==z['initial']['closed']==z['initial']['final_ack']==17
    assert z['initial']['nonshared']==len(book['local'][role])-17
    assert z['initial']['nonshared_requests']==spec['planned_consumer_intersection'][role]['ungrouped_bytes']
    assert doc(ready['catalogues'][role])['rows']==book['local'][role]
    assert 'group_receipt'not in z and 'proof'not in z
    prior_owner=born['info']['recipient']
    originals[role]=dict(original=original,exit=term['exit'],issue=errors[role],role_uses=z['used'],initial=z['initial'],
        charged=z['charged_initial'],streams=term['streams'],receipt=term_ref,cache_completed=z['cache_count'])
    term_refs[role]=term_ref
assert len(set(members))==4
assert [x['calls'] for x in subjects['H']['origins']]==[46,47,47]
assert [x['calls']for x in subjects['L']['origins']]==[46,47]
assert [x['phase']for x in last]==['initial','prior_work','R52-MF-T01/BASE']
assert 'IMPORTED_ORIGIN_NOT_PINNED' in subjects['W']['issue']['traceback'] and 'check_loaded' in subjects['W']['issue']['traceback']
assert len(initial)==120 and len(intermediate)==121 and len(final)==132
for items,check in zip((initial,intermediate,final),last,strict=True):
    assert digest(wire(items))==check['origins_digest']
    assert len(items)==len({entry[0] for entry in items})==check['module_count']
    assert [t[1]for t in items if t[1] and Path(t[1]).is_absolute()]==(check.get('entered_paths') or check.get('absolute'))
    assert sum(1 for t in items if t[2])==check.get('calls',53)
active={t['path']for t in book['local']['W']}|{intent['script']['path'],spec['checker']['path'],files['targeted_validator.py']['path']}
assert [item[1]for item in final if item[1] and Path(item[1]).is_absolute() and item[1]not in active]==[t[1]for t in more]
assert all(x[1]not in byname for x in more)
assert all(v[1]in byname for v in extra)
assert last[-1]['entered_paths'][-9:]==[q[1] for q in more+extra]
for i in range(len(tail)):
    bad=intermediate+tail[:i]+tail[i+1:]
    assert digest(wire(bad))!=last[-1]['origins_digest']
work=folder/'work'
journal=work/'LOCAL_CONTROL_FLOW_WITNESS.jsonl'
assert journal.read_bytes()==b''
payloads=sorted(p for p in (work/'R52-MF-T01__BASE').iterdir()if p.is_file())
assert len(payloads)==8 and sum(p.stat().st_size for p in payloads)==subjects['W']['used']['payload']
assert subjects['W']['used']['faults']==1 and subjects['W']['used']['callbacks']==2 and subjects['W']['used']['milestones']==106
assert len([p for p in work.iterdir() if p.is_dir()])==1
print([len(t)for t in [initial,intermediate,final]],len(table),len(payloads))

dest=HERE/'W.tables.json'
create(dest,encode(dict(schema='g2-v1377-same-digest-module-table-reconstruction/1',
    origin='Reconstructed from recorded SHA-256 and matching raw ordered absolute path prefixes. Not a live module dump.',
    origin_inputs=[prior_stream,observed['reports']['W.actual.json'],spec['checker'],intent['script'],j['candidate'],acc("r56_V1353")['independent']],
    initial=initial,prior_work=intermediate,after_T01=final,expected=[v['origins_digest']for v in last])))
material=[make(path)for path in sorted([*folder.rglob('*'),*(dir76/'actual').iterdir()]) if path.is_file()]
assert len(material)==len(set(row['path']for row in material))
report=dict(schema='g2-v1377-new-reader-integrated-first-refusal/1',anchor=ledger,state=observed['state'],
    actual=actual,verifier=make(Path(__file__)),intent=observed['intent'],frozen=intent['inputs'],
    raw_inventory=material,all_held=observed['held_records'],held=observed['held'],released=observed['released'],
    observed=originals,group_control=ready['group_control'],archive_end=observed['archives'],original_end=observed['last_identity_ns'],
    final_job=observed['job_finished'],outer_effect='EARLY_ROOT_END_W.at_barrier',first='IMPORTED_ORIGIN_NOT_PINNED',phase=last[-1]['phase'],
    study=make(dest),unlisted=more,codec=codec,recorded_modules=[120,121,132],six_T01_paths=[t[1]for t in extra],
    W_artifacts=[make(p)for p in payloads],journal=make(journal),counts=subjects['W']['used'],
    scope=['The W callback returned to the harness, but the origin predicate failed before the T01 terminal extension check or witness append. No variant accepted here.',
        'No terminal role group receipts were emitted. Eight raw channel ends, zero final Job members and original releases establish only the outer observations.',
        'The three paths and all ordered table SHA-256 values are exact. File bytes and on-disk identities of the absent originals in V1376 remain UNKNOWN.',
        'No republishing, no repeat, no formal grants. Diagnostic counters must not be reported as complete production budgets.'],
    ordinary_remaining=0,automatic_retries=0,role_starts_in_this_audit=0,protected_writes=0,formal_R56_starts=0,
    formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,actual_formal_overrun='UNKNOWN')
out=HERE/'independent.json'
create(out,encode(report))
print(make(out),len(material),report['counts'])
