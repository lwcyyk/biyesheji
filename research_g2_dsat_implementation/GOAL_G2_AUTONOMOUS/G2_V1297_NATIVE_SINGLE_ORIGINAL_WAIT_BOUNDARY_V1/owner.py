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
measured=checked(ROOT/'G2_V1291_NATIVE_ADOPTION_POLL_BOUNDARY_V1'/'actual.json','23d7417a026bf764c44693a507e18a326e588695e3ff0bb2ff872cb54b2bff81')
control=doc(measured)
intent=doc(control['intent'])
assert intent['anchor']==control['anchor']==ledger and intent['source']==driver and intent['sdk']==sdk_ref
read(intent['scope']);read(intent['program']);read(sdk_ref)
assert control['state']=='OBSERVED_LAST_QUERY_AND_POST_QUERY_REFUSAL'
assert control['ordinary_remaining']==control['role_starts']==control['formal_native_starts']==control['protected_writes']==control['automatic_retries']==0
assert control['meter']['live_handles']==control['meter']['process_starts']==0

from types import SimpleNamespace as NS
import copy
build=a['native_issuer_trace_guard_successor']['native_same_build']
native=doc(build)
original=a['native_V1283_to_V1285_simultaneous_P14_source_views']['inputs']
P=doc(original)['P14']
p_body=read(P).decode()
s=read(native['builds']['S']['source']).decode()
source=read(mgr).decode()
obs=read(units['Observer']).decode()
late=read(binder).decode()
assert P['sha256'] in s and 'capture_policy_clock()' in s and 'GetTickCount64()' in s
assert 'policy_monotonic_epoch' in s and 'external_start_monotonic' in s
assert 'self.start = policy["external_start_monotonic"]' in p_body and 'bound = 30 if cleanup else 25 if collection else 20' in p_body
assert 'if not wait_tail(p,60000)' in source and 'adapter.work_fence = api.budget.work_until_ns' in source
assert 'def remaining_seconds(maximum,tail=False,reserve=5):' in source
assert 'started + 640_000_000' in raw.decode()
assert 'capture.done.wait(5)' in obs and 'for capture in self.captures' in obs
assert 'EventCapture(self.api,pout,16384,events=True),EventCapture(self.api,perr,8192)' in obs
def extract(item,names,constants=(),ctx=None):
    code=ast.parse(read(item))
    nodes=[node for node in code.body if getattr(node,'name',None) in names or
           isinstance(node,ast.Assign) and getattr(node.targets[0],'id',None) in constants]
    assert len(nodes)==len(names)+len(constants)
    ctx={'json':json} if ctx is None else ctx
    exec(compile(ast.Module(body=nodes,type_ignores=[]),item['path'],'exec'),ctx)
    return NS(**{k:ctx[k] for k in names})
measure=extract(mgr,('require_clock','clock_json','manager_clock_window'),('NANOSECONDS','ROLE_FIELDS'))
project=extract(units['Observer'],('require','observer_clock_work_deadline'))
coverage=extract(binder,('require','require_native_receive_horizon'))
T=prior_time['clock_model']
ns=1000000
origin=T['epoch_ns']
budget=NS(limits={'R8':dict(work_seconds=T['work_s'],tail_seconds=T['tail_s'])},
          work_until_ns=origin+T['work_s']*1000*ns,tail_until_ns=origin+(T['work_s']+T['tail_s'])*1000*ns)
def project_deadlines(offsets,bounds):
    encoded=measure.manager_clock_window(budget,T['frequency'],offsets,T['sample_ns'])
    data=json.loads(encoded)
    observed=project.observer_clock_work_deadline(data,T['frequency'],budget,T['sample_ns'])
    assert observed==tuple(origin+offsets[key]*ns for key in ('issuer_work_ms','commit_until_ms','approval_until_ms'))
    result=coverage.require_native_receive_horizon(offsets,{'receive_ready_ms':bounds})
    return dict(controls=data,body_bytes=len(encoded),windows=result)
def old_wait(start):
    waits=[]
    clock=NS(moment_ns=lambda:origin+start*ns)
    api=NS(budget=budget,wait=lambda process,timeout,tail:waits.append((timeout,tail)) or False)
    selected=extract(mgr,('require','remaining_seconds','wait_tail'),ctx={'sdk':clock,'api':api})
    assert not selected.wait_tail(None,60000)
    assert len(waits)==1 and waits[0][1] is True
    return waits[0][0]
