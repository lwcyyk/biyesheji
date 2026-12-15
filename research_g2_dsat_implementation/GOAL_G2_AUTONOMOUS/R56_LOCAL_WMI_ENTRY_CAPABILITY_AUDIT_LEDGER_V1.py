"""Freeze scoped local-entry observations; formal dispatch stays pending."""
import datetime,hashlib,json,os
from pathlib import Path
R=Path(__file__).resolve().parent
EXPECTED={'GOAL_STATE.json':'1a8cfb6d15ceb900706b0612d3ce187791996241ab9c50bb9e2412a39f1c8f7e',
 'SOURCE_LOCK.json':'c1dcc320407a417bc8740343d96d49cb84d6fea79be62a9a7b7ee3aa19cfc58a',
 'EXECUTION_LOG.md':'c3040ab8caa3ad37b7d996b95473e8ef569a32d3dc6f9280421bc6550c71b597'}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path):return json.loads(path.read_bytes())
def write(path,raw):
    with path.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
def pin(path):
    raw=path.read_bytes();return {'path':str(path),'bytes':len(raw),'sha256':sha(raw)}
v1=R/'R56_LOCAL_WMI_JOB_BOUNDARY_CONTROL_V1'
v2=R/'R56_LOCAL_WMI_JOB_BOUNDARY_CONTROL_V2'
failed_order=R/'R56_LOCAL_WMI_RUNAS_JOB_BOUNDARY_CONTROL_V1'
admin_v1=R/'R56_ELEVATED_LOCAL_WMI_JOB_BOUNDARY_CONTROL_V1'
admin_v2=R/'R56_ELEVATED_LOCAL_WMI_JOB_BOUNDARY_CONTROL_V2'
c1=read(v1/'create.actual.json');assert c1['ReturnValue']==21 and c1['ProcessId'] is None
p=read(v2/'actual.json');assert p['state']=='PASS_SCOPED_LOCAL_CREATION_SAMPLE'
assert p['child']['in_job'] is False and p['child']['token']=={'type':1,'elevated':0,'appcontainer':0}
assert p['exit']==0 and p['handle_closed_after_terminal']
bad=read(failed_order/'elevated.ready.json');bad_terminal=read(failed_order/'elevation.actual.json')
assert bad['in_job'] is True and bad['token']['elevated']==1
assert bad_terminal['state']=='UNKNOWN' and bad_terminal['original_released_after_terminal']
s=read(admin_v2/'supervisor.actual.json');launch=read(admin_v2/'launcher.actual.json')
a=s['WMI_actual'];child=a['child'];created=read(admin_v2/'create.actual.json')
assert s['state']==launch['state']=='PASS_SCOPED_ELEVATED_WMI_CHILD_OUTSIDE_JOB'
assert launch['exit']==s['worker_exit']==a['exit']==0
assert s['carrier_token']['type']==s['carrier_token']['elevated']==1 and s['carrier_in_job']
assert child['in_job'] is False and child['token']=={'type':1,'elevated':1,'appcontainer':0}
assert a['pid']==child['pid']==created['ProcessId'] and a['created']==child['created']
assert int(a['exited'])>int(a['created'])>0
assert a['handle_closed_after_terminal'] and s['worker_original_handle_released']
assert s['worker_both_streams_eof_via_communicate'] and s['worker_initial']['created']==s['worker_terminal']['created']
for name in ('worker.stdout.raw','worker.stderr.raw'):
    raw=(admin_v2/name).read_bytes();assert len(raw)==s[name]['bytes'] and sha(raw)==s[name]['sha256']
