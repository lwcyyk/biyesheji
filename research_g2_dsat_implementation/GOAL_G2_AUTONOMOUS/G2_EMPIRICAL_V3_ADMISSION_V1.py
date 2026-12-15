"""Bind the new empirical authorization to the unchanged one-shot V3 component."""
import ctypes,hashlib,json,os
from ctypes import wintypes as w
from pathlib import Path
R=Path(__file__).resolve().parent
EXPECTED={'GOAL_STATE.json':'030560585ea122d839e4291604ad602958cc4ba3fa2607d2b5ceda702054dea7',
 'SOURCE_LOCK.json':'e5fbfcd40e3030da7d216d0cfdb6f4f5c9b22a365c9508a50cf3953d82f116ba',
 'EXECUTION_LOG.md':'c25bddcd9e8471720f04d1f542f2489d051c1212478a05c85bec9a8bd63521e5'}
def sha(b):return hashlib.sha256(b).hexdigest()
def write(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
def pin(p):
    b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':sha(b)}
source_path=R/'G2_EMPIRICAL_AUTHORIZATION_SOURCE_V1.json';authority=json.loads(source_path.read_bytes())
assert '当前消息取代此前' in authority['objective'] and 'V3' in authority['objective']
package_path=R/'R56_NAMED_RECEIPT_V3_DIAGNOSTIC_PACKAGE_V1.json';package=json.loads(package_path.read_bytes())
assert sha(package_path.read_bytes())=='c89a5a25dd74275a7b1213b8cc009ccc913724283cae50a732bc1997bf964f58'
assert package['max_metadata_control_attempts']==1 and package['attempts_started']==0
for row in package['source_pins']:
    raw=Path(row['path']).read_bytes();assert len(raw)==row['bytes'] and sha(raw)==row['sha256']
LIVE=R/'R56_NAMED_RECEIPT_ISSUER_LIVE_CONTROL_V2'
for name in ('launch.slot','launcher.slot','actual.json','launcher.actual.json','events.jsonl'):
    assert not(LIVE/name).exists(),('ALREADY_USED_NO_RETRY',name)
binary=package['source_binary'];path=Path(binary['path'])
k=ctypes.WinDLL('kernel32',use_last_error=True);a=ctypes.WinDLL('advapi32',use_last_error=True)
k.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE];k.CreateFileW.restype=w.HANDLE
k.GetFileInformationByHandleEx.argtypes=[w.HANDLE,ctypes.c_int,ctypes.c_void_p,w.DWORD];k.GetFileInformationByHandleEx.restype=w.BOOL
k.ReadFile.argtypes=[w.HANDLE,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD),ctypes.c_void_p];k.ReadFile.restype=w.BOOL
k.CloseHandle.argtypes=[w.HANDLE];k.CloseHandle.restype=w.BOOL
a.GetKernelObjectSecurity.argtypes=[w.HANDLE,w.DWORD,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD)];a.GetKernelObjectSecurity.restype=w.BOOL
a.IsValidSecurityDescriptor.argtypes=[ctypes.c_void_p];a.IsValidSecurityDescriptor.restype=w.BOOL
a.GetSecurityDescriptorLength.argtypes=[ctypes.c_void_p];a.GetSecurityDescriptorLength.restype=w.DWORD
handle=k.CreateFileW(str(path),0x80020080,1,None,3,0x00200000,None)
assert handle and handle!=ctypes.c_void_p(-1).value
def metadata():
    values=[]
    for kind,width in ((18,24),(1,24),(9,8)):
        buf=ctypes.create_string_buffer(width);assert k.GetFileInformationByHandleEx(handle,kind,buf,width);values.append(buf.raw)
    ident,standard,tag=values
    return {'identity':f"{int.from_bytes(ident[:8],'little'):016x}"+ident[8:].hex(),
            'bytes':int.from_bytes(standard[8:16],'little',signed=True),'links':int.from_bytes(standard[16:20],'little'),
            'delete_pending':bool(standard[20]),'directory':bool(standard[21]),'reparse':bool(int.from_bytes(tag[:4],'little')&0x400)}
try:
    first=metadata();assert first['identity']==binary['identity'] and first['bytes']==binary['bytes'] and first['links']==1
    assert not first['delete_pending'] and not first['directory'] and not first['reparse']
    digest=hashlib.sha256();remaining=first['bytes'];read_calls=0
    while remaining:
        n=min(65536,remaining);buf=ctypes.create_string_buffer(n);got=w.DWORD()
        assert k.ReadFile(handle,buf,n,ctypes.byref(got),None) and got.value==n
        digest.update(buf.raw[:n]);remaining-=n;read_calls+=1
    buf=ctypes.create_string_buffer(1);got=w.DWORD();assert k.ReadFile(handle,buf,1,ctypes.byref(got),None) and got.value==0
    assert digest.hexdigest()==binary['sha256'];assert metadata()==first
    sd=ctypes.create_string_buffer(4096);needed=w.DWORD();assert a.GetKernelObjectSecurity(handle,7,sd,4096,ctypes.byref(needed))
    assert a.IsValidSecurityDescriptor(sd);length=a.GetSecurityDescriptorLength(sd);assert 20<=length<=4096
    assert sha(sd.raw[:length])==binary['descriptor_sha256']
