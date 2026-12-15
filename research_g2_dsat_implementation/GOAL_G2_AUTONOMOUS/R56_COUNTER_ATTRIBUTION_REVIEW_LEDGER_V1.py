"""Freeze standard accounting controls and existing-archive replay; no runtime admission."""
import datetime,hashlib,json,os
from pathlib import Path
R=Path(__file__).resolve().parent
EXPECTED={'GOAL_STATE.json':'36935e2790466fb6358f4725c60a8066fd571866f646703548e45506413ae7e3',
 'SOURCE_LOCK.json':'5b7c6911f4706fe6af3efacfcd91956131e288923471fc98945d42cfa3367663',
 'EXECUTION_LOG.md':'2b6f88d51814e55688f98270945d2072e385effb3eb476379e1c0c4a4dcc6b6b'}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(p):return json.loads(p.read_bytes())
def write(p,raw):
    with p.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
def pin(p):
    raw=p.read_bytes();return {'path':str(p),'bytes':len(raw),'sha256':sha(raw)}
CONTROL=R/'R56_COUNTER_ATTRIBUTION_CONTROLS_V1';data=read(CONTROL/'actual.json')
assert data['state']=='PASS_PURE_ATTRIBUTION_AND_PINNED_ARCHIVE_REPLAY' and data['control_count']==28
assert data['archived_return_records']==15 and data['archived_pre_native_rejections']==4
assert data['archive_attribution']['native_calls_interval']=={'lower':15,'upper':15}
assert data['archive_attribution']['total_requested_capacity_upper']==64
assert not data['archive_attribution']['formal_admission'] and data['historical_unknown_quota_restored']==0
assert data['legacy_scalar_case']['sum_as_native_calls'] is None
matrix_path=Path(r'D:\毕业设计\research_g2_dsat_implementation\2026-11-17_r54\R54_EIGHT_RESOURCE_ADMISSION_MATRIX.json')
matrix=read(matrix_path);r2=next(x for x in matrix['rows'] if x['resource_id']=='R2')
assert r2['approved_limit'] is None
supervisor_path=Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V20\root_provider.py')
root_source=supervisor_path.read_text()
assert 'io and win32 intentionally overlap' in root_source
failed_dir=R/'R56_NAMED_RECEIPT_ISSUER_LIVE_CONTROL_V1'
packets=[json.loads(line) for line in (failed_dir/'guard.stdout.raw').read_bytes().splitlines()]
final=packets[-1];assert final['role_process_starts']==0
legacy={'fs_calls':final['fs_calls'],'security_calls':final['security_calls'],
        'crypto_calls':final['crypto_calls'],'clock_calls':final['clock_calls'],
        'receipt_pipe_calls':final['receipt_pipe_calls']}
requirement={'schema':'r56-counter-evidence-requirements/1','state':'READONLY_REQUIREMENTS_NO_INSTRUMENTATION',
 'source_unit':r2['unit'],'contract_matrix':pin(matrix_path),'io_vs_win32':'joint and native-subset dimensions overlap; do not add them',
 'minimum_fields':[
  'owner/role + PID + canonical decimal creation FILETIME + frozen source/code identity',
  'phase + one monotone native occurrence ordinal within that actor/phase',
  'API operation + dispatch/return state + requested capacity, including failure reservations',
  'every fs/security/crypto/native/clock label references the same occurrence when it describes one call',
  'contract tariff/reservation units stay separate from observed API invocations',
  'unknown 0-1 invocation stays reserved; returned FALSE counts as one actual invocation'],
 'legacy_scalar_policy':'retain each original counter; missing identity/disjointness yields UNKNOWN merged native count',
 'same_path_object_hash_policy':'same file reference alone does not collapse separate calls or phases',
 'raw_archive_policy':'integrity checks and serialized order permit subset replay; archived scope and original limitations remain',
 'future_instrumentation':'requires its own concrete source/evidence/space accounting; none implemented in production by this helper',
 'new_evidence_bytes_in_formal_budget':'UNKNOWN; no zero-cost assumption',
 'formal_admission':False,'formal_source_read_credit':0,'quota_credit':0}
