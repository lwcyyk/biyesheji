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
ledger=checked(ROOT/"G2_V1300_PARTIAL_LEDGER_V1.json","6c0ba374fe1174a261ff2ae045ca181817f3a0ebaa5dbb19421538c329623235")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1300'
assert prior['acceptance']['sha256']=='b68a4bf63b3dd2684b1b33f9687ac6727750c951f9cdf308293dd0334551457d'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
if not __debug__:raise RuntimeError('assertions required')
scope=checked(ROOT/'G2_V1301_R56_T01_EXTENSION_READ_ATTRIBUTION_V1'/'SCOPE.md','aa354e3bc8a4873297134876c1d3d8664b521fee144b19b219412a3d32ee713f')
guard=a['r56_V1276_to_V1280_terminal_mapping_and_W']
evidence=guard['independent']
assert evidence['sha256']=='1788b9c6a81da231971b70c9a6e1aa00a0e8a5f8c1feac772ccc1dab09c3ccaa'
v=doc(evidence)
orig=doc(guard['actual'])
intent=doc(orig['intent'])
cfg=doc(orig['ready'])
assert v['owner']==guard['actual'] and v['build']==guard['candidate']==intent['build']
stage=doc(v['build'])
assert not stage['formal_loader_enabled'] and stage['formal_R56_starts']==v['formal_R56_starts']==0
files={Path(x['path']).name:x for x in stage['files']}
assert len(files)==22 and len(v['artifacts'])==77 and len(v['documents'])==37
for x in [*files.values(),*v['artifacts'],*v['documents'],intent['owner'],intent['component']]:read(x)
def const(src,key):
    return ast.literal_eval(next(n.value for n in ast.parse(src).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)==key))
def func(src,key):
    return next(n for n in ast.parse(src).body if getattr(n,'name',None)==key)
target='targeted_validator.py'
loader='direct_loader.py'
old=read(files[target]).decode()
assert not const(read(files[loader]),'_QUALIFIED_LOADER_READY')
assert files[target]['sha256']=='5c6feb2dbd424dfdfd81d7e7623a9dfdbe52001326524eea588a4267d6263e4f'
t01=const(old,'T01_FIXED_SOURCES')
check_name='verify_t01_extension_images'
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

facts_ref=checked(ROOT/'G2_V1301_R56_T01_EXTENSION_READ_ATTRIBUTION_V1'/'same_w.json','b2db163550a71ee00c1bb65b3fcc2db4252c46f95a47bb6d62cb7cfc8a3369d3')
facts=doc(facts_ref)
assert facts['anchor']==ledger and facts['scope']==scope and facts['original']==evidence
assert facts['missing_request']==43204 and facts['gap_to_recorded_increment']==0
assert facts['components']==dict(driver=61799,four_sources=87391,artifact_readbacks=57304)
assert facts['corrected_comparison']['gap_plus_110']==63202
read(facts['verifier'])
def once(src,find,replace):
    assert src.count(find)==1,find
    return src.replace(find,replace)

work_ref=checked(ROOT/'G2_V1302_R56_T01_EXTENSION_METER_WORKTREE_V1'/'candidate.json','3760ea422395c10cff08ce9baffcc17da0c420938cd24e197ea734ced9a2b96e')
work=doc(work_ref)
assert work['anchor']==ledger and work['scope']==scope and work['issue']==facts_ref
assert not work['formal_loader_enabled'] and not work['protected_publication_done']
read(work['builder']);read(work['patch'])
current={Path(r['path']).name:r for r in work['files']}
assert len(current)==22 and set(current)==set(files)
for name,r in current.items():
    assert r['parent_sha256']==files[name]['sha256']
    read(r)
new=read(current[target]).decode()
assert const(new,'T01_FIXED_SOURCES')==t01
assert not const(read(current[loader]),'_QUALIFIED_LOADER_READY')
assert const(read(current['trusted_h.py']),'VALIDATOR_SHA')==digest(new.encode())
for leaf,n,h in const(read(current[loader]),'_SPECS').values():assert len(read(current[leaf]))==n and current[leaf]['sha256']==h

