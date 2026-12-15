"""Current indexed public file reads only; no role, approval, subject or launcher entry."""
import ast,hashlib,stat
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
ledger=checked(ROOT/"G2_V1197_PARTIAL_LEDGER_V1.json","d400d1e86787731e532e1583802284b3a1ed89eb10b4f6af766ad2d065b48653")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1197'
assert prior['acceptance']['sha256']=='a774334d13f150f9dbc54382aa3d1ead5b37ebc0c27745a45cf796ab2221c88a'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
guard=checked(ROOT/'G2_V1201_R56_FROZEN_TRACE_AND_WITNESS_V1/trace_guard.actual.json',
              '171d66b7211f812e5b650a03de49db570a87939a0dc325218afe2623f5dd73fa')
raw_guard=doc(guard)
assert raw_guard['anchor']==ledger
r56=a['r56_V1164_required_T01_source_rows_and_R2']
account=doc(r56['report'])
lists=doc(r56['projected_rows_only'])
catalogue=doc(account['sources']['V942'])
trace=doc(account['sources']['V1136'])
assert not lists['approved'] and not lists['execution_authorized']
def row(filename):
    selected,=[r for r in catalogue['source_rows'] if Path(r['path']).name==filename]
    return {k:selected[k] for k in ('path','bytes','sha256')}
code_refs={n:row(q) for n,q in {'L_W':'targeted_validator.py','H':'trusted_h.py','ROOT':'root_provider.py',
                                'shared':'shared_runtime_catalogue.py'}.items()}
assert code_refs['L_W']==raw_guard['sources']['worker']
shared=read(code_refs['shared']).decode()
assert 'if path not in self.shareable:' in shared and 'read_original(row)' in shared
host=read(code_refs['H']).decode()
worker=read(code_refs['L_W']).decode()
assert 'rows[1]["approved_limit"]["host_io_calls"] + inner_io' in host
assert 'joint_explicit_calls"] <= 10000' in host and 'self.take("io", IO_STATE["calls"])' in host
assert 'self.take("io", PRE_IO["calls"])' in worker and 'policy["resources"]' in worker
root=read(code_refs['ROOT']).decode()
assert 'external_and_implicit' in root and 'joint_named_read_snapshot' in root
active={Path(p) for p in catalogue['proposed_shared_image_rows']}
assert len(active)==17
def components(tag):
    c=ast.parse(host if tag=='H' else worker)
    constants={'BASE','RESEARCH','R52','R52_LOCK_SHA','CASE_VARIANTS','PYTHON','SELF','DRIVER','RUNNER',
               'SUPERVISOR','PROTECTION_SDK','ROOT_PROVIDER_PATH','DIRECT_COMPONENT_PATHS','VALIDATOR',
               'R54_LOCK','R55_LOCK','R54_LOCK_SHA','R55_LOCK_SHA','R56_ROOT','RUNNER_SHA','SUPERVISOR_SHA',
               'DRIVER_SHA','VALIDATOR_SHA','PYTHON_SHA','DIRECT_LOADER'}
    readers={'AdmissionError','require','io_call'}
    readers|={'safe_path','pinned','bounded_read','document'} if tag=='H' else {'checked_path','read_pin','read_bytes','read_r52'}
    pieces=[]
    for n in c.body:
        if isinstance(n,ast.Assign) and len(n.targets)==1 and getattr(n.targets[0],'id',None) in constants:pieces.append(n)
        if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in readers:pieces.append(n)
    assert {getattr(q,'name',None) for q in pieces if hasattr(q,'name')}==readers
    ns=dict(os=os,stat=stat,hashlib=hashlib,json=json,Path=Path,ACTIVE_BUDGET=None)
    exec(compile(ast.Module(body=pieces,type_ignores=[]),'public_reader_only','exec'),ns)
    return ns
