"""Audit real and modeled evidence, preserve the failed attempt and append V398."""
import datetime,hashlib,json,os
from pathlib import Path
R=Path(__file__).resolve().parent
EXPECTED={'GOAL_STATE.json':'01f2b9102773d0eaf2e036b1c78bf53bdc0df7a49a929c6158a498c8b30c9458',
 'SOURCE_LOCK.json':'6b3a1a63783e3db5f1fe67034da54a12fbe0588adb41fc8a8cc49308754534c6',
 'EXECUTION_LOG.md':'d8dd71113b45679c2eebeb688c7bf20be93ff9e9e2933775ab359c59d41b0ab8'}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(p):return json.loads(p.read_bytes())
def write(p,raw):
    with p.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
def pin(p):
    raw=p.read_bytes();return {'path':str(p),'bytes':len(raw),'sha256':sha(raw)}
normal=read(R/'R56_NAMED_SERVER_RECEIVER_PEER_CONTROL_V2'/'actual.json')
oldnormal=read(R/'R56_NAMED_SERVER_RECEIVER_PEER_CONTROL_V1'/'actual.json')
assert normal['state']=='PASS_SCOPED_DOCUMENTED_SERVER_ORIGIN_AND_EOF' and normal['exit']==0
assert normal['child']['server_access']==0x120089 and normal['child']['eof_error']==109
assert normal['child']['peer_query']['pid']==normal['parent_pid']==normal['child']['peer_after_eof']
assert normal['parent_initial']['created']==normal['child']['parent_birth']
assert normal['child']['remaining_owned']==0 and normal['parent_pipe_ends_closed_before_child_query']
assert oldnormal['state']=='UNKNOWN' and oldnormal['child']['server_access']==0x1a0089
assert oldnormal['child']['remaining_owned']==0 and oldnormal['original_child_handle_released_after_terminal']
PUB=R/'R56_NAMED_RECEIPT_ISSUER_PUBLICATION_V1';pub=read(PUB/'publication.actual.json')
RB=R/'R56_NAMED_RECEIPT_ISSUER_INDEPENDENT_READBACK_V1';rb=read(RB/'actual.json');rl=read(RB/'launch.actual.json')
assert pub['state']=='PREPARED_READONLY_RUNTIME_TREE' and rb['state']=='PASS' and rl['state']=='PASS_SCOPED_READBACK'
assert pub['tracked_handles_after']==pub['retained_unknown_objects']==0 and len(pub['files'])==len(pub['directories'])==1
published=pub['files'][0];binary=Path(published['path']);assert sha(binary.read_bytes())==published['sha256']
entry=next(row for row in rb['objects'] if row['path']==str(binary))
assert entry['facts']['identity']==published['identity'] and entry['sha256']==published['sha256']
F=R/'R56_NAMED_RECEIPT_ISSUER_LIVE_CONTROL_V1';unknown=read(F/'custody.unknown.json');failed=unknown['guard_state']
raw=(F/'guard.stdout.raw').read_bytes();assert sha(raw)==failed['guard_stdout']['sha256']
messages=[json.loads(line) for line in raw.splitlines()];final=messages[-1]
assert final['role_process_starts']==0 and final['closed']==109 and final['sections_closed']==20
assert final['stage']=='ROLE_PIPES' and final['error']==535 and final['receipt_pipe_calls']==12
assert messages[0]['phase']=='ROLE_RESULT' and messages[0]['pid']==0
assert failed['guard_same_original_identity'] and failed['guard_both_streams_eof'] and failed['guard_original_handle_closed']
assert failed['guard_exit']==1 and unknown['custody']['live_handles']==109
DISP=R/'R56_NAMED_RECEIPT_FAILED_CONTROL_DISPOSITION_V1';disp=read(DISP/'actual.json')
assert disp['state']=='PASS_SCOPED_DISPOSITION_HISTORICAL_CONTROL_UNKNOWN'
assert disp['known_no_receiver_start'] and disp['custody']['live_handles']==0 and len(disp['custody']['closes'])==109
assert disp['historical_control']=='UNKNOWN' and disp['retainer_stop_calls']==1
descriptor=read(R/'R56_NAMED_PIPE_DESCRIPTOR_LENGTH_CONTROL_V1'/'actual.json')
assert all(x['returned'] and x['length_needed']==0 and x['descriptor_valid'] and x['actual_descriptor_length']==204 for x in descriptor['rows'])
assert all(descriptor['closes'])
C2=R/'R56_NAMED_RECEIPT_ISSUER_CANDIDATE_V2';C3=R/'R56_NAMED_RECEIPT_ISSUER_CANDIDATE_V3'
b3=read(C3/'build_actual.json');c3=read(C3/'controls_actual.json');s3=read(C3/'stage_actual.json')
assert b3['state']=='BUILT_NOT_EXECUTED' and b3['exit']==0 and b3['build.stderr.raw']['bytes']==0
assert sha((C3/'guard_fixture.exe').read_bytes())==b3['binary']['sha256']
assert c3['state']=='PASS_PURE_CONFORMANCE_AND_OWNERSHIP_CONTROLS'
assert (c3['parser_case_count'],c3['receiver_model_count'],c3['ownership_case_count'])==(52,115,6)
assert c3['maximum_frame_bytes']==4086 and c3['maximum_modeled_native_calls']==105 and c3['maximum_modeled_requested_bytes']==7010
assert s3['expected_named_setup_calls']==66 and s3['expected_named_setup_read_requests']==6208
assert c3['candidate_binary_runs']==0 and not Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_NAMED_RECEIPT_ISSUER_V3').exists()
sources='''# Win32 来源与本次观测范围

2026-12-01 查阅 Microsoft Learn 两项 API 的 Pipe 参数说明，均要求句柄由 CreateNamedPipe 创建：
“A handle to an instance of a named pipe. This handle must be created by the CreateNamedPipe function.”

- https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-getnamedpipeclientprocessid
- https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-getnamedpipeserverprocessid

本候选使用 CreateNamedPipe 的入站服务端对象，经缩减权限复制/继承交给接收方，
由接收方查询客户端 PID。实际写入在守卫进程自身的有界线程中完成，写端不进入接收角色的继承清单。
正常令牌局部对照已确认原创建者/客户端同一进程、关闭后 PID 和 EOF；它没有证明正式发行者权源。

另一个正常令牌对照观察到 GetKernelObjectSecurity 成功、描述符有效且实际长度 204，
LengthNeeded 为 0。该事实仅按本次管道对象观测登记。失败的提升守卫仅留下通用 ROLE_PIPES/535，
当次 Boolean/LengthNeeded 没有逐项封存；V3 修正已证会错误拒绝这一有效返回的判断，仍须取得新版本真实回证。
'''
source_path=R/'R56_NAMED_RECEIPT_ISSUER_API_SOURCES_V1.md';write(source_path,sources.encode())
audit={'schema':'r56-named-receipt-issuer-audit/1','state':'PARTIAL_EVIDENCE_WITH_V3_READY',
 'actual_transport':'PASS_SCOPED_DOCUMENTED_SERVER_ORIGIN_AND_EOF','actual_read_access':0x120089,
 'historical_server_original_access':0x1a0089,'old_transport':'UNKNOWN_PRESERVED_CLOSED',
 'V2_protected_binary':published,'V2_independent_readback':'PASS_SCOPED',
 'V2_live_control':'UNKNOWN_ROLE_PIPES_535','V2_receiver_process_create_calls':0,
 'pid_zero_ROLE_RESULT':'diagnostic placeholder; no actual receiver started',
 'V2_guard_terminal_original_and_EOF':True,'V2_original_guard_exit':1,
 'V2_guard_API_return_triplet':'UNKNOWN_NOT_CAPTURED','V2_failed_site':'descriptor-result condition consistent with 12 named setup calls',
 'diagnostic_descriptor_success_needed':0,'diagnostic_descriptor_actual_length':204,
 'unknown_custody_disposition':{'source_copy_transfers':109,'final_live_copies':0,'retainer_stops':1,'historical_status':'UNKNOWN'},
 'V3_binary':b3['binary'],'V3_binary_runs':0,'V3_protected_publications':0,
 'V3_difference':'validate descriptor and actual length on success; immediate error capture; original permissions retained',
 'V3_pure_parser_cases':52,'V3_pure_receiver_models':115,'V3_pure_ownership_cases':6,
 'wire_frame_max':4086,'wire_cap':4096,'all_sixteen_original_records_preserved':True,
 'receiver_native_model_peak_calls':105,'receiver_native_model_peak_requests':7010,
 'modeled_four_receiver_native_calls':396,'modeled_four_receiver_native_requests':27680,
 'V3_guard_named_setup_expected_calls':66,'V3_guard_named_setup_expected_requests':6208,
 'whole_budget_excluded_costs':c3['excluded_costs'],
 'formal_authority':False,'formal_source_read_savings':0,'H_L_W_full_reads_changed':False,
 'formal_native_starts':0,'formal_quota_remaining':1,'formal_joint_R1_R8':'UNKNOWN',
 'management_provider_calls_this_event':0,'Job_boundary_changes_this_event':0,
 'existing_ACL_changes':0,'new_protected_directories':1,'new_protected_files':1,'credential_reads':0,'historical_UNKNOWN_preserved':True}
