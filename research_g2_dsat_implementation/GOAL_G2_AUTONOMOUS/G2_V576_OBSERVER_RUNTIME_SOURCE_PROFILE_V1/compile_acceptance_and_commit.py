"""Commit actual V575/V576 evidence; retain original formal goal and quotas."""
from pathlib import Path
from hashlib import sha256
import json
import os

HERE=Path(__file__).resolve().parent;BASE=HERE.parent
PUB=BASE/'G2_V575_CURRENT_BUILD_PROTECTED_PUBLICATION_V1'
EXIT=Path(r'D:\G2-CC02-FormalHostCode-V1\g2_native_publication_v575.exit.json')
def ref(path):
    raw=path.read_bytes();return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}
def encode(value):return (json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def new(path,value):
    with path.open('xb') as out:out.write(encode(value));out.flush();os.fsync(out.fileno())
pub_raw=(PUB/'publication.actual.json').read_bytes();pub=json.loads(pub_raw)
back=json.loads((PUB/'independent_readback.actual.json').read_text(encoding='utf-8'))
exit_=json.loads(EXIT.read_text(encoding='utf-8'))
out=(PUB/'publisher.stdout.raw').read_bytes();err=(PUB/'publisher.stderr.raw').read_bytes()
assert json.loads(out)==pub
assert exit_['publication_sha256']==sha256(pub_raw).hexdigest() and exit_['stdout_sha256']==sha256(out).hexdigest()
assert exit_['stderr_sha256']==sha256(err).hexdigest() and exit_['native_exit']==0
assert pub['intents']==pub['returned_creates']==len(pub['objects'])==len(back['objects'])==5
assert back['state']=='PASS_INDEPENDENT_READBACK_CURRENT_FIVE_ONLY'
for first,second in zip(pub['objects'],back['objects'],strict=True):
    assert all(first[field]==second[field] for field in ('role','identity','bytes','path','owner','descriptor_sha256','ordinary_maximum','sha256'))
profile=json.loads((HERE/'runtime_source.actual.json').read_text(encoding='utf-8'))
native=json.loads((HERE/'native_catalog.reconciliation.actual.json').read_text(encoding='utf-8'))
assert profile['state']=='PASS_SCOPED_OBSERVER_RUNTIME_SOURCE_WINDOW' and not profile['whole_G4_qualified']
assert len({row['identity'] for row in profile['source_rows']})==161
assert sum(row['ReadFile_requested'] for row in profile['source_rows'])==41637143
assert not native['mismatches'] and len(native['profile_matched'])+len(native['absent_from_profile_freshly_read'])==11
files=[row['frozen_source'] for row in json.loads((PUB/'inputs.json').read_text(encoding='utf-8'))['entries']]
publication={'schema':'g2-v575-actual-publication-acceptance/1','state':'PASS_SCOPED_CURRENT_FIVE_PROTECTED_PUBLICATION_AND_READBACK',
    'goal_complete':False,'formal_native_starts':0,'formal_native_remaining':1,
    'code_objects':pub['objects'],'code_body_bytes':sum(row['bytes'] for row in pub['objects']),
    'publication':ref(PUB/'publication.actual.json'),'journal':ref(PUB/'publication.journal.jsonl'),
    'protected_exit':ref(EXIT),'cold_readback':ref(PUB/'independent_readback.actual.json'),
    'cold_command_terminal':ref(PUB/'cold_readback.tool_terminal.json'),
    'source_packet':ref(PUB/'package.frozen.v5.json'),
    'publisher':{'pid':30140,'created':'134408372267866300','exited':exit_['child_exited'],'exit':0,
                 'original_close_returned':True,'stdout_eof':True,'stderr_eof':True},
    'source_scope':'Five immutable code objects plus independently protected original-process exit receipt. Verification roles not launched.',
    'protected_creates_actual':6,'code_create_attempts':5,'automatic_retries':0,
    'interpretation_caveats':{'paths':'exact reviewed producer ASCII erasure at three fixed paths; original protected bytes preserved',
        'descriptor':'same four allow ACEs; exact .NET witness hash d2b1... distinct from five code descriptor226a...',
        'earlier_readonly_stop':ref(PUB/'readback_v4.failure.actual.json')},
    'publisher_named_account':{'work':pub['meter_snapshot_before_final_record']['calls'],
        'tail_snapshot':pub['meter_snapshot_before_final_record']['tail_calls'],
        'final_record_tail_suffix':4,'stdout_tail_suffix':2,
        'known_tail_success_total':pub['meter_snapshot_before_final_record']['tail_calls']+6,
        'work_read':pub['meter_snapshot_before_final_record']['read_requests'],
        'work_write':pub['meter_snapshot_before_final_record']['write_requests'],
        'final_record_write':len(pub_raw),'stdout_write':len(out),
        'peak_owned':pub['meter_snapshot_before_final_record']['peak_handles'],
        'created_files_before_final':pub['meter_snapshot_before_final_record']['created_files'],
        'created_files_with_final':pub['meter_snapshot_before_final_record']['created_files']+1},
    'outer_named_observations':{'waits':exit_['outer_wait_calls'],'ReadAsync_requested':exit_['outer_read_requests'],
                              'stdout_bytes':len(out),'stderr_bytes':len(err)},
    'joint_resource_scope':'Named observation only; complete bootstrap/managed/native all-owner budgets remain OPEN.',
    'integrity':ref(PUB/'integrity.actual.final.json'),'review_assurance':'same-family/provisional'}
new(BASE/'G2_V575_ACTUAL_PUBLICATION_ACCEPTANCE_V1.json',publication)
code_bytes=sum(row['bytes'] for row in pub['objects'] if row['role']!='Observer')
native_once=code_bytes+native['native_provider_body_bytes']+15
profile_rows={row['identity']:row for row in profile['source_rows']}
overlap=[row for row in native['profile_matched'] if row['identity'] in profile_rows]
assert len(overlap)==8
totals={'schema':'g2-v576-source-request-comparison/1','observer_actual_profile_requests':41637143,
    'current_native_issuer_once_static_request_floor':native_once,
    'two_owner_no_skip_conditional_request_floor':41637143+native_once,
    'eight_same_physical_provider_body_bytes':sum(row['bytes'] for row in overlap),
    'conditional_after_one_authorized_hash_per_same_object':41637143+native_once-sum(row['bytes']+1 for row in overlap),
    'body_credit_granted':0,'current_native_reread_removed':False,
    'reference_only_32MiB':33554432,'formal_approved_R2':None,
    'formal_actual_overrun':'UNKNOWN','preinit_and_all_actors':'OPEN',
    'route_limits':'The profile is a post-import ordinary window with instrumentation; this comparison does not price a formal execution.'}
new(HERE/'source_request.comparison.json',totals)
acceptance={'schema':'g2-partial-acceptance/1','revision':'V576','predecessor':'V574',
    'scheduler_state_observed':'active','state':'CURRENT_PROTECTED_PUBLICATION_ACCEPTED_RUNTIME_SOURCE_WINDOW_SCOPED',
    'goal_complete':False,'formal_native_starts':0,'formal_native_remaining':1,
    'formal_R56':'NOT_RUN','formal_28_54':'NOT_RUN','V3_remaining':0,'Keeper_remaining':0,
    'formal_approved_resources':{f'R{i}':None for i in range(1,9)},
    'actual_publication':ref(BASE/'G2_V575_ACTUAL_PUBLICATION_ACCEPTANCE_V1.json'),
    'runtime_source_window':ref(HERE/'runtime_source.actual.json'),
    'runtime_source_integrity':ref(HERE/'integrity.window.review.json'),
    'runtime_source_scope_limits':ref(HERE/'SCOPE_LIMITS.md'),
    'native_provider_reconciliation':ref(HERE/'native_catalog.reconciliation.actual.json'),
    'source_request_comparison':ref(HERE/'source_request.comparison.json'),
    'runtime_source_counts':{'physical_files':161,'PE_backing_checks':32,'python_paths':132,'parents':30,
        'body_bytes':41636982,'ReadFile_requests':41637143,'work_calls':4002,'tail_calls':32,'peak_owned':225},
    'runtime_source_window_command_terminal':{'tool_chunk':'d867eb','exit_code':0,
        'scope':'executor command completion only; original native process handle not exposed'},
    'native_provider_comparison':{'matched_from_profile':8,'separate_fresh_reads':3,'mismatches':0},
    'new_code_protected_objects':5,'new_protected_exit_records':1,'new_privileged_verification_roles':0,
    'publication_quota_remaining':0,'R7_failure_proof_gap_bytes':11041,'R7_actual_overrun':'UNKNOWN',
    'next_work':[
        'Full live observer/issuer Entry birth and production protocol within independent controlled admission allowances.',
        'Preinitialization and consumed-code/source guards over actual loaded set; preserve scoped post-import limits.',
        'Normal/first-failure/UNKNOWN B-H and every-actor R1-R8 incl. final records/tail; concrete formal resource decisions.',
        'Single reserved formal Native run then formal R56 14/20 and original28/54; requirement-wise thesis acceptance.'
    ],'review_assurance':'same-family/provisional','historical_UNKNOWN':'preserved; no role/publication replay'}
acceptance_path=BASE/'G2_V576_PARTIAL_ACCEPTANCE_V1.json';new(acceptance_path,acceptance)
audit=json.loads((BASE/'G2_FULL_OBJECTIVE_ACCEPTANCE_AUDIT_V5.json').read_text(encoding='utf-8'))
audit.update(schema='g2-full-objective-acceptance-audit/6',previous_audit=ref(BASE/'G2_FULL_OBJECTIVE_ACCEPTANCE_AUDIT_V5.json'),
             current_V576=ref(acceptance_path),current_protected_publication=ref(BASE/'G2_V575_ACTUAL_PUBLICATION_ACCEPTANCE_V1.json'),
             scheduler_service_observed='active')
for row in audit['requirements']:
    if row['id']=='FORMAL_ISSUER_RECEIPT':
        row['current_facts'].update(current_protected_publication=ref(BASE/'G2_V575_ACTUAL_PUBLICATION_ACCEPTANCE_V1.json'),
            current_build_authority_positive='NOT_RUN',remaining='Current live observer/issuer, Entry birth/COMMIT/START and ROOT/S runtime/source/resources.')
    if row['id']=='SOURCE_CONTINUITY_AND_RECOVERY':
        row['current_facts']['ordinary_observer_postimport_source_window']=ref(HERE/'runtime_source.actual.json')
    if row['id']=='COMPLETE_R1_R8':
        row['current_facts']['V576_source_floor']=ref(HERE/'source_request.comparison.json')
        row['current_facts']['R3_profile_owned_peak']=225
    if row['id']=='ACTUAL_NATIVE_JOB_QUALIFICATION':
        row['current_facts']['current_protected_objects']=pub['objects']
new(BASE/'G2_FULL_OBJECTIVE_ACCEPTANCE_AUDIT_V6.json',audit)
prior=json.loads((BASE/'G2_V574_PARTIAL_LEDGER_V1.json').read_text(encoding='utf-8'))
names=('GOAL_STATE.json','SOURCE_LOCK.json','EXECUTION_LOG.md');raws={};snapshots={};previous={}
for name in names:
    raw=(BASE/name).read_bytes();raws[name]=raw;previous[name]=sha256(raw).hexdigest()
    assert previous[name]==prior['new_sha256'][name],'PREDECESSOR_OR_CONCURRENT_CHANGE'
    backup=BASE/('V576_PRE_'+name)
    with backup.open('xb') as out:out.write(raw)
    snapshots[name]=ref(backup)
summary={'result':ref(acceptance_path),'state':acceptance['state'],'scheduler_state':'active','goal_complete':False,
    'formal_native_starts':0,'formal_native_remaining':1,'formal_R56':'NOT_RUN','original_28_54_formal':'NOT_RUN',
    'current_protected_publication':ref(BASE/'G2_V575_ACTUAL_PUBLICATION_ACCEPTANCE_V1.json'),
    'current_full_objective_audit':ref(BASE/'G2_FULL_OBJECTIVE_ACCEPTANCE_AUDIT_V6.json')}
prepared={}
for name in ('GOAL_STATE.json','SOURCE_LOCK.json'):
    value=json.loads(raws[name].decode('utf-8'));value['g2_v576_actual_current_publication_and_source_window']=summary
    if name=='GOAL_STATE.json':value['scheduler_state']='active'
    prepared[name]=encode(value)
prepared['EXECUTION_LOG.md']=raws['EXECUTION_LOG.md']+('''

### V575/V576 — 当前五件源码实际保护发布与普通加载来源窗口

既有管理员控制台30756执行一次冻结V575入口，实际发布Python进程30140/出生134408372267866300，原柄退出0，双EOF/原生关闭确认；stdout4013、stderr0，外层请求16384、等待7。五次CREATE_NEW共1098028字节，另受保护退出回证1件。独立普通读回44264实际核身份/全文SHA/权限均PASS，零live；tool chunk57794e退出0封口。原保护回证保留：ASCII中文路径损失按固定已审源码三路径只读解释；.NET四allow ACE重排对应独立精确descriptor hash，五代码仍原226a检查，旧只读拒绝UNKNOWN保留，无重发。发布子进程具名工作514/收尾快照1，记录+stdout后缀6，成功收尾合7；完整bootstrap/外层内部成本继续开放。V576普通只读窗口161物理文件/32PE backing、132Python路径/30目录，正文41636982、请求41637143、工作4002/收尾32、owned峰225，属于post-import与backing范围，代码消费/preinit/内存仍待。11原生provider 8复用窗口+3独立读，零不一致。来源窗口总体WARN，实际发布限定PASS，同系列暂定。正式资源8项null，R7证明差11041/实际UNKNOWN，Native0/余1，R56和原28/54正式仍待。Goal服务active；验收G2_V576_PARTIAL_ACCEPTANCE_V1.json。
''').encode('utf-8')
intent={'revision':'V576','predecessor':'V574','acceptance':ref(acceptance_path),
    'previous_sha256':previous,'snapshots':snapshots,'new_sha256':{name:sha256(raw).hexdigest() for name,raw in prepared.items()},'state':'PREPARED'}
new(BASE/'G2_V576_PARTIAL_LEDGER_INTENT_V1.json',intent)
for name,raw in prepared.items():
    assert sha256((BASE/name).read_bytes()).hexdigest()==previous[name]
    with (BASE/(name+'.V576.staged')).open('xb') as out:out.write(raw);out.flush();os.fsync(out.fileno())
for name in names:os.replace(BASE/(name+'.V576.staged'),BASE/name)
for name in names:assert ref(BASE/name)['sha256']==intent['new_sha256'][name]
intent['state']='COMMITTED';new(BASE/'G2_V576_PARTIAL_LEDGER_V1.json',intent)
print(json.dumps({'state':'COMMITTED','acceptance':ref(acceptance_path),'publication':ref(BASE/'G2_V575_ACTUAL_PUBLICATION_ACCEPTANCE_V1.json'),
                  'ledger':ref(BASE/'G2_V576_PARTIAL_LEDGER_V1.json'),'source_comparison':totals},ensure_ascii=True))
