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

if not __debug__:raise RuntimeError('assertions required')
import ast
import threading
scope=checked(ROOT/'G2_V1306_NATIVE_OBSERVER_FILE_ENVELOPE_V1'/'SCOPE.md','7159dc75ae0a76df166c0cefaf271837b5b1088c02f12ed2ca0d6af3e6b52420')
route=a['native_V1150_current_console_draft_and_ordinary_source_window']['source_route']
units=doc(route)['selected_components']
assert route['sha256']=='379adb44cf3688b642c511764d68be78c501f2e1097be97e033f7adb50caffa3'
pins=dict(PositiveDriver='0f301c8030bdd4d016d97abdbcaf33bfdb645887749d3f576339cf26ad10a9c6',
    Observer='00d2b12192f3180bd9784fcd48b07f986e4b0fa474f2681c690191e3dcd07790',
    WindowsHostSDK='1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d')
refs={k:checked(Path(units[k]['path']),v) for k,v in pins.items()}
driver,obs,sdk=[read(row).decode('utf8') for row in refs.values()]
pair=a['native_V1291_to_V1298_management_ack_and_terminal_wait']['worktree']
binder=pair['binder']['local'];manager=pair['manager']['local']
assert binder['sha256']=='0a6be689347c119330fc152c07ebacf561835c5c2ecc09c53385bd98fd62d7cc'
assert manager['sha256']=='9ed50d1942d2fc61ca849930337364e5bfb12d3872613b6c01f715a820c51257'
late=read(binder).decode()
read(manager)
prior_width=a['native_V1252_to_V1254_joint_clock_and_control_width']['widths']
widths=doc(prior_width)
assert prior_width['sha256']=='2f39ec39e033b468b49bd556250e5794b974fba2557c5c89ca952d28684fdd16'
assert widths['source_refs']['PositiveDriver']['sha256']==pins['PositiveDriver']
prior_reservation=doc(widths['baseline'])
old=prior_reservation['selected_observer_local_retention_bytes']
assert old==123875
def selected(source,names,env):
    nodes=[x for x in ast.parse(source).body if getattr(x,'name',None) in names]
    assert len(nodes)==len(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'<pinned definitions>','exec'),env)
    return env
Observer=selected(obs,['require','R7ObserverReservation'],dict(threading=threading))['R7ObserverReservation']
def recorder(folder,reservation):
    return selected(driver,['require','record'],dict(DIRECTORY=folder,observer_retention=reservation,
        PRIVATE_SDDL='UNUSED_LOCAL_FILE_ADAPTER',json=json,sha256=sha256))['record']
assert 'type(raw) is bytes and len(raw)<=32768' in driver and 'range(0,len(raw),8192)' in driver
assert 'return self.record(self.api, path, None, raw=body)' in driver
assert 'require(len(expected)<=8192' in obs and "path=self.directory/'issuer_birth_receipt.json'" in obs
assert "require(len(self.raw)+len(body)<=self.cap" in obs
assert 'EventCapture(self.api,pout,16384,events=True),EventCapture(self.api,perr,8192)' in obs
assert 'MAX_RECORD = 8192' in sdk and 'self.budget.charge("WriteFile", write=len(raw), tail=tail)' in sdk
assert 'self.api.write(self.pipes[1],raw)' in obs and 'len(raw)<4096' in obs
def callsites(src,pattern):
    calls=[n for n in ast.walk(ast.parse(src)) if isinstance(n,ast.Call) and ast.unparse(n.func)==pattern]
    return sorted(calls,key=lambda c:c.lineno)
def locations(src,names):return {k:[n.lineno for n in callsites(src,k)] for k in names}
checkpoints=[n.args[0].value for n in callsites(obs,'self.checkpoint')]
assert checkpoints==['CREATE_INTENT','ENTRY_ORIGINAL_ADOPTED','COMMIT_OBSERVED','CLOSED_COMPLETE','UNKNOWN_RETAINED']
assert [c.args[0].value for c in callsites(driver,'self.exchange')]==['manifest_ref','commit_refs','start_decision']
assert [ast.literal_eval(c.args[0].values[0]) for c in callsites(obs,'self.send')]==['ACK_ORIGINAL','COMMIT','START']
assert '4 < maximum_request <= sdk.MAX_RECORD' in driver and 'len(request) <= self.maximum_request' in driver
assert [ast.unparse(n.args[1]).split("'")[1] for n in callsites(driver,'record')]==['observer.unknown.json','observer.result.json']
assert len(callsites(obs,'self.record'))==2 and len(callsites(driver,'self.record'))==1
assert len(callsites(obs,'self.archive_raw'))==len(callsites(driver,'session.archive_raw'))==1
assert 'except KnownTerminalFailure as error:' in driver
callsites_index=dict(observer=locations(obs,['self.checkpoint','self.record','self.archive_raw','self.send']),
    driver=locations(driver,['self.record','record','session.archive_raw','self.exchange']))
cap=32768
normal=dict([('create_intent.json',cap),('entry_original_adopted.json',cap),
    ('issuer_birth_receipt.json',8192),('commit_observed.json',cap),
    ('observer.issuer.stdout.raw',16384),('observer.issuer.stderr.raw',8192),
    ('closed_complete.json',cap),('observer.result.json',cap)])
