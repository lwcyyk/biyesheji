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

corpus=acc('r56_V1229')
anchor=doc(corpus['readback'])
old=doc(doc(corpus['outside'])['intent'])
scope=checked(HERE/'SCOPE.md','62ebad26dadc78eeb3f3c48ef6e6d5897405c9d2ec5f5e581374d7188513c83a')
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

added="\n# Transfer only verification data. Original loading stays on the original path.\nEXPECTED_DIGEST = __EXPECTED__\nclass SourceBatch:\n    def __init__(self,role,group_table,control,expected_control,deadline,api):\n        need(role in MEMBERS and type(control)is bytes and len(control)<=49152 and\n             sha(control)==expected_control,'CONTROL_BOUND')\n        self.role=role\n        self.data=json.loads(control,object_pairs_hook=unique)\n        need(self.data['schema']=='g2-r56-current-ab-data/1' and self.data['fixture_only']is True and\n             self.data['role_starts']==0 and self.data['eligible']is False,'DIAGNOSTIC_ONLY')\n        need(set(self.data['groups'])==set(self.data['archives'])==set(PROFILES),'GROUP_NAMES')\n        self.api=api\n        self.until=deadline\n        self.state='CREATED'\n        self.parts={}\n        self.current=None\n        self.ordered=[]\n        self.ctl=expected_control\n        self.table=group_table\n    def run(self,check):\n        need(self.state=='CREATED','SOURCE_BATCH_SPENT')\n        self.state='UNKNOWN_NO_RETRY'\n        seen=set()\n        owners=check()\n        for key in MEMBERS[self.role]:\n            inputs=self.data['groups'][key]\n            pack=self.data['archives'][key]\n            validate(key,inputs)\n            need(pack['sha256']==EXPECTED_DIGEST[key],'GROUP_ARCHIVE_DIGEST')\n            for item in inputs:\n                need(item['identity']not in seen,'GROUP_ID_ALIAS')\n                seen.add(item['identity'])\n            self.current=Window(self.api,self.until)\n            stats=self.current.packed(self.table,key,inputs,pack)\n            need(self.current.ids==[r['identity'] for r in inputs] and self.current.live==0,'GROUP_ITEM_ORDER')\n            c=self.current.count\n            need(c['opened']==c['closed']==len(inputs)+1 and c['identity_calls']==4*c['opened'] and self.current.maximum==2,\n                 'GROUP_ORIGINAL_CLOSURE')\n            need(stats['stream_end']and stats['files']==len(inputs),'GROUP_COMPLETE')\n            self.parts[key]={'stats':stats,'counts':dict(c),'max':self.current.maximum,'ids_sha256':sha(canonical(self.current.ids))}\n            self.ordered.extend(self.current.ids)\n            need(check()==owners,'HOLDER_CHANGED')\n        self.state='BODIES_VERIFIED_ORIGINALS_HELD'\n        return sha(canonical({'role':self.role,'control':self.ctl,'process':owners,'parts':self.parts}))\n    def finish(self,check,expected):\n        need(self.state=='BODIES_VERIFIED_ORIGINALS_HELD','BATCH_RELEASE_SCOPE')\n        self.state='UNKNOWN_NO_RETRY'\n        need(check()==expected,'BATCH_FINAL_PROCESS_IDENTITY')\n        result=sha(canonical(self.ordered))\n        self.state='DATA_VERIFIED_ONLY'\n        return result\n\ndef unique(pairs):\n    answer=dict(pairs)\n    need(len(pairs)==len(answer),'DUPLICATE_MEMBER')\n    return answer\n"
reader_text="\"\"\"Ordinary local data consumer, no formal role, no execution of inflated bytes.\"\"\"\nfrom pathlib import Path\nfrom _sha2 import sha256\nfrom time import perf_counter_ns\nimport importlib.util,os,sys,json,types,_winapi\nHERE=Path(__file__).resolve().parent\ndef protect(event,args):\n    if event.startswith(('subprocess.','socket.','sqlite3.')) or event in ('os.remove','os.rename','os.link','os.symlink','os.mkdir','os.rmdir','os.exec','os.spawn','os.system'):\n        raise RuntimeError(event)\n    if event=='open' and args[2]&(os.O_CREAT|os.O_WRONLY|os.O_APPEND|os.O_RDWR|os.O_TRUNC):raise RuntimeError('READ_ONLY')\ndef wire(obj):return json.dumps(obj,sort_keys=True,ensure_ascii=True,separators=(',',':')).encode('ascii')\ndef sha(body):return sha256(body).hexdigest()\ndef require(flag,issue):\n    if not flag:raise ValueError(issue)\ndef read(row):\n    with Path(row['path']).open('rb',buffering=0) as f:raw=f.read(row['bytes']+1)\n    require(len(raw)==row['bytes'] and sha(raw)==row['sha256'],'READER_INPUT')\n    return raw\n\n__PROVENANCE__\n\norigin_calls=[]\ndef io_call(op,f):\n    require(op=='cache.exists' and f.__name__=='exists','CACHE_OPERATION')\n    result=f()\n    origin_calls.append((str(f.__self__),result))\n    return result\nSELF=''\ndef census(role,paths):\n    fn=module_origins if role in ('ROOT','H') else verify_loaded_origins\n    begin=len(origin_calls)\n    snapshot=[[n,str(getattr(v,'__file__',None)or ''),str(getattr(v,'__cached__',None)or '')] for n,v in tuple(sys.modules.items()) if v is not None]\n    fn({'files':[{'path':t}for t in paths]})\n    require(len(origin_calls)-begin==sum(bool(t[2]) for t in snapshot),'CACHE_COUNT')\n    return dict(rows=snapshot,cache=origin_calls[begin:])\ndef load(rec,key):\n    require(key not in sys.modules,'READER_ALIAS')\n    fresh=types.ModuleType(key)\n    fresh.__file__=rec['path']\n    sys.modules[key]=fresh\n    exec(compile(read(rec),fresh.__file__,'exec',dont_inherit=True),fresh.__dict__)\n    return fresh\ndef send(obj):\n    blob=wire(obj)+b'\\n'\n    require(len(blob)<=200000 and sys.stdout.buffer.write(blob)==len(blob),'RECEIPT_SIZE')\n    sys.stdout.buffer.flush()\ndef take():\n    value=sys.stdin.buffer.readline(4097)\n    require(0<len(value)<=4096 and value.endswith(b'\\n'),'INTAKE_LIMIT')\n    result=json.loads(value)\n    require(wire(result)+b'\\n'==value,'INTAKE_ENCODING')\n    return result\ndef main():\n    require(__debug__ and sys.version_info[:2]==(3,12) and sys.dont_write_bytecode and sys.flags.isolated and sys.flags.no_site and sys.flags.utf8_mode,'INTERPRETER')\n    sys.addaudithook(protect)\n    init=take()\n    role,config,process=init['role'],init['config'],init['process']\n    require(sys.argv[1:]==['--one-reader',role,config['sha256']] and process['holder']['pid']==os.getppid() and\n        process['recipient']['pid']==os.getpid(),'PROCESS')\n    deadline=init['end']\n    require(perf_counter_ns()<deadline and config['bytes']<=49152,'CONTROL_WINDOW')\n    blob=read(config);doc=json.loads(blob)\n    require(doc['fixture_only'] and doc['holder']==process['holder'] and doc['reader']['path']==str(Path(__file__).resolve()) and\n        doc['python']==sys.executable and doc['cwd']==str(Path.cwd()) and doc['end']==deadline,'BOUND_SCOPE')\n    table=load(doc['checker'],'_ordinary_ab_data_checks')\n    abi_ref=doc['abi']\n    read(abi_ref)\n    spec=importlib.util.spec_from_file_location('g2_platform_abi',abi_ref['path'])\n    abi=importlib.util.module_from_spec(spec)\n    sys.modules[spec.name]=abi\n    spec.loader.exec_module(abi)\n    require(Path(abi.__file__)==Path(abi_ref['path']),'ABI_ORIGIN')\n    observations=[]\n    def observe():\n        require(perf_counter_ns()<deadline and process['holder']['pid']==os.getppid(),'WINDOW')\n        h=_winapi.OpenProcess(0x1000,False,os.getppid())\n        try:owner=stamp(abi,h,os.getppid())\n        finally:_winapi.CloseHandle(h)\n        own=stamp(abi,invoke(abi,'GetCurrentProcess'),os.getpid())\n        state=dict(holder=owner,recipient=own)\n        require(state==process,'INCARNATION')\n        observations.append(dict(at=perf_counter_ns(),process=state))\n        return state\n    require(len(init['ticket'])==64 and sha(wire([role,config['sha256'],process,deadline]))==init['ticket'],'BIRTH_BINDING')\n    machine=table.SourceBatch(role,table,blob,config['sha256'],deadline,abi)\n    outcome=machine.run(observe)\n    require(machine.state=='BODIES_VERIFIED_ORIGINALS_HELD','PREFIX')\n    sample=b'G\\x002\\x00'.decode('utf-16-le')\n    enc=sys.modules['encodings.utf_16_le']\n    require(sample=='G2' and enc.__file__==doc['codec']['path'] and not Path(enc.__cached__).exists(),'ENCODING_SOURCE')\n    require(sha(read(doc['codec']))==doc['codec']['sha256'],'CODEC_DIGEST')\n    allowed=[doc['paths'][i] for i in doc['indexes'][role]]+[doc['reader']['path'],doc['checker']['path']]\n    require(len(set(allowed))==len(allowed),'CATALOGUE_ALIAS')\n    verified=census(role,allowed)\n    start=len(origin_calls)\n    try:census(role,[t for t in allowed if t!=enc.__file__])\n    except ValueError as e:\n        denial=str(e)\n        require(denial==('RUNTIME_ORIGIN_UNKNOWN' if role in ('H','ROOT')else 'IMPORTED_ORIGIN_NOT_PINNED'),'ORIGIN_NEGATIVE')\n    else:raise RuntimeError('MISSING_ENCODER_NOT_REFUSED')\n    rejected_probes=len(origin_calls)-start\n    ready=dict(role=role,process=process,proof=outcome,ticket=init['ticket'],at=perf_counter_ns(),state=machine.state)\n    send(ready)\n    final=take()\n    require(final['ticket']==init['ticket'] and final['role']==role and final['members'][role]==outcome and set(final['members'])==set(table.MEMBERS)\n            and final['observed']>=ready['at'] and final['observed']<deadline and final['data_release_only'] is True,'GROUP_WINDOW')\n    again=census(role,allowed)\n    require(verified==again,'MODULE_DRIFT')\n    ack=machine.finish(observe,process)\n    require(machine.state=='DATA_VERIFIED_ONLY','TERMINAL')\n    try:machine.run(observe)\n    except ValueError as error:require(str(error)=='SOURCE_BATCH_SPENT','SECOND_USE')\n    else:raise RuntimeError('SECOND_USE_ACCEPTED')\n    answer=dict(role=role,ticket=init['ticket'],process=process,config=config,proof=outcome,release=final,parts=machine.parts,\n        status=machine.state,observations=observations,origin=verified,origin_second_equal=True,denial=denial,missing_cache_calls=rejected_probes,\n        data_only=True,body_identity_order=ack,calls_cache=len(origin_calls),role_starts=0,formal_R56_starts=0,at=perf_counter_ns())\n    send(answer)\nif __name__=='__main__':main()\n"