assert not (admin_v1/'supervisor.actual.json').exists() and not (admin_v1/'create.actual.json').exists()
rows=[{'case':'ordinary local WMI explicit CreateFlags','state':'FAIL_CREATE_RETURN_21','process_job':'UNKNOWN','evidence':str(v1/'create.actual.json')},
 {'case':'ordinary local WMI provider-default flags','state':'PASS_SCOPED','token':p['child']['token'],'in_job':False,'evidence':str(v2/'actual.json')},
 {'case':'ordinary WMI then runas','state':'FAIL_EXPECTED_OUTSIDE_JOB_GATE','token':bad['token'],'in_job':True,'terminal_result':'UNKNOWN_PRESERVED','evidence':str(failed_order/'elevation.actual.json')},
 {'case':'elevated caller then local WMI V1','state':'UNKNOWN_NO_SUPERVISOR_RECEIPT','static_issue':'inherited outer launcher.slot gate conflicts with inner caller','evidence':str(admin_v1/'stage_actual.json')},
 {'case':'elevated caller then local WMI V2','state':'PASS_SCOPED','token':child['token'],'in_job':False,'pid':child['pid'],'created':child['created'],'exit':a['exit'],'evidence':str(admin_v2/'supervisor.actual.json')}]
audit={'schema':'r56-local-wmi-entry-capability-audit/1','state':'PASS_SCOPED_STANDARD_CREATION_CAPABILITY',
 'rows':rows,'services_started':0,'system_policy_changes':0,'protected_writes':0,'credential_reads':0,
 'formal_native_starts':0,'formal_quota_remaining':1,'WMI_handle_origin':'post-creation OpenProcess query/wait anchor',
 'WMI_original_creation_handle':'NOT_EXPOSED_BY_WMI','target_self_token_query':'actual Win32 token query in bound live child',
 'stdout_stderr_of_WMI_child':'NOT_CAPTURED; finite self diagnostic uses independent bounded records',
 'formal_entry_source_protection':'UNKNOWN','pre_initialization_continuity':'UNKNOWN',
 'full_joint_R1_R8':'UNKNOWN','formal_dispatch_ready':False,
 'diagnostic_call_account':'four Create return records exist; elevated-caller V1 has no inner receipt and its call count remains UNKNOWN 0–1',
 'frozen_source_and_history_preserved':True}