gap_ref=checked(ROOT/'G2_V1292_NATIVE_ACK_CLOCK_AND_POLICY_EPOCH_AUDIT_V1'/'timing_gaps.json','8fc3aed26ecdd28438ed2c1091822d8091742faee73ad69dc653ad0a9f4e7eaf')
observed=doc(gap_ref)
assert observed['anchor']==ledger and observed['measured']==measured and observed['basis']==timing and observed['manager']==mgr
assert observed['conditional_gap_vs_S_ms']=={'work':15000,'read':20000,'hard':25000}
assert observed['selected_manager_example_ms']['gap_even_before_ancestor_finalization']==6500
for rec in observed['actual_reader'].values():read(rec['input']);read(rec['raw'])
pair_ref=checked(ROOT/'G2_V1293_NATIVE_BOUNDED_TERMINAL_REVIEW_V1'/'pair.json','bc378f8b8a5e7f0469d0ef9507ae34883f4a0c52e3e3af20ac46c386d7409bbf')
proposal=doc(pair_ref)
assert proposal['anchor']==ledger and proposal['earlier_pair']==candidate_ref and proposal['case']==gap_ref and not proposal['protected_published']
for k in ('builder','diff','scope'):read(proposal[k])
new_mgr=proposal['components']['manager']['local']
new_binder=proposal['components']['binder']['local']
assert all(r['future_identity'] is None for r in proposal['components'].values())
calc_ref=checked(ROOT/'G2_V1294_NATIVE_CLOCK_SCENARIO_AND_ORIGINAL_WAIT_CHECKS_V1'/'conditional.json','3d670f13e47576b6b4f92c4ae62b12d7044f1bb6989ada04f0ebc3e12c5432ff')
calc=doc(calc_ref)
assert calc['anchor']==ledger and calc['worktree']==pair_ref and calc['old']==gap_ref
assert calc['formal_R8_approval'] is None and calc['formal_native_starts']==0 and not calc['formal_dispatch_allowed']
assert calc['manager_default_ms']==60000 and len(calc['rejections'])==20 and len(calc['wait_stubs'])==7
header_refs=prior_time['header_refs'][:3]
assert [Path(x['path']).name for x in header_refs]==['g2_issuer_clock_bound_v1.h','g2_qpc_window_v1.h','g2_post_commit_poll_v1.h']
for header in header_refs:
    selected,=[row['candidate'] for row in native['staged_sources'] if Path(row['candidate']['path'])==Path(header['path'])]
    assert read(selected)==read(header)
clock_ref=checked(ROOT/'G2_V1295_NATIVE_HEADER_AND_WAIT_CLOCK_CONTROL_V1'/'control'/'clock.actual.json','71e3865ac068c9a1f1c5f8c4421b69374d1b7535532c31cd5a32430afbf15518')
tested=doc(clock_ref)
compilation=doc(tested['intent'])
assert tested['anchor']==ledger and compilation['inputs']==calc_ref and tested['state']=='NUMERIC_HEADER_BOUNDARIES_CHECKED'
assert tested['first_refused_ms']==1500 and tested['passing_tail_ms']==[1,1499] and tested['ordinary_remaining']==0
for x in ('checker','compiler','program'):read(compilation[x])
for current,ref0 in zip(compilation['headers'],header_refs,strict=True):assert read(current)==read(ref0)
for owner in ('compile','test'):
    run=tested[owner]
    assert not run['late'] and run['stream_reads_ended'] and run['original_close_returned'] and run['exit']==0
    for k in ('entry','stdout','stderr'):read(run[k])
assert read(tested['test']['stdout']).split()==[b'1499',b'3',b'1500'] and read(tested['test']['stderr'])==b''
read(tested['binary'])
def shape(src,key):
    return ast.dump(next(x for x in ast.parse(read(src)).body if getattr(x,'name',None)==key))
current_pair=checked(ROOT/'G2_V1296_NATIVE_ISSUER_TAIL_PREFLIGHT_PAIR_V1'/'preflight_pair.json','2f1ad0ff4ecbab86b8150ae35b41712f334176872edf04cd686adc1fc2b46e59')
review=doc(current_pair)
assert review['anchor']==ledger and review['old']==pair_ref and review['compiled']==clock_ref and review['analytical']==calc_ref
assert review['first_checker_exit']==1 and review['components']['binder']['local']==review['first_binder']
for key in ('source','first_checker','first_binder','scope','diff'):read(review[key])
for item in review['components'].values():read(item['local']);read(item['last_published'])
candidate_manager=review['components']['manager']['local']
assert shape(candidate_manager,'wait_observer_original')==shape(new_mgr,'wait_observer_original')

import ctypes,sys,types,time,threading,subprocess
sdk=types.ModuleType('_ordinary_wait_sdk')
sys.modules[sdk.__name__]=sdk
sdk.__file__=sdk_ref['path']
exec(compile(read(sdk_ref),sdk_ref['path'],'exec',dont_inherit=True),sdk.__dict__)
folder=HERE/'actual'
def save(leaf,value):
    raw=value if type(value) is bytes else encode(value)
    path=folder/leaf
    create(path,raw)
    return ref(path,raw)
