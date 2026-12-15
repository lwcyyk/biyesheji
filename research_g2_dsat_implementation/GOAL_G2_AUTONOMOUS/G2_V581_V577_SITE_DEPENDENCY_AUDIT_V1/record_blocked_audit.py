"""Record the verified external dispatch dependency; no experiment dispatch."""
from hashlib import sha256
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
BASE=HERE.parent

def ref(path):
    raw=path.read_bytes();return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}
def record(path,value):
    with path.open('x',encoding='utf-8',newline='\n') as out:
        json.dump(value,out,ensure_ascii=False,indent=2);out.write('\n')

console=json.loads((HERE/'console.readonly.actual.json').read_bytes())
tool=json.loads((HERE/'tool.readonly.actual.json').read_bytes())
assert console['state']=='PASS_BOUND_EXISTING_ADMIN_CONSOLE' and console['SDK_live_handles_zero']
assert tool['outside_job_elevated_entry_qualified'] is False and tool['SDK_live_handles_zero']
prior=[]
for version in (579,580):
    path=BASE/f'G2_V{version}_PARTIAL_ACCEPTANCE_V1.json'
    item=json.loads(path.read_bytes())
    assert item['site_action_status'] and not any(item['site_action_status'].values())
    prior.append({'revision':f'V{version}','evidence':ref(path),
                  'site_action_status':item['site_action_status'],'turn_classification':'progress_in_independent_preparation'})
checks=[BASE/'G2_V577_PRIVATE_OBSERVER_ENTRY_HOST_V1/publisher.outer.intent.json',
        BASE/'G2_NATIVE_FORMAL_ATTEMPT_577',
        Path(r'D:\G2-CC02-FormalHostCode-V1\g2_private_observer_entry_v577.exit.json')]
present={str(path):path.exists() for path in checks}
assert not any(present.values()),'NEW_SITE_EVIDENCE_REQUIRES_INSPECTION_BEFORE_BLOCKING'
audit={'schema':'g2-v581-v577-site-dependency-blocked-audit/1',
       'state':'BLOCKED_AUDIT_THRESHOLD_MET_AWAIT_SERVICE_UPDATE',
       'scheduler_state_before_update':'active','goal_complete':False,'scope_reduced':False,
       'previous_goal_turn_classification':'progress: V580 corrected and reviewed independent archive verifier',
       'current_turn_classification':'readonly host/gate revalidation; execution dependency remains',
       'verified_wait':False,'candidate_role_confirmed_live_now':False,
       'blocker_key':'V577_FROZEN_ENTRY_REQUIRES_ORIGINAL_EXISTING_ADMIN_CONSOLE_ACTION',
       'consecutive_goal_turn_recurrence_count':3,'previous_turn_evidence':prior,
       'current_site_action_status':present,
       'existing_qualified_console':ref(HERE/'console.readonly.actual.json'),
       'current_tool_authority':ref(HERE/'tool.readonly.actual.json'),
       'safe_independent_preparation_completed':[
           {'scope':'current ROOT body capacity and finite publication cleanup source pricing',
            'evidence':ref(BASE/'G2_V579_PARTIAL_ACCEPTANCE_V1.json')},
           {'scope':'cold archive verifier raw paths/original FileID joins and simulation controls',
            'evidence':ref(BASE/'G2_V580_PARTIAL_ACCEPTANCE_V1.json')}],
       'next_required_actor':'Windows管理方在已核验的PID30756管理员控制台执行已冻结V577命令一次',
       'next_required_action':ref(BASE/'G2_V577_PRIVATE_OBSERVER_ENTRY_HOST_V1/SITE_COMMAND_V2.md'),
       'minimal_reply':'V577_PRIVATE_HOST_TERMINAL_EVIDENCE_READY；报错或UNKNOWN时回传原样输出并保留现场',
       'scope_of_next_action':'candidate observer/issuer/suspended Entry refusal only; Commit0, Entry resume0, ROOT/S/P0',
       'resume_action':'inspect actual protected witness, original terminal and raw archives with V580 verifier; preserve UNKNOWN and no-retry',
       'full_objective_evidence':ref(BASE/'G2_FULL_OBJECTIVE_ACCEPTANCE_AUDIT_V9.json'),
       'formal_native_starts':0,'formal_native_remaining':1,'formal_R56':'NOT_RUN','formal_28_54':'NOT_RUN',
       'formal_approved_resources':{f'R{i}':None for i in range(1,9)},
       'V3_remaining':0,'Keeper_remaining':0,'historical_UNKNOWN':'PRESERVED',
       'candidate_roles_started_by_this_audit':0,'credentials_read':0,'protected_writes':0,
       'actual_source_or_ACL_changes':0}
record(BASE/'G2_V581_SITE_DEPENDENCY_BLOCKED_AUDIT_V1.json',audit)
print(json.dumps({'state':audit['state'],'recurrence_count':3,'formal_native_starts':0,'formal_native_remaining':1}))
