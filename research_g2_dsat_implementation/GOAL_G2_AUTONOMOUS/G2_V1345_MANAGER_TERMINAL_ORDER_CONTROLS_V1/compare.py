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
ledger=checked(ROOT/"G2_V1341_PARTIAL_LEDGER_V1.json","cb401ec5f18e4f5cb0b2e05f1adc38254cc4d59ba57a9a069c7fe2ae05891a2a")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1341'
assert prior['acceptance']['sha256']=='6dcaf700379374127a814a06d3dcb764ac574e29824ca300e5e9fd7518601c92'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
import ast
import threading
from copy import deepcopy
from types import SimpleNamespace as NS
def node(src,key):
    return next(t for t in ast.parse(src).body if getattr(t,'name',None)==key)
def subset(src,names,environment):
    defs=[node(src,k) for k in names]
    exec(compile(ast.Module(defs,type_ignores=[]),'<local arithmetic and serializers>','exec',dont_inherit=True),environment)
    return NS(**{k:environment[k] for k in names})
def directions(file):
    return read(file).decode('utf8')
def literal(src,name):
    return ast.literal_eval(next(t.value for t in ast.parse(src).body if isinstance(t,ast.Assign) and getattr(t.targets[0],'id',None)==name))
def plain(info):
    env={'__name__':'_read_only_admission','__file__':info['path']}
    exec(compile(read(info),info['path'],'exec',dont_inherit=True),env)
    return NS(**{k:v for k,v in env.items() if not k.startswith('__')})
def write_once(p,data):
    if p.exists():assert p.read_bytes()==data
    else:create(p,data)
    return ref(p,data)
scope=checked(ROOT/'G2_V1342_NATIVE_FIXED_R7_FLOOR_V1'/'SCOPE.md','410a92022d9807ac5f94e00b8cc205deaa60bd7fa3aeba5a8526aa17f2e909ee')
current=a['V1332_V1334_current_routes_and_R47_inputs']
route=doc(current['native_route']);plan_ref=current['native_draft'];plan=doc(plan_ref)
assert current['native_route']['sha256']=='f4f922f30f3b031300323c2eadff06889da015f1499b1d8b5ef1f7f991d0b7ef'
assert route['unapproved_base']==plan_ref and not plan['dispatch_enabled']
assert plan['formal_approved_resources']==a['formal_approved_resources']
assert route['new_publication']==a['V1330_V1331_actual_combined_publications']['independent']
published=doc(route['new_publication'])
assert published['publications']['V1324']['reader_state']=='PASS_INDEPENDENT_READBACK_NATIVE_V1317_CHECKPOINT_FOUR_SOURCES_ONLY'
units=route['selected_components']
for key in ('Observer','PositiveDriver','PositiveManager','LateManagerPlan'):
    assert units[key]==published['objects'][key] and units[key]['readback_state']=='PASS'
    read(units[key])