requirements_path=R/'R56_COUNTER_EVENT_EVIDENCE_REQUIREMENTS_V1.json';write(requirements_path,(json.dumps(requirement,indent=2)+'\n').encode())
audit={'schema':'r56-counter-attribution-review/1','state':'PASS_COMPONENT_REPLAY_WHOLE_ACCOUNT_UNKNOWN',
 'pure_controls':28,'archive_native_returns':15,'archive_pre_dispatch_rejections':4,'archive_subset_request_capacity':64,
 'archive_scope_upgrade':False,'new_direct_experimental_Windows_dispatches':0,'new_experimental_processes':0,
 'ordinary_tool_activity':'reads sources/archived files; writes static review artifacts',
 'legacy_actual_guard_views':legacy,'legacy_merged_native_calls':'UNKNOWN',
 'legacy_views_proven_disjoint':False,'legacy_guard_actual_overrun':'UNKNOWN',
 'unknown_invocations':'0-1 unless matched to an ordered return; no automatic quota credit',
 'whole_R1_R8':'UNKNOWN','current_scope_clarification':'PENDING','formal_source_authority':'UNKNOWN',
 'formal_native_starts':0,'formal_quota_remaining':1,'V3_metadata_starts':0,'V3_metadata_remaining':1}
audit_path=R/'R56_COUNTER_ATTRIBUTION_REVIEW_ACTUAL_V1.json';write(audit_path,(json.dumps(audit,indent=2)+'\n').encode())
report='''# V401：调用归因与分维度计费复核

本轮调度器返回 active。运行边界澄清仍待答复，本轮仅编写纯数据工具、运行纯内存控制并读取既有归档。
现有 V3 二进制、冻结启动包和运行目录保持原字节，候选/接收角色新启动为 0。

R54 的 R2 单位要求按主体和 API 操作分别计数，来源请求、文件写入与物理 I/O 保留独立含义。
现有 Bridge 明确说明 io 是联合显式账户，win32 是重叠的原生子集；两者直接相加会重复。
新增校验器按照 actor/PID/创建 FILETIME/phase/occurrence 标识调用，保留多个视图的关联。
契约预留/收费单位另列；API 返回 FALSE 仍计一次，调用前已拒绝计原生零次，但审批/尝试额度不恢复。
未决调用保持 0-1；匹配的 UNKNOWN_INTENT -> RETURNED 只细化同一次调用，不生成额外调用。

28 项纯数据对照通过：重叠视图、不同阶段、PID 重用、代码身份冲突、重复记录、缺失请求、
未知调用及预留单位均逐项验收。生产计数器和正式采集格式尚未接入这个工具。

读取 SHA 已锁定的 R56_ABI_PIPE_PEER_ID_CONTROLS_V1 旧回证，按已有串行记录顺序重放：
15 条原生返回、4 条原生分派前拒绝，已知该 ABI 子集的请求容量为 64 字节。
该重放保留旧归档的端点/平台适用范围和非正式身份，未升级任何发行者资格；
导入、父进程、非 ABI I/O 及完整进程树不在这 15 条记录内。

当前 V2 失败守卫只有 fs/security/crypto/clock/pipe 标量，未给出每次调用的共同身份。
因此保留各原值，合并后的真实原生调用总数继续 UNKNOWN，实际超限状态也继续 UNKNOWN。
新的最小证据字段已列明；未来若补充采集，需要同时计入新增记录的 R3/R6/R7 与失败收尾。

正式 Native 启动 0、剩余 1；V3 诊断启动 0、剩余 1。
R56 14/20、原 28/54 仍 NOT_RUN；完整来源权源和联合 R1–R8 未闭合，整体目标未完成。
'''
report_path=R/'R56_COUNTER_ATTRIBUTION_REVIEW_ACTUAL_V1.md';write(report_path,report.encode())
paths=[Path(__file__),requirements_path,audit_path,report_path,R/'r56_counter_attribution_candidate_v1.py',
 R/'R56_COUNTER_ATTRIBUTION_CONTROLS_V1.py',CONTROL/'actual.json']
