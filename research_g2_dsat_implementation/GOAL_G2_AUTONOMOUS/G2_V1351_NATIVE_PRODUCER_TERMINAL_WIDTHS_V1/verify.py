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
ledger=checked(ROOT/"G2_V1350_PARTIAL_LEDGER_V1.json","20d873d67cfcd5c4c3ad309b3942236b58c3060aca1ec3b7fefd0da7f795f498")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1350'
assert prior['acceptance']['sha256']=='55ed3fb7d96d22b59b93590b5ccc52eb5201c9d155936a46284b31b6bf99141d'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
from types import SimpleNamespace as NS
assert __debug__
inputs=a["V1332_V1334_current_routes_and_R47_inputs"]
route=doc(inputs["native_route"])["selected_components"]
plan=doc(inputs["native_draft"])
old=a["native_V1342_to_V1346_terminal_order_and_reservation"]
baseline=doc(a['native_V1320_V1321_authority_tail_and_rebound_widths']['pricing'])
roles="PositiveManager Observer PositiveDriver WindowsHostSDK AuthorityReceiptSeal AuthorityCycle AuthorityTerminalStreamEvidence AuthorityTerminalObservation AuthoritySession AuthorityRegistration LateManagerPlan".split()
sources={k:read(route[k]).decode() for k in roles}
M,O,D,K,A,C,T,E,H,G,L=[sources[k] for k in roles]
def fun(body,name):
    return next(n for n in ast.parse(body).body if getattr(n,"name","")==name)
def functions(body,names,env):
    code=ast.Module(body=[fun(body,x) for x in names],type_ignores=[])
    exec(compile(code,"<formatter>","exec"),env)
    return NS(**{x:env[x] for x in names})
def value_of(body,key):
    return next(ast.literal_eval(n.value) for n in ast.parse(body).body if isinstance(n,ast.Assign) and any(getattr(t,'id','')==key for t in n.targets))
def selfref(path):
    return ref(path,path.read_bytes())

def assigned_fields(f,root):
    fields=set()
    for n in ast.walk(f):
        if isinstance(n,ast.Assign):
            for t in n.targets:
                if isinstance(t,ast.Name) and t.id==root and isinstance(n.value,ast.Dict):
                    fields.update(ast.literal_eval(k) for k in n.value.keys)
                if isinstance(t,ast.Subscript) and getattr(t.value,"id",None)==root:
                    if isinstance(t.slice,ast.Name):
                        assert t.slice.id=="name"
                        fields.update(("stdout","stderr"))
                    else:fields.add(ast.literal_eval(t.slice))
    return fields
run=fun(M,'run_positive_manager')
capture=fun(M,'archive_manager_failure_lanes')
late_fn=fun(M,'settle_manager_pending_read')
common_fields=assigned_fields(run,'result')
failure_fields=assigned_fields(capture,'result')|{'failure_capture_error'}
reasons=sorted(ast.literal_eval(n.args[0]) for n in ast.walk(run) if isinstance(n,ast.Call) and getattr(n.func,'id','')=='retain_with_streams')
assert len(reasons)==8
assert "len(codec_rows) == 8" in M and "codec_rows.append((handle, codec))" in M
assert "issuer_birth['image']==str(CODE/'g2_native_source_issuer_v971.exe')" in M
assert "entry_birth['image']==str(CODE/'g2_native_entry_authority_v971.exe')" in M
for k in ('issuer','Entry'):assert str(Path(route[k]['path']).parent)==r'D:\G2-CC02-FormalHostCode-V1'
assert "result['child_failure']={'state':failure['state'],'issue':failure.get('issue')" in M
assert D.count("result['issue']=")==2 and O.count("self.issue={'type':type(error).__name__,'message':str(error)[:192]}")==1
assert all("str(error)[:192]" in t or "str(error)[:160]" in t for t in D.splitlines() if "result['issue']=" in t)
assert "return facts, b" in K and 'return {"identity": identity, "bytes": int(standard.length), "directory": directory}' in K
assert "image = ctypes.create_unicode_buffer(512)" in K and "return actual" in M
assert "len(line)+2<=1024" in M and "print(json.dumps(result,ensure_ascii=True),flush=True)" in M
assert 'self.api.terminal_fingerprint(original, self.births[role])' in E
assert 'self.sdk.verified_admin(self.api, job_free=True)["process"]' in H and 'actual == birth' in G
assert 'self.api.identity(handle, path, require_unique_link=True)' in T
assert value_of(T,'ROLES')==value_of(C,'TERMINAL_ROLES')==('observer','issuer','entry')
assert value_of(T,'LANES')==('stdout','stderr')
assert "and self.api.budget.live_handles == 1" in A
assert not plan['dispatch_enabled']
for role in ('PositiveManager','LateManagerPlan'):
    assert old['worktree'][role]['previous']['sha256']==route[role]['sha256']