worker="""import sys,time,os
end=int(sys.argv[1])
assert 0<end-time.perf_counter_ns()<64_000_000_000
print('ORDINARY_WAIT_CONTROL',os.getpid(),flush=True)
time.sleep(max(0,(end-time.perf_counter_ns())/1e9))
print('END',time.perf_counter_ns(),flush=True)
"""
def main():
    assert sys.argv[1:]==['--two-finite-observations'] and Path(sys.executable)==Path(sdk.INTERPRETER)
    assert not folder.exists()
    folder.mkdir()
    lab={'default':{},'longer_control':{'manager_observer_wait_ms':90000}}
    limits=sdk.default_limits()
    limits['R8'].update(work_seconds=90,tail_seconds=30)
    limits['R1']['process_starts']=0
    api=sdk.Win32(sdk.new_budget(limits))
    identity=NS(value=api.GetCurrentProcess())
    token=api.token(identity)
    assert token['elevated']==0 and token['type']==1 and not token['appcontainer'] and token['user_sid']==sdk.OWNER_SID
    me=api.fingerprint(identity,expected_pid=os.getpid())
    base=api.budget.work_until_ns-90_000_000_000
    target=base+63_000_000_000
    first=save('intent.json',dict(anchor=ledger,manager=candidate_manager,caller=ref(Path(__file__),Path(__file__).read_bytes()),
      scope=ref(HERE/'SCOPE.md',(HERE/'SCOPE.md').read_bytes()),code_sha=digest(worker.encode()),inputs=lab,actor=me,
      epoch=base,target=target,work=api.budget.work_until_ns,hard=api.budget.tail_until_ns,ordinary_starts_max=2,
      formal_roles=0,automatic_retries=0))
    result=dict(schema='g2-v1297-one-wait-comparison/1',anchor=ledger,intent=first,starts={},timings={},terminal={},
       state='UNKNOWN_NO_RETRY',formal_native_starts=0,formal_native_remaining=1,role_starts=0,
       ordinary_remaining=0,automatic_retries=0,formal_dispatch_allowed=False,protected_writes=0)
    children={};threads=[];begin=time.perf_counter_ns
    event=threading.Event()
    def one(label):
        c=children[label]
        obj=NS(value=int(c._handle))
        values=[];clocks=[]
        def moment():
            t=sdk.moment_ns()
            clocks.append(t)
            return t
        def observe(h,n,tail):
            assert not values and h is obj and h.value==int(c._handle) and tail is True
            row=dict(request_ms=n,before=begin())
            values.append(row)
            row['signaled']=api.wait(obj,n,tail=tail)
            row['returned']=begin()
            return row['signaled']
        data=dict(source=candidate_manager,start_record=result['starts'][label],calls=values,clock_values=clocks)
        try:
            fn=extract(candidate_manager,('require','wait_observer_original'),('NANOSECONDS',),
                {'sdk':NS(moment_ns=moment),'api':NS(budget=api.budget,wait=observe)})
            assert event.wait(3)
            data['returned']=fn.wait_observer_original(obj,lab[label])
            data['observed']=begin()
            data['live_after_return']=c.poll() is None
        except BaseException as exc:
            data.update(error=type(exc).__name__,message=str(exc)[:140])
        result['timings'][label]=save(label+'.wait.json',data)
    try:
        try:
            for label in lab:
                c=subprocess.Popen([sys.executable,'-I','-S','-B','-u','-X','utf8','-c',worker,str(target)],
                    stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,close_fds=True)
                children[label]=c
                born=api.fingerprint(NS(value=int(c._handle)),expected_pid=c.pid)
                assert not born['exited'] and Path(born['image'])==Path(sys.executable)
                result['starts'][label]=save(label+'.birth.json',dict(original=born,control=first,at=begin()))
            for k in lab:
                t=threading.Thread(target=one,args=(k,))
                threads.append(t)
                t.start()
            event.set()
            for t in threads:t.join()
        finally:
            event.set()
            for t in threads:
                if t.ident is not None:t.join()
            for label,c in children.items():
                out,err=c.communicate()
                h=NS(value=int(c._handle))
                final=api.terminal_fingerprint(h,doc(result['starts'][label])['original'])
                returned=api.exit_code(h)
                closed=c.stdout.closed and c.stderr.closed
                c._handle.Close()
                result['terminal'][label]=save(label+'.terminal.json',dict(original=final,exit=returned,wait_code=c.returncode,after=begin(),
                   stdout=save(label+'.stdout.raw',out),stderr=save(label+'.stderr.raw',err),close_returned=True,streams_ended=closed))
        for k in lab:
            control=doc(result['timings'][k]);x=doc(result['terminal'][k])
            assert len(control['calls'])==1 and control['returned']==(k=='longer_control')
            assert x['exit']==x['wait_code']==0 and x['close_returned'] and x['streams_ended'] and read(x['stderr'])==b''
            assert x['original']['same_original_handle'] and x['after']<api.budget.tail_until_ns
        result['state']='FINITE_FIRST_RETURN_AND_BOTH_ORIGINAL_TERMINALS_CONFIRMED'
    except BaseException:
        import traceback
        result['issue']=traceback.format_exc()[-1300:]
    result['sdk']=api.budget.snapshot()
    rec=save('outside.actual.json',result)
    print(json.dumps([rec,result['state'],result.get('issue')]))
    return 2 if 'issue' in result else 0
if __name__=='__main__':raise SystemExit(main())
