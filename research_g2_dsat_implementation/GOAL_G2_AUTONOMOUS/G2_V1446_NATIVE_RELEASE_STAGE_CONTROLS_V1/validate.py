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

m45=checked(d(1445)/'candidate.json','a692120b11a77675dbea5db1e42c4169a7f2f550b144bcbe1f05a59785e6dbc8')
r45=doc(m45)
assert r45['proof']==m44 and r45['anchor']==ledger and not r45['approved']
xm,xb=[r45['components'][k]['local']for k in ('PositiveManager','LateManagerPlan')]
x=read(xm).decode()
y=read(xb).decode()

harness=read(r44['program'])
assert digest(harness)=='0d73cc51a5be2d81dbb3c30106aa2adc204da208170d04355b45f5ac7482e1c6'
text=harness.decode()
segment=text[text.index('# Only the terminal slice'):text.index('statement=checked(HERE')]
assert segment.count("alias.body+=[pick(src,'retain_with_streams')]+suffix")==1
original="alias.body+=[pick(src,'retain_with_streams')]+suffix"
updated="""initial=[n for n in src.body if isinstance(n,ast.Assign) and ast.unparse(n.targets[0])=='release_step']
    if 'release_step' in text:
        assert len(initial)==1 and ast.unparse(initial[0])=='release_step = None'
    alias.body+=initial+[pick(src,'retain_with_streams')]+suffix"""
exec(compile(segment.replace(original,updated),'<same terminal harness incl release marker>','exec'))
basecode,base_sig=definitions(producer)
oldcode,oldsig=definitions(mp)
currentcode,newsig=definitions(x)
assert base_sig==oldsig==r44['same_terminal_body']!=newsig
assert r44['post']==post and r44['controls']==others
direct=grid(currentcode)
ordered=grid(currentcode,True)
assert len(direct)==len(ordered)==35
for index,probe in enumerate((direct,ordered)):
    for name,position in post.items():
        row=probe[name]
        assert row['outcome']=='PARK_REQUESTED' and row['escaped']is None
        assert row['confirmed']==[True,True] and row['charged_waits']==0 and row['waits']==[]
        assert len(set(row['opens']))==len(row['opens'])==3 and len(set(row['closes']))==len(row['closes'])
        assert row['issue']['release_step']==position
        assert row['issue']['message']==r44['all_positions'][name]['issue']['message']
        assert row['issue']['type']==r44['all_positions'][name]['issue']['type']
        assert row['unknown']['state']=='UNKNOWN_RETAINED_NO_RETRY' and row['unknown']['extra']['issue']==row['issue']
        assert row['unknown']['reason']=='MANAGEMENT_HANDLE_RETURN_OR_CLOSE_UNKNOWN'
        assert row['unknown']['automatic_retries']==0 and row['unknown']['formal_native_starts']==0
        assert row['remaining']>=1
        assert len(row['announcements'])==1 and row['announcements'][0]['archive']['record_returned'] is True
        for lane in ('stdout','stderr'):
            ref1=row['unknown']['extra'][lane]
            f=row['files']['management.observer.'+lane+'.raw']
            assert ref1['EOF'] and ref1['bytes']==f['bytes'] and ref1['sha256']==f['sha256']
            assert f['closed'] and f['sync']
        if name.startswith('unknown:'):
            assert row['retained']==[name.split(':')[1]]
    for name in others:
        before=Lab(oldcode,[]if name=='normal'else[name],bool(index),widths=(32768,8192)).run()
        assert probe[name]==before,name

def binder_only(source):
    obj=ast.parse(source)
    keys={'MANAGER_RAW_STREAM_RESERVE','MANAGER_TERMINAL_RECORD_CAP','ORDERED_TERMINAL_PROFILE',
          'ORDERED_TERMINAL_CAP','POST_RESULT_UNKNOWN_CAP','ORDERED_MANAGER_SHA256'}
    nodes=[n for n in obj.body if isinstance(n,ast.Assign)and getattr(n.targets[0],'id',None) in keys]
    nodes+=chosen(obj,'require local_retention ordered_terminal_mode manager_ordinary_reserve require_manager_receipt_reservation')
    ns={}
    exec(compile(ast.Module(nodes,type_ignores=[]),'<receipt allocation arithmetic>','exec'),ns)
    return ns
before=binder_only(bp)
after=binder_only(y)
assert after['ORDERED_MANAGER_SHA256']==xm['sha256']!=before['ORDERED_MANAGER_SHA256']==m0['local']['sha256']
def bindone(lib,source,cap,*,unknown=524288,selector='ordered',ack=True):
    q={'manager_limits':{'R2':{'owners':{'manager':{'write_bytes':cap+int(ack)}}},'R7':{'retained_bytes':cap}},
       'r7_manager_unknown_reserve_bytes':unknown}
    if selector is not None:
        q['r7_manager_terminal_accounting']=cand['optional_profile']if selector=='ordered'else selector
        q['r7_ordered_manager_sha256']=source
    try:lib['require_manager_receipt_reservation'](q)
    except ValueError as error:return str(error)
    return 'LOCAL_ARITHMETIC_ONLY'
