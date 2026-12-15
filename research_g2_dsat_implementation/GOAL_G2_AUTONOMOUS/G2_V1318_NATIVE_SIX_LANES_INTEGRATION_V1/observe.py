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
ledger=checked(ROOT/"G2_V1315_PARTIAL_LEDGER_V1.json","8f734d68e24f9fd22bb0f3001f22d70ad5769d47cb45986b594405b0126272e1")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1315'
assert prior['acceptance']['sha256']=='13c4e8b722e2104bc7e9bfe905898030217f758720f11f1ea2211123b357ea86'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
import ast
import threading
from contextlib import ExitStack
from types import SimpleNamespace as NS
from functools import wraps
from copy import deepcopy
scope=checked(ROOT/'G2_V1316_NATIVE_TERMINAL_PRODUCER_CONSUMER_CASE_V1'/'SCOPE.md','5470af73c4fe7b3f778453e0491cf15b5163d569e13d7570f0f006cb7444dfa3')
previous=a['native_V1150_current_console_draft_and_ordinary_source_window']
route_ref=previous['source_route']
assert route_ref['sha256']=='379adb44cf3688b642c511764d68be78c501f2e1097be97e033f7adb50caffa3'
route=doc(route_ref)
units=route['selected_components']
pair=a['native_V1291_to_V1298_management_ack_and_terminal_wait']['worktree']
base=doc(previous['unapproved_base'])
assert not base['dispatch_enabled'] and base['formal_approved_resources']==a['formal_approved_resources']
assert not route['formal_dispatch_allowed'] and len(base['runtime_sources'])==167
pins={'Observer':'00d2b12192f3180bd9784fcd48b07f986e4b0fa474f2681c690191e3dcd07790',
      'PositiveDriver':'0f301c8030bdd4d016d97abdbcaf33bfdb645887749d3f576339cf26ad10a9c6',
      'PositiveManager':'2fd57eb9daad900beb01853f53e9ca61d712fde8043d3b2f67f2a114a3ad95ef',
      'AuthorityTerminalStreamEvidence':'8740d1e144d13b6c7bdd4ae79649900931e10ec38b5f249481419937a4c4cd51',
      'AuthorityReceiptSeal':'5b73a8fdbda23657548c038a7c91e74d924bd585b53b2c222e1ba8e082f23599',
      'WindowsHostSDK':'1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d'}
for key,h in pins.items():
    assert units[key]['sha256']==h
    read(units[key])
published={k:units[k] for k in ('Observer','PositiveDriver','PositiveManager','LateManagerPlan')}
prior={**published,'PositiveManager':pair['manager']['local'],'LateManagerPlan':pair['binder']['local']}
assert prior['PositiveManager']['sha256']=='9ed50d1942d2fc61ca849930337364e5bfb12d3872613b6c01f715a820c51257'
assert prior['LateManagerPlan']['sha256']=='0a6be689347c119330fc152c07ebacf561835c5c2ecc09c53385bd98fd62d7cc'
for t in prior.values():read(t)
def node(src,name):
    return next(t for t in ast.parse(src).body if getattr(t,'name',None)==name)
def subset(info,names,env):
    src=read(info)
    nodes=[node(src,k) for k in names]
    exec(compile(ast.Module(body=nodes,type_ignores=[]),info['path'],'exec',dont_inherit=True),env)
    return NS(**{k:env[k] for k in names})
def lib(info):
    env={'__name__':'_isolated_data_functions_','__file__':info['path']}
    exec(compile(read(info),info['path'],'exec',dont_inherit=True),env)
    return NS(**{k:x for k,x in env.items() if not k.startswith('__')})
proof_api=lib(units['AuthorityTerminalStreamEvidence'])
assert proof_api.ROLES==('observer','issuer','entry') and proof_api.LANES==('stdout','stderr')
sdk_tree=node(read(units['WindowsHostSDK']),'Win32')
def submethod(owner,k):return next(x for x in owner.body if getattr(x,'name',None)==k)
def result_fields(name):
    fn=submethod(sdk_tree,name)
    r,=[x for x in ast.walk(fn) if isinstance(x,ast.Return)]
    return [k.value for k in r.value.keys]
identity_fields=result_fields('identity')
assert identity_fields==['identity','bytes','directory']
terminal_fields=result_fields('terminal_fingerprint')
assert set(terminal_fields)=={'pid','created','exited','image','in_job','image_and_job_observed','same_original_handle'}
def wire(x):return (json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':'))+'\n').encode('ascii')
def fake_id(i):return f'{i:048x}'

