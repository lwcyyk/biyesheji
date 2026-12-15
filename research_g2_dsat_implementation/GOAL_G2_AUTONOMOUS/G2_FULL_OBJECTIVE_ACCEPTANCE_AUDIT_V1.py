"""Read-only completion audit of the original G2 scope; no test or runtime dispatch."""
import ast,datetime,hashlib,json,os
from pathlib import Path
R=Path(__file__).resolve().parent
EXPECTED={'GOAL_STATE.json':'8ec4305da6fb9e10f21fb192ac8a8f05e2f2e6a08e26b790c6d4156b50033f0a',
 'SOURCE_LOCK.json':'3c55eca3e1401bbdad3a92cb09b45245bcfd86dd1aceba4da376e3f129a9fd4a',
 'EXECUTION_LOG.md':'dca413ac7db55a6ed8045eca7835e106916598b08fa06805430a3f58febb2e94'}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(p):return json.loads(p.read_bytes())
def write(p,raw):
    with p.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
def pin(p):
    raw=p.read_bytes();return {'path':str(p),'bytes':len(raw),'sha256':sha(raw)}
old={n:(R/n).read_bytes() for n in EXPECTED};assert all(sha(old[n])==h for n,h in EXPECTED.items())
state=json.loads(old['GOAL_STATE.json']);source_lock=json.loads(old['SOURCE_LOCK.json'])
all_pins=[]
def collect(value):
    if isinstance(value,dict):
        if isinstance(value.get('path'),str) and isinstance(value.get('sha256'),str):all_pins.append(value)
        for child in value.values():collect(child)
    elif isinstance(value,list):
        for child in value:collect(child)
collect(source_lock)
inputs=[]
def evidence(p,require_prior=True):
    item=pin(p);matching=[x for x in all_pins if x['path']==str(p) and x['sha256']==item['sha256']]
    if require_prior:assert matching,('NO_MATCHING_PRIOR_SOURCE_PIN',str(p))
    item['prior_identical_sha_references']=len(matching);inputs.append(item);return item
synthetic_path=R/'CC02_FOUR_PHASE_ATTEMPT10_R1_R8_FINAL_ACCEPTANCE_V1.json'
synthetic=read(synthetic_path);ev_synthetic=evidence(synthetic_path)
assert synthetic['result']=='PASS' and synthetic['fourPhaseObjectiveComplete'] and synthetic['allRequirementsPassed']
assert synthetic['scope']=='PROCESS_RECREATION_ONLY' and synthetic['actualAttempt']==10
assert synthetic['phaseStatuses']=={k:'PASS' for k in ('ObserverBefore','Writer','Recovery','ObserverAfter')}
assert all(synthetic['R'+str(i)]['state']=='PASS' for i in range(1,9))
for item in synthetic['evidence']:
    p=Path(item['path']);raw=p.read_bytes();assert len(raw)==item['bytes'] and sha(raw)==item['sha256']
formal_path=R/'CC02_FORMAL_ACTUAL_TWO_CASE_FINAL_ACCEPTANCE_V2.json';formal=read(formal_path);ev_formal=evidence(formal_path)
audit_path=R/'CC02_FORMAL_GOAL_COMPLETION_AUDIT_V1.json';formal_audit=read(audit_path);ev_formal_audit=evidence(audit_path)
assert formal['state']=='PASS' and formal['goal_complete'] and len(formal['checks'])==156
assert all(x['state']=='PASS' for x in formal['checks'])
assert {x['case'] for x in formal['formal_cases']}=={'CASE_A','CASE_B'} and all(x['state']=='PASS' for x in formal['formal_cases'])
assert formal_audit['goal_complete_proven'] and formal_audit['actual_last_originals_terminal'] and formal_audit['actual_acceptance_checks']==156
assert formal_audit['automatic_reruns']==0 and formal_audit['residual_required_work']==[]
cc02_event=state['cc02_formal_windows_host_and_two_case_goal_completed_v1']
assert cc02_event['approval_body_reads']==cc02_event['native_business_job_starts']==0