from types import SimpleNamespace
limit=33554432
class AdmissionError(Exception):pass
class Fault(Exception):pass
def isolated(src):
    env=dict(AdmissionError=AdmissionError,T01_FIXED_SOURCES=t01,Path=Path)
    exec(compile(ast.Module(body=[func(src,'require'),func(src,check_name)],type_ignores=[]),'<T01-tested-methods>','exec'),env)
    return env
previous=isolated(old)
candidate=isolated(new)
class Model:
    def __init__(self,env,n,room,fail,mutation):
        self.n=n
        self.initial=limit-room
        self.counter=env['PRE_IO']={'read_bytes':self.initial,'calls':0}
        self.fail=fail
        self.mutation=mutation
        self.env=env
        self.steps=[]
        self.total=0
        self.extensions=[t01[k] for k in ('_bz2','_lzma')]
        self.handles=set()
        self.direct_views=set()
        self.ownership_unknown=False
        self.closes=0
        self.unmaps=0
        self.budget=SimpleNamespace(limits={'handles':16})
        self.identity_calls=0
    def charge_check(self,width):
        self.steps.append(width)
        self.total+=width
        if self.env is candidate:
            assert self.total==self.counter['read_bytes']-self.initial
            assert self.counter['read_bytes']<=limit
        if self.fail==len(self.steps):raise Fault('FIRST_METADATA_FAILURE')
    def good(self,operation,*args):
        if operation=='GetCurrentProcess':return -1
        if operation=='K32EnumProcessModulesEx':
            _,slots,size,needed,mode=args
            assert len(slots)==size==4096 and mode==3
            self.charge_check(len(slots)+len(needed))
            needed[:]=(self.n*8).to_bytes(4,'little')
            for k in range(min(self.n,512)):slots[k*8:k*8+8]=(k+1).to_bytes(8,'little')
            return 1
        if operation=='K32GetModuleFileNameExW':
            _,value,buf,cap=args
            self.charge_check(len(buf))
            assert len(buf)==cap*2==2048
            if self.mutation=='missing' and value==2:value=3
            if self.mutation=='duplicate' and value==3:value=1
            name=self.extensions[value-1]['path'] if value<=2 else 'control'
            b=name.encode('utf-16-le')
            buf[:len(b)]=b
            return len(name)
        if operation=='CreateFileW':return 1+next(i for i,x in enumerate(self.extensions) if x['path']==args[0])
        if operation=='GetFileInformationByHandleEx':
            handle,kind,buf,cap=args
            assert handle in self.handles and cap==len(buf)==24
            self.charge_check(cap)
            self.identity_calls+=1
            desc=self.extensions[handle-1]
            if kind==18:
                ident=desc['identity']
                buf[:]=int(ident[:16],16).to_bytes(8,'little')+bytes.fromhex(ident[16:])
                if self.mutation=='changed' and self.identity_calls==3:buf[0]^=1
            else:
                assert kind==1
                buf[8:16]=desc['bytes'].to_bytes(8,'little')
                buf[16]=2 if self.mutation=='link' else 1
            return 1
        if operation=='CreateFileMappingRead':
            assert args[0] in self.handles
            return args[0]+10
        if operation=='MapViewOfFileRead':
            assert args[0] in self.handles
            self.direct_views.add(args[0]+10)
            return args[0]+10
        raise AssertionError(operation)
    def call(self,operation,base,view):
        assert operation=='NtAreMappedFilesTheSame' and view in self.direct_views and view==base+20
        return (1 if self.mutation=='different' else 0),0
    def own(self,handle):
        assert handle not in self.handles
        self.handles.add(handle)
        return handle
    def unmap_direct_view(self,view):
        self.direct_views.remove(view)
        self.unmaps+=1
    def close(self,handle):
        self.handles.remove(handle)
        self.closes+=1
def exercise(env,n,room,fail=0,mutation=''):
    model=Model(env,n,room,fail,mutation)
    outcome='ACCEPT'
    try:
        proof=env[check_name](model)
    except (Fault,AdmissionError) as exc:
        outcome=str(exc)
    else:
        assert proof['metadata_request_bytes']==model.total and proof['enumerated_modules']==n
        assert model.closes==4 and model.unmaps==2
    assert not model.handles and not model.direct_views
    charged=model.counter['read_bytes']-model.initial
    assert charged==(model.total if env is candidate else 0)
    return dict(n=n,room=room,observed_model_requests=model.total,charged=charged,requests=len(model.steps),
        outcome=outcome,closed=model.closes,unmapped=model.unmaps)
