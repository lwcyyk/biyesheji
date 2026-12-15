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

import sys
scope=checked(HERE/'SCOPE.md','110024a8c38415aed9236855b1c55be89a7090cdde4568884c4abdf73fe9beb6')
audit_ref=checked(ROOT/'G2_V1375_R56_ARCHIVE_AND_CONSUMER_BUDGET_V1'/'independent.json','d02447f9cebe27b5fc0c76ee188c4c378e6cea76b2ab11c423141514a06dc1ee')
tariff=doc(audit_ref)
assert tariff['anchor']==ledger and not tariff['ordinary_remaining'] and len(tariff['first_faults'])==7
archive_source=tariff['component'];archive_code=read(archive_source)
price_ref=tariff['source']
price=doc(price_ref)
assert price_ref['sha256']=='91a9a4489e7a301a2a5ac8c34a41b208d4eaaed1b23051fe119f0f661854b478' and price['ordinary_remaining']==0 and price['held']==price['released']==123
corpus=doc(price['inputs'])
grefs=corpus['group_inputs']
members=corpus['members']
assert corpus['catalogue']==corrected['catalogue'] and corpus['active_staged']==j['candidate']
assert corpus['checker']['sha256']=='f5d658498cb21c4492d70c895f37b9a3be26a1558115a7614ed2976458a2ff14'
original_control=read(corpus['checker'])
order=('ROOT','H','L','W')
profiles=book['local'];initial=doc(doc(acc("r56_V1353")['actual'])['ready'])['initial']
assert [len(profiles[k])for k in order]==[92,96,102,102] and len(initial)==17
assert all(x in group for group in profiles.values()for x in initial)
assert all(corrected['codec']in v for v in profiles.values())
assert not candidate['formal_loader_enabled'] and not candidate['protected_publication_done'] and not book['approved']
assert not book['execution_authorized'] and b'_QUALIFIED_LOADER_READY = False' in read(files['direct_loader.py'])
assert all(x['identity'] and x['sha256'] for x in roster) and len({x['identity']for x in roster})==111
assert all(x['bytes']==Path(x['path']).stat().st_size and x['links']==Path(x['path']).stat().st_nlink for x in roster)
assigned={}
for k in order:
    share={t['path']:t for g in members[k] for t in grefs[g]}
    matched=[t for t in profiles[k] if t['path'] in share]
    assert all(x==share[x['path']] and x not in initial for x in matched)
    assert len(matched)==(67 if k=='ROOT' else 75) and len(share)-len(matched)==4
    others=[t for t in profiles[k]if t not in matched and t not in initial]
    assert corrected['codec'] in others
    assigned[k]=dict(grouped_count=len(matched),grouped_bytes=sum(x['bytes']+1 for x in matched),
        ungrouped_count=len(others),ungrouped_bytes=sum(x['bytes']+1 for x in others))
