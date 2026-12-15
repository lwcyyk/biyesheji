"""Record the researcher's actual scope choice; bookkeeping only, no candidate execution."""
import datetime,hashlib,json,os
from pathlib import Path
R=Path(__file__).resolve().parent
EXPECTED={'GOAL_STATE.json':'ac2f3247f17f5d68db85447e6d90d6060ebe271b0944b7fb90cee597ca3017cd',
 'SOURCE_LOCK.json':'9e57530872e7da5c4f66feb9aeb70e93ba41d30a81424361c97e041327b620ba',
 'EXECUTION_LOG.md':'2aedbca1b48e8c6bfadca4baac7e5bf87aa79f5d138c1ab4867ec2ef6658ce38'}
def sha(b):return hashlib.sha256(b).hexdigest()
def write(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
def pin(p):
    b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':sha(b)}
raws={n:(R/n).read_bytes() for n in EXPECTED};assert all(sha(raws[n])==h for n,h in EXPECTED.items())
state=json.loads(raws['GOAL_STATE.json']);lock=json.loads(raws['SOURCE_LOCK.json'])
question=state['current_scope_clarification'];assert question['state']=='PENDING' and question['answer'] is None
for name in ('R56_NAMED_RECEIPT_ISSUER_LIVE_CONTROL_V2','R56_NAMED_RECEIPT_V3_SNAPSHOT_ACCOUNT_CANDIDATE_V1'):
    p=R/name;assert not(p/'launch.slot').exists() and not(p/'launcher.slot').exists()
verbatim='- **仅只读与静态**'
decision={'schema':'g2-current-scope-user-decision/1','client_date':'2026-12-02','timezone':'Asia/Shanghai',
 'event_id':'G2-SCOPE-READONLY-STATIC-20261202-001','source':'current ordinary user message',
 'user_message_verbatim':verbatim,'verbatim_utf8_sha256':sha(verbatim.encode()),
 'external_message_id':None,'user_message_time':None,
 'recorded_at_host_clock':datetime.datetime.now().astimezone().isoformat(),
 'question_was':question['question'],'user_answer_received':True,'choice':'READ_ONLY_STATIC_ONLY',
 'decision_effective_for_subsequent_work':True,
 'allowed':['read existing materials and evidence','static source/artifact inspection','generate review and decision documents'],
 'new_experimental_processes_allowed':False,'candidate_import_or_execution_allowed':False,
 'dynamic_tests_or_probes_allowed':False,'credential_reads_allowed':False,
 'protected_publication_allowed':False,'ACL_or_service_or_system_changes_allowed':False,
 'formal_Native_or_regression_dispatch_allowed':False,
 'historical_authorizations_and_approvals':'preserved as history; current narrower scope governs ongoing actions',
 'new_formal_approval_events':0,'scope_decision_events_added':1,
 'old_frozen_package_policy':'preserve original bytes; this newer scope record governs instead of rewriting old package',
 'goal_objective_preserved':state['overall_goal'],'goal_complete':False,
 'V3_metadata_starts':0,'V3_metadata_remaining':1,'formal_native_starts':0,'formal_native_remaining':1,
 'scheduler_status_observed':'active'}
decision_path=R/'G2_READONLY_STATIC_SCOPE_DECISION_V1.json';write(decision_path,(json.dumps(decision,indent=2)+'\n').encode())
report='''# V404：研究者选择仅只读与静态

客户端日期：2026-12-02（Asia/Shanghai）。研究者普通消息原文：“- **仅只读与静态**”。
当前运行范围问题已得到真实答复，登记为 READ_ONLY_STATIC_ONLY；当前待答状态结束。

后续范围为读取已有材料、静态源码/产物核查，以及审计和决定文档。
V3 新诊断、候选源码导入/执行、动态测试、凭据读取、保护发布、ACL/服务/系统变更、正式 Native 及回归派发保持关闭。
历史全权授权和批准事件保持原字节；当前较窄范围适用于后续行为。
旧冻结启动包保留历史内容，由本新决定承接当前状态；没有新增正式运行批准事件。

Goal 服务本轮实际返回 active。完整 G2 原目标保留，执行相关验收继续待证，完成标记 false。
V3 诊断0启动、剩余1；正式Native0启动、剩余1；R56 14/20 和原28/54仍 NOT_RUN。
后续只读/静态核查可继续；如未来范围发生变化，按届时真实指令另行记录。
'''
report_path=R/'G2_READONLY_STATIC_SCOPE_DECISION_V1.md';write(report_path,report.encode())
items=[pin(Path(__file__)),pin(decision_path),pin(report_path)]
event={'schema':'g2-readonly-static-scope-ledger/1','client_date':'2026-12-02','scheduler_status_observed':'active',
 'state':'USER_SCOPE_ANSWER_RECORDED_READONLY_STATIC','items':items,'user_answer_received':True,
 'choice':'READ_ONLY_STATIC_ONLY','new_runtime_approval':False,'new_experimental_starts':0,
 'V3_metadata_starts':0,'V3_metadata_remaining':1,'formal_Native_starts':0,'formal_Native_remaining':1,
 'whole_goal_completed':False}
snapshots={}
for n,b in raws.items():p=R/('V404_PRE_'+n);write(p,b);snapshots[n]=pin(p)
key='g2_readonly_static_scope_decision_v1';assert key not in state and key not in lock
state[key]=lock[key]=event;state['goal_status']='INCOMPLETE';state['G2_GOAL_COMPLETED']=False
question.update(state='ANSWERED',answer='READ_ONLY_STATIC_ONLY',user_answer_evidence=pin(decision_path),
                held_action_reason='EXPLICIT_CURRENT_USER_READONLY_STATIC_SCOPE')
state['current_action_scope']={'mode':'READ_ONLY_STATIC_ONLY','effective_source':pin(decision_path),
 'new_experimental_or_receiver_processes':False,'candidate_execution_or_import':False,'dynamic_tests':False,
 'protected_publication':False,'credential_reads':False,'environment_mutation':False,
 'formal_Native_and_regression_dispatch':False,'full_objective_preserved':True}
state['goal_runtime_bookkeeping'].update(goal_status_in_thread='active',this_turn=key,
 blocked_audit_consecutive_for_current_condition=0,
 latest_observation_note='User answered prior scope question; current scope explicitly read-only/static. Runtime remains excluded, prior pending-answer audit archived.')
state['phase_reason']='研究者已明确仅只读与静态；待答问题已结束。Goal服务active，后续限资料读取、静态分析和审计记录；所有新增实验、候选执行、发布与系统变更关闭。完整原目标未完成，V3/正式Native均0启动、各余1，14/20和28/54未运行。'
for task in state['next_ready_tasks']:
    if task.get('id')=='R56_NAMED_ISSUER_V3_SOURCE_BOUND_QUALIFICATION':
        task['autonomous_ready']=False;task['current_hold']='EXPLICIT_READONLY_STATIC_SCOPE'
state['next_ready_tasks'].append({'id':'READONLY_CURRENT_SOURCE_AND_ACCEPTANCE_REVIEW','autonomous_ready':True,
 'scope':'read existing source/evidence; static inspection and review documents only','scope_decision':str(decision_path)})
state['completed_tasks'].append('V404: real user READ_ONLY_STATIC_ONLY scope answer recorded; pending clarification resolved; no runtime approval or execution.')
ns=(json.dumps(state,ensure_ascii=False,indent=2)+'\n').encode()
lock['bind_goal_state']={'path':str(R/'GOAL_STATE.json'),'bytes':len(ns),'sha256':sha(ns)}
lock['previous_goal_lock_pin']={**snapshots['SOURCE_LOCK.json'],'lifecycle':'IMMUTABLE_V404_PRE_SNAPSHOT'}
nl=(json.dumps(lock,ensure_ascii=False,indent=2)+'\n').encode();log=raws['EXECUTION_LOG.md']+('\n\n## V404 2026-12-02\n\n'+report+'\n').encode()
updates={'GOAL_STATE.json':ns,'SOURCE_LOCK.json':nl,'EXECUTION_LOG.md':log}
for n,b in updates.items():write(R/('V404_NEXT_'+n),b)
assert all(sha((R/n).read_bytes())==h for n,h in EXPECTED.items())
for n in updates:os.replace(R/('V404_NEXT_'+n),R/n)
receipt={'state':'COMPLETE','event':key,'old_sha256':EXPECTED,'new_sha256':{n:sha(b) for n,b in updates.items()},'snapshots':snapshots,'items':items}
write(R/'G2_READONLY_STATIC_SCOPE_LEDGER_V1.json',(json.dumps(receipt,indent=2)+'\n').encode())
print(json.dumps({'scope':'READ_ONLY_STATIC_ONLY','scope_question':'ANSWERED','new_sha256':receipt['new_sha256'],
 'new_experimental_starts':0,'formal_native_starts':0,'formal_remaining':1}))