case_ref=checked(ROOT/'G2_V1316_NATIVE_TERMINAL_PRODUCER_CONSUMER_CASE_V1'/'counterexample.json','c60be30aad0c478be2e62809850df7b64acc1e8b5a4c4d7233dc6b3fbfbeb90e')
case=doc(case_ref)
assert case['anchor']==ledger and case['prior']==prior and case['scope']==scope and case['protected']==published
assert case['verifier']==units['AuthorityTerminalStreamEvidence']
assert case['state']=='REPRODUCED_STATE_AND_TWO_MISSING_PATHS'
assert [x['verified_lanes'] for x in case['published_and_isolations']]==[0,0,0,6]
harness=lib(case['program'])

stage_ref=checked(ROOT/'G2_V1317_NATIVE_BOUND_CHECKPOINT_WORKTREE_V1'/'worktree.json','d7c7aa50e804785e19034588375d6b1bd6b4b42021853940e0ba623468963960')
stage=doc(stage_ref)
assert stage['case']==case_ref and stage['anchor']==ledger and stage['consuming_verifier']==case['verifier']
bundle={k:v['local'] for k,v in stage['components'].items()}
assert bundle['LateManagerPlan']==prior['LateManagerPlan']
assert all(x['future_identity'] is None for x in stage['components'].values())
read(stage['patch']);read(stage['builder'])
draft=doc(stage['draft'])
assert not draft['dispatch_enabled'] and draft['formal_approved_resources']==a['formal_approved_resources']
assert draft['driver']['identity'] is None and draft['driver']['sha256']==bundle['PositiveDriver']['sha256']
for k in ('runtime_sources','observer_source_records','protected_role_objects'):
    row,=[v for v in draft[k] if v['sha256']==bundle['Observer']['sha256']]
    assert row['identity'] is None
obs_src,driver_src,manager_src,binder_src=[read(bundle[k]).decode() for k in ('Observer','PositiveDriver','PositiveManager','LateManagerPlan')]
assert bundle['Observer']['sha256'] in driver_src and bundle['Observer']['sha256'] in manager_src and bundle['PositiveDriver']['sha256'] in manager_src
physical_scope=checked(ROOT/'G2_V1318_NATIVE_SIX_LANES_INTEGRATION_V1'/'SCOPE.md','b9d47443055f992ca50fe91aff5e60a2d9e969ac036d46b3f5283ca2f84c72d5')
native_ref=a['native_issuer_trace_guard_successor']['native_same_build']
build=doc(native_ref)['builds']['issuer']
assert build['binary']['sha256']==units['issuer']['sha256']
native_body=read(build['source']).decode()
assert 'raw,i?8192:G2_ISSUER_STATUS_REQUEST_CEILING' in native_body
incs={}
for leaf,h in [('supervisor_candidate.c','9884abb372bc5a7a5bb2ce259a72e99319cff03a4bb6091e3fd0ff801d298cc3'),
    ('source_preparation.c','43b9cb82332b6f36eb7020ac58cb818ce236b5dc3e1bd126ec7b00d7e3a83587'),
    ('g2_issuer_entry_status_grants_v1.h','eeb34d34b0f06a64fe516d23cfce17ae4174093abda7c0d8228f33719ab736c6')]:
    p=Path(build['source']['path']).with_name(leaf)
    assert str(p).encode() in read(build['stdout'])
    incs[leaf]=checked(p,h)
header=checked(ROOT/'G2_V574_LIVE_ISSUER_CONTROLLER_V1'/'g2_live_entry_controller_v2.h','58b0b8cc17623c308f200e7ca0a5ebaaf5947bd4214938e4629d608528fd8b98')
assert header['path'].encode() in read(build['stdout']) and b'request>stream->cap-stream->bytes' in read(header)
assert b'#define REPORT_CAP 262144' in read(incs['supervisor_candidate.c'])
assert b'#define G2_ENTRY_SUMMARY_CAP REPORT_CAP' in read(incs['source_preparation.c'])
for literal in (b'G2_ISSUER_STATUS_PIPE_CAP 4096U',b'G2_ISSUER_STATUS_REQUEST_CEILING (G2_ENTRY_SUMMARY_CAP + G2_ISSUER_STATUS_PIPE_CAP)'):
    assert literal in read(incs['g2_issuer_entry_status_grants_v1.h'])