binder_ref=units['LateManagerPlan'];manager_ref=units['PositiveManager']
assert manager_ref['sha256']=='98acc2c607057edf5e7310fc55124ed4dc033dbe96561b3fd7186a113c5c250f'
assert binder_ref['sha256']=='0a6be689347c119330fc152c07ebacf561835c5c2ecc09c53385bd98fd62d7cc'
binder=plain(binder_ref);manager=directions(manager_ref);observer=directions(units['Observer'])
driver=directions(units['PositiveDriver']);sdk=directions(units['WindowsHostSDK'])
guard_src=directions(binder_ref)
stage_ref=a['native_V1283_to_V1285_simultaneous_P14_source_views']['inputs']
stage=doc(stage_ref)
cc_ref=stage['CC01']
cc=doc(cc_ref)
p_ref=stage['P14']
assert p_ref==next(z for z in plan['protected_role_objects'] if z['role']=='P')
p=read(p_ref)
canonical=subset(p,['canonical'],dict(json=json)).canonical
assert cc_ref['sha256']=='073acf19fef7ea98ae655cb0ff191597bdeddb13fce8c3bafda92b22eefe9824'
assert cc['user_decision_received'] and cc['CC01_USER_DECISION']=='APPROVE' and cc['CC01_PRINCIPLE_OR_CONTRACT_APPROVED']
ev,=cc['approval_events']
assert ev['event_id']=='R61-CC01-APPROVE-001' and ev['decision']=='APPROVE'
assert digest(canonical(ev))==cc['user_decision_evidence']['event_sha256']=='0b426a74ccdff8a88c163d082afbac9100eb4861d44821f98a55feb5ace45ecd'
request=doc(ev['R60_request'])
claim,=[x for x in request['approval_items'] if x['id']=='CC01']
assert digest(canonical(claim['profile_core']))==ev['profile_sha256']==claim['profile_core_SHA256']
assert ev['profile_sha256']=='8a9b24926932669336e5a12f6c2e6886784842904646aaf4f7a72bc4ef5f4895'
assert json.loads(cc['review_object']['CC01_verbatim'])==claim
global_cap=claim['profile_core']['global_evidence_bytes_unchanged']
reservation=claim['profile_core']['A_package_envelope_proposal']
marginal=global_cap-reservation
assert (global_cap,reservation,marginal)==(2097152,655360,1441792)
assert marginal==claim['profile']['other_Producer_reserve_proposal']
assert literal(p,'MAX_EVIDENCE_BYTES')==global_cap
assert b'profile["A_package_envelope_proposal"] + other_artifact_caps' in p
old_ref=a['native_V1320_V1321_authority_tail_and_rebound_widths']['pricing']
old=doc(old_ref)
assert old['reference_line']==marginal and old['joint']['capacity_bytes']==3369067
assert old['conditional_gap']==1927275
def refuse(fn,expected):
    try:fn()
    except ValueError as exc:assert str(exc)==expected,(str(exc),expected)
    else:raise AssertionError(expected)
    return expected
def refusal_unapproved(module,rec):
    return refuse(lambda:module.bind_manager_plan(None,None,None,read(rec),rec['sha256'],None,None,None,None),'LATE_PLAN_EXISTING_DISPATCH_SCOPE')

import itertools
from collections import Counter
hard_ref=checked(ROOT/'G2_V1342_NATIVE_FIXED_R7_FLOOR_V1'/'minimum.json','23f80621a49f0fbfef25059570daff4791408bac3029f8e934e08b1d9d8936bf')
hard=doc(hard_ref)
assert hard['anchor']==ledger and hard['installed']['Manager']==manager_ref and hard['installed']['Binder']==binder_ref
read(hard['verifier'])
assert hard['relaxed_required']==1679361 and hard['relaxed_gap']==237569
separation=checked(ROOT/'G2_V1343_MANAGER_TERMINAL_RECORD_BOUNDS_V1'/'SCOPE.md','4cf6eb86d071c2c69f56817d2828ba0597f46368c57d7d5e7e01e34480a2ea4c')
legacy_ref=a['native_V1169_V1170_conditional_finalization_cost']['result_readback']
assert legacy_ref['sha256']=='2b47cd0f612e653ecd93445509ece515860627040feef3fd4a8a5d700daf36e7'
previous_shape=doc(legacy_ref)
C=binder.MANAGER_TERMINAL_RECORD_CAP
U='management.unknown.json'
F='management.result.json'
reasons=('MANAGEMENT_FINAL_RECORD_UNCONFIRMED','MANAGEMENT_FINAL_GUARD_CLOSE_UNCONFIRMED')
def check_routes(src):
    caller=node(src,'run_positive_manager')
    inside=next(n for n in caller.body if isinstance(n,ast.FunctionDef) and n.name=='retain_with_streams')
    final_try=next(q for q in caller.body if isinstance(q,ast.Try) and any(isinstance(t,ast.Constant) and t.value==F for t in ast.walk(q)))
    start_at=caller.body.index(final_try)-1
    label=caller.body[start_at]
    assert isinstance(label,ast.Assign) and ast.literal_eval(label.value)==reasons[0]
    assert ast.literal_eval(final_try.body[1].value)==reasons[1]
    assert final_try.handlers[0].name=='error' and isinstance(final_try.handlers[0].body[-1],ast.Return)
    uses={}
    for t in ast.walk(ast.parse(src)):
        if isinstance(t,ast.Call) and ast.unparse(t.func) in ('retain_with_streams','retained_report','record'):
            uses.setdefault(ast.unparse(t.func),[]).append(t.lineno)
    assert len(uses['retained_report'])==2
    assert min(uses['retained_report'])==inside.body[-1].lineno and isinstance(inside.body[-1],ast.Return)
    assert max(uses['retained_report'])==final_try.handlers[0].body[-1].lineno
    early=[t for t in ast.walk(caller) if isinstance(t,ast.Return) and isinstance(t.value,ast.Call)
         and ast.unparse(t.value.func)=='retain_with_streams']
    assert len(early)==len(uses['retain_with_streams'])==8 and all(x.lineno<label.lineno for x in early)
    assert max(uses['record'])==final_try.body[0].body[0].lineno
    for key in (F,U):
        assert sum(isinstance(t,ast.Constant) and t.value==key for t in ast.walk(caller))==(1 if key==F else 0)
    assert sum(isinstance(t,ast.Constant) and t.value==U for t in ast.walk(node(src,'retained_report')))==1
    assert not any(t.lineno>final_try.end_lineno for t in ast.walk(caller) if isinstance(t,ast.Call) and ast.unparse(t.func) in ('record','persist_manager_file'))
    return caller.body[start_at:start_at+2],dict(first_calls=sorted(uses['retain_with_streams']),retain_calls=sorted(uses['retained_report']),
        record_calls=sorted(uses['record']),result_call=max(uses['record']),last_handler=final_try.handlers[0].body[-1].lineno)
