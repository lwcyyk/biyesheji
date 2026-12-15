"""Freeze V3 publication, ordinary readback and static cleanup; hold experimental launch."""
import datetime,hashlib,json,os,subprocess
from pathlib import Path
R=Path(__file__).resolve().parent
EXPECTED={'GOAL_STATE.json':'1692b70dc3bb535ef7131e83f0d92c06e1388be498fb68520b4e9fe9a172162d',
 'SOURCE_LOCK.json':'0c25c572ecf97064d9ba18f1d15ceca1e7aa7ae7496d3d31f51a07ef3ca44c8c',
 'EXECUTION_LOG.md':'0cc57b156df9f07c342b1b68da948d3e06e65d6494f42c9821352f6981cc4ea2'}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(p):return json.loads(p.read_bytes())
def write(p,raw):
    with p.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
def pin(p):
    raw=p.read_bytes();return {'path':str(p),'bytes':len(raw),'sha256':sha(raw)}
PUB=R/'R56_NAMED_RECEIPT_ISSUER_PUBLICATION_V2'
RB=R/'R56_NAMED_RECEIPT_V3_ORDINARY_READBACK_V1'
LIVE=R/'R56_NAMED_RECEIPT_ISSUER_LIVE_CONTROL_V2'
published=read(PUB/'publication.actual.json');launch=read(PUB/'launch.actual.json');rb=read(RB/'actual.json')
assert published['state']=='PREPARED_READONLY_RUNTIME_TREE' and launch['state']=='PREPARATION_REPORTED_PASS'
assert published['tracked_handles_after']==published['retained_unknown_objects']==0 and launch['exit_code']==0
assert len(published['files'])==len(published['directories'])==1
file=published['files'][0]
assert file['bytes']==249904 and file['sha256']=='ed0871a9eeefb0b745afcf03ef8bb87601e5f931a467a79d00cfc252475b7712'
assert sha(Path(file['path']).read_bytes())==file['sha256']
assert rb['state']=='PASS_ORDINARY_READONLY_PUBLISHED_V3_OBJECTS' and rb['remaining_known_handles']==0 and all(rb['closes'])
assert rb['candidate_binary_runs']==rb['receiver_starts']==rb['elevation_calls']==rb['management_provider_calls']==0
assert rb['own_token']=={'type':1,'elevated':0,'appcontainer':0} and rb['tool_in_job'] is True
seen=next(x for x in rb['objects'] if x['path']==file['path'])
assert seen['first']==seen['final'] and seen['first']['identity']==file['identity'] and seen['sha256']==file['sha256']
assert seen['descriptor']['sha256']==file['descriptor_sha256'] and seen['eof']
assert seen['source_read_requests']==249905 and seen['source_read_calls']==5
static=read(LIVE/'cleanup_static_controls.json');stage=read(LIVE/'stage_actual.json')
assert static['state']=='PASS_PURE_CLEANUP_CONTROLS' and static['case_count']==15 and static['Windows_calls']==0
assert stage['state']=='PREPARED_NOT_EXECUTED'
assert not (LIVE/'launcher.slot').exists() and not (LIVE/'launch.slot').exists() and not (LIVE/'actual.json').exists()
command=[r'C:\Program Files\Python314\python.exe','-I','-S','-B','-X','utf8',str(LIVE/'launch.py')]
package={'schema':'r56-named-receipt-v3-diagnostic-package/1','state':'STATIC_READY_RUNTIME_HELD_FOR_SCOPE_CLARIFICATION',
 'prepared_at':datetime.datetime.now().astimezone().isoformat(),'prior_delegated_engineering_scope':'PRESERVED',
 'current_scope_question':'only read-only/static work, or continue the frozen one-shot metadata control within inherited tool Job?',
 'user_answer':None,'new_case_specific_approval_event':None,'launch_authorized_now':False,
 'frozen_command':command,'powershell_command':'& '+subprocess.list2cmdline(command),
 'new_control_directory':str(LIVE),'source_binary':file,'max_metadata_control_attempts':1,'attempts_started':0,
 'process_scope':'one source keeper and four metadata-only receivers; original W workload and formal role mains excluded',
 'entry':'standard existing owner RunAs with inherited tool Job; no WMI or Job-boundary change',
 'source_pins':[pin(LIVE/name) for name in ('supervisor.py','launch.py','build_actual.json','stage_actual.json')],
 'expected_helper_calls':66,'expected_helper_requests':6208,
 'receiver_native_models':{'normal_total_calls':396,'normal_total_requests':27680,'single_max_calls':105,'single_max_requests':7010},
 'component_runtime_ceilings':{'guard_named_explicit_calls':10000,'guard_requested_bytes':33554432,
                             'receiver_native_calls':200,'receiver_requested_bytes':32768},
 'whole_R1_R8':'UNKNOWN; imports, source reads, output/capture, memory peaks, timeout custody and all failure overhead remain due',
 'failure_handling':'save raw streams; retain unknown identity/ownership; release copies only after original guard and all actually created children are terminal with EOF; no retry',
 'formal_source_authority':False,'formal_read_credit':0,'formal_native_starts':0,'formal_quota_remaining':1}