audit_path=R/'R56_LOCAL_WMI_ENTRY_CAPABILITY_AUDIT_V1.json'
write(audit_path,(json.dumps(audit,indent=2)+'\n').encode())
report='''# R56 本机标准创建入口能力

新增实测：提升调用者经本机 Win32_Process.Create 创建了 PID 35592，
创建 FILETIME 为 134405962857137738 的 Python314 诊断进程。
真实主令牌 Type=1、Elevated=1、AppContainer=0，实际 IsProcessInJob=False。
父方在进程存活时绑定 WMI 返回 PID 和创建时刻，完成 ACK 后经所持查询/等待柄确认退出 0，随后关闭柄。
提升调用者的原 PowerShell 子进程句柄、真实退出 0、双路 EOF 和原始 stdout/stderr 已封存。

WMI 暴露 PID。父方随后打开的查询/等待柄明确登记为后取句柄。
正式 ROOT 的原创建句柄须由该宿主在后续 CreateProcessW 时取得并持续保管。
本对照仅查询自身状态，无正式 Native/Job 创建、凭据读取、保护副本发布或服务/策略修改。
WMI 子进程的 stdout/stderr 未被该 API 捕获，其本地有界身份回证用于此能力样本。

对照差异和失败原样保留：显式 CreateFlags 的 V1 返回 21、无 PID；默认标志普通进程对照通过；
普通 WMI 再 runas 的提升子进程处于某个 Job，来源未定，其验收为 UNKNOWN；
提升调用者 V1 受继承的 launcher.slot 新鲜性检查冲突影响，缺少内层回证；
V2 仅修正该内外层门归属及外层缺回证封存，取得本次正向结果。
四份 WMI Create 返回记录已落盘；缺回证的提升 V1 调用量保持 UNKNOWN 0–1。

来源守卫、16 项完整回证及 109 源保管控制继续引用 V394/V395。
正式接入仍需受保护宿主源码、原生进程及流柄、初始化前来源连续性、
可信一次派发状态和完整 R1–R8。正式 Native 启动 0，剩余 1，G2 active、未完成。
'''
report_path=R/'R56_LOCAL_WMI_ENTRY_CAPABILITY_ACTUAL_V1.md';write(report_path,report.encode())
requirements='''# R56 后续标准 Windows 入口的最小接入边界

本清单衔接 V396 的能力实测，沿用用户持续工程授权。后续工作属于标准 Win32 工程。
新研究机制的分离声明约束独立保留。

1. 选定提升调用者 -> 本机 WMI -> 提升 Job 外宿主的已测顺序。复用现有 Winmgmt；保持服务配置和系统策略。
   当前样本源位于普通研究目录，其权源仅达非正式能力样本。工程方须生成具实际 SHA 的最小宿主候选，
   在已获权限范围内发布到受保护代码目录并独立回读对象身份、DACL、有效权限和来源。
2. WMI 返回 PID 后，以查询/等待柄和新鲜一次性 ACK 绑定活体及精确创建 FILETIME。
   对 WMI 创建本身的原创建句柄缺失如实登记；正式 ROOT 由该活体宿主直接 CreateProcessW，
   获取并保管 ROOT 的原进程/线程及双流柄。失败、超时、返回对象不明时保留 UNKNOWN 和一次槽状态。
3. ROOT 首指令前建立来源保管。复用实际 109 源守卫、20 节同物接口和监督者副本保管。
   V395 只证明预 G 守卫终止与独立合成叶。实际 ROOT/H/L/W 的末态、EOF、消费和保管者死亡需对应实测或完整条件证明。
4. 绑定实际的发行者、发送端独占、管道创建 PID、精确出生时刻和来源窗口。
   管道创建 PID 单独不能证明实际发送者。16 项完整原文和 4096 字节框上限保持；
   当前加发行者出生时刻的 4086 字节情景继续作为条件候选，正式接入成本单列。
5. 正式读取循环及 ROOT 单链接门继续原样。工程方须证明所选引用被同窗、同物、同摘要且有可信权源的凭据等价替代。
   apphelp.dll 当前两链接对象需明确精确身份策略和首末检查。默认 unique-link 门继续拒绝该对象。
6. 工程方按同一构建汇总新增 WMI/COM/PowerShell/监督者初始化、来源读取和全部失败收尾。
   证据 2 MiB、来源 32 MiB、10000 次显式 I/O 原界保持；峰值、超时保管及其余 R1–R8 逐项可核。
   WMI 服务及提升载体的基础设施分类和费用承担须写清；当前局部对照不构成费用豁免。
7. 只有派发前置全部满足，才消费正式 Native 唯一额度。R56 14/20 和原 28/54 随原时序执行并真实登记。

下一项可立即推进的工程工作：冻结最小受保护入口候选及同一构建联合账；当前申请源 SHA 在源码生成前保持待定。
尚缺证据的责任方为当前工程执行者及本机 Windows 管理方；用户已有范围授权保持，不重复提交例行范围决定。
'''
req_path=R/'R56_NATIVE_ENTRY_ROUTE_REQUIREMENTS_V1.md';write(req_path,requirements.encode())
inputs=[Path(__file__),audit_path,report_path,req_path]
inputs.extend(R/name for name in ('R56_LOCAL_WMI_JOB_BOUNDARY_STAGE_V1.py','R56_LOCAL_WMI_JOB_BOUNDARY_STAGE_V2.py',
 'R56_LOCAL_WMI_RUNAS_JOB_BOUNDARY_STAGE_V1.py','R56_ELEVATED_LOCAL_WMI_JOB_BOUNDARY_STAGE_V1.py','R56_ELEVATED_LOCAL_WMI_JOB_BOUNDARY_STAGE_V2.py'))
