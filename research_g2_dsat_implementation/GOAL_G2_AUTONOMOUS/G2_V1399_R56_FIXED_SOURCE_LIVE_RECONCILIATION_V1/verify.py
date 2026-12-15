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

negative_ref=checked(ROOT/'G2_V1397_R56_FIXED_SITES_FAILURE_CONTROLS_V1'/'negative.json','5bdffd9782eb932206813f9d86ff0732cdab34af6a766b25f78a1d6300fc5fc1')
assert doc(negative_ref)['source']==component_ref and doc(negative_ref)['rejections']==60
first_parent=read(p72['owner']).decode()
first_reader=read(p72['reader']).decode()
assert p72['owner']['sha256']=='42d39dbfa82f55bcc017c80026e067ce8bed52b94fd034f2f0278d414f592507'
assert p72['reader']['sha256']=='3502eae76e7ef41c97010282b9d32d990ced7330a6f1f9a5c454c802a1f2abb9'

exp=ROOT/'G2_V1398_R56_THREE_FIXED_READERS_WINDOW_V1'
site=exp/'actual'
ref98=checked(site/'outside.actual.json','bb7159d82ca3b200e506c5cd98ee7f96478e82abf0bea3aaeee520e8adebc300')
result=doc(ref98)
intent=doc(result['intent']);plan=doc(intent['frozen'])
control=doc(result['config']);common=doc(result['common']);owned=doc(result['originals'])
def answers(k):
    t=doc(result['terminals'][k])
    b=doc(t['birth'])
    first,last=read(t['stdout']).splitlines()
    return b,t,json.loads(first),json.loads(last)

import zlib
assert result['anchor']==ledger==intent['anchor']==plan['anchor']
assert intent['owner']['sha256']=='e17e79e05e65a611bc5267d5c783091d4b6615b1b10ff6e45d04cd3aa5032918'
names_ref=checked(exp/'checked_names.json','cd6f389c96ddcfcaed35dfc68c36c280944dde7b2bddc4fb3930478099bcd758')
name_check=doc(names_ref)
assert name_check['before_launch'] and not name_check['ordinary_launches'] and name_check['revised']==intent['owner']
assert read(name_check['before']).replace(b"method(read(win['owner']),k)",b"node(read(win['owner']),k)").replace(b'return subset(bill)',b'return ident(bill)')==read(intent['owner'])
assert result['state']=='THREE_PAIRED_FIXED_READERS_TERMINAL'
assert not any(result[k]for k in ('ordinary_remaining','role_starts','automatic_retries','formal_R56_starts','formal_R47_starts','formal_native_starts','protected_writes','formal_dispatch_allowed'))
assert result['formal_native_remaining']==1 and not plan['approved'] and plan['roles']==['H','L','W']
assert plan['reader']==control['reader'] and plan['component']==component_ref and plan['negative']==negative_ref
assert plan['checker']==control['checker']==component['source']
assert control['fixed']==fixed and control['groups']==groups and control['archives']==frozen['prepared'] and not control['eligible']
assert control['expected']==expect and control['holder']==intent['holder'] and control['fixture_only']
assert len(owned)==len({t['identity'] for t in owned})==result['held']==result['released']==common['checked']==129
assert intent['begin']<result['ready']<common['begin']<common['end']<result['final_recheck']<result['closed_at']<intent['end']
by_path={t['path']:t for t in owned}
for t in owned:
    p=Path(t['path'])
    b=p.read_bytes()
    assert p.resolve()==p and p.stat().st_nlink==t['links'] and len(b)==t['bytes'] and digest(b)==t['sha256']
    assert t['body_and_EOF_requested']==len(b)+1
assert all(take(by_path[r['path']])==take(r)for r in primary)
for item in [*control['archives'].values(),*fixed]:
    assert take(by_path[item['path']])==item and by_path[item['path']]['links']==1
for item in [plan['checker'],plan['reader'],control['extractor'],control['host'],control['validator'],control['abi'],intent['owner'],intent['frozen'],result['config']]:
    assert all(item[k]==by_path[item['path']][k] for k in ('path','bytes','sha256'))
for tag,data in groups.items():
    pack=read(control['archives'][tag]);z=zlib.decompressobj()
    blob=z.decompress(pack,2097152)
    assert z.eof and not z.unconsumed_tail and not z.unused_data and blob==b''.join(read(v)for v in data)
