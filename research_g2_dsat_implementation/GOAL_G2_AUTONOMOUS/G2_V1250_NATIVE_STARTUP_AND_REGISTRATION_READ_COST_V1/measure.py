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
ledger=checked(ROOT/"G2_V1249_PARTIAL_LEDGER_V1.json","c9c6c1f9361a3b7b97b2df578d45566cc3b91c7b27b37fa1d77854716b528982")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1249'
assert prior['acceptance']['sha256']=='d5757676e91322c30e471ac3a35722e2f6bb0a2ea65b06a1b923b5a378ed4400'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
if not __debug__:raise RuntimeError('assertions required')
basis=a['native_V1193_to_V1195_quiet_and_full_fragment']['readback']
state=doc(basis)
clock=doc(state['original_clock_basis'])
references=clock['references']
route=doc(references['route'])
components=route['selected_components']
names=('WindowsHostSDK','StartupPeerLane','AuthorityReferenceChannel')
sources={k:components[k] for k in names}
for k,row in sources.items():
    assert row['sha256']==clock['code_sha256'][k]
    read(row)
widths=doc(references['frames'])['measured_frame_table'][:2]
assert [x['response_body_bytes'] for x in widths]==[828,697]
lengths={'startup':4096,'observer':828,'issuer':697}
profiles={'wide':(512,256,256),'bounded':(128,128,128)}
modes=('immediate','late','fragmented','empty','one_short')

import ctypes,sys,time,types,_winapi
from ctypes import wintypes
from types import SimpleNamespace as NS
from contextlib import ExitStack
sdk=types.ModuleType('_ordinary_sdk')
sdk.__file__=sources['WindowsHostSDK']['path']
sys.modules[sdk.__name__]=sdk
exec(compile(read(sources['WindowsHostSDK']),sdk.__file__,'exec',dont_inherit=True),sdk.__dict__)
def readers(name):
    raw=read(sources[name])
    tree=ast.parse(raw)
    cl,=[n for n in tree.body if isinstance(n,ast.ClassDef) and n.name==name]
    funcs=[n for n in cl.body if getattr(n,'name',None) in ('read_exact','check_time')]
    assert len(funcs)==2
    require,=[n for n in tree.body if getattr(n,'name',None)=='require']
    env=dict(time=time,ctypes=ctypes,wintypes=wintypes)
    exec(compile(ast.Module(body=[require,*funcs],type_ignores=[]),sources[name]['path'],'exec'),env)
    return NS(**{k:env[k] for k in ('read_exact','check_time')})
readers_by_key={k:readers(k) for k in names[1:]}
def schedule(width,limit,mode):
    if mode=='empty':return [0]*limit
    if mode=='one_short':return [0]*(limit-1)+[4]
    if mode=='late':return [0]*(limit-2)+[4,width]
    if mode=='immediate':return [4,width]
    assert mode=='fragmented' and width>limit
    return [4]+[1]*(limit-2)+[width-(limit-2)]
class Data:
    def __init__(self,api,writer,slots,wire):
        self.budget=api.budget
        self.win=api.win
        self.api=api
        self.writer=writer
        self.wire=wire
        self.slots=slots
        self.cursor=0
        self.polls=[]
        self.body=bytearray()
        self.requested=[]
    def PeekNamedPipe(self,*args):
        count=self.slots[len(self.polls)]
        if count:
            data=self.wire[self.cursor:self.cursor+count]
            assert len(data)==count<=4096
            n,rc=_winapi.WriteFile(self.writer.value,data)
            assert rc==0 and n==count
            self.cursor+=n
        ret=self.api.PeekNamedPipe(*args)
        available=ctypes.cast(args[4],ctypes.POINTER(wintypes.DWORD)).contents.value
        self.polls.append(available)
        assert ret and available==count
        return ret
    def read(self,h,n):
        self.requested.append(n)
        piece=self.api.read(h,n)
        self.body.extend(piece)
        return piece
root=HERE/'actual'
def fresh(name,body):
    path=root/name
    raw=body if type(body) is bytes else encode(body)
    create(path,raw)
    return ref(path,raw)