def sequence(n):
    return [4100]+[2048]*n+[24]*8
def cost(n):return sum(sequence(n))
n=facts['extension']['enumerated_modules']
width=cost(n)
assert width==facts['missing_request']
original=exercise(previous,n,width-1)
assert original['outcome']=='ACCEPT' and original['charged']==0 and original['observed_model_requests']==43204
fits=exercise(candidate,n,width)
short=exercise(candidate,n,width-1)
assert fits['outcome']=='ACCEPT' and fits['charged']==width
assert short['outcome']=='T01_EXTENSION_READ_GUARD' and short['charged']==width-24
failures=[]
for step in range(1,len(sequence(n))+1):
    frontier=sum(sequence(n)[:step])
    failed=exercise(candidate,n,limit,step)
    refused=exercise(candidate,n,frontier-1)
    assert failed['outcome']=='FIRST_METADATA_FAILURE' and failed['requests']==step and failed['charged']==frontier
    assert refused['outcome']=='T01_EXTENSION_READ_GUARD' and refused['requests']==step-1
    assert refused['charged']==frontier-sequence(n)[step-1]
    failures.append(dict(index=step,failure=failed,one_short=refused))
retained=[]
for mode,expected in [('missing','MAPPING_ABSENT'),('duplicate','DUPLICATE_MODULE_MAPPING'),('link','FILE_SHAPE'),
                      ('changed','FILE_CHANGED'),('different','MAPPED_EXTENSION_BACKING')]:
    p=exercise(previous,n,limit,mutation=mode)
    q=exercise(candidate,n,limit,mutation=mode)
    assert p['outcome']==q['outcome'] and q['outcome'].endswith(expected)
    assert p['observed_model_requests']==q['charged']
    retained.append(dict(input=mode,result=q))
for num in (0,513):
    q=exercise(candidate,num,limit)
    assert q['outcome']=='T01_MODULE_CENSUS_LIMIT' and q['charged']==4100
    retained.append(dict(input=num,result=q))

samples=[]
for num in range(2,513):
    yes=exercise(candidate,num,cost(num))
    no=exercise(candidate,num,cost(num)-1)
    assert yes['outcome']=='ACCEPT' and yes['charged']==cost(num)
    assert no['outcome']=='T01_EXTENSION_READ_GUARD' and no['charged']==cost(num)-24
    samples.append([num,yes['charged'],no['charged'],yes['requests'],no['requests']])
assert len(samples)==511 and samples[-1][1]==facts['reserve_before_any_call']
assert samples[-1][1]-fits['charged']==facts['excess_on_19_modules']==1009664
delta=len(new.encode())-len(old.encode())
assert delta==350
for role,value in stage['candidate_loader_requests'].items():
    assert work['candidate_loader_requests'][role]-value==(delta if role in ('L','W') else 0)
assert sum(r['path']==files[target]['path'] for r in cfg['physical'][:110])==1
assert all(files[target]['path'] not in {x['path'] for x in doc(row)['rows']} for row in cfg['catalogues'].values())
gap=facts['corrected_comparison']['gap_plus_110']+delta*3
record=dict(schema='g2-v1303-metadata-guard-offline/1',anchor=ledger,scope=scope,attribution=facts_ref,candidate=work_ref,
    verifier=ref(Path(__file__),Path(__file__).read_bytes()),state='OFFLINE_GUARD_AND_FIRST_FAILURE_CONFIRMED',
    witness=dict(before=original,exact=fits,one_short=short),first_failure_and_room_checks=failures,
    retained_guards=retained,samples=samples,columns=['module_count','exact_charge','short_charge','exact_calls','short_calls'],
    conditional_gap_with_110_if_three_source_substitutions=gap,
    caveats=['No process, operating system mapping, protected source grant, or formal role was exercised. The substituting model returns the two fixed paths.',
             'Only byte requests in the specified extension routine. No deduction for current loader, transport, custody or failure paths.',
             'Three substitutions use historical V1279 sizes plus one current target body in the holder, one each in L and W. Other input widths are held fixed.'],
    formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,formal_dispatch_allowed=False,
    approved_limit=None,actual_formal_overrun='UNKNOWN')
seal('offline.json',record)
