"""Freeze source-ready status without treating absent site evidence as a run."""
from pathlib import Path
from hashlib import sha256
import json
import os

HERE=Path(__file__).resolve().parent;BASE=HERE.parent
def ref(path):
    raw=path.read_bytes();return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}
def encoded(value):return (json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def new(path,value):
    with path.open('xb') as out:out.write(encoded(value));out.flush();os.fsync(out.fileno())
capture=json.loads((HERE/'console.capture.frozen.v2.json').read_text(encoding='utf-8'))
for key in ('wrapper','management','interop','source_inputs'):
    assert ref(Path(capture[key]['path']))==capture[key]
present={str(path):path.exists() for path in (HERE/'publisher.outer.intent.json',BASE/'G2_NATIVE_FORMAL_ATTEMPT_577',
    BASE/'G2_NATIVE_FORMAL_ATTEMPT_577/management.result.json',Path(capture['protected_witness']))}
acceptance={'schema':'g2-partial-acceptance/1','revision':'V577','predecessor':'V576',
    'state':'PRIVATE_OBSERVER_AND_CURRENT_ISSUER_HOST_SOURCE_READY_SITE_ACTION_PENDING',
    'scheduler_state_observed':'active','goal_complete':False,'formal_native_starts':0,'formal_native_remaining':1,
    'formal_R56':'NOT_RUN','formal_28_54':'NOT_RUN','V3_remaining':0,'Keeper_remaining':0,
    'formal_approved_resources':{f'R{i}':None for i in range(1,9)},
    'source_package':ref(HERE/'package.frozen.v4.json'),'source_capture':ref(HERE/'console.capture.frozen.v2.json'),
    'site_command':ref(HERE/'SITE_COMMAND_V2.md'),'source_scope':ref(HERE/'SCOPE_V4.md'),
    'integrity':ref(HERE/'integrity.preparation.final.json'),
    'evidence_classification':{
        'definitions':ref(HERE/'definitions.control.actual.json'),
        'cold_definitions':ref(HERE/'cold_definitions.v2.actual.json'),
        'actual_owned_flags_and_pipes_plus_simulated_trace_gate':ref(HERE/'stdin_and_frames.actual.json'),
        'SDK_expired_clock_and_simulated_wait_clipping':ref(HERE/'tail_deadline.controls.actual.json')},
    'actual_private_role_evidence_present':present,
    'current_private_observer_starts':'NOT_CONFIRMED_FROM_SITE_EVIDENCE',
    'current_issuer_starts':'NOT_CONFIRMED_FROM_SITE_EVIDENCE',
    'frozen_candidate_maximum':{'observer':1,'issuer':1,'Entry':1,'Entry_resumes':0,'Commit':0,'ROOT_S_P':0,'automatic_retries':0},
    'remaining_hard_gate':'Existing qualified administrator console executes the one frozen candidate and returns actual result; no live process inferred from intent.',
    'independent_work':'Current ROOT failure serializer capacity audit in progress under a separate read-only reviewer; preserve historical gap until proof completes.',
    'review_assurance':'same-family/provisional'}
path=BASE/'G2_V577_PARTIAL_ACCEPTANCE_V1.json';new(path,acceptance)
prior=json.loads((BASE/'G2_V576_PARTIAL_LEDGER_V1.json').read_text(encoding='utf-8'))
names=('GOAL_STATE.json','SOURCE_LOCK.json','EXECUTION_LOG.md');raws={};old={};backups={}
for name in names:
    raw=(BASE/name).read_bytes();raws[name]=raw;old[name]=sha256(raw).hexdigest()
    assert old[name]==prior['new_sha256'][name]
    snapshot=BASE/('V577_PRE_'+name)
    with snapshot.open('xb') as out:out.write(raw)
    backups[name]=ref(snapshot)
summary={'result':ref(path),'state':acceptance['state'],'scheduler_state':'active','goal_complete':False,
    'formal_native_starts':0,'formal_native_remaining':1,'formal_R56':'NOT_RUN','original_28_54_formal':'NOT_RUN',
    'site_command':acceptance['site_command'],'current_actual_full_objective_audit':ref(BASE/'G2_FULL_OBJECTIVE_ACCEPTANCE_AUDIT_V6.json')}
prepared={}
for name in ('GOAL_STATE.json','SOURCE_LOCK.json'):
    value=json.loads(raws[name].decode('utf-8'));value['g2_v577_private_observer_entry_host_preparation']=summary
    if name=='GOAL_STATE.json':value['scheduler_state']='active'
    prepared[name]=encoded(value)
prepared['EXECUTION_LOG.md']=raws['EXECUTION_LOG.md']+('''

### V577 — 当前私有观察者/发行者/挂起Entry受控入口冻结

沿V576实际五件保护代码，新增受信管理端A0来源保管、私有SDK挂起观察者、当前发行者原柄及Entry独立查询交接。候选仅ACK后明确拒绝，Commit/Entry恢复/ROOT/S/P均0，独立最多观察者1/发行者1/Entry1，零重跑；正式额度0/余1保留。V1审阅发现stdin继承、合帧误PASS、虚假EOF，V2修复；V3/V4补共享60/90、清理阶段、等待裁剪、外层120秒及精确R5数量。实际普通控制继承0→1、合帧拒绝/分帧[48,37]；trace和等待注入为明确模型；冷启动只执行定义/导入，未启私有角色。准备态同系列暂定审阅通过，所有旧源码/UNKNOWN保留。现场动作已一次发给管理员，当前未凭intent推断在途进程。完整G4、生产正向链、联合R1–R8/正式两回归仍待，正式资源八项null。限定验收G2_V577_PARTIAL_ACCEPTANCE_V1.json。
''').encode('utf-8')
intent={'revision':'V577','predecessor':'V576','acceptance':ref(path),'previous_sha256':old,'snapshots':backups,
        'new_sha256':{name:sha256(raw).hexdigest() for name,raw in prepared.items()},'state':'PREPARED'}
new(BASE/'G2_V577_PARTIAL_LEDGER_INTENT_V1.json',intent)
for name,raw in prepared.items():
    assert ref(BASE/name)['sha256']==old[name]
    with (BASE/(name+'.V577.staged')).open('xb') as out:out.write(raw);out.flush();os.fsync(out.fileno())
for name in names:os.replace(BASE/(name+'.V577.staged'),BASE/name)
for name in names:assert ref(BASE/name)['sha256']==intent['new_sha256'][name]
intent['state']='COMMITTED';new(BASE/'G2_V577_PARTIAL_LEDGER_V1.json',intent)
print(json.dumps({'state':'COMMITTED','acceptance':ref(path),'ledger':ref(BASE/'G2_V577_PARTIAL_LEDGER_V1.json'),
                  'site_observations':present},ensure_ascii=True))
