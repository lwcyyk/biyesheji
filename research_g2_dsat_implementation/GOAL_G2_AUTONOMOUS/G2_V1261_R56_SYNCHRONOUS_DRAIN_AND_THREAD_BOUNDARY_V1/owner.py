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
source58=checked(ROOT/'G2_V1259_R56_LATE_PARENT_IMAGE_INPUT_V1'/'ordinary_input.json','1c74f3afafe1ccb0c8c9220ed2ce87761e45c81627f44c343b180c2febde78d6')
frozen=doc(source58)
assert frozen['anchor']==ledger and frozen['prior']==prior_proof and frozen['source_lock']==lock
assert not frozen['formal_binding'] and frozen['before']==sets['fixed_17']
assert frozen['second_name']==str(literal) and frozen['second_identity']==frozen['late']['identity']
assert frozen['late']['links']==2 and Path(frozen['late']['path'])==kernel
for k in ('scope','reader','control','previous_verifier'):read(frozen[k])
obs60=checked(ROOT/'G2_V1260_R56_PARENT_IMAGE_BOUNDARY_V1'/'actual'/'outside.actual.json','498d92ab5d9ba6efe4795393c566f4604b3f1375d1031c134362fb35ce77be32')
old60=doc(obs60)
assert old60['remaining']==0 and old60['state']=='PARENT_CREATION_BOUNDARIES_RECORDED'
assert doc(old60['intent'])['addendum']==source58 and doc(old60['intent'])['anchor']==ledger
terminal60=doc(old60['H'])
h60=doc(doc(terminal60['stdout'])['result'])
assert [len(x['paths']) for x in h60['samples']]==[17,17,17,17,18] and h60['expanded_at_end']['state']=='CONFIRMED_LOCAL_BACKING'

from contextlib import ExitStack
import types,sys,time,ctypes
from ctypes import wintypes
script=checked(HERE/'boundary.py','e5fc2359894e480533bd1bf45f09723d47079de22abad761b140653e515ed3c0')
helper=manifest['helper']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
def module(info,key):
    obj=types.ModuleType(key)
    obj.__file__=info['path']
    exec(compile(read(info),obj.__file__,'exec',dont_inherit=True),obj.__dict__)
    return obj
mod=module(helper,'_ordinary_inputs')
probe=module(script,'_component_launch')
import ast
func,=[n for n in ast.parse(read(frozen['reader'])).body if isinstance(n,ast.FunctionDef) and n.name=='launch']
exec(compile(ast.Module(body=[func],type_ignores=[]),frozen['reader']['path'],'exec'),probe.__dict__)
api=ctypes.WinDLL('kernel32.dll',use_last_error=True)
api.GetProcessTimes.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(ctypes.c_ulonglong)]*4
api.GetProcessTimes.restype=wintypes.BOOL
api.GetProcessId.argtypes=[wintypes.HANDLE]
api.GetProcessId.restype=wintypes.DWORD
def stamp(child):
 times=[ctypes.c_ulonglong() for _ in range(4)]
 h=wintypes.HANDLE(int(child._handle))
 assert api.GetProcessTimes(h,*(ctypes.byref(t) for t in times))
 assert api.GetProcessId(h)==child.pid
 return dict(pid=child.pid,created=str(times[0].value),exited=str(times[1].value))

class Handles(ExitStack):
    def __init__(self):
        super().__init__()
        self.closed=[]
    def callback(self,f,*a,**k):
        assert f is os.close and len(a)==1
        def finish(fd):
            f(fd)
            self.closed.append(fd)
        return super().callback(finish,*a,**k)

def main():
    assert sys.argv[1:]==['--one-post-child-thread'] and not probe.LIVE.exists()
    probe.LIVE.mkdir()
    start=time.perf_counter_ns()
    end=start+35_000_000_000
    owner=ref(Path(__file__),Path(__file__).read_bytes())
    scope=ref(HERE/'SCOPE.md',(HERE/'SCOPE.md').read_bytes())
    intent=probe.put('outside.intent.json',dict(inputs=lock,build=staged,script=script,owner=owner,helper=helper,scope=scope,anchor=ledger,
        fixture_pid=os.getpid(),begin=start,end=end,roles=['H','inert'],addendum=source58,compare_to=obs60,quota_per_prefix=1,
        automatic_retries=0,formal_R56_starts=0,formal_native_starts=0,protected_writes=0))
    report=dict(schema='g2-v1261-synchronous-and-thread-mapping/1',state='UNKNOWN_NO_RETRY',intent=intent,
       remaining=0,formal_dispatch_allowed=False,automatic_retries=0,formal_native_starts=0,formal_native_remaining=1,
       formal_R56_starts=0,protected_writes=0,driver_invocations=0)
    table=[];opened=[]
    try:
        with Handles() as holder:
            for item in (*records,script,owner,scope,helper,staged,lock,frozen['late'],frozen['reader'],source58):
                path=Path(item['path'])
                fd,h=mod.original_source(holder,path)
                actual,meter=mod.check_body(fd,h,item if 'identity' in item else None)
                stat=os.fstat(fd)
                assert item['bytes']==actual['bytes'] and item['sha256']==actual['sha256']
                assert stat.st_nlink==item.get('links',1) and not stat.st_file_attributes&0x400
                table.append(dict(path=str(path),**actual,**meter,links=stat.st_nlink,mtime=stat.st_mtime_ns))
                opened.append((fd,h))
            assert len(table)==len({x['identity'] for x in table})==119 and not holder.closed
            def check():
                for (fd,h),row in zip(opened,table,strict=True):
                    st=os.fstat(fd)
                    assert mod.file_id(h)==row['identity'] and st.st_nlink==row['links']
                    assert st.st_size==row['bytes'] and st.st_mtime_ns==row['mtime']
            check()
            data=dict(mode='ordinary_thread_control',python=str(python),script=script,cwd=str(project),intent=intent,formal_role_starts=0,
              loader=files['direct_loader.py'],abi=str(abi),records=table,t01=t01,end=end,held_at=time.perf_counter_ns(),before=frozen['before'],later=frozen['later'])
            ready=probe.put('ready.json',data)
            report['ready']=ready
            report['H']=probe.launch(data,'H',ready,stamp)
            assert not holder.closed
            check()
            report.update(all_held_at_last_recheck=len(table),terminal_recheck_at=time.perf_counter_ns())
        assert len(holder.closed)==len(set(holder.closed))==len(table)
        report.update(original_close_returns=len(holder.closed),after_close=time.perf_counter_ns())
        assert report['after_close']<end
        report['state']='SYNCHRONOUS_AND_THREAD_BOUNDARIES_RECORDED'
    except BaseException:
        import traceback
        report.update(issue=traceback.format_exc()[-1200:])
    saved=probe.put('outside.actual.json',report)
    print(json.dumps([saved,report['state'],report.get('issue')]))
    return 2 if report.get('issue') else 0
if __name__=='__main__':raise SystemExit(main())