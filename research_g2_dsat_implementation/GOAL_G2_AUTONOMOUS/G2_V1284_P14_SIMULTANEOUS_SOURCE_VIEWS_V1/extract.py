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
ledger=checked(ROOT/"G2_V1282_PARTIAL_LEDGER_V1.json","4c45f433949ae6381474fde3f00a2d69c86265df28dbf95fd0a98320180689a4")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1282'
assert prior['acceptance']['sha256']=='196410064bacfe295d2d46ae910860b2307c5d20964de8e1490b46a9af053cb7'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
if not __debug__:raise RuntimeError("assertions required")
selection=a['native_V1150_current_console_draft_and_ordinary_source_window']
route=doc(selection['source_route'])
units=route['selected_components']
inactive=doc(selection['unapproved_base'])
assert not inactive['dispatch_enabled'] and inactive['formal_approved_resources']==a['formal_approved_resources']
p14,=[item for item in inactive['protected_role_objects'] if item['role']=='P']
assert p14['sha256']=='7668a341d4ac3e6b716e8877342e809217a053cce5542d64848f205926529c63'
program=read(p14).decode('utf8')
def literal(src,key):
    node,=[n for n in ast.parse(src).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)==key]
    return ast.literal_eval(node.value)
assert literal(program,'SELF')==p14['path'] and literal(program,'ROLES')==('P','H_s','L_s','W_s')
native=a['native_issuer_trace_guard_successor']['native_same_build']
chain=doc(native)
layout=a['native_V988_current_role_R3_window']['output_layouts']
floors=doc(layout)
for role in ('S','ROOT','Entry','issuer'):
    record=chain['builds'][role]
    assert record['exit']==0 and read(record['binary'])==read(units[role])
    assert read(floors['roles'][role]['original_source'])==read(record['source'])
    prior_role,=[v for v in inactive['protected_role_objects'] if v['role']==role]
    assert all(prior_role[k]==units[role][k] for k in ('identity','bytes','sha256','path'))
super_src=read(chain['builds']['S']['source']).decode('utf8')
assert super_src.count(p14['sha256'])>=2 and 'supervisor_source_sha256' in super_src
baseline=checked(ROOT/'G2_NATIVE_INPUT_V415_PHYSICAL_DRAFT_V1'/'stage_actual.json','582d2bee927f7ea87773e02758f9a4f3053c2c06c9950981ea4f6b1815f9b454')
prior_docs=doc(baseline)['documents']
policy0=doc(prior_docs['policy_template.json'])
runtime0=doc(prior_docs['runtime_certificate.json'])
capacity0=doc(prior_docs['capacity_certificate.json'])
assert not any(x['approved'] for x in (policy0,capacity0,runtime0))
assert policy0['source']['sha256']==runtime0['source_sha256']==capacity0['source_sha256']!=p14['sha256']
assert policy0['supervision']['supervisor_source_sha256']!=units['S']['sha256']
py=policy0['python']
assert py['path']==literal(program,'PYTHON') and py['sha256']==literal(program,'PYTHON_SHA')
assert runtime0['code_archive']['sha256'] in program
def compact(info):
    return {key:info[key] for key in ('path','bytes','sha256')}
def same_bytes(info):
    return read(compact(info))
for row in (py,runtime0['frozen_code_provider'],*runtime0['files']):same_bytes(row)
assert len(runtime0['code_archive']['members'])==64
archive=next(x for x in runtime0['files'] if x['path']==runtime0['code_archive']['path'])
assert all(archive[k]==runtime0['code_archive'][k] for k in ('bytes','sha256','path'))
scope=checked(ROOT/'G2_V1283_NATIVE_CURRENT_P14_WORKSPACE_INPUTS_V1'/'SCOPE.md','9081fec63a7a0f8e4951ea6932be8cc059fee3e30764489f60e29d89f66566db')
inputs=checked(ROOT/'G2_V1283_NATIVE_CURRENT_P14_WORKSPACE_INPUTS_V1'/'current_inputs.json','20ca7d2392aa855e4994590edf36a9c77ee3615175f84990e99a65e49524d1b6')
current=doc(inputs)
assert current['anchor']==ledger and current['scope']==scope and current['P14']==p14
rt,cap,pol=current['updated']
runtime,capacity,policy=map(doc,current['updated'])
assert all(not x['approved'] and x['source_sha256']==p14['sha256'] for x in (runtime,capacity))
assert policy['runtime_certificate']==rt==capacity['runtime_certificate_ref'] and policy['capacity_certificate']==cap
assert policy['source']==compact(p14) and not policy['execution_authorized'] and not policy['approved']
assert policy['supervision']['supervisor_source_sha256']==units['S']['sha256']
assert all(r['approved_limit'] is None and r['approval_status']=='PENDING' for r in policy['resources'])
for item in current['program_inputs']:read(item)

