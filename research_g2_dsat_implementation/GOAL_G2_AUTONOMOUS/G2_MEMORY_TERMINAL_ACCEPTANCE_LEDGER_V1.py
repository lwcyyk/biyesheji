"""Validate actual memory/terminal controls and produce a bounded research evidence matrix."""
import decimal,hashlib,json,os
from pathlib import Path
R=Path(__file__).resolve().parent;D=R/'G2_MEMORY_TERMINAL_FIXTURE_V1'
EXPECTED={'GOAL_STATE.json':'ee9f37f2a6b8720a0cc2548117e623f144a618cf4b3e1322a46392c8dcfd4d16',
 'SOURCE_LOCK.json':'699aecf6e76d4fd34770f8d992e190a3e48ac7efe223b972ee218f37cc2139ac',
 'EXECUTION_LOG.md':'9859711b29eccdd1a4f9742288a0d8c8f545aa07fc2a4afd26c2b249af43c3cf'}
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def write(p,b):
    with p.open('xb') as f:f.write(b);f.flush();os.fsync(f.fileno())
def pin(p):
    b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':sha(b)}
a=read(D/'actual.json');admit=read(D/'admission.json');source=read(D/'sources.before_release.json')
assert a['state']=='PASS_SCOPED_TWO_INDEPENDENT_CASES' and a['source_first_final_count']==109 and a['source_final_live']==0
assert a['new_jobs']==a['formal_native_starts']==a['V3_reruns']==0 and len(a['cases'])==2
assert sha((D/'child.py.txt').read_bytes())==admit['child_sha256']
assert len(source['first'])==len(source['final'])==109 and source['all_case_originals_terminal']
for first,final in zip(source['first'],source['final']):
    assert first['identity']==final['identity'] and first['bytes']==final['bytes']
assert a['counter']['native_charges']<=4096 and a['counter']['requested_bytes']<=33554432
cases=[]
for c in a['cases']:
    assert c['state']=='PASS_SCOPED' and c['original_handle_released_after_terminal_and_EOF']
    assert c['initial']['pid']==c['terminal']['pid'] and c['initial']['created']==c['terminal']['created']
    assert c['initial']['original_handle']==c['terminal']['original_handle'] and int(c['terminal']['exited'])>int(c['initial']['created'])
    assert c['initial']['in_job'] is True and c['terminal']['in_job'] is True
    assert c['exit']==(0 if c['case']=='NORMAL_RELEASE' else 0xCC025502)
    assert c['planned_stop_calls']==(0 if c['case']=='NORMAL_RELEASE' else 1)
    assert c['ready']['code_sha256']==admit['child_sha256'] and c['ready']['pid']==c['initial']['pid']
    for part in ('stdout','stderr'):
        raw=(D/(c['case']+'.'+part+'.raw')).read_bytes()
        assert len(raw)==c[part]['bytes'] and sha(raw)==c[part]['sha256'] and c[part]['eof']
    assert c['baseline']['returned'] and c['held']['returned'] and c['terminal_memory']['returned']
    assert c['terminal_memory']['peak_working']>=c['held']['peak_working']
    assert c['terminal_memory']['peak_pagefile']>=c['held']['peak_pagefile']
    duration=str(decimal.Decimal(c['end_monotonic_ns']-c['start_monotonic_ns'])/decimal.Decimal(1000000000))
    cases.append({'case':c['case'],'pid':c['initial']['pid'],'created':c['initial']['created'],'exit':c['exit'],
       'current_working_at_hold':c['held']['working'],'lifetime_peak_working_terminal':c['terminal_memory']['peak_working'],
       'current_working_terminal':c['terminal_memory']['working'],'lifetime_peak_pagefile_terminal':c['terminal_memory']['peak_pagefile'],
       'private_delta_hold':c['private_delta_held'],'counterexample_current_vs_peak_gap':c['terminal_memory']['peak_working']-c['terminal_memory']['working'],
       'normal_or_planned_stop_to_EOF_scoped_seconds':duration,'both_EOF':True,'original_handle_closed_after_evidence':True})