for d in (v1,v2,failed_order,admin_v1,admin_v2):inputs.extend(sorted(p for p in d.iterdir() if p.is_file()))
items=[pin(p) for p in inputs]
event={'schema':'r56-local-wmi-entry-ledger/1','at':datetime.datetime.now().astimezone().isoformat(),
 'state':'PASS_SCOPED_ELEVATED_WMI_CHILD_OUTSIDE_JOB','scheduler_status_observed':'active','items':items,
 'rows':rows,'formal_entry_qualified':False,'ROOT_original_creation_handle_bound':False,
 'WMI_creation_query_handle':'POST_CREATION','new_protected_copies':0,'service_or_policy_changes':0,'credential_reads':0,
 'formal_source_loops_replaced':False,'ROOT_unique_link_default_changed':False,
 'preinit_continuity':'UNKNOWN','supervisor_death':'UNKNOWN','formal_issuer':'UNKNOWN','joint_R1_R8':'UNKNOWN',
 'formal_Native_starts':0,'formal_Native_quota_remaining':1,'R56_14_20':'NOT_RUN','original_28_54':'NOT_RUN','whole_goal_completed':False}
raws={name:(R/name).read_bytes() for name in EXPECTED};assert all(sha(raws[n])==h for n,h in EXPECTED.items())
snapshots={}
for name,raw in raws.items():p=R/('V396_PRE_'+name);write(p,raw);snapshots[name]=pin(p)
state=json.loads(raws['GOAL_STATE.json']);lock=json.loads(raws['SOURCE_LOCK.json']);key='r56_local_wmi_entry_capability_actual_v1'
assert key not in state and key not in lock
state[key]=lock[key]=event
state['goal_status']='INCOMPLETE';state['G2_GOAL_COMPLETED']=False
state['phase_reason']='CC02 及 109 源守卫终止局部对照已通过。新增本机 WMI 实测取得提升主令牌且 Job 外的诊断进程；正式入口的受保护来源、ROOT 原创建柄、初始化前连续性和全 R1–R8 仍待接入。Native 启动 0、剩余 1；R56 14/20 和原 28/54 尚未运行。'
state['goal_runtime_bookkeeping']['goal_status_in_thread']='active';state['goal_runtime_bookkeeping']['this_turn']=key
state['completed_tasks'].append('V396: standard elevated-caller local WMI created an elevated Job-free diagnostic, bound live PID/birth, exit 0; formal entry remains pending.')
state['next_ready_tasks'].append({'id':'R56_PROTECTED_WMI_ENTRY_AND_JOINT_ACCOUNT','autonomous_ready':True,
 'scope':'engineering candidate and budget; formal dispatch stays gated','evidence':str(req_path)})
ns=(json.dumps(state,ensure_ascii=False,indent=2)+'\n').encode()
lock['bind_goal_state']={'path':str(R/'GOAL_STATE.json'),'bytes':len(ns),'sha256':sha(ns)}
lock['previous_goal_lock_pin']={**snapshots['SOURCE_LOCK.json'],'lifecycle':'IMMUTABLE_V396_PRE_SNAPSHOT'}
nl=(json.dumps(lock,ensure_ascii=False,indent=2)+'\n').encode()
log=raws['EXECUTION_LOG.md']+('\n\n## V396 '+event['at']+'\n\n'+report+'\n').encode()
updates={'GOAL_STATE.json':ns,'SOURCE_LOCK.json':nl,'EXECUTION_LOG.md':log}
for name,raw in updates.items():write(R/('V396_NEXT_'+name),raw)
assert all(sha((R/n).read_bytes())==h for n,h in EXPECTED.items())
for name in updates:os.replace(R/('V396_NEXT_'+name),R/name)
receipt={'state':'COMPLETE','event':key,'old_sha256':EXPECTED,'new_sha256':{n:sha(raw) for n,raw in updates.items()},'snapshots':snapshots,'items':items}
write(R/'R56_LOCAL_WMI_ENTRY_CAPABILITY_LEDGER_V1.json',(json.dumps(receipt,indent=2)+'\n').encode())
print(json.dumps({'state':event['state'],'new_sha256':receipt['new_sha256'],'formal_native_starts':0,'remaining':1}))
