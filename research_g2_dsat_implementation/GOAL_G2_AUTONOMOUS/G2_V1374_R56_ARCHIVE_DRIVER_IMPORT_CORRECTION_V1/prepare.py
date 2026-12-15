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

import ast,types
def make(p):return ref(p,p.read_bytes())
source=checked(ROOT/'G2_V1372_R56_CURRENT_FOUR_ORIGINALS_AUDIT_V1'/'independent.json','91a9a4489e7a301a2a5ac8c34a41b208d4eaaed1b23051fe119f0f661854b478')
measured=doc(source)
assert measured['anchor']==ledger and measured['ordinary_remaining']==0 and measured['formal_credit']==0
spec=doc(measured['inputs'])
previous=doc(measured['source'])
assert spec['execution_authorized'] is False and previous['state']=='FOUR_CURRENT_SOURCE_READERS_TERMINAL'
stage=ROOT/'G2_V1373_R56_SINGLE_VERIFIED_ARCHIVE_READBACK_V1'
scope=checked(stage/'SCOPE.md','3cae5bd993961147e09072198bdab15ef4df3600ae4dc61fa959e644d69e0a21')
candidate=checked(stage/'archive_window.py','f3d61cd3933e5fc8ebeaf39458d1383582ff17a6c901f67d8bfb0e4c18efd789')
assert spec['helper']['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert spec['measurement_tools']['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
def module(rec,name):
    lib=types.ModuleType(name)
    lib.__file__=rec['path']
    exec(compile(read(rec),lib.__file__,'exec',dont_inherit=True),lib.__dict__)
    return lib
parts={k:q['stream'] for k,q in measured['streams'].items()}
assert set(parts)=={'A','B'} and parts['A']['bytes']==429436 and parts['B']['bytes']==45213
assert sum(x['bytes'] for x in parts.values())==474649
commands=read(candidate)
tree=ast.parse(commands)
assert not any(isinstance(t,ast.Call) and ast.unparse(t.func).endswith(('read_bytes','.open_code')) for t in ast.walk(tree))

old=checked(stage/'exercise.py','907c17ea828e24773dfcbf78609e3150cbe7423a3ec2a4d1a397c336d3ffec19')
original=read(old).decode('utf-8')
report=make(HERE/'prior_entry.stderr.txt')
s=read(report).decode()
assert "NameError: name 'sys' is not defined" in s and "line 172, in main" in s and "sys.argv[1:]" in s
assert not (stage/'actual').exists() and not (HERE/'actual').exists()
assert original.count('import time,traceback')==1
fixed=original.replace('import time,traceback','import time,traceback,sys')
def functions(t):return {n.name:ast.dump(n) for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)}
assert functions(fixed)==functions(original)
main=next(t for t in ast.parse(original).body if getattr(t,'name',None)=='main')
assert main.body[0].lineno==172 and isinstance(main.body[0],ast.Assert)
assert ast.unparse(main.body[1])=='folder.mkdir()'
assert 'sys' in [n.name for t in ast.parse(fixed).body if isinstance(t,ast.Import)for n in t.names]
assert 'sys' not in [n.name for t in ast.parse(original).body if isinstance(t,ast.Import)for n in t.names]
dest=HERE/'exercise.py'
compile(fixed,str(dest),'exec')
record=dict(schema='g2-v1374-archive-driver-import-only/1',anchor=ledger,previous=old,issue=report,
    origin='Exact text retained from local command result. No prior external-process receipt was issued.',prior_exit=1,
    state='PRIOR_COMMAND_FAILED_BEFORE_SUITE_CREATION',original_directory_absent=True,
    role_starts=0,archived_case_starts=0,formal_native_starts=0,ordinary_case_quota_unconsumed=1,
    target=ref(dest,fixed.encode()),scope=scope,component=candidate,functions_unchanged=sorted(functions(fixed)),new_import='sys')
create(HERE/'entry_failure.json',encode(record))
create(dest,fixed.encode())
print(make(HERE/'entry_failure.json'),make(dest))