audit_path=R/'R56_NAMED_RECEIPT_ISSUER_AUDIT_V1.json';write(audit_path,(json.dumps(audit,indent=2)+'\n').encode())
report='''# R56 具名来源凭据：V398 进展与实际停点

实际前置通过：接收方持有由 CreateNamedPipe 服务端缩减到 0x120089 的副本。
写端关闭后，客户端 PID 和精确创建时刻核对成功，固定 7 字节原文及 Win32 109 EOF 保留。
原服务端含 WRITE_OWNER 的 V1 对照已拒绝并原样保留；该原柄未交给接收角色。

V2 发送端二进制已按 CREATE_NEW 发布并独立回读；File ID 为
ea66413a664109314d011c00000001000000000000000000，249168 字节，
SHA-256 2fdbd965f590548b82e456abe74a9f0f9776d4afe0ecaa3fdd2d9686ccca7a6b。
新目录/文件的保护 DACL 和普通只读权限检查通过，现有文件及 ACL 保留。

一次 V2 实际守卫对照停在 ROLE_PIPES，错误 535。四个接收角色创建调用为 0；
pid=0 的 ROLE_RESULT 是失败占位记录。守卫原进程柄确认退出 1，stdout/stderr 均已封存并取得 EOF。
由于接收者形状验收拒绝，监督者曾保留 109 个副本。独立处置依据已封存的原终态及零接收者证据，
先接管、首末核物，再一次结束保管进程并释放副本，最终活体 0。原尝试保持 UNKNOWN。

定位对照实际观察：同一组普通令牌管道的三个句柄上 GetKernelObjectSecurity 均成功，
描述符有效、实际长度 204，而 LengthNeeded=0。V2 把该值当成失败；当次守卫缺少逐调用返回三元组，
其确切 Boolean/LengthNeeded 继续 UNKNOWN，当前判断由计数停点、源码和独立同类观测共同支持。

V3 只修正描述符成功返回的长度确认和即时错误捕获，保留所有者、DACL 保护及普通 GR 限制。
严格编译通过，249904 字节，SHA-256 ed0871a9eeefb0b745afcf03ef8bb87601e5f931a467a79d00cfc252475b7712。
V3 尚未发布或运行，目标物理身份待定。原 V1 编译失败、V2 源码、保护副本和失败回证均保留。

V3 纯对照：52 项报文、115 项正常/首次失败路径、6 项所有权异常通过。
完整 16 项原文记录及发行者创建时刻的最长帧 4086/4096 字节。
接收端模型原生调用最多 105、请求 7010 字节；四角色正常合计 396、27680 字节。
正常 V3 具名管道设置候选 66 次、6208 字节。导入、源码读、stdin 包装关闭、编码、
独立封存、全 R3/R5/R7/R8 和正式路径剩余成本另计，这些局部数值尚非完整联合账。

下一步：按新版本实际来源核验和单次资格门推进 V3 的独立发布/回读及元数据诊断，
以新回证决定来源凭据的权源/窗口接入。沿用持续工程授权，保留工具 Job 边界；
历史 V2 额度不恢复，原尝试不重跑。正式读取门保持，证据抵扣为 0。
正式 Native 启动 0、剩余 1；R56 14/20 和原 28/54 仍 NOT_RUN。G2 active、未完成。
'''
report_path=R/'R56_NAMED_RECEIPT_ISSUER_ACTUAL_V1.md';write(report_path,report.encode())
inputs=[Path(__file__),source_path,audit_path,report_path,binary]
names=['R56_NAMED_SERVER_RECEIVER_PEER_CONTROL_V1.py','R56_NAMED_SERVER_RECEIVER_PEER_CONTROL_V2.py',
 'R56_NAMED_SERVER_RECEIVER_PEER_STAGE_V2.py','R56_NAMED_RECEIPT_ISSUER_STAGE_V1.py','R56_NAMED_RECEIPT_ISSUER_STAGE_V2.py',
 'R56_NAMED_RECEIPT_ISSUER_STAGE_V3.py','R56_NAMED_RECEIPT_ISSUER_BUILD_V1.py','R56_NAMED_RECEIPT_ISSUER_BUILD_V2.py',
 'R56_NAMED_RECEIPT_ISSUER_CONTROLS_V1.py','R56_NAMED_RECEIPT_ISSUER_CONTROLS_V2.py','R56_NAMED_RECEIPT_ISSUER_PUBLICATION_STAGE_V1.py',
 'R56_NAMED_RECEIPT_ISSUER_READBACK_STAGE_V1.py','R56_NAMED_RECEIPT_ISSUER_LIVE_STAGE_V1.py',
 'R56_NAMED_RECEIPT_FAILED_CONTROL_DISPOSITION_STAGE_V1.py','R56_NAMED_PIPE_DESCRIPTOR_LENGTH_CONTROL_V1.py']