body_nodes,source_map=check_routes(manager)
# The unreachable real retained wait is replaced by a sentinel. No process, file or permission operation.
class Captured(BaseException):pass
class WaitOnly:
    def wait(self):raise Captured()
def compact(value):
    return (json.dumps(value,ensure_ascii=True,indent=2)+'\n').encode('ascii')
def serializer(src,branch,formal,error):
    writes=[];notices=[]
    wrapper=ast.parse('def finish(result,directory_created,control_guard):\n    pass').body[0]
    wrapper.body=check_routes(src)[0] if src!=manager else body_nodes
    def save_file(path,raw,report_identity=False):
        assert raw==compact(json.loads(raw))
        writes.append((path.name,raw))
        if path.name==F and branch=='record':raise error
        return {'identity':'a'*48}
    def close(tail):
        assert tail and branch=='guard'
        raise error
    env=dict(threading=NS(Event=WaitOnly),json=json,sha256=sha256,Path=Path,DIRECTORY=Path('MODEL'),
             api=NS(budget=NS(snapshot=lambda:{},live_handles=0,retained=[])),
             print=lambda text,flush:notices.append(text),persist_manager_file=save_file)
    subset(src,('require','record','retained_report'),env)
    exec(compile(ast.fix_missing_locations(ast.Module([wrapper],type_ignores=[])),'<active-final-handler>','exec'),env)
    try:env['finish'](dict(formal_native_starts=formal),True,NS(close=close))
    except Captured:pass
    else:raise AssertionError('missing controlled retention')
    assert [x for x,_ in writes]==[F,U] and len(notices)==1
    saved=json.loads(writes[1][1]);assert saved['reason']==reasons[int(branch=='guard')]
    assert json.loads(notices[0])['archive']['record_returned'] is True
    return saved,writes[1][1]

proof_ref=checked(ROOT/'G2_V1343_MANAGER_TERMINAL_RECORD_BOUNDS_V1'/'finalization.json','75e920af2a24975c1014347d3f301070fd836bf49c7a6b8fb2ef94024e01a7d7')
protocol=doc(proof_ref)
read(protocol['program'])
assert protocol['anchor']==ledger and protocol['scope']==separation and protocol['producer']==manager_ref
assert protocol['post_result_bound']==269 and protocol['one_file_cap']==C and protocol['prior']==hard_ref
assert len(protocol['model'])==84 and protocol['calls']==source_map
K=protocol['post_result_bound']