names=['runtime','_source_view_file_open','_source_view_lines','_source_view_prepare','need','Refusal']
def index(code):return {n.name:n for n in ast.parse(code).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
originals=index(program)
header="import sys\nSELF="+repr(p14['path'])+"\nPYTHON="+repr(py['path'])+"\nREFERENCE="+repr(rt)+"\nSOURCE="+repr(compact(p14))+"\n"
definitions='\n\n'.join(ast.get_source_segment(program,originals[name]) for name in names)
text=header+definitions+'\n\n'+"def read_known(record):\n    with Path(record['path']).open('rb',buffering=0) as fd:\n        raw=fd.read(record['bytes']+1)\n    assert len(raw)==record['bytes'] and hashlib.sha256(raw).hexdigest()==record['sha256']\n    return raw\n\ndef size_graph():\n    raw=INPUT['_source_raw']\n    lines=INPUT['_source_lines']\n    kinds={}\n    seen=set()\n    def walk(v):\n        ident=id(v)\n        if ident in seen:return 0\n        seen.add(ident)\n        name=type(v).__name__\n        n=sys.getsizeof(v)\n        kinds[name]=kinds.get(name,0)+n\n        if type(v) is dict:\n            for k,x in v.items():\n                n+=walk(k)+walk(x)\n        elif type(v) is tuple:\n            for item in v:n+=walk(item)\n        else:assert type(v) in (bytes,str)\n        return n\n    raw_size=walk(raw)\n    line_size=walk(lines)\n    assert raw_size+line_size==sum(kinds.values())\n    return dict(total=raw_size+line_size,raw_objects=raw_size,incremental_line_objects=line_size,\n                count=len(seen),by_type=kinds)\n\ndef snapshot():\n    assert INPUT['_source_view_state']=='READY'\n    assert len(INPUT['_source_lines'])==65 and len(INPUT['_source_raw'])==2\n    h=hashlib.sha256()\n    length=count=0\n    for path,lines in INPUT['_source_lines'].items():\n        assert type(lines) is tuple\n        h.update(path.encode('utf8')+b'\\0')\n        for item in lines:\n            b=item.encode('utf8')\n            h.update(b)\n            length+=len(b)\n            count+=1\n        h.update(b'\\0')\n    assert count==INPUT['_source_view_line_count']\n    return dict(graph=size_graph(),raw_payload=sum(len(x) for x in INPUT['_source_raw'].values()),\n        raw_id=id(INPUT['_source_raw']),lines_id=id(INPUT['_source_lines']),\n        entries=len(INPUT['_source_lines']),utf8_before_normalization=INPUT['_source_view_bytes'],\n        normalized_bytes=length,lines=count,sha256=h.hexdigest())\n\ndef emit(kind,row):\n    data=json.dumps(dict(kind=kind,slot=SLOT,pid=os.getpid(),time_ns=time.perf_counter_ns(),observation=row),\n        separators=(',',':')).encode('ascii')+b'\\n'\n    assert len(data)<1500 and sys.stdout.buffer.write(data)==len(data)\n    sys.stdout.buffer.flush()\n\nif __name__=='__main__':\n    assert __debug__ and sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode\n    assert len(sys.argv)==3 and sys.argv[1]=='--ordinary-source-view' and sys.argv[2] in ('one','two','three','four')\n    SLOT=sys.argv[2]\n    runtime()\n    assert Path(sys.executable)==Path(PYTHON)\n    emit('boot',dict(version=sys.version.split()[0],view=INPUT['_source_view_state']))\n    assert sys.stdin.buffer.read(1)==b'B'\n    origin=json.loads(read_known(REFERENCE))\n    assert not origin['approved'] and not origin['closure_verified'] and origin['source_sha256']==SOURCE['sha256']\n    INPUT['_source_raw'][SELF]=read_known(SOURCE)\n    INPUT['_source_raw'][origin['code_archive']['path']]=read_known(origin['code_archive'])\n    _source_view_prepare(origin)\n    retained=snapshot()\n    emit('ready',retained)\n    assert sys.stdin.buffer.read(1)==b'Q'\n    check=snapshot()\n    assert check==retained\n    emit('intact',check)\n    assert sys.stdin.buffer.read(1)==b'E'\n    assert INPUT['_source_view_state']=='READY' and id(INPUT['_source_raw'])==retained['raw_id'] and id(INPUT['_source_lines'])==retained['lines_id']\n    emit('closed_window',dict(same_objects=True,original_main_calls=0,role_calls=0))\n"
assert all(ast.dump(originals[n])==ast.dump(index(text)[n]) for n in names)
assert not set(index(text))&{'entered_main','main','admit','controller','child_role','Native','Bus','Meter'}
compile(text,'<bounded-source-objects>','exec')
raw=text.encode('utf8')
target=HERE/'measure_objects.py'
if target.exists():assert target.read_bytes()==raw
else:create(target,raw)
print(json.dumps(ref(target,raw)))
