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

folder=ROOT/'G2_V1318_NATIVE_SIX_LANES_INTEGRATION_V1'/'ordinary'
receipt=checked(folder/'actual.json','727f7038c2701f6621d563574bb6665b8b7ca0d4dd01ea2f2877db738d2c071a')
actual=doc(receipt)
setup=doc(actual['intent'])
events=doc(actual['data_events'])

from collections import Counter
assert setup['anchor']==actual['anchor']==ledger and setup['scope']==physical_scope and setup['comparison']==case_ref
assert setup['caller']['sha256']=='d4b001a0633fba7739b4847e433760a730714dfbd3d831d6f320e998753b3036' and setup['worktree']==stage_ref
read(setup['caller'])
assert setup['headers']==incs and setup['widths']==widths and setup['stream_guard']==header
assert setup['verifier']==case['verifier'] and setup['sdk']==units['WindowsHostSDK'] and setup['issuer_build']==native_ref
assert actual['state']=='ORDINARY_FILES_AND_SIX_LANE_SHAPES_OBSERVED_ONLY' and actual['all_closed']
assert actual['model_only_documents'] and actual['access_policy_simulated']
assert not actual['formal_dispatch_allowed'] and actual['formal_native_remaining']==1
assert actual['formal_native_starts']==actual['role_starts']==actual['automatic_retries']==actual['protected_writes']==actual['ordinary_remaining']==0
inventory=[receipt,actual['intent'],actual['data_events'],*actual['data'].values()]
assert len(inventory)==10 and {Path(x['path']) for x in inventory}==set(folder.iterdir())
assert len(events)==159 and set(actual['data'])==set(widths)
physical_ids=set();observations={};all_eof={}
def read_parts(size,maximum):
    return [min(maximum,size-n) for n in range(0,size,maximum)]
for name,width in widths.items():
    item=actual['data'][name];path=Path(item['path'])
    assert path==folder/name
    with path.open('rb',buffering=0) as stream:
        st=os.fstat(stream.fileno())
        identity=f"{st.st_dev:016x}"+st.st_ino.to_bytes(16,'little').hex()
        assert identity==item['identity'] and st.st_nlink==1 and identity not in physical_ids
        physical_ids.add(identity)
        buf=stream.read(width+1)
        assert len(buf)==st.st_size==item['bytes']==width and stream.read(1)==b'' and digest(buf)==item['sha256']
    if name=='observer.issuer.stdout.raw':
        native=json.loads(buf.splitlines()[-1])
        assert native['model_only'] is True
        for lane in proof_api.LANES:
            linked=actual['data']['issuer.entry.'+lane+'.raw']
            assert native[lane+'_file_id']==linked['identity'] and native[lane+'_sha256']==linked['sha256']
            assert native[lane+'_bytes']==linked['bytes'] and native[lane+'_eof'] is True
        trace=actual['data']['issuer.trace.prefix.bin']
        assert native['trace_sha256']==trace['sha256'] and native['trace_file_id']==trace['identity']
        assert native['trace_prefix_rows']*56==trace['bytes']
    else:
        label=next((k+'_'+q for k in proof_api.ROLES for q in proof_api.LANES
                  if name==proof_api.ARCHIVE_PREFIX[k]+q+'.raw'),'trace')
        assert buf==fill(label,width)
    created=[x for x in events if x['leaf']==name and x['op']=='create']
    writes=[x for x in events if x['leaf']==name and x['op']=='write']
    assert len(created)==1 and [x['request'] for x in writes]==[x['returned'] for x in writes]==read_parts(width,8192)
    assert len([x for x in events if x['leaf']==name and x['op']=='flush'])==1
    expected=[]
    if name.startswith('issuer.'):expected.append('producer')
    if name.endswith('.raw'):expected.append('consumer')
    for stage_name in expected:
        key=stage_name+'/'+name
        batch=[x for x in events if x['leaf']==name and x['stage']==stage_name]
        calls=[r for r in batch if r['op']=='read']
        assert [r['request'] for r in calls]==read_parts(width,65536)+[1]
        assert [r['returned'] for r in calls]==read_parts(width,65536)+[0]
        assert len([r for r in batch if r['op']=='open'])==1 and len([r for r in batch if r['op']=='end_identity'])==2
        assert actual['raw_returned'][key]==width and setup['begin']<actual['raw_eof_ns'][key]<actual['end']
        all_eof[key]=actual['raw_eof_ns'][key]
    observations[name]=dict(identifier=identity,bytes=width,writes=len(writes),readers=expected)
