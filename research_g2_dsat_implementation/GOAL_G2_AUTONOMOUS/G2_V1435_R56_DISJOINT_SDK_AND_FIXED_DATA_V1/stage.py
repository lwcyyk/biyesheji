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
ledger=checked(ROOT/"G2_V1425_PARTIAL_LEDGER_V1.json","579f7bd639f31ef5a26dc1bf467ac34073648d61a9e109484f5b144c2f09a950")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1425'
assert prior['acceptance']['sha256']=='45562d5d119bc21bdcf63cacc82c27b539a3a0b9ea222f8b8db908c5790236d0'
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

v1399=acc('r56_V1398')
v1401=acc('r56_V1400')
v1393=acc('r56_V1393')

state=doc(v1401['independent'])
sources=state['source_programs']
tree89=acc('r56_V1389')
trial=doc(tree89['actual'])
observed=doc(tree89['independent'])
current=doc(v1393['account'])
cfg=json.loads(at(1400,'actual/config.json'))
sdk=read(sources['direct_sdk']).decode()
facade=read(sources['file_facade']).decode()
header=read(cfg['source_batch']).decode()

from collections import Counter
audit27=checked(d(1427)/'independent.json','499d6d1cf26580fed92d2c81d686c27a88bb778ee2023add7436845a3cad83bc')
r27=doc(audit27)
m28=checked(d(1428)/'actual/outside.actual.json','56c1ce2e5118ef7cd8b4f31c6d247a5e2fc65308d1a07ec5ff6d6ab07755b347')
o=doc(m28)
t=doc(o['terminal'])
intent=doc(o['intent'])
birth=doc(t['birth'])
joint=doc(o['joint'])
offer,obs=map(json.loads,read(t['stdout']).splitlines())
data=doc(obs['request']['cfg'])
held=doc(o['originals'])
pts=list(zip(data['selected'],obs['compared'],strict=True))
staged=d(1337)/'STAGED'

buildref=acc('r56_V1336')['candidate']
build=doc(buildref)
profile_ref=acc("r56_V1378")['catalogue']
prof=doc(profile_ref)
target=Path(build['files'][0]['future_path']).parent

m29=checked(d(1429)/'classified.json','0c94375bb9cb464240ea81dfac14ca298a2f396734b134402d8fff0fe7ba16ee')
r29=doc(m29)
assert r29['actual']==m28 and r29['previous']==audit27
seed=doc(current['seed'])
reader_term=doc(seed['prior_slot_proof'])
rootpath=staged/'root_provider.py'

m30=checked(d(1430)/'actual/outside.actual.json','242cc99c6192120948c4e431a010d8f87c15371afa3ba49c16883bfd0c0664ff')
out=doc(m30)
term=doc(out['terminal'])
intro=doc(out['intent'])
when=doc(term['birth'])
handshake=doc(out['joint'])
offer2,sites=map(json.loads,read(term['stdout']).splitlines())
config=doc(sites['request']['cfg'])
parts=sites['entries']
priorTree=acc('r56_V1310')
priorSite=acc('r56_V1336')

m31=checked(d(1431)/'reconciliation.json','42172a4fff8a41429869fbdec88983fb5c75d836bf1c1e37368197d1642edadc')
r31=doc(m31)
assert r31['source']==m30 and r31['anchor']==ledger and r31['incremental_requests']==374298
core=config['core']

m32=checked(d(1432)/'profile.json','8607a0aa28016db3a05784026d8ea3447ca0dffb5931f3cc6a26decc62d11e6d')
r32=doc(m32)
m33=checked(d(1433)/'actual/outside.actual.json','2e42073dcd25662ee47e2046130f35a7e27553f607b221455acb4b5b6bfc9126')
r33=doc(m33)
frozen=doc(r33['intent'])
bundle=doc(r33['config'])
active=doc(r33['common'])
pins=doc(r33['held_records'])
channel={k:doc(t)for k,t in r33['terminals'].items()}
answers={k:json.loads(read(t['stdout']).splitlines()[1]) for k,t in channel.items()}