inputs.extend(R/n for n in names)
directories=['R56_NAMED_SERVER_RECEIVER_PEER_CONTROL_V1','R56_NAMED_SERVER_RECEIVER_PEER_CONTROL_V2',
 'R56_NAMED_RECEIPT_ISSUER_CANDIDATE_V1','R56_NAMED_RECEIPT_ISSUER_CANDIDATE_V2','R56_NAMED_RECEIPT_ISSUER_CANDIDATE_V3',
 'R56_NAMED_RECEIPT_ISSUER_PUBLICATION_V1','R56_NAMED_RECEIPT_ISSUER_INDEPENDENT_READBACK_V1',
 'R56_NAMED_RECEIPT_ISSUER_LIVE_CONTROL_V1','R56_NAMED_RECEIPT_FAILED_CONTROL_DISPOSITION_V1',
 'R56_NAMED_PIPE_DESCRIPTOR_LENGTH_CONTROL_V1']
for name in directories:inputs.extend(sorted(p for p in (R/name).rglob('*') if p.is_file()))
items=[pin(p) for p in inputs]
event={'schema':'r56-named-receipt-issuer-ledger/1','at':datetime.datetime.now().astimezone().isoformat(),
 'state':'PARTIAL_ACTUAL_TRANSPORT_V2_UNKNOWN_V3_COMPILED','scheduler_status_observed':'active','previous_goal_turn':'PROGRESS',
 'items':items,'actual_server_origin_and_EOF':'PASS_SCOPED','actual_read_access':0x120089,
 'V2_guard_run':'UNKNOWN_ROLE_PIPES_535','V2_receivers_started':0,'V2_guard_exit':1,'V2_streams_complete':True,
 'V2_source_custody_final_live':0,'historical_V2':'UNKNOWN_PRESERVED_AND_DISPOSED',
 'V3_source_bytes':b3['binary']['bytes'],'V3_source_sha256':b3['binary']['sha256'],'V3_published':False,'V3_runs':0,
 'formal_source_authority':'UNKNOWN','H_L_W_read_substitution':False,'formal_read_credit':0,
 'tool_Job_boundary_changed':False,'whole_R1_R8':'UNKNOWN','formal_Native_starts':0,'formal_Native_quota_remaining':1,
 'R56_14_20':'NOT_RUN','original_28_54':'NOT_RUN','whole_goal_completed':False}