r61_path=Path(r'D:\毕业设计\research_g2_dsat_implementation\2026-11-18_r61\R61_CC01_DECISION_RECORD.json')
r62_path=Path(r'D:\毕业设计\research_g2_dsat_implementation\2026-11-18_r62\R62_PATCH_AND_STATIC_PROOF.json')
r61=read(r61_path);r62=read(r62_path);ev_r61=evidence(r61_path);ev_r62=evidence(r62_path)
assert r61['CC01_USER_DECISION']=='APPROVE' and r61['user_decision_received'] and r61['original_lossless_obligations_preserved']
native_source=Path(r'D:\毕业设计\auth-lifecycle\tests\test_job_membership_native_qualification.py')
assert sha(native_source.read_bytes())==r62['new_sha256']=='bdfcd8a6ff0a66536aa6640aa588ed638e3174939c2c91ed5667ce65da2d3d73'
assert r62['source_modification_scope']=='ONE_FILE_FOUR_FUNCTIONS' and r62['all_tests']=='NOT_RUN'
ev_native_source=evidence(native_source)

root_path=Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V20\root_provider.py')
h_path=root_path.with_name('trusted_h.py');l_path=root_path.with_name('targeted_validator.py');loader_path=root_path.with_name('direct_loader.py')
root=root_path.read_text();h=h_path.read_text();l=l_path.read_text();loader=loader_path.read_text()
def assignment(text,name):
    return ast.literal_eval(next(n.value for n in ast.parse(text).body if isinstance(n,ast.Assign)
      and isinstance(n.targets[0],ast.Name) and n.targets[0].id==name))
assert assignment(loader,'_QUALIFIED_LOADER_READY') is False
variants=list(assignment(h,'EXPECTED_VARIANTS'))
groups=assignment(l,'CASE_VARIANTS');expanded=[name+'/'+value for name,values in groups for value in values]
assert len(groups)==14 and len(variants)==20 and variants==expanded
root_flags=['joint_R1_R8_complete','pre_H_origin_approved','pre_H_clock_approved','H_bootstrap_bound_proved',
            'rss_guard_verified','ROOT_tail_observation_approved','clock_mapping_approved']
inner_flags=['complete_normal_and_failure_payload','implicit_IO_and_import_costs','parent_and_worker_RSS','bootstrap_costs','timeout_and_cleanup_costs']
assert all('"'+x+'"' in root for x in root_flags) and all('"'+x+'"' in h for x in inner_flags)
assert 'INDEPENDENT_ENFORCEMENT' in root and 'pre_initialization_source_continuity' in root
ev_root=evidence(root_path);ev_h=evidence(h_path);ev_l=evidence(l_path);ev_loader=evidence(loader_path)
plan_path=R/'G2_FORMAL_EXECUTION_PLAN_TEMPLATE_V6.json';plan=read(plan_path);ev_plan=evidence(plan_path)
assert plan['approved'] is False and plan['genuine_Grant_issued'] is False and plan['formal_Native_starts']==0
future_bindings=[{**item,'currently_exists':Path(item['path']).exists()} for item in plan['final_document_bindings']]

normal=state['r56_v20_custody109_live_actual_v1'];crash=state['r56_v20_custody109_keeper_termination_actual_v1']
assert normal['diagnostic_roles_exit_zero_eof']==4 and normal['W_local_variants']==17 and normal['formal_credit_bytes']==0
assert crash['actual_109_source_keeper_termination']=='PASS_SCOPED' and crash['final_live_duplicates']==0
assert crash['leaf_exit']==0 and crash['four_stream_eofs'] and crash['observer_death']=='UNKNOWN'
current=state['r56_named_receipt_v3_review_actual_v1'];assert current['V3_control_starts']==0 and current['V3_metadata_control_remaining']==1
cost=read(R/'R56_NAMED_RECEIPT_V3_STATIC_COST_AUDIT_V1'/'actual.json')
assert cost['complete_request_upper_bound']==cost['actual_overrun']=='UNKNOWN'
binding_path=R/'R47_CURRENT_DRIVER_BINDING_CANDIDATE_V1'/'static_actual.json';binding=read(binding_path)
assert binding['state']=='PASS_ONE_CONSTANT_STATIC_CANDIDATE_NOT_DEPLOYED' and binding['changed_AST_assignments']==['DRIVER_SHA']
assert binding['all_function_class_ASTs_identical'] and not binding['candidate_ready_for_run']
ev_binding=evidence(binding_path,False)
assert state['current_scope_clarification']['answer'] is None

