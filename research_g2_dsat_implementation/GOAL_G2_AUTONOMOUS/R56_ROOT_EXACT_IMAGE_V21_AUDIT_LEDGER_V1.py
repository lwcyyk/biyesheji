"""Freeze the two-method read-only result and the complete static V21 package."""
import datetime,hashlib,json,os
from pathlib import Path
R=Path(__file__).resolve().parent
C=R/'R56_ROOT_EXACT_TWO_LINK_IMAGE_CANDIDATE_V1'
CONTROL=R/'R56_ROOT_EXACT_TWO_LINK_IMAGE_READONLY_CONTROL_V1'
PACKAGE=R/'R56_DIRECT_SOURCE_V21_EXACT_IMAGE_STAGING_V1'
EXPECTED={'GOAL_STATE.json':'3c2b18d4399ab8af4a77ae1857933233041db2091726fbfd1d99f8a41112de00',
 'SOURCE_LOCK.json':'f9f3d472d64f44a19ce3e422a9962596afd4bb890163ed320f4948d47fb1fdde',
 'EXECUTION_LOG.md':'a064a60069135c3943c47f06bc66fd116bfaf4d997198c2beb30a9675aeab1bb'}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(p):return json.loads(p.read_bytes())
def write(p,raw):
    with p.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
def pin(p):
    raw=p.read_bytes();return {'path':str(p),'bytes':len(raw),'sha256':sha(raw)}
s=read(C/'stage_actual.json');m=read(C/'controls_actual.json');a=read(CONTROL/'actual.json')
launch=read(CONTROL/'launch.actual.json');pre=read(CONTROL/'before_release.json');package=read(PACKAGE/'stage_actual.json')
assert s['state']=='PASS_SCOPED_STATIC_NOT_INTEGRATED' and m['state']=='PASS_MOCK_BOUNDARY_CONTROLS'
assert m['control_count']==22 and m['Windows_calls']==0
assert a['state']=='PASS_SCOPED_READONLY_TWO_METHOD_SDK' and launch['state']=='PASS_SCOPED_READONLY_TWO_METHOD_CONTROL'
assert a['candidate_sha256']==s['items'][0]['sha256']==sha((C/'root_provider.py').read_bytes())
assert a['self_token']['type']==1 and a['self_token']['elevated']==0 and a['self_process']['in_job'] is True
assert launch['initial']['in_job'] is True and launch['terminal']['in_job'] is True and launch['exit']==0
assert launch['initial']['created']==launch['terminal']['created'] and int(launch['terminal']['exited'])>int(launch['initial']['created'])
assert launch['stdout_eof_via_communicate'] and launch['stderr_eof_via_communicate'] and launch['original_handle_released_after_terminal']
for name in ('stdout.raw','stderr.raw'):
    raw=(CONTROL/name).read_bytes();assert len(raw)==launch[name]['bytes'] and sha(raw)==launch[name]['sha256']
assert a['observed']==pre['observed'] and a['records']==pre['records']
assert a['observed']=={k:s['exact_scope'][k] for k in ('path','identity','bytes','sha256')}
assert a['records'][-1]['links']==2 and len(a['records'])==2
assert a['pin_source_calls']==34 and a['pin_source_read_requests']==688137
assert a['live_handles']==a['retained_handles']==a['owned_handles']==a['pending_file_frames']==0
assert a['close_issues']==[] and a['peak_handles']==4
assert sum(x['calls'] for x in a['ledger_events'])==a['counter']['calls']==56
assert sum(x['read'] for x in a['ledger_events'])==a['counter']['read_bytes']==690865
assert package['state']=='PASS_STATIC_DEFAULT_CLOSED' and len(package['files'])==16
assert package['total_bytes']==311191 and package['delta_payload_bytes_vs_V20']==1836
assert package['qualified_loader_ready'] is False and package['ABI_byte_identical']
for item in package['files']:
    raw=Path(item['path']).read_bytes();assert len(raw)==item['bytes'] and sha(raw)==item['sha256']
    assert item['proposed_protected_identity'] is None and not Path(item['proposed_protected_path']).exists()
for item in package['baseline_files']:
    raw=Path(item['path']).read_bytes();assert len(raw)==item['bytes'] and sha(raw)==item['sha256']
increments=[
 {'resource':'R1','delta':'four additional SDK io_admit clock checks per successful exact-image pin','status':'STATIC_CALL_PATH'},
 {'resource':'R2','delta_calls':4,'delta_requested_bytes':96,'status':'STATIC_AND_LOCAL_PATH_SUPPORTED'},
 {'resource':'R2','candidate_package_extra_bytes':1836,'charge':'1836 times the same-build count of full source reads; remaining multiplicity UNKNOWN'},
 {'resource':'R3','delta':'two short-lived metadata result tuples and one persistent exact-image record; new full-package compile overlap UNKNOWN'},
 {'resource':'R4','protected_directory_delta':0,'candidate_only':True},
 {'resource':'R5','delta':'full candidate ROOT/H/L/W working/commit peak UNKNOWN; this check skips constructor and formal tree'},
 {'resource':'R6','delta':'251-byte canonical record if persisted, plus actual outer framing/write/flush costs still due'},
 {'resource':'R7','record_canonical_bytes':251,'whole_evidence_envelope':'UNKNOWN'},
 {'resource':'R8','delta':'first-failure ownership stays tracked; whole role-tree timeout custody UNKNOWN'}]
