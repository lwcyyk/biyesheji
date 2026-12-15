"""Derive research-only qualification and formal-only approval data; no model run."""
import ast
import hashlib
import json
from INITIALIZE_REVIEW import ROOT,PREVIOUS,OUT,E,RUNTIME,read,sha,record,save,copy

def main():
    assert read(E/'INITIAL_CHECK.json')['all_prior_unchanged']==10898
    platform=read(E/'READ_ONLY_PLATFORM_RESULTS.json')
    assert platform['Linux_queries']==platform['WSL_distribution_starts']==0
    rows={r['id']:r for r in platform['records']}
    assert rows['H03_WSL_RUNNING']['exit_code']==0 and not rows['H03_WSL_RUNNING']['stdout_text'].strip()
    paths=read(E/'HOST_TARGET_PATHS.json')['targets']
    volumes=read(E/'HOST_FILESYSTEM_METADATA.json')['records']
    mapping=json.loads(rows['H07_HOST_DISK_MAPPING']['stdout_text'])
    assert len(volumes)==1 and volumes[0]['drive']=='D:' and volumes[0]['filesystem']=='NTFS'
    assert all(p['path'].replace('\\','/').startswith('D:') for p in paths)
    assert len(mapping)==1 and mapping[0]['Drive']=='D:'
    save('BOOTSTRAP_PLATFORM_OBSERVATION.json',{'kind':'TOOL_OBSERVATION_ONLY',
        'tool_chunk_id':'173b9b','argv':['C:\\Windows\\system32\\wsl.exe','--list','--running','--quiet'],
        'host_user':'小豆子\\a1887','SID':'S-1-5-21-3999791725-3004789629-844009965-1001',
        'preceding_utc_observed':'2026-11-16T11:26:24.3006057Z','end_utc':None,
        'exit_code':0,'running_stdout_observed':'','linux_boot_id':None,
        'raw_command_stream_separately_captured':False,
        'scope':'initial nonactivation decision; complete later collector records are primary metadata evidence'})
    reports=['FINAL_DECISION.md','B1_MINIMAL_CONTRACT_APPROVAL.md','B1_PHYSICAL_PROVIDER_INVENTORY.md',
        'B1_PHYSICAL_RESERVE_REQUIREMENTS.md','B1_INDEPENDENT_EXIT_WITNESS.md','B1_FAILURE_DOMAIN_ANALYSIS.md','B1_PROVIDER_DECISION.md']
    inputs=[(PREVIOUS,n) for n in reports]
    inputs +=[(ROOT/'DCL-R6-B1-CloseReserve-Contract','FINAL_DECISION.md'),
        (ROOT/'DCL-R6-B1-ApprovalGate','FINAL_DECISION.md'),(ROOT/'DCL-R6-ResidualBounds-Decision','FINAL_DECISION.md')]
    inputs +=[(PREVIOUS,'evidence/'+n) for n in ('PHYSICAL_PROVIDER_INVENTORY.json','OBSERVER_CAPABILITIES.json',
        'EVIDENCE_REQUIREMENTS_18.json','MINIMUM_WIRE_AND_METADATA_ALGEBRA.json','INDEPENDENT_EXIT_WITNESS_MATRIX.json',
        'FAILURE_DOMAIN_MATRIX.json','RESOURCE_IMPACT_MODEL.json','BASELINE_G_AND_SEPARATION.json','CONTRACT_BINDING.json')]
    inputs +=[(ROOT/'DCL-R6','R6_'+n+'.md') for n in ('F1_SPECIFICATION','F4_SPECIFICATION','FORMAL_MODEL_MAPPING','VERIFICATION_SCOPE')]
    inputs +=[(PREVIOUS,'proposals/B1_STORAGE_WITNESS_CONTRACT_DRAFT.json')]
    copies=[]
    for base,relative in inputs:
        source=base/relative;target=E/'PRIOR_INPUT_COPIES'/base.name/relative
        copy(source,target);assert sha(source)==sha(target)
        copies.append({'original':record(source),'copy':str(target)})
    save('PRIOR_INPUT_COPY_LOCK.json',{'priority_reports':10,'files':copies})
    bounds=read(PREVIOUS/'evidence/MINIMUM_WIRE_AND_METADATA_ALGEBRA.json')
    facts={'schema':'DCL-TCBQ-NEW-FACTS/1','new_platform_evidence':True,
        'new_provider_evidence':'NO_NEW_PROVIDER_EVIDENCE','qualification':'TCB_PROVIDER_NOT_IDENTIFIED',
        'read_only_command_count':len(rows),'bootstrap_host_query_count':1,'all_host_query_invocations':len(rows)+1,
        'WSL_host_metadata_query_invocations':5,'Linux_queries':0,'Linux_boot_id':None,
        'WSL_target':'Ubuntu-24.04','WSL_state':'Stopped','installed_WSL_version':'2.7.14.0',
        'installed_kernel_report':'6.18.33.2-2; version-report only, not a running Linux boot',
        'registered_VHD':next(p for p in paths if p['kind']=='registered_VHD_candidate'),
        'host_control':next(p for p in paths if p['kind']=='host_control')['path'],
        'host_filesystem':volumes[0], 'host_disk_mapping':mapping,
        'same_host_volume_and_partition':True,'independent_physical_fault_domain_proved':False,
        'NTFS_quota_interface_support':True,'NTFS_active_quota_state':None,
        'NTFS_quota_query':{'exit_code':rows['H_QUOTA_D']['exit_code'],'raw_error':rows['H_QUOTA_D']['stdout_text'].strip()},
        'guest_FS_type':None,'guest_mount_backend':None,'guest_inode_state':None,'guest_quota_state':None,
        'guest_preallocation_capability':None,'guest_delalloc_COW_profile':None,
        'protected_data_inode_metadata_floor':None,'Receiver_current_unit_observation':None,
        'query_elapsed_seconds_sum':sum(r['elapsed_seconds'] for r in rows.values()),
        'query_raw_bytes':sum(r['stdout_bytes']+r['stderr_bytes'] for r in rows.values()),
        'query_CPU_memory_FD_peak':None,
        'qualification_stop':'No provider guarantee or new Linux observation acquired; reuse prior seven/six inventories without another producer audit.'}
    save('NEW_PLATFORM_FACTS.json',facts)
    plans=[
        {'id':'P1','actor':'existing RootIPC/BC.Store','capability':'known frozen publication sequence; guest backend currently unqueried',
         'missing':'pre-admission protected data+inode+directory+journal/COW/temp floor and exclusion certificate',
         'physical_provider':None,'witness_provider':None,'reuse':'conditional added duty only','status':'UNQUALIFIED'},
        {'id':'P2','actor':'existing coordinator and systemd','capability':'frozen parent waitpid / pidfd / service main fields; current unit not queried',
         'missing':'prebound Receiver InvocationID/main identity and durable commit before GC/reboot on protected storage',
         'physical_provider':None,'witness_provider':None,'reuse':'prefer named existing actors after qualification','status':'UNQUALIFIED'},
        {'id':'P3','actor':'existing Windows host entry/finalizer','capability':'actual control path plus WSL client wait; current WSL stopped',
         'missing':'precise Receiver outcome source and protected durable channel; same D: partition shares capacity/device failure',
         'physical_provider':None,'witness_provider':None,'reuse':'host receipt handling only under a new explicit duty','status':'UNQUALIFIED'},
        {'id':'P4','actor':'new independent duty bearer if reuse cannot qualify','capability':'not deployed or selected',
         'missing':'exact actor/permission/process lifecycle/resource/domain contract and approval',
         'physical_provider':None,'witness_provider':None,'reuse':'last resort contract; no daemon required by evidence yet','status':'UNSELECTED'}]
    save('PROVIDER_QUALIFICATION.json',{'reused_previous_storage_candidates':7,'reused_previous_observer_classes':6,
        'plans':plans,'qualified_physical_providers':0,'qualified_Receiver_retention_providers':0,
        'primary_status':'TCB_PROVIDER_NOT_IDENTIFIED','contract_activation':'BLOCKED','B1_admission':'B1_BLOCKED_BY_CLOSE_RESERVE'})

    inputs6=['NORMAL','MAIN_EXHAUSTED','ZERO_USABLE_INODES','DATA_OR_METADATA_ENOSPC','EIO','ROOT_DEATH']
    storage=[
        {'id':'S1','candidate':'precreated protected durable slots / bounded WAL',
         'first_inode_condition':'precreate and sync all actual objects/directories before main; close uses already-qualified objects',
         'atomicity':'fixed-slot crash protocol or original-name projection must be separately proved; present RootIPC106 still creates a fresh temp',
         'risks':'torn overwrite, generation replay, hole-punch/truncate, COW/thin host allocation and provider loss',
         'interface_change_required':'likely; exact adapter/source/collector scope unapproved'},
        {'id':'S2','candidate':'provider floor preserving original RootIPC publication',
         'first_inode_condition':'provider certifies each new temp inode/dir operation despite ordinary resource pressure; zero usable inode for this publisher must be excluded by a protected pool',
         'atomicity':'retain full write/file fsync/rename/both directory fsync and same-st_dev',
         'risks':'quota maximum without minimum, ordinary writer intrusion, metadata/journal depletion, shared host capacity',
         'interface_change_required':'deployment/provider contract at minimum; no current certificate'},
        {'id':'S3','candidate':'independent protected evidence domain plus surviving observer',
         'first_inode_condition':'capture required minimum on qualified alternate provider if batch publication fails; durable shared STOP enforcement is a separate duty',
         'atomicity':'alternate receipt has its own commit protocol; current native waitpid/original paths remain mandatory until approved refinement',
         'risks':'same host partition is a common cause; loss of observer/store gives UNKNOWN',
         'interface_change_required':'new domain and receipt/stop semantics need exact trust and compatibility approval'}]
    cases=[]
    for s in storage:
        for kind in inputs6:
            conditions={
                'NORMAL':'qualified provider and observer survive; normal原件及顺序完整后可逐轴确认',
                'MAIN_EXHAUSTED':'fixed exception and H unwind assumed; ordinary writes excluded from protected floor',
                'ZERO_USABLE_INODES':s['first_inode_condition'],
                'DATA_OR_METADATA_ENOSPC':'only certified protected range/metadata pool or genuinely independent channel may promise retention; other axes UNKNOWN',
                'EIO':'no universal persistence success; local refusal/stop attempts separate from durable facts',
                'ROOT_DEATH':'named surviving observer+manager act and commit; missing parent raw wait status remains UNKNOWN'}
            cases.append({'candidate':s['id'],'input':kind,'allowed_guarantee':conditions[kind],
                'new_work':'local refusal where executing; cross-process denial requires actual shared marker/enforcer',
                'actual_stop':'requires surviving authorized stop actor, kernel/manager and bounded remaining window',
                'exit_confirmation':'identity-bound real observation; exact code only from legitimate status source',
                'durable_close':'conditional on selected provider certificate; absent certificate UNKNOWN',
                'native_seal':'original readiness/waitpid and separate capacity required','admin_archive':'later separately audited',
                'executed':False})
    save('STOP_FIRST_INODE_CONDITIONS.json',{'source_step':'root_ipc.py105-106 .publish.<pid>.<32hex> O_CREAT|O_EXCL',
        'previous_counterexample_repeated':False,'new_focus':'backend-specific necessary conditions, no renewed trace enumeration',
        'candidates':storage,'input_matrix':cases,'current_guarantee':False,
        'host_NTFS_4096_instantiates_guest_allocation_unit':False})
    subjects=[
        ('Receiver身份','STOP_ARMED tuple and prebound unit generation','existing Root/manager','original identity+boot/PID/start/InvocationID'),
        ('Receiver实际退出','pidfd readiness or systemd main-exit event','surviving coordinator/manager','kernel/manager fact, not self-tail prediction'),
        ('Receiver退出状态','unit ExecMainCode/Status or legitimate parent wait status','systemd/reaper only where actually sourced','exact instance-bound raw result'),
        ('受控子树组空','cgroup.events populated and group generation','existing Root/kernel/manager','payload scope only; not all Root roles'),
        ('systemd单位最终状态','Id/InvocationID/ExecMainPID/Code/Status/Result/time','existing manager','read before GC/reset/reboot and persist'),
        ('Root失效后的停止结果','manager stop + pidfd/cgroup observations','surviving Receiver/manager','actual actions and outcomes retained')]
    save('WITNESS_QUALIFICATION.json',{'facts':[{'fact':f,'raw_interface':i,'observation_provider':p,
        'input_and_binding':b,'persistent_provider':None,'independent_of_subject':'conditional on named observer survival',
        'independent_of_main_storage':False,'version_batch_binding':'required; live certificate absent',
        'GC_restart_loss':'possible until protected commit','on_missing':'UNKNOWN','current_Linux_observation':None}
        for f,i,p,b in subjects], 'host_client_exit_is_Receiver_waitpid':False,'group_empty_is_exact_exit_status':False,
        'new_Linux_witness_queries':0,'Receiver_retention_provider':None})
    save('RESOURCE_AND_CAPACITY_DELTA.json',{'inherited_caps':read(PREVIOUS/'evidence/RESOURCE_IMPACT_MODEL.json')['inherited_caps'],
        'inherited_E':bounds['scope_E'],'encoded_core':bounds['union_encoded_core'],
        'healthy_example':bounds['healthy_serial_receiver_stable'],
        'mandatory_original_count':None,'new_inodes_to_guarantee':None,'B_data':None,'B_metadata':None,
        'B_staging':None,'B_witness':None,'B_index_receipt':None,'B_reserve':None,'B_B1_close':None,
        'host_allocation_unit_observed':4096,'guest_allocation_unit':None,
        'prepay_write_bytes':266752,'prepay_is_capacity':False,
        'new_TCB_permissions':None,'new_resident_processes':None,'lifecycle':None,
        'CPU':None,'memory':None,'FD':None,'IO':None,'fsync':None,'stop_time':None,'fault_independence':None,
        'actual_query_cost':{'complete_collector_commands':8,'bootstrap_query':1,'elapsed_seconds_sum_for_collector_commands':facts['query_elapsed_seconds_sum'],
            'raw_bytes':facts['query_raw_bytes'],'CPU_memory_FD_peak':None},
        'mechanisms_deployed':0,'new_services':0,'resource_nulls_are_uninstantiated_not_zero':True})

    # Read syntax/source text only. No formal module import, fixture call or solver call.
    names=('f1_model.py','f1_check.py','f4_dp.py','f4_reference.py','compare.py','run_batch.py','guard.py','batch_identity.py')
    formal_sources=[]
    for name in names:
        source=RUNTIME/'src'/name;text=source.read_text(encoding='utf-8-sig');tree=ast.parse(text)
        imports=[]
        for node in tree.body:
            if isinstance(node,ast.Import):imports +=[v.name for v in node.names]
            elif isinstance(node,ast.ImportFrom):imports.append(node.module)
        functions=[{'function':n.name,'line':n.lineno,'end_line':n.end_lineno,
            'source_sha256':hashlib.sha256(ast.get_source_segment(text,n).encode('utf-8')).hexdigest()}
            for n in tree.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))]
        formal_sources.append({**record(source),'imports':imports,'functions':functions})
    save('FORMAL_SOURCE_DEPENDENCIES.json',{'files':formal_sources,'method':'AST and source hashes only',
        'module_imports':0,'model_executions':0,'fixture_generation':0,
        'entry_gate':'run_batch calls require_formal_admission before model imports; guard513-544 requires complete original native resource/C09/MR/startup chain',
        'core_native_dependency':'abstract model algorithms do not query C09/MR; original administrative entry remains native-gated',
        'couplings':['f1_check imports guard.LimitReached','compare imports guard.ROOT/write/digest',
            'guard imports Unix fcntl/pwd/resource and exact batch_identity namespace',
            'copying to a new package path alone fails exact identity load'],
        'future_adapter':'new separately authorized formal-only import/IO/charge adapter; freeze unchanged function bodies and all semantic module inputs; new adapter hash null',
        'original_entry_gate_bypassed_now':False})
    count={'F1_jobs':15,'F1_baselines':6,'F1_mutants':9,'F1_soft_pops_upper':6*12000+9*8000,
        'F1_replay_visits_upper':6*12000+9*8000,'F1_key_rows':3*2*2*3*2,
        'F4_fixtures':13,'F4_G64':64,'F4_baseline_inputs':77,'F4_mutant_pairs':10,
        'h':[0,1,2],'m':list(range(21)),'actions':4,'observation_labels':4,
        'reference_policy_counts_by_h':[1,4,4**5],
        'baseline_DP_calls_upper':77*3*21*2,'baseline_reference_solve_calls':77*3,
        'mutant_DP_calls_upper':10*3*21,'mutant_reference_solve_calls_upper':10*3,
        'validation_state_precharges_upper':(77*3*21*2+77*3+10*3*21+10*3)*6,
        'single_COST1_DP_call_win_visits_by_h_upper':[1,1+3*4,1+3*4+(3*4)**2],
        'single_COST1_reference_interpret_nodes_by_h_upper':[2,2*(1+2),2*(1+2+4)],
        'COST1_baseline_visit_upper':23242,'COST1_stagewise_mutant_visit_upper':18811,
        'COST1_baseline_plus_mutant_upper':42053,
        'COST1_bound_scope':'per-input<=6states,<=2initials,<=2segments/action/state,3nonSTOP actions,4observations,h<=2; all DP/cache visits, legitimate policy interpretations, strategy replay and6-state precharges included; administrative work separately bounded',
        'all_frozen_jobs_complete_under_1million':None,'BFS_heap_bytes':None,'full_wall_seconds':None,
        'actual_visits':None,'actual_models_executed':0}
    save('FORMAL_STATIC_SCOPE_AND_COUNTS.json',count)
    formal={'schema':'DCL-FORMAL-ONLY-VERIFICATION/1-DRAFT','version':'TCBQ/review-1',
        'category':'FORMAL_ONLY_BOUNDED_CHECK','approved':False,'user_approved':False,'effective':False,
        'runtime_enabled':False,'user_decision':None,'execution_authorization':None,
        'feasibility':'CONDITIONAL_PROPOSAL_RESOURCE_GATE_AND_ADAPTER_UNQUALIFIED',
        'semantic_inputs':'frozen F1 transition/monitor and F4 DP/reference/fixture definitions; exact source/function hashes in binding',
        'original_models_modified':False,'adapter_sha256':None,'execution_environment':None,
        'hard_limits_proposed':{'total_visits':1000000,'calibration_visits_within_total':100000,
            'wall_seconds':1800,'calibration_soft_seconds':300,'prequalification_seconds':120,
            'per_process_RLIMIT_AS':1073741824,'aggregate_worker_memory_bytes':1073741824,
            'worker_tree_tasks_max':4,'CPU_rate_cores':1,'CPU_total_seconds':None,
            'max_FD':None,'max_output_bytes':None,'max_kernel_kill_delay':None},
        'hard_limit_status':'proposed policy ceilings, not observed capacity or qualification',
        'supervisor_requirements':['limits apply before first model instruction','whole worker tree memory/swap/tasks/CPU kernel enforcement',
            'independent monotonic wall deadline and bounded kill/reap evidence','all baseline/mutant/reference/validation/replay work shares one monotonic visit budget',
            'no uncontrolled child restart, network, real provider or production paths','monitor overhead and evidence storage separately bounded'],
        'pilot_scope':'COST1 F4 baseline and stagewise_max pair, plus separately enumerated F1 subjobs only if approved; no automatic full-scope expansion',
        'full_scope':'15F1 jobs +72 key rows +13F4 fixtures +G64 +10F4 mutant pairs; incomplete scope remains INCONCLUSIVE',
        'result_namespace':'FORMAL_ONLY_RESULTS only; PASS_FORMAL_ONLY initially empty',
        'proof_scope':'finite encoded application/oracle model and algorithm/reference consistency; no native provider/stop/secret/network refinement',
        'F1_independence':'monitors independent of transition guards; replay uses same relation, not a second independent model',
        'F4_independence':'separate DP and direct policy/trace interpreter; shared data and harness provenance explicit',
        'original_RESOURCE_GATE_PASS':'NOT_OBTAINED','original_F1':'UNRUN_RESOURCE_GATE','original_F4':'UNRUN_RESOURCE_GATE',
        'FORMAL_ONLY_RESOURCE_GATE':'NOT_OBTAINED','FORMAL_ONLY_STATUS':'UNRUN_PERMISSION','PASS_FORMAL_ONLY':[],
        'T0':None,'deadline':None,'budget_account':None,'execution_instance':None,
        'new_permission_required':'FORMAL_ONLY_EXECUTION_AUTHORIZATION; source/adapter work and supervisor qualification separately scoped',
        'native_gate_cannot_be_overwritten':True}
    p=OUT/'proposals/FORMAL_ONLY_CONTRACT_DRAFT.json';p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(formal,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    clauses=[('responsibility_selection','prefer existing Root storage duty + systemd/coordinator observation, host transport; named qualifying providers remain unselected'),
        ('physical_provider',None),('independent_exit_retention_provider',None),('permissions','only existing read capability proved; deployment/root stop/receipt duty expansion needs explicit selection'),
        ('raw_inputs','current source/input locks, actual mount/quota/backend certificate, STOP_ARMED and scheduler identity, raw manager/pidfd/parent facts'),
        ('identity_binding','source/batch/boot/PID/start/InvocationID/domain generation before observation loss'),
        ('storage_fault_domain','VHD and host_control share D: disk0 partition2; no independent host capacity certificate'),
        ('reserved_objects_and_bytes',None),('inode_metadata_responsibility',None),
        ('STOP_REQUEST','RootIPC106 fresh inode must be provider-protected or use separately approved qualified slot protocol'),
        ('Receiver_exit','named observer survives actual exit and commits legitimate fact/status before GC/restart; current retained provider null'),
        ('failure_unknown','EIO/provider loss/Root death or missing exact status preserve independent UNKNOWN axes'),
        ('resource_delta',None),('new_trust','surviving authorized observer and protected provider through receipt commit, bounded lifecycle and independent cost'),
        ('unchanged_contracts','original resource caps, budgets/T0,256/257 guards, MR14 and full native admission unchanged'),
        ('future_native_cases','main exhaustion, firstSTOP, zero inode, data/metadata ENOSPC, EIO, Root death, Receiver exit, observer receipt/cleanup/native/admin axes'),
        ('nulls','guest backend/profile, protected floor, witness/index bytes, extra CPU/memory/FD/IO/fsync/time, actor/provider identity'),
        ('effectiveness','exact provider+quantitative certificate, principle/provider/source/deployment/fault-run/fullchain decisions independently recorded')]
    contract={'schema':'DCL-B1-TCB-CONTRACT/1-DRAFT','version':'TCBQ/review-1','status':'TCB_PROVIDER_NOT_IDENTIFIED',
        'approved':False,'user_approved':False,'effective':False,'runtime_enabled':False,'user_decision':None,
        'B_reserve':None,'B_B1_close':None,'clauses':[{'number':i,'field':key,'value':value} for i,(key,value) in enumerate(clauses,1)]}
    cp=OUT/'proposals/B1_TCB_CONTRACT_DRAFT.json';cp.write_text(json.dumps(contract,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    decisions={'schema':'DCL-TCBQ-INDEPENDENT-DECISIONS/1-DRAFT','approved':False,'user_approved':False,
        'effective':False,'runtime_enabled':False,'user_decision':None,
        'TCB_decisions':[{'id':key,'user_decision':None,'effective':False} for key in ('TCB_PRINCIPLE_APPROVAL',
            'PROVIDER_QUALIFICATION_ACCEPTANCE','NATIVE_IMPLEMENTATION_AUTHORIZATION','SYSTEM_DEPLOYMENT_AUTHORIZATION',
            'NATIVE_FAULT_PROBE_AUTHORIZATION','FULLCHAIN_DYNAMIC_AUTHORIZATION')],
        'independent_formal_decision':{'id':'FORMAL_ONLY_EXECUTION_AUTHORIZATION','user_decision':None,'effective':False},
        'original_four_permissions':[{'id':key,'user_decision':None,'effective':False} for key in (
            'CAPACITY_CONTRACT_APPROVAL','MR_CROSS_INSTANCE_APPROVAL','NATIVE_IMPLEMENTATION_AUTHORIZATION','FULLCHAIN_DYNAMIC_AUTHORIZATION')]}
    dp=OUT/'proposals/INDEPENDENT_APPROVALS_DRAFT.json';dp.write_text(json.dumps(decisions,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    queries=[['/usr/bin/id'],['/bin/cat','/proc/sys/kernel/random/boot_id'],
        ['/usr/bin/findmnt','--json','--target','/var/lib/dcl-r6/batch14'],
        ['/usr/bin/stat','-f','/var/lib/dcl-r6/batch14'],
        ['/bin/cat','/proc/filesystems'],
        ['/usr/bin/systemctl','list-units','--all','--no-pager','dclr6batch14*']]
    save('NEXT_READ_ONLY_QUERY_REQUEST.json',{'id':'TCBQ-READ-1','status':'PREPARED_NOT_EXECUTED',
        'required_decision':'explicit controlled WSL startup for read-only platform query if target remains stopped; this changes runtime state',
        'target':'Ubuntu-24.04 only','queries_after_approved_start':queries,'Linux_commands_max':10,'query_wall_seconds_proposed':60,
        'per_command_seconds_proposed':5,'DCL_business_imports':0,'T0_or_budget_initialization':False,
        'additional_needed':'operator-supplied/elevated read-only NTFS quota export if relevant; no automatic elevation',
        'still_insufficient_for_provider_pass':'read metadata and interfaces do not certify future inode/metadata/flush availability'})
    save('CONTROLLED_NATIVE_PROBE_SPEC.json',{'status':'PREPARED_CONDITIONAL_NOT_SUBMITTED',
        'TCB_contract_approved':False,'provider_selected':False,'executable_admission':False,
        'environment':'separately approved disposable guest/storage; no real user data or unrelated units',
        'cases':['normal','main quota exhausted','first STOP_REQUEST','zero-inode pressure in disposable filesystem',
            'data/metadata ENOSPC','EIO on selected controlled backend','Root death','Receiver exit and independent receipt'],
        'scope_axes':['new_work_denied','actual_stop','identity_bound_exit','exact_status','group_empty',
            'durable_raw_evidence','native_seal','admin_archive','budget_conservation'],
        'max_resources':None,'max_time':None,'disk_and_inode_probe_cap':None,'cleanup_and_external_reaper':None,
        'evidence_storage_provider':None,'new_code_sha256':None,'fault_commands_generated':False,
        'activation_requires':'actual quantified TCB contract approval, source/deployment approval and explicit native fault test permission',
        'executed':0})
    save('CONTRACT_BINDINGS.json',{'TCB':record(cp),'formal_only':record(p),'independent_decisions':record(dp),
        'prior_storage_witness':record(PREVIOUS/'proposals/B1_STORAGE_WITNESS_CONTRACT_DRAFT.json'),
        'prior_binding_chain':read(PREVIOUS/'evidence/CONTRACT_BINDING.json')})
    save('FINAL_MACHINE_DECISION.json',{'qualification':'TCB_PROVIDER_NOT_IDENTIFIED',
        'new_platform_evidence':True,'new_provider_evidence':'NO_NEW_PROVIDER_EVIDENCE',
        'qualified_physical_providers':0,'Receiver_retention_provider':None,'B_reserve':None,'B_B1_close':None,
        'B1_admission':'B1_BLOCKED_BY_CLOSE_RESERVE','original_route':'B1_REQUIRES_NEW_TCB_CONTRACT',
        'CAPACITY_CONTRACT':'NOT_READY','MR_CROSS_INSTANCE_ADMISSION':'PROPOSED_NOT_EFFECTIVE',
        'RESOURCE_GATE_PASS':'NOT_OBTAINED','F1':'UNRUN_RESOURCE_GATE','F4':'UNRUN_RESOURCE_GATE',
        'FORMAL_ONLY_RESOURCE_GATE':'NOT_OBTAINED','FORMAL_ONLY_STATUS':'UNRUN_PERMISSION','PASS_FORMAL_ONLY':[],
        'STRICT_SEPARATION_INSTANCES':0,'IMPLEMENTATION_GATE':'CLOSED','PASS_BOUNDED':[],
        'native_probe_request':'CONDITIONAL_PREPARATION_ONLY','same_source_reaudit':'STOP_UNTIL_NEW_PLATFORM_OR_PROVIDER_INPUT',
        'next_concrete_action':'TCBQ-READ-1 explicit controlled WSL startup/read-only query decision; then real provider certificate; formal-only approval independent',
        'source_edits':0,'new_mechanism_code':0,'DCL_business_runs':0,'WSL_Linux_exec':0,'WSL_starts':0,
        'complete_read_only_host_commands':8,'bootstrap_host_query':1,'native_faults':0,'F1_runs':0,'F4_runs':0,'new_T0':None,'new_R':None})
    answers=[
        ('PROVED','取得8条完整采集命令、KEY_READ注册及原生卷API证据，另保存1次引导查询观察；Linux未执行，boot_id=null。'),
        ('UNRESOLVED','D: NTFS属性真实可读；Linux目标FS及data/inode/metadata可用底线尚未取得，资格provider仍0。'),
        ('BLOCKED','现有RootIPC106仍需新inode；预建对象、provider底线或独立通道各需明确合同，当前保证未成立。'),
        ('PARTIAL','可条件复用Root发布、systemd/父级观察、host客户端记录；新增持久保留责任尚缺资格。'),
        ('UNRESOLVED','实际负责保证关闭物理可用性的provider未选定；现有路径/卷所有者不等于已承诺底线。'),
        ('UNRESOLVED','当前独立Receiver退出持久留存provider=null；观察与保存逐项区分。'),
        ('PROVED','注册VHD和host_control共用D:与disk0 partition2，当前路径分离没有取得独立物理故障域。'),
        ('PARTIAL','已有权限可完成宿主查询；配额查询被拒绝，额外职责/权限及常驻进程需明确选择，尚未部署。'),
        ('PARTIAL','记录8条命令实耗墙钟/原始字节；新增TCB CPU/AS/FD/IO/fsync/停时成本仍null，外部进程不按零计。'),
        ('UNRESOLVED','B_reserve保持null；继承条件编码式不等于物理保证，266752累计预付也未当作保留量。'),
        ('UNRESOLVED','guest FS/quota/inode/preallocation/COW、floor、provider、witness/index、TCB资源和独立域证书等仍null。'),
        ('PROVED','新严格分离实例0，继承COVERED_BY_G；机制实现门CLOSED。'),
        ('PROVED','TCB原则/provider资格/源码/部署/原生故障/完整链及FORMAL_ONLY执行均待决定，原四类许可也未生效。'),
        ('BLOCKED','B1_BLOCKED_BY_CLOSE_RESERVE继续成立，静态ENOSPC反例未被新provider条件排除。'),
        ('PARTIAL','可另审FORMAL_ONLY_BOUNDED_CHECK，核心模型与native抽象边界分开；新adapter与硬资源资格尚缺，本轮执行0。'),
        ('PARTIAL','下一具体申请为TCBQ-READ-1受控启动后只读核验；原生故障申请仅条件准备，尚无可执行资格。用户若保持旧TCB职责上限，应据明确决定终止直接B1路线。')]
    save('FINAL_SIXTEEN_ANSWERS.json',{'answers':[{'number':i,'status':s,'answer':a} for i,(s,a) in enumerate(answers,1)]})
    print(json.dumps({'qualification':'TCB_PROVIDER_NOT_IDENTIFIED','new_host_evidence':True,'Linux_exec':0,
        'TCB_clauses':18,'witness_facts':6,'candidate_input_cases':18,'formal_only':'PROPOSAL_UNRUN','source_edits':0}))

if __name__=='__main__':main()