def measure(tag):
    env=components(tag)
    counter={'calls':0,'read_bytes':0}
    if tag=='H':
        counter['budget']=None
        env['IO_STATE']=counter
        read_pin=env['pinned']
    else:
        env['PRE_IO']=counter
        read_pin=env['read_pin']
    details=[]
    def read_source(group,ref):
        path=Path(ref['path'])
        n,b=counter['calls'],counter['read_bytes']
        observed=read_pin(ref)
        inc=counter['calls']-n
        width=counter['read_bytes']-b
        assert len(observed)==ref['bytes'] and digest(observed)==ref['sha256'] and width==len(observed)+1
        assert inc>=2*len(path.parts)+5
        details.append(dict(group=group,leaf=path.name,path=ref['path'],size=len(observed),sha256=ref['sha256'],
                            calls=inc,read_requested=width,extra_alias_checks=inc-2*len(path.parts)-5))
    scope_rows=lists['H' if tag=='H' else 'L_W_shared']['files']
    assert {Path(k['path']) for k in scope_rows}>=active
    for ref in scope_rows:
        if Path(ref['path']) not in active:read_source('unshared',ref)
    mandatory=['SELF','DRIVER','RUNNER','SUPERVISOR','PYTHON']
    if tag=='H':mandatory.insert(1,'VALIDATOR')
    for key in mandatory:
        name=env[key]
        p=Path(name)
        if key=='SELF':ref=code_refs['H' if tag=='H' else 'L_W']
        elif key=='PYTHON':ref=row('python.exe')
        elif key=='VALIDATOR':ref=code_refs['L_W']
        else:ref=dict(path=name,bytes=p.stat().st_size,sha256=env[key+'_SHA'])
        assert ref['path']==name
        read_source('fixed_source',ref)
    if tag in ('H','L'):read_source('root_provider',code_refs['ROOT'])
    if tag=='H':
        for key in ('R55_LOCK','R54_LOCK'):
            path=Path(env[key])
            read_source('historic_locks',dict(path=str(path),bytes=path.stat().st_size,sha256=env[key+'_SHA']))
    else:
        before=counter['calls'],counter['read_bytes']
        pins=env['read_r52']()
        assert pins['R52_MINIMAL_RESOURCE_BUDGET.json']['resources'][0]['proposed_maximum']==raw_guard['R52_proposed_only']
        details.append(dict(group='r52_original_control_group',leaf='six distinct R52 reads',
                 calls=counter['calls']-before[0],read_requested=counter['read_bytes']-before[1]))
    sums={}
    for group in sorted({x['group'] for x in details}):
        values=[x for x in details if x['group']==group]
        sums[group]=dict(files=6 if group=='r52_original_control_group' else len(values),
                         calls=sum(x['calls'] for x in values),read_requested=sum(x['read_requested'] for x in values))
    assert sum(item['calls'] for item in sums.values())==counter['calls']
    assert sum(item['read_requested'] for item in sums.values())==counter['read_bytes']
    prefix=trace['roles'][tag]['role_receipt']['prefix']['named_loader_charge']
    return dict(files=details,groups=sums,explicit_reads=counter['read_bytes'],explicit_calls=counter['calls'],
                separate_loader_prefix_calls=prefix['io'],separate_loader_reads=prefix['read_bytes'])
measurements={t:measure(t) for t in ('H','L','W')}
observed_calls=sum(row['explicit_calls'] for row in measurements.values())
observed_requested=sum(row['explicit_reads'] for row in measurements.values())
loader_calls=sum(row['separate_loader_prefix_calls'] for row in measurements.values())
loader_bytes=sum(row['separate_loader_reads'] for row in measurements.values())
ordinary=trace['W_workload']['budget']
assert ordinary['io']==3944 and loader_calls==285
assert measurements['L']['groups']['unshared']==measurements['W']['groups']['unshared']
unshared=sum(t['groups']['unshared']['read_requested'] for t in measurements.values())
other_reads=observed_requested-unshared
accounted=observed_calls+loader_calls+ordinary['io']
report=dict(schema='g2-v1202-r56-public-reader-projection/1',state='ORDINARY_PUBLIC_READER_MEASUREMENT_ONLY',
  anchor=ledger,sources=code_refs,trace_guard=guard,input_projection=r56['projected_rows_only'],
  R52=raw_guard['sources']['R52_lock'],catalogue=account['sources']['V942'],ordinary_W=account['sources']['V1136'],
  measured=measurements,three_reader_calls=observed_calls,three_reader_requests=observed_requested,
  source_bodies_outside_unshared_lists=other_reads,three_prefix_calls=loader_calls,three_prefix_bytes=loader_bytes,
  W_workload_io_for_sensitivity=ordinary['io'],selected_three_role_io_if_same_W_component_reproduced=accounted,
  selected_margin_to_10000=10000-accounted,
  scope=['Direct read-only calls of existing H, L and W public-file readers, one counter per role. No formal catalogue grants.',
     'Workload I/O is a separate V1136 ordinary meter. Its explicit charges, not the overlapping PRE_IO counter, are used once in the sensitivity sum.',
     'The 10000 joint explicit-call check applies to H plus the launcher and worker allocations. ROOT sources, outer issuer and implicit reads require separate treatment.',
     'Control references, signed policy, certificates, remaining admission, launch, archive and all first failures still require costs.',
     'The historical V1164 32 MiB projection is held separately. Do not add these three whole reader totals to that prior scenario.'],
  actual_formal_overrun='UNKNOWN',formal_native_starts=0,formal_native_remaining=1,
  formal_R56_starts=0,formal_dispatch_allowed=False,protected_writes=0)

target=HERE/'reader_calls.actual.json'
body=encode(report)
if target.exists():assert target.read_bytes()==body
else:create(target,body)
print(json.dumps([ref(target,body),ref(Path(__file__),Path(__file__).read_bytes()),
 {k:r['groups'] for k,r in measurements.items()},observed_calls,observed_requested,accounted]))