audit={'schema':'r56-root-exact-image-v21-audit/1','state':'PASS_SCOPED_READONLY_AND_STATIC_PACKAGE',
 'mock_controls':22,'local_launches':1,'local_exit':0,'local_both_streams_eof':True,'local_in_tool_job':True,
 'source_object':a['observed'],'source_links':2,'ordinary_maximum':a['records'][0]['ordinary_maximum'],
 'owner':a['records'][0]['owner'],'pin_method_calls':34,'pin_method_requested_bytes':688137,
 'local_full_SDK_calls':56,'local_full_SDK_requested_bytes':690865,'local_SDK_peak_handles':4,
 'loader_named_calls':65,'loader_named_read_requests':159771,
 'independent_data_scope':'actual own ordinary token and fixed system DLL, two extracted methods; constructor and formal tree not exercised',
 'new_package_files':16,'new_package_bytes':311191,'ABI_unchanged':True,'qualified_loader_default':False,
 'increments':increments,'body_read_savings':0,'reused_prior_47_call_sample_subtracted':False,
 'formal_native_starts':0,'formal_quota_remaining':1,'formal_joint_R1_R8':'UNKNOWN',
 'protected_publications':0,'actual_ACL_changes':0,'management_provider_calls':0,'elevation_calls':0,
 'credential_reads':0,'impersonation_calls':0,'production_baseline_unchanged':True,'historical_UNKNOWN_preserved':True}
audit_path=R/'R56_ROOT_EXACT_IMAGE_V21_AUDIT_V1.json';write(audit_path,(json.dumps(audit,indent=2)+'\n').encode())
report='''# R56 V21：精确两链接系统映像适配

候选仅改变 Protection.protected 和 Protection.pin_source，增加一个冻结引用常量。
仅当 apphelp.dll 的路径、长度及 SHA 完全匹配时进入专用分支，再检查实际 File ID、
链接数精确为 2、首末元数据、可信所有者、受保护 DACL 和普通令牌无变更权限。
其余来源使用原单链接分支，AST 比对通过。完整正文 SHA、EOF 和原文义务保持。

22 项纯内存边界控制通过，覆盖错误路径/摘要/身份/长度/链接数、首末变化、
目录权限失败和异常时已返回句柄的登记。随后，一个普通本地 Py312 子进程在既有工具 Job 内，
用 V20 实际 SDK 和本进程自身的普通令牌执行两个候选方法，固定只读对象检查通过。
没有令牌模拟、凭据读取、提升、管理服务调用、保护目录发布或 ACL 修改。
该对照跳过 Protection 构造函数及正式进程树；其资格范围保留在这两个方法。

真实对象 678520 字节，File ID 5eecea8decea5eb16e422200000001000000000000000000，
SHA-256 055a5f86aae369ab44d0deebac7cc2104b4ab328718f3c028625bd63984cba32。
所有者为 TrustedInstaller，普通有效权限 1179817，links=2。
方法实测 34 次调用、688137 字节请求；完整局部 SDK 账 56 次、690865 字节，句柄峰值 4，最终活体 0。
进程退出 0、原进程柄终态及双路 EOF、stdout/stderr 原文和关闭前记录已封存。

新增成功路径为 4 次元数据查询、96 字节请求及对应 4 次时限查询。
新增规范证据记录 251 字节。该记录外围封装、写入/flush 和全 R3/R5/R7/R8 仍需进入同一构建的账。
原 47 次历史样本使用另一套上下文；本轮没有用两者差值宣称节省。

完整 V21 静态包 16 文件、311191 字节，较 V20 增加 1836 字节。
所有语法、15 项 loader 长度/SHA 绑定、H 对 L 的摘要绑定及规范化 AST 对照通过；ABI 原字节保持。
_QUALIFIED_LOADER_READY=False。V21 保护副本尚未发布，目标 File ID 保持待定。
现有 V20、历史源码、历史锁及实际 ACL 原样保留。

下一步工程缺口仍为正式来源读取等价凭据的权源/发送端及窗口绑定、受信独立入口、
初始化前来源连续性和全 R1–R8。精确两链接候选解决结构性拒绝分支，正文读请求节省为 0。
正式 Native 启动 0、剩余 1；正式 R56 14/20 和原 28/54 仍 NOT_RUN。G2 active、未完成。
'''
report_path=R/'R56_ROOT_EXACT_IMAGE_V21_ACTUAL_V1.md';write(report_path,report.encode())
inputs=[Path(__file__),audit_path,report_path]+[R/name for name in (
 'R56_ROOT_EXACT_TWO_LINK_IMAGE_STAGE_V1.py','R56_ROOT_EXACT_TWO_LINK_IMAGE_CONTROLS_V1.py',
 'R56_ROOT_EXACT_TWO_LINK_IMAGE_READONLY_STAGE_V1.py','R56_DIRECT_SOURCE_V21_EXACT_IMAGE_STAGE_V1.py')]
