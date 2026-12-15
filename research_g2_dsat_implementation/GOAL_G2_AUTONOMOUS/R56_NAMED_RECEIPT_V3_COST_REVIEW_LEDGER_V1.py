"""Append V400 read-only/static evidence, preserving current scheduling and scope facts."""
import datetime,hashlib,json,os
from pathlib import Path
R=Path(__file__).resolve().parent
EXPECTED={'GOAL_STATE.json':'f2c3c28d6ed6f6be6dc2197c2101542305387749deb2c1dc6945140d51e6f47b',
 'SOURCE_LOCK.json':'f82f667279400b8fe1474a032d8c512f9ebc05d88671ad8ee324d1bed427085c',
 'EXECUTION_LOG.md':'2be7d06e34ac47f62633ea435192446e5ef04847109e3e247caefcc0889bdf98'}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(p):return json.loads(p.read_bytes())
def write(p,raw):
    with p.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
def pin(p):
    raw=p.read_bytes();return {'path':str(p),'bytes':len(raw),'sha256':sha(raw)}
C=R/'R56_NAMED_RECEIPT_V3_SNAPSHOT_ACCOUNT_CANDIDATE_V1'
A=R/'R56_NAMED_RECEIPT_V3_STATIC_COST_AUDIT_V1'
cost=read(A/'actual.json');stage=read(C/'stage_actual.json');controls=read(C/'controls_actual.json')
assert cost['state']=='PARTIAL_CONDITIONAL_NO_ADMISSION'
assert cost['listed_requests_under_conditions']==25049706 and cost['unallocated_against_32MiB_before_gaps']==8504726
assert cost['unallocated_is_spendable_budget'] is False and cost['actual_overrun']=='UNKNOWN'
assert cost['PE_bss']['virtual_bytes']==317584 and cost['three_mutable_buffer_bytes']==311072
assert controls['state']=='PASS_PURE_FROZEN_PATH_DOMAIN_CONTROLS' and controls['case_count']==9
assert stage['normal_two_snapshots_candidate_requests']==2120 and stage['old_snapshot_meter_charge']==0
assert sha((C/'supervisor.py').read_bytes())==stage['supervisor_sha256']
for p in (C,R/'R56_NAMED_RECEIPT_ISSUER_LIVE_CONTROL_V2'):
    assert not(p/'launch.slot').exists() and not(p/'launcher.slot').exists()
package=read(R/'R56_NAMED_RECEIPT_V3_DIAGNOSTIC_PACKAGE_V1.json')
assert package['user_answer'] is None and package['launch_authorized_now'] is False
revision={'schema':'r56-v3-snapshot-account-revision/1','state':'STATIC_CANDIDATE_NOT_ACTIVATED',
 'original_package':pin(R/'R56_NAMED_RECEIPT_V3_DIAGNOSTIC_PACKAGE_V1.json'),
 'original_frozen_controller':pin(R/'R56_NAMED_RECEIPT_ISSUER_LIVE_CONTROL_V2'/'supervisor.py'),
 'proposed_controller':pin(C/'supervisor.py'),'actual_guard_binary_changed':False,'receiver_code_changed':False,
 'allowed_difference':'current frozen guard image path: 512 WCHAR snapshot buffer, three query charges and recorded counter',
 'current_path_domain_utf16_units':controls['current_path_utf16_units'],'candidate_max_path_units':511,
 'outside_domain':'image query failure; no wide fallback; original general helper remains preserved',
 'normal_call_delta':0,'old_normal_unmetered_request_capacity':131144,'new_normal_meter_charge':2120,
 'request_reduction_against_corrected_old_capacity':129024,'credit_against_old_zero_meter':0,
 'static_control_cases':9,'actual_candidate_starts':0,'activation':'PENDING_CURRENT_SCOPE_CLARIFICATION',
 'global_R1_R8':'UNKNOWN','formal_read_credit':0,'formal_native_starts':0,'formal_quota_remaining':1}
revision_path=R/'R56_NAMED_RECEIPT_V3_SNAPSHOT_ACCOUNT_REVISION_V1.json';write(revision_path,(json.dumps(revision,indent=2)+'\n').encode())
report='''# V400：只读费用复核与固定缓冲计费候选

调度器本轮实际返回 blocked；本轮按普通消息完成已授权的只读/静态工作。
上一轮运行边界澄清没有明确答复，V3 新诊断及正式 Native 均停在启动前。

新增静态结果：同一构建的列明请求合计 25049706 字节，距 32 MiB 的算术差值为 8504726。
描述符容量及无回退路径来自 V394，守卫输出排空、短读、导入、外围采样、失败和正式工作负载等仍需计入。
该差值属于条件账，完整适配及实际超额状态继续 UNKNOWN，正式抵扣为 0。

监督者快照漏计已定位：两个快照共六个原生接口调用，原路径缓冲参数容量共 131144 字节。
新候选保持六次调用，在当前冻结守卫映像名域内使用 512 WCHAR 并逐项收费，共 2120 字节。
相比校正后的旧容量减少 129024；与旧账的零收费比较时，新账需补 2120，负向抵扣为 0。
九项纯内存控制覆盖原输出等价、失败返回、边界及收费前拒绝。
旧泛化 helper、原冻结入口和原启动包保持原字节，新候选没有启动。

PE/COFF 实际布局核实 `.bss` 虚拟段 317584 字节，三块互不重叠的输出缓冲共 311072。
另外列明调用链数组 143360 字节。此处记录静态预留范围，实测 RSS/Commit 和完整并存峰值仍待证。
Native R3 的 approved_limit 仍为 null；CC02 其他实验的额度没有迁作本阶段资格。

来源副本计数器中的 872 次收费另有 109 次 GetCurrentProcess 调用未纳入；
守卫 fs_calls、安全/加密 API、角色原生调用和 Python 显式 I/O 的单位仍需统一。
完整逐项表与 PE 符号见 R56_NAMED_RECEIPT_V3_STATIC_COST_AUDIT_V1/actual.json 和 report.md。

本轮实验/接收器启动 0，提权/管理服务调用/保护目录发布/实际 ACL 变更 0，凭据读取 0。
正式 Native 启动 0、剩余 1；R56 14/20 和原 28/54 仍 NOT_RUN。完整目标保持未完成。
'''
report_path=R/'R56_NAMED_RECEIPT_V3_COST_REVIEW_ACTUAL_V1.md';write(report_path,report.encode())
paths=[Path(__file__),revision_path,report_path]+[R/n for n in (
 'R56_NAMED_RECEIPT_V3_SNAPSHOT_ACCOUNT_STAGE_V1.py','R56_NAMED_RECEIPT_V3_SNAPSHOT_STATIC_CONTROLS_V1.py',
 'R56_NAMED_RECEIPT_V3_STATIC_COST_AUDIT_V1.py')]
