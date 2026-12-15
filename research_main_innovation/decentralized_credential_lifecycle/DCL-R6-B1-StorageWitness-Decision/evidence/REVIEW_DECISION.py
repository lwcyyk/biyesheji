"""Independent arithmetic/coverage route for administrative research artifacts."""
import ast
import json
import re
from pathlib import Path
from AUDIT_INPUTS import ROOT, PREVIOUS, OUT, E, RUNTIME, read, sha, save


def main():
    reports=read(E/'REPORT_LIST.json')
    assert reports['count']==len(reports['required_reports'])==12
    assert all((OUT/name).is_file() for name in reports['required_reports'])
    assert (OUT/reports['index']).is_file()
    answers=read(E/'FINAL_TWENTY_ANSWERS.json')['answers']
    assert [a['number'] for a in answers]==list(range(1,21))
    inventory=read(E/'PHYSICAL_PROVIDER_INVENTORY.json')
    provider_fields={'provider','owner','storage_domain','capacity','reservation_time','write_authority',
        'isolation','durability','metadata_cost','failure_modes','evidence','file_length',
        'logical_quota','physical_data_guarantee','metadata_guarantee'}
    assert len(inventory['candidates'])==7 and inventory['qualified_count']==0
    assert all(provider_fields <= set(p) and p['qualified_for_B1'] is False for p in inventory['candidates'])
    obligation=read(E/'B1_PHYSICAL_CLOSE_RESERVE_OBLIGATION.json')
    assert obligation['name']=='B1_PHYSICAL_CLOSE_RESERVE_OBLIGATION'
    instance=obligation['concrete_instance']
    assert instance['initial_free_usable_inodes']-instance['outside_writer_inode_consumption']==instance['remaining_usable_inodes']==0
    assert instance['PENDING_used']==256 and instance['main_and_cursor_durable'] is True
    assert obligation['first_syscall']=='root_ipc.publish106 os.open O_CREAT|O_EXCL'
    assert obligation['native_fault_executions']==0
    assert obligation['overwrite_existing_file_used'] is False and obligation['logical_limit_increase_solves_this'] is False
    lines=(RUNTIME/'src/root_ipc.py').read_text(encoding='utf-8-sig').splitlines()
    assert "tmp='.publish.'" in lines[104] and 'os.open(tmp' in lines[105] and 'os.O_CREAT|os.O_EXCL' in lines[105]
    assert 'os.replace(tmp,name' in lines[117]
    mr=(RUNTIME/'src/manager_recovery.py').read_text(encoding='utf-8-sig').splitlines()
    assert "if not(G.OUT/'STOP_REQUEST.json').exists():G.request_stop" in mr[327]
    assert "'caller_exit_pending':True" in mr[391]
    assert "store.put('mr_close_state.json'" in mr[365] and "store.put('mr_close_state.json'" in mr[397]
    guard=(RUNTIME/'src/guard.py').read_text(encoding='utf-8-sig').splitlines()
    assert 'os.waitpid(child,os.WNOHANG)' in guard[1199]
    assert "M.abort(sys.modules[__name__],'C09_OR_SUPERVISOR_FAILURE',exc)" in guard[807]
    assert "M.abort(sys.modules[__name__],'EXTERNAL_STOP_ENTRY',exc)" in guard[816]
    assert "if unit_show(batch_unit('STOP')).get('ActiveState')" in guard[1005]
    assert "'--property=Restart=no','--property=User=root'" in guard[1059]

    evidence=read(E/'EVIDENCE_REQUIREMENTS_18.json')
    assert [r['id'] for r in evidence['items']]==[f'RE{i:02}' for i in range(1,19)]
    required={'persistence','existing_or_proposed_carrier','new_write','repeat_rule','max_encoding_or_formula',
        'staging','metadata_requirement','independent_exit_requirement','on_loss','producer','when','main_log'}
    assert all(required <= set(r) for r in evidence['items'])
    assert evidence['all4450_in_close_pool'] is False and evidence['mandatory_safety_capture_before_admin'] is True
    assert evidence['items'][4]['physical_carrier_partition']=='alias mr_close_state RE12'
    assert evidence['items'][7]['physical_carrier_partition']=='embedded MR state and attempts'

    algebra=read(E/'MINIMUM_WIRE_AND_METADATA_ALGEBRA.json')
    incident=algebra['scope_E']
    assert (incident['A_abort'],incident['S_stop_tree'],incident['W_waitpid'],incident['Q_seal_attempts'],incident['H'])==(6,8,1,3,0)
    assert incident['core_production_attempts']==7*6+2*8+1==59
    assert incident['stable_core_paths_no_staging']==5+2*8+1+1==23
    assert incident['failed_staging_path_upper']==3*6+2*6+2*8+1==47
    stable=algebra['mandatory_encoded_core'];staging=algebra['temporary_encoded_core']
    assert {k:stable[k]+staging[k] for k in stable}==algebra['union_encoded_core']
    assert 3*183+941+260+1119+2*(1119+1)+2*1155==algebra['healthy_serial_receiver_stable']['constant']==7419
    assert 941+2*260+2*237+3*183+2*1155+4*1119+2==9272
    assert sum(algebra['prepay_partition'])==algebra['prepay_cumulative_writes']==266752
    assert algebra['journal_part_within_prepay']==122112 and algebra['prepay_is_reserved_capacity'] is False
    assert all(algebra[key] is None for key in ('B_mandatory','B_staging','B_metadata','B_witness','B_reserve','physical_provider'))
    assert algebra['full_frozen_scope']['production_attempts']==212
    assert algebra['numeric_total_instantiated'] is False
    witness=read(E/'INDEPENDENT_EXIT_WITNESS_MATRIX.json')
    assert len(witness['rows'])==8 and len(witness['six_fact_axes'])==6
    assert witness['guaranteed_independent_durable_Receiver_provider'] is None
    assert witness['native_reader_accepts_external_substitute_now'] is False
    assert len(read(E/'OBSERVER_CAPABILITIES.json')['rows'])==6
    faults=read(E/'FAILURE_DOMAIN_MATRIX.json')
    axes={'new_work','budget','STOP_REQUEST','role_exit','cgroup_empty','mandatory_evidence','native_seal','admin_archive','internal_state'}
    assert [r['id'] for r in faults['rows']]==[f'FM-{i}' for i in range(1,8)]
    assert all(axes <= set(r) for r in faults['rows'])
    assert faults['dynamic_scenarios_executed']==0 and faults['universal_persistence_under_arbitrary_physical_failure'] is False
    facts=read(E/'DEPLOYMENT_AND_HISTORY_FACTS.json')
    assert facts['allocation_calls_in_five_close_modules']==[]
    assert facts['historical_TR_A2']['internal_cleanup_status']=='UNKNOWN'
    assert facts['historical_TR_A2']['process_cleanup_status']=='CLEANUP_CONFIRMED'
    assert facts['historical_systemd_version']=='255.4-1ubuntu8.18'
    separation=read(E/'BASELINE_G_AND_SEPARATION.json')
    assert len(separation['statements'])==3
    assert all(s['verdict']=='COVERED_BY_G' and s['predicted_strict_gap']==s['strict_instances']==0
        and s['G_must_pay_higher_instance'] is None for s in separation['statements'])
    decision=read(E/'PROVIDER_ROUTE_DECISION.json')
    assert decision['route']=='B' and decision['verdict']=='B1_REQUIRES_NEW_TCB_CONTRACT'
    assert decision['B1_admission']=='B1_BLOCKED_BY_CLOSE_RESERVE'
    assert decision['RESOURCE_GATE_PASS']=='NOT_OBTAINED' and decision['PASS_BOUNDED']==[]
    assert decision['F1']==decision['F4']=='UNRUN_RESOURCE_GATE'
    for name in ('B1_STORAGE_WITNESS_CONTRACT_DRAFT.json','FOUR_PERMISSION_DECISIONS_DRAFT.json'):
        data=read(OUT/'proposals'/name)
        assert all(data[key] is False for key in ('approved','user_approved','effective','runtime_enabled'))
        assert data['user_decision'] is None
    proposal=read(OUT/'proposals/B1_STORAGE_WITNESS_CONTRACT_DRAFT.json')
    assert [c['id'] for c in proposal['clauses']]==[f'SW-{i:02}' for i in range(1,26)]
    assert proposal['B_reserve'] is None and proposal['qualified_Receiver_exit_provider'] is None
    permissions=read(OUT/'proposals/FOUR_PERMISSION_DECISIONS_DRAFT.json')['decisions']
    assert len(permissions)==4 and all(p['user_decision'] is None and p['effective'] is False for p in permissions)
    binding=read(E/'CONTRACT_BINDING.json')
    for key in ('new_storage_witness','four_permissions','prior_minimal_close'):
        assert sha(binding[key]['path'])==binding[key]['sha256']
    for value in binding['prior_bindings'].values():
        if isinstance(value,dict) and 'path' in value:assert sha(value['path'])==value['sha256']
    caps=read(E/'RESOURCE_IMPACT_MODEL.json')['inherited_caps']
    assert caps=={'total_visits':1000000,'calibration_visits':100000,'total_wall_seconds':1800,
        'calibration_soft_seconds':300,'pre_TCB_seconds':120,'per_process_RLIMIT_AS':1073741824,'payload_parent_TasksMax':4}
    reference=read(E/'PRIMARY_REFERENCE_REGISTER.json')
    assert len(reference['sources'])==9 and all(r['deployment_proof'] is False for r in reference['sources'])

    errors=[];links=0;external_links=0
    for path in list(OUT.glob('*.md'))+[E/'PRIMARY_REFERENCE_NOTES.md']:
        content=path.read_text(encoding='utf-8')
        assert '不是' not in content,path.name
        for value in re.findall(r'\]\(([^)]+)\)',content):
            if value.startswith('https://'):
                external_links+=1;continue
            links+=1
            target=re.sub(r':\d+$','',value.strip('<>'))
            if not Path(target).is_file() and target!=(E/'DELIVERY_CHECK.json').as_posix():
                errors.append({'report':path.name,'target':target})
    assert not errors,errors
    scripts=[]
    for path in E.glob('*.py'):
        ast.parse(path.read_text(encoding='utf-8'));scripts.append(path.name)
    assert not list(OUT.rglob('*.patch')) and not list(OUT.rglob('*.diff'))
    assert not list(OUT.rglob('__pycache__'))
    save('ADMIN_REVIEW_NOTES.json',{'research_writer_first_attempt':'string-expression concatenation SyntaxError; no target execution',
        'repair':'administrative writer joins corrected, LaTeX escapes made explicit, report generation successful; review source reads explicitly use UTF-8 after the Windows GBK default rejected UTF-8 bytes',
        'documentation_lookup':'one web request used an unsupported find argument, then repeated with documented pattern field',
        'runtime_fault_tests':0,'source_edits':0,'independent_native_oracle_executions':0})
    save('DELIVERABLE_REVIEW.json',{'status':'PASS_RESEARCH_ARTIFACTS_ONLY','reports':12,'index':1,'answers':20,
        'providers':7,'qualified_providers':0,'evidence_items':18,'witness_categories':8,'observers':6,
        'fault_scenarios':7,'separation_statements':3,'contract_clauses':25,'permission_decisions':4,
        'healthy_receiver_stable_constant':7419,'healthy_receiver_generated_constant':9272,
        'no_duplicate_prepay':True,'B_reserve':None,'physical_reservation_qualified':False,
        'route':'B','verdict':'B1_REQUIRES_NEW_TCB_CONTRACT','B1_admission':'B1_BLOCKED_BY_CLOSE_RESERVE',
        'local_links_checked':links,'external_reference_links':external_links,'link_errors':errors,
        'administrative_scripts_syntax_checked':scripts,'runtime_imports':0,'source_implementation_edits':0,
        'review_provenance':'same-agent independent algebra/source-line/coverage checks; no independent native oracle execution'})
    print(json.dumps({'review':'PASS_RESEARCH_ONLY','reports':12,'answers':20,'links':links,
        'healthy_stable':7419,'route':'B','runtime_runs':0}))


if __name__=='__main__':
    main()