package_path=R/'R56_NAMED_RECEIPT_V3_DIAGNOSTIC_PACKAGE_V1.json'
write(package_path,(json.dumps(package,indent=2)+'\n').encode())
report=f'''# R56 V3：发布后只读复核与启动前静态准备

V3 的 CREATE_NEW 单文件发布完成，发布进程退出 0，原进程柄关闭，发布器登记句柄活体 0。
新增一个保护子目录和一个文件；现有文件及其 ACL 保留。
文件 {file['path']} 为 249904 字节，File ID {file['identity']}，
SHA-256 ed0871a9eeefb0b745afcf03ef8bb87601e5f931a467a79d00cfc252475b7712。

本轮随后收到新的边界提示，已将新增实验进程停在启动前，并询问本轮是仅只读/静态，
还是继续冻结的 Job 内单次元数据诊断。尚未收到该问题的明确答复；此前持续授权原样保留，
本记录没有新增案例批准事件。

之后只读复核由普通工具令牌执行，候选二进制未加载。文件、子目录和保护根三项均回读
首末 File ID/长度/属性、路径、DACL 和自身普通令牌有效权限。文件同柄读 249904 字节并确认 EOF，
5 次请求共 249905 字节，SHA 与发布记录一致。所有复核句柄已释放。
有效权限结果的直接主体是当前工具的普通令牌；发布器的关联普通令牌记录独立保留。

新控制器源码和命令已经准备。15 项纯收尾模型通过：正常四子进程、已知单子进程失败、
零子进程加 pid-zero 占位包均要求真实原终态/EOF 再释放；缺失终态、缺失 EOF、来源元数据改变
或关闭效果不明时保留 UNKNOWN。关闭前先封存记录，关闭失败保持单次尝试。
这些模型仅验证收尾准入和顺序，没有生成真实接收器回证。

V3 元数据诊断启动 0 次，四接收角色启动 0 次，尝试额度 1 次尚未使用。
启动包为 R56_NAMED_RECEIPT_V3_DIAGNOSTIC_PACKAGE_V1.json，状态为范围澄清待定。
历史 V2 UNKNOWN 和全部旧来源保持原样。正式来源读取抵扣仍为 0，全 R1–R8 继续 UNKNOWN。
正式 Native 启动 0、剩余 1；R56 14/20 和原 28/54 仍 NOT_RUN。G2 保持 active、未完成。
'''
report_path=R/'R56_NAMED_RECEIPT_V3_REVIEW_ACTUAL_V1.md';write(report_path,report.encode())
paths=[Path(__file__),package_path,report_path,Path(file['path'])]
paths.extend(R/n for n in ('R56_NAMED_RECEIPT_ISSUER_V3_ADVANCE_STAGE_V1.py','R56_NAMED_RECEIPT_ISSUER_PUBLICATION_STAGE_V2.py',
 'R56_NAMED_RECEIPT_V3_ORDINARY_READBACK_V1.py','R56_NAMED_RECEIPT_V3_LIVE_STAGE_STATIC_PREP_V1.py',
 'R56_NAMED_RECEIPT_ISSUER_LIVE_STAGE_V2.py','R56_NAMED_RECEIPT_V3_CLEANUP_STATIC_CONTROLS_V1.py',
 'R56_NAMED_RECEIPT_V3_PUBLICATION_STAGE_GENERATION_V1.json'))
