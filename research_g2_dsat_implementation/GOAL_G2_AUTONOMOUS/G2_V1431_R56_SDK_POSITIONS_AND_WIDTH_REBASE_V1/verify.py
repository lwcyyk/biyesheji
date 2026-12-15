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

assert out['anchor']==intro['anchor']==ledger and intro['prior']==m29
assert intro['caller']['sha256']=='e2cb8aefcf18ec0650165cda7ab7f9b26eaa5f5d9615390b61aae4cdf8cd36c3'
assert intro['reader']['sha256']=='67a8dff4138dcaec6750c9ac888120ae6ac13ad745129b2687f7defd2a449c54'
assert intro['scope']['sha256']=='c4b565ab766e860d1a03244763f6179b58f2af1104164600b6be10235e239d80'
assert out['state']=='OBSERVED_FOUR_SDK_READ_SITES_ONLY' and not out['ordinary_remaining']
assert out['held']==out['closed']==handshake['retained']==122
assert not out['role_starts'] and not out['automatic_retries'] and not out['protected_writes'] and not out['formal_credit']
assert term['closed'] and term['exit']==0 and term['eof']=={'stdout':True,'stderr':True} and not term['late'] and not read(term['stderr'])
assert when['original']==handshake['observation']=={**term['original'],'exited':'0'}
assert 0<int(term['original']['created'])<int(term['original']['exited'])
assert intro['holder']['pid']==sites['request']['parent']==offer2['parent']==sites['confirm']['parent']
assert sites['request']['pid']==term['original']['pid']==offer2['pid']==sites['confirm']['pid']
assert when['intent']==out['intent'] and when['request']==sites['request']
assert handshake['ready']==offer2 and handshake['answer']==sites['confirm']
assert intro['begin']<out['ready']<when['at']<offer2['at']<sites['confirm']['at']<term['at']<out['last_identity']<out['end']<intro['end']
assert intro['end']-intro['begin']==90000000000
assert digest(json.dumps(dict(entries=parts,pinned=sites['pinned']),sort_keys=True,separators=(',',':')).encode())==sites['confirm']['commitment']==offer2['commitment']
actuals=doc(out['originals'])
assert actuals[:114]==held[:114] and len({q['identity'] for q in actuals})==len(actuals)==122
for x in actuals:
    path=Path(x['path'])
    assert path.resolve()==path and path.stat().st_nlink==x['links'] and path.stat().st_mtime_ns==x['mtime']
    body=path.read_bytes()
    assert len(body)==x['bytes'] and digest(body)==x['sha256']
assert sites['pinned']==config['core'] and sites['original_closed'] and sites['live']==0
core=config['core']
assert core in data['selected'] and core['bytes']==187148 and config['tools']==cfg['tools']
assert not config['approved'] and config['data_only']
for x in [intro['scope'],intro['reader'],intro['caller'],config['root'],config['H'],config['L'],config['abi'],config['factory']]:read(x)
assert sites['charges'][5:9]==[['ReadFile',n]for n in (65536,65536,56076,1)]
assert sites['sdk_requested']==sum(n for _,n in sites['charges'])==187443 and sites['sdk_calls']==14
assert set(parts)=={'ROOT_initial','H','L'}
size=core['bytes']+1
for who,z in parts.items():
    assert z['bytes']==core['bytes'] and z['sha256']==core['sha256']
    assert z['counter']['calls']==z['used']['io']==(4 if who=='ROOT_initial'else 8)
    assert z['counter']['read_bytes']==size
    if who=='ROOT_initial':
        assert z['events']==[dict(path=core['path'],calls=4,read=size,state='READ_RETURNED')]
    else:
        assert [q['site']for q in z['events']]==['lstat']*3+['stat','read.open','read','read.close','stat']
        assert all(q['ok']for q in z['events']) and z['events'][5]['n']==size and z['events'][5]['returned']==size-1