assert len(all_eof)==9 and all_eof==actual['raw_eof_ns']
assert sorted(all_eof.values())==list(actual['raw_eof_ns'].values())
assert set(x['leaf'] for x in events)==set(widths)
def cost(stage_name):
    ev=[r for r in events if r['stage']==stage_name]
    counts=Counter(x['op'] for x in ev)
    closes=counts['open']+counts['create']
    calls=len(ev)+3*counts['identity']+counts['end_identity']+closes
    bodies=sum(x['request'] for x in ev if x['op']=='read')
    metadata=1080*counts['identity']+48*counts['end_identity']
    requested=sum(x['request'] for x in ev if x['op']=='write')
    return dict(events=dict(counts),closes=closes,calls=calls,metadata=metadata,body_and_eof=bodies,
                read_requests=bodies+metadata,write_requests=requested)
produced=cost('producer');consumed=cost('consumer')
m1=actual['producer_meter'];m2=actual['sdk_subset']
for local,k in [('calls','tail_calls'),('read_requests','tail_read_requests'),('write_requests','tail_write_requests')]:
    assert produced[local]==m1[k] and produced[local]+consumed[local]==m2[k]
assert m1['live_handles']==m2['live_handles']==m2['process_starts']==0
assert m2['peak_handles']==6 and m2['created_files']==7 and m2['clock_reads']==m2['tail_calls']+1
assert consumed['body_and_eof']==actual['model_readback']['raw_body_read_requests']==339974
assert actual['model_readback']['verified_lanes']==6 and actual['model_readback']['held_verified']==9
assert actual['model_readback']['issue'] is None and actual['model_readback']['repeated_check']=='TERMINAL_EVIDENCE_SPENT'
assert produced['write_requests']==569344 and produced['body_and_eof']==503811

def updated(memory,which,patch):
    checkpoint='closed_complete.json';observer='observer.result.json';manager='management.result.json'
    names=[checkpoint,observer,manager]
    first=names.index(which)
    carried=None
    for name in names[first:]:
        obj=memory.load(name)
        if carried is None:patch(obj)
        elif name==observer:obj['terminal_receipt']=carried
        else:
            assert name==manager
            obj['observer_result']=carried
        carried=memory.replace_doc(name,obj)
    return carried
def issue_case(role,lane,kind):
    api=harness.Memory(Path(r'D:\G2_OFFLINE_DECLARED_TEST'))
    src,body=harness.close_case(bundle,api,raws=payload())
    leaf=proof_api.ARCHIVE_PREFIX[role]+lane+'.raw'
    key=('inner_' if role=='entry' else '')+lane
    def edit(row):
        data=row[key]
        if kind=='path':data['path']=str(api.root/('wrong.'+leaf))
        elif kind=='no_path':del data['path']
        elif kind=='digest':data['sha256']='0'*64
        elif kind=='EOF':data['EOF']=False
        elif kind=='alias':data['identity']=row[('inner_' if role=='entry' else '')+('stderr' if lane=='stdout' else 'stdout')]['identity']
        elif kind=='length':data['bytes']=data['bytes']-1
        else:raise ValueError(kind)
    if kind=='same_bytes_other_id':
        original=digest(api.items[leaf][1])
        api.items[leaf][0]=fake_id(9000)
        assert digest(api.items[leaf][1])==original
    elif kind=='body':api.items[leaf][1][0]^=1
    else:
        document='management.result.json' if role=='observer' else 'closed_complete.json'
        src=updated(api,document,edit)
    result=harness.verify_case(api,src,lane_limits)
    if kind=='alias':reason='TERMINAL_EVIDENCE_ARCHIVE_ALIAS'
    elif kind in ('path','no_path','EOF'):reason='TERMINAL_EVIDENCE_REFERENCE:'+leaf
    elif kind in ('same_bytes_other_id','length'):reason='TERMINAL_EVIDENCE_ORIGINAL:'+leaf
    else:reason='TERMINAL_EVIDENCE_BODY:'+leaf
    assert result['issue']==reason and not result['verified_lanes']
    reads=[x for x in api.calls if x[0]=='read' and x[1]==leaf]
    if kind in ('same_bytes_other_id','length'):
        last=max(i for i,x in enumerate(api.calls) if x[:2]==('open',leaf))
        assert not any(x[:2]==('read',leaf) for x in api.calls[last+1:])
    return dict(subject=leaf,mutation=kind,first=reason,verified_before_refusal=result['held_verified'])
