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

import subprocess,time,sys
clock=calc['specific_issuer_windows']['controls']
assert [clock[k] for k in ('frequency_hz','epoch_qpc','outer_hard_qpc','issuer_work_qpc','issuer_hard_qpc',
         'commit_until_qpc','approval_until_qpc')]==[10000000,10000000,1160000000,780000000,790000000,110000000,430000000]
assert [(clock[k]['work_until_qpc'],clock[k]['hard_until_qpc']) for k in ['entry','root','supervisor']]==[
    (770000000,775000000),(760000000,765000000),(750000000,755000000)]
assert (clock['commit_poll_cycles'],clock['commit_poll_interval_ms'],clock['approval_poll_cycles'],clock['approval_poll_interval_ms'])==(17,250,37,1000)
assert calc['arithmetic']['P_cleanup_edge_ms']==73100
fixture="#include <stdio.h>\n#include \"g2_issuer_clock_bound_v1.h\"\n#include \"g2_qpc_window_v1.h\"\n#include \"g2_post_commit_poll_v1.h\"\n/* Numerical boundaries only. No role entry or process dispatch. */\nint main(void) {\n    G2IssuerClock ic={10000000,10000000,1160000000,780000000,790000000,775000000};\n    G2QpcWindow qw={10000000,10000000,1160000000,790000000,\n                   {{770000000,775000000},{760000000,765000000},{750000000,755000000}}};\n    G2StartPollRoom co,ap;\n    double work,hard;\n    if (!g2_bound_issuer_clock(&ic,10000000,61000000,62000000,90.0,95.0,1.0,&work,&hard)) return 1;\n    if (!(work>77.999 && work<=78.0 && hard>78.999 && hard<=79.0)) return 2;\n    if (g2_bound_issuer_clock(&ic,10000000,61000000,62000000,90.0,95.0,1.5,&work,&hard)) return 3;\n    if (g2_bound_issuer_clock(&ic,10000000,61000000,62000000,90.0,95.0,5.0,&work,&hard)) return 4;\n    for (unsigned i=0;i<3;i++) {\n        if (!g2_project_qpc_window(&qw,i,10000000,440000000,741000000,90,95,&work,&hard)) return 5;\n        if (!(work>74.999 && work<hard)) return 6;\n        if (g2_project_qpc_window(&qw,i,10000000,440000000,qw.roles[i].work,90,95,&work,&hard)) return 7;\n    }\n    if (!g2_start_poll_room(17,250,7,11,&co) || !g2_start_poll_room(37,1000,7,43,&ap)) return 8;\n    if (g2_start_poll_room(36,1000,7,43,&ap) || g2_start_poll_room(17,250,6.999,11,&co)) return 9;\n    if (g2_start_poll_delay(1000,43,43)!=0 || g2_start_poll_delay(1000,20,43)!=1000) return 10;\n    unsigned int count=0;\n    for (unsigned int i=1; i<=5000;i++) {\n        int eligible=g2_bound_issuer_clock(&ic,10000000,61000000,62000000,90.0,95.0,(double)i/1000.0,&work,&hard);\n        if (eligible!=(i<1500U)) return 11;\n        if (eligible) count++;\n    }\n    printf(\"%u %u %u\\n\",count,3U,1500U);\n    return 0;\n}\n".encode('ascii')
args=prior_time['header_test']['compiler_args']
assert Path(args[0]).name.lower()=='cl.exe' and Path(args[0]).is_file() and args==[args[0],'/nologo','/TC','/std:c11','/O1','/W4','/WX','/MT','/utf-8','/guard:cf',
    *[x for x in args if x.startswith('/IC:')],'test.c','/link','/INCREMENTAL:NO','/NXCOMPAT','/GUARD:CF',*[x for x in args if x.startswith('/LIBPATH:C:')]]
assert args[0]==native['builds']['issuer']['args'][0]
folder=HERE/'control'
def save(name,obj):
    b=obj if type(obj) is bytes else encode(obj)
    p=folder/name;create(p,b);return ref(p,b)
def run(label,cmd,limit):
    before=time.perf_counter_ns()
    with subprocess.Popen(cmd,cwd=folder,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
        close_fds=True) as child:
        start=save(label+'.start.json',dict(pid=child.pid,start=before,cmd=cmd))
        late=False
        try:o,e=child.communicate(timeout=limit)
        except subprocess.TimeoutExpired:
            late=True
            save(label+'.cutoff.json',dict(start=start,state='UNKNOWN_NO_RETRY'))
            o,e=child.communicate()
        code=child.returncode
        closed=child.stdout.closed and child.stderr.closed
    child._handle.Close()
    return dict(entry=start,exit=code,stdout=save(label+'.stdout.raw',o),stderr=save(label+'.stderr.raw',e),late=late,
        stream_reads_ended=closed,original_close_returned=True,elapsed=time.perf_counter_ns()-before)
def main():
    assert sys.argv[1:]==['--clock-arithmetic-only'] and not folder.exists()
    folder.mkdir()
    headers=[save(Path(h['path']).name,read(h)) for h in header_refs]
    source=save('test.c',fixture)
    intent=save('intent.json',dict(anchor=ledger,headers=headers,program=source,compiler=ref(Path(args[0]),Path(args[0]).read_bytes()),
        checker=ref(Path(__file__),Path(__file__).read_bytes()),inputs=calc_ref,attempts=1,formal_native_starts=0,automatic_retries=0))
    result=dict(schema='g2-v1295-boundary-header-numerical-only/1',anchor=ledger,intent=intent,state='UNKNOWN_NO_RETRY',
        formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,role_starts=0,automatic_retries=0,
        protected_writes=0,ordinary_remaining=0,formal_R8_approved=None)
    try:
        result['compile']=run('compiler',args,35)
        assert result['compile']['exit']==0 and not result['compile']['late'] and result['compile']['stream_reads_ended']
        exe=folder/'test.exe'
        result['binary']=ref(exe,exe.read_bytes())
        result['test']=run('calculation',[str(exe)],10)
        assert result['test']['exit']==0 and not result['test']['late'] and result['test']['stream_reads_ended']
        assert read(result['test']['stdout']).split()==[b'1499',b'3',b'1500'] and read(result['test']['stderr'])==b''
        result.update(state='NUMERIC_HEADER_BOUNDARIES_CHECKED',tested_tail_ms=[1,5000],passing_tail_ms=[1,1499],
                      first_refused_ms=1500,role_clock_cases=3)
    except BaseException:
        import traceback
        result.update(issue=traceback.format_exc()[-1200:])
    out=save('clock.actual.json',result)
    print(json.dumps([out,result['state'],result.get('issue'),result.get('compile',{}).get('exit'),result.get('test',{}).get('exit')]))
    return 0 if 'issue' not in result else 2
if __name__=='__main__':raise SystemExit(main())
