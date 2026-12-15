"""Audit immutable raw control records and append ledger event V395."""
import datetime,hashlib,json,os
from pathlib import Path
ROOT=Path(__file__).resolve().parent
D=ROOT/'R56_V20_CUSTODY109_KEEPER_TERMINATION_V2'
OLD=ROOT/'R56_V20_CUSTODY109_KEEPER_TERMINATION_V1'
DISP=ROOT/'R56_V20_CUSTODY109_KEEPER_V1_DISPOSITION_V1'
EXPECTED={'GOAL_STATE.json':'757ae7f89a99c42ea4a8baab0896bb8c0bdcf75c019077f8ec1c9423a2ba5a6b',
          'SOURCE_LOCK.json':'9e1594ae303203a851c145fec048420caee1320b21cf267831f5c22c2172b8fd',
          'EXECUTION_LOG.md':'8e0a2b51f2ea34fe76d6e364b46e74b10946b6971c0d94c7cd2e46e434023f84'}
def digest(raw):return hashlib.sha256(raw).hexdigest()
def read(path):return json.loads(path.read_bytes())
def write(path,raw):
    with path.open('xb') as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
def pin(path):
    raw=path.read_bytes();return {'path':str(path),'bytes':len(raw),'sha256':digest(raw)}
a=read(D/'actual.json');before=read(D/'custody.before_release.json');launch=read(D/'launcher.actual.json')
assert a['state']=='PASS_SCOPED_109_SOURCE_KEEPER_TERMINATION'
assert launch['state']=='PASS_SCOPED_ELEVATED_GUARD' and launch['exit']==0 and launch['same_original_supervisor']
assert a['keeper_termination_calls']==1 and a['guard_exit']==0xCC02CAFE and a['leaf_exit']==0
assert a['leaf_creator']=='INDEPENDENT_SUPERVISOR' and a['leaf_alive_after_keeper']
assert a['guard_G_sent'] is False and a['formal_native_starts']==a['formal_admission_calls']==a['guard_role_starts']==0
assert a['source_body_writes']==a['new_job_objects']==a['source_body_reads_by_observer']==0
c=a['source_custody']
assert c['peak_handles']==109 and c['live_handles']==0 and c['copies']==[]
assert len(c['first'])==len(c['final'])==len(c['closes'])==109 and c['first']==c['final']
assert {row['index'] for row in c['closes']}==set(range(109)) and all(row['returned'] for row in c['closes'])
assert c['native_calls']==872 and c['read_requests']==12208
assert a['custody_native_calls_including_post_probe']==875 and a['custody_read_requests_including_post_probe']==12264
assert before['first']==before['final']==c['first'] and before['native_calls_before_close']==763
assert digest((D/'custody.before_release.json').read_bytes())==c['before_release_record']['sha256']
assert before['write_probe']['error']==32 and before['leaf_creator']=='INDEPENDENT_SUPERVISOR'
streams={}
for name in ('guard_stdout','guard_stderr','leaf_stdout','leaf_stderr'):
    record=a[name];raw=(D/(name.replace('_','.')+'.raw')).read_bytes()
    assert digest(raw)==record['sha256'] and len(raw)==record['bytes']
    assert record['eof'] is True and record['eof_error']==109 and record['reader_closed'] is True
    assert before['streams'][name]==record
    streams[name]=record
for name in ('guard','leaf'):
    first,end=a[name+'_initial'],a[name+'_terminal']
    assert first['original_handle_value']==end['original_handle_value'] and first['created']==end['created']
    assert int(end['exited'])>int(first['created'])>0 and end['same_original_handle_terminal_confirmed']
    assert first['image'] and end['image_error']==31 and a[name+'_original_released']
events=[json.loads(line) for line in (D/'events.jsonl').read_bytes().splitlines()]
assert [x['stage'] for x in events]==['GUARD_CREATE_ISSUED','ORDINARY_PEER_REQUIRED','INDEPENDENT_LEAF_CREATE_ISSUED',
  'KEEPER_TERMINATION_ISSUED','KEEPER_TERMINAL_SOURCE_COPIES_CONTINUED','CONTROL_TERMINAL']
