"""Source-bound interpretation of saved READ1 records; no further native calls."""
import hashlib
import json
from pathlib import Path
from BASELINE_AND_INPUTS import ROOT,PREVIOUS,OUT,E,RUNTIME,read,sha,record,save

def main():
    session=read(E/'GUEST_SESSION_EXIT.json');frames=read(E/'GUEST_SESSION_RECORDS.json')['records']
    assert not session['early_stop'] and session['complete'] and len(session['boot_ids'])==1
    bykind={r['kind']:r['data'] for r in frames if r['kind']!='COMMAND'}
    commands=read(E/'GUEST_COMMAND_REGISTER.json')['commands']
    root=bykind['ROOT_MOUNT'];paths=bykind['KEY_PATHS'];objects=bykind['EXISTING_OBJECTS']
    rootstat=next(r for r in paths if r['path']=='/')['statvfs']
    def find_cmd(token):return next(r for r in commands if token in r['argv'])
    df=find_cmd('-B1');df_line=Path(df['stdout_raw']).read_text(encoding='utf-8').splitlines()[1].split()
    dfi=find_cmd('-i');dfi_line=Path(dfi['stdout_raw']).read_text(encoding='utf-8').splitlines()[1].split()
    sbcmd=find_cmd('-h');sbraw=Path(sbcmd['stdout_raw']).read_text(encoding='utf-8')
    sb=dict(line.split(':',1) for line in sbraw.splitlines() if ':' in line)
    sb={k.strip():v.strip() for k,v in sb.items()}
    header=read(E/'OFFLINE_QUERY_REGISTER.json')['queries'][0]
    header_text=Path(header['streams']['stdout']['path']).read_text(encoding='utf-8-sig')
    assert 'Method = dynamic' in header_text and 'VirtualDiskSize: 1099511627776' in header_text
    host=read(E/'HOST_VHD_ALLOCATION.json')
    features=sb['Filesystem features'].split();options=root['options'].split(',')
    quantities={'root':root,'statvfs':rootstat,'statvfs_total_bytes':rootstat['f_blocks']*rootstat['f_frsize'],
        'statvfs_free_bytes':rootstat['f_bfree']*rootstat['f_frsize'],
        'statvfs_bavail_bytes':rootstat['f_bavail']*rootstat['f_frsize'],
        'df_total_bytes':int(df_line[2]),'df_used_bytes':int(df_line[3]),'df_available_bytes':int(df_line[4]),
        'df_inodes':int(dfi_line[1]),'df_used_inodes':int(dfi_line[2]),'df_free_inodes':int(dfi_line[3]),
        'df_vs_statvfs_available_delta_bytes':int(df_line[4])-rootstat['f_bavail']*rootstat['f_frsize'],
        'superblock':sb,'superblock_block_size':int(sb['Block size']),'superblock_blocks':int(sb['Block count']),
        'reserved_data_blocks':int(sb['Reserved block count']),
        'reserved_data_bytes':int(sb['Reserved block count'])*int(sb['Block size']),
        'reserved_uid':sb['Reserved blocks uid'],'reserved_gid':sb['Reserved blocks gid'],
        'quota_mount_flags_seen':[v for v in options if v in ('usrquota','grpquota','prjquota','quota','usrjquota','grpjquota')],
        'quota_superblock_feature_seen':any(v in features for v in ('quota','project')),
        'quota_utility_installed':bykind['QUOTA_TOOL']['installed'],
        'quota_verdict':'NO_ENABLED_QUOTA_FLAGS_OR_FEATURES_OBSERVED; per-user kernel quota report unavailable',
        'reserved_B1_inodes':None,'reserved_B1_metadata':None,'ordinary_Root_writers_excluded':False,
        'crosscheck':'df total matches statvfs; free bytes/inodes have timestamp-dependent small deltas during normal boot activity. SB raw block count includes different FS accounting; no exact same-instant equality claimed.',
        'guest_current_type':'ext4','host_type':'NTFS','host_guest_file_block_mapping_proved':False}
    assert quantities['df_total_bytes']==quantities['statvfs_total_bytes']
    save('FILESYSTEM_AND_QUOTA_FINDINGS.json',quantities)
    save('KEY_PATH_FILESYSTEM_MAP.json',{'paths':paths,'guest_DCL_paths_same_device':len({r['device'] for r in paths if r['path'].startswith('/var/lib/dcl-r6/')})==1,
        'host_control_transport':'9p/DrvFS; see exact findmnt raw',
        'host_control_inode_values':'DrvFS reports synthetic f_files/f_ffree; not a count of guaranteed NTFS MFT availability',
        'current_main_log_exists':next(r for r in objects if r['path'].endswith('c09_events.jsonl'))['exists'],
        'cursor':'PROPOSED_ABSENT_IN_FROZEN_IMPLEMENTATION'})
    save('PRECREATED_OBJECT_ASSESSMENT.json',{'objects':objects,'directory_selection':bykind['RELEVANT_DIRECTORY_OBJECTS'],
        'preallocation_interface':bykind['PREALLOCATION_INTERFACE'],
        'close_object_status':'PREALLOCATED_CLOSE_OBJECT_NOT_FOUND',
        'scope':'frozen close paths and selected current reservation/quota/staging/lock names; no global unrelated storage census',
        'existing_ledger_blocks_are_dedicated_close_reserve':False,'empty_locks_avoid_RootIPC106_new_temp':False,
        'root_reserved_blocks_candidate':'PHYSICAL_RESERVE_CANDIDATE_ONLY',
        'qualified_provider':False,'image_type':'dynamic','VHD_virtual_size':1099511627776,
        'VHD_host_file_length_before_boot':host['VHD']['file_size'],
        'VHD_host_allocated_bytes_before_boot':host['VHD']['allocation_size_host_bytes'],
        'VHD_future_backing_reserved':None,'image_current_allocation_is_protected_floor':False})
    show=find_cmd('show');showraw=Path(show['stdout_raw']).read_text(encoding='utf-8')
    units=[]
    for block in showraw.strip().split('\n\n'):
        units.append(dict(line.split('=',1) for line in block.splitlines() if '=' in line))
    stopper=next(r for r in units if r.get('Id')=='dclr6batch14-stop.service')
    assert stopper['LoadState']=='not-found'
    save('SYSTEMD_AND_WITNESS_ASSESSMENT.json',{'identity':bykind['IDENTITY'],'startup_check':bykind['DCL_STARTUP_CHECK'],
        'units':units,'current_STOP_service_present':False,'current_Receiver_exit_code':None,
        'zero_ExecMain_values_are_exit_evidence':False,'witness_status':'WITNESS_OBSERVATION_ONLY',
        'specific_Receiver_exit_observed_this_session':False,'reason':'no Receiver launched; STOP not-found/default values have no bound invocation',
        'father_waitpid_scope':'coordinator is parent of Launcher child, not automatically parent of Receiver service main',
        'source_Receiver_main_process':'Type=exec STOP service launches guard external-stop directly under systemd; conditional exact MainPID/InvocationID binding still required',
        'durable_Receiver_provider':None,'group_empty':bykind['PAYLOAD_CGROUP'],
        'host_observation':read(E/'POST_HOST_OBSERVATION.json'),
        'all_exit_axes':['identity','process exited','exact status','unit outcome','group empty','durable receipt'],
        'missing_parent_status':'raw wait status/code and expected23 native readiness remain UNKNOWN; later pidfd/absence does not reconstruct them'})
    physical_criteria=[
        ('real components and owner','PROVED','ext4 kernel/root0 and NTFS/D: mapping real'),
        ('protected physical capacity','UNRESOLVED','dynamic VHD and shared host volume; no dedicated commitment'),
        ('data floor','PARTIAL','existing allocated extents and generic reserved ext4 blocks, no B1 exclusion'),
        ('close inode/equivalent objects','BLOCKED','no dedicated object used by RootIPC106'),
        ('close metadata floor','UNRESOLVED','directory/journal/COW/flush requirement uninstantiated'),
        ('temporary object supply','BLOCKED','current publisher creates fresh inode'),
        ('ordinary writer exclusion','BLOCKED','root reserve is shared by other Root writers'),
        ('durability order','CONDITIONAL_PROVED','existing full write/fsync/rename/barriers source unchanged; fault validation unrun'),
        ('ENOSPC responsibility','PARTIAL','source handles errors/UNKNOWN; no guarantee of saving all facts'),
        ('fault domain map','PROVED','guest batch ext4; host witness drvfs, both backing on D: disk0 partition2'),
        ('independent raw evidence','PROVED','current raw queries/hash records'),
        ('new resource costs','UNRESOLVED','provider delta still null')]
    save('PROVIDER_QUALIFICATION.json',{'physical':'PROVIDER_NOT_QUALIFIED','witness':'PROVIDER_NOT_QUALIFIED',
        'physical_candidate':'PHYSICAL_RESERVE_CANDIDATE_ONLY','observation_capability':'WITNESS_OBSERVATION_ONLY',
        'physical_criteria':[{'criterion':k,'status':s,'evidence':v} for k,s,v in physical_criteria],
        'qualified_physical_count':0,'qualified_witness_count':0,'B_reserve':None,'B_B1_close':None,
        'main_route':'B','verdict':'TCB_REQUIRES_ADDITIONAL_PROVIDER',
        'B1_admission':'B1_BLOCKED_BY_CLOSE_RESERVE','new_resident_actor_required':None,
        'required_new_duties':['protected data/inode/metadata/temp availability and writer exclusion','independent identity-bound exit receipt retention'],
        'route_C_not_selected':'no user refusal of additional TCB; bounded standard duty extension remains a contract option'})
    save('FAILURE_DOMAIN_MATRIX.json',{'rows':[
        {'failure':'main logical allowance exhausted','facts':'no ordinary new observation under future quota; current quota not activated','retention':'requires provider floor; current no guarantee'},
        {'failure':'ext4 allocatable inode exhausted','facts':'RootIPC106 new staging may fail','retention':'reserved block count does not supply inode'},
        {'failure':'root reserved blocks depleted by ordinary Root writers','facts':'same Root access class can consume generic reserve','retention':'no exclusive close pool'},
        {'failure':'D: allocation pressure','facts':'dynamic VHD growth and host_control share host volume','retention':'guest virtual free bytes exceed current host backing availability'},
        {'failure':'guest EIO/readonly remount','facts':'stop actions and durable evidence independent','retention':'affected receipts UNKNOWN'},
        {'failure':'Root/Receiver dies','facts':'surviving manager/pidfd/real parent may observe their legitimate fact','retention':'current independent receipt source absent; exact lost waitpid UNKNOWN'},
        {'failure':'unit GC/reboot/power loss','facts':'volatile manager state may be lost','retention':'must prebind and durably commit before loss; current channel unqualified'}],
        'host_control_and_VHD_independent_physical_domains':False,'native_faults_executed':0})
    complete=bykind['COMPLETE']
    save('QUERY_RESOURCE_COST.json',{'guest_external_commands':len(commands),'single_WSL_client_seconds':session['elapsed_seconds'],
        'guest_collector_seconds':complete['elapsed_seconds'],'rusage_self':complete['rusage_self'],
        'rusage_children':complete['rusage_children'],'self_peak_RSS_KiB':complete['rusage_self'][2],
        'maximum_child_RSS_KiB':complete['rusage_children'][2],'aggregate_tree_RSS':None,'FD_count_end':complete['FD_count_end'],
        'query_process_AS_limit_bytes':268435456,'query_process_CPU_limit_seconds':40,
        'query_limits_are_formal_resource_qualification':False,'global_DCL_visits_consumed':0,
        'new_provider_resource_delta':None,'all_inherited_DCL_resource_caps_unchanged':True})
    # A new result category gets a reviewable policy, with explicit execution prerequisites.
    priorformal=read(PREVIOUS/'proposals/FORMAL_ONLY_CONTRACT_DRAFT.json')
    semantic=read(PREVIOUS/'evidence/FORMAL_SOURCE_DEPENDENCIES.json')
    source_lock=read(E/'FROZEN_SOURCE_LOCK.json')
    source_records=[r for r in semantic['files'] if Path(r['path']).name in
        ('f1_model.py','f1_check.py','f4_dp.py','f4_reference.py','compare.py','run_batch.py')]
    native_source={Path(r['path']).name:r['sha256'] for r in bykind['SOURCE_HASHES']['checks']}
    assert all(native_source[Path(r['path']).name]==r['sha256'] for r in source_records)
    input_lock={'schema':'DCL-FORMAL-ONLY-MODEL-RECIPE-LOCK/1','version':'READ1-FO/review-1','files':source_records,
        'runtime_contract':record(RUNTIME/'inputs/runtime_identity_contract.json'),
        'native_validation':{'boot_id':session['boot_ids'][0],'runtime_hashes':10,'DCL_source_hashes':42},
        'F1_jobs':15,'F1_baseline_jobs':6,'F1_mutant_jobs':9,'KEY_predicate_rows':72,
        'F4_fixture_count':13,'G64_parameters':{'fees':[0,10],'four_fee_axes':4,'alternative':[5,15],'visible':[False,True]},
        'h':[0,1,2],'m':list(range(21)),'F4_mutant_pairs':10,
        'input_status':'RECIPE_AND_SOURCE_EXACT; INSTANCE_JSON_BYTES_PENDING_PREEXEC_GENERATION_AND_HASH',
        'instance_input_hashes':None,'model_or_fixture_functions_executed':0,
        'paper_domain_gap':'this encoded job set does not enumerate every25/125 fault-identity combination in the older paper specification'}
    save('FORMAL_MODEL_INPUT_LOCK.json',input_lock)
    formal={'schema':'FORMAL-ONLY-RESOURCE-CONTRACT/1-DRAFT','version':'READ1-FO/review-1',
        'status':'FORMAL_ONLY_CONTRACT_READY_FOR_APPROVAL','readiness_scope':'policy/qualification-plan approval only; no execution admission',
        'approved':False,'user_approved':False,'effective':False,'runtime_enabled':False,'user_decision':None,
        'category':'FORMAL_ONLY_BOUNDED_CHECK','input_recipe_lock':record(E/'FORMAL_MODEL_INPUT_LOCK.json'),
        'isolation':'new separately approved namespace/worker tree, production DCL roots read-only and never executed',
        'policy_caps':{'total_visits':1000000,'qualification_visits_within_total':100000,'wall_total_seconds':1800,
            'qualification_soft_seconds':300,'pre_TCB_seconds':120,'work_stop_seconds':1740,
            'per_process_RLIMIT_AS':1073741824,'whole_tree_memory_max':1073741824,'swap_max':0,
            'whole_tree_tasks_max':4,'worker_count':1,'worker_threads':1,'automatic_restarts':0,
            'CPU_rate_cores':1,'worker_RLIMIT_CPU_soft_seconds':1199,'worker_RLIMIT_CPU_hard_seconds':1200,
            'FD_per_process':64,'max_retained_files':256,'input_bytes_max':16777216,
            'raw_result_bytes_max':67108864,'metadata_bytes_max':4194304,'ZIP_bytes_max':67108864,
            'staging_bytes_max':67108864,'combined_file_byte_policy_envelope':222298112},
        'caps_meaning':'proposed admission policy ceilings, not empirical working set estimates or current configured limits',
        'CPU_enforcement':'kernel cpu.max rate plus single-worker RLIMIT_CPU; no fork/restart budget evasion; total supervisor/host CPU envelope separately qualified',
        'wall_enforcement':'independent trusted monotonic watchdog and manager before first semantic instruction; qualify actual kill/reap delay and stop by original total window',
        'resource_gate_prerequisites':['pre-start limits applied and read back for complete worker tree',
            'qualified independent watchdog/kill/reap with bounded own resources','monotonic shared visit debit includes validation/cache/reference/mutant/replay and all failures',
            'FD/file-count/aggregate-byte limits and crash-safe result validation enforced before any PASS',
            'exact authorized adapter hash and function-body equivalence review','exact materialized input hashes match locked recipe before model entry'],
        'output_retention':'append/once-per-job bounded outputs; preserve raw counterexample and exact scope without truncation; output/flush/hash/CRC failure gives INCONCLUSIVE or UNKNOWN and no accepted PASS',
        'output_availability_claim':'conditional on actual successful persistence; arbitrary storage-fault availability is not claimed; B1 reserve obligation remains separate',
        'formal_physical_storage_guarantee':None,'supervisor_actual_resource_delta':None,'watchdog_reap_delay_bound':None,
        'source_adapter_sha256':None,'materialized_input_lock':None,'execution_identity':None,
        'original_256_257_guards':'unchanged; new category uses its own explicit envelope, no native/admin resource gate upgrade',
        'F1_scope':'frozen encoded application/oracle model only; monitor vs guard separation; replay shares transition relation',
        'F4_scope':'h0/1/2 exact policy interpreter vs DP, compression and fixed fixtures/G64/mutations; no h>2 claim',
        'result_namespace':'FORMAL_ONLY_RESULTS; PASS_FORMAL_ONLY initially empty',
        'FORMAL_ONLY_RESOURCE_GATE':'NOT_OBTAINED','FORMAL_ONLY_STATUS':'UNRUN_PERMISSION','PASS_FORMAL_ONLY':[],
        'original_RESOURCE_GATE_PASS':'NOT_OBTAINED','original_F1':'UNRUN_RESOURCE_GATE','original_F4':'UNRUN_RESOURCE_GATE',
        'new_permission_needed':['FORMAL_ONLY_CONTRACT_APPROVAL','FORMAL_ONLY_INFRASTRUCTURE_PREPARATION','FORMAL_ONLY_EXECUTION_AUTHORIZATION'],
        'T0':None,'budget_account':None,'model_runs':0,'implementation_code_generated':False}
    # 16+64+4+64+64 MiB =212 MiB; allocation/metadata overhead remains separate.
    assert formal['policy_caps']['combined_file_byte_policy_envelope']==(16+64+4+64+64)*1048576
    p=OUT/'proposals/FORMAL_ONLY_RESOURCE_CONTRACT_DRAFT.json';p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(formal,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    tcb={'schema':'READ1-B1-TCB-REVIEW/1-DRAFT','approved':False,'user_approved':False,'effective':False,'runtime_enabled':False,
        'user_decision':None,'route':'TCB_REQUIRES_ADDITIONAL_PROVIDER','B_reserve':None,'B_B1_close':None,
        'physical_provider':None,'Receiver_retention_provider':None,'existing_capabilities':'root reserve blocks/allocated files/systemd observation verified only within stated scope',
        'new_responsibilities':['exclude ordinary/root writers from close data+inode+metadata+temp floor, including NTFS backing',
            'independent identity-bound Receiver outcome retention before GC/reboot'],
        'conditions':'quantitative wire/index/witness, provider and permissions/resource delta plus separate implementation/deployment/fault/run decisions',
        'original_MR_and_capacity_permissions':'unchanged and PROPOSED_NOT_EFFECTIVE','source_implementation_authorized':False}
    tp=OUT/'proposals/B1_TCB_REVIEW_DRAFT.json';tp.write_text(json.dumps(tcb,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    save('CONTRACT_BINDINGS.json',{'formal':record(p),'B1_TCB':record(tp),'model_input_recipe':record(E/'FORMAL_MODEL_INPUT_LOCK.json'),
        'prior_bindings':read(PREVIOUS/'evidence/CONTRACT_BINDINGS.json')})
    answers=[
        ('PROVED','已在身份及启动副作用预检后启动Ubuntu-24.04一次；单会话boot_id='+session['boot_ids'][0]+'。'),
        ('PROVED','当前根挂载为/dev/sdd上的ext4；动态设备名只绑定本次boot。'),
        ('PROVED','RootIPC private、BC.Store boot、batch14/out与ra01均为device2096的根ext4；host_control为device71的9p/DrvFS。'),
        ('PROVED','statvfs f_bfree=237899493、f_bavail=224473625，block4096；f_ffree/f_favail=66617324。df/SB时点另列。'),
        ('PARTIAL','当前挂载未见usrquota/grpquota/prjquota，superblock未见quota/project feature；quota工具缺席，逐用户kernel报告未取得。'),
        ('PROVED','ext4保留13421772个4096-byte块，uid0/gid0；共享Root可用，未取得B1专用inode/metadata/宿主底线。'),
        ('PARTIAL','未找到冻结关闭路径可独立使用的受保护预建关闭对象；旧账、锁、CLOSED并非STOP新temp供给。'),
        ('PROVED','已观察账本24字节分配4096、intent260分配4096、journal1364367分配1372160；空锁块0仍有inode。'),
        ('PROVED','现有7-Zip只读解析报告VHDX Method=dynamic、Fixed=-，虚拟1TiB。'),
        ('PARTIAL','启动前FileStandardInfo显示宿主已分配82377179136字节，等于当时文件长度；未来增长/逐inode映射/保留未证明。'),
        ('PARTIAL','本轮相关路径中没有取得独立于D:的合格存储；ext4与host_control两种接口共宿主卷/分区。'),
        ('CONDITIONAL_PROVED','PID1为systemd255.4，可提供单位/主PID/Code/Status等接口；当前单位属性快照仅证明其当前状态。'),
        ('UNRESOLVED','本次未启动Receiver，STOP unit not-found；零ExecMain默认值无法证明Receiver精确退出状态。'),
        ('UNRESOLVED','可由正确存活的systemd/协调者观察，持久保存责任provider仍null，WITNESS_OBSERVATION_ONLY。'),
        ('PROVED','父原始waitpid丢失时raw status、精确code及预期23/native就绪继续UNKNOWN；pidfd/组空不补造。'),
        ('BLOCKED','物理provider=PROVIDER_NOT_QUALIFIED，合格数0；generic reserved blocks仅候选能力。'),
        ('BLOCKED','独立持久退出provider=PROVIDER_NOT_QUALIFIED，合格数0。'),
        ('UNRESOLVED','B_reserve/B_B1-close保持null，缺独立floor/exclusion、wire/witness/index及metadata成本。'),
        ('CONDITIONAL_PROVED','路线B：TCB_REQUIRES_ADDITIONAL_PROVIDER，需新增两项保障责任；可审复用既有主体，新增daemon尚未选定。'),
        ('CONDITIONAL_PROVED','FORMAL_ONLY_CONTRACT_READY_FOR_APPROVAL限合同/资格方案审议；实际资源门、适配/输入实例锁及执行许可仍缺，F1/F4运行0。')]
    save('FINAL_TWENTY_ANSWERS.json',{'answers':[{'number':i,'status':s,'answer':a} for i,(s,a) in enumerate(answers,1)]})
    save('FINAL_MACHINE_DECISION.json',{'main_route':'B','main_verdict':'TCB_REQUIRES_ADDITIONAL_PROVIDER',
        'formal_contract_verdict':'FORMAL_ONLY_CONTRACT_READY_FOR_APPROVAL','formal_readiness_scope':'policy/qualification-plan review only',
        'physical_provider':'PROVIDER_NOT_QUALIFIED','witness_provider':'PROVIDER_NOT_QUALIFIED',
        'qualified_physical_count':0,'qualified_witness_count':0,'B_reserve':None,'B_B1_close':None,
        'B1_admission':'B1_BLOCKED_BY_CLOSE_RESERVE','startup_attempts':1,'guest_exec_invocations':1,
        'guest_boot_id':session['boot_ids'][0],'guest_commands':len(commands),'guest_complete':True,'unexpected_DCL_autostart':False,
        'post_WSL_state':'Stopped observed; no agent shutdown/restart/stop call',
        'RESOURCE_GATE_PASS':'NOT_OBTAINED','F1':'UNRUN_RESOURCE_GATE','F4':'UNRUN_RESOURCE_GATE',
        'MR_CROSS_INSTANCE_ADMISSION':'PROPOSED_NOT_EFFECTIVE','PASS_BOUNDED':[],
        'FORMAL_ONLY_RESOURCE_GATE':'NOT_OBTAINED','FORMAL_ONLY_STATUS':'UNRUN_PERMISSION','PASS_FORMAL_ONLY':[],
        'STRICT_SEPARATION_INSTANCES':0,'IMPLEMENTATION_GATE':'CLOSED',
        'source_edits':0,'DCL_business_runs':0,'fault_tests':0,'F1_runs':0,'F4_runs':0,'new_T0':None,'new_budget':None,
        'further_platform_queries':'STOP_AFTER_SINGLE_READONLY_SESSION','next_action':'review additional TCB duties and formal-only contract separately; no automatic deployment or execution'})
    save('ADMIN_NOTES.json',{'offline_discovery':'initial PATH-only availability incomplete; later inventory located existing7z. No tool installed by this task.',
        'partial_query':'H09 broad listing stopped at2MiB cap; raw prefix retained and excluded from completeness/absence proofs. Targeted complete reads then used.',
        'console_decode':'outer WSL stderr initially displayed as UTF-8; stored raw bytes decoded UTF-16LE without rerunning guest',
        'runtime_count':'10 runtime originals and42 source files matched; earlier commentary count11 was corrected to actual record counts',
        'fault_tests':0,'models_run':0})
    print(json.dumps({'route':'B','guest':'COMPLETE','boot':session['boot_ids'][0],'commands':len(commands),
        'root_FS':root['fstype'],'reserved_bytes':quantities['reserved_data_bytes'],'physical':'NOT_QUALIFIED',
        'formal_contract':'READY_FOR_APPROVAL_ONLY','model_runs':0}))

if __name__=='__main__':main()