controls_scope=checked(ROOT/'G2_V1345_MANAGER_TERMINAL_ORDER_CONTROLS_V1'/'SCOPE.md','948cdfb8cb091eae3d859c875a5b8d5cfb0f84a6741aea4070ef0d67536e28a6')
pair_ref=checked(ROOT/'G2_V1344_MANAGER_ORDERED_TERMINAL_WORKTREE_V1'/'candidate.json','b7c91c8c3dcd6133c59cf99828fe9ca3b2f33ec68ee773d43484e7e03641c83f')
pair=doc(pair_ref)
assert pair['anchor']==ledger and pair['method_proof']==proof_ref and not pair['protected_published']
assert pair['original_draft_refusal']=='LATE_PLAN_EXISTING_DISPATCH_SCOPE'
read(pair['builder']);read(pair['diff'])
m_ref=pair['components']['PositiveManager']['local'];b_ref=pair['components']['LateManagerPlan']['local']
candidate=directions(m_ref);bound=plain(b_ref)
assert m_ref['sha256']==pair['mandatory_manager_sha']==bound.ORDERED_MANAGER_SHA256
assert bound.POST_RESULT_UNKNOWN_CAP==K and bound.ORDERED_TERMINAL_CAP==C
assert all(t['future_identity'] is None for t in pair['components'].values())
assert refusal_unapproved(bound,plan_ref)=='LATE_PLAN_EXISTING_DISPATCH_SCOPE'
current_suffix,site_map=check_routes(candidate)
assert site_map==pair['unchanged_main_finish'] and [ast.dump(x) for x in current_suffix]==[ast.dump(x) for x in body_nodes]
for f in ('retained_report','record','persist_manager_file','archive_manager_failure_lanes','ManagerRetention'):
    assert ast.dump(node(manager,f))==ast.dump(node(candidate,f))
parts=old['precreate'].copy()
parts.update({'management.observer.stdout.raw':32768,'management.observer.stderr.raw':8192})
assert len(parts)==6 and sum(parts.values())==54831
leading=sum(parts.values());total=leading+C+K
config=dict(r7_manager_terminal_accounting=bound.ORDERED_TERMINAL_PROFILE,
            r7_ordered_manager_sha256=m_ref['sha256'],r7_manager_unknown_reserve_bytes=C)
assert total==579388 and total==old['manager_file_envelope']-protocol['difference']
class WaitModel:
    Lock=threading.Lock
    Event=WaitOnly
class PublicFile:
    def __init__(self,adjacent=None,block=0):
        self.directory=adjacent
        self.block=block
        self.files={};self.trace=[];self.handles=[];self.checks=[]
        self.budget=NS(retained=[],live_handles=0,snapshot=lambda:dict(public_width_test=True))
    def open(self,path,access,*,create,sddl,share):
        import io
        assert path.parent==(self.directory or Path('DISCONNECTED')) and create and share==1
        assert path.name in (*parts,F,U) and path.name not in self.files and sddl=='PUBLIC_ADAPTER_ONLY'
        stream=path.open('xb',buffering=0) if self.directory else io.BytesIO()
        self.handles.append(stream)
        self.files[path.name]=dict(body=bytearray(),expected=0,writes=0,flushed=False)
        self.current=path.name
        return stream
    def identity(self,stream,path):
        assert stream is self.handles[-1] and stream.tell()==0
        if self.directory:
            f=os.fstat(stream.fileno())
            assert f.st_nlink==1 and f.st_size==0
            identity=f'{f.st_dev:016x}'+f.st_ino.to_bytes(16,'little').hex()
        else:identity=f'{len(self.files):048x}'
        self.files[path.name]['identity']=identity
        return dict(bytes=0,identity=identity)
    def write(self,stream,raw):
        item=self.files[self.current]
        assert not stream.closed and 0<len(raw)<=8192
        item['expected']+=len(raw)
        item['writes']+=1
        partial=self.current==F and item['writes']==self.block
        sent=raw[:3] if partial else raw
        count=stream.write(sent)
        assert count==len(sent)
        item['body'].extend(sent)
        self.trace.append([self.current,len(raw),count])
        if partial:
            error=OSError('ordinary short write model')
            error.winerror=2**32-1
            raise error
    def flush(self,stream):
        stream.flush()
        if self.directory:os.fsync(stream.fileno())
        self.files[self.current]['flushed']=True