raws={n:(R/n).read_bytes() for n in EXPECTED};assert all(sha(raws[n])==h for n,h in EXPECTED.items())
snapshots={}
for n,raw in raws.items():p=R/('V398_PRE_'+n);write(p,raw);snapshots[n]=pin(p)
state=json.loads(raws['GOAL_STATE.json']);lock=json.loads(raws['SOURCE_LOCK.json']);key='r56_named_receipt_issuer_actual_v1'
assert key not in state and key not in lock
state[key]=lock[key]=event
state['goal_status']='INCOMPLETE';state['G2_GOAL_COMPLETED']=False
state['phase_reason']='具名来源管道原点/只读副本/PID/EOF 局部对照通过。V2 实际发行者停在描述符结果判断，零接收角色启动，UNKNOWN 保留且 109 副本已按原终态处置为活体 0。V3 最小修正已严格编译及纯路径对照，尚未发布/运行。来源权源、正式读取等价替代、独立入口及全 R1–R8 待证，Native 0/剩余1，R56 14/20 和原28/54未运行。'
state['goal_runtime_bookkeeping']['goal_status_in_thread']='active';state['goal_runtime_bookkeeping']['this_turn']=key
state['completed_tasks'].append('V398: documented server-origin pipe control passed; V2 guard failure preserved and custody disposed; minimal V3 descriptor-result fix compiled and modeled, no formal credit.')
for task in state['next_ready_tasks']:
    if task.get('id')=='R56_PROTECTED_WMI_ENTRY_AND_JOINT_ACCOUNT':
        task['autonomous_ready']=False
        task['current_evidence_limit']='capability sample only; formal platform/host entry qualification remains unresolved; no automatic Job-boundary change'