testref=doc(doc(pr['actual'])['intent'])['script']
assert testref['sha256']=='36216ae2afd7afec84faa1aa685eab06fc22cc5059e7c6a5f37118a31f01104e'
testsrc=read(testref).decode()
provenance='\n\n'.join(ast.get_source_segment(s,method(s,k))for s,k in [(WH,'module_origins'),(W,'verify_loaded_origins'),(testsrc,'invoke'),(testsrc,'stamp')])
reader=reader_text.replace('__PROVENANCE__',provenance)
assert len(reader)>len(reader_text)
def guard_text(s,key):
    obj=method(s,key)
    return '\n'.join(s.splitlines()[obj.lineno-1:obj.end_lineno])
model=validator[:validator.index('PROFILES=')]+'PROFILES='+repr(proofs)+'\nMEMBERS='+repr(members)+'\n'+validator[validator.index('BLOCK='):]
metadata='\n'.join([guard_text(reader_base,k)for k in ('sha','meter','Window')])
checker=model+'\nimport os,stat,_winapi\nfrom contextlib import contextmanager\nfrom pathlib import Path\nfrom time import perf_counter_ns\nTEST=Path(__file__).resolve().parent/"actual"\n'+metadata+'\n'+added.replace('__EXPECTED__',repr({k:v['sha256'] for k,v in expected.items()}))
for source,now,keys in [(reader_base,checker,['meter','Window']),(validator,checker,['canonical','verify_only','validate']),
    (WH,reader,['module_origins']),(W,reader,['verify_loaded_origins']),(testsrc,reader,['stamp','invoke'])]:
    for k in keys:assert ast.dump(method(source,k))==ast.dump(method(now,k))
