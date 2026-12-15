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

arith=checked(ROOT/'G2_V1319_NATIVE_SIX_LANES_ACCOUNTING_V1'/'independent.json','1d12b9a640f35defd6a1351e97fc589295f809c1952cbfdf1400b3e4e62b9d93')
cost=doc(arith)
assert cost['anchor']==ledger and cost['origin']==receipt and cost['stage']==stage_ref
for item in cost['inventory']:read(item)
read(cost['verifier'])
test_scope=checked(ROOT/'G2_V1320_NATIVE_AUTHORITY_TAIL_COHABITATION_V1'/'SCOPE.md','9a470c1a3e5cc1b38056f616663918b92798a5d95c75187cc4c1dfaaee87c31b')
old721=checked(ROOT/'G2_V721_NATIVE_AUTHORITY_COHABITATION_BUDGET_ACTUAL_V1.json','38aa6eb3e30ee6d9d06bce6646df6e797b6c2a9566336c4816440c122317caa2')
past=doc(old721)
fixture=doc(past['actual_windows_cohabitation_fixture'])
assert fixture['simultaneous_authority_named_handles_peak']==35 and fixture['ordinary_token_observation_handles_separately_accounted']==2
assert [x['named_handles'] for x in fixture['stage_counts']]==[11,12,16,19,25,34]
stages=past['tail_selected_fixed_phases']
assert sum(x['calls'] for x in stages)==292 and sum(x['read_requests'] for x in stages)==100712
binding=a['native_V1155_current_authority_source_intake']['complete_authority_source_binding']
catalog=doc(binding)['authority_code']
assert units['AuthorityCycle']['sha256']=='ef37acf6d9e48f3d1d8f1bfd99f21661b4eb36010e82edb84fd3c3e48d3f14d3'
assert units['AuthorityTerminalObservation']['sha256']=='45ee66a39cfaf5dca9a43f9f6656308995a91b71ffd1ee1334759d1e8893e0c2'
assert units['AuthoritySession']['sha256']=='8f176a143dbb60b00ff6e07287ea72ddc2d55e0752c0ac2cd09e3e7705d58c75'
pin_module=lib(units['AuthorityModulePins'])
assert len(pin_module.ROLE_ORDER)==9
for key in pin_module.ROLE_ORDER:
    assert read(units[key])==read(catalog['selected'][key])
terminal_module=lib(units['AuthorityTerminalObservation'])
cycle_module=lib(units['AuthorityCycle'])
seal_module=lib(units['AuthorityReceiptSeal'])
registration=lib(units['AuthorityRegistration'])
assert b'self.ordinary = self.held.enter_context(self.api.linked_ordinary_token())' in read(units['AuthoritySession'])
assert b'self.session.ordinary' in read(units['AuthorityCycle'])
assert b'and not self.receipt_parent.closed' in read(units['AuthorityReceiptSeal'])
assert b'self.api.budget.live_handles == 1' in read(units['AuthorityReceiptSeal'])
assert b'self.api.allowed_mask(descriptor["raw"], self.ordinary)' in read(units['AuthorityReceiptSeal'])
assert b'AccessCheck(raw, token.value' in read(units['WindowsHostSDK'])

