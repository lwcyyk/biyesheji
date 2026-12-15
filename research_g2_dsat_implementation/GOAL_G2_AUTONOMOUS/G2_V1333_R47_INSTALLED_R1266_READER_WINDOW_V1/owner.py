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

release=checked(ROOT/'G2_V1331_TWO_PUBLISHER_CURRENT_IDENTITY_JOIN_V1'/'independent.json','60d276a7d7cf8dc42a0056ae35db5dd04ba6d7ff23ddc30520a7bb69cdc130a9')
joined=doc(release)
assert joined['anchor']==ledger
binding=checked(ROOT/'G2_V1332_CURRENT_PROTECTED_INPUT_REBIND_V1'/'current_inputs.json','b564b13eb509685602cdf6e7c8b8ff7c2e4564ae87ea1268dd5a2c653066eedc')
bound=doc(binding)
assert bound['anchor']==ledger and bound['state']=='SOURCE_WINDOW_REBOUND_BOTH_DRAFTS_CLOSED'
assert doc(bound['intent'])['release']==release and bound['held_count']==bound['released']==327
assert bound['native_unsigned_refusal']=='LATE_PLAN_EXISTING_DISPATCH_SCOPE'
scope=checked(ROOT/'G2_V1333_R47_INSTALLED_R1266_READER_WINDOW_V1'/'SCOPE.md','ef882f41ed8453b9e413cd873e1dfab5cfde74ced9ae66642eab66e2221ec7de')
reader_template=a['r47_V1162_V1163_current_origin_policy_and_selected_reads']['read_probe']
assert reader_template['sha256']=='99942f826b0ec09d4805ac6ef9041c9d3e54a09160e7ec5b745a25eae8cd27d2'
prior_reader=read(reader_template).decode()
policy=doc(bound['r47_policy'])
runtime=doc(bound['r47_runtime'])
driver_lock=doc(bound['driver_lock'])
assert policy['runtime_origin_lock']==bound['r47_runtime'] and policy['driver_execution_lock']==bound['driver_lock']
assert not any(v['approved'] or v['execution_authorized'] for v in (policy,runtime,driver_lock))
assert all(x['approval_status']=='PENDING' and x['approved_maximum'] is None for x in policy['resources'])
assert len(runtime['files'])==154 and len(driver_lock['input_pins'])==8
supervisor=joined['objects']['R47Supervisor']
driver=joined['objects']['R47Driver']
assert policy['supervisor_sha256']==supervisor['sha256'] and policy['driver_path']==driver['path']
assert runtime['published_supervisor_checked_sha256']==supervisor['sha256'] and runtime['published_driver_checked_sha256']==driver['sha256']
image=Path(policy['python_path'])
assert image==Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\python.exe')
assert digest(image.read_bytes())==policy['python_sha256']
old_model=a['r47_V1269_V1270_input_window_and_pending_controls']['provisional']
projected=doc(old_model)['provisional_controls']

