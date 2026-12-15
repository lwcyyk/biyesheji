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

component_ref=checked(ROOT/'G2_V1396_R56_BOUND_FIXED_DIGEST_VIEW_V1'/'component.json','af222b1dc1a8708a104251e49f8b8155bbd88cd14a32907546d6308f08ae49d0')
component=doc(component_ref)
assert component['anchor']==ledger and component['scope']==scope96 and component['sites']==fixed
assert component['original']==frozen['checker'] and component['readers']==['H','L','W']
candidate96=read(component['source'])
for k in ('validate','canonical','unique','meter'):
    assert ast.dump(node(candidate96,k))==ast.dump(node(checker,k))
assert digest(compact(fixed))=='4c2cf8ea315a59f94e417af48df153e53906877fb101ae411cc5c06fc629b00f'
def load_verified(ref,name):
    mod=types.ModuleType(name)
    mod.__file__=ref['path']
    exec(compile(read(ref),mod.__file__,'exec',dont_inherit=True),mod.__dict__)
    return mod
packets={k:read(item) for k,item in frozen['prepared'].items()}

from contextlib import contextmanager
from copy import deepcopy
cases={}
def exercise(which,defect=''):
    lib=load_verified(component['source'],'_data_only')
    owned={'holder':{'pid':2,'created':'17'},'recipient':{'pid':3,'created':'21'}}
    control=compact(dict(schema='g2-r56-current-ab-data/1',fixture_only=True,eligible=False,role_starts=0,
           holder=owned['holder'],groups=groups,archives=frozen['prepared']))
    book=dict(schema='g2-v1396-data-digests/1',data_only=True,role=which,process=owned,batch=digest(control),fixed=deepcopy(fixed))
    targets=deepcopy(fixed)
    if defect=='swapped_role':book['role']='ROOT'
    if defect=='different_owner':book['process']=deepcopy(owned);book['process']['holder']['created']='19'
    if defect=='other_offer':book['batch']='0'*64
    if defect=='unknown_field':book['unbound']=0
    if defect=='not_control':book['data_only']=False
    if defect=='duplicate':targets[3]=targets[0];book['fixed']=targets
    if defect=='wrong_length':targets[1]['bytes']+=1;book['fixed']=targets
    if defect=='wrong_digest':targets[2]['sha256']='0'*64;book['fixed']=targets
    if defect=='missing':targets.pop();book['fixed']=targets
    if defect=='alias':targets[0]['path']=targets[0]['path'].upper();book['fixed']=targets
    if defect=='wrong_pin':targets[0]['identity']='0'*48;book['fixed']=targets
    proof=compact(book)
    pin='0'*64 if defect=='wrong_control' else digest(proof)
    seen=[];released=[];live=[];entered=[]
    class Model:
        def __init__(self,*args):
            self.live=0;self.maximum=2;self.ids=[];self.count=lib.meter()
        def packed(self,table,k,rows,ref,*,fixed=None):
            def opened(row):
                @contextmanager
                def once():
                    seen.append(row['path'])
                    item=(row['identity'],row['bytes'],1)
                    last=row['path']==targets[-1]['path']
                    if defect=='other_id'and last:item=('0'*48,item[1],1)
                    if defect=='second_link'and last:item=(item[0],item[1],2)
                    yield item
                    if defect=='close_failure' and last:raise ValueError('SIMULATED_RELEASE_ERROR')
                    self.ids.append(row['identity'])
                    released.append(row['path'])
                return once()
            raw=packets[k]
            if k=='B'and defect=='second_corrupt':
                raw=raw[:-1]+bytes((raw[-1]^1,))
            result=table.verify_only(k,rows,raw,ref['sha256'],opened,fixed=fixed)
            self.count.update(opened=len(rows)+1,closed=len(rows)+1,identity_calls=4*(len(rows)+1))
            return result
    lib.Window=Model
    def observe():
        live.append(len(seen))
        response=deepcopy(owned)
        if defect=='post_A' and len(live)==2 or defect=='final_receiver' and len(live)==4:
            response['recipient']['created']='22'
        return response
    def lookup(path,first):
        entered.append((path,first))
        if defect=='late_metadata' and not first and path==targets[-1]['path']:return (0,0,0,0,0)
        if defect=='missing_original' and first:raise FileNotFoundError('MISSING_INPUT')
        return (1,1,next(t['bytes']for t in targets if t['path']==path),2,1)
    window=lib.SourceBatch(which,lib,control,digest(control),0,None)
    observer=None;error=None;ret=None
    try:
        observer=lib.FixedDataSession(window,which,proof,owned,targets,pin,lookup)
        ret=observer.check_once(observe)
    except (ValueError,FileNotFoundError)as e:error=str(e)
    if observer is not None:
        try:observer.check_once(observe)
        except ValueError as e:assert str(e)=='FIXED_ONCE'
        else:raise AssertionError('double application')
        if error is not None:assert observer.state=='UNKNOWN_NO_RETRY' and not observer.counters and observer.inflight is None
    if defect:
        assert error is not None and ret is None
    else:
        assert ret['verified']==targets and ret['data_only'] and ret['formal_credit']==0
        assert observer.state=='COMPLETE_DATA_ONLY' and seen==released and len(seen)==79 and len(entered)==8
        assert live==[0,71,79,79]
    return dict(issue=error,entered_originals=len(seen),simulated_returns=len(released),fixed_metadata=len(entered),
                checks=live,result_returned=ret is not None,state=observer.state if observer else 'REFUSED_BEFORE_DATA')
response={'swapped_role':'FIXED_SCOPE','different_owner':'FIXED_IDENTITY','other_offer':'FIXED_SCOPE',
          'unknown_field':'FIXED_SCOPE','not_control':'FIXED_SCOPE','duplicate':'FIXED_ROWS','wrong_length':'FIXED_ROWS',
          'wrong_digest':'FIXED_ROWS','missing':'FIXED_ROWS','alias':'FIXED_ROWS','wrong_pin':'FIXED_ROWS',
          'wrong_control':'FIXED_CONFIGURATION','other_id':'ORIGINAL_BINDING','second_link':'ORIGINAL_BINDING',
          'close_failure':'SIMULATED_RELEASE_ERROR','second_corrupt':'TRANSPORT_DIGEST','post_A':'FIXED_PAIR_CHANGED',
          'final_receiver':'FIXED_PAIR_CHANGED','late_metadata':'FIXED_PATH_DRIFT','missing_original':'MISSING_INPUT'}
for role in component['readers']:
    cases[role]={'clean':exercise(role)}
    for case,reason in response.items():
        probe=exercise(role,case)
        assert probe['issue']==reason,(case,probe)
        cases[role][case]=probe
assert all(c['second_corrupt']['entered_originals']==71 and c['final_receiver']['entered_originals']==79 for c in cases.values())
record=dict(schema='g2-v1397-fixed-consumer-controls/1',state='DATA_ONLY_REAL_STREAMS_SIMULATED_METADATA_FAULTS',anchor=ledger,source=component_ref,
   checker=make(Path(__file__)),cases=cases,rejections=len(response)*3,role_starts=0,formal_R56_starts=0,protected_writes=0,
   formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,formal_credit=0,actual_formal_overrun='UNKNOWN')
dest=HERE/'negative.json';create(dest,encode(record))
print(make(dest),record['rejections'])