def full_record(size):
    val=dict(ordinary_width_fixture='')
    val['ordinary_width_fixture']='x'*(size-len(compact(val)))
    assert len(compact(val))==size
    return val
def unknown_payload():
    inner=dict(formal_native_starts=None,ordinary_width_fixture='')
    value=dict(state='UNKNOWN_RETAINED_NO_RETRY',reason='MANAGEMENT_FIRST_FAILURE',extra=inner,
               formal_native_starts=None,automatic_retries=0)
    inner['ordinary_width_fixture']='y'*(C-len(compact(value)))
    assert len(compact(value))==C
    return inner
controlled_names=('require','ManagerRetention','ordered_terminal_mode','OrderedManagerRetention',
        'manager_retention_for_plan','persist_manager_file','record','retained_report')
code_tree=ast.parse(candidate)
definitions=[t for t in code_tree.body if getattr(t,'name',None) in controlled_names or
   isinstance(t,ast.Assign) and getattr(t.targets[0],'id',None) in ('ORDERED_TERMINAL_PROFILE','ORDERED_TERMINAL_CAP','POST_RESULT_UNKNOWN_CAP')]
assert len(definitions)==len(controlled_names)+3
finish=ast.parse('def finish(result,directory_created,control_guard):\n    pass').body[0]
finish.body=current_suffix
compiled=compile(ast.fix_missing_locations(ast.Module([*definitions,finish],type_ignores=[])),m_ref['path'],'exec',dont_inherit=True)
def loaded(api,choice=config,amount=total):
    notices=[]
    env=dict(api=api,json=json,sha256=sha256,threading=WaitModel,PRIVATE='PUBLIC_ADAPTER_ONLY',
             DIRECTORY=api.directory or Path('DISCONNECTED'),print=lambda text,flush:notices.append(json.loads(text)))
    exec(compiled,env)
    env['manager_retention']=env['manager_retention_for_plan'](choice,amount)
    return NS(**{k:env[k] for k in (*controlled_names,'finish','manager_retention','DIRECTORY')},notices=notices)
def sequence(category,directory=None,block=0):
    if directory:directory.mkdir()
    io=PublicFile(directory,block)
    lib=loaded(io);cap=lib.manager_retention
    assert type(cap) is lib.OrderedManagerRetention
    def failed_close(tail):
        assert tail and category=='post_guard'
        e=OSError('close model')
        e.winerror=2**32-1
        raise e
    for leaf,n in parts.items():
        lib.persist_manager_file(lib.DIRECTORY/leaf,b'Z'*n,report_identity=True)
    try:
        if category=='early':lib.retained_report('MANAGEMENT_FIRST_FAILURE',unknown_payload())
        else:lib.finish(full_record(C),True,NS(close=failed_close))
    except Captured:pass
    else:raise AssertionError('retention sentinel expected')
    assert len(lib.notices)==1 and lib.notices[0]['archive']['record_returned']
    assert all(x.closed for x in io.handles)
    width=({'early':C,'post_guard':K,'short':protocol['maxima']['record']})[category]
    assert lib.notices[0]['archive']['bytes']==width
    assert cap.unknown==width and cap.normal==leading+(C if category!='early' else 0)
    assert set(io.files)==cap.claimed
    saved=bytes(io.files[U]['body'])
    assert lib.notices[0]['archive']['sha256']==digest(saved)
    if category!='early':
        expected,=[rec for rec in protocol['model'] if rec['number']==2**32-1 and rec['starts'] is None
             and rec['branch']==('guard' if category=='post_guard' else 'record')]
        assert digest(saved)==expected['sha256']
    assert io.files[U]['flushed']
    if block:
        assert io.files[F]['expected']==8192*block and len(io.files[F]['body'])==(block-1)*8192+3
        assert not io.files[F]['flushed']
    spent=cap.normal+cap.unknown
    requested=sum(i['expected'] for i in io.files.values())
    retained=sum(len(i['body']) for i in io.files.values())
    assert retained<=requested<=spent<=total
    result=dict(category=category,block=block,charged=spent,requested=requested,retained=retained,
                recorded_unknown=width,unspent=total-spent,streams_closed=len(io.handles))
    if directory:
        rows={}
        for leaf,t in io.files.items():
            path=directory/leaf
            data=path.read_bytes()
            assert data==bytes(t['body'])
            rows[leaf]=dict(**ref(path,data),identity=t['identity'],requests=t['expected'],flush_returned=t['flushed'])
        result.update(files=rows,snapshot=cap.snapshot(),chunks=io.trace)
    return result