assert 'stdout_capture.pipe, 32768, events=True' in manager_src and 'stderr_capture.pipe, 8192' in manager_src
assert 'pout,16384,events=True' in obs_src and 'perr,8192' in obs_src and "actual['bytes']<=4096*56" in obs_src
lane_limits=dict(observer_stdout=32768,observer_stderr=8192,issuer_stdout=16384,issuer_stderr=8192,entry_stdout=266240,entry_stderr=8192)
widths={proof_api.ARCHIVE_PREFIX[role]+lane+'.raw':lane_limits[role+'_'+lane] for role in proof_api.ROLES for lane in proof_api.LANES}
widths['issuer.trace.prefix.bin']=4096*56
assert sum(widths.values())==569344
def fill(k,n):
    lead=b'ORDINARY WIDE LANE MODEL ONLY '+k.encode()+b'\n'
    return (lead*((n//len(lead))+1))[:n]
def payload():
    body={k:fill(k,n) for k,n in lane_limits.items() if k!='issuer_stdout'}
    body['trace']=fill('trace',widths['issuer.trace.prefix.bin'])
    memory=harness.Memory(Path(r'D:\ONLY_A_WIDTH_MODEL'))
    harness.close_case(bundle,memory,body)
    pad=lane_limits['issuer_stdout']-len(memory.items['observer.issuer.stdout.raw'][1])
    assert pad>2
    body['issuer_prefix']=fill('issuer_stdout',pad-1)+b'\n'
    return body

import ctypes,sys,types,time
sdk=types.ModuleType('_local_v1318_windows_reader')
sdk.__file__=units['WindowsHostSDK']['path']
sys.modules[sdk.__name__]=sdk
exec(compile(read(units['WindowsHostSDK']),sdk.__file__,'exec',dont_inherit=True),sdk.__dict__)
live=HERE/'ordinary'
def save(name,obj):
    path=live/name
    raw=encode(obj)
    create(path,raw)
    return ref(path,raw)
class FileLanes(harness.Memory):
    """Raw streams use actual SDK files. Process facts, documents and ACL samples use the isolated model."""
    def __init__(self,root,win):
        super().__init__(root)
        self.win=win
        self.lanes={}
        self.raw_events=[]
        self.phase='producer'
        self.reads={}
        self.endpoints={}
    def active(self,h):
        return isinstance(h,sdk.OwnedHandle)
    def log(self,h,op,n,got):
        leaf=Path(h.name).name
        self.raw_events.append(dict(stage=self.phase,leaf=leaf,op=op,request=n,returned=got))
    def store(self,leaf,raw):
        if leaf not in widths:return super().store(leaf,raw)
        assert leaf.startswith('issuer.') and len(raw)==widths[leaf]
        path=self.root/leaf
        with self.open(path,0xc0020080,share=1,create=True) as f:
            assert self.identity(f,path)['bytes']==0
            for i in range(0,len(raw),8192):self.write(f,raw[i:i+8192])
            self.flush(f)
            observed=self.identity(f,path)
            self.source_end_identity(f,observed)
        assert observed['bytes']==len(raw) and f.closed
        return dict(path=str(path),identity=observed['identity'],bytes=len(raw),sha256=digest(raw))
    def open(self,path,access,*,share,create=False,sddl=None):
        if path.name not in widths:return super().open(path,access,share=share,create=create,sddl=sddl)
        leaf=path.name
        assert path==self.root/leaf and share==1
        if create:
            assert leaf not in self.lanes and self.phase=='producer' and not path.exists()
        else:assert leaf in self.lanes
        handle=self.win.open(path,access,share=1,create=create)
        self.handles.append(handle)
        self.calls.append(('create' if create else 'open',leaf,0))
        self.log(handle,'create' if create else 'open',0,0)
        return handle
    def identity(self,h,path,*,directory=False,require_unique_link=True):
        if not self.active(h):return super().identity(h,path,directory=directory,require_unique_link=require_unique_link)
        assert require_unique_link and not directory and Path(h.name)==path
        actual=self.win.identity(h,path,require_unique_link=True)
        assert list(actual)==identity_fields
        if path.name not in self.lanes:
            assert actual['bytes']==0
            self.lanes[path.name]=actual['identity']
        assert self.lanes[path.name]==actual['identity']
        self.log(h,'identity',0,actual['bytes'])
        return actual
    def source_end_identity(self,h,facts):
        if not self.active(h):return super().source_end_identity(h,facts)
        self.win.source_end_identity(h,facts)
        self.log(h,'end_identity',0,facts['bytes'])
    def write(self,h,data,*,tail=False):
        if not self.active(h):return super().write(h,data,tail=tail)
        leaf=Path(h.name).name
        self.win.write(h,data,tail=True)
        self.calls.append(('write',leaf,len(data)))
        self.log(h,'write',len(data),len(data))
    def flush(self,h):
        if not self.active(h):return super().flush(h)
        self.win.flush(h)
        self.log(h,'flush',0,0)
    def read(self,h,width):
        if not self.active(h):return super().read(h,width)
        leaf=Path(h.name).name
        raw=self.win.read(h,width,tail=True)
        self.log(h,'read',width,len(raw))
        self.calls.append(('read',leaf,width))
        key=self.phase+'/'+leaf
        if raw:self.reads[key]=self.reads.get(key,0)+len(raw)
        else:
            assert key not in self.endpoints and width==1
            self.endpoints[key]=time.perf_counter_ns()
        return raw
    def descriptor(self,h):
        assert not h.closed
        # Fixture policy only. No change to the security of an actual file, no principal assertion.
        return super().descriptor(h)
def limits():
    x=sdk.default_limits()
    x['R1']['process_starts']=0
    x['R2'].update(tail_calls=2000,tail_read_bytes=2<<20)
    x['R3']['handles']=64
    x['R4'].update(files=7,directories=0)
    x['R6']['write_bytes']=1<<20
    x['R8'].update(work_seconds=90,tail_seconds=30)
    return x

def main():
    assert sys.argv[1:]==['--one-ordinary-lane-set'] and not live.exists()
    assert not ctypes.windll.shell32.IsUserAnAdmin()
    bodies=payload()
    config=limits()
    live.mkdir()
    intent=save('intent.json',dict(anchor=ledger,scope=physical_scope,worktree=stage_ref,comparison=case_ref,verifier=case['verifier'],
        caller=ref(Path(__file__),Path(__file__).read_bytes()),issuer_build=native_ref,compiler=build['stdout'],headers=incs,
        sdk=units['WindowsHostSDK'],stream_guard=header,widths=widths,begin=time.perf_counter_ns(),
        max_batch=1,max_data_files=7,starts=0,automatic_retries=0))
    budget=sdk.new_budget(config)
    win=sdk.Win32(budget)
    budget.cleanup=True
    io=FileLanes(live,win)
    result=dict(schema='g2-v1318-public-file-lane-fixture/1',anchor=ledger,intent=intent,state='UNKNOWN_NO_RETRY',
      role_starts=0,formal_native_starts=0,formal_native_remaining=1,ordinary_remaining=0,automatic_retries=0,
      formal_dispatch_allowed=False,model_only_documents=True,access_policy_simulated=True,protected_writes=0,
      limits=['The SDK measures the seven ordinary files only. Metadata, identity and EOF are recorded at the raw objects.',
              'Terminal processes, access policies, events, issuer frame and the three documents are synthetic. No real Commit or START.',
              'Payloads are width controls. The issuer event prefix is opaque padding, not replayed by the event parser.',
              'No whole-attempt upper or physical permissions verdict.'])
    try:
        reference,record=harness.close_case(bundle,io,raws=bodies)
        assert record['state']=='CLOSED_COMPLETE' and record['terminal_state']=='ORIGINALS_TERMINAL_STREAMS_COMPLETE'
        assert record['inner_stdout']['path']==str(live/'issuer.entry.stdout.raw')
        assert record['inner_stderr']['path']==str(live/'issuer.entry.stderr.raw')
        assert budget.live_handles==0 and not budget.retained
        result['producer_meter']=budget.snapshot()
        io.phase='consumer'
        outcome=harness.verify_case(io,reference,lane_limits)
        result['model_readback']=outcome
        assert outcome['issue'] is None and outcome['verified_lanes']==6 and outcome['held_verified']==9
        assert set(io.items)=={'management.result.json','observer.result.json','closed_complete.json'}
        result['model_documents']={k:len(r[1]) for k,r in io.items.items()}
        assert len(io.lanes)==len(set(io.lanes.values()))==7
        assert budget.live_handles==0 and not budget.retained and budget.created_files==7
        assert all(t.closed for t in io.handles)
        assert len(io.endpoints)==9 and all(io.reads[key]==widths[key.split('/')[1]] for key in io.endpoints)
        assert budget.process_starts==0 and budget.tail_write_requests==sum(widths.values()) and budget.write_requests==0
        result['data']={}
        for key,n in widths.items():
            p=live/key
            data=p.read_bytes()
            assert len(data)==n
            result['data'][key]=dict(**ref(p,data),identity=io.lanes[key])
        result['state']='ORDINARY_FILES_AND_SIX_LANE_SHAPES_OBSERVED_ONLY'
    except BaseException:
        import traceback
        result['issue']=traceback.format_exc()[-2200:]
    result['data_events']=save('events.json',io.raw_events)
    result.update(raw_returned=io.reads,raw_eof_ns=io.endpoints,all_closed=all(t.closed for t in io.handles),
       sdk_subset=budget.snapshot(),end=time.perf_counter_ns())
    rec=save('actual.json',result)
    print(json.dumps([rec,result['state'],result['sdk_subset'],result.get('issue')]))
    return 2 if 'issue' in result else 0
if __name__=='__main__':raise SystemExit(main())