for name,s in [('reader.py',reader),('source_batch.py',checker)]:
    compile(s,name,'exec')
    create(HERE/name,s.encode('utf8'))
paths=[t['path'] for t in roster]
indices={}
for k,data in book['local'].items():
    indices[k]=[paths.index(x['path'])for x in data]
    assert [subset(roster[i])for i in indices[k]]==data
members_digest={k:digest(compact([x['identity'] for g in members[k]for x in groups[g]])) for k in order}
result=dict(schema='g2-v1371-group-source-frozen/1',anchor=ledger,scope=scope,selection=prior_group['ordinary'],previous_inputs=corpus['groups'],
    catalogue=corrected['catalogue'],prior_originals=doc(corrected['actual'])['originals'],active_staged=j['candidate'],original_control=testref,
    group_inputs=groups,stream_proofs=expected,members=members,ordered_identity_sha256=members_digest,source_indices=indices,
    interpreter=win['python'],cwd=win['cwd'],abi=abi,reader=make(HERE/'reader.py'),checker=make(HERE/'source_batch.py'),
    verifier=make(Path(__file__)),codec=corrected['codec'],original_guard=old['reader'],old_verifier=anchor['codec'],
    helper=win['helper'],measurement_tools=win['owner'],quota_each=1,deadline_seconds=90,
    formal_R56_starts=0,formal_native_starts=0,formal_native_remaining=1,ordinary_only=True,execution_authorized=False,automatic_retries=0)
out=HERE/'inputs.json'
create(out,encode(result))
print(make(out),result['reader'],result['checker'],len(compact(paths)),len(compact(groups)))