negative=[issue_case(role,lane,kind) for role in proof_api.ROLES for lane in proof_api.LANES for kind in
          ('path','no_path','EOF','alias','digest','length','same_bytes_other_id','body')]
assert len(negative)==48
for kind in ('state','issuer','entry','exit','schema','issuer_terminal'):
    memory=harness.Memory(Path(r'D:\ONLY_AN_OFFLINE_CASE'))
    principal,shape=harness.close_case(bundle,memory)
    def bad_label(row):
        if kind in ('issuer','entry','issuer_terminal'):row[kind]['created']+=1
        elif kind=='exit':row['issuer_exit']=1
        elif kind=='schema':row['schema']='other'
        else:row['state']='ORIGINALS_TERMINAL_STREAMS_COMPLETE'
    changed=updated(memory,'closed_complete.json',bad_label)
    result=harness.verify_case(memory,changed,lane_limits)
    assert result['issue']=='TERMINAL_EVIDENCE_CHECKPOINT_JOIN' and result['raw_body_read_requests']==0
    negative.append(dict(subject='closed_complete.json',mutation=kind,first=result['issue']))
writer=harness.lib(bundle['Observer'])
obj=NS(issuer_birth=None,entry_birth=None,created=False,resumed=False,directory=Path(r'D:\ONLY_AN_OFFLINE_CASE'),api=None)
count=[]
obj.record=lambda *args:count.append(args[-1])
reserved=['state','schema','automatic_retries','issuer','entry','resume_issued','formal_acceptance']
for k in reserved:
    try:writer.LiveIssuerObservation.checkpoint(obj,'CLOSED_COMPLETE',{k:'bad'})
    except ValueError as exc:assert str(exc)=='OBSERVER_CHECKPOINT_RESERVED_FIELD'
    else:raise AssertionError(k)
assert not count
writer.LiveIssuerObservation.checkpoint(obj,'CREATE_INTENT',{'creation_issued':None,'creation_observation':{}})
assert count[0]['creation_issued'] is None and count[0]['state']=='CREATE_INTENT'
empty_case=harness.before_after(bundle,0)
assert empty_case==stage['corrected_data_control'] and empty_case['verified_lanes']==6

# Sum the actual nonlocal storage assignments only once. The reference reader
# adds traffic on existing files, without creating another archive.
sizing_ref=a['native_V1306_V1307_observer_local_retention_and_sdk_deduction']['independent']
sizing=doc(sizing_ref)
assert sizing['binder']==bundle['LateManagerPlan']
assert sizing['manager_source']==prior['PositiveManager']
subtotals=dict(issuer_raw_and_trace=widths['issuer.trace.prefix.bin']+lane_limits['entry_stdout']+lane_limits['entry_stderr'],
                observer_local_raw=lane_limits['issuer_stdout']+lane_limits['issuer_stderr'],
                manager_local_raw=lane_limits['observer_stdout']+lane_limits['observer_stderr'])
assert subtotals['issuer_raw_and_trace']==sizing['other_groups']['issuer_raw_and_trace']
assert all(widths[k]==sizing['scoped_files'][k] for k in widths if k.startswith('observer.'))
assert 'MANAGER_RAW_STREAM_RESERVE = 32768 + 8192' in binder_src
assert subtotals['manager_local_raw']==40960 and sum(subtotals.values())==569344
cap_src=read(case['verifier']).decode()
for string in ('"management.result.json", 512 * 1024','"observer.result.json", 32768','"closed_complete.json", 32768'):
    assert string in cap_src
sdk_body=read(units['WindowsHostSDK']).decode()
for token in ('self.budget.charge("file_final_path", read=1024)','charge("source_end_file_standard", read=ctypes.sizeof(standard))',
    'self.budget.charge("descriptor_owner_control_sid_and_release", read=len(body), calls=5)',
    'self.budget.charge("AccessCheck_maximum", read=len(privileges))',
    'privileges = ctypes.create_string_buffer(1024)'):
    assert token in sdk_body,token
