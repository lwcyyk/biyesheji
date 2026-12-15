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
ledger=checked(ROOT/"G2_V1290_PARTIAL_LEDGER_V1.json","b6c437890fe59f45dec69853e42538738a96029d173ca2aa19686f62955a304c")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1290'
assert prior['acceptance']['sha256']=='e24c631bd36aecad099ee328c6e40684be5d54e49ff505da9077b9be619da0f7'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
if not __debug__:raise RuntimeError('assertions required')
selection=a['native_V1150_current_console_draft_and_ordinary_source_window']
units=doc(selection['source_route'])['selected_components']
driver=units['PositiveDriver'];sdk_ref=units['WindowsHostSDK']
assert driver['sha256']=='0f301c8030bdd4d016d97abdbcaf33bfdb645887749d3f576339cf26ad10a9c6'
assert sdk_ref['sha256']=='1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d'
raw=read(driver)
tree=ast.parse(raw)
ack_fn,=[n for n in tree.body if getattr(n,'name',None)=='wait_management_ack']
require_fn,=[n for n in tree.body if getattr(n,'name',None)=='require']
assert 'range(64)' in ast.unparse(ack_fn) and 'time.sleep(0.01)' in ast.unparse(ack_fn)
timing=a['native_V1172_in_person_comparison_and_R8']['readback']
prior_time=doc(timing)
assert prior_time['observation']['duration_ns']==19249198100 and prior_time['post_commit_decision'] is None
assert units['Observer']['sha256']==prior_time['components']['Observer']['sha256']
candidate_ref=a['native_V1286_to_V1288_common_barrier_reservation']['candidate']
candidate=doc(candidate_ref)
assert not candidate['protected_published']
mgr=candidate['components']['manager']['local']
binder=candidate['components']['binder']['local']
earlier=a['native_V1252_to_V1254_joint_clock_and_control_width']['independent']
joint=doc(earlier)
assert joint['measurements']['issuer']['clock_reads']==384

import _winapi,ctypes,sys,time,types
from ctypes import wintypes
from contextlib import ExitStack
sdk=types.ModuleType('_g2_read_loop_only')
sys.modules[sdk.__name__]=sdk
sdk.__file__=sdk_ref['path']
exec(compile(read(sdk_ref),sdk_ref['path'],'exec',dont_inherit=True),sdk.__dict__)
def put(leaf,obj):
    path=HERE/leaf
    data=obj if type(obj) is bytes else encode(obj)
    create(path,data)
    return ref(path,data)
now=time.perf_counter_ns
def observe(api,name,index,after):
    events=[];sent=[];received=bytearray()
    with ExitStack() as stack:
        reader,writer=api.pipe(child_reads=False)
        stack.enter_context(reader);stack.enter_context(writer)
        def send(n):
            assert not sent
            start=now()
            assert _winapi.WriteFile(writer.value,b'A')==(1,0)
            sent.append(dict(at_index=n,begin=start,end=now()))
        def peek(*args):
            i=len(events)+1
            assert i<=64 and args[0]==reader.value
            if i==index and not after:send(i)
            t=now()
            ok=api.PeekNamedPipe(*args)
            end=now()
            count=ctypes.cast(args[4],ctypes.POINTER(wintypes.DWORD)).contents.value
            events.append(dict(index=i,query=t,returned=end,available=count))
            if i==index and after:send(i)
            return ok
        def capture(handle,n):
            piece=api.read(handle,n)
            received.extend(piece)
            return piece
        cfg=dict(api=types.SimpleNamespace(win=api.win,budget=api.budget,PeekNamedPipe=peek,read=capture),
                 management_ack=reader,wintypes=wintypes,ctypes=ctypes,time=time)
        exec(compile(ast.Module(body=[require_fn,ack_fn],type_ignores=[]),driver['path'],'exec'),cfg)
        start=now();before=api.budget.snapshot()
        issue=None
        try:cfg['wait_management_ack']()
        except RuntimeError as e:
            if str(e)!='MANAGEMENT_ACK_WINDOW_EXPIRED':raise
            issue=str(e)
        returned=now();post=api.budget.snapshot()
        first_closed=reader.closed
        assert len(sent)==1
        first=put(name+'.first.json',dict(index=index,after=after,start=start,returned=returned,sent=sent[0],
            polls=events,first_issue=issue,reader_closed=first_closed,before=before,after_reader=post,received=len(received)))
        writer.close(tail=True)
        residue=b''
        end_probe=None
        if not reader.closed:
            residue=api.read(reader,1,tail=True)
            end_probe=api.read(reader,1,tail=True)==b''
            reader.close(tail=True)
        rawfile=put(name+'.raw',bytes(received)+residue)
        assert read(rawfile)==b'A' and writer.closed and reader.closed
        assert issue==('MANAGEMENT_ACK_WINDOW_EXPIRED' if after else None)
        assert after==(end_probe is True) and first_closed==bool(received)==(not after)
        assert len(events)==index and returned<api.budget.work_until_ns
        return dict(first=first,raw=rawfile,residual_bytes=len(residue),EOF_if_open=end_probe,both_closed=True)
def main():
    assert sys.argv[1:]==['--ordinary-poll-control']
    limits=sdk.default_limits()
    limits['R1']['process_starts']=0
    limits['R8'].update(work_seconds=10,tail_seconds=5)
    api=sdk.Win32(sdk.new_budget(limits))
    cases=[('first',1,False),('last',64,False),('after_last',64,True)]
    intent=put('intent.json',dict(anchor=ledger,program=ref(Path(__file__),Path(__file__).read_bytes()),
          source=driver,sdk=sdk_ref,scope=ref(HERE/'SCOPE.md',(HERE/'SCOPE.md').read_bytes()),cases=cases,
          attempts=1,automatic_retries=0,role_starts=0,protected_writes=0))
    result=dict(schema='g2-v1291-ordinary-management-adoption-loop/1',intent=intent,anchor=ledger,
         state='UNKNOWN_NO_RETRY',cases={},ordinary_remaining=0,role_starts=0,formal_native_starts=0,
         formal_native_remaining=1,automatic_retries=0,formal_dispatch_allowed=False,protected_writes=0)
    try:
        current=types.SimpleNamespace(value=api.GetCurrentProcess())
        actor=api.token(current)
        assert actor['type']==1 and actor['elevated']==0 and actor['user_sid']==sdk.OWNER_SID and not actor['appcontainer']
        result['actor']=api.fingerprint(current,expected_pid=os.getpid())
        for case in cases:result['cases'][case[0]]=observe(api,*case)
        assert not api.budget.retained and not api.budget.live_handles
        result['state']='OBSERVED_LAST_QUERY_AND_POST_QUERY_REFUSAL'
    except BaseException:
        import traceback
        result['issue']=traceback.format_exc()[-1200:]
    result['meter']=api.budget.snapshot()
    saved=put('actual.json',result)
    print(json.dumps([saved,result['state'],result.get('issue'),result['meter']]))
    return 2 if result.get('issue') else 0
if __name__=='__main__':raise SystemExit(main())
