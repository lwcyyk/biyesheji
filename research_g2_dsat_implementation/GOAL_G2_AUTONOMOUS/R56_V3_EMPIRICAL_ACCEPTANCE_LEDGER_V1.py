"""Audit the one actual V3 metadata attempt and preserve failed R5 observer intake."""
import decimal,hashlib,json,os
from pathlib import Path
R=Path(__file__).resolve().parent;D=R/'R56_NAMED_RECEIPT_ISSUER_LIVE_CONTROL_V2'
EXPECTED={'GOAL_STATE.json':'ea442e87adfcdfa3305ee7d4c465e85932d7d43aacd5ec972657877cd5c93483',
 'SOURCE_LOCK.json':'92363abe5f611ba7a460679fbee2f42fe038ec1b2628bb5f3ebd1c73b10c6d5d',
 'EXECUTION_LOG.md':'7cbb8b6b0be7c464d7c04217c6cba28399c61415a6d01fe40cfeb15f86ee7a0b'}
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def write(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
def pin(p):
    b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':sha(b)}
a=read(D/'actual.json');launch=read(D/'launcher.actual.json');before=read(D/'custody.before_release.json')
assert a['state']=='PASS_SCOPED_NAMED_ISSUER_METADATA_FIXTURE' and launch['state']=='PASS_SCOPED_ELEVATED_GUARD'
assert launch['exit']==a['guard_exit']==0 and launch['same_original_supervisor'] and launch['original_supervisor_handle_closed']
assert a['guard_starts']==1 and a['formal_native_starts']==a['formal_admission_calls']==0 and a['historical_w_workload_retried'] is False
assert a['guard_same_original_identity'] and a['guard_both_streams_eof'] and a['guard_original_handle_closed']
assert a['guard_initial']['in_job'] is True and a['guard_terminal']['in_job'] is True
f=a['guard_final'];assert f['verified']==f['final_verified']==f['closed']==109 and f['sections_closed']==20
assert f['state']=='PASS_SCOPED' and f['role_process_starts']==f['role_results']==4
assert f['receipt_pipe_calls']==66 and f['receipt_pipe_read_requests']==6208
c=a['source_custody'];assert c['first']==c['final']==before['first']==before['final']
assert len(c['first'])==len(c['closes'])==109 and c['live_handles']==0 and c['copies']==[]
assert all(x['returned'] for x in c['closes']) and c['native_calls']==872 and c['read_requests']==12208
assert sha((D/'custody.before_release.json').read_bytes())==c['before_release_record']['sha256']
for key,filename in [('guard_ready_raw','guard.ready.raw'),('guard_stdout','guard.stdout.raw'),('guard_stderr','guard.stderr.raw')]:
    b=(D/filename).read_bytes();assert len(b)==a[key]['bytes'] and sha(b)==a[key]['sha256']
roles=[];total_wire=total_native=total_requests=total_raw=0
for role,row in a['roles'].items():
    n=row['native'];r=row['receiver'];assert n['exit']==0 and n['stdout_eof'] and n['stderr_eof']
    assert int(n['exited'])>int(n['created'])>0 and r['pid']==n['pid'] and r['created']==n['created']
    assert r['issuer_pid']==a['guard_initial']['pid'] and r['issuer_created']==a['guard_initial']['created']
    assert r['issuer_token']=={'type':1,'elevated':1,'appcontainer':0} and r['stdin_access']==0x120089
    assert r['remaining_owned']==r['pending_frames']==0 and r['stdin_closed_by_owning_wrapper']
    assert r['formal_authority'] is False and r['formal_admission_called'] is False and r['source_body_reads_replaced'] is False
    for part in ('stdout','stderr','receipt_raw'):
        filename=role+'.'+('receipt' if part=='receipt_raw' else part)+'.raw';b=(D/filename).read_bytes()
        assert len(b)==row[part]['bytes'] and sha(b)==row[part]['sha256']
    wire=(D/(role+'.receipt.raw')).read_bytes();assert wire==bytes.fromhex(r['receipt_raw_hex'])
    packet=json.loads(wire);assert len(packet['records'])==16 and packet['issuer_created']==a['guard_initial']['created']
    assert r['receipt_eof_error']==109 and len(wire)<=4096
    roles.append({'role':role,'pid':n['pid'],'created':n['created'],'exited':n['exited'],'exit':0,
                  'stdout':row['stdout'],'stderr':row['stderr'],'stdout_eof':True,'stderr_eof':True,
                  'receipt':row['receipt_raw'],'native_calls':r['receiver_native_calls'],'requests':r['receiver_requested_bytes']})
    total_wire+=len(wire);total_native+=r['receiver_native_calls'];total_requests+=r['receiver_requested_bytes']
    total_raw+=row['stdout']['bytes']+row['stderr']['bytes']
assert (total_wire,total_native,total_requests)==(16299,396,27680)
events=[json.loads(x) for x in (D/'events.jsonl').read_bytes().splitlines()]
ns=events[-1]['monotonic_ns']-events[0]['monotonic_ns'];assert ns>0
qpc_scope=str(decimal.Decimal(ns)/decimal.Decimal(1000000000))
fixed=24757625;thread_exit_queries=16;drain=total_raw+4*f['role_poll_calls']
assert fixed+thread_exit_queries+drain==f['read_requests']==24796771
failed=read(R/'R56_V3_MEMORY_OBSERVER_INTAKE_FAILURE_V1.json')
assert failed['script_body_started'] is False and not(R/'R56_V3_EXTERNAL_MEMORY_OBSERVER_V1'/'actual.json').exists()
audit={'schema':'r56-v3-actual-metadata-acceptance/1','client_date':'2026-12-02','state':'PASS_SCOPED_ACTUAL_NAMED_ISSUER_METADATA',
 'guard_identity':a['guard_initial'],'guard_terminal':a['guard_terminal'],'guard_exit':0,
 'supervisor_identity':{'pid':launch['pid'],'initial':launch['initial'],'terminal':launch['terminal'],'exit':0},
 'roles':roles,'all_originals_terminal':True,'all_streams_EOF':True,'original_handles_released':True,
 'keeper_sources_first_final_closed':109,'sections_closed':20,'independent_source_copy_peak':109,'independent_copy_final_live':0,
 'before_release_record':c['before_release_record'],'receipt_wire_total':total_wire,'all_sixteen_original_fields_preserved_each':True,
 'guard_request_bill':{'actual_requested':f['read_requests'],'prior_listed_fixed_subset':fixed,
    'additional_receipt_thread_exit_queries':thread_exit_queries,'role_raw_payload_reads':total_raw,
    'peek_requests':4*f['role_poll_calls'],'exact_same_run_sum':fixed+thread_exit_queries+drain},
 'guard_metered_fs_charges':f['fs_calls'],'guard_crypto_tags':f['crypto_calls'],'guard_security_tags':f['security_calls'],
 'guard_clock_tags':f['clock_calls'],'source_copy_metered_charges':872,'source_copy_requests':12208,
 'self_pin':a['self_pin_cost'],'receivers_native_calls':total_native,'receivers_native_requests':total_requests,
 'original_controller_snapshot_requests_not_in_its_counter':131144,
 'outer_event_file_read_requests':launch['event_read_requests'],
 'all_API_tag_counters_additive':False,'complete_joint_account':'UNKNOWN_EXCLUDES_PREFIX_IMPORTS_STREAM_IO_AND_OTHER_OWNERS',
 'R8_same_supervisor_event_interval_seconds':qpc_scope,
 'R8_interval_scope':'first GUARD_PIN_ISSUED to SUPERVISION_TERMINAL in same monotonic clock; prefix and final seal excluded',
 'R5':'UNKNOWN_OBSERVER_COMMAND_DID_NOT_START','R5_missing_is_zero':False,'R5_continuous_enforcement':False,
 'observer_failure_preserved':pin(R/'R56_V3_MEMORY_OBSERVER_INTAKE_FAILURE_V1.json'),
 'actual_environment':'all experimental processes retained inherited tool Job; existing owner infrastructure; no production data',
 'old_V2_unknown_retried':False,'V3_attempts_started':1,'V3_remaining':0,'formal_source_read_credit':0,
 'formal_source_authority':'MECHANICAL_BINDING_PASSED; FORMAL_PROCESS_TREE_AND_REUSE_STILL_NOT_INTEGRATED',
 'formal_native_starts':0,'formal_native_remaining':1,'R56_14_20':'NOT_RUN','original_28_54':'NOT_RUN','whole_goal_complete':False}
ap=R/'R56_V3_EMPIRICAL_ACCEPTANCE_V1.json';write(ap,(json.dumps(audit,indent=2)+'\n').encode())
report=f'''# V407：V3 单次实证结果

冻结入口完成一次，状态 PASS_SCOPED_ACTUAL_NAMED_ISSUER_METADATA。
守卫和四个元数据角色均退出0，原进程身份/创建与退出时刻、stdout/stderr原文和双路EOF全部核对。
发行者PID/出生时刻/提升主令牌/SID/保护映像绑定一致，接收柄权限精确0x120089。
四帧完整16项记录合计16299字节，逐帧原文与SHA封存。
109来源的守卫首末检查及关闭通过；独立复制109份，关闭前记录已同步，最后活体0。

守卫读取请求24796771字节，已与同一次原始数据精确对齐：
原列固定部分24757625 + 写线程退出码查询16 + 原文排空38546 + Peek查询584。
接收端原生调用396、请求27680；副本段872收费/12208字节；自身映像固定20收费/250073字节。
这些独立部分仍需并入包括启动、导入、流收集和外围所有者的完整账，标签计数不能直接相加。

同一监督者单调事件区间为{qpc_scope}秒，范围从GUARD_PIN_ISSUED至SUPERVISION_TERMINAL；
前缀初始化及最后封存不在该区间。该次正常路径完整终态通过，全部失败域的R8资格继续待证。

旁路R5观察命令因PowerShell未解析无路径限定的脚本名而未执行，原始工具错误已保留。
本次R5记UNKNOWN缺测，缺测值不写0；本次诊断不会为补内存样本而重跑。
后续内存/强停观察须采用独立具名、独立额度的合格夹具，并分别报告覆盖范围。

V3额度已使用1、剩余0；原V2 UNKNOWN保留。正式Native启动0、剩余1，正式14/20和原28/54未运行。
本结果证明当前构建的具名元数据绑定及来源保管正常路径；正式来源复用和全R1–R8仍未闭合。
'''
mp=R/'R56_V3_EMPIRICAL_ACCEPTANCE_V1.md';write(mp,report.encode())
paths=[Path(__file__),ap,mp,R/'R56_V3_EXTERNAL_MEMORY_OBSERVER_V1.ps1',R/'R56_V3_MEMORY_OBSERVER_INTAKE_FAILURE_V1.json']
paths+=sorted(p for p in D.iterdir() if p.is_file())
items=[pin(p) for p in paths]
old={n:(R/n).read_bytes() for n in EXPECTED};assert all(sha(old[n])==h for n,h in EXPECTED.items())
s=json.loads(old['GOAL_STATE.json']);lock=json.loads(old['SOURCE_LOCK.json'])
event={'schema':'g2-v3-empirical-acceptance-ledger/1','client_date':'2026-12-02','state':audit['state'],'items':items,
 'scheduler_status_observed':'active','V3_starts':1,'V3_remaining':0,'diagnostic_receivers_exit_zero':4,
 'source_copy_final_live':0,'R5':'UNKNOWN_NOT_OBSERVED','R8_normal_originals_and_streams':'PASS_SCOPED',
 'source_read_credit':0,'whole_R1_R8':'UNKNOWN','formal_Native_starts':0,'formal_Native_remaining':1,'whole_goal_complete':False}
snapshots={}
for n,b in old.items():p=R/('V407_PRE_'+n);write(p,b);snapshots[n]=pin(p)
key='r56_v3_empirical_acceptance_v1';assert key not in s and key not in lock
s[key]=lock[key]=event;s['goal_status']='INCOMPLETE';s['G2_GOAL_COMPLETED']=False
s['V3_current_metadata_quota']={'starts':1,'remaining':0,'state':'TERMINAL_PASS_SCOPED','evidence':pin(ap),'automatic_retry':False}
s['phase_reason']='新实证授权下冻结V3一次诊断通过：四接收角色退出0/EOF、发行者绑定、109源首末与副本最终0均核验。R5旁路命令未启动，缺测保留；正常R8终态已证，完整R1–R8和正式来源复用仍待。V3余0，正式Native0/余1，14/20及28/54未运行。'
s['goal_runtime_bookkeeping'].update(goal_status_in_thread='active',this_turn=key)
s['completed_tasks'].append('V407: actual one-shot V3 named issuer/receiver metadata PASS; raw streams and 109-source cleanup verified; R5 observer intake failure retained, no rerun.')
ns=(json.dumps(s,ensure_ascii=False,indent=2)+'\n').encode()
lock['bind_goal_state']={'path':str(R/'GOAL_STATE.json'),'bytes':len(ns),'sha256':sha(ns)}
lock['previous_goal_lock_pin']={**snapshots['SOURCE_LOCK.json'],'lifecycle':'IMMUTABLE_V407_PRE_SNAPSHOT'}
nl=(json.dumps(lock,ensure_ascii=False,indent=2)+'\n').encode();log=old['EXECUTION_LOG.md']+('\n\n## V407 2026-12-02\n\n'+report+'\n').encode()
updates={'GOAL_STATE.json':ns,'SOURCE_LOCK.json':nl,'EXECUTION_LOG.md':log}
for n,b in updates.items():write(R/('V407_NEXT_'+n),b)
assert all(sha((R/n).read_bytes())==h for n,h in EXPECTED.items())
for n in updates:os.replace(R/('V407_NEXT_'+n),R/n)
receipt={'state':'COMPLETE','event':key,'old_sha256':EXPECTED,'new_sha256':{n:sha(b) for n,b in updates.items()},'snapshots':snapshots,'items':items}
write(R/'R56_V3_EMPIRICAL_ACCEPTANCE_LEDGER_V1.json',(json.dumps(receipt,indent=2)+'\n').encode())
print(json.dumps({'state':audit['state'],'V3_remaining':0,'formal_native_remaining':1,'new_sha256':receipt['new_sha256']}))
