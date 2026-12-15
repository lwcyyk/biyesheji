"""Static R8/terminal-observation review; parses bytes only, never imports candidates."""
import ast,datetime,decimal,hashlib,json,os
from pathlib import Path
R=Path(__file__).resolve().parent
EXPECTED={'GOAL_STATE.json':'1f21ececc79b9b5f1794356eedfe98a17c0632cc1dea1ea9a8e0998563e22225',
 'SOURCE_LOCK.json':'7a28397d2328204bab924de57a5d9e4acbadb9449d39e6759adc29f16ec2a949',
 'EXECUTION_LOG.md':'c14eed5a7da5291d2b8d75d70eee30d2fbdd78b2639461b597a25ad6afc39092'}
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def write(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
def pin(p):
    b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':sha(b)}
old={n:(R/n).read_bytes() for n in EXPECTED};assert all(sha(old[n])==h for n,h in EXPECTED.items())
state=json.loads(old['GOAL_STATE.json']);lock=json.loads(old['SOURCE_LOCK.json'])
assert state['current_action_scope']['mode']=='READ_ONLY_STATIC_ONLY'
assert state['current_scope_clarification']['answer']=='READ_ONLY_STATIC_ONLY'
C=R/'R56_NAMED_RECEIPT_ISSUER_CANDIDATE_V3';L=R/'R56_NAMED_RECEIPT_ISSUER_LIVE_CONTROL_V2'
build=read(C/'build_actual.json')
for name in ('guard_fixture.c','role_spawn.h'):
    item=next(x for x in build['inputs'] if x['name']==name)
    assert sha((C/name).read_bytes())==item['sha256']
role=(C/'role_spawn.h').read_text();guard=(C/'guard_fixture.c').read_text()
supervisor=(L/'supervisor.py').read_text();launcher=(L/'launch.py').read_text()
frozen=read(R/'R56_NAMED_RECEIPT_V3_REVIEW_LEDGER_V1.json')
for name in ('supervisor.py','launch.py'):
    p=L/name;expected=next(x for x in frozen['items'] if x['path']==str(p));assert sha(p.read_bytes())==expected['sha256']
def line(text,needle):
    assert needle in text,needle
    return text[:text.index(needle)].count('\n')+1
sites=[]
def site(identity,path,text,needle,kind,meaning):
    sites.append({'id':identity,'path':str(path),'line':line(text,needle),'kind':kind,'meaning':meaning})
site('C_SOURCE_DEADLINE',C/'guard_fixture.c',guard,'static int deadline(void)','COOPERATIVE_120S_CHECK',
     'GetTickCount64 checked between selected work items; synchronous API completion is outside this predicate')
site('C_RELEASE_READ',C/'guard_fixture.c',guard,'!ReadFile(input, &marker, 1','SYNCHRONOUS_READ_WITHOUT_LOCAL_WAIT_BOUND',
     'release barrier reads one byte; enclosing deadline is not a timer interrupting this read')
site('C_WRITER_WAITS',C/'role_spawn.h',role,'wait = WaitForSingleObject(thread, 1500)','FINITE_WAIT_ARGUMENTS_WITH_RETAIN_FALLBACK',
     '1500ms wait, cancellation request and 2000ms wait precede unknown-state retention')
site('C_WRITER_RETAIN',C/'role_spawn.h',role,'static void receipt_retain_unknown','INTENTIONAL_UNBOUNDED_CUSTODY',
     'a possibly active writer still references the current context; unknown ownership is preserved')
site('C_ROLE_DRAIN',C/'role_spawn.h',role,'stage = "ROLE_DRAIN"','PER_ROLE_COOPERATIVE_30S_CHECK',
     '30s elapsed check applies to one drain loop, after receipt write and ResumeThread')
site('C_ROLE_STOP_WAIT',C/'role_spawn.h',role,'WaitForSingleObject(process.hProcess, INFINITE)','UNBOUNDED_ORIGINAL_HANDLE_WAIT',
     'successful termination request is followed by an infinite wait for the original process signal')
site('C_TOKEN_RETAIN',C/'guard_fixture.c',guard,'static void token_retain_unknown','INTENTIONAL_UNBOUNDED_CUSTODY',
     'uncertain token output/close preserves the process and source custody')
site('PY_CUSTODY_RETAIN',L/'supervisor.py',supervisor,'def custody_retain(reason):','INTENTIONAL_UNBOUNDED_CUSTODY',
     'source copies and unknown record remain owned while the supervisor sleeps')
site('PY_OBSERVATION_TIMEOUT',L/'supervisor.py',supervisor,'except subprocess.TimeoutExpired:','OBSERVATION_TIMEOUT_THEN_UNBOUNDED_COLLECT',
     'communicate(timeout=35) observation is followed by communicate() without timeout on the same process')
site('OUTER_WAIT',L/'launch.py',launcher,'while kernel.WaitForSingleObject(handle, 30000) != 0:','REPEATED_WAIT_SAME_ORIGINAL_HANDLE',
     'each 30s observation timeout keeps waiting; no automatic restart or global completion bound follows')

forced_begin=role.index('done:\n    if (created_process && !terminal)')
forced_end=role.index('    if (attributes)',forced_begin)
forced=role[forced_begin:forced_end]
assert 'TerminateProcess' in forced and 'INFINITE' in forced and 'terminal = TRUE;' in forced
assert 'GetProcessTimes' not in forced and 'GetExitCodeProcess' not in forced
close_position=role.index('role_close(&process.hThread)',forced_end)
emit_position=role.index('if (!emit_role',close_position)
assert 'GetProcessTimes' not in role[forced_end:emit_position] and 'GetExitCodeProcess' not in role[forced_end:emit_position]
assert 'pipe_drain(' not in role[forced_begin:emit_position]
assert 'DWORD image_width = 1024, out_len = 0, err_len = 0, exit_code = STILL_ACTIVE;' in role
assert 'FILETIME created = {0}, exited = {0}' in role
gaps=[
 {'id':'R8_GLOBAL_AUTHORITY','status':'UNPROVEN','fact':'local elapsed checks and finite wait arguments coexist with synchronous/blocking/retain paths',
  'needed':'authoritative epoch and independently qualified stop/custody/observation contract covering all owners'},
 {'id':'R8_FORCED_TERMINAL_PACKET','status':'STATIC_EVIDENCE_GAP','fact':'forced-stop branch can set local terminal=true without refreshing exited/exit fields before original handle close',
  'needed':'query and bind original process times/exit status while its original handle is retained; seal the actual returns'},
 {'id':'R8_FORCED_STREAM_TAIL','status':'STATIC_EVIDENCE_GAP','fact':'done branch closes read ends without a final pipe_drain/EOF confirmation',
  'needed':'bounded tail ownership and raw-prefix/EOF evidence; preserve incomplete/unknown rather than reconstruct discarded bytes'},
 {'id':'R8_CUSTODY_AFTER_TIMEOUT','status':'UNPROVEN','fact':'an unknown state can preserve guards indefinitely',
  'needed':'explicit responsibility for finite reporting and continued custody; any change to strict completion meaning requires a real contract decision'},
 {'id':'R8_API_LATENCY_SCOPE','status':'UNPROVEN','fact':'finite call/request counts do not themselves bound synchronous API latency',
  'needed':'current Windows qualification assumptions/evidence and the allowed failure outcome, tied to the same supported execution scope'}]

DISP=R/'R56_NAMED_RECEIPT_FAILED_CONTROL_DISPOSITION_V1'/'actual.json'
disp=read(DISP);assert disp['known_no_receiver_start'] and disp['guard_original_exit']==1
assert disp['custody']['live_handles']==0 and len(disp['custody']['closes'])==109
birth=disp['retainer_initial']['created'];exited=disp['retainer_terminal']['exited']
delta=(decimal.Decimal(exited)-decimal.Decimal(birth))/decimal.Decimal(10000000)
assert str(delta)=='176.1793903'
historical={'evidence':pin(DISP),'scope':'V2 nonformal metadata-control UNKNOWN followed by separate confirmed disposition',
 'retainer_creation_FILETIME':birth,'retainer_exit_FILETIME':exited,'FILETIME_difference_seconds':str(delta),
 'guard_terminal':disp['guard_original_terminal_evidence'],'guard_exit':1,'actual_receiver_starts':0,
 'final_live_source_copies':0,'monotonic_formal_R8_epoch_binding':'NOT_PRESENT_IN_THIS_RECORD',
 'formal_R8_violation':'UNKNOWN_OUTSIDE_FORMAL_RUN_SCOPE','new_runtime_reproduction':False}
contract_path=Path(r'D:\毕业设计\research_g2_dsat_implementation\2026-11-17_r54\R54_EIGHT_RESOURCE_ADMISSION_MATRIX.json')
matrix=read(contract_path);r8=next(x for x in matrix['rows'] if x['resource_id']=='R8');assert r8['approved_limit'] is None
record={'schema':'g2-r8-readonly-gap-audit/1','client_date':'2026-12-02','timezone':'Asia/Shanghai',
 'state':'STATIC_AND_ARCHIVAL_GAPS_IDENTIFIED_NO_RUNTIME','current_scope':'READ_ONLY_STATIC_ONLY',
 'contract':pin(contract_path),'contract_R8_unit':r8['unit'],'R8_approved_limit':None,'source_sites':sites,'gaps':gaps,
 'forced_stop_original_handle_closed_before_fresh_terminal_metadata':True,
 'forced_stop_exit_259_is_possible_default_not_observed_live_process':True,
 'cooperative_normal_checks':'local checks only; complete all-path bound unproved',
 'historical_observation':historical,
 'engineering_followup_requirements':[
  'bind one authoritative preinitialization monotonic epoch across all owners and clock mappings',
  'account exact termination, bounded observation and tail/EOF steps before releasing original handles',
  'seal program returns and original identity; default initialized fields retain UNKNOWN meaning',
  'retain raw observed prefixes and unconfirmed ownership; no automatic retry or source-copy release',
  'include independent custody and watchdog actions in R1-R8; no zero-cost observer assumption',
  'resolve strict completion versus retained quarantine as an explicit contract matter if their meanings differ'],
 'source_modified':False,'candidate_imports_or_execution':0,'dynamic_tests_or_probes':0,'new_experimental_starts':0,
 'formal_native_starts':0,'formal_native_remaining':1,'V3_metadata_starts':0,'V3_metadata_remaining':1,
 'whole_R1_R8_complete':False,'whole_goal_complete':False}
audit_path=R/'G2_R8_READONLY_GAP_AUDIT_V1.json';write(audit_path,(json.dumps(record,indent=2)+'\n').encode())
report='''# V405：R8 超时与保管职责只读审计

2026-12-02，当前范围 READ_ONLY_STATIC_ONLY。本轮只解析已封存源码和既有回证，候选导入/执行、测试及实验启动为0。

## 源码定位

| 职责 | 源码事实 | 当前可支持的结论 |
|---|---|---|
| C 全局截止检查 | GetTickCount64 的120秒检查在选定工作项之间执行 | 同步 API 本身及所有保管路径的时长仍需资格证据 |
| 放行屏障 | 同步 ReadFile 读取一个G字节 | 本地没有独立的等待上界 |
| 回证写线程 | 1500ms等待、取消请求、2000ms等待 | 未确认线程终态会进入持续保管 |
| 单角色收集 | 每角色30秒协作检查 | 覆盖该收集循环，完整全局终态待证 |
| 强制停止 | TerminateProcess后 WaitForSingleObject(INFINITE) | 原柄保留，但全路径完成时间没有由该参数建立 |
| Python观察 | communicate(timeout=35)超时后，继续无timeout的communicate | 观察超时维持同一实际对象，未产生重跑 |
| UNKNOWN保管 | C与Python均存在持续保管分支 | 资源和证据保留；与120秒完整完成之间的职责仍待闭合 |

## 强制停止后的具体证据缺口

C 的 done 分支在等待成功后设置 terminal=true，随后关闭原进程/线程柄。
在关闭和 emit_role 之前，该分支没有重新执行 GetProcessTimes/GetExitCodeProcess，
也没有最后一次排空/EOF确认。exited=0 与 exit=259 可以来自初始化默认值，
外部不能据此判断实际仍存活或已成功完成。监督者按缺失终态/EOF保留UNKNOWN，符合其当前资格门。
未读流内容在读柄关闭后不能仅从摘要恢复；已有原文前缀与完整性状态应保持各自含义。

## 旧实际记录的范围

此前 V2 非正式守卫在创建接收角色前退出1，角色创建为0。保管者持续保留109份副本，
之后独立处置核实并释放，最终活体0。该保管者的创建/退出FILETIME差值为176.1793903秒。
记录没有把这一差值绑定到正式R8的单调时钟根；该次也未执行正式Native。
因此这里登记归档观察，正式R8是否超限继续UNKNOWN。

## 后续工程所需证据

需要同一权威纪元、全部拥有者的终止/等待/尾部职责、关闭前的真实进程返回、
独立保管的费用和允许的UNKNOWN结果。若持续隔离保管与严格120秒完成的定义不同，
须由真实合同决定承接，当前静态审计不替换其含义。

本轮保持所有源码、旧回证、保护副本和系统配置原状。R8批准值仍为null；
V3诊断与正式Native均0启动、各剩余1；整体目标继续未完成。
'''
report_path=R/'G2_R8_READONLY_GAP_AUDIT_V1.md';write(report_path,report.encode())
source_inputs=[pin(C/'guard_fixture.c'),pin(C/'role_spawn.h'),pin(L/'supervisor.py'),pin(L/'launch.py'),pin(DISP)]
items=[pin(Path(__file__)),pin(audit_path),pin(report_path)]
event={'schema':'g2-r8-readonly-ledger/1','client_date':'2026-12-02','scheduler_status_observed':'active',
 'state':'R8_SOURCE_AND_ARCHIVAL_GAPS_REVIEWED','items':items,'source_inputs':source_inputs,
 'source_wait_sites':len(sites),'R8_complete':False,'R8_approved_limit':None,'formal_R8_actual_overrun':'UNKNOWN',
 'scope':'READ_ONLY_STATIC_ONLY','runtime_starts':0,'candidate_execution':0,
 'formal_Native_starts':0,'formal_Native_remaining':1,'V3_metadata_starts':0,'V3_metadata_remaining':1,'whole_goal_completed':False}
snapshots={}
for n,b in old.items():p=R/('V405_PRE_'+n);write(p,b);snapshots[n]=pin(p)
key='g2_r8_readonly_gap_audit_v1';assert key not in state and key not in lock
state[key]=lock[key]=event;state['G2_GOAL_COMPLETED']=False;state['goal_status']='INCOMPLETE'
state['goal_runtime_bookkeeping']['this_turn']=key;state['goal_runtime_bookkeeping']['goal_status_in_thread']='active'
state['phase_reason']='按只读与静态范围完成R8源码/归档定位：截止检查、同步等待与持续保管职责未形成全路径时间证明；强停后终态字段及EOF有缺口。无新增执行，R8批准仍null，V3/Native均0启动、各余1，完整原目标未完成。'
state['completed_tasks'].append('V405: static R8 source sites and historical custody timing reviewed; no candidate execution or contract/time-limit change.')
ns=(json.dumps(state,ensure_ascii=False,indent=2)+'\n').encode()
lock['bind_goal_state']={'path':str(R/'GOAL_STATE.json'),'bytes':len(ns),'sha256':sha(ns)}
lock['previous_goal_lock_pin']={**snapshots['SOURCE_LOCK.json'],'lifecycle':'IMMUTABLE_V405_PRE_SNAPSHOT'}
nl=(json.dumps(lock,ensure_ascii=False,indent=2)+'\n').encode();log=old['EXECUTION_LOG.md']+('\n\n## V405 2026-12-02\n\n'+report+'\n').encode()
updates={'GOAL_STATE.json':ns,'SOURCE_LOCK.json':nl,'EXECUTION_LOG.md':log}
for n,b in updates.items():write(R/('V405_NEXT_'+n),b)
assert all(sha((R/n).read_bytes())==h for n,h in EXPECTED.items())
for n in updates:os.replace(R/('V405_NEXT_'+n),R/n)
receipt={'state':'COMPLETE','event':key,'old_sha256':EXPECTED,'new_sha256':{n:sha(b) for n,b in updates.items()},'snapshots':snapshots,'items':items}
write(R/'G2_R8_READONLY_GAP_LEDGER_V1.json',(json.dumps(receipt,indent=2)+'\n').encode())
print(json.dumps({'state':event['state'],'source_sites':len(sites),'new_sha256':receipt['new_sha256'],
 'candidate_execution':0,'formal_native_starts':0,'formal_remaining':1}))