# Preserve all fixed fields. The maxima are deliberately not runnable credentials or a plan.
count=10**20-1
def wide(n):return chr(0x10ffff)*n
def path(units):return wide(units//2)+chr(0xffff)*(units%2)
limit_path=path(511)
def quoted(s):return len(json.dumps(s,ensure_ascii=True))-2
assert quoted(limit_path)==3066 and quoted(wide(192))==2304
issue={'type':wide(64),'message':wide(192)}
hex64='e'*64
file={'path':limit_path,'identity':'f'*48,'bytes':count,'sha256':hex64}
lane={**file,'EOF':False}
birth={'pid':count,'created':count,'exited':count,'image':limit_path,'in_job':False}
terminal={**birth,'image_and_job_observed':'VERIFIED_LIVE_BEFORE_RESUME','same_original_handle':False}
token={'user_sid':'9'*256,'type':count,'elevated':count,'appcontainer':False,'package_sid':'9'*256,'capability_count':count}
meter=dict.fromkeys(('calls','read_requests','write_requests','tail_calls','tail_read_requests','tail_write_requests',
    'live_handles','peak_handles','process_starts','created_files','created_directories','clock_reads'),count)
meter['owner']=wide(32)
assert all('"'+k+'"' in K for k in meter)
guards=plan['command_codec_objects']+plan['protected_role_objects']
assert len(guards)==8
guard={'files':count,'directories':count,'body_bytes':count,'private_code_set':False,
    'scope':'before private observer creation through actual terminal; trusted management bootstrap is separate',
    'authority_checked_source_objects':guards}
assert guard['scope'] in M
r5={'state':'OBSERVED','peak_working_set':count,'peak_pagefile_usage':count,
    'scope':'original handle kernel counters; no hard R5 enforcement claim','winerror':count}
states=[n.value.value for n in ast.walk(run) if isinstance(n,ast.Assign) and isinstance(n.value,ast.Constant) and any(ast.unparse(t)=="result['state']" for t in n.targets)]
assert all(isinstance(x,str) for x in states)
base={'schema':'g2-v651-positive-management-originals/1','state':max([*states,'UNKNOWN_NO_RETRY'],key=len),
    'maximum_observer_starts':1,'formal_native_starts':None,'automatic_retries':0,'scope':value_of(M,'ROLE_RUN'),
    'management_host_pid':count,'source_G4_complete':False,'manager':{'process':birth,'token':token},
    'manager_console':birth,'source_guard_before_observer_create':guard,
    'authority_observer_registration':'AUTHORITY_OBSERVER_ORIGINAL_BOUND',
    'issuer_witness_registration':'AUTHORITY_ISSUER_WITNESS_ORIGINAL_BOUND',
    'R5_observer_observation':r5,'observer_result':{**file,'directory':False},'stdout':lane,'stderr':lane}
for role in ('observer','issuer','entry'):
    image=limit_path if role=='observer' else route['Entry' if role=='entry' else role]['path']
    base[role+'_birth']={**birth,'image':image}
    base[role+'_terminal']={**terminal,'image':image}
    base[role+'_exit']=count
fail={'issue':issue,'child_failure':{'state':'FAIL_OBSERVER_ADMISSION_BEFORE_CPP_CREATION','issue':issue,
    'path':limit_path,'bytes':count,'sha256':hex64}}
final={'owned_tree_adopted':False,'meter_snapshot_before_final_record':meter,
    'manager_R7_before_final_record':dict.fromkeys(('ceiling','normal_reserved','unknown_reserved','unknown_ceiling'),count),
    'remaining_scope':'formal G4, R5 enforcement, current ROOT/S positive run and complete all-owner budgets remain OPEN'}
assert final['remaining_scope'] in M
result={**base,**fail,**final}
assert set(result)==common_fields-{'failure_capture_error'},set(result)^common_fields
late={'state':'UNKNOWN_NO_RETRY','first_issue':issue,'work_cutoff_ns':count,'observed_ns':count,'issuing_thread':count,
    'prefix_bytes':count,'prefix_sha256':hex64,'original_requested':count,'original_returned':count,'subsequent_reads':count,
    'EOF':False,'result_source':'ORIGINAL_STILL_PENDING','original_sha256':hex64,'result_ns':count,
    'completed_ns':count,'bytes':count,'sha256':hex64}
item={'state':'UNKNOWN_NO_RETRY','late':late,**lane,'archive_return_ns':count,'issue':wide(64)}
early={**base,**fail,'failure_capture_error':wide(64),
    'failure_capture':{'state':'UNKNOWN_NO_RETRY','lanes':{'stdout':item,'stderr':item}}}
assert set(early)==(set(result)-set(final))|failure_fields
assert all(k in ast.unparse(late_fn) for k in late)
def manager_wire(v):return (json.dumps(v,ensure_ascii=True,indent=2)+'\n').encode('ascii')
def console_width(v):return len(json.dumps(v,ensure_ascii=True).encode('ascii'))+2
def unknown(reason):return {'state':'UNKNOWN_RETAINED_NO_RETRY','reason':reason,'extra':early,'formal_native_starts':None,'automatic_retries':0}
# The formatter and both retained_report notice paths run against in-memory sinks only.
buf=[];lines=[]
def sink(p,b,report_identity):
    assert report_identity and len(b)<=524288
    buf.append((p.name,b))
    return {'identity':'f'*48}
def display(line,flush):
    assert flush
    lines.append((line+'\r\n').encode('ascii'))
class StopAfterNotice(Exception):pass
def park():raise StopAfterNotice
api=NS(budget=NS(snapshot=lambda:meter))
lib=functions(M,('require','record','retained_report'),dict(api=api,json=json,sha256=sha256,DIRECTORY=Path('.'),
    persist_manager_file=sink,print=display,threading=NS(Event=lambda:NS(wait=park))))
retained={}
for reason in reasons:
    try:lib.retained_report(reason,early)
    except StopAfterNotice:pass
    else:raise AssertionError('fixture park')
    key,raw=buf[-1]
    assert key=='management.unknown.json' and raw==manager_wire(unknown(reason)) and len(lines[-1])<=1024
    retained[reason]=[len(raw),len(lines[-1])]
for v in (result,base):
    lib.record(Path('management.result.json'),v)
    assert buf[-1]==('management.result.json',manager_wire(v))
assert len(buf)==10
success={**base,**final,'state':'PASS_POSITIVE_ORIGINALS_ONLY','formal_native_starts':1}
rows={'success_superset':len(manager_wire(success)),'final_superset':len(manager_wire(result)),
      'early_max':max(x[0] for x in retained.values()),'stdout_crlf_superset':console_width(result),'notice_cap':1024}

codec=functions(K,['HostRefusal','need','bounded_canonical'],{'json':json})
seal=functions(A,['require','AuthorityReceiptSeal'],{'Path':Path,'RECORD_CAP':32768,
    'EVIDENCE_LEAF':value_of(A,'EVIDENCE_LEAF'),'RELEASE_LEAF':value_of(A,'RELEASE_LEAF'),'sha256':sha256})
roles3=value_of(C,'TERMINAL_ROLES')
verified={r:{s:lane for s in ('stdout','stderr')} for r in roles3}
terminals={'state':'ALL_ORIGINAL_TERMINALS_OBSERVED_HANDLES_HELD',
    'terminals':{r:{'terminal':{**terminal,'image':base[r+'_terminal']['image']},'exit_code':0} for r in roles3},
    'incomplete_role':None,'issue':None}
evidence={'state':'TERMINAL_EVIDENCE_BOUND_ORIGINALS_HELD','authority':birth,'terminals':terminals,'verified_streams':verified}
# Deliberately use width-dominating false values on the stream/terminal flags, rather than a usable positive receipt.
class SealProbe:
    def __init__(self):
        self.m=NS(retained=[],live_handles=2,snapshot=lambda:meter)
        def release_session():self.m.live_handles-=1
        def release_parent(*,tail):
            assert tail and self.m.live_handles==1
            self.m.live_handles=0
        self.objects=[]
        self.real=seal.AuthorityReceiptSeal.__new__(seal.AuthorityReceiptSeal)
        self.real.spent=False
        self.real.evidence=self.real.release=None
        self.real.check_tail=lambda:None
        self.real.api=NS(budget=self.m)
        self.real.directory_ref={'identity':'d'*48}
        self.real.session_holder=NS(close=release_session)
        self.real.receipt_parent=NS(closed=False,close=release_parent)
        self.real.publish=self.publish
    def publish(self,leaf,value):
        raw=codec.bounded_canonical(value,32768)
        assert raw==(json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode('ascii')
        self.objects.append((leaf,value,raw))
        return {**file,'original_close_returned':False}
def measure():
    probe=SealProbe()
    outcome=probe.real.finish_once(evidence)
    assert outcome['state']=='RECEIPTS_WRITTEN_AND_LOCAL_HANDLES_RELEASED' and probe.m.live_handles==0
    assert [x[0] for x in probe.objects]==[value_of(A,'EVIDENCE_LEAF'),value_of(A,'RELEASE_LEAF')]
    assert probe.objects[0][1]==evidence
    for leaf,value,raw in probe.objects:
        assert codec.bounded_canonical(value,len(raw))==raw
        try:codec.bounded_canonical(value,len(raw)-1)
        except codec.HostRefusal:pass
        else:raise AssertionError(leaf)
    return probe.objects
sealed=measure()
widths={leaf:len(raw) for leaf,_,raw in sealed}
assert value_of(A,'RECORD_CAP')==32768
terminal_extra=doc(old['proof'])['post_result_bound']
assert terminal_extra==269
# Illustrative prefix only. Full admission still requires an immutable directory, fresh controls and approved limits.
prefix=sum(baseline['precreate'].values())+32768+8192
assert prefix==54831
local=prefix+max(rows['early_max'],rows['final_superset']+terminal_extra)
outer=sum(widths.values())+max(rows['stdout_crlf_superset'],rows['notice_cap'])
prior_total=old['conditional_joint']
assert prior_total==2845048 and baseline['nonlocal_groups']['authority_and_outer_records']==589825
joint=prior_total-old['conditional_local']-589825+local+outer
p_floor=a["native_V1347_V1348_P14_success_content_floor"]
profile=655360
available=2097152-profile
# P14 selected file content charged only when separate from the other owners.
p_unique=230363
assert doc(p_floor['independent'])['required_floor']['proof_gap']==9449
joint_info={'reference_BH':available,'legacy_priced_joint':prior_total,'prefix_scenario':prefix,
    'local':local,'outer_selected':outer,'local_delta':old['conditional_local']-local,'outer_delta':589825-outer,
    'other_owners_unchanged':joint,'scenario_gap':joint-available,
    'if_P14_separate_plus_selected_floor':joint+p_unique,'if_P14_separate_gap':joint+p_unique-available,
    'local_below_160_KiB':local<160*1024,'outer_below_128_KiB':outer<128*1024}
assert rows['success_superset']<=rows['final_superset']<=524288 and rows['early_max']<=524288
assert all(x<=32768 for x in widths.values())
assert joint>available
objects={'success':success,'result':result,'max_early':unknown(max(reasons,key=len)),
         'evidence':sealed[0][1],'release':sealed[1][1]}
def audit():
    # No serialized test sample resembles a usable role record. The test-only envelope includes all input graphs.
    packet=HERE/'synthetic_shapes.json'
    create(packet,encode({'schema':'G2_SYNTHETIC_LENGTH_VECTORS_ONLY','executable':False,'samples':objects}))
    report={'schema':'g2-v1351-producer-envelope/1','state':'CONDITIONAL_WIDTHS_ONLY_STILL_INSUFFICIENT',
        'anchor':ledger,'program':selfref(Path(__file__)),'scope':selfref(HERE/'SCOPE.md'),
        'shapes':selfref(packet),'sources':{k:route[k] for k in roles},'draft':inputs['native_draft'],
        'prior':old['proof'],'pricing':a['native_V1320_V1321_authority_tail_and_rebound_widths']['pricing'],
        'producer_fields':sorted(common_fields|failure_fields),'manager':rows,'early_record_and_notice':retained,
        'seal':widths,'projection':joint_info,'selected_suffix':terminal_extra,
        'limits':{'utf16_per_path':511,'exception_type_codepoints':64,'message_codepoints':192,'role_codepoints':32,
                  'signed_numeric_characters':20,'ascii_sid':256,'specific_guard_rows':8},
        'unproved':['Runtime validation of the profile and exact protected child provenance including failure.',
        'Receipt access dependency and all enclosing ownership and nonreturn paths.',
        'Full producer bounds beyond this projection, raw stderr and external capture, transport, normal and first failures.',
        'No change to live 512 KiB and 32 KiB contracts or additive gate. No authorization.'],
        'actual_formal_overrun':'UNKNOWN','formal_dispatch_allowed':False,'formal_native_starts':0,'formal_native_remaining':1,
        'protected_writes':0,'role_starts':0,'formal_approved_resources':a['formal_approved_resources']}
    target=HERE/'envelope.json'
    create(target,encode(report))
    print(selfref(target),rows,widths,joint_info)

if __name__=='__main__':audit()
