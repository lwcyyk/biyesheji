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
ledger=checked(ROOT/"G2_V1443_PARTIAL_LEDGER_V1.json","f184c12cdcbb7f30893c60e98865643751e30d87f5720443e4fff37250d91396")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1443'
assert prior['acceptance']['sha256']=='9cb6374ced193b0dbf46fce9d902e6665c15cc3159258cf3826d5e6fe90b7ef7'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
def make(p):return ref(p,p.read_bytes())
def d(n):
    p,=[p for p in ROOT.glob(f'G2_V{n}_*')if p.is_dir()];return p
def at(n,name):return (d(n)/name).read_text('utf8')
def pick(t,k):return next(n for n in t.body if getattr(n,'name',None)==k)
def show(s,i,j):print('\n'.join(f'{n} {t[:180]}' for n,t in enumerate(s.splitlines(),1)if i<=n<=j))
def match(s,*terms):return [(n,t[:160]) for n,t in enumerate(s.splitlines(),1)if any(k in t for k in terms)]

def acc(match):
    v,=[v for k,v in a.items() if match in k]
    return v
order=acc('native_V1342')
content=acc('native_V1347')
fields=acc('native_V1351')
requests=acc('native_V1362')
pairs=acc('native_V1363')

z=doc(order['installed_floor'])
decision=doc(z['decision'])
request=doc(z['request'])
plan=doc(z['policy'])
comparison=doc(z['comparison'])

vx=doc(doc(doc(comparison['reference'])['reference'])['baseline'])
build=doc(a['native_issuer_trace_guard_successor']['native_same_build'])
srcs=vx['sources'] if type(vx['sources'])is list else list(vx['sources'].values())
keeperref,=[y for y in srcs if y['path'].endswith('.h')]
kh=read(keeperref).decode()

snap={str(Path(it['candidate']['path']).relative_to(d(971)/'CANDIDATE')).replace(chr(92),'/'):it['candidate']for it in build['staged_sources']}
def native(k):return read(snap[k]).decode()
slots=doc(srcs[4])['conditional_current_build_account']['existing_native_fixed_slots']

p=read(z['installed']['P']).decode()
block=acc('native_V1367')
sync=doc(block['independent'])

reference=doc(block['input_data'])
assert sync['fixture']==block['input_data'] and reference['reader']==z['installed']['P']
run6=doc(requests['source'])
normal=doc(pairs['normal'])
causal=doc(pairs['causal'])
assert pairs['base']==causal['without_extra_positive_reads'] and pairs['ordered_upper']==causal['causal_upper']
assert normal['P14']==causal['P14']==z['installed']['P']
assert run6['manager']==z['installed']['Manager'] and run6['binder']==z['installed']['Binder']
assert run6['selected']['installed_manager_with_ack']==z['manager']['mandatory']+1==1089537
assert run6['selected']['ceiling']==order['contract']['global_limit']==2097152
assert decision['CC01_USER_DECISION']=='APPROVE' and decision['original_lossless_obligations_preserved']
def extract(vector):
    whole=read(vector['data'])
    result={}
    pos=0
    for k,d in vector['slots'].items():
        assert pos==d['offset']
        result[k]=whole[pos:pos+d['bytes']]
        pos+=d['bytes']
        assert digest(result[k])==d['sha256']
    assert pos==len(whole)
    return result

m21=checked(d(1421)/'paired.json','87ce060e6b80465379d5cdcddfeb83460d5a0f839a1fd7be10f25ae87afd7f6e')
paired=doc(m21)
assert paired["anchor"]["sha256"]=="918ea82ca61d1e296a5adab61458eae06054b4779ea7eb53c0f3d17e53986655" and paired['inputs']==block['input_data']
gg=paired['groups']

m22=checked(d(1422)/'frontier.json','f31b677e54a99e71f2f2f102b6e8cccdf402b3f420e85327c0dd2d8197812018')
frontier=doc(m22)
obsref=acc('native_V1306')['independent']
ob=doc(obsref)
price1352=doc(fields['independent'])

current=doc(acc("native_V1422")['other'])
producer=read(z['installed']['Manager']).decode()
binder=read(z['installed']['Binder']).decode()
observer=read(z['installed']['Observer']).decode()
driver=read(plan['driver']).decode()
model=doc(fields['envelope'])
cand=doc(order['candidate'])

m0=cand['components']['PositiveManager']
b0=cand['components']['LateManagerPlan']
mp=read(m0['local']).decode()
bp=read(b0['local']).decode()
vp=read(model['program']).decode()

sdkref=model['sources']['WindowsHostSDK']
sdktext=read(sdkref).decode()
assert model['sources']['PositiveManager']==m0['previous']==z['installed']['Manager']
assert model['sources']['LateManagerPlan']==b0['previous']==z['installed']['Binder']

m44=checked(d(1444)/'baseline.json','c34edb55f7fb12126fd6ff19ec6c257dcc28015e20207cb20b5d63bd6c038a9b')
r44=doc(m44)
assert r44['anchor']==ledger and r44['worktree']==m0['local'] and r44['installed']==m0['previous']
read(r44['statement'])
assert r44['source_sdk']==sdkref and r44['escaped']==18

import difflib
def change(s,old,updated):
    assert s.count(old)==1,old
    return s.replace(old,updated)
x=change(mp,'''    directory_created=False;control_guard=None
    def retain_with_streams''','''    directory_created=False;control_guard=None
    release_step=None
    def retain_with_streams''')
