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
worker=checked(ROOT/'G2_V1284_P14_SIMULTANEOUS_SOURCE_VIEWS_V1'/'measure_objects.py','f7583560a10191a2603aeaea019f1d22b8ddbabf4b5e5eb51542f54e5f866705')
originals={node.name:node for node in ast.parse(program).body if isinstance(node,(ast.FunctionDef,ast.ClassDef))}
definitions={node.name:node for node in ast.parse(read(worker)).body if isinstance(node,(ast.FunctionDef,ast.ClassDef))}
assert all(ast.dump(definitions[k])==ast.dump(originals[k]) for k in ('runtime','_source_view_file_open','_source_view_lines','_source_view_prepare','need','Refusal'))
assert not set(definitions).intersection(('Native','entered_main','admit','controller','main','child_role','Meter'))
helper=doc(a['r56_V1229_to_V1232_grouped_comparison']['groups'])['helper']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'

import ctypes,sys,types,time,subprocess,_winapi,msvcrt
from ctypes import wintypes as w
from contextlib import ExitStack
pin=types.ModuleType('_guarded_local_readers')
pin.__file__=helper['path']
exec(compile(read(helper),helper['path'],'exec',dont_inherit=True),pin.__dict__)
directory=HERE/'actual'
slots=('one','two','three','four')
now=time.perf_counter_ns
api=ctypes.WinDLL('kernel32.dll',use_last_error=True)
api.GetProcessTimes.argtypes=[w.HANDLE]+[ctypes.POINTER(ctypes.c_ulonglong)]*4
api.GetProcessTimes.restype=w.BOOL
api.GetProcessId.argtypes=[w.HANDLE]
api.GetProcessId.restype=w.DWORD
class Memory(ctypes.Structure):
    _fields_=[('size',w.DWORD),('faults',w.DWORD)]+[(n,ctypes.c_size_t) for n in
       ('peak_ws','working_set','peak_paged_pool','paged_pool','peak_nonpaged_pool','nonpaged_pool','pagefile','peak_pagefile','private')]
api.K32GetProcessMemoryInfo.argtypes=[w.HANDLE,ctypes.POINTER(Memory),w.DWORD]
api.K32GetProcessMemoryInfo.restype=w.BOOL

def stamp(ch):
    h=w.HANDLE(int(ch._handle))
    x=[ctypes.c_ulonglong() for _ in range(4)]
    assert api.GetProcessTimes(h,*(ctypes.byref(v) for v in x)) and api.GetProcessId(h)==ch.pid
    return dict(pid=ch.pid,created=str(x[0].value),exited=str(x[1].value))
def sample(ch,original):
    at=now()
    assert ch.poll() is None and original==stamp(ch) and original['exited']=='0'
    x=Memory()
    x.size=ctypes.sizeof(x)
    assert api.K32GetProcessMemoryInfo(w.HANDLE(int(ch._handle)),ctypes.byref(x),x.size)
    assert ch.poll() is None and original==stamp(ch)
    return dict(begin=at,end=now(),working_set=x.working_set,peak_ws=x.peak_ws,private=x.private,peak_pagefile=x.peak_pagefile,stamp=original)
def save(leaf,value):
    path=directory/leaf
    raw=value if type(value) is bytes else encode(value)
    create(path,raw)
    return ref(path,raw)
def fetch(label,child,content,stage,due):
    h=msvcrt.get_osfhandle(child.stdout.fileno())
    start=len(content)
    for attempt in range(10000):
        if now()>=due:raise TimeoutError('shared deadline')
        size=_winapi.PeekNamedPipe(h,0)[0]
        if size:
            assert size+len(content)<=8192
            part=os.read(child.stdout.fileno(),size)
            content.extend(part)
            if b'\n' in content[start:]:
                line=bytes(content[start:])
                assert line.count(b'\n')==1 and line.endswith(b'\n') and len(line)<1500
                msg=json.loads(line)
                assert msg['kind']==stage and msg['slot']==label and msg['pid']==child.pid
                return msg
        else:
            assert child.poll() is None
            time.sleep(.002)
    raise RuntimeError('observation limit')
def arm(children,letter,due):
    assert len(children)==4 and all(ch.poll() is None for ch in children.values())
    sent={}
    for name,ch in children.items():
        assert now()<due and ch.stdin.write(letter)==1
        ch.stdin.flush()
        sent[name]=now()
    return sent
def inventory():
    rows={r['path']:r for r in current['program_inputs']}
    rows[p14['path']]=p14
    for item in [*inactive['protected_role_objects'],units['PositiveDriver'],units['LateManagerPlan'],units['PositiveManager'],
                 worker,helper,scope,inputs,rt,cap,pol,ref(Path(__file__),Path(__file__).read_bytes())]:
        rows[item['path']]=item
    return list(rows.values())
def inspect(kept):
    for fd,h,row in kept:
        st=os.fstat(fd)
        assert st.st_size==row['bytes'] and st.st_mtime_ns==row['mtime'] and st.st_nlink==row['links']
        assert pin.file_id(h)==row['identity']
