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
ledger=checked(ROOT/"G2_V1315_PARTIAL_LEDGER_V1.json","8f734d68e24f9fd22bb0f3001f22d70ad5769d47cb45986b594405b0126272e1")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1315'
assert prior['acceptance']['sha256']=='13c4e8b722e2104bc7e9bfe905898030217f758720f11f1ea2211123b357ea86'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
import ast
import threading
from contextlib import ExitStack
from types import SimpleNamespace as NS
from functools import wraps
from copy import deepcopy
scope=checked(ROOT/'G2_V1316_NATIVE_TERMINAL_PRODUCER_CONSUMER_CASE_V1'/'SCOPE.md','5470af73c4fe7b3f778453e0491cf15b5163d569e13d7570f0f006cb7444dfa3')
previous=a['native_V1150_current_console_draft_and_ordinary_source_window']
route_ref=previous['source_route']
assert route_ref['sha256']=='379adb44cf3688b642c511764d68be78c501f2e1097be97e033f7adb50caffa3'
route=doc(route_ref)
units=route['selected_components']
pair=a['native_V1291_to_V1298_management_ack_and_terminal_wait']['worktree']
base=doc(previous['unapproved_base'])
assert not base['dispatch_enabled'] and base['formal_approved_resources']==a['formal_approved_resources']
assert not route['formal_dispatch_allowed'] and len(base['runtime_sources'])==167
pins={'Observer':'00d2b12192f3180bd9784fcd48b07f986e4b0fa474f2681c690191e3dcd07790',
      'PositiveDriver':'0f301c8030bdd4d016d97abdbcaf33bfdb645887749d3f576339cf26ad10a9c6',
      'PositiveManager':'2fd57eb9daad900beb01853f53e9ca61d712fde8043d3b2f67f2a114a3ad95ef',
      'AuthorityTerminalStreamEvidence':'8740d1e144d13b6c7bdd4ae79649900931e10ec38b5f249481419937a4c4cd51',
      'AuthorityReceiptSeal':'5b73a8fdbda23657548c038a7c91e74d924bd585b53b2c222e1ba8e082f23599',
      'WindowsHostSDK':'1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d'}
for key,h in pins.items():
    assert units[key]['sha256']==h
    read(units[key])
published={k:units[k] for k in ('Observer','PositiveDriver','PositiveManager','LateManagerPlan')}
prior={**published,'PositiveManager':pair['manager']['local'],'LateManagerPlan':pair['binder']['local']}
assert prior['PositiveManager']['sha256']=='9ed50d1942d2fc61ca849930337364e5bfb12d3872613b6c01f715a820c51257'
assert prior['LateManagerPlan']['sha256']=='0a6be689347c119330fc152c07ebacf561835c5c2ecc09c53385bd98fd62d7cc'
for t in prior.values():read(t)
def node(src,name):
    return next(t for t in ast.parse(src).body if getattr(t,'name',None)==name)
def subset(info,names,env):
    src=read(info)
    nodes=[node(src,k) for k in names]
    exec(compile(ast.Module(body=nodes,type_ignores=[]),info['path'],'exec',dont_inherit=True),env)
    return NS(**{k:env[k] for k in names})
def lib(info):
    env={'__name__':'_isolated_data_functions_','__file__':info['path']}
    exec(compile(read(info),info['path'],'exec',dont_inherit=True),env)
    return NS(**{k:x for k,x in env.items() if not k.startswith('__')})
proof_api=lib(units['AuthorityTerminalStreamEvidence'])
assert proof_api.ROLES==('observer','issuer','entry') and proof_api.LANES==('stdout','stderr')
sdk_tree=node(read(units['WindowsHostSDK']),'Win32')
def submethod(owner,k):return next(x for x in owner.body if getattr(x,'name',None)==k)
def result_fields(name):
    fn=submethod(sdk_tree,name)
    r,=[x for x in ast.walk(fn) if isinstance(x,ast.Return)]
    return [k.value for k in r.value.keys]
