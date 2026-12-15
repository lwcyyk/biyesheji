"""Record a confirmed blocked service result after a three-turn scope audit; no experiment."""
import datetime,hashlib,json,os,sys
from pathlib import Path
R=Path(__file__).resolve().parent
assert sys.argv[1:]==['--confirmed-service-status','blocked']
EXPECTED={'GOAL_STATE.json':'99c5fe447643a9861eb92ecab40e8805b57237fabd316ed2057124d94a8afb4b',
 'SOURCE_LOCK.json':'de066949bb01b7f69eb028f1d152d83ba8f2f9a33cf476b57fb42fb2099fe795',
 'EXECUTION_LOG.md':'b82ac1276ac99957f32ea9980c299d6eef02e9c558596cba579aecb267d90584'}
def sha(b):return hashlib.sha256(b).hexdigest()
def write(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
def pin(p):
    b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':sha(b)}
raws={n:(R/n).read_bytes() for n in EXPECTED};assert all(sha(raws[n])==h for n,h in EXPECTED.items())
state=json.loads(raws['GOAL_STATE.json']);lock=json.loads(raws['SOURCE_LOCK.json'])
question=state['current_scope_clarification'];assert question['state']=='PENDING' and question['answer'] is None
assert state['G2_GOAL_COMPLETED'] is False
v401=state['r56_counter_attribution_review_actual_v1'];v402=state['g2_full_objective_acceptance_audit_v1']
assert v401['current_runtime_scope_answer'] is None and v402['runtime_scope_question']=='PENDING'
assert v401['formal_Native_starts']==v402['formal_Native_starts']==0
static_task=next(x for x in state['next_ready_tasks'] if x['id']=='R56_CURRENT_BUILD_STATIC_SOURCE_COST_RECONCILIATION')
assert static_task.get('completed_scope') and Path(static_task['result']).exists()
for name in ('R56_NAMED_RECEIPT_ISSUER_LIVE_CONTROL_V2','R56_NAMED_RECEIPT_V3_SNAPSHOT_ACCOUNT_CANDIDATE_V1'):
    p=R/name;assert not(p/'launch.slot').exists() and not(p/'launcher.slot').exists()
package_path=R/'R56_NAMED_RECEIPT_V3_DIAGNOSTIC_PACKAGE_V1.json';package=json.loads(package_path.read_bytes())
assert package['user_answer'] is None and package['launch_authorized_now'] is False and package['attempts_started']==0
audit={'schema':'g2-runtime-scope-blocked-audit/1','at':datetime.datetime.now().astimezone().isoformat(),
 'service_status_confirmed':'blocked','status_source':'update_goal blocked result in this turn',
 'condition':'current boundary clarification for starting the frozen V3 guard/receiver experiment remains unanswered',
 'resumed_audit_turns':[
  {'turn':'V401','scope_answer':None,'independent_work':'pure attribution and archived replay completed'},
  {'turn':'V402','scope_answer':None,'independent_work':'whole objective audit and one-constant Driver binding candidate completed'},
  {'turn':'V403','scope_answer':None,'independent_work':'current state and ready-task review; no further grounded current-stage action before runtime scope'}],
 'consecutive_same_condition_count':3,'audit_classification':'NO_PROGRESS_ON_HELD_RUNTIME; GENUINE_SCOPE_INPUT_NEEDED',
 'available_static_work_completed':['current-build conditional source-cost and PE layout review',
  'snapshot candidate and pure controls','counter attribution and pinned-archive replay','whole acceptance map and Driver pin candidate'],
 'prior_general_authorization':'PRESERVED; no revocation or fabricated new decision',
 'researcher_choices':['后续仅只读与静态','继续冻结的 Job 内单次诊断'],
 'held_target':question['target'],'frozen_package':pin(package_path),'user_choice':None,'new_approval_events':0,
 'goal_objective_preserved':state['overall_goal'],'goal_completed':False,'scope_reduced':False,
 'formal_native_starts':0,'formal_native_remaining':1,'V3_metadata_starts':0,'V3_metadata_remaining':1,
 'R56_14_20':'NOT_RUN','original_28_54':'NOT_RUN','new_runtime_starts':0,'old_UNKNOWN_preserved':True}
audit_path=R/'G2_RUNTIME_SCOPE_BLOCKED_AUDIT_V1.json';write(audit_path,(json.dumps(audit,indent=2)+'\n').encode())
report='''# V403：当前运行边界待答，自动 Goal blocked

当前实际 get_goal 为 active 后，已完成三轮同条件核查：V401、V402、V403 的运行范围答复均为空。
可独立推进的本阶段只读/静态事项已完成并冻结；当前新启动槽仍为空，新增实验和正式 Native 为0。
本轮完成阻塞审计后，Goal 服务已返回 blocked，此文件只记录该服务结果。

停止点：是否启动已冻结的 V3 单次元数据守卫/接收器诊断。此前全权工程授权保留；
最近边界提示所对应的当前运行范围尚需研究者明确。没有新增批准事件，没有将自动续转解释为表决。

研究者可明确选择“后续仅只读与静态”或“继续冻结的 Job 内单次诊断”。
后一项仅推进该次诊断，其余来源资格、完整 R1–R8、正式 Native、14/20 和原28/54仍按实际证据推进。

V3 诊断0启动、剩余1；正式Native0启动、剩余1。旧失败、UNKNOWN、源码、保护副本和锁保持原状。
原 G2 目标与验收范围保留，完成标记 false；本轮没有追加实验或变更系统环境。
'''
report_path=R/'G2_RUNTIME_SCOPE_BLOCKED_AUDIT_V1.md';write(report_path,report.encode())
items=[pin(Path(__file__)),pin(audit_path),pin(report_path)]
event={'schema':'g2-runtime-scope-blocked-ledger/1','at':audit['at'],'state':'BLOCKED_CURRENT_RUNTIME_SCOPE_PENDING',
 'scheduler_status_observed':'blocked','consecutive_resumed_condition_turns':3,'items':items,
 'user_choice_received':False,'new_approval_events':0,'prior_authorizations_preserved':True,
 'whole_goal_completed':False,'formal_Native_starts':0,'formal_Native_quota_remaining':1,
 'V3_metadata_starts':0,'V3_metadata_quota_remaining':1}
snapshots={}
for n,b in raws.items():p=R/('V403_PRE_'+n);write(p,b);snapshots[n]=pin(p)
key='g2_current_runtime_scope_blocked_audit_v1';assert key not in state and key not in lock
state[key]=lock[key]=event;state['goal_status']='INCOMPLETE';state['G2_GOAL_COMPLETED']=False
state['goal_runtime_bookkeeping'].update(goal_status_in_thread='blocked',this_turn=key,
 blocked_audit_consecutive_for_current_condition=3,latest_observation_note='Goal service confirmed blocked after three resumed scope-pending turns; final status bookkeeping only.')
state['phase_reason']='当前运行边界连续三轮未答复，本阶段独立只读/静态事项已完成。自动Goal由服务确认blocked；原目标未完成，V3/正式Native均0启动、各剩余1，历史结果和授权保留。'
static_task['autonomous_ready']=False;static_task['completion_state']='COMPLETED_CURRENT_AVAILABLE_READONLY_SCOPE'
ns=(json.dumps(state,ensure_ascii=False,indent=2)+'\n').encode()
lock['bind_goal_state']={'path':str(R/'GOAL_STATE.json'),'bytes':len(ns),'sha256':sha(ns)}
lock['previous_goal_lock_pin']={**snapshots['SOURCE_LOCK.json'],'lifecycle':'IMMUTABLE_V403_PRE_SNAPSHOT'}
nl=(json.dumps(lock,ensure_ascii=False,indent=2)+'\n').encode();log=raws['EXECUTION_LOG.md']+('\n\n## V403 '+audit['at']+'\n\n'+report+'\n').encode()
updates={'GOAL_STATE.json':ns,'SOURCE_LOCK.json':nl,'EXECUTION_LOG.md':log}
for n,b in updates.items():write(R/('V403_NEXT_'+n),b)
assert all(sha((R/n).read_bytes())==h for n,h in EXPECTED.items())
for n in updates:os.replace(R/('V403_NEXT_'+n),R/n)
receipt={'state':'COMPLETE','event':key,'old_sha256':EXPECTED,'new_sha256':{n:sha(b) for n,b in updates.items()},'snapshots':snapshots,'items':items}
write(R/'G2_RUNTIME_SCOPE_BLOCKED_LEDGER_V1.json',(json.dumps(receipt,indent=2)+'\n').encode())
print(json.dumps({'scheduler_status_recorded':'blocked','new_sha256':receipt['new_sha256'],
 'scope_answer':'PENDING','new_runtime_starts':0,'formal_native_remaining':1,'V3_remaining':1}))