items=[pin(p) for p in paths]
event={'schema':'r56-counter-attribution-ledger/1','at':datetime.datetime.now().astimezone().isoformat(),
 'state':'PURE_ACCOUNTING_AND_PINNED_ARCHIVE_REVIEW_COMPLETE_WHOLE_UNKNOWN','scheduler_status_observed':'active',
 'turn_classification':'PROGRESS_READONLY_STATIC','items':items,'pure_cases':28,'archived_native_returns':15,
 'archived_pre_native_rejections':4,'archive_subset_request_capacity':64,'archive_scope_upgraded':False,
 'new_experimental_or_receiver_processes':0,'current_runtime_scope_answer':None,'quota_restored':0,
 'legacy_guard_native_total':'UNKNOWN','formal_source_authority':'UNKNOWN','formal_read_credit':0,'whole_R1_R8':'UNKNOWN',
 'formal_Native_starts':0,'formal_Native_quota_remaining':1,'V3_metadata_starts':0,'V3_metadata_quota_remaining':1,
 'R56_14_20':'NOT_RUN','original_28_54':'NOT_RUN','whole_goal_completed':False}
raws={n:(R/n).read_bytes() for n in EXPECTED};assert all(sha(raws[n])==h for n,h in EXPECTED.items())
snapshots={}
for n,raw in raws.items():p=R/('V401_PRE_'+n);write(p,raw);snapshots[n]=pin(p)
state=json.loads(raws['GOAL_STATE.json']);lock=json.loads(raws['SOURCE_LOCK.json']);key='r56_counter_attribution_review_actual_v1'
assert key not in state and key not in lock
state[key]=lock[key]=event;state['goal_status']='INCOMPLETE';state['G2_GOAL_COMPLETED']=False
state['phase_reason']='调度器本轮 active，运行边界待答复。只读调用归因完成：28 项纯数据控制及已锁旧归档的15条原生返回/4条前置拒绝重放通过；当前守卫标量合并仍UNKNOWN，正式来源权源和全R1–R8待证。新V3/正式Native均0启动、各剩余1，R56 14/20及原28/54未运行。'
state['goal_runtime_bookkeeping']['goal_status_in_thread']='active';state['goal_runtime_bookkeeping']['this_turn']=key
state['completed_tasks'].append('V401: standard counter attribution controls 28 and pinned archived ABI subset replay; no experimental/native start or quota restoration; whole account remains UNKNOWN.')
ns=(json.dumps(state,ensure_ascii=False,indent=2)+'\n').encode()
lock['bind_goal_state']={'path':str(R/'GOAL_STATE.json'),'bytes':len(ns),'sha256':sha(ns)}
lock['previous_goal_lock_pin']={**snapshots['SOURCE_LOCK.json'],'lifecycle':'IMMUTABLE_V401_PRE_SNAPSHOT'}
nl=(json.dumps(lock,ensure_ascii=False,indent=2)+'\n').encode();log=raws['EXECUTION_LOG.md']+('\n\n## V401 '+event['at']+'\n\n'+report+'\n').encode()
updates={'GOAL_STATE.json':ns,'SOURCE_LOCK.json':nl,'EXECUTION_LOG.md':log}
for n,raw in updates.items():write(R/('V401_NEXT_'+n),raw)
assert all(sha((R/n).read_bytes())==h for n,h in EXPECTED.items())
for n in updates:os.replace(R/('V401_NEXT_'+n),R/n)
receipt={'state':'COMPLETE','event':key,'old_sha256':EXPECTED,'new_sha256':{n:sha(raw) for n,raw in updates.items()},'snapshots':snapshots,'items':items}
write(R/'R56_COUNTER_ATTRIBUTION_REVIEW_LEDGER_V1.json',(json.dumps(receipt,indent=2)+'\n').encode())
print(json.dumps({'state':event['state'],'new_sha256':receipt['new_sha256'],'formal_native_starts':0,'formal_remaining':1,'V3_starts':0}))
