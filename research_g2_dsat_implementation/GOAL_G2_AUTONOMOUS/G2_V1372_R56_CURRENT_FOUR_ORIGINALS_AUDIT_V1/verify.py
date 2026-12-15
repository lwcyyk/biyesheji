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
location=ROOT/'G2_V1371_R56_FOUR_READERS_CURRENT_GROUPS_V1'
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

corpus=acc('r56_V1229')
anchor=doc(corpus['readback'])
old=doc(doc(corpus['outside'])['intent'])
scope=checked(location/'SCOPE.md','62ebad26dadc78eeb3f3c48ef6e6d5897405c9d2ec5f5e581374d7188513c83a')
assert not book['approved'] and not book['execution_authorized'] and not book['formal_dispatch_allowed']
assert j['candidate']==book['build'] and not candidate['formal_loader_enabled']
assert not corrected['ordinary_remaining'] and not prior_group['ordinary_remaining'] and not records['formal_credit']
assert old['reader']['sha256']=='34d262fbc024d62c62c42f36a12d77dea6a3d2811d7a9b10714f4ecef2532309'
assert anchor['codec']['sha256']=='6e3958e8692474b03cbc5dd5524ec17bfc4c7e25ef9ef01a8dff49acdeb16634'
reader_base=read(old['reader']).decode()
validator=read(anchor['codec']).decode()
def compact(obj):return json.dumps(obj,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')
def method(src,name):return next(t for t in ast.parse(src).body if getattr(t,'name',None)==name)
def subset(v):return {k:v[k] for k in ('path','bytes','identity','sha256')}
by_path={Path(z['path']):z for z in roster}
assert len(by_path)==111 and len({z['identity']for z in roster})==111
acquired=doc(corpus['groups'])['profiles']
def rebound(z):
    p=Path(z['path'])
    if p not in by_path:
        assert p.parent.name=='STAGED'
        x=files[p.name]
        p=Path(x['path'])
        assert by_path[p]['sha256']==x['sha256'] and by_path[p]['bytes']==x['bytes']
    else:assert subset(z)==subset(by_path[p])
    assert by_path[p]['links']==1
    return subset(by_path[p])
order=('ROOT','H','L','W')
groups={k:sorted((rebound(z)for z in acquired[k]['rows']),key=lambda x:Path(x['path'])) for k in 'AB'}
proofs={k:tuple(v['profile'])for k,v in records['paired'].items()}
members={k:tuple(t for t in 'AB' if k in acquired[t]['members']) for k in order}
for key,group in groups.items():
    m=proofs[key]
    assert (len(group),sum(z['bytes']for z in group),max(z['bytes']for z in group))==m[:3]
    assert digest(compact(group))==m[4]
assert len({t['identity'] for g in groups.values()for t in g})==79
assert members==dict(ROOT=('A',),H=('A','B'),L=('A','B'),W=('A','B'))
assert corrected['codec']==subset(by_path[Path(corrected['codec']['path'])])
assert all(corrected['codec']in rows for rows in book['local'].values())
assert len(set(z['path'] for z in groups['A']) & {z['path'] for z in groups['B']})==0
exclude={'shutil.py','bz2.py','lzma.py','_compression.py','utf_16_le.py','direct_loader.py','root_provider.py'}
assert all(Path(x['path']).name not in exclude and x['path'].endswith('.py') for g in groups.values()for x in g)
expected=records['paired']
assert expected['A']['verification']['compressed_bytes']==429436
assert sum(x['bytes']+1 for x in groups['A'])-(429436+1)-72*96==1359473
assert sum(z['bytes']+1 for z in groups['A']+groups['B'])==1977906
assert corrected['partial_read']['gap_if_joint']==4248987
abi=files['g2_platform_abi.cp312-win_amd64.pyd']
assert abi['sha256']=='6958505a12a4ed288a32a346cf2ae9a437c72d8d1a1a69728e55e09e6da62079'
for x in candidate['files']:read(x)
assert Path(win['python']) in by_path and by_path[Path(win['python'])]['sha256']=='50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869'

frozen=checked(location/'inputs.json','430f73c27089388b7f126367d9f90ec4506dc912d0803f445908c7739cdd0a43')
assembly=doc(frozen)
assert assembly['anchor']==ledger and assembly['scope']==scope and assembly['group_inputs']==groups
assert assembly['stream_proofs']==expected and assembly['catalogue']==corrected['catalogue']
assert assembly['ordinary_only'] and not assembly['execution_authorized'] and assembly['quota_each']==1
assert assembly['helper']==win['helper'] and assembly['measurement_tools']==win['owner']
assert win['helper']['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert win['owner']['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
for x in ('reader','checker','helper','measurement_tools','verifier'):read(assembly[x])

folder=location/'actual'
outside=checked(folder/'outside.actual.json','5ff5837098a015b07aff8a30fccec5c6e2c645482148c265cabb0a92ee8a31cc')
run=doc(outside)
intent=doc(run['intent'])
cfg=doc(run['config'])
originals=doc(run['originals'])
common=doc(run['common'])
answers={k:[json.loads(row) for row in read(doc(t)['stdout']).splitlines()]for k,t in run['terminals'].items()}

from collections import Counter
import zlib
assert __debug__ and intent['owner']['sha256']=='42d39dbfa82f55bcc017c80026e067ce8bed52b94fd034f2f0278d414f592507'
assert intent['anchor']==run['anchor']==ledger and intent['scope']==scope and intent['frozen']==frozen
assert run['state']=='FOUR_CURRENT_SOURCE_READERS_TERMINAL' and set(run['terminals'])==set(order)
assert not any(run[k]for k in ('role_starts','ordinary_remaining','automatic_retries','formal_native_starts','formal_R47_starts','formal_R56_starts','formal_dispatch_allowed','protected_writes'))
assert cfg['fixture_only'] and not cfg['eligible'] and not cfg['role_starts'] and cfg['groups']==groups
assert cfg['reader']==assembly['reader'] and cfg['checker']==assembly['checker'] and cfg['abi']==abi and cfg['codec']==corrected['codec']
assert cfg['holder']==intent['holder'] and cfg['end']==intent['end'] and cfg['indexes']==assembly['source_indices']
assert len(originals)==len({r['identity']for r in originals})==run['held']==run['released']==common['checked']==123
assert intent['begin']<=run['ready']<common['begin']<common['end']<run['final_recheck']<run['closed_at']<intent['end']
assert intent['end']-intent['begin']==90000000000
all_paths={r['path']:r for r in originals}
body_count=Counter()
read_calls=Counter()
for r in originals:
    p=Path(r['path'])
    data=p.read_bytes()
    assert p.resolve()==p and len(data)==r['bytes'] and digest(data)==r['sha256']
    assert r['body_and_EOF_requested']==1+len(data)
    assert r['reads']==(len(data)+65535)//65536+1
    body_count[r['kind']]+=r['body_and_EOF_requested']
    read_calls[r['kind']]+=r['reads']
for t in roster:
    held=all_paths[t['path']]
    assert subset(held)==subset(t) and held['links']==t['links'] and held['kind'].startswith('primary_')
assert [q['path'] for q in roster]==cfg['paths']
for name,refs in book['local'].items():
    assert [subset(roster[i]) for i in cfg['indexes'][name]]==refs
for rec in [intent['owner'],assembly['reader'],assembly['checker'],assembly['helper'],scope,frozen,run['config'],abi,old['owner']]:
    assert all(rec[k]==all_paths[rec['path']][k]for k in ('path','bytes','sha256'))
archive_data={}
for key,group in groups.items():
    meta=cfg['archives'][key]
    assert subset(all_paths[meta['path']])==meta and all_paths[meta['path']]['links']==1
    raw=read(meta)
    assert digest(raw)==records['paired'][key]['sha256']
    # Independent inflate once, then split strictly by the frozen byte boundaries.
    x=zlib.decompressobj()
    data=x.decompress(raw,proofs[key][1]+1)
    assert x.eof and not x.unused_data and not x.unconsumed_tail and len(data)==proofs[key][1]
    offset=0
    for r in group:
        source=all_paths[r['path']]
        assert source['kind']=='primary_'+key and source['links']==1 and subset(source)==r
        end=offset+r['bytes']
        assert digest(data[offset:end])==r['sha256'] and data[offset:end]==Path(r['path']).read_bytes()
        offset=end
    assert offset==len(data)
    archive_data[key]=dict(count=len(group),reconstructed_bytes=offset,stream=meta,full_eof=True)
observed={};by_owner={};traffic=Counter()
ids=[]
for k in order:
    term=doc(run['terminals'][k])
    b=doc(term['birth'])
    assert b['intent']==run['intent'] and b['request']['config']==run['config'] and b['request']['role']==k
    assert b['request']['end']==intent['end']
    current=b['request']['process']
    assert current['holder']==intent['holder'] and current['recipient']['pid']!=current['holder']['pid']
    assert b['original']=={**current['recipient'],'exited':'0'}=={**term['original'],'exited':'0'}
    assert term['closed'] and term['exit']==0 and term['eof']==dict(stdout=True,stderr=True) and not read(term['stderr'])
    assert int(term['original']['exited'])>int(term['original']['created'])
    assert run['ready']<b['at']<common['begin']<common['end']<term['at']<run['final_recheck']
    assert common['holders'][k]['original']==b['original'] and common['begin']<=common['holders'][k]['at']<=common['end']
    ids.append(term['original']['pid'])
    assert len(answers[k])==2
    ready,z=answers[k]
    assert ready==common['ready'][k] and z['release']==common['release'][k] and z['process']==ready['process']==current
    assert z['at']<=term['at'] and z['at']>=common['end'] and ready['at']<=common['begin']
    assert z['status']=='DATA_VERIFIED_ONLY' and not z['formal_R56_starts'] and z['data_only'] and z['origin_second_equal']
    expected=digest(compact([k,run['config']['sha256'],current,intent['end']]))
    assert ready['ticket']==z['ticket']==b['request']['ticket']==expected==z['release']['ticket']
    assert z['release']['members']=={r:x['proof']for r,x in common['ready'].items()} and z['release']['observed']==common['end']
    assert z['proof']==ready['proof']==digest(compact(dict(role=k,control=run['config']['sha256'],process=current,parts=z['parts'])))
    assert run['inputs'][k]==len(compact(b['request']))+1 and run['release'][k]==len(compact(z['release']))+1
    checks=z['observations']
    assert len(checks)==len(members[k])+2 and all(c['process']==current for c in checks)
    assert b['at']<=checks[0]['at']<checks[-2]['at']<=ready['at'] and common['end']<=checks[-1]['at']<=z['at']
    allow={r['path'] for r in book['local'][k]}|{cfg['reader']['path'],cfg['checker']['path']}
    seen=z['origin']['rows']
    missing={str(Path(p))for _,p,_ in seen if p and Path(p).is_absolute()}-allow
    assert not missing,missing
    assert all(path in allow for path,yes in z['origin']['cache'] if yes)
    assert len(z['origin']['cache'])==sum(bool(v)for _,_,v in seen)
    assert z['calls_cache']==2*len(z['origin']['cache'])+z['missing_cache_calls']
    rec,=[row for row in seen if row[0]=='encodings.utf_16_le']
    assert rec[1]==corrected['codec']['path'] and [rec[2],False] in z['origin']['cache']
    assert subset(all_paths[rec[1]])==corrected['codec']
    assert z['denial']==('RUNTIME_ORIGIN_UNKNOWN' if k in ('ROOT','H')else 'IMPORTED_ORIGIN_NOT_PINNED')
    assert set(z['parts'])==set(members[k])
    summed=Counter()
    for g,part in z['parts'].items():
        files_in=groups[g];arch=cfg['archives'][g];n=len(files_in)
        assert part['ids_sha256']==digest(compact([v['identity']for v in files_in]))
        assert part['stats']==records['paired'][g]['verification'] and part['max']==2
        lengths=sum(len(Path(x['path']).parts)for x in [*files_in,arch])
        tally=dict(body_calls=1,body_requests=arch['bytes']+1,body_returns=arch['bytes'],closed=n+1,opened=n+1,
            lstat=lengths,metadata=(n+1)*96,identity_calls=(n+1)*4,logical_hashed=proofs[g][1],source_items=n)
        assert part['counts']==tally,(k,g,tally,part['counts'])
        summed.update(tally)
    assert z['body_identity_order']==assembly['ordered_identity_sha256'][k]
    summed['calls']=sum(summed[n]for n in ('lstat','opened','closed','identity_calls','body_calls'))
    summed['selected_requests']=summed['body_requests']+summed['metadata']
    full=summed['logical_hashed']+summed['source_items']
    summed['difference_vs_body_only']=full-summed['selected_requests']
    traffic.update(summed);by_owner[k]=dict(summed)
    observed[k]=dict(original=term['original'],exit=term['exit'],terminal=run['terminals'][k],eof=term['eof'],
        origin_count=len(seen),codecs=rec,caches=z['calls_cache'],negative=z['denial'],at_completion=z['at'],
        last_original_observation=checks[-1]['at'],checks=len(checks),peaks=common['holders'][k]['peak'])
assert len(set(ids))==4
assert int(max(v['original']['created'] for v in observed.values()))<int(min(v['original']['exited'] for v in observed.values()))
assert body_count['primary_A']==1795822 and body_count['primary_B']==182084 and body_count['primary_other']==22754552
assert traffic['source_items']==308 and traffic['logical_hashed']==7729232
assert traffic['selected_requests']==1853390+315*96 and traffic['metadata']==30240
assert by_owner['ROOT']['difference_vs_body_only']==1359473

# Inventory readbacks performed by save() are distinct from the holder's read-to-EOF.
inventory=[make(p)for p in sorted(folder.iterdir())]
assert len(inventory)==23
index={Path(r['path']).name:r for r in inventory}
all_evidence=sum(r['bytes']for r in inventory)
packed_size=sum(index[k+'.deflate']['bytes']for k in 'AB')
owner_text=read(intent['owner']).decode()
assert 'assert path.read_bytes() == data' in owner_text and 'create(p,raw)' in owner_text
assert owner_text.count('recheck(holds)')==1 and owner_text.count('recheck(held)')==3
assert packed_size==474649 and body_count['archive_A']+body_count['archive_B']==packed_size+2
assert all(len(read(index[n+'.stderr.raw']))==0 for n in order)
assert all(t['body_and_EOF_requested']==t['bytes']+1 for t in originals)
support=4*sum(x['bytes']+1 for x in [abi,run['config'],cfg['checker'],cfg['codec']])
assert support==316648
controls=body_count['control']
assert controls==164842
# Additional ordinary-harness sensitivity. read_bytes() returns the full content with no stated bound.
lower={
   'held_controls_including_control_file':controls,
   'separate_full_readback_of_two_saved_streams':packed_size,
   'other_saved_file_contents_read_back':all_evidence-packed_size,
   'four_readers_preludes':support,
   'reader_metered_identity_calls':sum(x['checks']for x in observed.values())*72,
   'holder_file_id_calls':len(originals)*24*6,
   'holder_process_calls':17*36+4*80,
   'reader_scripts_one_body_and_probe_each':4*(cfg['reader']['bytes']+1),
   'outer_received_reader_bytes':sum(doc(t)['stdout']['bytes']+doc(t)['stderr']['bytes']for t in run['terminals'].values()),
   'reader_received_two_messages':sum(run['inputs'].values())+sum(run['release'].values())}
# Further direct reads during the owner's active interval. birth read in window & collect, term in window and status.
more={
    'one_more_birth_read_for_header':sum(index[k+'.birth.json']['bytes'] for k in order),
    'one_birth_read_for_pair_check':sum(index[k+'.birth.json']['bytes'] for k in order),
    'two_birth_reads_for_collection':sum(2*index[k+'.birth.json']['bytes'] for k in order),
    'terminal_file_two_uses':sum(2*index[k+'.terminal.json']['bytes'] for k in order),
    'one_child_stdout_readback_for_final_check':sum(index[k+'.stdout.raw']['bytes'] for k in order)}

assert owner_text.count('doc(born)')==2 and owner_text.count('doc(births[')==2
earlier=corrected['partial_read']
assert earlier['external_current_once']==sum(body_count[k] for k in body_count if k.startswith('primary'))
assert earlier['if_joint']==37803419
prior_selected=earlier['if_joint']
removed=sum(records['reader_positions'].values())
assert removed==traffic['logical_hashed']+traffic['source_items']==7729540
first_readback=packed_size+2
replaced=prior_selected-removed+traffic['selected_requests']+first_readback
other=sum(lower.values())+sum(more.values())
comparison=dict(prior_with_111=prior_selected,body_positions_removed=removed,reader_bytes_with_metadata=traffic['selected_requests'],
    single_archive_readback=first_readback,retaining_all_other_terms=replaced,initial_margin=33554432-replaced,
    measured_or_priced_support=lower,secondary_readback_terms=more,support_total=other,
    all_listed_terms=replaced+other,signed_gap=replaced+other-33554432,
    without_duplicate_stream_read_only=replaced+other-packed_size,without_duplicate_remaining=33554432-replaced-other+packed_size)
assert comparison['signed_gap']>0 and comparison['without_duplicate_remaining']>0

comparison['counter_original_explicit_request_bytes']=sum(body_count.values())
comparison['known_holder_body_reads']=sum(read_calls.values())
comparison['applies_only_if_same_read_sites_can_be_replaced']=True
summary=dict(schema='g2-v1372-four-reader-audit/1',state='CURRENT_FOUR_GROUPS_READ_AND_RECHECKED_WITH_ADDITIONAL_ARCHIVE_READ',
    anchor=ledger,scope=scope,source=outside,inputs=frozen,inventory=inventory,owner=intent['owner'],
    verifier=make(Path(__file__)),prior=prior_group['ordinary'],previous=corrected['independent'],
    reader=assembly['reader'],checker=assembly['checker'],catalogue=corrected['catalogue'],originals=run['originals'],
    integrity_period_ns=run['final_recheck']-run['ready'],elapsed_ns=run['closed_at']-intent['begin'],
    common_verification_ns=common['end']-common['begin'],common=run['common'],held=run['held'],released=run['released'],
    streams=archive_data,held_bodies=body_count,observations=observed,sites=by_owner,reader_totals=traffic,
    evidence_bytes=all_evidence,control_overhead=all_evidence-packed_size,conditional=comparison,
    limits=['Independent ordinary verification data readers only. Their compact offer and original process checks are real. No formal issuer, startup authority, protected group archive, delivered role or source execution through the decoder.',
       'Counters in Window include two pairs of file identity checks per source and per archive. Cache calls, owners, ABI operations and process observations are separate.',
       'A conditional accounting replacement is made only against V1356 selected precursor sites. Both archive readbacks are charged. Worktree compilation, pre-intent checks, unconstrained read request sizes, imports, shutdown, independent monitoring and remaining controls are not bounded.',
       'Returned file widths and modeled probe allowances are not a proof of whole API limits. Selected byte savings do not replace any formal gate.'],
    actual_formal_overrun='UNKNOWN',ordinary_remaining=0,automatic_retries=0,role_starts=0,protected_writes=0,formal_credit=0,
    formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,formal_R47_starts=0,formal_dispatch_allowed=False)
dest=HERE/'independent.json'
create(dest,encode(summary))
print(make(dest),summary['common_verification_ns'],summary['elapsed_ns'],packed_size,comparison['signed_gap'])