from collections import Counter
from dataclasses import dataclass,field
from typing import Mapping
class Model:
    def __init__(self,mode):
        self.mode=mode
        self.clock=0
        self.at_limit=False
        self.external_live=False
        self.external_used_after_session=False
        self.after_session=None
        self.sequence=[]
        self.all=[]
        self.data=harness.Memory(Path(r'D:\DATA_ONLY_ACCOUNTING'))
        ref,checkpoint=harness.close_case(bundle,self.data,raws=payload())
        assert checkpoint['state']=='CLOSED_COMPLETE'
        ref=None
        for leaf,n in [('closed_complete.json',32768),('observer.result.json',32768),('management.result.json',524288)]:
            obj=self.data.load(leaf)
            if ref is not None:obj['terminal_receipt' if leaf=='observer.result.json' else 'observer_result']=ref
            obj['sample']=''
            shape=self.data.replace_doc(leaf,obj)
            obj['sample']='0'*(n-shape['bytes'])
            ref=self.data.replace_doc(leaf,obj)
            assert ref['bytes']==n
        self.reference=ref
        ctx=dict(__name__='__main__',threading=threading,dataclass=dataclass,field=field,Mapping=Mapping,
                 json=json,moment_ns=self.moment,_CLOCK_READS=0)
        sdk=subset(units['WindowsHostSDK'],('HostRefusal','need','Budget','bounded_canonical'),ctx)
        sdk.moment_ns=self.moment
        sdk.MAX_RECORD=8192
        if mode in ('cap','read_short','write_short','call_short'):
            unchanged=sdk.bounded_canonical
            def fill_record(value,maximum):
                assert maximum==32768
                model={**value,'width_control_only':''}
                n=maximum-len(unchanged(model,maximum))
                assert n>=0
                model['width_control_only']='x'*n
                data=unchanged(model,maximum)
                assert len(data)==maximum
                return data
            sdk.bounded_canonical=fill_record
        self.sdk=sdk
        # Explicitly local, not a positive manager plan.
        limits=dict(R2=dict(work_calls=1,tail_calls=500,work_read_bytes=1,tail_read_bytes=2**21,owners={}),
                    R3=dict(handles=40),R4=dict(files=2),R6=dict(write_bytes=65536))
        if mode in ('cap','read_short','write_short','call_short'):
            limits['R2'].update(tail_calls=320-int(mode=='call_short'),tail_read_bytes=1030513-int(mode=='read_short'))
            limits['R6']['write_bytes']=65536-int(mode=='write_short')
        self.budget=sdk.Budget(limits,1,100_000_000_000)
        self.environment=ctx
        self.holder=ExitStack()
        self.journal_parent=self.acquire('parent_seal',False)
        self.code_parent=self.acquire('code_parent')
        self.sources={k:self.acquire('module-'+k) for k in pin_module.ROLE_ORDER}
        self.manager=self.acquire('manager')
        self.listeners=[self.acquire('listener-'+str(k)) for k in range(3)]
        self.subject=self.acquire('session_check')
        self.originals={k:self.acquire(k) for k in terminal_module.ROLES}
        self.directory_parent=self.acquire('directory')
        self.certificates=[self.acquire('input-'+str(k)) for k in range(5)]
        assert self.budget.live_handles==25
        if mode=='borrow_session':self.outside=self.subject
        elif mode=='extra_same_meter':self.outside=self.acquire('extra_same_meter',False)
        else:
            self.outside=harness.Handle('external_model')
            self.external_live=True
        self.descriptor_ref=dict(owner='S-1-5-32-544',descriptor_sha256=self.data.descriptor_digest,ordinary_maximum=0)
        self.dirref=dict(**self.data.directory,owner=self.descriptor_ref['owner'])
    def moment(self):
        self.clock+=1
        self.environment["_CLOCK_READS"]=self.clock
        return 100_000_000_000 if self.at_limit else 1
    def charge(self,op,read=0,write=0,calls=1):
        self.budget.charge(op,read=read,write=write,calls=calls)
        self.sequence.append((op,calls,read,write))
    def acquire(self,leaf,enter=True):
        model=self
        class Source(harness.Handle):
            def close(inner,tail=False):
                assert not inner.closed
                model.charge('close')
                if model.mode=='close_parent' and inner.name=='parent_seal':
                    model.budget.retained.append(inner)
                    raise OSError('CONTROL_PARENT_CLOSE')
                inner.closed=True
                model.budget.released()
                if inner.name=='code_parent':model.after_session=model.budget.live_handles
        obj=Source(leaf)
        obj.value=len(self.all)+1
        self.budget.hold()
        self.all.append(obj)
        if enter:self.holder.enter_context(obj)
        return obj
    def descriptor(self,h):
        self.charge('descriptor',4096,calls=5)
        return self.data.descriptor(h)
    def allowed_mask(self,data,ordinary):
        if ordinary.closed:raise RuntimeError('EXPIRED_CHECK_REFERENCE')
        if self.after_session is not None:
            assert ordinary is self.outside and self.external_live
            self.external_used_after_session=True
        self.charge('ordinary_check',1024)
        return self.data.allowed_mask(data,ordinary)
    def identity(self,h,path,*,directory=False,require_unique_link=True):
        assert not h.closed and require_unique_link
        for v in (24,24,8,1024):self.charge('identity',v)
        if directory:
            assert h in (self.code_parent,self.directory_parent,self.journal_parent)
            if h is self.code_parent:
                return dict(identity=harness.fake_id(2),bytes=0,directory=True)
            return dict(identity=self.dirref['identity'],bytes=0,directory=True)
        return self.data.identity(h,path)
    def open(self,path,access,share,create=False,sddl=None):
        assert path.parent==self.data.root and share==1
        if create:
            assert path.name in (seal_module.EVIDENCE_LEAF,seal_module.RELEASE_LEAF)
            self.charge('create_descriptor',calls=2)
            self.budget.creation('files')
            self.data.store(path.name,b'')
        self.charge('open')
        return self.acquire(path.name,False)
    def read(self,h,n):
        self.charge('read',n)
        return self.data.read(h,n)
    def write(self,h,body,tail):
        assert tail and len(body)<=8192
        self.charge('write',write=len(body))
        self.data.write(h,body,tail=tail)
    def flush(self,h):
        self.charge('flush')
        if (self.mode,h.name) in [('first_flush',seal_module.EVIDENCE_LEAF),('last_flush',seal_module.RELEASE_LEAF)]:
            raise OSError('CONTROL_FLUSH')
    def source_end_identity(self,h,info):
        assert not h.closed
        self.charge('final_id',24);self.charge('final_size',24)
        if h.name.startswith('module-'):
            assert units[h.name[7:]]['identity']==info['identity']
        else:self.data.source_end_identity(h,info)
    def wait(self,h,n,tail):
        assert tail and not h.closed
        self.charge('wait')
        if self.mode=='exact_cutoff':self.at_limit=True
        return self.mode!='timeout'
    def terminal_fingerprint(self,proc,birth):
        self.charge('terminal_time',32);self.charge('pid',4)
        return self.data.terminal_fingerprint(proc,birth)
    def exit_code(self,proc):
        self.charge('exit',4)
        return self.data.exit_code(proc)
    def manager_reference(self,due):
        assert due==self.budget.tail_until_ns
        return self.reference
    def run(self):
        # The modeled session is entered at the accounting boundary after the decision.
        # No session start, decision callback, native operation or file output.
        api=self
        class CompletedSession:
            def __init__(slf,**kw):
                assert kw['held'] is api.holder
                slf.originals=api.originals
                for k in slf.originals:setattr(slf,k+'_birth',api.data.birth[k])
                slf.namespace_pins=[(api.directory_parent,api.dirref)]
                slf.ordinary=api.subject
            def prepare(slf):return {}
            def serve_once(slf):return dict(state='DECISION_REFERENCE_DELIVERED_ORIGINALS_RETAINED',authority_birth={'model_only':True})
        pins=pin_module.AuthorityModulePins.__new__(pin_module.AuthorityModulePins)
        pins.sdk=self.sdk;pins.api=self;pins.held=self.holder;pins.ordinary=self.outside
        pins.parent=self.code_parent;pins.directory=self.data.root
        pins.parent_ref={**self.dirref,'identity':harness.fake_id(2)}
        pins.originals={k:(h,units[k]) for k,h in self.sources.items()}
        modules=dict.fromkeys(pin_module.ROLE_ORDER)
        modules.update(AuthoritySession=NS(QualifiedAuthoritySession=CompletedSession),
            AuthorityRegistration=registration,AuthorityTerminalObservation=terminal_module,
            AuthorityTerminalStreamEvidence=proof_api,AuthorityListenerDescriptor=NS(listener_descriptor_reader=None))
        pins.load_once=lambda:modules
        def unavailable(*args):raise AssertionError('No decision callback in this model')
        cycle=cycle_module.NativeAuthorityCycle(pins,dict.fromkeys(cycle_module.SESSION_FIELDS),
            ready=lambda v:True,independent_decision=unavailable,manager_reference=self.manager_reference,
            lane_limits=lane_limits,tail_deadline_ns=self.budget.tail_until_ns)
        # Charge the constructor check separately from the modeled tail.
        begin=self.clock
        value=cycle.run_once()
        cycle_state=value['state']
        meter_before=len(self.sequence)
        records=None
        if cycle_state=='TERMINAL_EVIDENCE_BOUND_ORIGINALS_HELD':
            assert len(value['verified_streams'])==3
            instance=seal_module.AuthorityReceiptSeal(self.sdk,self,self.holder,self.journal_parent,self.dirref,
                 self.descriptor_ref,self.outside,'UNUSED',self.budget.tail_until_ns)
            records=instance.finish_once(value)
            try:instance.finish_once(value)
            except ValueError as exc:assert str(exc)=='AUTHORITY_RECEIPT_ALREADY_SPENT'
            else:raise AssertionError('REPEATED')
        budget=self.budget
        return dict(case=self.mode,cycle=cycle_state,cycle_stage=value.get('stage'),
            first_terminal_issue=value.get('terminals',{}).get('issue') if isinstance(value.get('terminals'),dict) else None,
            seal_state=records['state'] if records else None,seal_stage=records.get('stage') if records else None,
            evidenced=bool(records and records.get('evidence')),released=bool(records and records.get('release')),
            calls_until_sealing=sum(x[1] for x in self.sequence[:meter_before]),
            charges_until_sealing=meter_before,read_until_sealing=sum(x[2] for x in self.sequence[:meter_before]),
            local_peak=budget.peak_handles,local_remaining=budget.live_handles,after_session=self.after_session,
            external_proxy_live=self.external_live,external_consumed_after_close=self.external_used_after_session,
            terminal_handles_originally_held=len(self.originals),clock_checks=self.clock-begin,tail_calls=budget.tail_calls,
            tail_read=budget.tail_read_requests,tail_write=budget.tail_write_requests,
            kept=len(budget.retained),created_files=budget.created_files,write_chunks=sum(x[0]=='write' for x in self.sequence),
            model_charge_groups=Counter(x[0] for x in self.sequence))
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