m34=checked(d(1434)/'independent.json','26e09d3ef0b2b19e2f9541ce692be712c0a952f3ba0c765356b505d8ab2d414f')
r34=doc(m34)
assert r34['source']==m33 and r34['setup']==m32
q99=doc(v1399['independent'])
fix=doc(q99['component'])
prior_negative=doc(q99['errors'])
testsrc=read(prior_negative['checker']).decode()
fixedsource=read(fix['source']).decode()
sdk_source=read(r32['reader']).decode()
ab=doc(q99['actual'])['config']
control=read(ab)
ab_data=json.loads(control)
import types
def sandbox(src):
 m=types.ModuleType('_ordinary_comparison')
 exec(compile(src,'<candidate-data>','exec'),m.__dict__)
 return m

import difflib,zlib
from contextlib import contextmanager
from copy import deepcopy
scope=checked(HERE/'SCOPE.md','3feedeef110212c4e36e2e0181d3f1341e0e04d56d03bd976f4b3141d9bda19e')
base=sandbox(fixedsource)
old=sandbox(sdk_source)
assert set(base.PROFILES)=={'A','B'} and set(old.PROFILES)=={'A','B','C'}
assert base.SourceBatch('H',base,control,digest(control),0,None).state=='CREATED'
def refused(label,call):
    try:call()
    except ValueError as err:
        assert str(err)==label,(str(err),label)
        return str(err)
    raise AssertionError('missing refusal: '+label)
mismatch=refused('GROUP_NAMES',lambda:old.SourceBatch('H',old,control,digest(control),0,None))
def change(s,x,y):
    assert s.count(x)==1,x
    return s.replace(x,y)
candidate=change(fixedsource,'''def validate(group,rows):
    need(group in PROFILES,'PROFILE')
    COUNT,TOTAL,MAX_ITEM,MAX_STREAM,CORPUS=PROFILES[group]''','''def validate(group,rows):
    need(group in PROFILES,'PROFILE')
    _check_rows(rows,PROFILES[group])

def _check_rows(rows,profile):
    COUNT,TOTAL,MAX_ITEM,MAX_STREAM,CORPUS=profile''')
adapter='''
# Separate endpoint. Never extend the A/B membership or archive table.
_SDK_PROFILE='''+repr(old.PROFILES['C'])+'''
_SDK_DIGEST='''+repr(old.SDK_DIGEST)+'''

def sdk_data(rows,packed,check_original):
    _check_rows(rows,_SDK_PROFILE)
    blocks=[]
    stats=_decode('C',rows,packed,_SDK_DIGEST,check_original,_SDK_PROFILE,None,blocks)
    raw=b''.join(blocks)
    need(len(raw)==_SDK_PROFILE[1] and sha256(raw).hexdigest()==rows[0]['sha256'],'RETURN_BODY')
    return raw,stats

def _decode(group,rows,packed,expected,check_original,profile,fixed,blocks):
    COUNT,TOTAL,MAX_ITEM,MAX_STREAM,CORPUS=profile
'''
candidate=change(candidate,'''    validate(group,rows)
    COUNT,TOTAL,MAX_ITEM,MAX_STREAM,CORPUS=PROFILES[group]
''','''    validate(group,rows)
    return _decode(group,rows,packed,expected,check_original,PROFILES[group],fixed,None)
'''+adapter)
candidate=change(candidate,'                h.update(data)\n','                h.update(data)\n                if blocks is not None:blocks.append(data)\n')
assert ast.parse(candidate,feature_version=(3,12))
merged=sandbox(candidate)
assert merged.PROFILES==base.PROFILES and merged.MEMBERS==base.MEMBERS and merged.EXPECTED_DIGEST==base.EXPECTED_DIGEST
for obj in ['Window','SourceBatch','FixedDataSession','unique','live_pair']:
    assert ast.dump(pick(ast.parse(candidate),obj))==ast.dump(pick(ast.parse(fixedsource),obj))