identity_fields=result_fields('identity')
assert identity_fields==['identity','bytes','directory']
terminal_fields=result_fields('terminal_fingerprint')
assert set(terminal_fields)=={'pid','created','exited','image','in_job','image_and_job_observed','same_original_handle'}
def wire(x):return (json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':'))+'\n').encode('ascii')
def fake_id(i):return f'{i:048x}'

case_ref=checked(ROOT/'G2_V1316_NATIVE_TERMINAL_PRODUCER_CONSUMER_CASE_V1'/'counterexample.json','c60be30aad0c478be2e62809850df7b64acc1e8b5a4c4d7233dc6b3fbfbeb90e')
case=doc(case_ref)
assert case['anchor']==ledger and case['prior']==prior and case['scope']==scope and case['protected']==published
assert case['verifier']==units['AuthorityTerminalStreamEvidence']
assert case['state']=='REPRODUCED_STATE_AND_TWO_MISSING_PATHS'
assert [x['verified_lanes'] for x in case['published_and_isolations']]==[0,0,0,6]
harness=lib(case['program'])

stage_ref=checked(ROOT/'G2_V1317_NATIVE_BOUND_CHECKPOINT_WORKTREE_V1'/'worktree.json','d7c7aa50e804785e19034588375d6b1bd6b4b42021853940e0ba623468963960')
stage=doc(stage_ref)
assert stage['case']==case_ref and stage['anchor']==ledger and stage['consuming_verifier']==case['verifier']
bundle={k:v['local'] for k,v in stage['components'].items()}
assert bundle['LateManagerPlan']==prior['LateManagerPlan']
assert all(x['future_identity'] is None for x in stage['components'].values())
read(stage['patch']);read(stage['builder'])
draft=doc(stage['draft'])
assert not draft['dispatch_enabled'] and draft['formal_approved_resources']==a['formal_approved_resources']
assert draft['driver']['identity'] is None and draft['driver']['sha256']==bundle['PositiveDriver']['sha256']
for k in ('runtime_sources','observer_source_records','protected_role_objects'):
    row,=[v for v in draft[k] if v['sha256']==bundle['Observer']['sha256']]
    assert row['identity'] is None
obs_src,driver_src,manager_src,binder_src=[read(bundle[k]).decode() for k in ('Observer','PositiveDriver','PositiveManager','LateManagerPlan')]
assert bundle['Observer']['sha256'] in driver_src and bundle['Observer']['sha256'] in manager_src and bundle['PositiveDriver']['sha256'] in manager_src
physical_scope=checked(ROOT/'G2_V1318_NATIVE_SIX_LANES_INTEGRATION_V1'/'SCOPE.md','b9d47443055f992ca50fe91aff5e60a2d9e969ac036d46b3f5283ca2f84c72d5')
native_ref=a['native_issuer_trace_guard_successor']['native_same_build']
build=doc(native_ref)['builds']['issuer']
assert build['binary']['sha256']==units['issuer']['sha256']
native_body=read(build['source']).decode()
assert 'raw,i?8192:G2_ISSUER_STATUS_REQUEST_CEILING' in native_body
incs={}
for leaf,h in [('supervisor_candidate.c','9884abb372bc5a7a5bb2ce259a72e99319cff03a4bb6091e3fd0ff801d298cc3'),
    ('source_preparation.c','43b9cb82332b6f36eb7020ac58cb818ce236b5dc3e1bd126ec7b00d7e3a83587'),
    ('g2_issuer_entry_status_grants_v1.h','eeb34d34b0f06a64fe516d23cfce17ae4174093abda7c0d8228f33719ab736c6')]:
    p=Path(build['source']['path']).with_name(leaf)
    assert str(p).encode() in read(build['stdout'])
    incs[leaf]=checked(p,h)