assert parts['L']['used']['read_bytes']==0 and parts['H']['used']['read_bytes']==size
assert out['all_calls']==sites['all_calls']==34 and out['all_requests']==sites['all_requests']==748890
assert sites['all_requests']==3*size+sites['sdk_requested']
prior_used=doc(priorTree['actual'])
prev=doc(priorSite['actual'])
table=doc(prev['spec'])
meter_data=doc(doc(prev['terminal'])['stdout'])
seed=doc(current['seed'])
held_constant=doc(seed['prior_slot_proof'])
assert held_constant['read_model']['SDK_initial_read']==size
assert [x['body_and_eof']for x in held_constant['sources'] if x['projected_path']==core['path']]==[size]
assert 'helper.Protection(bounded_read' in read(config['H']).decode() and 'helper.Protection(read_bytes' in read(config['L']).decode()
assert 'source_read_requests=PRE_IO["read_bytes"]' in read(config['L']).decode()
base_terms={}
for role in ('H','L'):
    old=doc(prior_used['reports'][role+'.actual.json'])
    assert core['path']not in [x['path'] for x in prof['local'][role]]
    # Isolate the historical residual and explicitly reconstruct its three summands.
    rest=old['counter_after']['read_bytes']-old['initial']['nonshared_requests']
    assert rest==old['loader']['read_bytes']+2*43548+360==seed['partial_read']['role_substitution'][role]['residual']
    assert old['counter_after']['read_bytes']-old['counter_before']['read_bytes']==43548
    assert old['counter_before']['read_bytes']==old['loader']['read_bytes']+old['charged_initial']['requests']
    assert core['sha256']not in json.dumps(table['reads'][role])
    selected,=[x for x in meter_data['cases']if x['role']==role and x['edition']=='new']
    assert core['path']not in [x['path'] for x in selected['items']]
    assert selected['total']['read_bytes']==sum(x['requested']for x in selected['items'])==seed['partial_read']['role_substitution'][role]['source_and_output']
    sub=seed['partial_read']['role_substitution'][role]
    later=0 if role=='H' else 21775
    assert current['sites'][role]['core_if_previous_sites']==rest+sub['loader_delta']+sub['codec']+sub['source_and_output']+later
    base_terms[role]=dict(loader=old['loader']['read_bytes'],two_mapping_allowances=87096,extra=360,residual=rest,
      named_sites=len(selected['items']),old_source_terms=selected['total']['read_bytes'],extra_calls=8,extra_requests=size)
assert core['sha256']not in json.dumps(cfg['A'])
assert core['sha256']not in json.dumps(current['sites']['H']['fixed_items'])
assert sum(x['path']==core['path'] for x in doc(observed['sources']))==1

def project(path):
    x=Path(path)
    return target/x.name if x.parent==staged else x
catalog={project(file['path']):file for file,meta in pts}
index={project(file['path']):meta for file,meta in pts}
base=read(reader_term['verifier']).decode()
exec(compile(ast.Module([pick(ast.parse(base),n) for n in ['price','sums']],type_ignores=[]),'<original sizing>', 'exec'))
def position(x):
    return price(Path(x['projected_path'].replace('_V1302','_V1337')),x['kind'])
sites=seed['partial_read']
role=[position(x) for x in reader_term['profile']]+[position(sites['extra_root_source'])]
manifest=[position(x) for x in reader_term['sources']]
assert sums(role)==sites['root_profile'] and sums(manifest)==sites['manifest']
all_positions=role+manifest
assert len(role)==75 and len(manifest)==8 and len(all_positions)==83
assert sum(x['descriptor_and_access'] for x in all_positions)==83*9216
assert {Path(x['projected_path'])for x in role if x['kind']=='hash_and_pin'}>{project(x['path'])for x in cfg['selected']}
assert sum(p['bytes']+1 for p in cfg['selected'])==current['sites']['ROOT']['grouped_ordinary']
counts=Counter(Path(x['projected_path'])for x in all_positions)
assert len(counts)==82 and max(counts.values())==2 and counts[project(rootpath)]==2
assert [t['kind']for t in all_positions if Path(t['projected_path'])==project(rootpath)]==['same_original','hash_and_pin']
def fees(positions):
    charges=[index[Path(x['projected_path'])] for x in positions]
    eligible=[x for x in charges if x['owner_eligible'] and x['protected']]
    by_width=Counter(x['width']for x in eligible)
    measured=sum(x['width']for x in eligible)
    prior_cost=sum(x['descriptor_and_access'] for x in positions)
    savings=len(eligible)*4096-measured
    return dict(positions=len(charges),two_metadata_conditions=len(eligible),pending=len(charges)-len(eligible),
        eligible_sizes=dict(by_width),unchanged_initial_pending=(len(charges)-len(eligible))*4096,
        eligible_initial_requests_if_known=measured,previous_initial=4096*len(charges),
        unchanged_security_recheck_and_access=5120*len(charges),prior_descriptor_total=prior_cost,
        only_if_sized=prior_cost-savings,conditional_delta=savings)
