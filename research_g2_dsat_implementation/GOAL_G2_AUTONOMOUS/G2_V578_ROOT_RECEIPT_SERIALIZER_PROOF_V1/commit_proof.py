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
bound=json.loads((HERE/'bound.actual.json').read_text(encoding='utf-8'))
assert bound['current_body_upper']==128513 and bound['body_margin']==2559 and bound['source_or_cap_changes']==0
pending={str(path):path.exists() for path in (
    BASE/'G2_V577_PRIVATE_OBSERVER_ENTRY_HOST_V1/publisher.outer.intent.json',
    BASE/'G2_NATIVE_FORMAL_ATTEMPT_577/management.result.json',
    Path(r'D:\G2-CC02-FormalHostCode-V1\g2_private_observer_entry_v577.exit.json'))}
acceptance={'schema':'g2-partial-acceptance/1','revision':'V578','predecessor':'V577',
    'state':'CURRENT_ROOT_BODY_SERIALIZER_STATIC_CAPACITY_CLOSED_SITE_CANDIDATE_PENDING',
    'scheduler_state_observed':'active','goal_complete':False,
    'formal_native_starts':0,'formal_native_remaining':1,'formal_R56':'NOT_RUN','formal_28_54':'NOT_RUN',
    'V3_remaining':0,'Keeper_remaining':0,'formal_approved_resources':{f'R{i}':None for i in range(1,9)},
    'serializer_bound':ref(HERE/'bound.actual.json'),'source_proof':ref(HERE/'PROOF.md'),
    'deterministic_checker':ref(HERE/'check_bound.py'),'independent_review':ref(HERE/'integrity.bound.review.json'),
    'selected_scope':{'production_root_report_body_upper':128513,'body_cap':131072,'remaining':2559,
                     'scope':'source-derived formatter body only; no source/cap change'},
    'historical_scope_preserved':{'synthetic160_slot_upper':142113,'difference':11041,'actual_overrun':'UNKNOWN'},
    'full_R7_failure_publish_tail':'OPEN_UNKNOWN','complete_R1_R8':'OPEN',
    'site_action_status':pending,
    'site_action':'existing qualified30756 console executes one frozen V577 candidate; no experiment inferred running without an original handle',
    'next_runtime_source':ref(BASE/'G2_V577_PRIVATE_OBSERVER_ENTRY_HOST_V1/console.capture.frozen.v2.json'),
    'review_assurance':'same-family/provisional'}
acceptance_path=BASE/'G2_V578_PARTIAL_ACCEPTANCE_V1.json';new(acceptance_path,acceptance)
audit=json.loads((BASE/'G2_FULL_OBJECTIVE_ACCEPTANCE_AUDIT_V6.json').read_text(encoding='utf-8'))
audit.update(schema='g2-full-objective-acceptance-audit/7',previous_audit=ref(BASE/'G2_FULL_OBJECTIVE_ACCEPTANCE_AUDIT_V6.json'),
             current_V578=ref(acceptance_path),current_private_host_preparation=ref(BASE/'G2_V577_PARTIAL_ACCEPTANCE_V1.json'))
for row in audit['requirements']:
    if row['id']=='COMPLETE_R1_R8':
        row['current_facts']['R7']['current_selected_body_static_proof']={
            'evidence':ref(HERE/'bound.actual.json'),'upper':128513,'cap':131072,'margin':2559,
            'body_formatter':'CLOSED_SOURCE_ONLY','publish_failure_tail_lifetime':'OPEN_UNKNOWN'}
new(BASE/'G2_FULL_OBJECTIVE_ACCEPTANCE_AUDIT_V7.json',audit)
prior=json.loads((BASE/'G2_V577_PARTIAL_LEDGER_V1.json').read_text(encoding='utf-8'))
names=('GOAL_STATE.json','SOURCE_LOCK.json','EXECUTION_LOG.md');raws={};old={};snapshots={}
for name in names:
    raw=(BASE/name).read_bytes();raws[name]=raw;old[name]=sha256(raw).hexdigest()
    assert old[name]==prior['new_sha256'][name]
    path=BASE/('V578_PRE_'+name)
    with path.open('xb') as out:out.write(raw)
    snapshots[name]=ref(path)
summary={'result':ref(acceptance_path),'state':acceptance['state'],'scheduler_state':'active','goal_complete':False,
    'formal_native_starts':0,'formal_native_remaining':1,'formal_R56':'NOT_RUN','original_28_54_formal':'NOT_RUN',
    'current_full_objective_audit':ref(BASE/'G2_FULL_OBJECTIVE_ACCEPTANCE_AUDIT_V7.json')}
prepared={}
for name in ('GOAL_STATE.json','SOURCE_LOCK.json'):
    value=json.loads(raws[name].decode('utf-8'));value['g2_v578_current_root_body_capacity_static_proof']=summary
    if name=='GOAL_STATE.json':value['scheduler_state']='active'
    prepared[name]=encoded(value)
prepared['EXECUTION_LOG.md']=raws['EXECUTION_LOG.md']+('''

### V578 — 当前ROOT正文序列化容量静态闭合

独立只读审阅确认旧差11041来自人工160槽样本，不是实际可达超限。当前ROOT配置前即64，配置<=64且失败恢复，关闭槽复用/新开和双柄配额预留；当前root_report前704轨迹和18backing。阶段化路径与当前Entry固定1–6位目录/keeper文件名，JSON含引号最宽140；早期失败与后期capture成功分别覆盖。保守公式139805−96×143+601+82+1625+128=128513，cap131072余2559；后期ACK779由capture-phase8199余量覆盖，原始源码及cap均不改。checker源摘要/路径/算术通过（首次等式把含引号140与内容138混用，修正为上界后通过，非ROOT运行）。静态正文容量闭合；历史160槽142113/差11041/实际UNKNOWN保留，发布/deferred失败、尾部资源/原柄/UNKNOWN生命周期及全R1–R8仍开放。V577冻结候选待真实管理员动作，未据文件意图声称在途；Native0/余1、两正式回归待，Goal服务active。验收G2_V578_PARTIAL_ACCEPTANCE_V1.json。
''').encode('utf-8')
intent={'revision':'V578','predecessor':'V577','acceptance':ref(acceptance_path),'previous_sha256':old,'snapshots':snapshots,
        'new_sha256':{name:sha256(raw).hexdigest() for name,raw in prepared.items()},'state':'PREPARED'}
new(BASE/'G2_V578_PARTIAL_LEDGER_INTENT_V1.json',intent)
for name,raw in prepared.items():
    assert ref(BASE/name)['sha256']==old[name]
    with (BASE/(name+'.V578.staged')).open('xb') as out:out.write(raw);out.flush();os.fsync(out.fileno())
for name in names:os.replace(BASE/(name+'.V578.staged'),BASE/name)
for name in names:assert ref(BASE/name)['sha256']==intent['new_sha256'][name]
intent['state']='COMMITTED';new(BASE/'G2_V578_PARTIAL_LEDGER_V1.json',intent)
print(json.dumps({'state':'COMMITTED','acceptance':ref(acceptance_path),'ledger':ref(BASE/'G2_V578_PARTIAL_LEDGER_V1.json'),
                  'site_observations':pending},ensure_ascii=True))