reserves=Observer.FAILURE_CAPS
all_slots={**normal,**reserves}
ceiling=sum(all_slots.values())
assert len(all_slots)==10 and sum(normal.values())==196608 and ceiling==262144
assert len(set(k.casefold() for k in all_slots))==10

def boundary(amount):
    r=Observer(amount)
    prefix=[]
    for name,width in normal.items():
        try:r.charge(Path(name),width)
        except ValueError as exc:
            assert str(exc)=='OBSERVER_R7_OBSERVER_LIMIT'
            return dict(ceiling=amount,prefix=prefix,first=name,reason=str(exc),reservation=r.snapshot())
        prefix.append(name)
    raise AssertionError('expected refusal')
boundaries=[boundary(old),boundary(ceiling-1)]
assert [row['first'] for row in boundaries]==['entry_original_adopted.json','observer.result.json']
live=HERE/'actual'
def store_file(filename,data):
    p=live/filename
    create(p,data)
    return ref(p,data)
class Partial(OSError):pass
class Local:
    def __init__(self,folder,partial):
        self.folder=folder
        self.partial=partial
        self.files={};self.writes=[]
    def open(self,path,access,share,create,sddl):
        assert path.parent==self.folder and path.name not in self.files and sddl=='UNUSED_LOCAL_FILE_ADAPTER'
        assert create and share==1 and access==0xc0020080
        f=path.open('xb',buffering=0)
        self.files[path.name]=f
        return f
    def identity(self,f,path):
        stat=os.fstat(f.fileno())
        assert stat.st_nlink==1 and stat.st_size==0 and self.files[path.name] is f
        return dict(bytes=stat.st_size,identity=str(stat.st_ino))
    def write(self,f,body):
        name=Path(f.name).name
        offset=f.tell()
        assert 0<len(body)<=8192
        stop=self.partial and name=='observer.result.json' and offset==24576
        self.writes.append(dict(leaf=name,offset=offset,requested=len(body),returned=None))
        actual=f.write(body[:3] if stop else body)
        self.writes[-1]['returned']=actual
        if stop:
            assert actual==3
            raise Partial('LOCAL_FIRST_SHORT_WRITE')
        assert actual==len(body)
    def flush(self,f):
        f.flush()
        os.fsync(f.fileno())
def sample(tag,cut):
    folder=live/tag
    folder.mkdir()
    book=Observer(ceiling)
    write=recorder(folder,book)
    local=Local(folder,cut)
    refs={};first=None
    for j,(name,width) in enumerate(all_slots.items()):
        payload=bytes([65+j])*width
        path=folder/name
        try:
            observed=write(local,path,None,raw=payload)
        except Partial as err:
            assert cut and first is None and name=='observer.result.json'
            first=dict(leaf=name,issue=str(err),reserved=book.snapshot())
        else:
            assert observed['bytes']==width and observed['sha256']==digest(payload)
        assert local.files[name].closed
        raw=path.read_bytes()
        assert raw==(payload[:24579] if cut and name=='observer.result.json' else payload)
        refs[name]=ref(path,raw)
    assert (first is not None)==cut
    for name in reserves:
        try:write(local,folder/name,None,raw=b'A')
        except ValueError as exc:assert str(exc)=='OBSERVER_R7_FAILURE_RECORD_ONCE_OR_WIDTH'
        else:raise AssertionError('repeated failure slot')
    billed=sum(w['requested'] for w in local.writes)
    stored=sum(f['bytes'] for f in refs.values())
    assert len(local.writes)==32 and len(local.files)==10 and billed==ceiling and stored==ceiling-8189*cut
    return dict(first=first,files=refs,writes=local.writes,requested=billed,retained=stored,book=book.snapshot(),
        all_handles_closed=all(f.closed for f in local.files.values()),repeat_failure_rejections=len(reserves))

def main():
    import sys
    assert sys.argv[1:]==['--local-widths-once'] and not live.exists()
    live.mkdir()
    purpose=store_file('intent.json',encode(dict(anchor=ledger,driver=refs,scope=scope,sites=callsites_index,
       script=ref(Path(__file__),Path(__file__).read_bytes()),max_batches=1,max_data_files=20,
       max_requested_payload=524288,formal_native_starts=0,role_starts=0,protected_writes=0,automatic_retries=0)))
    result=dict(schema='g2-v1306-ordinary-observer-file-caps/1',anchor=ledger,state='UNKNOWN_NO_RETRY',intent=purpose,
         normal=normal,failure=reserves,boundaries=boundaries,ordinary_remaining=0,formal_native_starts=0,
         role_starts=0,protected_writes=0,formal_dispatch_allowed=False,automatic_retries=0,formal_native_remaining=1)
    try:
        for case in ('full','partial'):
            data=sample(case,case=='partial')
            result[case]=store_file(case+'.json',encode(data))
        result['state']='CONTROLLED_WIDTHS_AND_FIRST_SHORT_WRITE_RETAINED'
    except BaseException:
        import traceback
        result['issue']=traceback.format_exc()[-1500:]
    info=store_file('outside.actual.json',encode(result))
    print(json.dumps([info,result['state'],result.get('issue')]))
    return 2 if 'issue' in result else 0
if __name__=='__main__':raise SystemExit(main())