for directory in (C,CONTROL,PACKAGE):inputs.extend(sorted(p for p in directory.rglob('*') if p.is_file()))
items=[pin(p) for p in inputs]
event={'schema':'r56-root-exact-image-v21-ledger/1','at':datetime.datetime.now().astimezone().isoformat(),
 'state':'PASS_SCOPED_TWO_METHOD_READONLY_V21_STATIC','scheduler_status_observed':'active','previous_turn_classification':'PROGRESS',
 'items':items,'mock_controls':22,'normal_local_child_exit':0,'normal_child_in_tool_job':True,'formal_entry_qualified':False,
 'candidate_exact_links':2,'candidate_new_package_files':16,'candidate_new_package_bytes':311191,
 'production_ROOT_unique_link_default_changed':False,'protected_candidate_published':False,
 'source_method_actual_calls':34,'source_method_actual_read_requests':688137,'added_metadata_calls':4,
 'added_metadata_read_requests':96,'added_record_bytes':251,'source_body_read_savings':0,
 'H_L_W_full_source_loops_replaced':False,'qualified_loader_ready':False,
 'formal_issuer':'UNKNOWN','joint_R1_R8':'UNKNOWN','formal_Native_starts':0,'formal_Native_quota_remaining':1,
 'R56_14_20':'NOT_RUN','original_28_54':'NOT_RUN','whole_goal_completed':False}
raws={n:(R/n).read_bytes() for n in EXPECTED};assert all(sha(raws[n])==h for n,h in EXPECTED.items())
snapshots={}
for n,raw in raws.items():p=R/('V397_PRE_'+n);write(p,raw);snapshots[n]=pin(p)
state=json.loads(raws['GOAL_STATE.json']);lock=json.loads(raws['SOURCE_LOCK.json']);key='r56_root_exact_image_v21_actual_v1'
assert key not in state and key not in lock
state[key]=lock[key]=event
state['goal_status']='INCOMPLETE';state['G2_GOAL_COMPLETED']=False
state['phase_reason']='CC02 及 109 源局部保管已通过。精确 apphelp 两链接适配通过 22 项内存控制及既有工具 Job 内的两方法真实只读 SDK 对照；完整 V21 静态包已冻结，尚未发布，加载门保持关闭。正式来源权源、独立入口、初始化前连续性及全 R1–R8 待证。Native 启动 0、剩余 1，R56 14/20 和原 28/54 待运行。'
state['goal_runtime_bookkeeping']['goal_status_in_thread']='active';state['goal_runtime_bookkeeping']['this_turn']=key
state['completed_tasks'].append('V397: exact two-link apphelp candidate passed 22 mock boundary controls and one ordinary local SDK read-only control; 16-file V21 staged with loader closed.')
ns=(json.dumps(state,ensure_ascii=False,indent=2)+'\n').encode()
lock['bind_goal_state']={'path':str(R/'GOAL_STATE.json'),'bytes':len(ns),'sha256':sha(ns)}
lock['previous_goal_lock_pin']={**snapshots['SOURCE_LOCK.json'],'lifecycle':'IMMUTABLE_V397_PRE_SNAPSHOT'}
nl=(json.dumps(lock,ensure_ascii=False,indent=2)+'\n').encode()
log=raws['EXECUTION_LOG.md']+('\n\n## V397 '+event['at']+'\n\n'+report+'\n').encode()
updates={'GOAL_STATE.json':ns,'SOURCE_LOCK.json':nl,'EXECUTION_LOG.md':log}
for n,raw in updates.items():write(R/('V397_NEXT_'+n),raw)
assert all(sha((R/n).read_bytes())==h for n,h in EXPECTED.items())
for n in updates:os.replace(R/('V397_NEXT_'+n),R/n)
receipt={'state':'COMPLETE','event':key,'old_sha256':EXPECTED,'new_sha256':{n:sha(raw) for n,raw in updates.items()},'snapshots':snapshots,'items':items}
write(R/'R56_ROOT_EXACT_IMAGE_V21_LEDGER_V1.json',(json.dumps(receipt,indent=2)+'\n').encode())
print(json.dumps({'state':event['state'],'new_sha256':receipt['new_sha256'],'formal_starts':0,'remaining':1}))