details={k:fees(v)for k,v in [('program',role),('mandatory',manifest),('joint',all_positions)]}
correct=details['joint']['conditional_delta']
older=doc(v1399['independent'])['projection']
upper=33554432
root_cost=current['sites']['ROOT']
assert root_cost['core_if_previous_sites']-root_cost['if_catalogue_only']==1430049-434353
assert older['if_add_controls']+older['inherited_fallback']+18358==state['projected']['if_prior_controls_fallback_and_extra_check']
# A full direct ROOT route has no need for the separate grouped ROOT source reader,
# endpoint-only experiment or the last repeated metadata charge. Keep H/L/W and outer controls.
raw_route=older['if_add_controls']+older['inherited_fallback']+root_cost['core_if_previous_sites']-root_cost['if_catalogue_only']
scenario={
    'direct_full_ROOT_without_group':raw_route,
    'hypothetical_grouped_endpoint':r27['counts']['if_already_grouped_with_endpoint'],
    'full_validation_plus_group_and_endpoint':r27['counts']['if_validation_path_also_charged']}

assert correct==243984 and details['joint']['two_metadata_conditions']==62 and details['joint']['pending']==21
assert scenario['direct_full_ROOT_without_group']==34442577
reserve=sum(row['extra_requests']for row in base_terms.values())
assert reserve==374298
rebased={}
for k,value in scenario.items():
    rebased[k]=dict(previous=value,with_two_SDK_reads=value+reserve,room=upper-value-reserve,
       if_first_read_exact_on_qualified_metadata=value+reserve-correct,
       if_exact_room=upper-value-reserve+correct)
assert rebased['hypothetical_grouped_endpoint']['room']==-285238
assert rebased['hypothetical_grouped_endpoint']['if_exact_room']==-41254
assert rebased['direct_full_ROOT_without_group']['if_exact_room']==-1018459
assert rebased['full_validation_plus_group_and_endpoint']['if_exact_room']==-1474519
inventory=[make(p)for p in sorted(d(1430).rglob('*')) if p.is_file()]
assert len(inventory)==12
report=dict(schema='g2-r56-v1431-read-site-reconciliation/1',state='FOUR_READ_SITES_TWO_MISSING_FROM_PREVIOUS_SELECTED_COMPOSITION',
  anchor=ledger,verifier=make(Path(__file__)),source=m30,inventory=inventory,actual_sdk=core,actual_inputs=config,
  read_sites=parts,checksum=offer2['commitment'],terminal=term['original'],exit=0,stdout_stderr_eof=True,
  all_charged_calls=34,all_requested=748890,held=122,released=122,prior_conditions=m29,earlier_endpoint=audit27,
  pricing_links=[priorTree['actual'],prev['spec'],prev['terminal'],current['seed'],seed['prior_slot_proof'],v1393['account'],v1399['independent'],v1401['independent']],
  role_accounting=base_terms,ROOT_covered=['Protection initial read','SDK manifest hash_and_pin'],
  descriptor_positions=details,incremental_requests=reserve,incremental_file_calls=16,reference=upper,scenarios=rebased,
  limits=['All four reads were made on real files in one ordinary data process, not in separate production roles. The owner paid for an additional independent verification. The new two sites affect only the earlier projection. No addition to any actual historical attempt.',
   'L uses its PRE_IO count and passes that counter to final_account, while its test budget read dimension stays zero. H imports the same charge in two counters. Count one actual request at each site.',
   'Only the first descriptor request for 62 fixed positions takes the prospective smaller value in the sensitivity. The 21 unqualified positions, 4096 stability check and 1024 access allotment are unchanged. The SDK still uses 4096. No real authorization or reduced charge inferred.',
   'A precomputed length table, binding, fallback, late I/O and unobserved operations still need coverage. The shorter model is not an authorization. The present program does not prove per-owner enforcement or a complete aggregate bound.'],
  formal_approved_resources=a['formal_approved_resources'],formal_dispatch_allowed=False,formal_native_starts=0,
  formal_native_remaining=1,formal_R56_starts=0,protected_writes=0,ordinary_remaining=0,automatic_retries=0,formal_credit=0,
  actual_formal_overrun='UNKNOWN')
create(HERE/'reconciliation.json',encode(report))
print(make(HERE/'reconciliation.json'),rebased)
