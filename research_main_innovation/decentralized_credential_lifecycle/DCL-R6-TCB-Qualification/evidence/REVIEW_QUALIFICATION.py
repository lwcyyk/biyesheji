"""Administrative provenance, source coupling and arithmetic review; no model import."""
import ast
import hashlib
import json
import math
from pathlib import Path
import re
from INITIALIZE_REVIEW import ROOT,PREVIOUS,OUT,E,RUNTIME,read,sha,save

def main():
    reports=read(E/'REPORT_LIST.json')
    assert len(reports['required_reports'])==reports['count']==9
    assert all((OUT/n).is_file() for n in reports['required_reports']+reports['supplementary'])
    platform=read(E/'READ_ONLY_PLATFORM_RESULTS.json')
    assert len(platform['records'])==8 and platform['Linux_queries']==platform['WSL_Linux_exec_calls']==platform['WSL_distribution_starts']==0
    for row in platform['records']:
        assert row['start_utc'] and row['end_utc'] and row['target'] and row['argv']
        assert row['linux_boot_id'] is None
        if row['argv'][0].lower().endswith('wsl.exe'):
            assert row['argv'][1:] in (['--list','--running','--quiet'],['--list','--verbose'],['--version'],['--status'])
        for stream in ('stdout','stderr'):
            raw=Path(row[stream+'_raw']).read_bytes()
            assert len(raw)==row[stream+'_bytes'] and hashlib.sha256(raw).hexdigest()==row[stream+'_sha256']
            assert '\ufffd' not in row[stream+'_text']
    records={r['id']:r for r in platform['records']}
    assert records['H03_WSL_RUNNING']['exit_code']==0 and records['H03_WSL_RUNNING']['stdout_text']==''
    assert 'Stopped' in records['H04_WSL_REGISTERED']['stdout_text']
    assert records['H_QUOTA_D']['exit_code']==1 and '5' in records['H_QUOTA_D']['stdout_text']
    native=read(E/'NEW_PLATFORM_FACTS.json')
    assert native['new_platform_evidence'] is True and native['new_provider_evidence']=='NO_NEW_PROVIDER_EVIDENCE'
    assert native['same_host_volume_and_partition'] is True
    assert native['host_disk_mapping'][0]['DiskIndex']==0
    assert native['host_disk_mapping'][0]['Partition']=='Disk #0, Partition #2'
    assert native['host_filesystem']['allocation_unit_bytes']==4096 and native['guest_FS_type'] is None
    assert native['NTFS_quota_interface_support'] is True and native['NTFS_active_quota_state'] is None
    assert native['all_host_query_invocations']==9 and native['WSL_host_metadata_query_invocations']==5
    providers=read(E/'PROVIDER_QUALIFICATION.json')
    assert len(providers['plans'])==4 and providers['primary_status']=='TCB_PROVIDER_NOT_IDENTIFIED'
    assert providers['qualified_physical_providers']==providers['qualified_Receiver_retention_providers']==0
    stop=read(E/'STOP_FIRST_INODE_CONDITIONS.json')
    assert len(stop['candidates'])==3 and len(stop['input_matrix'])==18
    expected={'NORMAL','MAIN_EXHAUSTED','ZERO_USABLE_INODES','DATA_OR_METADATA_ENOSPC','EIO','ROOT_DEATH'}
    for candidate in stop['candidates']:
        assert {r['input'] for r in stop['input_matrix'] if r['candidate']==candidate['id']}==expected
    assert all(r['executed'] is False for r in stop['input_matrix'])
    witness=read(E/'WITNESS_QUALIFICATION.json')
    assert len(witness['facts'])==6 and witness['Receiver_retention_provider'] is None
    assert witness['group_empty_is_exact_exit_status'] is False and witness['host_client_exit_is_Receiver_waitpid'] is False
    costs=read(E/'RESOURCE_AND_CAPACITY_DELTA.json')
    assert all(costs[k] is None for k in ('B_reserve','B_B1_close','B_data','B_metadata','B_staging','B_witness','CPU','memory','FD','IO','fsync'))
    assert costs['prepay_write_bytes']==266752 and costs['prepay_is_capacity'] is False
    assert costs['inherited_caps']==read(PREVIOUS/'evidence/RESOURCE_IMPACT_MODEL.json')['inherited_caps']
    dependencies=read(E/'FORMAL_SOURCE_DEPENDENCIES.json')
    assert dependencies['module_imports']==dependencies['model_executions']==dependencies['fixture_generation']==0
    assert len(dependencies['files'])==8
    for item in dependencies['files']:
        assert sha(item['path'])==item['sha256']
        text=Path(item['path']).read_text(encoding='utf-8-sig');tree=ast.parse(text)
        nodes={n.name:n for n in tree.body if isinstance(n,ast.FunctionDef)}
        for function in item['functions']:
            assert hashlib.sha256(ast.get_source_segment(text,nodes[function['function']]).encode()).hexdigest()==function['source_sha256']
    compare=(RUNTIME/'src/compare.py').read_text(encoding='utf-8-sig')
    tree=ast.parse(compare)
    values={n.targets[0].id:ast.literal_eval(n.value) for n in tree.body
        if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)
        and n.targets[0].id in ('OBS','ACT')}
    assert len(values['OBS'])==len(values['ACT'])==4
    fixture=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='fixtures')
    fixture_count=1
    for node in fixture.body:
        if isinstance(node,ast.Expr) and isinstance(node.value,ast.Call) and isinstance(node.value.func,ast.Attribute) and node.value.func.attr=='append' and isinstance(node.value.func.value,ast.Name) and node.value.func.value.id=='out':fixture_count+=1
        elif isinstance(node,ast.For) and isinstance(node.target,ast.Name) and node.target.id=='partial':
            fixture_count+=len(ast.literal_eval(node.iter))
    assert fixture_count==13
    batch=ast.parse((RUNTIME/'src/run_batch.py').read_text(encoding='utf-8-sig'))
    run=next(n for n in batch.body if isinstance(n,ast.FunctionDef) and n.name=='run')
    named={n.targets[0].id:n.value for n in ast.walk(run) if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)}
    assert len(ast.literal_eval(named['mutants']))==9 and len(ast.literal_eval(named['mutation_jobs']))==10
    c=read(E/'FORMAL_STATIC_SCOPE_AND_COUNTS.json')
    assert c['F1_soft_pops_upper']==c['F1_replay_visits_upper']==6*12000+9*8000==144000
    assert c['F1_key_rows']==math.prod((3,2,2,3,2))==72
    assert c['F4_baseline_inputs']==13+2**4*2*2==77
    assert c['baseline_DP_calls_upper']==77*3*21*2==9702
    assert c['baseline_reference_solve_calls']==77*3==231
    assert c['validation_state_precharges_upper']==(9702+231+630+30)*6==63558
    win=[1,1+3*4,1+3*4+(3*4)**2];nodes=[2,2*(1+2),2*(1+2+4)]
    policies=[1,4,4**5]
    ref=sum(p*n for p,n in zip(policies,nodes))
    baseline=ref+42*sum(win)+(3+3*21*2)*6+42*sum(nodes)
    mutant=ref+21*sum(win)+(3+3*21)*6+21*sum(nodes)
    assert baseline==c['COST1_baseline_visit_upper']==23242
    assert mutant==c['COST1_stagewise_mutant_visit_upper']==18811
    assert baseline+mutant==c['COST1_baseline_plus_mutant_upper']==42053
    assert c['actual_models_executed']==0 and c['all_frozen_jobs_complete_under_1million'] is None
    contract=read(OUT/'proposals/B1_TCB_CONTRACT_DRAFT.json')
    assert [r['number'] for r in contract['clauses']]==list(range(1,19)) and contract['B_reserve'] is None
    formal=read(OUT/'proposals/FORMAL_ONLY_CONTRACT_DRAFT.json')
    assert formal['FORMAL_ONLY_RESOURCE_GATE']=='NOT_OBTAINED' and formal['FORMAL_ONLY_STATUS']=='UNRUN_PERMISSION'
    assert formal['PASS_FORMAL_ONLY']==[] and formal['original_RESOURCE_GATE_PASS']=='NOT_OBTAINED'
    assert formal['adapter_sha256'] is None and formal['execution_authorization'] is None
    for path in (OUT/'proposals').glob('*.json'):
        proposal=read(path)
        assert all(proposal[k] is False for k in ('approved','user_approved','effective','runtime_enabled'))
        assert proposal['user_decision'] is None
    bindings=read(E/'CONTRACT_BINDINGS.json')
    def check_binding(value):
        if isinstance(value,dict):
            if {'path','bytes','sha256'}<=set(value):
                path=Path(value['path']);assert sha(path)==value['sha256'] and path.stat().st_size==value['bytes']
            for item in value.values():check_binding(item)
        elif isinstance(value,list):
            for item in value:check_binding(item)
    check_binding(bindings)
    probe=read(E/'CONTROLLED_NATIVE_PROBE_SPEC.json')
    assert probe['executed']==0 and probe['executable_admission'] is False and probe['status']=='PREPARED_CONDITIONAL_NOT_SUBMITTED'
    assert probe['fault_commands_generated'] is False
    answers=read(E/'FINAL_SIXTEEN_ANSWERS.json')['answers']
    assert [a['number'] for a in answers]==list(range(1,17))
    decision=read(E/'FINAL_MACHINE_DECISION.json')
    assert decision['qualification']=='TCB_PROVIDER_NOT_IDENTIFIED' and decision['B1_admission']=='B1_BLOCKED_BY_CLOSE_RESERVE'
    assert decision['F1']==decision['F4']=='UNRUN_RESOURCE_GATE'
    links=0;errors=[]
    for path in OUT.glob('*.md'):
        text=path.read_text(encoding='utf-8');assert '不是' not in text,path.name
        for value in re.findall(r'\]\(([^)]+)\)',text):
            links+=1;target=re.sub(r':\d+$','',value.strip('<>'))
            if not Path(target).is_file() and target!=(E/'DELIVERY_CHECK.json').as_posix():errors.append((path.name,target))
    assert not errors,errors
    scripts=[]
    for path in E.glob('*.py'):
        ast.parse(path.read_text(encoding='utf-8'));scripts.append(path.name)
    assert not list(OUT.rglob('*.patch')) and not list(OUT.rglob('*.diff')) and not list(OUT.rglob('__pycache__'))
    save('DELIVERABLE_REVIEW.json',{'status':'PASS_RESEARCH_ARTIFACTS_ONLY','reports':9,'supplementary':2,'answers':16,
        'full_host_command_records':8,'bootstrap_query':1,'raw_streams_verified':16,'Linux_exec':0,'WSL_starts':0,
        'provider_status':'TCB_PROVIDER_NOT_IDENTIFIED','TCB_clauses':18,'witness_facts':6,'candidate_input_matrix':18,
        'formal_source_files_read_only':8,'formal_models_imported':0,'formal_models_executed':0,
        'COST1_conditional_visit_upper':42053,'formal_only_executed':0,'local_links_checked':links,'link_errors':errors,
        'administrative_scripts_parsed':scripts,'approval_flags_inactive':True,'old_gates_preserved':True,
        'review_provenance':'same-agent raw-byte/source-syntax/independent-arithmetic review; no native fault or model oracle execution'})
    print(json.dumps({'review':'PASS_RESEARCH_ONLY','reports':9,'answers':16,'links':links,'provider':'NOT_IDENTIFIED','model_runs':0}))

if __name__=='__main__':main()