header=checked(ROOT/'G2_V574_LIVE_ISSUER_CONTROLLER_V1'/'g2_live_entry_controller_v2.h','58b0b8cc17623c308f200e7ca0a5ebaaf5947bd4214938e4629d608528fd8b98')
assert header['path'].encode() in read(build['stdout']) and b'request>stream->cap-stream->bytes' in read(header)
assert b'#define REPORT_CAP 262144' in read(incs['supervisor_candidate.c'])
assert b'#define G2_ENTRY_SUMMARY_CAP REPORT_CAP' in read(incs['source_preparation.c'])
for literal in (b'G2_ISSUER_STATUS_PIPE_CAP 4096U',b'G2_ISSUER_STATUS_REQUEST_CEILING (G2_ENTRY_SUMMARY_CAP + G2_ISSUER_STATUS_PIPE_CAP)'):
    assert literal in read(incs['g2_issuer_entry_status_grants_v1.h'])
assert 'stdout_capture.pipe, 32768, events=True' in manager_src and 'stderr_capture.pipe, 8192' in manager_src
assert 'pout,16384,events=True' in obs_src and 'perr,8192' in obs_src and "actual['bytes']<=4096*56" in obs_src
lane_limits=dict(observer_stdout=32768,observer_stderr=8192,issuer_stdout=16384,issuer_stderr=8192,entry_stdout=266240,entry_stderr=8192)
widths={proof_api.ARCHIVE_PREFIX[role]+lane+'.raw':lane_limits[role+'_'+lane] for role in proof_api.ROLES for lane in proof_api.LANES}
widths['issuer.trace.prefix.bin']=4096*56
assert sum(widths.values())==569344
def fill(k,n):
    lead=b'ORDINARY WIDE LANE MODEL ONLY '+k.encode()+b'\n'
    return (lead*((n//len(lead))+1))[:n]
def payload():
    body={k:fill(k,n) for k,n in lane_limits.items() if k!='issuer_stdout'}
    body['trace']=fill('trace',widths['issuer.trace.prefix.bin'])
    memory=harness.Memory(Path(r'D:\ONLY_A_WIDTH_MODEL'))
    harness.close_case(bundle,memory,body)
    pad=lane_limits['issuer_stdout']-len(memory.items['observer.issuer.stdout.raw'][1])
    assert pad>2
    body['issuer_prefix']=fill('issuer_stdout',pad-1)+b'\n'
    return body

receipt_ref=checked(ROOT/'G2_V1319_NATIVE_SIX_LANES_ACCOUNTING_V1'/'independent.json','1d12b9a640f35defd6a1351e97fc589295f809c1952cbfdf1400b3e4e62b9d93')
tail_ref=checked(ROOT/'G2_V1320_NATIVE_AUTHORITY_TAIL_COHABITATION_V1'/'tail_model.json','66454c87d7674977004493976f812ce391afe6ade83d76759fc60b5e7011f91a')
tail=doc(tail_ref)
cost=doc(receipt_ref)
assert tail['reader']==receipt_ref and tail['stage']==cost['stage']==stage_ref and tail['anchor']==cost['anchor']==ledger
read(tail['verifier']);read(cost['verifier'])
for row in cost['inventory']:read(row)
sizing_ref=cost['retention_reference']
sizing=doc(sizing_ref)
assert sizing['conditional_joint']['total_reservation_bytes']==3369066
draft_ref=stage['draft']
assert not stage['protected_published'] and not draft['dispatch_enabled'] and draft['formal_native_remaining']==1
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

import re
joint_ref=checked(ROOT/'G2_V1321_NATIVE_CURRENT_BUILD_JOINT_TERMINAL_COST_V1'/'selected_joint.json','07d3bae3f2bbc00fe7dd7b4ec193f694843f15fb55796eb614a3ec402946fbe1')
summary=doc(joint_ref)
assert summary['raw_readback']==receipt_ref and summary['authority_tail']==tail_ref and summary['stage']==stage_ref
physical=cost['origin']
actual=doc(physical)
refs=dict(V1316=case_ref,V1317=stage_ref,V1318=physical,V1319=receipt_ref,V1320=tail_ref,V1321=joint_ref,
          introduction=scope,physical_scope=physical_scope,events=actual['data_events'])
checks=dict(V1316=case['program'],V1317=stage['builder'],V1318=doc(actual['intent'])['caller'],
    V1319=cost['verifier'],V1320=tail['verifier'],V1321=summary['verifier'])
previous_paper=a['thesis_V1314_nested_r56']['paper']
paper=checked(HERE/'G2_NATIVE_TERMINAL_INTERFACE_V23.md','7b78cf6344dfabd18bef1d663de4ff79ba58ae18407964b38e6f6948c9af1cfe')
for row in (previous_paper,*refs.values(),*checks.values()):read(row)
for row in (case,stage,actual,cost,tail,summary):
    assert row['anchor']==ledger and row['formal_native_starts']==0 and row['formal_native_remaining']==1
    assert not row['formal_dispatch_allowed'] and row['role_starts']==0 and row['protected_writes']==0
body=read(paper).decode()
links=[(HERE/x).resolve() for x in re.findall(r'\]\(([^)]+)\)',body)]
assert len(links)==len(set(links))==10 and set(links)=={Path(x['path']) for x in (previous_paper,*refs.values())}
assert [x['verified_lanes'] for x in case['published_and_isolations']]==[0,0,0,6]
assert [x['external_edits'] for x in case['published_and_isolations']]==[0,1,2,3]
assert stage['corrected_data_control']['external_edits']==0 and stage['corrected_data_control']['verified_lanes']==6
assert cost['unchanged_reader']==units['AuthorityTerminalStreamEvidence']
assert len(cost['raw_eof_ns'])==9 and len(cost['negative'])==54 and len(cost['reserved_refusals'])==7
assert sum(x['writes'] for x in cost['observed'].values())==70
assert cost['SDK_subset']['live_handles']==0 and cost['SDK_subset']['tail_calls']==250
assert cost['physical_verifier']['calls']==76 and cost['conditional_readback']['calls_through_source_release']==193
assert tail['selected_scenario']['selected_tail_calls']==320 and tail['selected_scenario']['selected_clock_checks']==336
assert tail['cases']['call_short']['tail_calls']==319 and tail['cases']['call_short']['released']
assert tail['cases']['call_short']['seal_state']=='UNKNOWN_NO_RETRY' and tail['cases']['call_short']['local_remaining']==1
assert summary['joint']['remaining_bytes']==0 and summary['source_change']==852
assert summary['conditional_gap']==summary['joint']['capacity_bytes']-summary['reference_line']
assert summary['precreate']['bootstrap.frame.metadata.json']==summary['previous_precreate']['bootstrap.frame.metadata.json']+1
for n in (*widths.values(),*cost['nonduplicated'].values(),cost['SDK_subset']['tail_read_requests'],
         cost['SDK_subset']['tail_write_requests'],cost['physical_verifier']['read_requests'],cost['conditional_readback']['read_requests'],
         tail['selected_scenario']['selected_tail_read'],tail['selected_scenario']['selected_tail_write'],
         summary['precreate']['bootstrap.frame.metadata.json'],summary['previous_precreate']['bootstrap.frame.metadata.json'],
         summary['joint']['capacity_bytes'],summary['conditional_gap'],summary['reference_line']):
    assert format(n,',') in body,n
record=dict(schema='g2-v1322-observer-seal-and-six-lanes/1',anchor=ledger,previous=previous_paper,refs=refs,
     checkers=checks,paper=paper,links=len(links),verifier=ref(Path(__file__),Path(__file__).read_bytes()),
     scope='Deterministic file and claim checks on ordinary artifacts and explicit models only.',
     formal_native_starts=0,formal_native_remaining=1,goal_complete=False,formal_dispatch_allowed=False)
seal('evidence_index.json',record)
