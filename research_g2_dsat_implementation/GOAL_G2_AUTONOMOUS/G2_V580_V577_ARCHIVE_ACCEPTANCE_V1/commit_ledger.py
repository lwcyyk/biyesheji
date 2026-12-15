"""Commit source-only cold-verifier readiness; all subject quotas remain unchanged."""
from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE=HERE.parent

def data(value):return (json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def create(path,raw):
    with path.open('xb') as out:
        out.write(raw);out.flush();os.fsync(out.fileno())
def record(path,value):create(path,data(value))
def ref(path):
    raw=path.read_bytes();return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}

def main():
    previous=json.loads((BASE/'G2_V579_PARTIAL_LEDGER_V1.json').read_bytes())
    assert previous['state']=='COMMITTED'
    originals={name:(BASE/name).read_bytes() for name in previous['new_sha256']}
    for name,raw in originals.items():assert sha256(raw).hexdigest()==previous['new_sha256'][name],name
    preparation=json.loads((HERE/'preparation.join.corrected.actual.json').read_bytes())
    verifier=preparation['verifier']
    assert ref(Path(verifier['path']))==verifier
    controls_path=HERE/'controls.simulation.actual.v2.json'
    controls=json.loads(controls_path.read_bytes())
    assert controls['state']=='PASS_DETERMINISTIC_CORRUPTION_CONTROLS' and len(controls['cases'])==12
    assert controls['evaluation_type']=='simulation_only' and controls['actual_V577_evidence_validated'] is False
    review={'schema':'g2-v580-cold-verifier-independent-review/1',
            'reviewer':'/root/g2_v577_private_host_review','scope_verdict':'READY_SCOPED_COLD_ARCHIVE_ACCEPTANCE_V4',
            'review_independence':'same-family','acceptance_status':'provisional',
            'runtime_model_and_effort_independently_attested':False,
            'reviewer_executed_candidates_or_modified_files':False,
            'verifier':verifier,'feedback':ref(HERE/'review.final.md'),
            'defects_fixed':['raw path mismatch publisher.* versus actual host.*',
                            'manager-to-observer result original FileID/length join'],
            'read_file_caps_sum':1212416,'read_EOF_requests_additional':10,
            'SDK_owned_handle_peak_upper':12,'frozen_native_trace_upper':229376,
            'Python_transient_memory_enforced_by_named_bytes':False,
            'formal_G4_and_full_R1_R8':'OPEN','actual_V577_acceptance_executed':False}
    review_path=HERE/'integrity.readiness.final.json';record(review_path,review)
    trace=BASE/'.aris/traces/experiment-audit/2026-12-05_run01';trace.mkdir(exist_ok=False)
    create(trace/'review.final.md',(HERE/'review.final.md').read_bytes())
    record(trace/'route.json',{'skill':'experiment-audit','review_task':review['reviewer'],
           'route':'followup to previously fresh native reviewer; project reviewer config absent; canonical helper unavailable',
           'requested_model':'gpt-6-astra','requested_reasoning':'ultra',
           'runtime_identity_independently_attested':False,'review_independence':'same-family',
           'acceptance_status':'provisional','typed_result':ref(review_path),
           'trace_note':'Technical final feedback transcribed; original native messages and incremental replies retained in agent thread.'})
    checks=[BASE/'G2_V577_PRIVATE_OBSERVER_ENTRY_HOST_V1/publisher.outer.intent.json',
            BASE/'G2_NATIVE_FORMAL_ATTEMPT_577',Path(r'D:\G2-CC02-FormalHostCode-V1\g2_private_observer_entry_v577.exit.json')]
    site={str(path):path.exists() for path in checks}
    acceptance={'schema':'g2-partial-acceptance/1','revision':'V580','predecessor':'V579',
                'state':'V577_COLD_ARCHIVE_ACCEPTANCE_READY_WITH_TWO_SOURCE_GATE_REPAIRS_SITE_EVIDENCE_PENDING',
                'scheduler_state_observed':'active','goal_complete':False,
                'formal_native_starts':0,'formal_native_remaining':1,'formal_R56':'NOT_RUN','formal_28_54':'NOT_RUN',
                'V3_remaining':0,'Keeper_remaining':0,
                'formal_approved_resources':{f'R{i}':None for i in range(1,9)},
                'readonly_verifier':verifier,'helper':ref(HERE/'archive_checks_v2.py'),
                'scope':ref(HERE/'SCOPE.md'),'independent_source_review':ref(review_path),
                'deterministic_controls':ref(controls_path),'control_evaluation_type':'simulation_only',
                'actual_V577_acceptance_executed':False,'candidate_source_or_environment_changes':0,
                'candidate_process_starts':0,'site_action_status':site,
                'full_G4_B_H_and_R1_R8':'OPEN','review_assurance':'same-family/provisional',
                'historical_UNKNOWN_and_used_quotas':'PRESERVED'}
    acceptance_path=BASE/'G2_V580_PARTIAL_ACCEPTANCE_V1.json';record(acceptance_path,acceptance)
    prior_audit=BASE/'G2_FULL_OBJECTIVE_ACCEPTANCE_AUDIT_V8.json'
    audit=json.loads(prior_audit.read_bytes());audit['schema']='g2-full-objective-acceptance-audit/9'
    audit['previous_audit']=ref(prior_audit);audit['current_V580']=ref(acceptance_path)
    audit['current_private_host_cold_acceptance']={'verifier':verifier,'state':'SOURCE_READY_ACTUAL_PENDING',
                                                'Entry_own_EOF':'OUTSIDE_NEVER_RESUMED_REFUSAL_SCOPE',
                                                'full_G4_B_H_R1_R8':'OPEN'}
    audit_path=BASE/'G2_FULL_OBJECTIVE_ACCEPTANCE_AUDIT_V9.json';record(audit_path,audit)
    create(BASE/'G2_FULL_OBJECTIVE_ACCEPTANCE_AUDIT_V9.md',(
        '# 原目标验收 V580\n\n沿用V8完整需求和全部历史原字节。新增冷读验收器准备态：'
        '修正真实host双流路径，并将管理端观察者结果的原始File ID、长度和SHA关联闭合。'
        '12项判定控制为simulation_only；真实V577现场回证仍待。\n\n'
        '源码审阅同系列暂定。Entry从未恢复的自身EOF、完整G4/B–H、所有角色R1–R8、'
        'Python临时分配、bootstrap和记录后缀仍按各自范围待验。正式资源八项null。\n\n'
        'Native启动0／余1，两套正式回归待，V3／Keeper余0，Goal active且INCOMPLETE。逐项见同名JSON。\n'
    ).encode('utf-8'))
    entry={'result':ref(acceptance_path),'state':acceptance['state'],'scheduler_state':'active',
           'goal_complete':False,'formal_native_starts':0,'formal_native_remaining':1,
           'formal_R56':'NOT_RUN','original_28_54_formal':'NOT_RUN','current_full_objective_audit':ref(audit_path)}
    key='g2_v580_v577_readonly_archive_acceptance_source_ready'
    goal=json.loads(originals['GOAL_STATE.json']);lock=json.loads(originals['SOURCE_LOCK.json'])
    assert key not in goal and key not in lock
    goal[key]=deepcopy(entry);lock[key]=deepcopy(entry)
    goal['scheduler_state']='active'
    goal['phase_reason']=('V580：V577冷读验收器补齐实际host双流路径及原始观察者结果FileID/长度关联，'
                          '12项内存判定控制通过，simulation_only；源码审阅同系列暂定。'
                          'V577现场回证待，完整G4/B–H/联合R1–R8开放，Native0/余1，Goal active。')
    log=originals['EXECUTION_LOG.md']+(
        '\n\n### V580 — V577独立归档验收器修复与准备\n\n'
        '独立源码审阅发现旧验收器publisher双流路径与冻结wrapper实际host双流不符，'
        '以及观察者结果只核SHA、未关联原FileID与长度。仅新增派生V4修复，冻结管理端/driver/wrapper/保护代码保持。'
        'V4共16422字节，SHAfbd356e7580151333038217292c36b6105c201737827b6730e832f89253116bc。'
        '扩展原始双流与实时EOF封存记录、独立trace/两控制读取、跨主体同PID/出生/映像/终态关联；'
        'Entry自身EOF仍范围外。12项纯内存控制通过，明确simulation_only，实际冷读未执行。'
        '十文件读容量1212416+十EOF+metadata、SDK owned峰12可容纳显式门；Python临时分配、bootstrap/记录后缀'
        '与全主体R1–R8继续开放，同系列暂定。V577现场回证待，候选启动0，Native0/余1，两正式回归待，'
        'V3/Keeper余0，旧UNKNOWN保留，Goal active。验收G2_V580_PARTIAL_ACCEPTANCE_V1.json。\n'
    ).encode('utf-8')
    bodies={'GOAL_STATE.json':data(goal),'SOURCE_LOCK.json':data(lock),'EXECUTION_LOG.md':log}
    snapshots={};stages={}
    for name,raw in originals.items():
        snapshot=BASE/('V580_PRE_'+name);create(snapshot,raw);snapshots[name]=ref(snapshot)
        stage=BASE/(name+'.v580.stage');create(stage,bodies[name]);stages[name]=stage
    intent={'revision':'V580','predecessor':'V579','acceptance':ref(acceptance_path),
            'previous_sha256':previous['new_sha256'],'snapshots':snapshots,
            'new_sha256':{name:sha256(raw).hexdigest() for name,raw in bodies.items()},'state':'STAGED'}
    record(BASE/'G2_V580_PARTIAL_LEDGER_INTENT_V1.json',intent)
    for name,raw in originals.items():assert (BASE/name).read_bytes()==raw,name
    for name,stage in stages.items():os.replace(stage,BASE/name)
    for name,digest in intent['new_sha256'].items():assert ref(BASE/name)['sha256']==digest,name
    intent['state']='COMMITTED';record(BASE/'G2_V580_PARTIAL_LEDGER_V1.json',intent)
    print(json.dumps({'revision':'V580','state':'COMMITTED','formal_native_starts':0,'formal_native_remaining':1,
                      'actual_V577_acceptance_executed':False,'site_action_status':site}))

if __name__=='__main__':main()