fallacies=[
 {'type':'Simpson paradox','assessment':'NOT_APPLICABLE','basis':'two named within-process control paths; no pooled population trend'},
 {'type':'Ecological fallacy','assessment':'SCOPE_LIMITED','basis':'conclusions apply to these process lifetimes, not all users/builds or full workload trees'},
 {'type':'Berkson selection','assessment':'EXPLORATORY_LIMIT','basis':'fixed qualified runtime and one allocation size selected; no population-frequency inference'},
 {'type':'Collider bias','assessment':'NOT_APPLICABLE','basis':'no adjusted observational regression or conditioning model'},
 {'type':'Base-rate neglect','assessment':'NOT_APPLICABLE','basis':'no diagnostic probability/sensitivity estimate'},
 {'type':'Regression to mean','assessment':'NOT_USED','basis':'no selecting extreme cases or claiming statistical improvement'},
 {'type':'Survivorship bias','assessment':'FAILURES_RETAINED','basis':'V2 UNKNOWN and V3 observer command failure retained alongside successes'},
 {'type':'Look-elsewhere','assessment':'NO_SIGNIFICANCE_CLAIM','basis':'no p-values or selected significant metrics'},
 {'type':'Forking paths','assessment':'ITERATION_DISCLOSED','basis':'engineering revisions and one-shot quotas exposed; no preregistered general causal effect claimed'},
 {'type':'Correlation/causation','assessment':'BOUNDED_CONTROL_OBSERVATION','basis':'16MiB intervention and collection order explicit; no universal performance or enforcement claim'},
 {'type':'Reverse causality','assessment':'TEMPORAL_ORDER_CAPTURED','basis':'baseline, held allocation, release/stop, terminal query, EOF and close order preserved'}]
assert len(fallacies)==11
audit={'schema':'g2-memory-terminal-acceptance/1','client_date':'2026-12-02','state':'PASS_SCOPED_ORIGINAL_HANDLE_MEMORY_AND_TERMINAL_OBSERVATIONS',
 'cases':cases,'allocation_bytes':16777216,'per_case_runs':1,'independent_cases':2,'automatic_retries':0,
 'runtime_source_pins_first_final':109,'source_final_live':0,'scope':'owner-side infrastructure fixture, fixed synthetic bytes; no account login or business workload',
 'memory_peak_after_exit_observed':True,'continuous_R5_enforcement':False,'formal_workload_tree_R5':'UNKNOWN',
 'terminal_fields_before_handle_close':True,'full_failure_domain_R8':'UNKNOWN',
 'duration_scope':'parent case-start to terminal memory and both raw-stream seals; original-handle close/final case-record seal follow in program order',
 'source_meter':a['counter'],'source_meter_is_complete_all_owner_IO':False,
 'counterexample':'terminal current WorkingSet is not an upper bound on the same process lifetime PeakWorkingSet in these two cases',
 'reproducibility':'CANNOT_VERIFY_REPEATED_RUN_NOT_PERFORMED; source/input artifacts permit a future separately authorized exact-scope replication',
 'statistical_inference':'none; one run per fixed case, no p-value/CI/population claim','fallacy_scan_coverage':'11/11','fallacy_scan':fallacies,
 'formal_native_starts':0,'formal_native_remaining':1,'V3_component_reruns':0,'whole_goal_complete':False}