cases={k:Model(k).run() for k in ('separate','borrow_session','extra_same_meter','timeout','exact_cutoff','first_flush','last_flush','close_parent',
                                 'cap','read_short','write_short','call_short')}
for key,x in cases.items():
    if key in ('timeout','exact_cutoff'):
        assert x['cycle_stage']=='independent_terminals' and x['first_terminal_issue']==('WAIT_TIMEOUT' if key=='timeout' else 'TAIL_DEADLINE')
        assert x['created_files']==0 and x['local_remaining']==25
        continue
    assert x['calls_until_sealing']==12+cost['conditional_readback']['calls_through_check']+28==224
    assert x['read_until_sealing']==120+cost['conditional_readback']['read_requests']+6632==1005617
    if key in ('separate','cap'):
        assert x['seal_state']=='RECEIPTS_WRITTEN_AND_LOCAL_HANDLES_RELEASED'
        assert x['external_proxy_live'] and x['external_consumed_after_close']
        assert x['local_peak']==35 and x['after_session']==1 and x['local_remaining']==0 and x['kept']==0
        assert x['tail_calls']==292+20+x['write_chunks'] and x['tail_read']==100712+sum(lane_limits.values())+589824+9
        assert x['clock_checks']==320+2*x['write_chunks']
        assert x['evidenced'] and x['released']
    else:
        assert x['seal_state']=='UNKNOWN_NO_RETRY'
        assert x['seal_stage']==dict(borrow_session='release_receipt',extra_same_meter='session_release',first_flush='evidence',
            last_flush='release_receipt',close_parent='receipt_parent_release',call_short='receipt_parent_release',read_short='release_receipt',
            write_short='release_receipt')[key]
        assert x['released']==(key in ('close_parent','call_short')) and x['evidenced']==(key!='first_flush')
        assert x['local_remaining']>0
