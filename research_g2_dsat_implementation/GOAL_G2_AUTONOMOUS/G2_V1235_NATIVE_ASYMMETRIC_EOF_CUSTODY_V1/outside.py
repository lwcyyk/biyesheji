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
ledger=checked(ROOT/"G2_V1234_PARTIAL_LEDGER_V1.json","18be852ac10816f5fec1aecedf17a974d9a296304ec3ca457056d613b01d28ca")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1234'
assert prior['acceptance']['sha256']=='d86244b04ddbce8bc4872870d191566f5de0e492f1868dd3324a7fe0da9e3ac4'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import sys,subprocess,ctypes,time
from ctypes import wintypes
if not __debug__:raise RuntimeError('assertions required')
if __name__!='__main__' or sys.argv[1:]!=['--one-custody-control']:raise SystemExit(64)
guard=checked(HERE/'scope.frozen.json','07346c25cf357aaae41bdcb1c99137d91fe16c6ff7d9b41285e5624a86fa965c')
plan=doc(guard)
assert plan['anchor']==ledger and plan['max_attempts']==1 and plan['automatic_retries']==0
code=plan['code']
assert code==checked(HERE/'compare.py','d309d3241adba8b67731abe7eced320b7851814b831cf5b54025fe7d0eedbc97')
assert plan['reader']==a['native_V1193_to_V1195_quiet_and_full_fragment']['worktree']
for k in ('scope','reader','binding','preflight'):read(plan[k])
assert not (HERE/'actual').exists() and not list(HERE.glob('launcher.*'))
assert Path(sys.executable)==Path(r'C:\Program Files\Python314\python.exe')
k=ctypes.WinDLL('kernel32.dll',use_last_error=True)
k.GetProcessTimes.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(ctypes.c_ulonglong)]*4
k.GetProcessTimes.restype=wintypes.BOOL
k.GetProcessId.argtypes=[wintypes.HANDLE]
k.GetProcessId.restype=wintypes.DWORD
def observe(process):
    h=wintypes.HANDLE(int(process._handle))
    fields=[ctypes.c_ulonglong() for _ in range(4)]
    assert k.GetProcessTimes(h,*(ctypes.byref(x) for x in fields)) and k.GetProcessId(h)==process.pid
    return dict(pid=process.pid,created=fields[0].value,exited=fields[1].value)
def save(name,body):
    raw=body if isinstance(body,bytes) else encode(body)
    target=HERE/('launcher.'+name)
    create(target,raw)
    return ref(target,raw)
start=save('intent.json',dict(code=code,plan=guard,begin=time.perf_counter_ns(),launches=1,
   launcher=ref(Path(__file__),Path(__file__).read_bytes()),formal_native_starts=0,automatic_retries=0))
with subprocess.Popen([sys.executable,'-I','-S','-B','-u','-X','utf8',code['path'],'--one-asymmetric-window'],
    stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,close_fds=True) as child:
    orig=observe(child)
    first=save('started.json',dict(birth=orig,at=time.perf_counter_ns(),intent=start))
    late=False
    try:
        out,err=child.communicate(timeout=29)
    except subprocess.TimeoutExpired as exc:
        late=True
        save('cutoff.stdout.raw',exc.output or b'')
        save('cutoff.stderr.raw',exc.stderr or b'')
        save('retained.json',dict(birth=first,at=time.perf_counter_ns(),state='UNKNOWN_RETAINED_NO_RETRY'))
        out,err=child.communicate()
    last=observe(child)
    rc=child.returncode
    closed=child.stdout.closed and child.stderr.closed
child._handle.Close()
stdout=save('stdout.raw',out)
stderr=save('stderr.raw',err)
actual=save('actual.json',dict(started=first,terminal=last,original_close_returned=True,exit=rc,
    streams_closed=closed,stdout=stdout,stderr=stderr,late=late,end=time.perf_counter_ns()))
print(json.dumps([actual,rc,late,out[-1250:].decode('utf8','replace'),err[-900:].decode('utf8','replace')]))
assert not orig['exited'] and last['created']==orig['created'] and last['exited']>=last['created'] and closed
raise SystemExit(0 if rc==0 and not late and not err else 2)
