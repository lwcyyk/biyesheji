"""Append V574 while preserving pre-change main-ledger bytes and histories."""
from pathlib import Path
from hashlib import sha256
import json
import os
import struct

HERE=Path(__file__).resolve().parent
BASE=HERE.parent

def ref(path):
    raw=path.read_bytes();return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}
def encoded(value):return (json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def new_json(path,value):
    with path.open('xb') as out:out.write(encoded(value));out.flush();os.fsync(out.fileno())

manifest=HERE/'frozen.v5.manifest.json'
manifest_value=json.loads(manifest.read_text(encoding='utf-8'))
for row in manifest_value['files']:
    assert ref(Path(row['path']))==row,'FROZEN_SOURCE_CHANGED'
review=HERE/'integrity.review.final.json'
assert review.exists(),'FINAL_SCOPED_REVIEW_MISSING'
binary=HERE/'FROZEN_V5/ISSUER/g2_native_source_issuer_v572.exe'
image=binary.read_bytes();pe=struct.unpack_from('<I',image,0x3c)[0]
extent=struct.unpack_from('<I',image,pe+24+56)[0]
acceptance={
    'schema':'g2-partial-acceptance/1','revision':'V574','predecessor':'V573',
    'scheduler_state_observed':'active','state':'LIVE_ISSUER_CONTROLLER_SOURCE_AND_SCOPED_FIXTURE_PROGRESS',
    'goal_complete':False,'formal_native_starts':0,'formal_native_remaining':1,
    'formal_R56':'NOT_RUN','formal_28_54':'NOT_RUN','V3_remaining':0,'Keeper_remaining':0,
    'formal_approved_resources':{f'R{i}':None for i in range(1,9)},
    'current_snapshot':ref(manifest),'current_issuer':ref(binary),
    'current_observer_source':ref(HERE/'FROZEN_V5/independent_observer.py'),
    'normal_fixture':ref(HERE/'CONTROL/normal/observer.actual.json'),
    'normal_native_stdout':ref(HERE/'CONTROL/normal/controller.stdout.raw'),
    'normal_classification':'Native shared controller PASS; outer terminal-image query UNKNOWN_NO_RETRY retained. Input allowance0.',
    'refusal_fixture':ref(HERE/'CONTROL/refusal/observer.actual.json'),
    'refusal_classification':'PASS ordinary original query/adoption, source rejection, write0/resume0, exit92 and dual EOF. Input allowance0.',
    'failure_return_model':ref(HERE/'MODEL_V2/model.actual.json'),
    'model_scope':'SIMULATION_ONLY; real unknown child stops0. Original failed unreset-context model remains.',
    'system_python_readback':ref(HERE/'system_python_source.v2.actual.json'),
    'system_python_scope':'ordinary read-only file/namespace source window; excludes complete live interpreter module/initialization closure',
    'delta_account_predecessor_snapshot':ref(HERE/'delta.account.actual.json'),
    'compiled_layout_predecessor':ref(HERE/'layout.actual.json'),
    'final_binary_delta_from_preparation':len(image)-198656,'final_PE_image_extent':extent,
    'formal_resource_account_scope':'All-owner normal/first-failure/UNKNOWN R1-R8 OPEN. Candidate enforcement ceilings are source limits, not formal approvals.',
    'R7_failure_proof_gap_bytes':11041,'R7_actual_overrun':'UNKNOWN',
    'new_protected_publications':0,'new_privileged_role_runs':0,
    'integrity_review':ref(review),'assurance':'same-family/provisional; exact independent model/effort not attested',
    'current_console_readonly_observation':{'pid':30756,'created':'134406621264898708',
        'image':None,'image_issue':'not returned by current tool token','fresh_job_token_qualification':'PENDING'},
    'remaining_work':[
        'Current-build complete observer/runtime source closure and protected publication/readback; qualified site launcher.',
        'Current production COMMIT/START and direct S branch normal/first-failure/UNKNOWN evidence, within independent controlled allowances.',
        'CC01/CC02 B-H plus every-owner resource values, tail/final record and failure retention; concrete formal resource decision.',
        'Reserved formal Native attempt, formal R56 14/20, original28/54, evidence-limited thesis acceptance.'
    ],'report':ref(HERE/'ACCEPTANCE.md')}
acceptance_path=BASE/'G2_V574_PARTIAL_ACCEPTANCE_V1.json'
new_json(acceptance_path,acceptance)
audit=json.loads((BASE/'G2_FULL_OBJECTIVE_ACCEPTANCE_AUDIT_V4.json').read_text(encoding='utf-8'))
audit.update(schema='g2-full-objective-acceptance-audit/5',scheduler_service_observed='active',
             work_mode='Resumed existing Goal; authorized engineering and scoped controlled/readonly evidence.',
             previous_audit=ref(BASE/'G2_FULL_OBJECTIVE_ACCEPTANCE_AUDIT_V4.json'),
             current_source_static=ref(manifest),current_observer_source=acceptance['current_observer_source'],
             observer_source_scope='V5 source only; complete protected observer not run.',
             current_V574=ref(acceptance_path),integrity_review_followup=ref(review))
for row in audit['requirements']:
    if row['id']=='FORMAL_ISSUER_RECEIPT':
        row['current_facts'].update(current_live_controller_source=ref(manifest),
            scoped_normal='native PASS / independent outer UNKNOWN preserved',scoped_first_refusal='PASS ordinary fixture',
            remaining='Current protected production execution, full continuous authority/source window and joint budgets.')
    if row['id']=='COMPLETE_R1_R8':row['current_facts']['V574_scoped_delta']=ref(acceptance_path)
    if row['id']=='ACTUAL_NATIVE_JOB_QUALIFICATION':
        old=row['current_facts']['current_code_candidates']['ISSUER']
        row['current_facts']['current_code_candidates']['ISSUER']={
            'image':ref(binary),'old_image':old['image'],'file_bytes_delta':len(image)-old['image']['bytes'],
            'PE_extent':extent,'source_scope':'V574 live controller source only; candidate not protected/published/executed'}
new_json(BASE/'G2_FULL_OBJECTIVE_ACCEPTANCE_AUDIT_V5.json',audit)
report=(BASE/'G2_FULL_OBJECTIVE_ACCEPTANCE_AUDIT_V4.md').read_text(encoding='utf-8')
report+='\nV574：Goal服务已恢复active。当前完整发行者控制器及独立观察器为V5冻结候选；普通共享控制器正常内层通过、外层UNKNOWN保留，首次拒绝独立PASS；异常返回为明确模拟。系统Python来源窗口只读PASS。新保护发布与特权角色运行均0，所有正式资源、全链与回归验收继续开放。参见G2_V574_PARTIAL_ACCEPTANCE_V1.json。\n'
with (BASE/'G2_FULL_OBJECTIVE_ACCEPTANCE_AUDIT_V5.md').open('x',encoding='utf-8',newline='\n') as out:out.write(report)
prior=json.loads((BASE/'G2_V573_PARTIAL_LEDGER_V1.json').read_text(encoding='utf-8'))
names=('GOAL_STATE.json','SOURCE_LOCK.json','EXECUTION_LOG.md')
previous={};snapshots={};raws={}
for name in names:
    raw=(BASE/name).read_bytes();raws[name]=raw;previous[name]=sha256(raw).hexdigest()
    assert previous[name]==prior['new_sha256'][name],'PREDECESSOR_OR_CONCURRENT_CHANGE'
    path=BASE/('V574_PRE_'+name)
    with path.open('xb') as out:out.write(raw)
    snapshots[name]=ref(path)
summary={'result':ref(acceptance_path),'state':acceptance['state'],'scheduler_state':'active',
    'goal_complete':False,'formal_native_starts':0,'formal_native_remaining':1,
    'formal_R56':'NOT_RUN','original_28_54_formal':'NOT_RUN',
    'current_snapshot':ref(manifest),'new_privileged_role_runs':0,'new_protected_publications':0,
    'current_full_objective_audit':ref(BASE/'G2_FULL_OBJECTIVE_ACCEPTANCE_AUDIT_V5.json')}
prepared={}
goal=json.loads(raws['GOAL_STATE.json'].decode('utf-8'))
goal['scheduler_state']='active'
goal['g2_v574_live_controller_source_and_scoped_evidence']=summary
prepared['GOAL_STATE.json']=encoded(goal)
lock=json.loads(raws['SOURCE_LOCK.json'].decode('utf-8'))
lock['g2_v574_live_controller_source_and_scoped_evidence']=summary
prepared['SOURCE_LOCK.json']=encoded(lock)
prepared['EXECUTION_LOG.md']=raws['EXECUTION_LOG.md']+('''

### V574 — 实际发行者控制器后继与保管缺陷修正

Goal服务active，历史blocked记录保留。V567来源准备范围复用。新增共享Entry原柄控制器，普通正常输入内层PASS（Entry退出0、ROOT原柄接收、262607/50字节双流与EOF），外层终态映像查询失败保持UNKNOWN_NO_RETRY，零重跑。独立首次来源冲突PASS：计划写0、恢复0、一次处置、退出92、双EOF/原柄关闭。具名selected工作/收尾为587/50及260/57，direct另11/2及11/0，CRT/所有角色全账仍待。V2头修正未确认创建与停止失败的原柄释放，两项停止模型及FALSE PI模型通过，明确simulation_only。源码审阅补齐时间合同、尾窗EOF/实例刷新、sticky封存、trace前缀SHA/独立读回和观察者映像来源，所有旧快照保留。最终V5发行者236544字节，SHA9f63a723f44cf37c59b8c628e6dcafc954b264b11761cc4f3bdde1ec5756636a，编译/W4 /WX通过。系统Python314及三个父链只读来源窗口PASS；初次TrustedInstaller owner过严拒绝的UNKNOWN保留。新保护发布和特权角色运行均0，正式资源8项null，R7证明差11041/实际UNKNOWN，Native0/余1，正式R56及原28/54待。限定验收G2_V574_PARTIAL_ACCEPTANCE_V1.json。
''').encode('utf-8')
intent={'revision':'V574','predecessor':'V573','acceptance':ref(acceptance_path),'previous_sha256':previous,
        'snapshots':snapshots,'new_sha256':{name:sha256(raw).hexdigest() for name,raw in prepared.items()},'state':'PREPARED'}
new_json(BASE/'G2_V574_PARTIAL_LEDGER_INTENT_V1.json',intent)
for name,raw in prepared.items():
    assert sha256((BASE/name).read_bytes()).hexdigest()==previous[name],'CONCURRENT_CHANGE'
    path=BASE/(name+'.V574.staged')
    with path.open('xb') as out:out.write(raw);out.flush();os.fsync(out.fileno())
for name in names:os.replace(BASE/(name+'.V574.staged'),BASE/name)
for name in names:assert ref(BASE/name)['sha256']==intent['new_sha256'][name],'COMMIT_READBACK'
intent['state']='COMMITTED';new_json(BASE/'G2_V574_PARTIAL_LEDGER_V1.json',intent)
print(json.dumps({'state':'COMMITTED','ledger':ref(BASE/'G2_V574_PARTIAL_LEDGER_V1.json'),
                  'acceptance':ref(acceptance_path)},ensure_ascii=True))