M=40960+524288+269
tested={
'new_digest':bindone(after,xm['sha256'],M),
'old_digest':bindone(after,m0['local']['sha256'],M),
'wrong_digest':bindone(after,'0'*64,M),
'new_under_prior_binder':bindone(before,xm['sha256'],M),
'one_short':bindone(after,xm['sha256'],M-1),
'unknown_short':bindone(after,xm['sha256'],M,unknown=524287),
'ack_short':bindone(after,xm['sha256'],M,ack=False),
'invalid_selector':bindone(after,xm['sha256'],M,selector=1),
'legacy_exact':bindone(after,None,1089536,selector=None),
'legacy_one_short':bindone(after,None,1089535,selector=None)}
assert tested['new_digest']==tested['legacy_exact']=='LOCAL_ARITHMETIC_ONLY'
assert tested['old_digest']==tested['wrong_digest']==tested['new_under_prior_binder']=='TERMINAL_MANAGER_SOURCE_BINDING'
assert tested['one_short']==tested['legacy_one_short']=='LATE_PLAN_MANAGER_ORDINARY_RECEIPT_RESERVE'
assert tested['ack_short']=='LATE_PLAN_MANAGER_RECEIPT_WRITE_RESERVE'
assert tested['unknown_short']=='LATE_PLAN_MANAGER_UNKNOWN_RECEIPT_RESERVE'
assert tested['invalid_selector']=='TERMINAL_ACCOUNTING_PROFILE_REQUIRED'
extra={}
for kind in ('open','write','sync','file_close'):
    cause='unknown:pipe_write'
    lab=Lab(currentcode,[cause,kind+':management.unknown.json'],True)
    result=lab.run()
    assert len(result['events'])==2 and result['outcome']=='PARK_REQUESTED' and result['unknown'] is None
    assert result['announcements'][0]['archive']is None and result['waits']==[]and result['confirmed']==[True,True]
    assert result['issue']['message']=='CC02_HANDLE_CLOSE_UNKNOWN'and result['issue']['release_step']=='pipes'
    assert result['opens'].count('management.unknown.json')==1
    extra[kind]=result
class Unprintable(Exception):
    def __str__(self):raise RuntimeError('MESSAGE_UNAVAILABLE')
u=Lab(currentcode,[],True)
def missing():raise Unprintable()
u.state.held=NS(close=missing)
bad=u.run()
assert bad['unknown']['extra']['issue']==dict(type='Unprintable',message=None,release_step='sources')
assert bad['waits']==[] and not bad['escaped']
shapes=doc(model['shapes'])
assert not shapes['executable']
wide=shapes['samples']['max_early']
def wire(v):return (json.dumps(v,ensure_ascii=True,indent=2)+'\n').encode('ascii')
assert len(wire(wide))==model['manager']['early_max']
sizes={}
for position in sorted(set(post.values())):
    envelope=deepcopy(wide)
    envelope['reason']='MANAGEMENT_HANDLE_RETURN_OR_CLOSE_UNKNOWN'
    for k in ('failure_capture','failure_capture_error','child_failure'):
        del envelope['extra'][k]
    envelope['extra']['issue']['release_step']=position
    full=len(wire(envelope))
    envelope['extra']['issue']['message']=None
    short=len(wire(envelope))
    assert short<full<model['manager']['early_max']
    sizes[position]=[full,short]
max_unknown=max(v[0]for v in sizes.values())
outcome=dict(schema='g2-post-lane-cleanup-counterexamples/1',state='MEMORY_RELEASE_PHASE_CONTROLS_ONLY',anchor=ledger,prior=m44,
    candidate=m45,program=make(Path(__file__)),profile_reference=fields['envelope'],
    old_tail=base_sig,revised_tail=newsig,sites=post,independent=direct,ordered=ordered,
    closing_unknown_write=extra,message_failure=bad,binder=tested,scenario_release_bytes=sizes,
    release_peak=max_unknown,earlier_early_peak=model['manager']['early_max'],same_live_prefix_caps=True,
    measurements=dict(release_cases_per_mode=len(post),unchanged_paths_per_mode=len(others),
        confirmation_failures=len(extra),stale_queries=0,escaped_release_errors=0,repeated_closes=0),
    limits=['Two modes tested only as local file-accounting alternatives. No approved plan synthesized. Old plan and installed program remain unchanged.',
      'Unknown archive failure is a park request with no confirmed file. Pending control and source lifetime still require the independent observer.',
      'The phase-specific width comparison assumes the V1351 field domain. It does not grant the projected reduction. No file or process was created by this simulated suffix.'],
    formal_native_starts=0,formal_native_remaining=1,formal_approved_resources=a['formal_approved_resources'],
    formal_dispatch_allowed=False,role_starts=0,protected_writes=0,automatic_retries=0,actual_formal_overrun='UNKNOWN')

create(HERE/'controls.json',encode(outcome))
print(make(HERE/'controls.json'),outcome['measurements'],sizes)