assert len(set(q['path']for q in fixed))==4 and len(set(q['identity']for q in fixed))==4
for r in fixed:assert digest(read(r))==expect[r['path']]==r['sha256']
role_data={}
members=[];by_mode={};sum_baseline=sum_local=sum_wire=0
for role in plan['roles']:
    b,t,ready,final=answers(role)
    assert t['exit']==0 and t['closed'] and t['at']<intent['end'] and 'cutoff'not in result and 'terminal_cutoff' not in result and not list(site.glob('*cutoff*.json')) and t['eof']=={'stdout':True,'stderr':True} and not read(t['stderr'])
    assert b['original']=={**t['original'],'exited':'0'} and int(t['original']['exited'])>int(t['original']['created'])
    process=final['process']
    assert process==b['request']['process']==ready['process'] and process['holder']==intent['holder']
    assert t['original']=={**process['recipient'],'exited':t['original']['exited']}
    assert common['holders'][role]['original']==b['original']
    assert common['begin']<=common['holders'][role]['at']<=common['end']
    members.append(t['original']['pid'])
    ticket=digest(compact([role,result['config']['sha256'],process,intent['end']]))
    assert ready['ticket']==ticket==final['ticket']==b['request']['ticket']
    fixed_payload=compact(dict(schema='g2-v1396-data-digests/1',role=role,data_only=True,process=process,
                  batch=result['config']['sha256'],fixed=fixed))
    sum_wire+=len(fixed_payload)
    body=final['evidence']
    assert body['channel']==b['request']['fixed_pin']==digest(fixed_payload)
    assert body['verified']==fixed and body['process']==process and body['role']==role and not body['formal_credit']
    assert ready==common['ready'][role] and final['release']==common['release'][role]
    assert final['release']['members']=={k:v['proof']for k,v in common['ready'].items()}
    assert ready['proof']==digest(compact(dict(role=role,parts=final['parts'],ticket=ticket,fixed_pin=body['channel'])))
    assert body['proof']==digest(compact(dict(role=role,control=result['config']['sha256'],process=process,parts=final['parts'])))
    assert body['last']==plan['ordered_identity_sha256'][role]==final['body_identity_order']
    assert final['status']=='DATA_VERIFIED_ONLY' and final['data_only'] and not final['formal_dispatched']
    assert final['original_first']==(role!='L')
    assert result['inputs'][role]==len(compact(b['request']))+1 and result['release'][role]==len(compact(final['release']))+1
    pairs=final['pair_checks'];activity=final['timeline']
    assert len(pairs)==4 and all(item['process']==process for item in pairs)
    assert b['at']<=pairs[0]['at']<pairs[1]['at']<pairs[2]['at']<=ready['at']<=common['begin']<common['end']<=pairs[-1]['at']<=final['at']<=t['at']<=result['final_recheck']
    assert len(activity)==8 and all(pairs[0]['at']<=item['at']<=pairs[1]['at']for item in activity)
    assert [(x['path'],x['first'])for x in activity]==[(row['path'],flag)for row in fixed for flag in (True,False)]
    expected_steps=[]
    for old,row in zip(final['baseline'],fixed,strict=True):
        p=Path(row['path'])
        assert all(old[k]==row[k]for k in ('path','bytes','sha256'))
        assert old['requests']==old['bytes']+1 and old['calls']==len(p.parts)+5
        expected_steps+=[('lstat',str(h))for h in reversed((p,*p.parents))]
        expected_steps+=[('stat',str(p)),('stat',str(p))]
    assert [(s['site'],s['path'])for s in final['guard_calls']]==expected_steps and all(s['ok'] for s in final['guard_calls'])
    a0=final['baseline_counters'];a1=final['additional_counters']
    assert a0['calls']==42 and a0['read_bytes']==365773 and a1['calls']==30 and a1['read_bytes']==0
    sum_baseline+=a0['read_bytes'];sum_local+=a1['read_bytes']
    assert set(final['parts'])=={'A','B'}
    for k,item in final['parts'].items():
        old=doc(trial['reports'][role+'.actual.json'])['group_receipt']['part'][k]
        assert item==old and item['max']==2 and item['stats']['stream_end']
    pair=final['parts']
    grouped=sum(v['counts']['body_requests']+v['counts']['metadata']for v in pair.values())
    role_data[role]=dict(terminal=result['terminals'][role],original=t['original'],exit=t['exit'],eof=t['eof'],
        checks=len(pairs),baseline_first=final['original_first'],baseline=a0,at_group=a1,group_requests=grouped,
        issuer_expected=body['channel'],observed=body['verified'],per_position=final['baseline'],peak=common['holders'][role]['peak'])