requirements=[
 {'id':'CC02_SYNTHETIC_FOUR_PHASE','status':'ACHIEVED_WITHIN_FROZEN_SCOPE','evidence':[ev_synthetic],
  'proven':'Attempt10 four ordered phases, exit/stream/closure and its R1-R8 acceptance',
  'scope_limit':'process recreation only; no Windows reboot/power-loss durability theorem; no Native credit'},
 {'id':'CC02_FORMAL_TWO_CASE_RECOVERY','status':'ACHIEVED_WITHIN_FROZEN_SCOPE','evidence':[ev_formal,ev_formal_audit],
  'proven':'CASE_A/CASE_B actual recovery and 156 checks; originals terminal; expected early refusal before Approval body',
  'scope_limit':'two frozen Policy-only cases and their Windows/source/session scope; broader Native remains separate'},
 {'id':'CC01_DOMAIN_AND_PATCH','status':'PARTIAL','evidence':[ev_r61,ev_r62,ev_native_source],
  'proven':'real APPROVE; four-function R62 static patch and current source SHA preserved',
  'missing':'full B-H/evidence coexistence and full failure/import/runtime costs; R62 19 boundary matrix remains NOT_RUN in its archived static scope'},
 {'id':'SOURCE_CONTINUITY_AND_RECOVERY','status':'PARTIAL','evidence':[{'ledger':'V394'},{'ledger':'V395'}],
  'proven':'109-source normal transfer; scoped keeper termination with independent synthetic leaf and known EOF',
  'missing':'formal ROOT/H/L/W source reuse, preinit continuity, supervisor death and whole actual process-tree custody'},
 {'id':'FORMAL_ISSUER_RECEIPT','status':'UNPROVEN','evidence':[{'ledger':'V398'},{'ledger':'V399'}],
  'proven':'documented-origin read-handle PID/EOF component; V3 published source/readback; 4086-byte parser model',
  'missing':'V3 actual producer/receiver result and independent formal issuer/source-window eligibility; current credit zero'},
 {'id':'QUALIFIED_ENTRY_AND_CONTINUOUS_RSS','status':'UNPROVEN','evidence':[ev_root,ev_loader,ev_plan],
  'proven':'closed loader and explicit entry/proof predicates in frozen sources',
  'missing':'real qualified original creation-handle entry, before-first-instruction sources, independent enforcement/RSS and tail observation'},
 {'id':'COMPLETE_R1_R8','status':'UNPROVEN','evidence':[{'path':str(R/'R56_NAMED_RECEIPT_V3_STATIC_COST_AUDIT_V1'/'actual.json')}],
  'proven':'conditional request components and fixed PE buffer layout; clear accounting gaps',
  'missing':'all-owner normal/failure requested capacity, API units, buffers/peaks, payload/evidence and timeout custody; eight formal values remain null'},
 {'id':'ACTUAL_NATIVE_JOB_QUALIFICATION','status':'NOT_RUN','evidence':[ev_plan],
  'proven':'formal starts 0 and remaining 1 preserved',
  'missing':'all predispatch gates then one actual P/H/L/W+R/O/I qualification with original identities, returns, EOF and cleanup'},
 {'id':'R56_ONE_SUITE_14_TEMPLATES_20_VARIANTS','status':'NOT_RUN','evidence':[ev_h,ev_l],
  'proven':'frozen 14/20 ordered definitions; 17 local variants previously passed only in component scope',
  'missing':'one genuine full 20-variant run, 37 faults/66 callbacks, independent witness/artifact/return/EOF observations and source/resource binding'},
 {'id':'ORIGINAL_28_TESTS_54_VARIANTS','status':'NOT_RUN','evidence':[ev_binding],
  'proven':'frozen Driver after R51, 28 IDs/54 variants preserved; one-constant supervisor binding candidate',
  'missing':'new wrapper/source hashes in actual policy/certificates; original gates and real 28/54 execution/results'},
 {'id':'THESIS_LEVEL_REPRODUCIBLE_COMPLETE_EVIDENCE','status':'PARTIAL','evidence':[{'path':str(R/'SOURCE_LOCK.json')}],
  'proven':'many source-bound scoped positives/failures/UNKNOWN records preserved',
  'missing':'complete original-scope actual run set, unified resource/durability scope and final closed acceptance'}]
resource_gaps={
 'R1':'all clocks/control/observation and failure dimensions beyond fixed test injections',
 'R2':'complete source/import/drain/alias-counter/failure request and operation account',
 'R3':'all actor handles, streams, Jobs/processes and actual buffer lifetimes/peaks',
 'R4':'full formal output namespace, created totals and retained failure objects',
 'R5':'independent continuous enforcement for the actual whole process tree',
 'R6':'all-owner cumulative writes including partial/failure/observer records',
 'R7':'complete original lossless normal/failure/coexisting evidence within 2MiB',
 'R8':'authoritative epochs, strict observation/abort/cleanup and unknown-owner custody'}
