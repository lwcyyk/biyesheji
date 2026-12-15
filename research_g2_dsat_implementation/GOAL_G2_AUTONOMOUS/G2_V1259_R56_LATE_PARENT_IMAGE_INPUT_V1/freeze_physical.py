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
ledger=checked(ROOT/"G2_V1256_PARTIAL_LEDGER_V1.json","1f51b79886d6758b9367716d48374fa0ab361346ad5803139b94b32df7130832")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1256'
assert prior['acceptance']['sha256']=='8a4f2d54cc91e874c1d7dce3d073e3e05ed715ca86a5c02682d4c1ffd346eed7'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
staged=a['r56_V1221_to_V1223_image_profile_and_staged_set']['prepared_only']
bundle=doc(staged)
assert staged['sha256']=='7da02379d1e41eab7e2fbb614ebe94075f4ae7d501b63385d5dbde6b6dcb18d6'
assert not bundle['formal_loader_enabled'] and not bundle['protected_publication_done']
catalogue=doc(bundle['V942'])
lock=a['r56_V1229_to_V1232_grouped_comparison']['groups']
manifest=doc(lock)
assert lock['sha256']=='de5d96e673de42f3b984bea5abaf978f295c92d430814d0151da08005c28dda3' and manifest['staged']==staged
records=manifest['sources']
inputs={Path(r['path']):r for r in records}
assert len(inputs)==len({r['identity'] for r in records})==110
files={Path(x['path']).name:x for x in bundle['files']}
assert len(files)==22
for key,row in files.items():
    assert all(inputs[Path(row['path'])][k]==row[k] for k in ('bytes','sha256'))
abi=Path(files['g2_platform_abi.cp312-win_amd64.pyd']['path'])
shared={abi if 'g2_platform_abi.' in name else Path(name) for name in catalogue['proposed_shared_image_rows']}
extra=Path(catalogue['exact_apphelp_source']['path'])
assert len(shared)==17 and extra not in shared and inputs[extra]['links']==2 and extra.name.lower()=='apphelp.dll'
def select(paths):return [{k:inputs[path][k] for k in ('path','bytes','identity','sha256')} for path in sorted(paths)]
sets={'fixed_17':select(shared),'fixed_18':select(shared|{extra})}
t01=select({Path(o['path']) for o in catalogue['current_T01_originals']})
assert len(t01)==6 and all(inputs[Path(r['path'])]['links']==1 for r in t01)
python=Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe')
assert inputs[python]['sha256']=='50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869'
project=ROOT.parent.parent/'auth-lifecycle'
assert project==Path(r'D:\毕业设计\auth-lifecycle') and project.is_dir()
owner=checked(ROOT/'G2_V1257_R56_STAGED_NESTED_PREFIX_AND_T01_V1'/'actual'/'outside.actual.json',
 'aa296b3e9e979e045e2b4e229865469c259d453f57c30c93adcef18139c8665d')
scope=doc(owner)
intent=doc(scope['intent']);cfg=doc(scope['ready'])
assert scope['state']=='NESTED_PREFIX_OBSERVATIONS_RECORDED' and intent['anchor']==ledger
assert scope['remaining']==scope['automatic_retries']==scope['formal_R56_starts']==scope['formal_native_starts']==scope['driver_invocations']==0
assert not scope['formal_dispatch_allowed'] and scope['formal_native_remaining']==1
assert intent['inputs']==lock and intent['build']==staged and intent['quota_per_prefix']==1
for k in ('owner','helper','scope','script'):read(intent[k])
assert cfg['intent']==scope['intent'] and cfg['loader']==files['direct_loader.py'] and cfg['script']==intent['script']
assert cfg['cwd']==str(project) and cfg['abi']==str(abi) and cfg['python']==str(python)
assert cfg['fixed_17']==sets['fixed_17'] and cfg['fixed_18']==sets['fixed_18'] and cfg['t01']==t01
assert cfg['formal_role_starts']==0 and cfg['mode']=='ordinary_component_only'
prior_proof=checked(ROOT/'G2_V1258_R56_NESTED_PREFIX_INDEPENDENT_WINDOW_V1'/'nested.actual.json','a4e5eacbb68af23860add3bf4b2729504cfb6535fa6d16dd14a3905966f2012c')
observed=doc(prior_proof)
assert observed['anchor']==ledger and observed['owner']==owner and observed['ordinary_remaining']==0
for item in observed['inventory']:read(item)
assert not observed['terminal_backing_confirmed_in_these_parents']
assert observed['initial_identity_matches']==68
kernel=Path(r'C:\Windows\System32\kernel.appcore.dll')
assert kernel==Path(observed['extra_terminal_only_name']) and kernel not in inputs
literal=Path(r'C:\Windows\SYSTEM32\kernel.appcore.dll')
assert literal==kernel
assert all([str(literal)]==observed['terminals'][key]['later_names'] for key in ('ROOT','H','L'))

import types,stat
from contextlib import ExitStack
helper=manifest['helper']
assert helper==intent['helper'] and helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
utils=types.ModuleType('_local_validation_only')
utils.__file__=helper['path']
exec(compile(read(helper),utils.__file__,'exec'),utils.__dict__)
for ancestor in (kernel,*kernel.parents):assert not ancestor.lstat().st_file_attributes&0x400
with ExitStack() as stack:
    fd,h=utils.original_source(stack,kernel)
    exact_fd,exact_h=utils.original_source(stack,literal)
    assert utils.file_id(h)==utils.file_id(exact_h)
    st=os.fstat(fd)
    assert stat.S_ISREG(st.st_mode) and st.st_nlink==2 and 0<st.st_size<=2**20
    obj,meter=utils.check_body(fd,h)
    assert obj['identity']==utils.file_id(h) and obj['bytes']==st.st_size and os.fstat(fd).st_mtime_ns==st.st_mtime_ns
row=dict(path=str(kernel),**obj,links=st.st_nlink)
assert row['identity'] not in {x['identity'] for x in records}
second=sorted(sets['fixed_17']+[{k:v for k,v in row.items() if k!='links'}],key=lambda z:Path(z['path']))
assert len(second)==18 and {Path(x['path']) for x in second}==shared|{kernel}
declaration=ref(HERE/'SCOPE.md',(HERE/'SCOPE.md').read_bytes())
data=dict(schema='g2-v1259-additional-ordinary-input/1',anchor=ledger,scope=declaration,prior=prior_proof,reader=intent['script'],
    helper=helper,source_lock=lock,staged=staged,late=row,intake=meter,before=sets['fixed_17'],later=second,
    previous_verifier=checked(HERE/'freeze.py','59933591a0693ce655a3997dfab1f9fad9c5f77328fb72a2e34fa6be65d63f5c'),
    preliminary_exit=1,reason='Literal SYSTEM32 and System32 compared as strings. Both spellings now checked by held originals before any launch.',
    second_name=str(literal),second_identity=obj['identity'],control=ref(Path(__file__),Path(__file__).read_bytes()),formal_binding=False,formal_native_starts=0,
    formal_native_remaining=1,formal_dispatch_allowed=False,role_starts=0,protected_writes=0)
p=HERE/'ordinary_input.json'
raw=encode(data)
if p.exists():assert p.read_bytes()==raw
else:create(p,raw)
print(json.dumps([ref(p,raw),data['late']]))