# Replay unchanged verifier with real raw lane widths but padded in-memory metadata.
memory=harness.Memory(Path(r'D:\SYNTHETIC_CAP_ONLY'))
data,seal=harness.close_case(bundle,memory,payload())
doc_caps={'closed_complete.json':32768,'observer.result.json':32768,'management.result.json':524288}
child_ref=None
for name,maximum in doc_caps.items():
    stub=memory.load(name)
    if child_ref:
        stub['terminal_receipt' if name=='observer.result.json' else 'observer_result']=child_ref
    stub['model_padding']=''
    row=memory.replace_doc(name,stub)
    stub['model_padding']='x'*(maximum-row['bytes'])
    child_ref=memory.replace_doc(name,stub)
    assert child_ref['bytes']==maximum
ticks=[]
memory.sdk.moment_ns=lambda:ticks.append(1) or 1
meter=Counter()
class Boundary:
    def __getattr__(self, name):return getattr(memory,name)
outer=Boundary()
def track(obj,name):
    fn=getattr(obj,name)
    def proxy(*args,**kwargs):
        meter[name]+=1
        if name=='read':meter['read_width']+=args[1]
        return fn(*args,**kwargs)
    setattr(obj,name,proxy)
for operation in ('open','identity','descriptor','allowed_mask','read','source_end_identity'):
    track(outer,operation)
checked_case=harness.verify_case(outer,child_ref,lane_limits)
assert checked_case['issue'] is None and checked_case['verified_lanes']==6
assert meter==dict(open=9,identity=11,descriptor=11,allowed_mask=11,read=29,source_end_identity=18,
                  read_width=sum(doc_caps.values())+sum(lane_limits.values())+9)
assert len(ticks)==51
def projection(rows):
    names=('open','identity','descriptor','allowed_mask','read','source_end_identity')
    multiplicity=(1,4,5,1,1,2)
    clock_groups=(1,4,1,1,1,2)
    metadata=(0,1080,4096,1024,0,48)
    def count(weights):return sum(rows[k]*q for k,q in zip(names,weights,strict=True))
    closes=rows['open']
    return dict(operation_groups=dict(rows),body_and_eof=rows['read_width'],metadata=count(metadata),
        read_requests=rows['read_width']+count(metadata),calls_through_check=count(multiplicity),deferred_source_closes=closes,
        calls_through_source_release=count(multiplicity)+closes,budget_clocks_with_closes=count(clock_groups)+closes,
        time_checks=len(ticks),selected_clocks=count(clock_groups)+closes+len(ticks))
envelope=projection(meter)
assert envelope['read_requests']==998865 and envelope['calls_through_source_release']==193
assert envelope['selected_clocks']==200 and consumed['calls']==76
assert envelope['read_requests']-consumed['read_requests']==651835
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

assert len(negative)==54
record=dict(schema='g2-v1319-original-raw-lane-cost/1',anchor=ledger,scope=physical_scope,origin=receipt,stage=stage_ref,
    state='PHYSICAL_ORDINARY_LANES_AND_MODEL_READBACK_CONFIRMED',verifier=ref(Path(__file__),Path(__file__).read_bytes()),
    inventory=inventory,observed=observations,raw_eof_ns=all_eof,elapsed_ns=actual['end']-setup['begin'],
    SDK_subset=m2,physical_producer=produced,physical_verifier=consumed,synthetic_document_bytes=actual['model_documents'],
    unchanged_reader=case['verifier'],negative=negative,reserved_refusals=reserved,repeat_issue=checked_case['repeated_check'],
    empty_stream_control=empty_case,conditional_readback=envelope,retention_reference=sizing_ref,
    nonduplicated=subtotals,incremental_R7_solely_for_recheck=0,
    conditional_extra_vs_consumer_file_subset=envelope['read_requests']-consumed['read_requests'],
    limitations=actual['limits']+['The envelope is a replay on equal interface maxima. Read calls for six physical files are a subset of this conditional cost.',
         'Includes the nine source handle closes only. Excludes previous authorization, directory creation, other pins, process originals, receipts and outside custody.',
         'Use distinct R2 roles for the seven producers and their reopenings. Earlier R7 file group caps already contain these widths. No real roles started.'],
    formal_R2_approved=None,formal_native_starts=0,formal_native_remaining=1,ordinary_remaining=0,
    formal_dispatch_allowed=False,actual_formal_overrun='UNKNOWN',role_starts=0,protected_writes=0)
seal('independent.json',record)