resources=[]
for row in state['resource_authorizations']:
    assert row['approved_limit'] is None
    resources.append({'resource_id':row['resource_id'],'approved_limit':None,'status':'UNPROVEN',
                      'missing':resource_gaps[row['resource_id']]})
gates=[{'source_owner':'ROOT','required_flag':flag,'current_formal_evidence':'UNPROVEN'} for flag in root_flags]
gates += [{'source_owner':'INNER','required_flag':flag,'current_formal_evidence':'UNPROVEN'} for flag in inner_flags]
record={'schema':'g2-full-objective-acceptance-audit/1','at':datetime.datetime.now().astimezone().isoformat(),
 'objective':state['overall_goal'],'scope_reduced':False,'whole_goal_complete':False,'requirements':requirements,
 'resource_gates':resources,'named_source_proof_flags':gates,'formal_template_future_bindings':future_bindings,
 'expected_R56_variants':variants,'R56_template_count':14,'R56_variant_count':20,
 'current_source_boundary_question':state['current_scope_clarification'],
 'immediate_runtime_action':'one V3 metadata-only diagnostic remains held; answering it does not waive formal Native/resource/Oracle gates',
 'remaining_engineering_owners':['current engineer: sources, formal certificates and complete accounts','researcher: current runtime boundary clarification',
  'actual Windows authority/platform: qualified allowed entry context with retained originals; no automatic Job-boundary workaround'],
 'completed_scope_count':2,'incomplete_scope_count':len(requirements)-2,'scheduler_observed':'active',
 'candidate_runtime_starts_this_audit':0,'formal_native_starts':0,'formal_quota_remaining':1,'V3_metadata_starts':0,'V3_metadata_remaining':1,
 'all_required_gates_met':False,'input_integrity':inputs}
json_path=R/'G2_FULL_OBJECTIVE_ACCEPTANCE_AUDIT_V1.json';write(json_path,(json.dumps(record,indent=2)+'\n').encode())
report='''# V402：原 G2 目标验收索引

完整目标保留：CC02、CC01/CC02 联合容量与来源、实际 Windows Native Job、R56 正式14/20、原28/54及论文级可复核证据。
两项完成范围均已回读实际最终验收及其来源，整体仍未完成。

| 验收对象 | 当前结果 | 证据与边界 |
|---|---|---|
| CC02 合成四阶段 | 冻结范围已完成 | Attempt10 四阶段及自身 R1–R8 PASS；进程重建范围 |
| CC02 正式两案 | 冻结范围已完成 | 实际 CASE_A/B、156 项 PASS；预期资源行拒绝、Approval 正文未读；Native 仍独立 |
| CC01 输入域和四函数 | 局部完成 | 真实 APPROVE、R62 源码保持；B-H/完整运行费用和原静态边界矩阵尚待 |
| 来源保管/恢复 | 局部完成 | 109源正常交接及守卫受控终止局部通过；监督者失效和正式树未闭合 |
| 正式发行者回证 | 待证 | V3 已发布及只读核物，当前真实接收器启动0，正式读取抵扣0 |
| 合格入口和连续 RSS | 待证 | loader 默认关闭；原创建柄、初始化前连续性、独立强制限制与尾部仍需真实资格 |
| 全 R1–R8 | 待证 | 八项正式 approved_limit 均为 null；条件请求差值不能承担整体准入 |
| 原生 Job 资格 | NOT_RUN | 正式启动0、剩余1；P/H/L/W 与 R/O/I 仍需独立验收 |
| R56 正式14/20 | NOT_RUN | 单个 W 顺序20变体；17个局部变体及独立 T13/T14 不能拼成正式批次 |
| 原28/54 | NOT_RUN | 原监督器仍 pin 旧 Driver；新的一常量绑定候选尚未部署及重新绑定证书 |
| 论文级完整闭环 | 局部证据 | 历史正例/失败/UNKNOWN保留；原目标的实际完整运行与联合最终验收尚缺 |

源码中还保留 ROOT 七项和 inner 五项独立证明标志；本索引仅枚举，不把这些12个源码标志
与 R56 Oracle 的原始功能要求混同。当前正式执行模板仍未获资格，其未来 joint_proof 等目标路径没有实物。

本轮修复原28/54的一个来源前置：只在新研究目录候选中把监督器 DRIVER_SHA 改成已冻结的 R51 Driver 摘要，
完整函数/类 AST 及其他字节一致。原监督器、Driver、测试、资源/审批/时限/证据门保持原样。
新候选仍需实际 policy、证书、解释器及未来部署来源绑定，不具当前执行资格。

旧 FINAL_ACCEPTANCE.md 保留历史时间线；本文件和同名 JSON 是本轮按原目标逐项核验的当前索引。
当前运行边界问题未答复，V3 新诊断和正式 Native 均停在启动前。
本轮候选导入/实验启动/测试运行/保护发布/ACL改动/凭据读取均为0，整体完成标记保持false。
'''
md_path=R/'G2_FULL_OBJECTIVE_ACCEPTANCE_AUDIT_V1.md';write(md_path,report.encode())
artifact_paths=[Path(__file__),json_path,md_path,R/'R47_CURRENT_DRIVER_BINDING_STATIC_CANDIDATE_V1.py']
artifact_paths += sorted(p for p in (R/'R47_CURRENT_DRIVER_BINDING_CANDIDATE_V1').iterdir() if p.is_file())
items=[pin(p) for p in artifact_paths]
event={'schema':'g2-full-objective-acceptance-ledger/1','at':record['at'],'scheduler_status_observed':'active',
 'state':'ORIGINAL_SCOPE_AUDITED_INCOMPLETE_SINGLE_BINDING_CANDIDATE_READY','items':items,
 'completed_frozen_subgoals':2,'overall_complete':False,'scope_redefined':False,
 'R47_candidate_sha256':binding['items'][0]['sha256'],'R47_candidate_deployed':False,
 'runtime_scope_question':'PENDING','experimental_starts':0,'formal_Native_starts':0,'formal_Native_remaining':1,
 'R56_14_20':'NOT_RUN','original_28_54':'NOT_RUN'}