def each(api,case,lane,mode,n):
    name='StartupPeerLane' if lane=='startup' else 'AuthorityReferenceChannel'
    ops=readers_by_key[name]
    width=lengths[lane]
    slots=schedule(width,n,mode)
    wire=width.to_bytes(4,'little')+(b'Z'*width)
    with ExitStack() as close:
        reader,writer=api.pipe(child_reads=False)
        close.enter_context(reader)
        close.enter_context(writer)
        injector=Data(api,writer,slots,wire)
        local=NS(api=injector,sdk=sdk,pipe=reader,polls_left=n,interval_ns=100000,bytes_left=832)
        local.check_time=types.MethodType(ops.check_time,local)
        start=api.budget.snapshot()
        index=len(api.budget.events)
        failure=None
        begin=time.perf_counter_ns()
        try:
            header=ops.read_exact(local,4,api.budget.work_until_ns)
            assert header==wire[:4]
            payload=ops.read_exact(local,int.from_bytes(header,'little'),api.budget.work_until_ns)
            assert payload==wire[4:]
        except ValueError as error:
            failure=str(error)
        stop=time.perf_counter_ns()
        after=api.budget.snapshot()
        events=list(api.budget.events)[index:]
        desc=fresh(case+'.bin',bytes(injector.body))
        process=dict(case=case,lane=lane,mode=mode,limit=n,capacity=width,body=desc,
            first_issue=failure,polls=injector.polls,requested=injector.requested,
            consumed=injector.cursor,attempts_left=local.polls_left,begin=begin,end=stop,
            sender_calls=len(injector.requested),sender_bytes=injector.cursor,
            before=start,after=after,events=events)
        writer.close(tail=True)
        process['EOF']=api.read(reader,1,tail=True)==b''
    process.update(reader_closed=reader.closed,writer_closed=writer.closed)
    saved=fresh(case+'.json',process)
    assert process['EOF'] and reader.closed and writer.closed and not api.budget.live_handles
    assert injector.polls==slots and injector.requested==[x for x in slots if x] and sum(slots)==injector.cursor
    assert bytes(injector.body)==wire[:injector.cursor]
    expect=None
    if mode in ('empty','one_short'):expect='STARTUP_TRANSPORT_POLL_LIMIT' if lane=='startup' else 'AUTHORITY_REFERENCE_POLL_BOUND'
    assert failure==expect,(case,failure,expect)
    return saved
def main():
    assert sys.argv[1:]==['--ordinary-measurement'] and not root.exists()
    assert Path(sys.executable)==Path(sdk.INTERPRETER)
    root.mkdir()
    intent=fresh('intent.json',dict(anchor=ledger,sources=sources,basis=basis,frames=references['frames'],
       source=ref(Path(__file__),Path(__file__).read_bytes()),scope=ref(HERE/'SCOPE.md',(HERE/'SCOPE.md').read_bytes()),
       lengths=lengths,profiles=profiles,modes=modes,attempts=1,formal_role_starts=0,automatic_retries=0))
    output=dict(schema='g2-v1250-read-side-ordinary/1',anchor=ledger,intent=intent,state='UNKNOWN_NO_RETRY',cases={},
       formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,automatic_retries=0,
       role_starts=0,protected_writes=0,ordinary_attempts_remaining=0)
    try:
        limits=sdk.default_limits()
        limits['R1']['process_starts']=0
        limits['R8'].update(work_seconds=30,tail_seconds=10)
        api=sdk.Win32(sdk.new_budget(limits))
        current=NS(value=api.GetCurrentProcess())
        tok=api.token(current)
        assert tok['type']==1 and tok['elevated']==0 and tok['user_sid']==sdk.OWNER_SID
        output.update(actor=api.fingerprint(current,expected_pid=os.getpid()),work=api.budget.work_until_ns,hard=api.budget.tail_until_ns)
        for group,limits in profiles.items():
            for lane,number in zip(lengths,limits,strict=True):
                for mode in modes:
                    case='_'.join((group,lane,mode))
                    output['cases'][case]=each(api,case,lane,mode,number)
        output.update(final=api.budget.snapshot(),last_close_observed=time.perf_counter_ns())
        assert len(output['cases'])==30 and not api.budget.retained and not api.budget.live_handles
        assert output['last_close_observed']<api.budget.work_until_ns
        output['state']='OBSERVED_LOCAL_STARTUP_AND_TWO_REGISTRATION_READERS_ONLY'
    except BaseException:
        import traceback
        output.update(issue=traceback.format_exc()[-1600:])
    end=fresh('readers.actual.json',output)
    print(json.dumps([end,output['state'],len(output['cases']),output.get('final'),output.get('issue')]))
    return 2 if 'issue' in output else 0
if __name__=='__main__':raise SystemExit(main())