import ast
script=checked(ROOT/'G2_V1333_R47_INSTALLED_R1266_READER_WINDOW_V1'/'reader.py','a7fe8f5f53dfd942fdb9e901c218cc254a45441c302335a6a6c09f20e09ceb87')
original_reader=read(supervisor)
assert original_reader.splitlines()[88].startswith(b'class SECURITY_ATTRIBUTES')
compile(read(script),script['path'],'exec',dont_inherit=True)
host_controls=doc(a['r56_V1310_to_V1312_ordinary_nested_job_and_same_W']['inputs'])
helper=host_controls['helper'];basis=host_controls['owner']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert basis['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
def roster():
    items={Path(r['path']):r for r in runtime['files']}
    assert len(items)==154
    for name,h in driver_lock['input_pins'].items():
        p=Path(name)
        if p in items:assert items[p]['sha256']==h
        else:items[p]=dict(path=name,sha256=h,bytes=p.stat().st_size,links=1)
    for x in [bound['r47_policy'],bound['r47_runtime'],bound['driver_lock'],script,reader_template]:
        p=Path(x['path'])
        assert p not in items
        items[p]=x
    return items

import ctypes,subprocess,time
from ctypes import wintypes
from contextlib import ExitStack
kernel=ctypes.WinDLL('kernel32.dll',use_last_error=True)
kernel.GetProcessTimes.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(ctypes.c_ulonglong)]*4
kernel.GetProcessTimes.restype=wintypes.BOOL
kernel.GetProcessId.argtypes=[wintypes.HANDLE];kernel.GetProcessId.restype=wintypes.DWORD
api=kernel
mod=types.ModuleType('_readonly_fixed_input_window')
mod.__file__=helper['path']
exec(compile(read(helper),mod.__file__,'exec',dont_inherit=True),mod.__dict__)
nodes=[n for n in ast.parse(read(basis)).body if getattr(n,'name',None) in ('Handles','guard','recheck','stamp')]
assert len(nodes)==4
exec(compile(ast.Module(nodes,type_ignores=[]),'<original hold functions>','exec'),globals())
live=HERE/'actual'
def main():
    assert sys.argv[1:]==['--measure-r1266-inputs-once'] and not live.exists() and not ctypes.windll.shell32.IsUserAnAdmin()
    assert not Path(policy['output_root']).exists() and not Path(driver_lock['output_root']).parent.exists()
    items=roster()
    assert len(items)==164 and sum(x['bytes']+1 for x in items.values())<=67108864
    live.mkdir()
    owner=ref(Path(__file__),Path(__file__).read_bytes())
    begin=time.perf_counter_ns();end=begin+90_000_000_000
    intent=save(live/'intent.json',dict(anchor=ledger,scope=scope,source=owner,reader=reader_template,component=script,release=release,
       drafts=binding,helper=helper,basis=basis,holder=os.getpid(),start=begin,end=end,ordinary_quota=1,automatic_retries=0,
       formal_R47_starts=0,formal_native_starts=0))
    result=dict(schema='g2-v1333-ordinary-source-account/1',anchor=ledger,intent=intent,state='UNKNOWN_NO_RETRY',ordinary_remaining=0,
       formal_R47_starts=0,formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,
       role_starts=0,automatic_retries=0,protected_writes=0)
    stack=Handles();held=[]
    try:
        try:
            with stack:
                for p,record in items.items():guard(stack,held,p,record)
                recheck(held)
                assert len({i['identity'] for _,_,i in held})==len(items)
                result['sources']=save(live/'held.json',[r for _,_,r in held])
                args=[str(image),'-I','-S','-B','-X','utf8',script['path']]
                assert time.perf_counter_ns()<end
                with subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,close_fds=True,
                   cwd=policy['working_directory'],env={'SystemRoot':r'C:\Windows','WINDIR':r'C:\Windows'},creationflags=8) as p:
                    b=stamp(p)
                    cfg=dict(holder=os.getpid(),child=p.pid,begin=begin,deadline=end,supervisor=supervisor,
                             driver=driver,reader=reader_template,policy=bound['r47_policy'])
                    born=save(live/'birth.json',dict(identity=b,intent=intent,request=cfg,at=time.perf_counter_ns()))
                    result['birth']=born
                    late=False
                    try:out,err=p.communicate(encode(cfg),timeout=max(.1,(end-time.perf_counter_ns())/1e9))
                    except subprocess.TimeoutExpired:
                        late=True;save(live/'cutoff.json',dict(birth=born,state='UNKNOWN_NO_RETRY'))
                        out,err=p.communicate()
                    stop=stamp(p)
                    rc=p.returncode;done=p.stdout.closed and p.stderr.closed
                p._handle.Close()
                terminal=save(live/'terminal.json',dict(birth=born,identity=stop,exit=rc,late=late,streams_ended=done,original_closed=True,
                     stdout=save(live/'stdout.raw',out),stderr=save(live/'stderr.raw',err),at=time.perf_counter_ns()))
                result['terminal']=terminal
                recheck(held)
                result['last_observed']=time.perf_counter_ns()
                assert not late and b['exited']=='0' and b['pid']==stop['pid'] and b['created']==stop['created'] and int(stop['exited'])>int(stop['created'])
                assert done and not err and rc==0,(rc,err[-600:])
                data=json.loads(out)
                assert data['child']==p.pid and data['holder']==os.getpid() and data['refusal']=='RESOURCE_LIMIT_NOT_APPROVED'
                result['measured']=data['measured']
                assert not Path(policy['output_root']).exists() and not Path(driver_lock['output_root']).parent.exists()
        finally:result.update(held=len(held),released=len(stack.closed),closed=time.perf_counter_ns())
        assert len(stack.closed)==164 and result['closed']<end
        result['state']='UNAPPROVED_POLICY_REFUSED_SELECTED_R1266_SOURCES_MEASURED'
    except BaseException:
        import traceback
        result['issue']=traceback.format_exc()[-1450:]
    rec=save(live/'outside.actual.json',result)
    print(json.dumps([rec,result['state'],result.get('issue'),result.get('measured')]))
    return 2 if 'issue' in result else 0
if __name__=='__main__':raise SystemExit(main())