state['next_ready_tasks'].append({'id':'R56_NAMED_ISSUER_V3_SOURCE_BOUND_QUALIFICATION','autonomous_ready':True,
 'scope':'new source/version and one nonformal metadata diagnostic within existing tool Job boundary; formal Native stays gated',
 'report':str(report_path),'historical_V2_retry_permitted':False})
ns=(json.dumps(state,ensure_ascii=False,indent=2)+'\n').encode()
lock['bind_goal_state']={'path':str(R/'GOAL_STATE.json'),'bytes':len(ns),'sha256':sha(ns)}
lock['previous_goal_lock_pin']={**snapshots['SOURCE_LOCK.json'],'lifecycle':'IMMUTABLE_V398_PRE_SNAPSHOT'}
nl=(json.dumps(lock,ensure_ascii=False,indent=2)+'\n').encode();log=raws['EXECUTION_LOG.md']+('\n\n## V398 '+event['at']+'\n\n'+report+'\n').encode()
updates={'GOAL_STATE.json':ns,'SOURCE_LOCK.json':nl,'EXECUTION_LOG.md':log}
for n,raw in updates.items():write(R/('V398_NEXT_'+n),raw)
assert all(sha((R/n).read_bytes())==h for n,h in EXPECTED.items())
for n in updates:os.replace(R/('V398_NEXT_'+n),R/n)
receipt={'state':'COMPLETE','event':key,'old_sha256':EXPECTED,'new_sha256':{n:sha(raw) for n,raw in updates.items()},'snapshots':snapshots,'items':items}
write(R/'R56_NAMED_RECEIPT_ISSUER_LEDGER_V1.json',(json.dumps(receipt,indent=2)+'\n').encode())
print(json.dumps({'state':event['state'],'new_sha256':receipt['new_sha256'],'formal_native_starts':0,'remaining':1,'old_retained_copies_live':0}))