assert old.SDK_DIGEST==merged._SDK_DIGEST==r32['stream']['sha256']
assert merged._SDK_PROFILE==old.PROFILES['C']
assert merged.SourceBatch('H',merged,control,digest(control),0,None).state=='CREATED'
def compact(x):return json.dumps(x,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')
fixed=ab_data['fixed'];groups=ab_data['groups']
packets={k:read(item) for k,item in ab_data['archives'].items()}
assert len(fixed)==4 and set(packets)=={'A','B'}
assert all(merged.EXPECTED_DIGEST[k]==digest(v)for k,v in packets.items())
def model():
    def isolate(row,name):return sandbox(candidate)
    ns=dict(component={'source':'data only','readers':fix['readers']},load_verified=isolate,
        contextmanager=contextmanager,compact=compact,digest=digest,groups=groups,
        frozen={'prepared':ab_data['archives']},fixed=fixed,packets=packets,deepcopy=deepcopy,cases={})
    subset=testsrc[testsrc.index('def exercise(which,'):testsrc.index('record=dict(schema=')]
    exec(compile(subset,'<historical-fault-set-on-merged-reader>','exec'),ns)
    return ns['cases']
ab_controls=model()
assert ab_controls==prior_negative['cases']
raw=read(core);encoded=read(r32['stream'])
@contextmanager
def original(row):
    yield row['identity'],row['bytes'],1
def digest_control(mod,name,rows,packet,check):
    return mod._decode('C',rows,packet,digest(packet),check,mod._SDK_PROFILE,None,[])
verify,stats=merged.sdk_data([core],encoded,original)
assert verify==raw and stats==r32['decode']
checks={}
for key,val in [('path',str(Path(core['path']).with_name('sdk.other.py'))),('identity','0'*48),('sha256','0'*64),('bytes',len(raw)-1)]:
    checks[key]=refused('LOCKED_CORPUS',lambda:merged.sdk_data([{**core,key:val}],encoded,original))
for label,rows in [('missing',[]),('duplicate',[core,core])]:
    checks[label]=refused('FILE_COUNT',lambda:merged.sdk_data(rows,encoded,original))
for field,val in [('id',('0'*48,len(raw),1)),('size',(core['identity'],len(raw)-1,1)),('link',(core['identity'],len(raw),2))]:
    @contextmanager
    def wrong(row):yield val
    checks['original_'+field]=refused('ORIGINAL_BINDING',lambda:merged.sdk_data([core],encoded,wrong))
for name,bad in [('truncate',encoded[:-1]),('suffix',encoded+b'x'),('flip',bytes([encoded[0]^1])+encoded[1:])]:
    checks[name]=refused('TRANSPORT_DIGEST',lambda:merged.sdk_data([core],bad,original))
for label,body,reason in [('extra',zlib.compress(raw+b'x',9),'EXTRA_PLAINTEXT'),
        ('trailing',encoded+b'x','TRAILING_DATA'),('cut',encoded[:-1],'PREMATURE_END'),
        ('wrong_content',zlib.compress(bytes([raw[0]^1])+raw[1:],9),'FILE_DIGEST')]:
    checks['inner_'+label]=refused(reason,lambda:digest_control(merged,label,[core],body,original))
assert checks==r32['refusals']

negative={}
foreign=deepcopy(ab_data)
foreign['groups']['C']=[core];foreign['archives']['C']=r32['stream']
invalid=compact(foreign)
negative['third_group_in_AB']=refused('GROUP_NAMES',lambda:merged.SourceBatch('H',merged,invalid,digest(invalid),0,None))
negative['separate_as_AB']=refused('PROFILE',lambda:merged.verify_only('C',[core],encoded,digest(encoded),original))
negative['AB_as_separate']=refused('FILE_COUNT',lambda:merged.sdk_data(groups['A'],packets['A'],original))
negative['A_bytes_for_C']=refused('TRANSPORT_WIDTH',lambda:merged.sdk_data([core],packets['A'],original))
negative['C_bytes_for_B']=refused('TRANSPORT_DIGEST',lambda:merged.verify_only('B',groups['B'],encoded,merged.EXPECTED_DIGEST['B'],original))
seen=[]
@contextmanager
def nested(row):
    if not seen:
        seen.append('start_C')
        assert merged.sdk_data([core],encoded,original)==(raw,stats)
        seen.append('end_C')
    yield row['identity'],row['bytes'],1
for g in ('A','B'):
    prior_stats=base.verify_only(g,groups[g],packets[g],base.EXPECTED_DIGEST[g],original)
    assert merged.verify_only(g,groups[g],packets[g],merged.EXPECTED_DIGEST[g],nested)==prior_stats
    assert merged.sdk_data([core],encoded,original)==(raw,stats)
    seen.append(g)
assert seen==['start_C','end_C','A','B']
@contextmanager
def interleave_failure(row):
    refused('TRANSPORT_DIGEST',lambda:merged.sdk_data([core],encoded[:-1],original))
    yield row['identity'],row['bytes'],1
assert merged.verify_only('B',groups['B'],packets['B'],merged.EXPECTED_DIGEST['B'],interleave_failure)==prior_stats
assert merged.PROFILES==base.PROFILES and merged.MEMBERS==base.MEMBERS
size=len(candidate.encode())
base_size=len(fixedsource.encode())
delta=size-base_size
old=r34['selected_additional']['four_program_requests']
assert old==4*(len(sdk_source.encode())+1)==52804
additional=5*delta
assert 0<additional<old
save=old-additional
price={}
for k,prior_value in r34['scenarios'].items():
    newer=prior_value['with_selected_handshake_requests']-save
    price[k]=dict(previous=prior_value['with_selected_handshake_requests'],if_together=newer,
        margin=33554432-newer,if_three_direct_retained=newer+r34['charges']['direct_constructor_reads'],
        if_descriptor_sensitivity=newer+ r31['scenarios'][k]['if_first_read_exact_on_qualified_metadata']-r31['scenarios'][k]['with_two_SDK_reads'])
assert price['hypothetical_grouped_endpoint']['margin']>0

diff=''.join(difflib.unified_diff(fixedsource.splitlines(True),candidate.splitlines(True),fromfile='fixed_source_view.py',tofile='combined_data_view.py'))
create(HERE/'combined_data_view.py',candidate.encode())
create(HERE/'separate_data.patch',diff.encode())
result=dict(schema='g2-r56-v1435-disjoint-consumers-one-decoder/1',anchor=ledger,scope=scope,
    program=make(Path(__file__)),source=make(HERE/'combined_data_view.py'),diff=make(HERE/'separate_data.patch'),
    operational_source_unchanged=buildref,prior=m34,control=ab,former_component=q99['component'],
    previous_tests=q99['errors'],earlier_program=fix['source'],sdk_program=r32['reader'],existing_AB_mismatch_in_C_module=mismatch,
    state='IN_MEMORY_CHECKED_SHARED_DECODER_DATA_ONLY',AB=ab_controls,SDK=checks,interfaces=negative,interleaved=seen,
    baseline_bytes=base_size,candidate_bytes=size,extra_bytes=delta,former_four_requests=old,
    new_five_deltas=additional,sensitivity_delta=save,pricing=price,limits=[
      'Unpublished, data-only in-memory proof against prior real bytes. Same test inputs and error conditions as before on the new program, no restart of any historical process.',
      'The byte accounting keeps the previous AB verification program once per position. An extra 860 bytes in five charged source reads replaces the four full independent SDK helper reads. No other slot or policy check removed.',
      'No credit for production. A new source means an independently rebound loader and full entrance proof. The data flow does not replace file permissions, grant conditions, runtime code or endpoint confirmation.'],
    formal_approved_resources=a['formal_approved_resources'],formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,role_starts=0,
    protected_writes=0,formal_credit=0,automatic_retries=0,formal_dispatch_allowed=False,actual_formal_overrun='UNKNOWN')
assert delta==860 and save==48504 and len(negative)==5
create(HERE/'combined.json',encode(result))
print(make(HERE/'combined.json'),result['source'])