endpoint=r'\\.\pipe\g2-native-commit-v684-'+'b'*32
shape=dict(run_directory=str(ROOT/'G2_NATIVE_FORMAL_ATTEMPT_999999'),driver=plan['driver'],issuer_formal_contract=deepcopy(plan['issuer_formal_contract']))
shape['issuer_formal_contract']['ordinary_width_only']=''
contract='issuer_control_contract.json'
base_width=bound.manager_precreate_receipt_widths(shape,endpoint)[contract]
shape['issuer_formal_contract']['ordinary_width_only']='x'*(8192-base_width)
assert bound.manager_precreate_receipt_widths(shape,endpoint)==old['precreate']
assert not shape['issuer_formal_contract']['formal_resources_approved']
def local_budget(selected,amount,write,choice):
    limits={'R2':{'owners':{'manager':{'write_bytes':write}}},'R7':{'retained_bytes':amount}}
    data={**shape,**choice,'manager_limits':limits}
    selected.require_manager_receipt_reservation(data)
    selected.require_manager_precreate_receipt_reservation(data,endpoint)
    return limits
def joined(selected,local,capacity,groups,obs):
    return selected.require_native_joint_bh(dict(nonlocal_retained_bytes=groups,joint_retained_bytes=capacity),local,dict(R7=dict(retained_bytes=obs)))
legacy=dict(r7_manager_unknown_reserve_bytes=C)
full=old['manager_file_envelope']
original=local_budget(binder,full,full+1,legacy)
assert local_budget(bound,full,full+1,legacy)==original
assert joined(bound,original,old['joint']['capacity_bytes'],old['nonlocal_groups'],old['observer_file_envelope'])==old['joint']
early=loaded(PublicFile(),legacy,full)
assert type(early.manager_retention) is early.ManagerRetention
v=local_budget(bound,total,total+1,config)
projected_total=old['joint']['capacity_bytes']-(full-total)
selection=joined(bound,v,projected_total,old['nonlocal_groups'],old['observer_file_envelope'])
assert selection['remaining_bytes']==0 and projected_total==2845048
checks={}
def reject(key,func,code):
    checks[key]=refuse(func,code)
for key,mod in (('legacy',binder),('retained_default',bound)):
    reject(key,lambda:local_budget(mod,total,total+1,legacy),'LATE_PLAN_MANAGER_ORDINARY_RECEIPT_RESERVE')
reject('missing_source',lambda:local_budget(bound,total,total+1,{k:x for k,x in config.items() if k!='r7_ordered_manager_sha256'}),'TERMINAL_MANAGER_SOURCE_BINDING')
reject('stale_source',lambda:local_budget(bound,total,total+1,dict(config,r7_ordered_manager_sha256=manager_ref['sha256'])),'TERMINAL_MANAGER_SOURCE_BINDING')
reject('prefix_minus_one',lambda:local_budget(bound,total-1,total+1,config),'LATE_PLAN_MANAGER_PRECREATE_RECEIPT_RESERVE')
reject('missing_ack',lambda:local_budget(bound,total,total,config),'LATE_PLAN_MANAGER_RECEIPT_WRITE_RESERVE')
reject('joint_minus_one',lambda:joined(bound,v,projected_total-1,old['nonlocal_groups'],old['observer_file_envelope']),'NATIVE_BH_JOINT_CAPACITY')
reject('joint_CC01',lambda:joined(bound,v,marginal,old['nonlocal_groups'],old['observer_file_envelope']),'NATIVE_BH_JOINT_CAPACITY')
for i,bad in enumerate((False,None,{},'old')):
    invalid={**config,'r7_manager_terminal_accounting':bad}
    reject('manager_invalid_'+str(i),lambda:loaded(PublicFile(),invalid),'TERMINAL_ACCOUNTING_PROFILE_REQUIRED')
    reject('binder_invalid_'+str(i),lambda:local_budget(bound,total,total+1,invalid),'TERMINAL_ACCOUNTING_PROFILE_REQUIRED')
