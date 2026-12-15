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
ledger=checked(ROOT/"G2_V1327_PARTIAL_LEDGER_V1.json","e2252b412c614d003a679cc098b876787e6433b88ad0b7d6f9330f9c9080ac96")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1327'
assert prior['acceptance']['sha256']=='d31d47ad835a4f49d2141f886b6c7d7cb8ca353f26cd0a486dab07d00a1d7ab4'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import sys,types
if not __debug__:raise RuntimeError('assertions required')
cross=a['V1325_V1326_combined_handoff_and_preread_check']
presentation=doc(cross['checked'])
controls=doc(cross['existing_control'])
assert presentation['packages_in_order']==cross['ordered']==controls['current_packages']
assert cross['verifier']['sha256']=='365009083b5d056ed0b0882cda1bd8377bc42212b22546ed1b9cea038997b74f'
checker=types.ModuleType('_verified_publication_data_only')
checker.__file__=cross['verifier']['path']
exec(compile(read(cross['verifier']),checker.__file__,'exec',dont_inherit=True),checker.__dict__)
assert checker.current==cross['ordered']
order=['V1324','V1274']
assert list(checker.current)==order
assert presentation['source_bytes']==374327
def save(path,x):
    data=x if isinstance(x,bytes) else encode(x)
    create(path,data)
    return ref(path,data)

import subprocess,ctypes,time
from ctypes import wintypes as wt
live=HERE/'actual'
api=ctypes.WinDLL('kernel32.dll',use_last_error=True)
api.GetProcessId.argtypes=[wt.HANDLE]
api.GetProcessId.restype=wt.DWORD
api.GetProcessTimes.argtypes=[wt.HANDLE]+[ctypes.POINTER(ctypes.c_ulonglong)]*4
api.GetProcessTimes.restype=wt.BOOL
def stamp(proc):
    values=[ctypes.c_ulonglong() for _ in range(4)]
    h=wt.HANDLE(int(proc._handle))
    assert api.GetProcessId(h)==proc.pid and api.GetProcessTimes(h,*(ctypes.byref(z) for z in values))
    return dict(pid=proc.pid,created=str(values[0].value),exited=str(values[1].value))
def ready(key):
    spec=checker.plan_info(key)
    info,raw=checker.gather(spec)
    outcome=checker.verify(key,spec,info,raw)
    assert outcome['state']=='PRE_READBACK_DATA_JOIN_ONLY' and not outcome['independent_record_present'] and 'readback' not in info
    assert raw['output']['role_starts']==raw['output']['formal_native_starts']==0 and raw['exit']['original_close_returned'] is True
    assert Path(sys.executable)==Path(raw['exit']['child_image'])
    source=spec['docs']['publisher']
    assert Path(source['path'])==spec['folder']/'publish_frozen.py'
    read(source)
    return dict(artifacts=info,package=spec['package'],entry=source,wrapper=spec['docs']['wrapper'],exit=raw['exit'],
        evidence=outcome)
bootstrap="""import sys
from pathlib import Path
from _sha2 import sha256
source=Path(sys.argv[1])
with source.open('rb',buffering=0) as stream:body=stream.read(int(sys.argv[2])+1)
assert len(body)==int(sys.argv[2]) and sha256(body).hexdigest()==sys.argv[3]
sys.argv=[str(source),'--independent-readback',sys.argv[4]]
exec(compile(body,str(source),'exec',dont_inherit=True),{'__name__':'__main__','__file__':str(source)})
"""
compile(bootstrap,'-c','exec')
def one(key,row):
    assert ready(key)==row
    source=row['entry']
    issued=save(live/(key+'.intent.json'),dict(origin=key,before=row['evidence'],source=source,
        wrapper=row['wrapper'],mode='--independent-readback',once=1,automatic_retries=0,at=time.perf_counter_ns()))
    args=[sys.executable,'-I','-S','-B','-u','-X','utf8','-c',bootstrap,source['path'],str(source['bytes']),source['sha256'],row['wrapper']['sha256']]
    with subprocess.Popen(args,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
              cwd=str(ROOT),close_fds=True) as p:
        b=stamp(p)
        born=save(live/(key+'.birth.json'),dict(intent=issued,original=b,at=time.perf_counter_ns()))
        late=False
        try:out,err=p.communicate(timeout=90)
        except subprocess.TimeoutExpired:
            late=True
            save(live/(key+'.cutoff.json'),dict(state='UNKNOWN_NO_RETRY',birth=born))
            out,err=p.communicate()
        end=stamp(p)
        streams=dict(stdout_end=p.stdout.closed,stderr_end=p.stderr.closed)
        rc=p.returncode
    p._handle.Close()
    evidence=save(live/(key+'.terminal.json'),dict(birth=born,original=end,exit=rc,late=late,**streams,
        stdout=save(live/(key+'.stdout.raw'),out),stderr=save(live/(key+'.stderr.raw'),err),
        close_returned=True,at=time.perf_counter_ns()))
    assert not late and b['exited']=='0' and b['created']==end['created'] and int(end['exited'])>int(end['created'])
    assert all(streams.values()) and not err and rc==0,(rc,err[-250:],out[:390])
    assert json.loads(out)==dict(state='PASS_INDEPENDENT_READBACK_'+checker.expect[key],objects=row['evidence']['files'])
    spec=checker.plan_info(key)
    info,raw=checker.gather(spec)
    after=checker.verify(key,spec,info,raw)
    assert after['independent_record_present'] and raw['readback']['actor']['pid']==p.pid and str(raw['readback']['actor']['created'])==end['created']
    assert {k:v for k,v in info.items() if k!='readback'}==row['artifacts']
    return dict(terminal=evidence,comparison=after,readback=info['readback'])
def main():
    assert sys.argv[1:]==['--consume-each-readback-once'] and not live.exists()
    assert not ctypes.windll.shell32.IsUserAnAdmin()
    rows={key:ready(key) for key in order}
    assert int(rows['V1324']['exit']['child_exited'])<=int(rows['V1274']['exit']['child_created'])
    live.mkdir()
    intent=save(live/'intent.json',dict(anchor=ledger,wrapper=cross['checked'],checker=cross['verifier'],
       source=ref(Path(__file__),Path(__file__).read_bytes()),order=order,inputs=rows,operator_pid=os.getpid(),
       one_readback_each=True,bootstrap_sha=digest(bootstrap.encode()),protected_writes=0,automatic_retries=0,formal_native_starts=0))
    result=dict(schema='g2-v1330-independent-ordinary-post-publication/1',intent=intent,anchor=ledger,
       statuses={},state='UNKNOWN_NO_RETRY',formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,
       formal_R47_starts=0,formal_R56_starts=0,protected_writes=0,automatic_retries=0)
    for key in order:
        try:result['statuses'][key]=one(key,rows[key])
        except BaseException:
            import traceback
            result['statuses'][key]=dict(state='UNKNOWN_NO_RETRY',trace=traceback.format_exc()[-1200:])
    if all('readback' in x for x in result['statuses'].values()):result['state']='BOTH_FROZEN_INDEPENDENT_READBACKS_COMPLETED'
    rec=save(live/'outside.actual.json',result)
    print(json.dumps([rec,result['state'],{k:x.get('trace',x.get('readback')) for k,x in result['statuses'].items()}]))
    return 0 if result['state'].startswith('BOTH_') else 2
if __name__=='__main__':raise SystemExit(main())
