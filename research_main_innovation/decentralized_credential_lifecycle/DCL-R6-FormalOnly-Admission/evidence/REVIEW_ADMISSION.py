"""Review static artifacts, source pins, policy authority and byte arithmetic."""
import ast
import hashlib
import json
from pathlib import Path
import re
from INITIALIZE_ADMISSION import ROOT,PREVIOUS,OUT,E,RUNTIME,read,sha,save

def main():
    listing=read(E/'REPORT_LIST.json');assert listing['count']==len(listing['required_reports'])==12
    assert all((OUT/n).is_file() for n in listing['required_reports']+listing['supplementary'])
    answers=read(E/'FINAL_TWENTY_ANSWERS.json')['answers']
    assert [r['number'] for r in answers]==list(range(1,21))
    policy=read(OUT/'proposals/FO_P1_POLICY_APPROVAL.json')
    assert all(policy[k] is True for k in ('approved','user_approved','effective'))
    assert policy['runtime_enabled'] is False and policy['status']=='USER_APPROVED_SCOPE_ONLY'
    assert policy['exact_user_text'] in (E/'TASK_REQUEST.txt').read_text(encoding='utf-8')
    assert sha(policy['authority']['path'])==policy['authority']['sha256']
    for name in ('FO_P2_RESOURCE_CONTRACT_REVIEW.json','FO_P3_EXECUTION_AUTHORIZATION_DRAFT.json'):
        data=read(OUT/'proposals'/name)
        assert all(data[k] is False for k in ('approved','user_approved','effective','runtime_enabled'))
        assert data['user_decision'] is None
    resources=read(E/'RESOURCE_REQUIREMENT_MATRIX.json');assert len(resources['rows'])==16
    assert resources['frozen_proposed_caps']==read(PREVIOUS/'proposals/FORMAL_ONLY_RESOURCE_CONTRACT_DRAFT.json')['policy_caps']
    assert all(v is None for v in resources['unresolved_mandatory_hard_fields'].values())
    assert resources['numeric_caps_approved_in_this_request'] is False
    source=read(E/'FORMAL_SOURCE_LOCK.json');assert len(source['files'])==9
    assert source['model_imports']==source['fixture_calls']==source['solver_calls']==0
    for row in source['files']:
        path=Path(row['path']);assert sha(path)==row['sha256']
        text=path.read_text(encoding='utf-8-sig');tree=ast.parse(text)
        nodes={n.name:n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
        for f in row['functions']:
            node=nodes[f['name']]
            assert node.lineno==f['line'] and hashlib.sha256(ast.get_source_segment(text,node).encode()).hexdigest()==f['sha256']
    f1=read(E/'F1_JOB_RECIPE_LOCK.json')['jobs'];f4=read(E/'F4_INPUT_RECIPE_LOCK.json')
    assert len(f1)==15 and sum(r['descriptor']['mutant']=='none' for r in f1)==6
    assert len(f4['inputs'])==77 and len(f4['mutation_pairs'])==10
    assert f4['valid_declared_games']==75 and f4['invalid_validation_cases']==2
    assert len({r['id'] for r in f1+f4['inputs']})==92
    for r in f1+f4['inputs']:
        raw=json.dumps(r['descriptor'],ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
        assert hashlib.sha256(raw).hexdigest()==r['review_descriptor_sha256']
        assert r['materialized_input_path'] is None and r['materialized_input_sha256'] is None
    g64=[r['descriptor'] for r in f4['inputs'][13:]]
    assert [r['id'] for r in g64]==[f'G64_{i:02}' for i in range(64)]
    assert len({(tuple(r['fees']),r['alternative'],r['visible']) for r in g64})==64
    assert all(set(r['fees'])<=set((0,10)) and r['alternative'] in (5,15) for r in g64)
    assert all(r['descriptor']['params']['limit']==1 for r in f1)
    discovery=read(E/'INPUT_FILE_DISCOVERY.json')
    assert discovery['actual_runtime_inputs_found']==0 and discovery['missing_required_runtime_JSON']==92
    assert not discovery['matching_existing_files'] and not discovery['prior_archive_case_members']
    props=read(E/'F1_PROPERTY_SCOPE_MATRIX.json')
    assert len(props['rows'])==8 and [r['id'] for r in props['rows']]==[f'INV{i}' for i in range(1,9)]
    assert all(r['actual_label_lines'] for r in props['rows'])
    checker=(RUNTIME/'src/f1_check.py').read_text(encoding='utf-8-sig').splitlines()
    for row in props['rows']:
        for line in row['actual_label_lines']:assert checker[line['line']-1]==line['text']
    dp=(RUNTIME/'src/f4_dp.py').read_text(encoding='utf-8-sig');dp_ast=ast.parse(dp)
    total=next(n for n in ast.walk(dp_ast) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='total' for t in n.targets))
    assert isinstance(total.value,ast.IfExp) and ast.unparse(total.value.test)=="mutant == 'stagewise_max'"
    assert ast.unparse(total.value.orelse)=='z + fee'
    ref=(RUNTIME/'src/f4_reference.py').read_text(encoding='utf-8-sig')
    assert 'import f4_dp' not in '\n'.join(s for s in ref.splitlines() if not s.strip().startswith('"""'))
    assert 'import f4_reference' not in dp
    audit=read(E/'F4_REFERENCE_AUDIT.json')
    assert max(10+0,0+10)==audit['COST1_source_derived_math']['worst_cumulative']==10
    assert max(10,0)+max(0,10)==audit['COST1_source_derived_math']['stagewise_mutant']==20
    assert max(5+0,0+10)==audit['CE5_FULL_source_derived_math']['worst']==10
    assert audit['actual_DPorREF_calls']==0
    historical=read(E/'HISTORICAL_RESOURCE_LOCK.json')
    assert historical['v3_status']=='STATIC_CANDIDATE_NOT_RUN'
    for r in historical['files']:assert sha(r['path'])==sha(r['copy'])==r['sha256']
    assert historical['initial_R6_runs']['calibration_failed']=='memory'
    assert read(E/'SUPERVISOR_REUSE_AUDIT.json')['qualified_complete_FO_supervisor_count']==0
    capacity=read(E/'EVIDENCE_CAPACITY_REVIEW.json')
    assert sum(capacity['known_unique_results'].values())==104 and 92+104==capacity['known_unique_input_plus_result_paths']==196
    assert 256-196==capacity['policy_file_slots_remaining_for_all_other_objects']==60
    assert 15*2+1+77*2+10*2+1==capacity['old_driver_summary_publications_upper']==206
    assert 92+103+206==capacity['old_driver_semantic_data_publications_upper']==401
    assert 77*3*21==capacity['F4_all_inputs_threshold_rows_upper']==4851
    # Separate compact grammar count: braces, commas, colons, key/value tokens and LF.
    keys=('protocol','status','before','after','amount','cap','request','boottime','utc_ns','boot_id')
    key_tokens=sum(len(k)+2 for k in keys)
    prepared_value_widths=(15,10,1,1,1,7,4,1,1,38)
    prepared=2+(len(keys)-1)+len(keys)+key_tokens+sum(prepared_value_widths)+1
    committed=prepared+1
    j=capacity['old_scalar_meter_journal']
    assert (prepared,committed)==(j['PREPARED_line_min'],j['COMMITTED_line_min'])==(183,184)
    assert prepared+committed==367 and 1000000*367==j['journal_at_full_cap1000000_min']==367000000
    assert 367000000>capacity['policy_caps']['combined_file_byte_policy_envelope']==222298112
    assert capacity['status']=='FORMAL_ONLY_OUTPUT_BOUND_UNRESOLVED' and capacity['complete_lossless_generated_bytes'] is None
    changes=read(E/'INFRASTRUCTURE_CHANGE_REQUEST.json')
    assert len(changes['files'])==8 and not Path(changes['future_root']).exists()
    assert all(not Path(r['file']).exists() and r['created_now'] is False for r in changes['files'])
    assert changes['new_code_generated'] is False and changes['original_model_files_modified'] is False
    assert len(read(E/'COMPATIBILITY_GAP_MATRIX.json')['rows'])==6
    assert len(read(E/'RESOURCE_VIOLATION_SPEC.json')['cases'])==12
    assert all(r['executed'] is False for r in read(E/'RESOURCE_VIOLATION_SPEC.json')['cases'])
    lock=read(E/'EXECUTION_LOCK_DRAFT.json');assert lock['actual_argv'] is None and lock['required_missing_inputs']==92
    gates=read(E/'FO_GATE_DECISIONS.json')
    expected=['PASS_STATIC','BLOCKED','BLOCKED','CONDITIONAL_PASS','BLOCKED','PASS_STATIC','CONDITIONAL_PASS']
    assert [r['status'] for r in gates['gates']]==expected and gates['all_formal_execution_conditions_met'] is False
    def check(v):
        if isinstance(v,dict):
            if {'path','bytes','sha256'}<=set(v):
                p=Path(v['path']);assert sha(p)==v['sha256'] and p.stat().st_size==v['bytes']
            for item in v.values():check(item)
        elif isinstance(v,list):
            for item in v:check(item)
    check(read(E/'APPROVAL_OBJECT_BINDINGS.json'))
    decision=read(E/'FINAL_MACHINE_DECISION.json')
    assert decision['FO_P1']=='APPROVED_POLICY_ONLY' and decision['FO_P2']=='BLOCKED_NOT_EFFECTIVE'
    assert decision['FO_P3']=='PREPARED_NOT_SUBMITTABLE' and decision['F1_runs']==decision['F4_runs']==0
    assert decision['WSL_calls']==decision['platform_queries']==decision['new_adapter_or_supervisor_code']==0
    assert decision['F1']==decision['F4']=='UNRUN_RESOURCE_GATE' and decision['FORMAL_ONLY_STATUS']=='UNRUN_PERMISSION'
    assert read(E/'GENERAL_G_COMPARISON.json')['specific_instance_forcing_G_higher_cost'] is None
    links=0;errors=[]
    for p in OUT.glob('*.md'):
        text=p.read_text(encoding='utf-8');assert '不是' not in text,p.name
        for value in re.findall(r'\]\(([^)]+)\)',text):
            links+=1;target=re.sub(r':\d+$','',value.strip('<>'))
            if not Path(target).is_file() and target!=(E/'DELIVERY_CHECK.json').as_posix():errors.append((p.name,target))
    assert not errors,errors
    for p in E.glob('*.py'):ast.parse(p.read_text(encoding='utf-8'))
    assert not list(OUT.rglob('__pycache__')) and not list(OUT.rglob('*.patch')) and not list(OUT.rglob('*.diff'))
    save('DELIVERABLE_REVIEW.json',{'status':'PASS_STATIC_ADMISSION_ARTIFACTS_ONLY','reports':12,'supplementary':2,'answers':20,
        'policy_authority':'current explicit user text verified; policy effect only','source_files':9,'F1_recipes':15,'F4_recipes':77,
        'materialized_inputs_missing':92,'property_rows':8,'resource_rows':16,'resource_negative_specs':12,
        'compatibility_gaps':6,'proposed_absent_files':8,'known_input_result_paths':196,'summary_publications_upper':206,
        'old_scalar_min_journal_per_visit':367,'old_scalar_fullcap_min_journal':367000000,
        'arithmetic_only_not_model_runs':True,'FO_gate_statuses':expected,'local_links_checked':links,'link_errors':errors,
        'FO_P2_and_P3_inactive':True,'model_imports':0,'solver_calls':0,'new_execution_code':0,
        'provenance':'same-agent source/AST/descriptor/authority and independent grammar arithmetic review; no solver or resource test execution'})
    print(json.dumps({'review':'PASS_STATIC_ONLY','reports':12,'answers':20,'links':links,'policy':'APPROVED_SCOPE_ONLY','execution':'BLOCKED','models':0}))

if __name__=='__main__':main()
