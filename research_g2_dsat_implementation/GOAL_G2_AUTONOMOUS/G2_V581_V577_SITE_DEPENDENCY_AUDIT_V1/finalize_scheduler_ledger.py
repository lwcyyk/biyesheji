"""Synchronize an actual blocked-service receipt; bookkeeping only."""
from copy import deepcopy
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
def encode(value):return (json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def create(path,raw):
    with path.open('xb') as out:out.write(raw);out.flush();os.fsync(out.fileno())
def record(path,value):create(path,encode(value))
def ref(path):
    raw=path.read_bytes();return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}

assert len(sys.argv)==2
service=json.loads(sys.argv[1])
assert service['goal']['status']=='blocked','ACTUAL_BLOCKED_SERVICE_RECEIPT_REQUIRED'
service_path=BASE/'G2_V581_GOAL_SERVICE_BLOCKED_RESULT_V1.json';record(service_path,service)
previous=json.loads((BASE/'G2_V580_PARTIAL_LEDGER_V1.json').read_bytes())
assert previous['state']=='COMMITTED'
originals={name:(BASE/name).read_bytes() for name in previous['new_sha256']}
for name,raw in originals.items():assert sha256(raw).hexdigest()==previous['new_sha256'][name],name
audit_path=BASE/'G2_V581_SITE_DEPENDENCY_BLOCKED_AUDIT_V1.json'
audit=json.loads(audit_path.read_bytes());assert audit['consecutive_goal_turn_recurrence_count']>=3
acceptance={'schema':'g2-partial-acceptance/1','revision':'V581','predecessor':'V580',
            'state':'SITE_DEPENDENCY_BLOCKED_CONFIRMED','scheduler_state_observed':'blocked',
            'scheduler_service':ref(service_path),'audit':ref(audit_path),
            'goal_complete':False,'scope_reduced':False,'formal_native_starts':0,'formal_native_remaining':1,
            'formal_R56':'NOT_RUN','formal_28_54':'NOT_RUN','V3_remaining':0,'Keeper_remaining':0,
            'site_action_status':audit['current_site_action_status'],
            'candidate_role_confirmed_live_now':False,'candidate_roles_started_by_this_audit':0,
            'historical_UNKNOWN_and_used_quotas':'PRESERVED',
            'full_objective_audit':audit['full_objective_evidence']}
acceptance_path=BASE/'G2_V581_PARTIAL_ACCEPTANCE_V1.json';record(acceptance_path,acceptance)
entry={'result':ref(acceptance_path),'state':acceptance['state'],'scheduler_state':'blocked',
       'goal_complete':False,'formal_native_starts':0,'formal_native_remaining':1,
       'formal_R56':'NOT_RUN','original_28_54_formal':'NOT_RUN',
       'current_full_objective_audit':audit['full_objective_evidence']}
key='g2_v581_v577_site_dependency_blocked_verified'
goal=json.loads(originals['GOAL_STATE.json']);lock=json.loads(originals['SOURCE_LOCK.json'])
assert key not in goal and key not in lock
goal[key]=deepcopy(entry);lock[key]=deepcopy(entry);goal['scheduler_state']='blocked'
goal['phase_reason']=('V581：原30756控制台实际句柄/映像/出生/提升主令牌/Job外复核通过；'
                      '当前工具未提升且在Job内。V579/V580及本轮三轮缺V577现场回证，'
                      '独立准备已完成，当前依赖原控制台执行冻结单次候选命令。'
                      'Goal服务已blocked，完整目标保留，Native0/余1，两正式回归待，旧UNKNOWN保留。')
log=originals['EXECUTION_LOG.md']+(
    '\n\n### V581 — V577现场入口依赖blocked登记\n\n'
    '实际SDK只读原柄确认管理员控制台30756/出生134406621264898708、系统Windows PowerShell映像、'
    'primary/elevated/Job外，前后实例一致，句柄关闭。当前工具Python15560未提升且Job内。'
    'V579、V580及本轮均缺V577外层intent、候选目录和保护退出回证；当前无已确认活体候选原柄，'
    '本轮属于只读准入复核，未视作实验等待。独立正文/后缀与冷读验收准备已完成；'
    '同一现场依赖满足连续三轮门，Goal服务实际返回blocked。'
    '下一步由Windows管理方在原30756控制台执行已冻结V577命令一次；只覆盖候选拒绝，Commit/Entry恢复/ROOT/S/P为0。'
    '正式Native启动0/余1，两正式回归待，V3/Keeper余0，完整原目标及全部历史UNKNOWN保留。'
    '审计G2_V581_SITE_DEPENDENCY_BLOCKED_AUDIT_V1.json，服务回证G2_V581_GOAL_SERVICE_BLOCKED_RESULT_V1.json。\n'
).encode('utf-8')
bodies={'GOAL_STATE.json':encode(goal),'SOURCE_LOCK.json':encode(lock),'EXECUTION_LOG.md':log}
snapshots={};stages={}
for name,raw in originals.items():
    path=BASE/('V581_PRE_'+name);create(path,raw);snapshots[name]=ref(path)
    stage=BASE/(name+'.v581.stage');create(stage,bodies[name]);stages[name]=stage
intent={'revision':'V581','predecessor':'V580','acceptance':ref(acceptance_path),
        'previous_sha256':previous['new_sha256'],'snapshots':snapshots,
        'new_sha256':{name:sha256(raw).hexdigest() for name,raw in bodies.items()},'state':'STAGED'}
record(BASE/'G2_V581_PARTIAL_LEDGER_INTENT_V1.json',intent)
for name,raw in originals.items():assert (BASE/name).read_bytes()==raw,name
for name,stage in stages.items():os.replace(stage,BASE/name)
for name,digest in intent['new_sha256'].items():assert ref(BASE/name)['sha256']==digest,name
intent['state']='COMMITTED';record(BASE/'G2_V581_PARTIAL_LEDGER_V1.json',intent)
print(json.dumps({'revision':'V581','state':'COMMITTED','scheduler_state':'blocked',
                  'formal_native_starts':0,'formal_native_remaining':1}))
