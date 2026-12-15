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

new_program="\n    import ast,hashlib,stat\n    from types import SimpleNamespace as NS\n    helper=read(doc['extractor'])\n    measure=next(t for t in ast.parse(helper).body if getattr(t,'name',None)=='instrument')\n    env=dict(ast=ast,hashlib=hashlib,os=os,stat=stat,Path=Path,NS=NS)\n    exec(compile(ast.Module([measure],type_ignores=[]),'<pinned-reader-meter>','exec'),env)\n    subject=read(doc['host'] if role=='H'else doc['validator'])\n    original=env['instrument'](subject,role)\n    local=env['instrument'](subject,role)\n    digest_rows=[]\n    fixed=doc['fixed']\n    def measure_original():\n        for row in fixed:\n            offset=len(original.calls)\n            before=original.counter['read_bytes']\n            contents=original.read(row)\n            require(len(contents)==row['bytes']and sha(contents)==row['sha256']==doc['expected'][row['path']],'BASELINE')\n            digest_rows.append(dict(path=row['path'],bytes=len(contents),sha256=sha(contents),\n                requests=original.counter['read_bytes']-before,calls=len(original.calls)-offset))\n            del contents\n    timeline=[]\n    def probe(path,first):\n        p=Path(path)\n        if first:\n            answer=local.check(path) if role=='H'else local.check(path,access='input')\n            require(answer==p,'SAME_PATH')\n        st=local.context['io_call']('stat',p.stat)\n        require(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and not st.st_file_attributes&0x400,'REGULAR')\n        timeline.append(dict(path=path,at=perf_counter_ns(),first=first))\n        return st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_nlink\n    cert=wire(dict(schema='g2-v1396-data-digests/1',role=role,data_only=True,process=process,batch=config['sha256'],fixed=fixed))\n    require(sha(cert)==init['fixed_pin'],'SESSION_BINDING')\n    if role!='L':measure_original()\n    machine=table.SourceBatch(role,table,blob,config['sha256'],deadline,abi)\n    session=table.FixedDataSession(machine,role,cert,process,fixed,init['fixed_pin'],probe)\n    coordination={}\n    def observation():\n        if len(observations)==3:\n            require(machine.state=='UNKNOWN_NO_RETRY' and session.state=='VERIFYING','CHECK_ORDER')\n            require(len(timeline)==8,'PREDICATE_COUNT')\n            digest_raw=sha(wire(dict(role=role,parts=machine.parts,ticket=init['ticket'],fixed_pin=init['fixed_pin'])))\n            ready=dict(role=role,process=process,ticket=init['ticket'],proof=digest_raw,at=perf_counter_ns(),state='BODIES_VERIFIED_ORIGINALS_HELD')\n            send(ready)\n            event=take()\n            require(event['observed']>=ready['at'] and event['ticket']==init['ticket']and event['role']==role\n                and event['data_release_only'] is True and event['members'][role]==digest_raw and set(event['members'])=={'H','L','W'},'RELEASE_SCOPE')\n            coordination['release']=event\n        return observe()\n    receipt=session.check_once(observation)\n    require(receipt['verified']==fixed and receipt['process']==process and receipt['channel']==init['fixed_pin'] and receipt['formal_credit']==0,'OUTCOME')\n    if role=='L':measure_original()\n    require(len(digest_rows)==4 and all(x['requests']==x['bytes']+1 for x in digest_rows),'BASELINE_COMPLETE')\n    for pos,r in enumerate(receipt['verified']):\n        require(all(digest_rows[pos][field]==r[field]for field in ('path','bytes','sha256')),'BODY_AGREEMENT')\n    require(session.state=='COMPLETE_DATA_ONLY'and machine.state=='DATA_VERIFIED_ONLY'and local.counter['read_bytes']==0,'CONTROL_SCOPE')\n    calls_before=len(observations)\n    try:session.check_once(observation)\n    except ValueError as err:require(str(err)=='FIXED_ONCE','SECOND_CALL')\n    else:raise RuntimeError('DOUBLE_CONSUMPTION')\n    require(calls_before==len(observations)==4,'RETRY_EFFECT')\n    result=dict(role=role,process=process,release=coordination['release'],status=machine.state,body_identity_order=receipt['last'],\n        evidence=receipt,parts=machine.parts,ticket=init['ticket'],pair_checks=observations,original_first=role!='L',\n        baseline=digest_rows,baseline_counters=original.counter,additional_counters=local.counter,\n        guard_calls=[dict(site=r['site'],path=r['object'],ok=r['ok']) for r in local.calls],timeline=timeline,\n        data_only=True,formal_dispatched=False,at=perf_counter_ns())\n    send(result)\nif __name__=='__main__':main()\n"
new_setup="\ndef setup(stack,held,owner,caller,limit,run):\n    for t in primary:lock(stack,held,t,'primary')\n    for k,r in prepared.items():lock(stack,held,r,'archive_'+k)\n    for item in [scope96,component_ref,component['source'],negative_ref,instrument,win['helper'],win['owner'],old['owner'],\n                 caller,assembly['reader'],assembly['builder'],input_certificate]:\n        lock(stack,held,item,'helper')\n    shared=dict(schema='g2-r56-current-ab-data/1',holder=owner,fixture_only=True,role_starts=0,eligible=False,\n        groups=groups,archives=prepared,reader=assembly['reader'],checker=component['source'],abi=abi,\n        host=files['trusted_h.py'],validator=files['targeted_validator.py'],fixed=fixed,expected=expect,\n        extractor=instrument,python=win['python'],cwd=win['cwd'],end=limit)\n    assert len(compact(shared))+1<=49152\n    control=save('control.json',shared)\n    lock(stack,held,control,'controller')\n    assert len(held)==len({rec['identity']for _,_,rec in held})==129\n    recheck(held)\n    run['originals']=save('originals.json',[rec for _,_,rec in held])\n    run['config']=control\n    run['ready']=clock()\n    return control\n"