ap=R/'G2_MEMORY_TERMINAL_ACCEPTANCE_V1.json';write(ap,(json.dumps(audit,indent=2)+'\n').encode())
claims=[
 {'id':'C_CC02_RECOVERY','status':'ACTUAL_SCOPED_PASS','claim':'two frozen early-refusal Policy cases recovered the respective original bytes under actual Windows custody',
  'evidence':['CC02_FORMAL_ACTUAL_TWO_CASE_FINAL_ACCEPTANCE_V2.json'],'scope':'156 checks; exact accepted session/build; no Native business Job or Approval body read'},
 {'id':'C_SOURCE_NORMAL','status':'ACTUAL_SCOPED_PASS','claim':'109 source copies stayed bound through four diagnostic receivers and were released after known terminals/EOF',
  'evidence':['R56_V3_EMPIRICAL_ACCEPTANCE_V1.json'],'scope':'published V3, fixed metadata roles within inherited tool Job; formal H/L/W source reads not replaced'},
 {'id':'C_SOURCE_STOP','status':'ACTUAL_SCOPED_PASS','claim':'source copies continued after planned keeper termination until an independently created leaf terminated',
  'evidence':['R56_V20_CUSTODY109_KEEPER_TERMINATION_V2/actual.json'],'scope':'V2 planned keeper stop; external supervisor alive; no supervisor-death theorem'},
 {'id':'C_MEMORY_PROXY_COUNTEREXAMPLE','status':'ACTUAL_COUNTEREXAMPLE','claim':'terminal current working set understated captured lifetime peak on the same original process handle',
  'evidence':['G2_MEMORY_TERMINAL_ACCEPTANCE_V1.json'],'scope':'two fixed 16MiB controls; current Windows/private Py312; no statistical generalization'},
 {'id':'C_TERMINAL_COLLECTION','status':'ACTUAL_SCOPED_PASS','claim':'normal and planned-stop original identities/exit codes/memory returns and raw EOF were sealed before handle release',
  'evidence':['G2_MEMORY_TERMINAL_ACCEPTANCE_V1.json'],'scope':'two bounded controls; complete all-path 120s/RSS enforcement still unproved'},
 {'id':'C_COMPLETE_BUDGET','status':'UNPROVEN','claim':'complete evidence and source demand fits the unchanged total budgets for the formal entire workflow',
  'evidence':['R56_V3_EMPIRICAL_ACCEPTANCE_V1.json','R56_NAMED_RECEIPT_V3_STATIC_COST_AUDIT_V1/actual.json'],
  'scope':'only conditional/static and measured component parts; no formal fit or actual-overrun conclusion'}]
matrix={'schema':'g2-empirical-research-claim-matrix/1','client_date':'2026-12-02','verification_status':'ANALYZED',
 'claims':claims,'no_novel_mechanism_or_general_cost_separation_claim':True,'repeatability_status':'NOT_RERUN',
 'failure_records_retained':['R56_NAMED_RECEIPT_ISSUER_LIVE_CONTROL_V1/custody.unknown.json','R56_V3_MEMORY_OBSERVER_INTAKE_FAILURE_V1.json'],
 'unresolved':['formal whole source reuse','qualified formal allowed entry','continuous whole-tree R5 enforcement','all-path R8 and all R1-R8 account',
               'actual formal Native Job','actual formal 14/20','actual original 28/54']}
matrix_path=R/'G2_EMPIRICAL_RESEARCH_CLAIMS_V1.json';write(matrix_path,(json.dumps(matrix,indent=2)+'\n').encode())
lines=['## Material Passport','','- Origin Skill: academic-research-suite / experiment-agent','- Origin Mode: validate',
       '- Origin Date: 2026-12-02','- Verification Status: ANALYZED','- Version Label: g2_memory_terminal_v1','','## 本轮实证范围','',
       '两个独立具名控制各运行一次，固定触页16MiB。沿用普通基础设施宿主和私有Py312，合成数据不含生产业务或原件。',
       '109项来源在创建前按冻结目录核验并持有，原进程柄覆盖整个观察与终态采集，全部来源最后释放。','',
       '| 案例 | 退出码 | 保持分配时当前WS | 终态生命周期峰值WS | 终态当前WS | 终态峰值Pagefile |','|---|---:|---:|---:|---:|---:|']
for c in cases:lines.append('| '+c['case']+' | '+str(c['exit'])+' | '+str(c['current_working_at_hold'])+' | '+str(c['lifetime_peak_working_terminal'])+' | '+str(c['current_working_terminal'])+' | '+str(c['lifetime_peak_pagefile_terminal'])+' |')
lines += ['','数值单位为字节。终态查询成功且峰值保留，但当前工作集已降至32768字节。',
 '这两条实际控制反驳“终态当前工作集能够上界该进程完整生命周期峰值”的断言；它们未证明连续内存强制限制。',
 '正常/预定停止的身份、真实退出码、原始stdout/stderr及EOF均在原柄释放前确认。',
 '所列单调时间只覆盖定义的案例区间，全部失败路径的严格120秒合同继续UNKNOWN。','',
 '## 统计与复现状态','',
 '每案例n=1，描述性记录；未计算p值、置信区间或总体效果。未为复现而重跑已完成额度。',
 'Reproducibility: CANNOT_VERIFY — repeated-run verification not performed。冻结源码、输入、命令和原始输出可供未来独立审签复现。',
 'Fallacy Scan: 11/11 checked；详细逐项评估见同名JSON，固定构建/输入域和工程迭代局限保留。','',
 '## 研究结论索引','',
 '原件恢复、来源正常保管与受控停止、终态采集和预算适用条件的证据分级见 G2_EMPIRICAL_RESEARCH_CLAIMS_V1.json。',
 'V3原诊断R5旁路缺测仍保留，本独立夹具只补充观察接口与收尾方法，未替代该次缺失样本。',
 '正式Native0/剩余1；14/20和原28/54尚未运行，完整G2目标未完成。']