finally:assert k.CloseHandle(handle)
preflight={'schema':'g2-v3-execution-preflight/1','client_date':'2026-12-02','state':'PASS_DIRECT_DISPATCH_CONDITIONS',
 'source_first_final':first,'binary_sha256':digest.hexdigest(),'descriptor_sha256':binary['descriptor_sha256'],
 'source_read_calls':read_calls+1,'source_read_requests':first['bytes']+1,'source_handle_closed':True,
 'frozen_package':pin(package_path),'unchanged_source_pins':package['source_pins'],'entry':package['frozen_command'],
 'metadata_attempt_available':1,'starts_before_dispatch':0,'formal_native_starts':0,'formal_native_remaining':1,
 'scope':'one frozen metadata component; all 109 inputs checked by guard before receivers; no business Job or original test-suite dispatch',
 'formal_whole_resource_qualification':'UNKNOWN_NOT_GRANTED_BY_THIS_COMPONENT'}
pf=R/'G2_EMPIRICAL_V3_PREFLIGHT_V1.json';write(pf,(json.dumps(preflight,indent=2)+'\n').encode())
decision={'schema':'g2-empirical-scope-decision/1','client_date':'2026-12-02','source':pin(source_path),
 'decision':'CONTROLLED_EMPIRICAL_RESEARCH_AUTHORIZED','supersedes_current_readonly_scope':True,
 'conditions_preserved':['current exact source','per-experiment resource conditions','qualified allowed entry','remaining attempt quota','no automatic retry'],
 'V3_frozen_component_authorized':True,'V3_preflight':pin(pf),'formal_Native_automatically_admitted':False,
 'R56_and_original_suites_automatically_admitted':False,'new_eight_numeric_resource_values_approved':False,
 'qualified_infrastructure':'existing owner supervisor and keeper within inherited tool Job; fixed diagnostic receivers; no production-account workload',
 'source_read_credit':0,'current_formal_whole_R1_R8':'UNKNOWN','formal_native_starts':0,'formal_native_remaining':1}
dp=R/'G2_EMPIRICAL_SCOPE_DECISION_V1.json';write(dp,(json.dumps(decision,indent=2)+'\n').encode())
old={n:(R/n).read_bytes() for n in EXPECTED};assert all(sha(old[n])==h for n,h in EXPECTED.items())
s=json.loads(old['GOAL_STATE.json']);lock=json.loads(old['SOURCE_LOCK.json'])
items=[pin(Path(__file__)),pin(source_path),pin(pf),pin(dp)]
event={'schema':'g2-empirical-admission-ledger/1','client_date':'2026-12-02','scheduler_status_observed':'active',
 'state':'NEW_EMPIRICAL_AUTHORITY_RECORDED_V3_COMPONENT_ADMITTED','items':items,
 'prior_readonly_superseded':True,'source_or_quota_recheck_only':True,'V3_starts_before_dispatch':0,'V3_remaining':1,
 'formal_Native_starts':0,'formal_Native_remaining':1,'whole_goal_completed':False}
snapshots={}
for n,b in old.items():p=R/('V406_PRE_'+n);write(p,b);snapshots[n]=pin(p)
key='g2_controlled_empirical_authorization_v1';assert key not in s and key not in lock
s[key]=lock[key]=event;s['goal_status']='INCOMPLETE';s['G2_GOAL_COMPLETED']=False
s['current_action_scope']={'mode':'CONTROLLED_EMPIRICAL_RESEARCH','effective_source':pin(dp),'full_objective_preserved':True,
 'V3_one_metadata_component':True,'other_dispatches':'ONLY_IF_THEIR_SOURCE_RESOURCE_ENTRY_AND_QUOTA_CONDITIONS_PASS',
 'automatic_retry':False,'Job_boundary_workaround':False}
s['current_scope_clarification'].update(state='SUPERSEDED_BY_EXPLICIT_EMPIRICAL_AUTHORIZATION',new_effective_decision=pin(dp))
s['goal_runtime_bookkeeping'].update(goal_status_in_thread='active',this_turn=key,blocked_audit_consecutive_for_current_condition=0)
s['phase_reason']='研究者新实证授权取代只读范围。冻结V3来源/入口文件/未用额度直接复核通过，准予单次元数据组件诊断；正式Native与两套回归仍待各自完整前置，当前正式Native0/余1。'
ns=(json.dumps(s,ensure_ascii=False,indent=2)+'\n').encode()
lock['bind_goal_state']={'path':str(R/'GOAL_STATE.json'),'bytes':len(ns),'sha256':sha(ns)}
lock['previous_goal_lock_pin']={**snapshots['SOURCE_LOCK.json'],'lifecycle':'IMMUTABLE_V406_PRE_SNAPSHOT'}
nl=(json.dumps(lock,ensure_ascii=False,indent=2)+'\n').encode();log=old['EXECUTION_LOG.md']+b'\n\n## V406 2026-12-02\n\n'+('新实证授权已绑定冻结V3单次元数据组件；直接来源/描述符/未用启动槽复核通过。正式Native和回归不自动准入，失败/未知零自动重跑。\n').encode()
updates={'GOAL_STATE.json':ns,'SOURCE_LOCK.json':nl,'EXECUTION_LOG.md':log}
for n,b in updates.items():write(R/('V406_NEXT_'+n),b)
assert all(sha((R/n).read_bytes())==h for n,h in EXPECTED.items())
for n in updates:os.replace(R/('V406_NEXT_'+n),R/n)
receipt={'state':'COMPLETE','event':key,'old_sha256':EXPECTED,'new_sha256':{n:sha(b) for n,b in updates.items()},'snapshots':snapshots,'items':items}
write(R/'G2_EMPIRICAL_V3_ADMISSION_LEDGER_V1.json',(json.dumps(receipt,indent=2)+'\n').encode())
print(json.dumps({'admission':preflight['state'],'V3_component_once':True,'binary_sha256':digest.hexdigest(),
 'V3_starts_before_dispatch':0,'formal_native_starts':0,'new_sha256':receipt['new_sha256']}))