def history(items,amount=total):
    book=loaded(PublicFile(),amount=amount).manager_retention
    for name,n in items:book.charge(Path(name),n)
    return book.snapshot()
for i,bad in enumerate((-1,True,None,1.5)):
    reject('invalid_width_'+str(i),lambda:history([(U,bad)]),'ORDERED_TERMINAL_WIDTH')
for title,seq,issue in [
 ('unknown_over',[(U,C+1)],'MANAGEMENT_R7_UNKNOWN_WIDTH'),('after_result_over',[(F,C),(U,K+1)],'MANAGEMENT_R7_UNKNOWN_WIDTH'),
 ('result_over',[(F,C+1)],'ORDERED_RESULT_WIDTH'),('unknown_then_result',[(U,1),(F,1)],'ORDERED_AFTER_UNKNOWN'),
 ('ordinary_after_result',[(F,1),('another',1)],'ORDERED_AFTER_RESULT'),
 ('ordinary_after_unknown',[(U,1),('another',1)],'ORDERED_AFTER_UNKNOWN'),
 ('same_leaf_twice',[(U,1),(U.upper(),1)],'MANAGEMENT_R7_PATH_ONCE'),('prefix_over',[('ctrl',leading+1)],'MANAGEMENT_R7_RETENTION_LIMIT'),
 ('duplicate_result',[(F,1),(F.upper(),1)],'MANAGEMENT_R7_PATH_ONCE')]:
    reject(title,lambda:history(seq),issue)
matrix=[]
for block in range(1,65):
    result=sequence('short',block=block)
    assert result['requested']==leading+block*8192+264 and result['charged']==leading+C+264
    assert result['retained']==result['requested']-8189
    matrix.append(result)
assert all(x['charged']==total-5 for x in matrix)
assert projected_total-marginal==1403256

live=HERE/'actual'
def main():
    import sys,time
    assert sys.argv[1:]==['--one-public-width-set'] and not live.exists()
    assert C+K+leading==total and total*3<2097152
    live.mkdir()
    purpose=write_once(live/'intent.json',encode(dict(anchor=ledger,scope=controls_scope,worktree=pair_ref,
        caller=ref(Path(__file__),Path(__file__).read_bytes()),begin=time.perf_counter_ns(),maximum_files=24,
        maximum_bytes=2097152,automatic_retries=0,formal_native_starts=0)))
    detail=dict(schema='g2-v1345-manager-width-branch-controls/1',anchor=ledger,intent=purpose,profile=pair_ref,
        state='UNKNOWN_NO_RETRY',ordinary_remaining=0,automatic_retries=0,role_starts=0,protected_writes=0,
        formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,
        cases={},in_memory_failures=matrix,refusals=checks,prior=old_ref,joint_if_others_held=selection,
        formal_approved_resources=a['formal_approved_resources'],actual_formal_overrun='UNKNOWN')
    try:
        for label,block in [('early',0),('post_guard',0),('short',64)]:
            facts=sequence(label,live/label,block)
            detail['cases'][label]=write_once(live/(label+'.json'),encode(facts))
        detail['state']='PUBLIC_FILE_BRANCHES_AND_ALL_64_FIRST_FAILURE_POSITIONS_OBSERVED'
    except Exception:
        import traceback
        detail['issue']=traceback.format_exc()[-1400:]
    detail['end']=time.perf_counter_ns()
    rec=write_once(live/'outside.actual.json',encode(detail))
    print(json.dumps([rec,detail['state'],detail.get('issue')]))
    return 0 if not detail.get('issue') else 2
if __name__=='__main__':raise SystemExit(main())