def main():
    assert sys.argv[1:]==['--one-ordinary-memory-window'] and not directory.exists()
    directory.mkdir()
    images=inventory()
    start=now();due=start+35_000_000_000
    intent=save('intent.json',dict(scope=scope,anchor=ledger,inputs=inputs,owner=ref(Path(__file__),Path(__file__).read_bytes()),
        exercise=worker,holder=helper,python=py,started=start,deadline=due,slots=slots,control_starts_max=4,automatic_retries=0,
        formal_native_starts=0,formal_roles=0,protected_writes=0))
    summary=dict(schema='g2-v1284-live-helper-source-views/1',state='UNKNOWN_NO_RETRY',anchor=ledger,intent=intent,
        starts=0,automatic_retries=0,ordinary_remaining=0,formal_native_starts=0,formal_native_remaining=1,
        formal_dispatch_allowed=False,role_starts=0,protected_writes=0,originals={},terminal={})
    kept=[];children={};orig={};buf={}
    stage='intake'
    try:
        with ExitStack() as stack:
            for item in images:
                path=Path(item['path'])
                assert not any(x.lstat().st_file_attributes&0x400 for x in (path,*path.parents))
                fd,h=pin.original_source(stack,path)
                facts,meter=pin.check_body(fd,h,item if 'identity' in item else None)
                st=os.fstat(fd)
                assert (facts['bytes'],facts['sha256'])==(item['bytes'],item['sha256']) and st.st_nlink==1
                kept.append((fd,h,dict(path=str(path),**facts,**meter,mtime=st.st_mtime_ns,links=st.st_nlink)))
            assert len(kept)==len({x['identity'] for _,_,x in kept})==len(images)
            inspect(kept)
            summary['held']=save('held.json',dict(intent=intent,originals=[x for _,_,x in kept],at=now()))
            try:
                for label in slots:
                    stage='boot_'+label
                    assert now()<due and label not in children
                    child=subprocess.Popen([py['path'],'-I','-S','-B','-u','-X','utf8',worker['path'],'--ordinary-source-view',label],
                        bufsize=0,close_fds=True,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
                    children[label]=child
                    summary['starts']+=1
                    buf[label]=bytearray()
                    orig[label]=stamp(child)
                    summary['originals'][label]=save(label+'.birth.json',dict(time=now(),identity=orig[label],held=summary['held']))
                    assert orig[label]['exited']=='0'
                    fetch(label,child,buf[label],'boot',due)
                stage='before'
                summary['pre']={k:sample(v,orig[k]) for k,v in children.items()}
                summary['build_signal']=arm(children,b'B',due)
                stage='view_ready'
                ready={k:fetch(k,v,buf[k],'ready',due) for k,v in children.items()}
                summary['ready']=save('ready.json',ready)
                stage='common_window'
                summary['opened']=now()
                inspect(kept)
                held_memory={k:sample(v,orig[k]) for k,v in children.items()}
                summary['common']=save('common.json',held_memory)
                summary['check_signal']=arm(children,b'Q',due)
                verify={k:fetch(k,v,buf[k],'intact',due) for k,v in children.items()}
                assert all(ready[k]['observation']==verify[k]['observation'] for k in slots)
                summary['intact']=save('intact.json',verify)
                summary['post']={k:sample(v,orig[k]) for k,v in children.items()}
                summary['checked']=now()
                summary['release_signal']=arm(children,b'E',due)
                stage='exit'
            finally:
                for ch in children.values():
                    if not ch.stdin.closed:ch.stdin.close()
                    ch.stdin=None
                for k,ch in children.items():
                    late=False
                    try:out,err=ch.communicate(timeout=max(.1,(due-now())/1e9))
                    except subprocess.TimeoutExpired:
                        late=True
                        save(k+'.cutoff.json',dict(birth=summary['originals'].get(k),at=now(),state='UNKNOWN_NO_RETRY'))
                        out,err=ch.communicate()
                    final=stamp(ch)
                    ended=ch.stdout.closed and ch.stderr.closed
                    ch._handle.Close()
                    summary['terminal'][k]=save(k+'.terminal.json',dict(birth=summary['originals'].get(k),original=final,
                        stdout=save(k+'.stdout.raw',bytes(buf[k])+out),stderr=save(k+'.stderr.raw',err),streams_read_to_end=ended,
                        exit=ch.returncode,closed=True,late=late,at=now()))
            inspect(kept)
            summary['last_identity']=now()
            for k,v in summary['terminal'].items():
                x=doc(v);end=x['original']
                assert x['exit']==0 and not x['late'] and x['streams_read_to_end'] and read(x['stderr'])==b''
                assert int(end['exited'])>int(end['created']) and end['created']==orig[k]['created']
                lines=read(x['stdout']).splitlines()
                assert len(lines)==4 and json.loads(lines[-1])['kind']=='closed_window'
        summary['released']=now()
        assert summary['starts']==4 and summary['released']<due
        summary['state']='FOUR_SIMULTANEOUS_LOCAL_SOURCE_VIEWS_OBSERVED'
    except BaseException:
        import traceback
        summary.update(issue=traceback.format_exc()[-1500:],where=stage)
    actual=save('outside.actual.json',summary)
    print(json.dumps([actual,summary['state'],summary.get('issue'),summary.get('where')]))
    return 0 if not summary.get('issue') else 2
if __name__=='__main__':raise SystemExit(main())