mp=R/'G2_MEMORY_TERMINAL_RESEARCH_EVIDENCE_V1.md';write(mp,('\n'.join(lines)+'\n').encode())
paths=[Path(__file__),ap,matrix_path,mp,R/'G2_MEMORY_TERMINAL_FIXTURE_V1.py']
paths+=sorted(p for p in D.iterdir() if p.is_file());items=[pin(p) for p in paths]
old={n:(R/n).read_bytes() for n in EXPECTED};assert all(sha(old[n])==h for n,h in EXPECTED.items())
s=json.loads(old['GOAL_STATE.json']);lock=json.loads(old['SOURCE_LOCK.json'])
event={'schema':'g2-memory-terminal-research-ledger/1','client_date':'2026-12-02','state':audit['state'],'items':items,
 'scheduler_status_observed':'active','independent_cases':2,'per_case_starts':1,'original_handles_terminal_EOF_released':True,
 'source_final_live':0,'terminal_peak_query':'ACTUAL_SUCCESS_BOTH','R5_continuous_enforcement':False,'R8_all_paths':'UNKNOWN',
 'formal_Native_starts':0,'formal_Native_remaining':1,'V3_reruns':0,'whole_goal_complete':False}
snapshots={}
for n,b in old.items():p=R/('V408_PRE_'+n);write(p,b);snapshots[n]=pin(p)
key='g2_memory_terminal_empirical_acceptance_v1';assert key not in s and key not in lock
s[key]=lock[key]=event;s['goal_status']='INCOMPLETE';s['G2_GOAL_COMPLETED']=False
s['phase_reason']='实证推进：V3具名绑定正常路径已通过且额度余0；独立16MiB正常/预定停止两案取得原柄终态/退出码/生命周期峰值及EOF，来源109最终0。终态当前WS不能上界生命周期峰值的反例已封存。连续R5强制限制和全路径R8/联合资源/正式入口仍待证，Native0/余1，14/20和28/54未运行。'
s['goal_runtime_bookkeeping'].update(goal_status_in_thread='active',this_turn=key)
s['completed_tasks'].append('V408: independent fixed-memory normal/planned-stop controls passed; terminal lifetime peaks and raw EOF before original close observed, claims scoped; no V3 rerun or business Job.')
ns=(json.dumps(s,ensure_ascii=False,indent=2)+'\n').encode()
lock['bind_goal_state']={'path':str(R/'GOAL_STATE.json'),'bytes':len(ns),'sha256':sha(ns)}
lock['previous_goal_lock_pin']={**snapshots['SOURCE_LOCK.json'],'lifecycle':'IMMUTABLE_V408_PRE_SNAPSHOT'}
nl=(json.dumps(lock,ensure_ascii=False,indent=2)+'\n').encode();log=old['EXECUTION_LOG.md']+('\n\n## V408 2026-12-02\n\n'+ '\n'.join(lines)+'\n').encode()
updates={'GOAL_STATE.json':ns,'SOURCE_LOCK.json':nl,'EXECUTION_LOG.md':log}
for n,b in updates.items():write(R/('V408_NEXT_'+n),b)
assert all(sha((R/n).read_bytes())==h for n,h in EXPECTED.items())
for n in updates:os.replace(R/('V408_NEXT_'+n),R/n)
receipt={'state':'COMPLETE','event':key,'old_sha256':EXPECTED,'new_sha256':{n:sha(b) for n,b in updates.items()},'snapshots':snapshots,'items':items}
write(R/'G2_MEMORY_TERMINAL_ACCEPTANCE_LEDGER_V1.json',(json.dumps(receipt,indent=2)+'\n').encode())
print(json.dumps({'state':audit['state'],'cases':2,'terminal_peak_returns':2,'counterexample':True,'formal_native_remaining':1,
 'new_sha256':receipt['new_sha256']}))
