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

from contextlib import ExitStack
import time,traceback,sys
def find(raw,k):return next(t for t in ast.parse(raw).body if getattr(t,'name',None)==k)
exec(compile(ast.Module([find(read(spec['measurement_tools']),'Handles')],type_ignores=[]),'<tracked original closure>','exec'),globals())
holder=module(spec['helper'],'originals')
clock=time.perf_counter_ns
folder=HERE/'actual'
def save(name,record):
    data=encode(record)
    dest=folder/name
    create(dest,data)
    return ref(dest,data)
modes={'normal':None,'short_write':'ARCHIVE_SHORT_WRITE','fsync':'FSYNC_UNCONFIRMED',
    'close':'CLOSE_RETURN_UNCONFIRMED','content':'ARCHIVE_BODY_MISMATCH','short_read':'ARCHIVE_SHORT_READ',
    'handoff':'ARCHIVE_HANDOFF_ID','tail':'ARCHIVE_EOF'}
def inject(name):
    lib=module(candidate,'isolated_archive_component')
    history=[]
    def trip(point):
        assert not history
        history.append(point)
    raw_write,raw_read,raw_sync,raw_close=lib._write,lib._read,lib._sync,lib._close
    def issue(f,b):
        if name=='short_write':
            trip('one_byte_short_real_request')
            return raw_write(f,b[:-1])
        if name=='content':
            trip('one_byte_changed_before_write')
            b=bytes([b[0]^1])+b[1:]
        return raw_write(f,b)
    def observe(fd,n):
        if name=='short_read' and n>1:
            trip('read_one_less_returned')
            return raw_read(fd,n-1)
        d=raw_read(fd,n)
        if name=='tail' and n==1 and not d:
            trip('simulated_nonempty_tail')
            return b'!'
        return d
    def sync(f):
        if name=='fsync':
            trip('exception_instead_of_fsync')
            raise OSError('FSYNC_UNCONFIRMED')
        return raw_sync(f)
    def close(f):
        raw_close(f)
        if name=='close':
            trip('exception_after_returned_close')
            raise OSError('CLOSE_RETURN_UNCONFIRMED')
    guard=types.SimpleNamespace(original_source=holder.original_source,file_id=holder.file_id)
    if name=='handoff':
        counter=[]
        def altered(raw):
            value=holder.file_id(raw)
            counter.append(value)
            if len(counter)==4:
                trip('simulated_different_pin')
                return ('0' if value[0]!='0'else '1')+value[1:]
            return value
        guard.file_id=altered
    if name!='normal':
        lib._read,lib._write,lib._sync,lib._close=observe,issue,sync,close
    return lib,guard,history
def perform(name,start,source_bytes):
    active=folder/name
    active.mkdir()
    lib,guard,history=inject(name)
    stack=Handles()
    obj=lib.ArchiveWindow(active,guard,stack)
    answer=dict(name=name,begin=clock(),history=history,offered={},records=obj.receipts,issue=None)
    with stack:
        try:
            for k in ('AB' if name=='normal' else 'B'):
                answer['offered'][k]=obj.store(k,source_bytes[k],parts[k])
            answer['held_end']=obj.finish()
        except (ValueError,OSError) as err:answer['issue']=str(err)
        snapshot=encode(obj.receipts)
        try:obj.store('B',source_bytes['B'],parts['B'])
        except ValueError as ex:assert str(ex)=='ARCHIVE_ONCE'
        else:raise AssertionError('REPEAT_ACCEPTED')
        assert snapshot==encode(obj.receipts)
        answer.update(acquired=len(obj.originals),post_refusal=obj.state,repeat_refused=True,pre_release_at=clock())
    answer.update(closed=len(stack.closed),at=clock())
    evidence=save(name+'.json',answer)
    assert answer['issue']==modes[name],(name,answer['issue'])
    assert answer['acquired']==answer['closed']
    if name=='normal':
        assert not history and obj.state=='ORIGINALS_CHECKED_RELEASE_PENDING' and answer['held_end']==2
    else:
        assert len(history)==1 and not answer['offered'] and obj.state=='UNKNOWN_NO_RETRY'
    return evidence
def main():
    assert __debug__ and not folder.exists() and sys.argv[1:]==['--archive-controls-once']
    folder.mkdir()
    begin=clock()
    deadline=begin+90_000_000_000
    intent=save('intent.json',dict(anchor=ledger,source=source,scope=scope,component=candidate,caller=make(Path(__file__)),
        input_refs=parts,guard=spec['helper'],tracker=spec['measurement_tools'],expected=modes,quota_per_case=1,
        begin=begin,deadline=deadline,role_starts=0,automatic_retries=0))
    answer=dict(intent=intent,anchor=ledger,cases={},state='UNKNOWN_NO_RETRY',ordinary_remaining=0,role_starts=0,
        formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,formal_dispatch_allowed=False,
        automatic_retries=0,protected_writes=0,formal_credit=0,actual_formal_overrun='UNKNOWN')
    lock=Handles()
    present=[]
    try:
        with lock:
            source_bytes={}
            for k,x in parts.items():
                fd,h=holder.original_source(lock,Path(x['path']))
                size=x['bytes']
                assert holder.file_id(h)==x['identity'] and os.fstat(fd).st_nlink==1
                block=os.read(fd,size+1)
                assert len(block)==size and digest(block)==x['sha256'] and os.read(fd,1)==b''
                present.append((fd,h,x))
                source_bytes[k]=block
            answer['input_read_requested']=sum(len(x)+2 for x in source_bytes.values())
            r=w=0
            for name in modes:
                width=sum(x['bytes'] for x in parts.values()) if name=='normal'else parts['B']['bytes']
                assert w+width<=2097152 and r+width+2<=4194304 and clock()<deadline
                q=perform(name,begin,source_bytes)
                answer['cases'][name]=q
                z=doc(q)
                for bill in z['records'].values():
                    w+=bill['write_requested'];r+=bill['read_requested']
            for fd,handle,row in present:
                assert holder.file_id(handle)==row['identity'] and os.fstat(fd).st_size==row['bytes']
            answer['core_requests']=dict(read=r,write=w)
        assert len(lock.closed)==2 and clock()<deadline
        answer['state']='ORIGINAL_READBACK_AND_FIRST_ERRORS_CAPTURED'
    except BaseException:answer['issue']=traceback.format_exc()[-1300:]
    answer.update(input_released=len(lock.closed),end=clock())
    t=save('outside.actual.json',answer)
    print(json.dumps([t,answer['state'],answer.get('issue'),answer.get('core_requests')]))
    return 2 if answer.get('issue') else 0
if __name__=='__main__':raise SystemExit(main())