x=change(x,'''        issuer.close(tail=True);issuer=None;entry.close(tail=True);entry=None;p.close(tail=True);p=None
        close_manager_pipes(pipes, overlapped_captures)
        held.close()
        require(not api.budget.retained and api.budget.live_handles==1,'MANAGEMENT_ONLY_CONTROL_GUARD_REMAINS')''','''        # Both raw files and their EOF evidence have returned. Once a close
        # starts, no recovery path may assume those process handles remain usable.
        release_step='issuer'
        issuer.close(tail=True)
        issuer=None
        release_step='entry'
        entry.close(tail=True)
        entry=None
        release_step='observer'
        p.close(tail=True)
        p=None
        release_step='pipes'
        close_manager_pipes(pipes, overlapped_captures)
        release_step='sources'
        held.close()
        release_step='balance'
        require(not api.budget.retained and api.budget.live_handles==1,'MANAGEMENT_ONLY_CONTROL_GUARD_REMAINS')''')
x=change(x,'''        api.budget.cleanup=True
        result['issue']={'type':type(error).__name__,'message':str(error)[:192]}
        if created:''','''        api.budget.cleanup=True
        if release_step is not None:
            # The primary exception remains in scope while awaiting custody.
            # Preserve the two committed raw references even on accounting errors.
            try:
                detail=str(error)[:192]
            except Exception:
                detail=None
            result['issue']={'type':type(error).__name__,'message':detail,'release_step':release_step}
            return retained_report('MANAGEMENT_HANDLE_RETURN_OR_CLOSE_UNKNOWN',result)
        result['issue']={'type':type(error).__name__,'message':str(error)[:192]}
        if created:''')
xb=x.encode()
y=change(bp,m0['local']['sha256'],digest(xb))
name1=Path(m0['local']['path']).name.replace('1344','1445')
name2=Path(b0['local']['path']).name.replace('1344','1445')
assert name1=='management_host.positive_candidate_v1445.py' and name2=='late_bound_manager_plan_v1445.py'
def dump(n):return ast.dump(n,include_attributes=False)
def compare_except(left,right,key):
    original=ast.parse(left).body
    revised=ast.parse(right).body
    assert len(original)==len(revised)
    delta=[a for a,b in zip(original,revised)if dump(a)!=dump(b)]
    assert len(delta)==1 and key in ast.unparse(delta[0]).splitlines()[0]
compare_except(mp,x,'run_positive_manager')
compare_except(bp,y,'ORDERED_MANAGER_SHA256')
assert len(xb)<=131072 and len(y.encode())<=131072
for text,fn in ((x,name1),(y,name2)):
    compile(text,fn,'exec',dont_inherit=True)
assert x.count("return retained_report('MANAGEMENT_HANDLE_RETURN_OR_CLOSE_UNKNOWN',result)")==1
assert 'if __name__' in x and 'POSITIVE_MANAGER_REQUIRES_ADMITTED_LAUNCHER' in x
assert plan['manager_limits'] is None and plan['dispatch_enabled'] is False
assert y.count(digest(xb))==1
def workcopy(item,fn,raw):
    new=Path(item['future_path']).with_name(fn)
    assert not new.exists()
    return dict(parent=item['local'],published=item['previous'],local=ref(HERE/fn,raw),
         target=str(new),identity=None,delta=len(raw)-item['local']['bytes'])
copies={'PositiveManager':workcopy(m0,name1,xb),'LateManagerPlan':workcopy(b0,name2,y.encode())}
delta=''.join(''.join(difflib.unified_diff(s.splitlines(True),replacement.splitlines(True),
        fromfile=Path(item['local']['path']).name,tofile=leaf))for s,replacement,item,leaf in ((mp,x,m0,name1),(bp,y,b0,name2)))
assert set(r44['post'].values())=={'issuer','entry','observer','pipes','sources','balance'}
assert 'MANAGEMENT_ONLY_CONTROL_GUARD_REMAINS' in x

for path,data0 in ((HERE/name1,xb),(HERE/name2,y.encode()),(HERE/'release.diff',delta.encode())):
    create(path,data0)
result=dict(schema='g2-v1445-manager-close-positions/1',anchor=ledger,scope=r44['statement'],proof=m44,creator=make(Path(__file__)),
    state='LOCAL_CANDIDATE_ONLY',components=copies,patch=make(HERE/'release.diff'),base=order['candidate'],
    changes=['Track six release positions after both raw identities and digests. Preserve the first exception and request existing unresolved custody without another query through p. Bind optional ordered reservation to this exact successor.'],
    unchanged=['Both capture writes and the full pre-close chain. All launch predicates. Cleanup accounting at the original closing sites. Final result and post-result UNKNOWN. Existing non-dispatch entry.'],
    limits=['No protected publication, plan selection or operational entry. Terminal error records now require a specific release-step width check. Real pending custody, role provenance and all normal/failure resource conditions remain open.'],
    approved=False,role_starts=0,protected_writes=0,formal_dispatch_allowed=False,formal_approved_resources=a['formal_approved_resources'],
    formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,formal_28_54_starts=0,automatic_retries=0)
for item in copies.values():read(item['local'])
create(HERE/'candidate.json',encode(result))
print(make(HERE/'candidate.json'),[(item['local']['sha256'],item['local']['bytes'],item['delta'])for item in copies.values()])