assert sum(x['grouped_bytes']for x in assigned.values())==6266448
old_run=acc('r56_V1353')
assert old_run['state']=='UNKNOWN_NO_RETRY' and old_run['ordinary_remaining']==0
old_header=doc(doc(old_run['actual'])['intent'])
assert old_header['owner']['sha256']=='7f06f325a43e395288b4f80d5dbd7ab0c0ffbdebf9e60c7c5e5a8e6dc56090c9'
assert old_header['script']['sha256']=='ccff15f8861ecc00cd9b89c74c6b4d674252319ae86e34768413bf019a97984e'
template=read(old_header['script']).decode()
owner_template=read(old_header['owner']).decode()
original_owner=read(win['owner']).decode()
helper=win['helper'];kernel_source=win['kernel']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert win['owner']['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
assert kernel_source['sha256']=='55663d9d8389e63ad738592f48a4ea73a35bbb5152f08740401502ee07e0b36d'
read(helper);read(kernel_source)
matrix=checked(ROOT.parent/'2026-11-17_r54'/'R54_EIGHT_RESOURCE_ADMISSION_MATRIX.json','abad9393e4b3dd4982cfd386062c4b36eec18f62385dab8a9db64244df7feb08')
r2=doc(matrix)['rows'][1]
assert r2['approved_limit']is None and r2['proposed_limit']['inner_R52_proposal']['parent_win32_calls']==4096
limits={**win['limits'],'win32':2048}
assert limits==dict(io=10000,faults=37,callbacks=66,trace=20480,milestones=1280,directories=22,payload=2097152,win32=2048,handles=16)
job_settings=win['R5']
assert job_settings==dict(flags=0x308,active=4,per_process=134217728,aggregate=268435456,ws_min=204800,ws_max=67108864)
public={**win['public'],'candidate':files['targeted_validator.py']}
image=Path(win['python']);cwd=Path(win['cwd'])
assert cwd==ROOT.parent.parent/'auth-lifecycle' and image==Path(corpus['interpreter'])
assert corpus['abi']==files['g2_platform_abi.cp312-win_amd64.pyd']
def method(src,key):return next(q for q in ast.parse(src).body if getattr(q,'name',None)==key)
def part(t,k):return ast.get_source_segment(t,method(t,k))

adapter="\nclass LocalGroupedValidation:\n    \"\"\"A non-authorizing adapter for the exact rows of this ordinary data run.\"\"\"\n    def __init__(self,role,local,cfg,catalogue):\n        self.role=role\n        self.local=local\n        self.holder_checks=[]\n        self.pidset=dict(holder=local.info['holder'],recipient=local.info['recipient'])\n        self.used=set()\n        self.pending=True\n        self.normal_reads=0\n        self.normal_bytes=0\n        self.meter={}\n        self.bound_source=cfg['group_checker']\n        self.module=module(self.bound_source,'_current_group_data')\n        self.raw=read(cfg['group_control'])\n        test=json.loads(self.raw)\n        require(test['holder']==local.info['holder'] and test['eligible'] is False and\n                test['scope']==cfg['scope'] and test['end']==cfg['deadline_ns'],'BOUND_LOCAL_WINDOW')\n        table=self.module.MEMBERS[role]\n        self.items={r['path']:r for name in table for r in test['groups'][name]}\n        self.relevant={r['path']for r in catalogue['rows']if r['path'] in self.items}\n        require(len(self.relevant)==(67 if role=='ROOT'else 75),'CURRENT_ROLE_INTERSECTION')\n        for item in [self.bound_source,cfg['group_control'],*self.items.values(),*test['archives'].values()]:\n            original=local.rows[Path(item['path'])]\n            require(original['links']==1 and all(original[k]==item[k]for k in ('path','bytes','sha256'))\n                and ('identity'not in item or original['identity']==item['identity']),'SAME_PINNED_GROUP_INPUT')\n        self.machine=self.module.SourceBatch(role,self.module,self.raw,cfg['group_control']['sha256'],cfg['deadline_ns'],local.abi)\n        self.proof=self.machine.run(self.observe_pair)\n        require(self.machine.state=='BODIES_VERIFIED_ORIGINALS_HELD' and\n            sha256(wire(self.machine.ordered)).hexdigest()==cfg['ordered'][role],'SAME_WINDOW_PROOF')\n        values=list(self.machine.parts.values())\n        def sum_field(k):return sum(v['counts'][k]for v in values)\n        self.billed_pairs=len(self.holder_checks)+1\n        self.meter=dict(clock_attempts_reserved=self.billed_pairs,\n            native=sum(sum_field(k) for k in ('opened','closed','identity_calls','body_calls'))+7*self.billed_pairs,\n            io=sum(sum_field(k) for k in ('lstat','opened','closed','identity_calls','body_calls'))+7*self.billed_pairs+6,\n            read_bytes=sum_field('body_requests')+sum_field('metadata')+72*self.billed_pairs+\n                self.bound_source['bytes']+1+len(self.raw)+1)\n        self.pending=False\n    def observe_pair(self):\n        require(os.getppid()==self.local.info['parent']['pid'],'ACTUAL_PARENT')\n        pid=self.pidset['holder']['pid']\n        original=_winapi.OpenProcess(0x1000,False,pid)\n        try:owner=stamp(self.local.abi,original,pid)\n        finally:_winapi.CloseHandle(original)\n        current=stamp(self.local.abi,invoke(self.local.abi,'GetCurrentProcess'),os.getpid())\n        state=dict(holder=owner,recipient=current)\n        require(state==self.pidset,'SHARED_SOURCE_OWNER')\n        self.holder_checks.append(dict(process=state,at=time.perf_counter_ns()))\n        return state\n    def verify(self,row):\n        require(not self.pending and self.machine.state=='BODIES_VERIFIED_ORIGINALS_HELD','SUBJECT_READ_ORDER')\n        path=row['path']\n        if path not in self.relevant:\n            self.local.other(row)\n            self.normal_reads+=1\n            self.normal_bytes+=row['bytes']+1\n            return\n        require(row==self.items[path] and path not in self.used,'ASSIGNMENT_MISMATCH')\n        original=self.local.rows[Path(path)]\n        require(all(original[k]==row[k]for k in ('bytes','identity','sha256','path')) and original['links']==1,\n            'ISSUED_ORIGINAL_REQUIRED')\n        self.used.add(path)\n        self.local.nonshared+=1\n    def final(self):\n        require(self.used==self.relevant and len(self.used)+self.normal_reads==self.local.nonshared and\n                self.normal_bytes==self.local.reads,'COMPLETE_CATALOGUE_FLOW')\n        end=self.machine.finish(self.observe_pair,self.pidset)\n        require(len(self.holder_checks)==self.billed_pairs and self.machine.state=='DATA_VERIFIED_ONLY','RELEASE_BILL')\n        return dict(state=self.machine.state,proof=self.proof,identity_order=end,\n            part=self.machine.parts,measure=self.meter,unpacked_rows=len(self.used),other_count=self.normal_reads,\n            other_bytes=self.normal_bytes,pairs=self.holder_checks,extra_checks_only=4)\n"
prepare="\ndef done(x):\n    return {n:x[n] for n in ('path','bytes','sha256','identity')}\ndef packed_setup(stack,held,owner,until,intent):\n    payload=HERE/'actual'\n    payload.mkdir()\n    bag=archive.ArchiveWindow(payload,mod,stack)\n    origins={t['path']:t for t in roster}\n    seen=set()\n    archives={}\n    for key in ('A','B'):\n        class Collector:\n            def __init__(self):\n                self.z=zlib.compressobj(9)\n                self.data=bytearray()\n            def write(self,b):\n                self.data.extend(self.z.compress(b))\n                assert len(self.data)<=corpus['stream_proofs'][key]['profile'][3]\n                return len(b)\n        encoder=Collector()\n        for record in grefs[key]:\n            assert record['path'] not in seen and record['path'] in origins\n            target=Path(record['path'])\n            assert not target.lstat().st_file_attributes&0x400\n            fd,h=mod.original_source(stack,target)\n            facts,bill=mod.check_body(fd,h,record,copy=encoder)\n            st=os.fstat(fd)\n            assert st.st_nlink==1\n            held.append((fd,h,dict(path=str(target),**facts,**bill,links=1,mtime=st.st_mtime_ns)))\n            seen.add(record['path'])\n        encoder.data.extend(encoder.z.flush())\n        archives[key]=bag.store(key,bytes(encoder.data),price['streams'][key]['stream'])\n    assert len(seen)==79 and len(bag.originals)==2\n    for fd,h,r in bag.originals:\n        assert r['read_requested']==r['bytes']+1 and r['state']=='DATA_CHECKED_ORIGINAL_HELD'\n        held.append((fd,h,{**done(r),'links':1,'mtime':r['mtime'],'body_and_EOF_requested':r['read_requested'],'reads':len(r['reads'])}))\n    for t in roster:\n        if t['path']not in seen:guard(stack,held,Path(t['path']),t)\n    assert len(held)==113\n    known={Path(row['path']):row for _,_,row in held}\n    for item in [script,owner,helper,scope,inputs,j['candidate'],kernel_source,corrected['catalogue'],spec['builder'],\n                 spec['checker'],archive_source,*public.values()]:\n        p=Path(item['path'])\n        if p in known:assert known[p]['sha256']==item['sha256'] and known[p]['bytes']==item['bytes']\n        else:\n            guard(stack,held,p,item)\n            known[p]=item\n    control=save('group_control.json',dict(schema='g2-r56-current-ab-data/1',scope=scope,holder=doc(intent)['holder'],\n        eligible=False,fixture_only=True,role_starts=0,groups=grefs,archives=archives,end=until))\n    assert control['bytes']<=49152\n    guard(stack,held,Path(control['path']),control)\n    catalogues={}\n    for role in order:\n        cert=save(role+'.catalogue.json',dict(role=role,formal_dispatch_allowed=False,ordinary=True,rows=profiles[role]))\n        catalogues[role]=cert\n        guard(stack,held,Path(cert['path']),cert)\n    recheck(held)\n    all_rows=[r for _,_,r in held]\n    assert len(all_rows)==len({r['identity']for r in all_rows})\n    conf=dict(intent=intent,holder=doc(intent)['holder'],physical=all_rows,catalogues=catalogues,\n        public=public,files=files,initial=initial,limits=limits,deadline_ns=until,python=str(image),cwd=str(cwd),\n        script=script,abi=files['g2_platform_abi.cp312-win_amd64.pyd']['path'],held_at=now(),formal_role_starts=0,\n        scope=scope,ordered=corpus['ordered_identity_sha256'],group_control=control,group_checker=spec['checker'])\n    ready=save('ready.json',conf)\n    guard(stack,held,Path(ready['path']),ready)\n    return ready,conf,bag\n"

def patch(txt,a,b):
    assert txt.count(a)==1,(a,txt.count(a))
    return txt.replace(a,b,1)
code=patch(template,'def prepare_subject(role,cfg,local,token):',adapter+'\ndef prepare_subject(role,cfg,local,token):')
code=patch(code,'    for rec in extra:',"""    extra.append(cfg['group_checker'])
    for rec in extra:""")
code=patch(code,'    start_local_origin(role,cfg,target,catalogue,local)',"""    local.groups=LocalGroupedValidation(role,local,cfg,catalogue)
    start_local_origin(role,cfg,target,catalogue,local)""")
code=patch(code,"shared.read_catalogue(role,cert,catalogue['rows'],local.other)","shared.read_catalogue(role,cert,catalogue['rows'],local.groups.verify)")
code=patch(code,"    origin_checks.append(row)","""    row['entered_paths']=[p for _,p,_ in old if p and Path(p).is_absolute()] if phase in ('initial','after_catalogue','provider','R52-MF-T01/BASE') else None
    origin_checks.append(row)""")
code=patch(code,"    method({'files':origin_rows})","""    try:method({'files':origin_rows})
    except BaseException:
        row['unlisted_paths']=[p for _,p,_ in old if p and Path(p).is_absolute() and str(Path(p))not in {x['path']for x in origin_rows} and str(Path(p))!=target.SELF]
        raise""")
code=patch(code,"        io=calls+local.nonshared*3","""        gcounters=local.groups.meter
        io=calls+local.groups.normal_reads*3+gcounters['io']
        calls+=gcounters['native']""")
code=patch(code,"+local.reserved['native_metadata_read_bytes']+5*72","+local.reserved['native_metadata_read_bytes']+5*72+gcounters['read_bytes']")
code=patch(code,"        after=shared.state","""        result['group_receipt']=local.groups.final()
        after=shared.state""")
code=code.replace('--catalogue-once','--joined-archive-once')
for k in ('workload','owner_budget','drain','launch','role_launch','census','Local','restrict'):
    assert ast.dump(method(template,k))==ast.dump(method(code,k)),k
assert all(key in code for key in ('not loader._QUALIFIED_LOADER_READY','SHARED_CATALOGUE_SUCCESS_SCOPE','native.native_return_slots',
        'target.verify_t01_extension_images(native)','target.observe_t01_loaded_paths()'))
compile(code,'integrated.py','exec')
script=ref(HERE/'integrated.py',code.encode())
module_ref=ref(HERE/'source_batch.py',original_control)
fixed=dict(schema='g2-v1376-r56-integrated-ordinary/1',scope=scope,anchor=ledger,reader_qualification=price_ref,
    holder_qualification=audit_ref,prior_template=old_run['actual'],builder=make(Path(__file__)),checker=module_ref,
    stage=j['candidate'],catalogue=corrected['catalogue'],group_members=members,planned_consumer_intersection=assigned,
    primary_count=len(roster),primary_ref=doc(corrected['actual'])['originals'],script=script,
    matrix=matrix,limits=limits,job=job_settings,policy_approved=False,grant=None,formal_dispatch_allowed=False,
    formal_role_starts=0,quota_each=1,ordinary_members=4,automatic_retries=0,archive=archive_source)
fixed_ref=ref(HERE/'frozen.json',encode(fixed))
setup_source=Path(__file__).read_text('utf8').split('\nadapter=')[0]+f"""
import zlib
inputs=checked(HERE/'frozen.json','{fixed_ref['sha256']}')
spec=doc(inputs)
assert spec['scope']==scope and spec['anchor']==ledger and spec['stage']==j['candidate'] and spec['catalogue']==corrected['catalogue']
assert spec['reader_qualification']==price_ref and spec['holder_qualification']==audit_ref
assert not spec['policy_approved'] and spec['grant']is None and not spec['formal_dispatch_allowed']
assert spec['limits']==limits and spec['job']==job_settings and spec['quota_each']==1 and spec['matrix']==matrix
assert spec['planned_consumer_intersection']==assigned and spec['archive']==archive_source and spec['primary_count']==111
assert read(spec['checker'])==original_control
read(spec['builder'])
script=spec['script']
code=read(script).decode()
for subject in ('workload','owner_budget','drain','launch','role_launch','census','Local','restrict'):
    assert ast.dump(method(template,subject))==ast.dump(method(code,subject))
"""
runtime_text=owner_template[owner_template.index('import ctypes,types,sys,subprocess,time,msvcrt,_winapi'):]
runtime_text=runtime_text[:runtime_text.index('def prepare(stack,')]+"""
archive=types.ModuleType('data_only_archive')
archive.__file__=archive_source['path']
exec(compile(archive_code,archive.__file__,'exec',dont_inherit=True),archive.__dict__)
"""+prepare+'\n'+runtime_text[runtime_text.index('def run_tree('):]
runtime_text=patch(runtime_text,"assert sys.argv[1:]==['--one-v1337-catalogue'] and not live.exists()", "assert __debug__ and sys.argv[1:]==['--single-integrated-window'] and not (HERE/'actual').exists() and not live.exists()")
runtime_text=patch(runtime_text,"ready,conf=prepare(stack,held,owner,deadline,purpose)","ready,conf,bag=packed_setup(stack,held,owner,deadline,purpose)")
runtime_text=patch(runtime_text,"                finally:\n                    recheck(held)","""                finally:
                    recheck(held)
                    assert bag.finish()==2
                    result['archives']=save('archive-hold.json',dict(terminal=bag.state,items=bag.receipts,at=now()))""")
runtime_text=patch(runtime_text,'g2-v1353-current-catalogue-and-cache/1','g2-v1376-live-grouped-catalogue-and-same-W/1')
runtime_text=patch(runtime_text,"result['state']='ORDINARY_NESTED_FOUR_AND_W_PROFILE_RETURNED'","""seen={k:doc(result['reports'][k+'.actual.json']) for k in order}
        assert all(x['group_receipt']['state']=='DATA_VERIFIED_ONLY' for x in seen.values())
        assert seen['L']['used']['win32']+seen['W']['used']['win32']<=4096
        result['state']='ORDINARY_INTEGRATED_ARCHIVE_AND_W_RETURNED'""")
owner_source=setup_source+runtime_text
for k in ('run_tree','exercise','check_handle','snapshot','sample','make_job'):
    assert ast.dump(method(owner_source,k))==ast.dump(method(owner_template,k))
compile(owner_source,'owner.py','exec')
assert 'import sys' in owner_source and 'import zlib' in owner_source
create(HERE/'source_batch.py',original_control)
create(HERE/'integrated.py',code.encode())
create(HERE/'frozen.json',encode(fixed))
create(HERE/'owner.py',owner_source.encode())
print(make(HERE/'owner.py'),script,fixed_ref)