snapshots={}
for n,raw in old.items():p=R/('V402_PRE_'+n);write(p,raw);snapshots[n]=pin(p)
key='g2_full_objective_acceptance_audit_v1';assert key not in state and key not in source_lock
state[key]=source_lock[key]=event
state['G2_GOAL_COMPLETED']=False;state['goal_status']='INCOMPLETE'
state['final_acceptance'].update(state='OPEN',all_required_gates_met=False,current_requirements_audit=pin(json_path),current_report=pin(md_path))
state['goal_runtime_bookkeeping']['goal_status_in_thread']='active';state['goal_runtime_bookkeeping']['this_turn']=key
state['phase_reason']='原目标逐项验收索引已更新：CC02两个冻结子域完成，其余来源/容量/资源/入口及正式Native、14/20、28/54仍未完成。一常量监督器绑定候选已静态冻结，未部署。运行边界澄清待答复，V3/Native均0启动、各剩余1。'
state['completed_tasks'].append('V402: original whole-objective audit and single-constant R47 Driver binding candidate; no scope reduction, source replacement, deployment or runtime.')
ns=(json.dumps(state,ensure_ascii=False,indent=2)+'\n').encode()
source_lock['bind_goal_state']={'path':str(R/'GOAL_STATE.json'),'bytes':len(ns),'sha256':sha(ns)}
source_lock['previous_goal_lock_pin']={**snapshots['SOURCE_LOCK.json'],'lifecycle':'IMMUTABLE_V402_PRE_SNAPSHOT'}
nl=(json.dumps(source_lock,ensure_ascii=False,indent=2)+'\n').encode();log=old['EXECUTION_LOG.md']+('\n\n## V402 '+record['at']+'\n\n'+report+'\n').encode()
updates={'GOAL_STATE.json':ns,'SOURCE_LOCK.json':nl,'EXECUTION_LOG.md':log}
for n,raw in updates.items():write(R/('V402_NEXT_'+n),raw)
assert all(sha((R/n).read_bytes())==h for n,h in EXPECTED.items())
for n in updates:os.replace(R/('V402_NEXT_'+n),R/n)
receipt={'state':'COMPLETE','event':key,'old_sha256':EXPECTED,'new_sha256':{n:sha(raw) for n,raw in updates.items()},'snapshots':snapshots,'items':items}
write(R/'G2_FULL_OBJECTIVE_ACCEPTANCE_LEDGER_V1.json',(json.dumps(receipt,indent=2)+'\n').encode())
print(json.dumps({'state':event['state'],'completed_scoped_subgoals':2,'whole_goal_completed':False,
 'new_sha256':receipt['new_sha256'],'formal_native_starts':0,'formal_remaining':1}))