reader=first_reader[:first_reader.index('    machine=')]+new_program
reader=reader.replace('--one-reader','--fixed-digests-once')
compile(reader,'fixed_reader.py','exec')
readref=ref(HERE/'fixed_reader.py',reader.encode())
certificate=dict(schema='g2-v1398-real-file-reader/1',anchor=ledger,scope=scope96,component=component_ref,negative=negative_ref,
    reader=readref,checker=component['source'],ordered_identity_sha256=assignment['ordered_identity_sha256'],prior=tree89['intake'],
    prior_pair=pair['independent'],groups=pair['frozen'],reference=rates93['account'],builder=make(Path(__file__)),
    baseline=instrument,roles=['H','L','W'],root_credit=0,ordinary_each=1,automatic_retries=0,formal_role_starts=0,
    formal_dispatch_allowed=False,approved=False)
input_ref=ref(HERE/'inputs.json',encode(certificate))
base=Path(__file__).read_text('utf8').split('\nnew_program=')[0]+f"""
from contextlib import ExitStack
input_certificate=checked(HERE/'inputs.json','{input_ref['sha256']}')
assembly=doc(input_certificate)
assert assembly['anchor']==ledger and assembly['checker']==component['source'] and not assembly['approved']
assert assembly['ordinary_each']==1 and not assembly['automatic_retries'] and not assembly['formal_role_starts']
read(assembly['reader']);read(assembly['builder']);read(instrument)
order=('H','L','W')
old=doc(doc(acc('r56_V1229')['outside'])['intent'])
proofs={{k:tuple(v['profile'])for k,v in records['paired'].items()}}
scope=scope96
prepared=frozen['prepared']
"""
ownerbody=first_parent[first_parent.index('from concurrent.futures'):first_parent.index('def setup(')]
tail=first_parent[first_parent.index('def signal('):].replace('==123','==129').replace('children=4','children=3').replace('max_workers=4','max_workers=3').replace('--one-reader','--fixed-digests-once')
tail=tail.replace("len({v['original']['pid']for v in live.values()})==4","len({v['original']['pid']for v in live.values()})==3")
tail=tail.replace("request=dict(role=role,config=conf,process=process,end=limit,ticket=ticket)", """fixed_payload=compact(dict(schema='g2-v1396-data-digests/1',role=role,data_only=True,process=process,batch=conf['sha256'],fixed=fixed))
                request=dict(role=role,config=conf,process=process,end=limit,ticket=ticket,fixed_pin=digest(fixed_payload))""")
tail=tail.replace('holder=owner,frozen=frozen','holder=owner,frozen=input_certificate')
tail=tail.replace('FOUR_CURRENT_SOURCE_READERS_TERMINAL','THREE_PAIRED_FIXED_READERS_TERMINAL').replace('g2-v1371-current-concurrent-data/1','g2-v1398-same-window-fixed-only/1')
tail=tail.replace('--single-reader-window','--one-fixed-data-set')
full=base+ownerbody+new_setup+tail
assert "live.values()})==3" in full and 'fixed_pin=digest(fixed_payload)'in full and "==129" in full
compile(full,'owner.py','exec')
create(HERE/'fixed_reader.py',reader.encode())
create(HERE/'inputs.json',encode(certificate))
create(HERE/'owner.py',full.encode())
print(make(HERE/'owner.py'),readref,input_ref)