assert all(x['monotonic_ns']<y['monotonic_ns'] for x,y in zip(events,events[1:]))
assert not a['write_probe_while_copies_held']['opened'] and a['write_probe_while_copies_held']['error']==32
assert a['write_probe_after_copies_released']['opened'] and a['write_probe_after_copies_released']['closed']
assert a['write_probe_after_copies_released']['body_writes']==0
disposition=read(DISP/'actual.json');v1=read(OLD/'custody.unknown.json')
assert v1['reason']=='FOCUSED_CONTROL_UNKNOWN_NO_RETRY'
assert disposition['historical_control']=='UNKNOWN' and disposition['custody']['live_handles']==0
assert len(disposition['custody']['closes'])==109 and disposition['leaf_terminal']['exit']==1
baseline=read(ROOT/'R56_V20_CUSTODY109_LIVE_LEDGER_V1.json')
old_pins={row['path']:row for row in baseline['items']}
rechecked=[]
for path in [ROOT/'R56_V20_CUSTODY109_LIVE_DIAGNOSTIC_V1'/n for n in ('supervisor.py','launch.py','actual.json')]+[
 Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_NATIVE_GUARD_V20_CUSTODY109_V1\guard_fixture.exe')]:
    actual=pin(path);assert actual==old_pins[str(path)];rechecked.append(actual)
audit={'schema':'r56-custody109-termination-raw-audit/1','state':'PASS_SCOPED_V2_RAW_RECORDS',
       'streams':streams,'source_copies':109,'first_final_equal':True,'final_live_copies':0,
       'source_custody_calls':872,'source_metadata_request_bytes':12208,
       'including_post_release_object_check':{'calls':875,'bytes':12264},
       'stream_read_calls':sum(v['read_calls'] for v in streams.values()),
       'stream_read_request_bytes':sum(v['read_requests'] for v in streams.values()),
       'scope_limits':['supervisor remains alive','independently created synthetic leaf',
         'pre-Go source keeper terminated','ordinary study-directory peer marker','all diagnostic roles remain in tool Job'],
       'historical_v1':'UNKNOWN: terminal image KeyError; leaf wait timeout exit 1; unsealed streams UNKNOWN',
       'v1_disposition':'109 source duplicates transferred, metadata checked, terminals known, retainer stopped once, copies released',
       'prior_locked_sources_rechecked':rechecked,'formal_joint_R1_R8':'UNKNOWN','formal_native_starts':0,'remaining_formal_quota':1}
write(D/'audit_actual.json',(json.dumps(audit,ensure_ascii=True,indent=2)+'\n').encode())
report='''# R56 V20：109 项来源守卫受控终止对照

V2 局部对照通过。提升监督者复制并首态核对 109 个实际来源句柄，独立创建合成叶进程。
普通同账户对端的查询允许，复制句柄、写内存及改 DACL 请求均返回 Win32 5。
守卫收到零个 G 字节，在叶已就绪后按计划终止一次，退出码 0xCC02CAFE。
监督者持副本期间，同一 direct_loader.py 的写打开返回 Win32 32；叶继续存活。
叶随后收到事件并退出 0，守卫和叶四路原始流均已封存，各自取得 Win32 109 EOF。
109 项末态元数据与首态相同；关闭前回证已 flush/fsync，再释放全部副本。
之后同一来源文件的写打开成功并核对原 File ID，正文写入为 0。

来源副本段：872 次调用、12,208 字节元数据请求。再计释放后的同物检查为 875 次、12,264 字节。
流读取请求及实际原文长度另列 audit_actual.json；这两项局部账尚未合成全部 R1–R8。

V1 原始 UNKNOWN 保留：末态映像查询返回 Win32 31，验收代码索引 image 时发生 KeyError；
其叶等待超时退出 1。独立处置先复制保管 109 源、核对两个原进程柄的终态，再一次终止保管进程，
封存关闭前证据并释放副本。V1 的未封存流保持 UNKNOWN。
V2 采用新源码、新目录和新单次槽；末态依赖持续持有的原柄、信号、原生 PID 和精确创建 FILETIME，
另行登记末态映像查询的 Win32 31。原历史源码及受保护守卫保持原字节。

该对照覆盖独立监督者存活、其自行创建的叶进程和预 G 保管段。
监督者死亡、正式 H/L/W 进程树、任意在途消费和可信 Job 外入口继续待证。
正式 Native 启动 0 次、剩余 1 次；R56 正式 14/20 与原 28/54 继续 NOT_RUN。G2 保持 active。
'''
report_path=ROOT/'R56_V20_CUSTODY109_KEEPER_TERMINATION_ACTUAL_V1.md'
write(report_path,report.encode())
inputs=[Path(__file__),ROOT/'R56_V20_CUSTODY109_KEEPER_TERMINATION_STAGE_V1.py',
        ROOT/'R56_V20_CUSTODY109_KEEPER_TERMINATION_STAGE_V2.py',ROOT/'R56_V20_CUSTODY109_KEEPER_V1_DISPOSITION_STAGE_V1.py',report_path]
for directory in (OLD,DISP,D):inputs.extend(sorted(p for p in directory.iterdir() if p.is_file()))
items=[pin(p) for p in inputs]
at=datetime.datetime.now().astimezone().isoformat()
event={'schema':'r56-custody109-termination-ledger/1','at':at,'scheduler_status_observed':'active',
 'state':'PASS_SCOPED_109_SOURCE_KEEPER_TERMINATION_V2','items':items,
 'actual_109_source_keeper_termination':'PASS_SCOPED','source_duplicate_peak':109,'final_live_duplicates':0,
 'keeper_termination_calls':1,'keeper_exit':0xCC02CAFE,'leaf_exit':0,'four_stream_eofs':True,
 'source_body_writes':0,'new_jobs':0,'custody_native_calls':872,'custody_metadata_request_bytes':12208,
 'all_control_processes_in_tool_job':True,'historical_V1':'UNKNOWN_PRESERVED_AND_DISPOSED',
 'observer_death':'UNKNOWN','formal_source_loops_replaced':False,'ROOT_unique_link_default_changed':False,
 'formal_issuer':'UNKNOWN','formal_certificate':'UNKNOWN','joint_R1_R8':'UNKNOWN',
 'formal_Native_starts':0,'formal_Native_quota_remaining':1,'whole_goal_completed':False}
old={name:(ROOT/name).read_bytes() for name in EXPECTED}
assert all(digest(old[n])==h for n,h in EXPECTED.items())
snapshots={}
for name,raw in old.items():
    target=ROOT/('V395_PRE_'+name);write(target,raw);snapshots[name]=pin(target)
state=json.loads(old['GOAL_STATE.json']);lock=json.loads(old['SOURCE_LOCK.json'])
key='r56_v20_custody109_keeper_termination_actual_v1'
assert key not in state and key not in lock
state[key]=event;lock[key]=event
state['goal_status']='INCOMPLETE';state['G2_GOAL_COMPLETED']=False;state['current_phase']='VERIFY'
state['phase_reason']='CC02 合成及正式两案已通过限定验收。109 源正常交接和独立监督者下的来源守卫受控终止局部对照已通过。正式来源循环替代、可信 Job 外入口、监督者死亡和联合 R1–R8 继续待证。正式 Native 启动 0、剩余 1；R56 14/20 和原 28/54 仍 NOT_RUN。'
state['goal_runtime_bookkeeping']['goal_status_in_thread']='active'
state['goal_runtime_bookkeeping']['this_turn']=key
state['completed_tasks'].append('V395: 109-source keeper-termination V2 passed scoped raw audit; V1 UNKNOWN retained and disposed with original process identities.')
newstate=(json.dumps(state,ensure_ascii=False,indent=2)+'\n').encode()
lock['bind_goal_state']={'path':str(ROOT/'GOAL_STATE.json'),'bytes':len(newstate),'sha256':digest(newstate)}
lock['previous_goal_lock_pin']={**snapshots['SOURCE_LOCK.json'],'lifecycle':'IMMUTABLE_V395_PRE_SNAPSHOT'}
newlock=(json.dumps(lock,ensure_ascii=False,indent=2)+'\n').encode()
log=old['EXECUTION_LOG.md']+('\n\n## V395 '+at+'\n\n'+report+'\n').encode()
new={'GOAL_STATE.json':newstate,'SOURCE_LOCK.json':newlock,'EXECUTION_LOG.md':log}
for name,raw in new.items():
    temp=ROOT/('V395_NEXT_'+name);write(temp,raw)
assert all(digest((ROOT/n).read_bytes())==h for n,h in EXPECTED.items())
for name in new:os.replace(ROOT/('V395_NEXT_'+name),ROOT/name)
receipt={'state':'COMPLETE','event':key,'old_sha256':EXPECTED,'new_sha256':{n:digest(raw) for n,raw in new.items()},'items':items,'snapshots':snapshots}
write(ROOT/'R56_V20_CUSTODY109_KEEPER_TERMINATION_LEDGER_V1.json',(json.dumps(receipt,indent=2)+'\n').encode())
print(json.dumps({'state':event['state'],'new_sha256':receipt['new_sha256'],'stream_calls':audit['stream_read_calls'],'stream_requests':audit['stream_read_request_bytes']}))