for directory in (PUB,RB,LIVE):paths.extend(sorted(p for p in directory.rglob('*') if p.is_file()))
items=[pin(p) for p in paths]
event={'schema':'r56-named-receipt-v3-review-ledger/1','at':datetime.datetime.now().astimezone().isoformat(),
 'state':'V3_PUBLISHED_READONLY_REVIEW_PASS_RUNTIME_HELD','scheduler_status_observed':'active','previous_turn':'PROGRESS',
 'items':items,'V3_source_identity':file['identity'],'V3_source_sha256':file['sha256'],'V3_source_bytes':file['bytes'],
 'readback':'PASS_SCOPED_OWN_ORDINARY_TOOL_TOKEN','readback_objects':3,'cleanup_static_cases':15,
 'runtime_scope_clarification':'PENDING','user_runtime_scope_answer':None,'new_approval_event':None,
 'V3_control_starts':0,'V3_metadata_control_remaining':1,'V3_receiver_starts':0,
 'formal_source_authority':'UNKNOWN','formal_source_read_credit':0,'whole_R1_R8':'UNKNOWN',
 'formal_Native_starts':0,'formal_Native_quota_remaining':1,'R56_14_20':'NOT_RUN','original_28_54':'NOT_RUN','whole_goal_completed':False}
raws={n:(R/n).read_bytes() for n in EXPECTED};assert all(sha(raws[n])==h for n,h in EXPECTED.items())
snapshots={}
for n,raw in raws.items():p=R/('V399_PRE_'+n);write(p,raw);snapshots[n]=pin(p)
state=json.loads(raws['GOAL_STATE.json']);lock=json.loads(raws['SOURCE_LOCK.json']);key='r56_named_receipt_v3_review_actual_v1'
assert key not in state and key not in lock
state[key]=lock[key]=event;state['goal_status']='INCOMPLETE';state['G2_GOAL_COMPLETED']=False
state['phase_reason']='V3 发行者已发布，普通工具令牌只读核物/SHA/权限复核通过，15 项收尾静态模型通过。新增实验进程停在启动前，当前范围澄清待答复；V3 接收角色 0、额度 1 未用。正式来源权源、读取等价替代、独立入口及全 R1–R8 未闭合，正式 Native 0/剩余1，R56 14/20 和原28/54未运行。'
state['goal_runtime_bookkeeping']['goal_status_in_thread']='active';state['goal_runtime_bookkeeping']['this_turn']=key
state['current_scope_clarification']={'state':'PENDING','question':package['current_scope_question'],'answer':None,
 'target':str(LIVE),'held_action':'start the new experimental guard/receiver control','prior_authorization_preserved':True}
state['completed_tasks'].append('V399: V3 source published and ordinary read-only object review passed; static cleanup models 15 passed; new experimental start held for current boundary clarification.')
for task in state['next_ready_tasks']:
    if task.get('id')=='R56_NAMED_ISSUER_V3_SOURCE_BOUND_QUALIFICATION':
        task['autonomous_ready']=False;task['current_hold']='CURRENT_SCOPE_CLARIFICATION_PENDING; no launch'
state['next_ready_tasks'].append({'id':'R56_CURRENT_BUILD_STATIC_SOURCE_COST_RECONCILIATION','autonomous_ready':True,
 'scope':'read-only/static work only while runtime scope question remains pending','package':str(package_path)})
ns=(json.dumps(state,ensure_ascii=False,indent=2)+'\n').encode()
lock['bind_goal_state']={'path':str(R/'GOAL_STATE.json'),'bytes':len(ns),'sha256':sha(ns)}
lock['previous_goal_lock_pin']={**snapshots['SOURCE_LOCK.json'],'lifecycle':'IMMUTABLE_V399_PRE_SNAPSHOT'}
nl=(json.dumps(lock,ensure_ascii=False,indent=2)+'\n').encode();log=raws['EXECUTION_LOG.md']+('\n\n## V399 '+event['at']+'\n\n'+report+'\n').encode()
updates={'GOAL_STATE.json':ns,'SOURCE_LOCK.json':nl,'EXECUTION_LOG.md':log}
for n,raw in updates.items():write(R/('V399_NEXT_'+n),raw)
assert all(sha((R/n).read_bytes())==h for n,h in EXPECTED.items())
for n in updates:os.replace(R/('V399_NEXT_'+n),R/n)
receipt={'state':'COMPLETE','event':key,'old_sha256':EXPECTED,'new_sha256':{n:sha(raw) for n,raw in updates.items()},'snapshots':snapshots,'items':items}
write(R/'R56_NAMED_RECEIPT_V3_REVIEW_LEDGER_V1.json',(json.dumps(receipt,indent=2)+'\n').encode())
print(json.dumps({'state':event['state'],'new_sha256':receipt['new_sha256'],'V3_starts':0,'V3_remaining':1,'formal_native_starts':0,'formal_remaining':1}))
