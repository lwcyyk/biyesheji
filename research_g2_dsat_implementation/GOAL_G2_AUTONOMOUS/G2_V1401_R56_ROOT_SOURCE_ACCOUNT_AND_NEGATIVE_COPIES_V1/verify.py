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
ledger=checked(ROOT/"G2_V1395_PARTIAL_LEDGER_V1.json","98cad8de01622469facb31927fb02b782dc9ec4ccaa95f7588e73a61934b8128")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1395'
assert prior['acceptance']['sha256']=='407c9b3cbbcbdb925d3f5dcb28697a1b6687ee1697c7d30a80beace214e47c3d'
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

archive=acc('r56_V1386')
tree89=acc('r56_V1389');readback91=acc('r56_V1391');rates93=acc('r56_V1393')
prep=doc(archive['independent']);trial=doc(tree89['actual']);observed=doc(tree89['independent'])
frozen=doc(tree89['intake'])
rates=doc(rates93['account'])
site_review=doc(readback91['independent'])
assignment=doc(p72['inputs'])
groups=assignment['group_inputs']
checker=read(frozen['checker']).decode()
protocol=read(frozen['script']).decode()
issuer=read(doc(trial['intent'])['owner']).decode()
def node(src,key):return next(t for t in ast.parse(src).body if getattr(t,'name',None)==key)
def line(src,key):return ast.get_source_segment(src,node(src,key))
def compact(obj):return json.dumps(obj,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')
def ident(r):return {k:r[k] for k in ('path','identity','sha256','bytes')}
assert observed['anchor']['sha256']==doc(acc('thesis_V1394')['index'])['anchor']['sha256']
assert observed['source']==tree89['actual'] and not observed['ordinary_remaining'] and not trial['ordinary_remaining']
assert rates['active']==tree89['independent'] and rates['production_sensitivity']['if_catalogue_only']['margin']==-691784

import types,sys,time
def take(r):return {k:r[k]for k in ('path','bytes','identity','sha256')}
groupA=groups['A']
fixed=rates['sites']['H']['fixed_items']
assert len(fixed)==4 and sum(x['bytes']+1 for x in fixed)==365773 and len({x['identity']for x in fixed})==4
for k in ('ROOT','H','L','W'):
    present={t['path'] for t in catalogue['local'][k]}
    assert [x for x in groupA if x['path']not in present]==fixed
    assert fixed==rates['sites'][k]['fixed_items']
def literal(src,key):
    return ast.literal_eval(next(item.value for item in ast.parse(src).body if isinstance(item,ast.Assign)and getattr(item.targets[0],'id',None)==key))
def select(name):
    t,=[z for z in fixed if Path(z['path']).name==name]
    return t
expect={}
for key in ('DRIVER','RUNNER','SUPERVISOR'):
    assert literal(WH,key)==literal(W,key)
    t=select(Path(literal(W,key)).name)
    assert t['path']==literal(W,key) and t['sha256']==literal(WH,key+'_SHA')==literal(W,key+'_SHA')
    expect[t['path']]=t['sha256']
v=select('targeted_validator.py')
assert all(v[k]==files['targeted_validator.py'][k]for k in ('path','sha256','bytes'))
assert literal(WH,'VALIDATOR_SHA')==v['sha256']
expect[v['path']]=v['sha256']
assert set(expect)=={q['path']for q in fixed}
assert 'data = pinned(sources[name])' in WH and 'data = read_pin(sources[name])' in W
assert 'require(digest is None or hashlib.sha256(data).hexdigest() == digest' in WH
assert 'require(frozen_hash is None or hashlib.sha256(data).hexdigest() == frozen_hash' in W
assert 'protection.pin_source(reference)' in Rp
assert not any(t['path']==v['path']and t['sha256']!=v['sha256']for t in primary)
assert all(take(next(x for x in primary if x['path']==t['path']))==t for t in fixed)
assert frozen['checker']['sha256']=='9f854d9eeabada0e5079ff94ebd2a56e1529cdd3785166b8bcf43dbf16f733b5'
helper=win['helper'];caller=win['owner']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert caller['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
abi=files['g2_platform_abi.cp312-win_amd64.pyd']
assert abi['sha256']=='6958505a12a4ed288a32a346cf2ae9a437c72d8d1a1a69728e55e09e6da62079'
instrument=doc(doc(j['actual'])['spec'])['extractor']
assert instrument['sha256']=='919eec8caf1c5a70265ca3c93a5dfcd74daef26df3d4b582cf8aafae0fdab0d0'
scope96=checked(ROOT/'G2_V1396_R56_BOUND_FIXED_DIGEST_VIEW_V1'/'SCOPE.md','b02b5ce4bbadc7081513c50f215eb29c96f6d5a9f3c5c3ee5b1bbdcd90bec757')

ref99=checked(ROOT/'G2_V1399_R56_FIXED_SOURCE_LIVE_RECONCILIATION_V1'/'independent.json','b109a1de997d252838387b954e301d4cf99f10441a6f86661f0b1fe0ee9b928b')
result99=doc(ref99)
assert result99['anchor']==ledger and not result99['formal_credit'] and not result99['ordinary_remaining']
scope=checked(ROOT/'G2_V1400_R56_ROOT_RETAINED_SOURCE_COMPARISON_V1'/'SCOPE.md','df61360144c1bbe3c116d92ffb0ed43f14e7878b22490778d5fa3deb485d9d0c')
selected=[z for z in groupA if z in catalogue['local']['ROOT']]
assert len(selected)==67 and sum(v['bytes']+1 for v in selected)==1430049
assert [z for z in groupA if z not in selected]==fixed
assert all(ident(next(item for item in primary if item['path']==r['path']))==r for r in groupA)
assert p83['component']['sha256']=='6a45f495955952b44aa68a227b66ee0a9bd18cb1f95b9035041558b8fe07d970'
assert p83['caller']['sha256']=='258ba2b44a14e273919bea89b2f2ac7dca7670836cadd0b528f1bdf19402943a'
source_map={k:files[k+'.py'] for k in ('r56_descriptor','file_facade','process_facade','direct_sdk')}
rawsdk=code('direct_sdk')
assert 'api.source_end_identity(handle, before)' in rawsdk and 'if api.read(handle, 1) != b""'in rawsdk
assert not candidate['formal_loader_enabled']

p0=ROOT/'G2_V1400_R56_ROOT_RETAINED_SOURCE_COMPARISON_V1'
folder=p0/'actual'
rec=checked(folder/'outside.actual.json','036c2f39bffad3b20eca2c3111a8a4586ec28ff63560abe4503034db2b2a6500')
run=doc(rec);intent=doc(run['intent']);term=doc(run['terminal']);birth=doc(term['birth'])
state=doc(run['joint'])
cfg=doc(birth['request']['cfg'])
first,last=[json.loads(l)for l in read(term['stdout']).splitlines()]

from collections import Counter
from copy import deepcopy
from contextlib import contextmanager
import zlib
assert run['state']=='ROOT_CATALOGUE_GROUP_AND_INDEPENDENT_RETAINED_READ_ONLY'
assert intent['anchor']==run['anchor']==ledger and intent['scope']==scope and intent['prior']==ref99
assert intent['caller']['sha256']=='8cd8220929b2223816df81c610544bbb4c162f891980a25f685ffffff087a923'
assert intent['reader']['sha256']=='0fd8a68ca31fc2fdde143d36972295516cfe3731bee52653eb0800d23530eb50'
assert not any(run[k]for k in ('formal_credit','formal_dispatch_allowed','protected_writes','ordinary_remaining','role_starts','formal_native_starts','formal_R56_starts','automatic_retries'))
assert term['exit']==0 and not term['late'] and term['closed'] and term['eof']=={'stdout':True,'stderr':True} and not read(term['stderr'])
assert birth['original']=={**term['original'],'exited':'0'}==state['observation']
assert int(term['original']['exited'])>int(term['original']['created']) and birth['request']==last['request']
assert last['confirm']==state['answer'] and first==state['ready'] and first['held']==67 and state['retained']==124
assert first['parent']==intent['holder']['pid']==last['confirm']['parent']==birth['request']['parent']
assert first['pid']==last['confirm']['pid']==term['original']['pid']==birth['request']['pid']
assert intent['begin']<run['ready']<birth['at']<=last['first_ns']<first['at']<last['confirm']['at']<last['finished']<=term['at']<run['last_identity']<=run['end']<intent['end']
assert cfg['source_batch']==frozen['checker'] and cfg['archive']==frozen['prepared']['A'] and cfg['selected']==selected
assert cfg['tools']==source_map and cfg['abi']==abi and not cfg['approved']and cfg['data_only'] and cfg['A']==groupA
entries=doc(run['originals'])
assert len(entries)==len({t['identity'] for t in entries})==run['held']==run['closed']==124
held={v['path']:v for v in entries}
for z in entries:
    path=Path(z['path']);raw=path.read_bytes()
    assert len(raw)==z['bytes'] and digest(raw)==z['sha256'] and path.stat().st_nlink==z['links'] and path.resolve()==path
    assert z['body_and_EOF_requested']==len(raw)+1
assert [take(t) for t in entries[:114]]==[take(t)for t in primary]
for v in [*source_map.values(),abi,intent['caller'],intent['reader'],scope,cfg['archive'],cfg['source_batch'],intent['prior'],helper,caller]:
    assert all(held[v['path']][k]==v[k] for k in ('path','bytes','sha256'))
assert all(take(held[x['path']])==x and held[x['path']]['links']==1 for x in groupA)
assert {z['path']for z in groupA}=={z['path']for z in selected+fixed}
assert len(last['compared'])==67 and last['held_end']==[z['identity']for z in selected]
assert last['observed_ids']==[z['identity']for z in groupA]
assert first['commitment']==last['confirm']['commitment']==digest(compact(dict(group=last['group_profile'],identities=last['observed_ids'],held=last['held_end'])))
assert last['states']==['OWNED']*67+['OWNED','CLOSED']*67+['CLOSED']*67
assert not last['live'] and last['direct_peak']==68 and last['group_peak']==2
assert run['grouped']==last['group_reads']==417723 and last['group_calls']==851
assert last['grouped']==doc(trial['reports']['ROOT.actual.json'])['group_receipt']['part']['A']['counts']
assert last['group_profile']==doc(trial['reports']['ROOT.actual.json'])['group_receipt']['part']['A']['stats']
assert last['group_profile']==first['profile']
assert first['headers']==last['initial_end']==469
initial=[];after_group=[];independent=[];repeat=[]
for row,obs in zip(selected,last['compared'],strict=True):
    assert take(obs)==row
    prefix=[['CreateFileW',0]]
    identity=[['file_identity',24],['file_standard',24],['file_attributes',8],
              ['file_final_path',2*(len(row['path'].encode('utf-16-le'))//2+5)]]
    end=[['source_end_file_id',24],['source_end_file_standard',24]]
    body=[['ReadFile',min(65536,row['bytes']-k)] for k in range(0,row['bytes'],65536)]+[['ReadFile',1]]
    full=prefix+identity+body+end+[['CloseHandle',0]]
    assert obs['calls']==len(full) and obs['from_call']==469+len(independent)
    assert last['charges'][obs['from_call']:obs['end']]==full
    initial+=prefix+identity
    after_group+=end
    independent+=full
    repeat+=identity+end
initial+=after_group
calls=initial+independent+repeat+[['CloseHandle',0]]*67
assert calls==last['charges'] and len(calls)==run['direct_calls']==last['direct_calls']==1613
def price(ops):return sum(t[1]for t in ops)
assert price(calls)==last['direct_read_bytes']==run['paired']
assert last['full_read_end']==len(initial+independent)and last['last_check']==len(initial+independent+repeat)
assert len(independent)==675 and price(independent)==1448407
assert sum(n for label,n in independent if label=='ReadFile')==1430049
assert price(initial)==price(repeat)==18358
assert price(independent)-price(initial)-last['group_reads']==1012326
assert last['group_calls']+len(calls)<4096 and price(calls)+last['group_reads']<4194304
raw_group=read(cfg['archive'])
def current_verifier():
    table=types.ModuleType('_decoder_only')
    table.__file__=frozen['checker']['path']
    exec(compile(read(frozen['checker']),table.__file__,'exec',dont_inherit=True),table.__dict__)
    return table
codec=current_verifier()
def memory(scope,rows,data):
    position=[]
    @contextmanager
    def simulated(row):
        line=held[row['path']]
        instance=(line['identity'],line['bytes'],line['links'])
        if row['path']==selected[-1]['path']:
            if scope=='wrong_identity':instance=('0'*48,line['bytes'],1)
            if scope=='link_count':instance=(line['identity'],line['bytes'],2)
        position.append(row['identity'])
        yield instance
        if scope=='terminal_error'and row['path']==selected[-1]['path']:
            raise ValueError('END_OBSERVATION_MISSING')
    try:
        status=codec.verify_only('A',rows,data,digest(data),simulated)
    except ValueError as exc:
        return dict(issue=str(exc),positions=len(position))
    assert status==last['group_profile']
    return dict(issue=None,positions=len(position))
assert memory('intact',groupA,raw_group)==dict(issue=None,positions=71)
altered=deepcopy(groupA)
altered[0],altered[1]=altered[1],altered[0]
tests={}
for name,items,packet,answer in [('truncated',groupA,raw_group[:-1],'PREMATURE_END'),('suffix',groupA,raw_group+b'1','TRAILING_DATA'),
   ('wrong_identity',groupA,raw_group,'ORIGINAL_BINDING'),('link_count',groupA,raw_group,'ORIGINAL_BINDING'),
   ('terminal_error',groupA,raw_group,'END_OBSERVATION_MISSING'),('missing',groupA[:-1],raw_group,'FILE_COUNT'),('order',altered,raw_group,'ORDER_OR_ALIAS')]:
    tests[name]=memory(name,items,packet)
    assert tests[name]['issue']==answer,(name,tests[name])
assert tests['terminal_error']['positions']>50
print(tests)

inventory=[make(x) for x in sorted(folder.iterdir())]
assert len(inventory)==9
summary=result99['projection']
sensitivity=dict(h_l_w_replacement_only=summary['projected_replacement'],
   additional_terminal_identity=price(repeat),paired_root_fixed_charge_unchanged=rates['sites']['ROOT']['excluded_fixed'],
   if_prior_controls_fallback_and_extra_check=summary['if_add_controls']+summary['inherited_fallback']+price(repeat),
   room_with_those_terms=summary['if_add_controls_and_fallback_room']-price(repeat),
   if_full_independent_ROOT_also_required=summary['if_ROOT_also_keeps_catalogue']+price(repeat))
assert sensitivity['room_with_those_terms']==89193
record=dict(schema='g2-v1401-retained-67/1',anchor=ledger,state='REAL_SDK_READBACK_AND_GROUP_IDENTITY_MATCHED_DATA_ONLY',
    scope=scope,verifier=make(Path(__file__)),caller=intent['caller'],component=intent['reader'],prep=make(p0/'prepare.py'),
    subject=rec,earlier=ref99,source_programs=source_map,older=tree89['independent'],raw=term['stdout'],
    underlying=run['originals'],inventory=inventory,terminal=run['terminal'],original=term['original'],exit=term['exit'],eof=term['eof'],
    held=run['held'],closed=run['closed'],source_positions=len(selected),initial=first,paired=state,
    costs=dict(group=last['group_reads'],same_identity_before_and_at_end=price(initial),full_direct=price(independent),
      direct_content=1430049,extra_terminal=price(repeat),selected_saving=price(independent)-price(initial)-last['group_reads'],
      additional_check_included=price(independent)-price(initial)-last['group_reads']-price(repeat),
      combined_data_calls=last['group_calls']+len(calls),combined_data_requests=price(calls)+last['group_reads'],
      SDK_peak=last['direct_peak'],combined_content_peak=67+last['group_peak'],terminal_pending=last['live']),
    static_variations=tests,projected=sensitivity,ordinary_remaining=0,formal_credit=0,formal_native_starts=0,
    formal_native_remaining=1,formal_R56_starts=0,protected_writes=0,role_starts=0,automatic_retries=0,formal_dispatch_allowed=False,
    actual_formal_overrun='UNKNOWN',
    limits=['Unprivileged validation of a concrete retained data set. Neither the admin-protected descriptor/ordinary-access checks nor deployment were run.',
            'Group and baseline were both paid in this comparison. No physical position was skipped. File EOF at the direct receiver was only examined on the separate baseline handles. The held file set has exact length and final-identity observations.',
            'The previous role model already includes the grouped payload and SDK identity observations. Only the extra final identity pass is added to it. Do not subtract stream savings from it again.',
            'The additional probes use copied metadata or in-memory inputs. No equivalence credit is posted to production.'])
dest=HERE/'independent.json';create(dest,encode(record))
print(make(dest),record['costs'],sensitivity)