assert len(set(members))==3 and max(int(q['original']['created']) for q in role_data.values())<min(int(q['original']['exited']) for q in role_data.values())
assert sum_baseline-sum_local==1097319
print('overlap',common['end']-common['begin'],sum_wire,result['config']['bytes'])

# Observed increments are kept separate from full group costs and any future deployment.
gross=sum_baseline-sum_local
prior=rates['production_sensitivity']['if_catalogue_only']
post=prior['selected']-gross
cap=33554432
delta_code=len(candidate96)-len(read(component['original']))
assert delta_code==5074
sensitivity=dict(previous_if_catalogue_only=prior['selected'],gross_body_difference=gross,ROOT_fixed_extra_credit=0,
   projected_replacement=post,partial_room=cap-post,component_delta_if_five_copies=5*delta_code,
   additional_if_four_config_reads=4*(result['config']['bytes']+1),additional_if_transfer_three_full_views=sum_wire+3,
   inherited_fallback=168960,formal_credit=0)
hypothetical=post+5*delta_code+4*(result['config']['bytes']+1)+sum_wire+3
sensitivity.update(if_add_controls=hypothetical,if_add_controls_room=cap-hypothetical,
   if_add_controls_and_fallback_room=cap-hypothetical-168960,
   if_ROOT_also_keeps_catalogue=post+rates['sites']['ROOT']['grouped_ordinary'],
   without_ROOT_catalogue_gap=post+rates['sites']['ROOT']['grouped_ordinary']-cap)
assert cap-post==405535 and sensitivity['without_ROOT_catalogue_gap']==1024514
assert post==rates['production_sensitivity']['if_all_positions']['selected']+rates['sites']['ROOT']['excluded_fixed']
support={
  'held_primary_archives_and_controls':sum(r['body_and_EOF_requested']for r in owned),
  'three_group_readers':sum(x['group_requests']for x in role_data.values()),
  'physical_baseline':sum_baseline,'additional_at_covered_lookups':sum_local,
  'observed_support_inputs':sum(volume['bytes']+1 for k in plan['roles'] for volume in
      [result['config'],control['checker'],control['abi'],control['extractor'],control['host'if k=='H'else 'validator']]),
  'owner_file_id_output_widths':len(owned)*6*24,
  'observed_pair_widths':72*sum(x['checks']for x in role_data.values())}
inventory=[make(x)for x in sorted(site.iterdir())]
assert len(inventory)==17
answer=dict(schema='g2-v1399-three-roles-fixed-data/1',state='PAIRED_BODY_AND_IMMUTABLE_ID_DIGEST_EQUIVALENCE_ONLY',
   anchor=ledger,caller=intent['owner'],preparation=plan['builder'],correction=names_ref,checker=make(Path(__file__)),
   actual=ref98,component=component_ref,errors=negative_ref,reader=plan['reader'],report=plan['checker'],inventory=inventory,
   inputs=result['originals'],held=result['held'],released=result['released'],elapsed_ns=result['closed_at']-intent['begin'],
   common_check_ns=common['end']-common['begin'],roles=role_data,
   baseline_calls=sum(z['baseline']['calls'] for z in role_data.values()),candidate_increments=sum(z['at_group']['calls']for z in role_data.values()),
   observed_helper_subset=support,projection=sensitivity,prior=rates93['account'],
   formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,ordinary_remaining=0,automatic_retries=0,
   formal_R56_starts=0,protected_writes=0,role_starts=0,formal_credit=0,actual_formal_overrun='UNKNOWN',
   limits=['Three independent ordinary data consumers only. All four fixed originals were held, but formal source bodies and activation code were not replaced. No ROOT fixed credit.',
   'The paired comparison invokes the existing versioned pure reference readers for the same files and their originally extracted path predicates. It excludes certificate creation, full bootstrap, all failure costs and append-only publication.',
   'The sensitivity retains the prior ROOT catalogue substitution hypothesis. Its fixed body positions remain fully charged. Under full independent ROOT reads the listed projection is still over the reference.',
   'Controller receipt and import costs for this diagnostic are not a bound for formal resource values. No real grant, official invocation or re-run of V1389.'])
out=HERE/'independent.json';create(out,encode(answer))
print(make(out),sensitivity,support)