assert cases['cap']['tail_calls']==320 and cases['cap']['clock_checks']==336 and cases['cap']['tail_write']==65536
assert cases['borrow_session']['after_session']==1 and cases['extra_same_meter']['after_session']==2
assert cases['separate']['tail_write']==3062
record=dict(schema='g2-v1320-terminal-ledger-overlap/1',anchor=ledger,scope=test_scope,
            verifier=ref(Path(__file__),Path(__file__).read_bytes()),prior=old721,fixture=past['actual_windows_cohabitation_fixture'],
            current_sources=binding,source_refs={k:units[k] for k in ('AuthorityCycle','AuthorityRegistration','AuthorityTerminalObservation',
            'AuthorityTerminalStreamEvidence','AuthorityModulePins','AuthoritySession','AuthorityReceiptSeal','WindowsHostSDK')},
            reader=arith,stage=stage_ref,state='CONDITIONAL_TAIL_AND_FINAL_RELEASE_BOUNDARIES_RECONCILED',
            cases=cases,selected_scenario=dict(independent_source_closes=9,other_session_closes=24,authority_local_peak=35,
                plus_one_external_proxy=36,base_fixed_calls=292,data_chunk_calls=20,seal_chunk_calls=8,
                selected_tail_calls=320,selected_clock_checks=336,selected_tail_read=1030513,selected_tail_write=65536,
                selected_final_records=2,formal_cap=None),
            caveats=['Memory only. Pre-terminal authority work and decision were not run. The replay begins with a fixture state, never writes a positive authorization or role receipt.',
            'An outside access-check dependency is modeled separately through both publications. The V721 fixture itself used two separately metered query handles. This does not certify either origin or the outside release.',
            'The SDK budget receives equivalent grouped charges. End-to-end time, real late calls, upstream ownership, outer transport, failure cleanup and formal authority binding remain unproved.',
            'The V1319 193-call figure already includes the nine source closes. Count them exactly once within 33 session closes. 320 covers the named terms only.',
            'At 319, both synthetic receipt writes returned and final directory release failed. Two files alone do not prove the terminal closure.'],
            formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,formal_approved_resources=a['formal_approved_resources'],
            protected_writes=0,role_starts=0,actual_formal_overrun='UNKNOWN')
seal('tail_model.json',record)