for directory in (C,A):paths.extend(sorted(p for p in directory.rglob('*') if p.is_file()))
items=[pin(p) for p in paths]
event={'schema':'r56-v3-static-cost-ledger/1','at':datetime.datetime.now().astimezone().isoformat(),
 'state':'PARTIAL_CONDITIONAL_COST_AND_STATIC_SNAPSHOT_CANDIDATE','scheduler_status_observed':'blocked',
 'execution_mode':'authorized ordinary-message read-only/static work','turn_classification':'PROGRESS',
 'items':items,'conditional_listed_requests':25049706,'conditional_unallocated_before_gaps':8504726,
 'complete_budget_or_actual_overrun':'UNKNOWN','PE_bss_virtual_bytes':317584,'three_buffer_bytes':311072,
 'old_two_snapshot_unmetered_requests':131144,'candidate_two_snapshot_meter_charge':2120,
 'old_zero_meter_credit':0,'snapshot_controls':9,'candidate_activated':False,
 'runtime_scope_clarification':'PENDING','source_read_credit':0,'full_R1_R8':'UNKNOWN',
 'formal_Native_starts':0,'formal_Native_quota_remaining':1,'V3_metadata_starts':0,'V3_metadata_quota_remaining':1,
 'R56_14_20':'NOT_RUN','original_28_54':'NOT_RUN','whole_goal_completed':False}
raws={n:(R/n).read_bytes() for n in EXPECTED};assert all(sha(raws[n])==h for n,h in EXPECTED.items())
snapshots={}
for n,raw in raws.items():p=R/('V400_PRE_'+n);write(p,raw);snapshots[n]=pin(p)
state=json.loads(raws['GOAL_STATE.json']);lock=json.loads(raws['SOURCE_LOCK.json']);key='r56_named_receipt_v3_static_cost_actual_v1'
assert key not in state and key not in lock
state[key]=lock[key]=event;state['goal_status']='INCOMPLETE';state['G2_GOAL_COMPLETED']=False
state['phase_reason']='调度器实际 blocked；当前按普通消息推进只读/静态工作。V3 运行边界澄清待答复，实验未启动。新增条件费用表、PE 缓冲布局及九项固定缓冲快照模型已冻结。完整来源权源、全 R1–R8、正式 Native、R56 14/20 和原28/54仍待证，Native0/剩余1。'
state['goal_runtime_bookkeeping']['goal_status_in_thread']='blocked'
state['goal_runtime_bookkeeping']['this_turn']=key
state['goal_runtime_bookkeeping']['latest_observation_note']='Tool get_goal returned blocked; no status update requested by this turn; ordinary authorized static work completed.'
state['completed_tasks'].append('V400: read-only conditional R2 and actual PE layout audit; 9 static snapshot controls; original package preserved, no candidate activation or new runtime.')
for task in state['next_ready_tasks']:
    if task.get('id')=='R56_CURRENT_BUILD_STATIC_SOURCE_COST_RECONCILIATION':
        task['completed_scope']='listed components, explicit gaps, PE symbols and candidate snapshot accounting'
        task['result']=str(report_path)
ns=(json.dumps(state,ensure_ascii=False,indent=2)+'\n').encode()
lock['bind_goal_state']={'path':str(R/'GOAL_STATE.json'),'bytes':len(ns),'sha256':sha(ns)}
lock['previous_goal_lock_pin']={**snapshots['SOURCE_LOCK.json'],'lifecycle':'IMMUTABLE_V400_PRE_SNAPSHOT'}
nl=(json.dumps(lock,ensure_ascii=False,indent=2)+'\n').encode();log=raws['EXECUTION_LOG.md']+('\n\n## V400 '+event['at']+'\n\n'+report+'\n').encode()
updates={'GOAL_STATE.json':ns,'SOURCE_LOCK.json':nl,'EXECUTION_LOG.md':log}
for n,raw in updates.items():write(R/('V400_NEXT_'+n),raw)
assert all(sha((R/n).read_bytes())==h for n,h in EXPECTED.items())
for n in updates:os.replace(R/('V400_NEXT_'+n),R/n)
receipt={'state':'COMPLETE','event':key,'old_sha256':EXPECTED,'new_sha256':{n:sha(raw) for n,raw in updates.items()},'snapshots':snapshots,'items':items}
write(R/'R56_NAMED_RECEIPT_V3_COST_REVIEW_LEDGER_V1.json',(json.dumps(receipt,indent=2)+'\n').encode())
print(json.dumps({'state':event['state'],'scheduler_observed':'blocked','new_sha256':receipt['new_sha256'],
 'runtime_scope_answer':'PENDING','V3_starts':0,'formal_native_starts':0,'formal_remaining':1}))
