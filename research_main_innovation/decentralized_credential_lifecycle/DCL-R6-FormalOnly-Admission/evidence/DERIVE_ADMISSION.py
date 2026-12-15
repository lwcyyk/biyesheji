"""Static source/AST review and approval records; no solver/fixture imports."""
import ast
import copy as copying
import hashlib
import itertools
import json
from pathlib import Path
from INITIALIZE_ADMISSION import ROOT,PREVIOUS,OUT,E,RUNTIME,ISOLATED,read,sha,record,save,copy

def canonical(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')
def desc_hash(v):return hashlib.sha256(canonical(v)).hexdigest()
def data_expr(node,env):
    if isinstance(node,ast.Constant):return node.value
    if isinstance(node,ast.Name):return copying.deepcopy(env[node.id])
    if isinstance(node,(ast.List,ast.Tuple)):return [data_expr(n,env) for n in node.elts]
    if isinstance(node,ast.Dict):
        result={}
        for key,value in zip(node.keys,node.values):
            if key is None:result.update(data_expr(value,env))
            else:result[data_expr(key,env)]=data_expr(value,env)
        return result
    raise ValueError('nonliteral AST outside administrative data grammar: '+type(node).__name__)

def main():
    assert read(E/'INITIAL_CHECK.json')['all_prior_unchanged']==11329
    sources=[];trees={};texts={}
    names=('f1_model.py','f1_check.py','f4_dp.py','f4_reference.py','compare.py','run_batch.py','guard.py','batch_identity.py','range_core.py')
    for name in names:
        p=RUNTIME/'src'/name;text=p.read_text(encoding='utf-8-sig');tree=ast.parse(text);trees[name]=tree;texts[name]=text
        functions=[{'name':n.name,'line':n.lineno,'end_line':n.end_lineno,
            'sha256':hashlib.sha256(ast.get_source_segment(text,n).encode()).hexdigest()}
            for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))]
        sources.append({**record(p),'functions':functions})
    save('FORMAL_SOURCE_LOCK.json',{'version':'RuntimeAdapt-static-1/r1','files':sources,
        'method':'read text/AST/hash only','model_imports':0,'fixture_calls':0,'solver_calls':0})
    historical=[ISOLATED/'batch01/src/guard.py',ISOLATED/'batch01/versions/v3/guard.py',
        ISOLATED/'batch01/versions/v3/V3_SOURCE_LOCK.json',ISOLATED/'batch01/inputs/batch01.json']
    hist=[]
    for p in historical:
        target=E/'HISTORICAL_RESOURCE_COPIES'/p.relative_to(ISOLATED/'batch01');copy(p,target)
        hist.append({**record(p),'copy':str(target)})
    save('HISTORICAL_RESOURCE_LOCK.json',{'files':hist,'read_or_executed':'READ_ONLY_NOT_IMPORTED',
        'v3_status':read(historical[2])['status'],'v3_bound_adapter':read(historical[2])['bound_adapter'],
        'initial_R6_runs':read(ROOT/'DCL-R6/evidence/stage_B/RUN_RESULTS.json')})
    def fn(file,name):return next(f for row in sources if Path(row['path']).name==file for f in row['functions'] if f['name']==name)
    save('FO_CURRENT_SOURCE_EXCERPTS.json',{'files':[
        {'path':str(RUNTIME/'src'/name),'sha256':sha(RUNTIME/'src'/name),'text':texts[name]} for name in names]})
    run=next(n for n in trees['run_batch.py'].body if isinstance(n,ast.FunctionDef) and n.name=='run')
    assignments={n.targets[0].id:n.value for n in ast.walk(run) if isinstance(n,ast.Assign) and len(n.targets)==1 and isinstance(n.targets[0],ast.Name)}
    env={};env['base']=data_expr(assignments['base'],env);env['branch']=data_expr(assignments['branch'],env)
    jobs=data_expr(assignments['jobs'],env);mutants=ast.literal_eval(assignments['mutants'])
    jobs +=[['M_'+m,copying.deepcopy(env['branch'] if m=='double_child' else env['base']),m] for m in mutants]
    extension=next(n for n in run.body if isinstance(n,ast.Expr) and isinstance(n.value,ast.Call)
        and isinstance(n.value.func,ast.Attribute) and isinstance(n.value.func.value,ast.Name)
        and n.value.func.value.id=='jobs' and n.value.func.attr=='extend' and isinstance(n.value.args[0],ast.List))
    jobs +=data_expr(extension.value.args[0],env)
    assert len(jobs)==15
    f1=[]
    for index,(name,params,mutant) in enumerate(jobs):
        descriptor={'name':name,'params':params,'mutant':mutant,'soft_pop_limit':12000 if mutant=='none' else 8000,
            'driver_source':record(RUNTIME/'src/run_batch.py'),'model_source':record(RUNTIME/'src/f1_model.py'),
            'checker_source':record(RUNTIME/'src/f1_check.py')}
        f1.append({'order':index,'id':name,'descriptor':descriptor,'review_descriptor_sha256':desc_hash(descriptor),
            'materialized_input_path':None,'materialized_input_sha256':None,
            'hash_scope':'review descriptor only; not bytes of runtime params JSON'})
    fixture_ids=['COST1','CE5_FULL','COMP_SAME_X','EMPTY_POST_INVALID','PARTIAL_POST_INVALID','OPEN_UNKNOWN',
        'NONUNIFORM','REAL_QUERY_COST','ZERO_INTERNAL','PREFIX_BAD','VISIBLE_COST','QUOTA_MODE','MISSING_OBSERVATION']
    compare_constants={n.value for n in ast.walk(trees['compare.py']) if isinstance(n,ast.Constant) and isinstance(n.value,str)}
    assert set(fixture_ids)<=compare_constants
    recipes=[]
    for index,name in enumerate(fixture_ids):
        descriptor={'id':name,'builder':'compare.fixtures','builder_function':fn('compare.py','fixtures'),
            'builder_module':record(RUNTIME/'src/compare.py'),'h':[0,1,2],'m':list(range(21)),
            'expected_input_class':'INVALID_NONEMPTY_POST' if name in ('EMPTY_POST_INVALID','PARTIAL_POST_INVALID') else 'FINITE_GAME'}
        recipes.append({'order':index,'id':name,'descriptor':descriptor,'review_descriptor_sha256':desc_hash(descriptor),
            'materialized_input_path':None,'materialized_input_sha256':None,'hash_scope':'review recipe only'})
    for i,(fees,alternative,visible) in enumerate(itertools.product(itertools.product((0,10),repeat=4),(5,15),(False,True))):
        descriptor={'id':f'G64_{i:02}','builder':'compare.cost_game via generated','fees':list(fees),'alternative':alternative,
            'visible':visible,'builder_module':record(RUNTIME/'src/compare.py'),'generated_function':fn('compare.py','generated'),
            'cost_game_function':fn('compare.py','cost_game'),'h':[0,1,2],'m':list(range(21))}
        recipes.append({'order':13+i,'id':descriptor['id'],'descriptor':descriptor,'review_descriptor_sha256':desc_hash(descriptor),
            'materialized_input_path':None,'materialized_input_sha256':None,'hash_scope':'review recipe only'})
    pairs=ast.literal_eval(assignments['mutation_jobs'])
    targets={r['id']+'.json' for r in f1+recipes}|{'KEY_AUTH_TABLE.json'}
    found=[]
    for base in (ROOT,ISOLATED):
        for p in base.rglob('*.json'):
            if p.is_relative_to(OUT):continue
            if p.name in targets:found.append(record(p))
    save('INPUT_FILE_DISCOVERY.json',{'expected_runtime_input_filenames':sorted(targets),
        'matching_existing_files':found,'search_scope':['current research tree','isolated history tree','prior READ1 ZIP member set'],
        'prior_archive_case_members':[r['relative'] for r in read(PREVIOUS/'READ1_MANIFEST.json')['files'] if Path(r['relative']).name in targets],
        'actual_runtime_inputs_found':len(found),'new_runtime_model_inputs_generated':0,
        'expected_F1_param_JSON':15,'expected_F4_game_JSON':77,'missing_required_runtime_JSON':92,
        'KEY_input':'72 tuples are an implicit source recipe; future explicit binding required, no extra unique input file presumed'})
    assert not found
    save('F1_JOB_RECIPE_LOCK.json',{'jobs':f1,'input_bytes_status':'MISSING_RUNTIME_JSON','model_functions_called':0})
    save('F4_INPUT_RECIPE_LOCK.json',{'inputs':recipes,'fixture_count':13,'G64_count':64,'valid_declared_games':75,
        'invalid_validation_cases':2,'mutation_pairs':[{'case_id':x,'mutant':m} for x,m in pairs],
        'KEY_tuple_count':72,'input_bytes_status':'MISSING_RUNTIME_JSON','fixture_functions_called':0})
    properties=[
        ('INV1','UniqueHistory','activation children per parent<=1; genesis values per cfg<=1','f1_check.violations10-20',
            'encoded activation/genesis uniqueness; no independent accepted-head history-prefix or per-replica PBFT proof'),
        ('INV2','UniqueChild','Stop child sets per parent<=1 plus3distinct member signers','f1_check.violations9-15',
            'fixed synthetic signer identities and branch job, not cryptographic forgery resistance'),
        ('INV3','SealSafety','ghost Release phase ACTIVE and position does not exceed parent Seal snapshot','f1_check.violations22-26',
            'old already issued right can still consume/send/late-result; no atomic external revocation'),
        ('INV4','RHOConservation','ghost outstanding obligations, exposure bits and dedup truth preserved in holders','f1_check.violations34-46',
            'current fields only; real provider effects/unknown creation and full native closure remain outside'),
        ('INV5','BudgetConservation','charged equals ghost Release count; charged+reserved<=fixed limit','f1_check.violations39-48',
            'application quota is distinct from execution visit budget; second admission slot disabled in transitions'),
        ('INV6','OriginPreservation','attempt origin/result_origin matches ghost original tuple','f1_check.violations49-52',
            'encoded4-component origin; no unencoded arbitrary body/provenance claim'),
        ('INV7','ReadySeparation','ghost ready_ok and ReadyState object mask15','f1_check.violations28-33',
            'synthetic per-Cfg readiness, no native Gate/V secret or deployment attestation'),
        ('INV8','CurrentAuthority','Release grant_ok/generation match; send facts per attempt<=1','f1_check.violations26-30',
            'source-owned predicates and4attempt slots; not current authorization of all future external IO')]
    save('F1_PROPERTY_SCOPE_MATRIX.json',{'rows':[{'id':key,'name':name,'actual_assertion':assertion,
        'actual_label_lines':[{'line':i,'text':line} for i,line in enumerate(texts['f1_check.py'].splitlines(),1) if key+'_' in line],
        'source':record(RUNTIME/'src/f1_check.py'),'checker_function':fn('f1_check.py','violations'),
        'input_jobs':[r['id'] for r in f1],'expected_enumeration':'reachable canonical states for each exact params/mutant; no mathematical state total supplied',
        'meter':'budget.visit before each queue pop; replay charged separately','failure_evidence':'raw params/version + parent edge chain + violating state + independent monitor/replay + finite scope',
        'grant_condition':'complete declared job, no overflow/resource gaps, mutation calibration and retained evidence; qualified assertion scope only',
        'boundary':boundary} for key,name,assertion,location,boundary in properties],
        'search':{'engine':'BFS deque; canonical JSON sort_keys exact state dedup','state_compression':'no semantic quotient beyond exact canonical equality',
            'seq_max':12,'configs_max_in_frozen_jobs':3,'tasks':2,'attempt_slots':4,'business_enabled_slots':'a=t*2 only',
            'normal_soft_pops':12000,'mutant_soft_pops':8000,'overflow_status':'INCONCLUSIVE_DOMAIN',
            'resource_status':'INCONCLUSIVE_LIMIT','PASS_status_requires':'queue exhausted and no domain_overflow'},
        'independence':'monitor reconstructs from history/ghost without calling transition guards; replay still calls same model.successors',
        'paper_spec_coverage_gaps':['25/125 fault identity families not enumerated by15jobs','second slot native-dependent disabled',
            'INV1 implemented as activation/genesis uniqueness, no acceptedHeads prefix relation','no replica-level PBFT network or real provider semantics']})
    save('F4_REFERENCE_AUDIT.json',{'DP':record(RUNTIME/'src/f4_dp.py'),'REF':record(RUNTIME/'src/f4_reference.py'),
        'compare':record(RUNTIME/'src/compare.py'),'shared_business_implementation':False,
        'shared_inputs_and_admin_budget':True,'DP_imports_reference':False,'REF_imports_DP':False,
        'cost_source':'fee=sum microstep costs; normal total=z+fee; stagewise max only selected mutant',
        'COST1_source_derived_math':{'world0':{'a':10,'b':0,'total':10},'world1':{'a':0,'b':10,'total':10},
            'worst_cumulative':10,'direct_c':15,'stagewise_mutant':20,'result_kind':'ARITHMETIC_ONLY_NOT_SOLVER_OUTPUT'},
        'CE5_FULL_source_derived_math':{'initial_costs':[5,0],'next_costs':[0,10],'worst':10,
            'm5':'no feasible full-world path for a; no actual DP call','drop_mode_risk':'keep z5/mode0 and discard z0/mode1'},
        'h_scope':[0,1,2],'m_scope':[0,20],'policy_table_widths':[0,1,5],'policy_counts':[1,4,1024],
        'properties':['Soundness','Completeness','CostAccuracy','ObservationUniformity','TerminalCorrectness','CompressionCorrectness'],
        'validators':'separate implementations; frozen invalid empty/partial successor inputs must agree on rejection',
        'invalid_case_PASS_interpretation':'INPUT_VALIDATION_AGREEMENT only; never a valid-game safety/completeness conclusion',
        'min_counterexample_scope':'mutant_case first h then m in declared loops; interpreter first discovered failing world/trace, not globally shortest',
        'h_greater2':'not a permitted exhaustive reference claim','actual_DPorREF_calls':0})

    supervisor_rows=[
        ('Linux guard current','kernel cgroup/memory/swap/pids/AS, watchdog check, ledger','tied to native ticket/T0/ROOT/C09/MR; group memory4GiB, no FO CPU/NOFILE/output enforcement','REFERENCE_ONLY_NOT_REUSABLE_AS_IS'),
        ('Windows batch01 v1/v2','Job and counter were exercised historically','memory qualification failed; wall/parent/tree tests unrun; commit and RSS distinct','FAILED_HISTORICAL_QUALIFICATION'),
        ('Windows v3/static03','pre-resume assignment concept and fail-closed gates','require_strict_bound_adapter unconditionally rejects; static candidate, not run','CLOSED_NO_CERTIFIED_ADAPTER'),
        ('mature kernel controls','cgroup v2,RLIMIT_AS/CPU/NOFILE,systemd stop/pidfd or real waitpid','need new exact FO binding/readback/parent/collector/resource evidence; no native execution here','CAPABILITY_REFERENCE_ONLY')]
    save('SUPERVISOR_REUSE_AUDIT.json',{'rows':[{'candidate':a,'capability':b,'limitation':c,'status':d} for a,b,c,d in supervisor_rows],
        'qualified_complete_FO_supervisor_count':0,'source_or_kernel_capability_implies_FO_resource_gate':False,
        'historical_job_peak_metric':'commit peak145354752; exact aggregate working set unmeasured',
        'new_supervisor_implemented':False,'native_qualification_executed':0})
    prior_resource=read(PREVIOUS/'proposals/FORMAL_ONLY_RESOURCE_CONTRACT_DRAFT.json')
    caps=prior_resource['policy_caps']
    resource_items=[
        ('CPU','worker rate1core and1199/1200CPU seconds proposed','supervisor/collector/host aggregate CPU envelope and pre-start enforcement',None),
        ('wall',1800,'independent clock, work1740, kill/reap/close within total; actual bounded termination delay absent',None),
        ('AS',1073741824,'per-process AS; no inferred tree RSS',None),
        ('memory_tree',1073741824,'cgroup aggregate charged memory/swap0 before all child execution',None),
        ('tasks_threads',4,'worker1/thread1 plus parents/collectors counted; lifetime restart denied',None),
        ('FD',64,'per-process inherited/enforced readback plus supervisor FD envelope absent',None),
        ('visits',1000000,'predebit trusted meter; qualification100000 included; no reset across failure/replay',None),
        ('timeout_stop',1740,'actual identity-bound kill/reap and bounded lock/systemcall/scheduling assumptions',None),
        ('parent_supervisor','required independent trusted parent','parent failure and no-restart persistent state; own cost unknown',None),
        ('real_exit','required waitpid/pidfd/group facts','exit of entire intended tree and identity, not child exit code alone',None),
        ('files',256,'all raw/source/input/runtime/metadata/archive/failed staging included',None),
        ('result_bytes',67108864,'lossless mandatory payloads and prewrite aggregate limiter unimplemented',None),
        ('stdout_bytes',None,'explicit stream cap/aggregate pool assignment required',None),
        ('stderr_bytes',None,'explicit stream cap including tracebacks/OS errors required',None),
        ('temporary_bytes',67108864,'actual staging/temp namespace and writer coverage required',None),
        ('evidence_integrity','required complete SHA/size/set/CRC','independent bounded reader, failure output and supervisor cost/profile unknown',None)]
    save('RESOURCE_REQUIREMENT_MATRIX.json',{'frozen_proposed_caps':caps,'rows':[{'item':a,'proposal_value':b,'required_enforcement':c,
        'qualified_enforcement_certificate':d,'status':'BLOCKED'} for a,b,c,d in resource_items],
        'unresolved_mandatory_hard_fields':{'supervisor_CPU':None,'supervisor_memory':None,'supervisor_FD':None,'stdout_max_bytes':None,
            'stderr_max_bytes':None,'actual_kill_reap_delay':None,'output_hard_limit_provider':None,'single_record_max_bytes':None},
        'numeric_caps_approved_in_this_request':False,'resource_gate':'NOT_OBTAINED'})
    visits={
        'unit_definitions':{'F1_BFS':'one predebit before popped state and monitor','F1_replay':'one per replay edge plus final monitor',
            'F4_DP':'each win call including cache hits','TRACE_REF':'one per concrete trace queue pop',
            'validation':'run_batch wrapper prepays one per model state before DP.validate/REF.input_problem',
            'KEY':'one per tuple in3*2*2*3*2'},
        'not_covered_by_visit_number_alone':['F1 generated successors/deepcopy/canonicalization before future pops',
            'IO/hash/JSON/copies/oracle administration','unbounded wait/lock/manager operations; require independent CPU/memory/wall'],
        'F1_soft_pops_upper':144000,'F1_replay_visits_upper':144000,'KEY_rows':72,
        'old_Budget_dependencies':'native _TICKET/kernel admission/guardian/state/T0/ledger paths',
        'N_plus1':'existing _reserve checks used+amount before writing; independent FO meter/issuer not instantiated',
        'counter_corruption':'reject and keep uncertainty/charged prefix; no reinit/refund/regrant',
        'exact_full_visit_total':None,'new_meter_created':False}
    save('VISIT_ACCOUNTING_REVIEW.json',visits)
    failures=['N_PLUS_1','COUNTER_CORRUPTION','MEMORY_OVERFLOW','DESCENDANT_ESCAPE','FD_OVERFLOW','STDOUT_OVERFLOW',
        'STDERR_OVERFLOW','DISK_OUTPUT_OVERFLOW','MODEL_CRASH','ORACLE_EXCEPTION','TIMEOUT_CHILD_SURVIVES','RESTART_AFTER_CLOSE']
    save('RESOURCE_VIOLATION_SPEC.json',{'cases':[{'id':f'FR-{i:02}','trigger':v,
        'required':'deny further work; trusted parent stop/reap; retain bounded raw/partial facts; no accepted PASS_FORMAL_ONLY',
        'independent_oracle':'kernel/identity/raw ledger and byte/file counters; exact survivor status not inferred from self report',
        'executed':False} for i,v in enumerate(failures,1)],'tests_run':0})
    output={'status':'FORMAL_ONLY_OUTPUT_BOUND_UNRESOLVED','policy_caps':caps,
        'known_unique_runtime_inputs':92,'known_unique_results':{'F1':15,'KEY':1,'F4':77,'F4_mutants':10,'summary':1},
        'known_unique_input_plus_result_paths':196,'policy_file_slots_remaining_for_all_other_objects':60,
        'full_required_manifest':None,'all_source_runtime_adapter_meta_raw_temp_archive_paths_included':False,
        'old_driver_summary_publications_upper':206,'old_driver_semantic_data_publications_upper':401,
        'publication_count_scope':'normal full frozen job schedule:92input +103per-job/key reports +206summary; excludes ledger, stdout, collector and archives',
        'F1_CE_trace_rows_upper':{'baseline':12000,'mutant':8000},
        'F1_single_serialized_state_max':None,'F1_label_token_max':None,
        'F1_counterexample_formula':'L*(S_state+S_event+K_row)+B_params+B_result_fields; each physical object/path counted once',
        'normal_progress_lines_upper':102,'normal_progress_only_bytes_upper':13056,
        'progress_scope':'fixed name/status/visit profile and128ASCII bytes per progress row; does not bound error/traceback or independent probe streams',
        'F4_policy_records_per_input_upper':1029,'threshold_rows_per_input_upper':63,
        'F4_all_inputs_threshold_rows_upper':77*63,'F4_serialized_record_max':None,
        'exception_repr_traceback_raw_max':None,'complete_lossless_generated_bytes':None,'peak_actual_physical_bytes':None,
        'RLIMIT_FSIZE_is_aggregate_output_limit':False,'ZIP_after_the_fact_size_check_is_prewriting_hard_bound':False,
        'raw_integrity_rule':'truncated or omitted required payloads cannot receive PASS; failure prefix may persist with incomplete flag',
        'original256_257_changed':False}
    minimum_row={'protocol':'EXACT-RANGE/1','status':'PREPARED','before':0,'after':1,'amount':1,'cap':1000000,
        'request':None,'boottime':0,'utc_ns':0,'boot_id':'0'*36}
    prepared_min=len(json.dumps(minimum_row,sort_keys=True,separators=(',',':')).encode())+1
    committed_min=len(json.dumps({**minimum_row,'status':'COMMITTED'},sort_keys=True,separators=(',',':')).encode())+1
    scalar_min=prepared_min+committed_min
    output['old_scalar_meter_journal']={'schema_source':'guard629-682; _append_journal624-628',
        'scope':'N completed scalar visits, UUID36 and nonnegative numeric tokens; static serialization lower bound only',
        'PREPARED_line_min':prepared_min,'COMMITTED_line_min':committed_min,'rows_per_visit':2,
        'journal_bytes_per_visit_min':scalar_min,'journal_at_qualification100000_min':100000*scalar_min,
        'journal_at_full_cap1000000_min':1000000*scalar_min,
        'nonRoot_healthy_fsync_per_visit':7,'Root_healthy_fsync_per_visit':9,
        'cap_comparison':'if all completed scalar visits must retain original journal, full-cap journal alone exceeds proposed212MiB envelope; this does not prove frozen model traversal reaches N',
        'new_billing_design_required':True,'F1_F4_visits_executed_for_derivation':0}
    assert 1000000*scalar_min>caps['combined_file_byte_policy_envelope']
    save('EVIDENCE_CAPACITY_REVIEW.json',output)
    future=ROOT/'DCL-R6-FormalOnly-Infrastructure-PROPOSED'
    assert not future.exists()
    slots=[
        ('src/fo_adapter.py','load_locked_functions / materialize_inputs / execute_F1_then_F4','Import/I/O/failure-stage scheduling',
            ['no semantic function-body changes','old run_batch remains native-gated','F1 inconclusive/coverage gap blocks F4']),
        ('src/fo_launcher.py','qualify_limits / start_once / stop_and_reap','resource binding and independent lifecycle',
            ['pre-start tree enforcement','parent+collector resources included','no automatic restart']),
        ('src/fo_meter.py','predebit / verify_counter / seal','trusted monotonic visit accounting',
            ['all semantic/ref/replay/validation work charged','corruption fails closed','no old ledger initialization']),
        ('src/fo_evidence.py','capture_stream / reserve_bytes / commit_result / build_manifest','bounded raw IO/byte/file/temp handling',
            ['all sinks covered before write','no trace truncation followed by PASS','archive work shares time/resources']),
        ('src/fo_oracle.py','verify_inputs / replay_and_check / review_complete_scope','independent raw/evidence checks',
            ['F4 reference remains separate','F1 same-relation replay provenance explicit','absence claim requires complete traversal proof/recheck plan']),
        ('src/fo_regression.py','resource_boundary_cases / mutation_coverage / namespace_negative','isolated qualification tests',
            ['12resource violations','model functions unchanged','no original native gate PASS']),
        ('inputs/FO_RESOURCE_CONTRACT.json','data schema only','exact approved numeric/profile policy',['no mandatory null before effect']),
        ('review/FO_EXECUTION_LOCK.json','hash/argv/input/resource/oracle binding only','execution lock',['all actual files exist and hashes recompute'])]
    changes=[]
    for rel,functions,purpose,invariants in slots:
        changes.append({'file':str(future/rel),'current_sha256':None,'status':'PROPOSED_ABSENT','functions':functions,
            'purpose':purpose,'semantic_change_permitted':False,'needs_implementation_permission':True,
            'invariants':invariants,'negative_specs':failures,'resource_delta':None,
            'rollback':'withdraw isolated candidate namespace/version; retain all failures, old closed ledgers and evidence; never resume old budget',
            'created_now':False})
    save('INFRASTRUCTURE_CHANGE_REQUEST.json',{'future_root':str(future),'files':changes,
        'original_model_files_modified':False,'new_code_generated':False,'permission_status':'NOT_AUTHORIZED',
        'additional_implementation_test_permission_needed':True})
    compat=[
        ('Import','f1_check6 imports guard.LimitReached; compare8 imports ROOT/write/digest; guard31-42 exact namespace and Unix deps',
            'reviewed isolated compatibility/import facade for mathematical APIs; no successful require_formal_admission stub','function bodies unchanged; dependency binding is reviewable','src/fo_adapter.py'),
        ('I/O','compare save_input/check_case use old ROOT and write; run_batch old reports/summary paths',
            'new bounded result namespace, exact codec, input bytes and raw completeness mapping','I/O observations only; no changed transition/cost semantics','src/fo_adapter.py + src/fo_evidence.py'),
        ('Resource','guard.Budget requires _TICKET/native kernels/watchdog/old ledger; old service memory4GiB vs FO1GiB',
            'qualified independent limits/meter/parent and bounded collector','execution infrastructure only','src/fo_launcher.py + src/fo_meter.py'),
        ('Input lock','92runtime JSON absent; per-test descriptors and recipe hashes are not materialized input SHA',
            'approved materialization then canonical bytes/hash/oracle alignment before model entry','exact frozen domains; no shrinking/extra assumptions','src/fo_adapter.py + review/FO_EXECUTION_LOCK.json'),
        ('Evidence','summary/result report counts exist but no complete lossless byte bound/stream and collector enforcement',
            'bounded prewrite capture, exact required manifest, verifier, failure states','new independent result category only','src/fo_evidence.py + src/fo_oracle.py'),
        ('First failure','old driver continues after F1 limit/domain/coverage gaps and F4 mutation gaps',
            'explicit stage barrier; unexpected failure stops, expected mutation counterexample remains calibration success','scheduling only, per-job semantic outcome unchanged','src/fo_adapter.py')]
    save('COMPATIBILITY_GAP_MATRIX.json',{'rows':[dict(zip(('gap','source_reason','required_change','semantic_boundary','proposed_files'),r))|
        {'code_permission_required':True,'current_status':'BLOCKED'} for r in compat],
        'preferred_original_entry_reuse':'not possible as-is without native gates; direct old entry must remain closed',
        'F1_absence_oracle_gap':'current PASS result lacks full state/edge certificate; independently checkable absence evidence or budgeted complete recheck must be designed before strong independent-verification claim'})
    save('ORACLE_AND_FIRST_FAILURE_RULES.json',{'F1':'independent ghost monitors and same-model edge replay; no second-model independence claim; complete coverage/absence evidence plan still required',
        'F4':'independent DP vs direct interpreter, shared immutable inputs only; validate strategy cost/uniformity/prefix/terminal',
        'rules':[
            {'trigger':'unexpected baseline counterexample','decision':'save full input/trace and charged replay, then STOP; investigate before F4'},
            {'trigger':'baseline limit/domain overflow','decision':'INCONCLUSIVE, STOP stage advancement; no renamed/smaller scope PASS'},
            {'trigger':'expected mutant counterexample verified','decision':'calibration success, preserve artifact and continue only under declared remaining budget'},
            {'trigger':'mutation not detected','decision':'COVERAGE_GAP and STOP; not protocol safety evidence'},
            {'trigger':'known invalid EMPTY/PARTIAL input rejection agreement','decision':'INPUT_VALIDATION_AGREEMENT, no valid-game safety conclusion'},
            {'trigger':'oracle error/DPREF mismatch/resource/output violation/uncertain survivor','decision':'STOP, no accepted PASS_FORMAL_ONLY; raw/partial integrity axes explicit'}],
        'oracle_runs':0})
    proposed_dir=OUT/'proposals';proposed_dir.mkdir(parents=True,exist_ok=True)
    auth=read(E/'AUTHORIZATION_BINDING.json')
    policy={'schema':'FORMAL-ONLY-POLICY-APPROVAL/1','version':'FO-Admission/policy-1',
        'object':'FO-P1','category':'FORMAL_ONLY_BOUNDED_CHECK','status':'USER_APPROVED_SCOPE_ONLY',
        'approved':True,'user_approved':True,'effective':True,'runtime_enabled':False,
        'user_decision':'APPROVE_FROZEN_FINITE_MODEL_POLICY_ONLY','authority':auth['task_request'],
        'exact_user_text':auth['FO_P1_user_policy_approval_text'],
        'effect_scope':'policy classification and proof boundary only; no resource, code, platform batch or execution grant',
        'allowed_F1':'INV1-8 actual encoded monitor definitions and declared frozen domains only',
        'allowed_F4':['Soundness','Completeness','CostAccuracy','ObservationUniformity','TerminalCorrectness','CompressionCorrectness'],
        'result_name':'PASS_FORMAL_ONLY','result_required_bindings':['model hash','actual input hash','finite search domain','properties',
            'reference identity','approved and qualified resource contract','complete execution evidence'],
        'forbidden_inferences':['RESOURCE_GATE_PASS','native C09 success','B1 reserve guarantee','MR native closure or cross-instance approval',
            'complete credential-manager deployment safety','infinite-state security','new architecture originality'],
        'does_not_approve':['FO-P2 resource effect','FO-P3 execution','new adapter or supervisor implementation','new WSL batch'],
        'PASS_FORMAL_ONLY':[]}
    p1=proposed_dir/'FO_P1_POLICY_APPROVAL.json';p1.write_text(json.dumps(policy,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    p2data={'schema':'FORMAL-ONLY-RESOURCE-REVIEW/1-DRAFT','object':'FO-P2','approved':False,'user_approved':False,
        'effective':False,'runtime_enabled':False,'user_decision':None,'status':'BLOCKED_MANDATORY_ENFORCEMENT_AND_OUTPUT_FIELDS',
        'frozen_proposal_reference':record(PREVIOUS/'proposals/FORMAL_ONLY_RESOURCE_CONTRACT_DRAFT.json'),
        'reviewed_policy_caps':caps,'mandatory_missing':read(E/'RESOURCE_REQUIREMENT_MATRIX.json')['unresolved_mandatory_hard_fields'],
        'qualified_supervisor':None,'hard_output_provider':None,'implementation_and_qualification_receipt':None,
        'FORMAL_ONLY_RESOURCE_GATE':'NOT_OBTAINED'}
    p2=proposed_dir/'FO_P2_RESOURCE_CONTRACT_REVIEW.json';p2.write_text(json.dumps(p2data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    p3data={'schema':'FORMAL-ONLY-EXECUTION-AUTHORIZATION/1-DRAFT','object':'FO-P3','approved':False,'user_approved':False,
        'effective':False,'runtime_enabled':False,'user_decision':None,'status':'PREPARED_NOT_SUBMITTABLE',
        'actual_argv':None,'actual_launcher_sha256':None,'materialized_input_lock':None,'actual_environment_identity':None,
        'semantic_source_lock':record(E/'FORMAL_SOURCE_LOCK.json'),'F1_input_recipes':record(E/'F1_JOB_RECIPE_LOCK.json'),
        'F4_input_recipes':record(E/'F4_INPUT_RECIPE_LOCK.json'),'resource_contract_effective':False,
        'requirements':['all FO1-7 conditions and independent approvals','F1 then verified F1 before F4','full unchanged input and mutation coverage',
            'first-failure rules','single total debit/time across all work','bounded exit/retention/oracle evidence'],
        'execution_instance':None,'T0':None,'deadline':None,'new_budget':None,'model_runs':0}
    p3=proposed_dir/'FO_P3_EXECUTION_AUTHORIZATION_DRAFT.json';p3.write_text(json.dumps(p3data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    save('EXECUTION_LOCK_DRAFT.json',{'status':'BLOCKED_INCOMPLETE','source_lock':record(E/'FORMAL_SOURCE_LOCK.json'),
        'actual_source_files':len(sources),'materialized_inputs':0,'required_missing_inputs':92,'KEY_input_binding':'recipe only',
        'adapter_launcher_meter_output_oracle_hashes':None,'actual_argv':None,'resource_effectiveness_receipt':None,
        'code_permission':False,'execution_permission':False})
    gates=[('FO-1','PASS_STATIC','actual encoded model/recipe/property boundaries recorded, broader paper/native domains excluded'),
        ('FO-2','BLOCKED','mandatory limits/enforcer/supervisor/stop fields null or unqualified'),
        ('FO-3','BLOCKED','92materialized JSON and actual adapter/argv/qualified runtime execution lock absent'),
        ('FO-4','CONDITIONAL_PASS','separate F4 semantics and F1 ghost monitor/replay scope identified; independent completeness evidence pending'),
        ('FO-5','BLOCKED','FORMAL_ONLY_OUTPUT_BOUND_UNRESOLVED and no bounded prewrite collector'),
        ('FO-6','PASS_STATIC','policy results isolated from native/B1/MR/original gates'),
        ('FO-7','CONDITIONAL_PASS','eight exact absent infrastructure slots and permission/test/rollback duties defined; implementation and execution not authorized')]
    save('FO_GATE_DECISIONS.json',{'gates':[{'id':i,'status':s,'reason':r} for i,s,r in gates],
        'all_formal_execution_conditions_met':False,'policy_effect_is_resource_or_execution_approval':False})
    save('APPROVAL_OBJECT_BINDINGS.json',{'FO-P1':record(p1),'FO-P2':record(p2),'FO-P3':record(p3),
        'prior_resource':record(PREVIOUS/'proposals/FORMAL_ONLY_RESOURCE_CONTRACT_DRAFT.json'),
        'prior_chain':read(PREVIOUS/'evidence/CONTRACT_BINDINGS.json')})
    save('B1_DEPENDENCY_FREEZE.json',{'state':'FROZEN_NO_REAUDIT','main_route':'TCB_REQUIRES_ADDITIONAL_PROVIDER',
        'B1_admission':'B1_BLOCKED_BY_CLOSE_RESERVE','B_reserve':None,'B_B1_close':None,
        'Receiver_retention_provider':None,'old256_257':'UNCHANGED','MR':'PROPOSED_NOT_EFFECTIVE',
        'FO_policy_propagates_to_B1':False,'B1_source_or_platform_scans_this_task':0})
    save('GENERAL_G_COMPARISON.json',{'input_family':'fixed F1/F4 finite job recipes and N charged units up to the declared cap, including error/limit prefixes',
        'metrics':['hard tree resource bounds','durable metering bytes/syscalls','lossless required output bytes','trusted supervisor cost'],
        'strongest_G':'standard pre-start OS controls, trusted monotonic/prepaid accounting, bounded IO and independent reference/evidence checks',
        'engineering_options':['kernel cgroup/RLIMIT or qualified Job controls','standard prepaid blocks/monotonic credits','bounded raw/append collection','direct policy interpreter'],
        'prediction_strict_gap':0,'specific_instance_forcing_G_higher_cost':None,'verdict':'COVERED_BY_G',
        'old_scalar_journal_cost_is_originality_proof':False,'STRICT_SEPARATION_INSTANCES':0,'IMPLEMENTATION_GATE':'CLOSED',
        'new_research_mechanism_proposed':False,'new_mechanism_implementation':0})
    answers=[
        ('PASS_STATIC','FO-P1按本轮用户明确文本记录政策批准，仅为冻结有限模型范围；资源与执行仍独立。'),
        ('BLOCKED','15个F1配方及8类实际monitor已锁；15个实际params JSON缺席。INV1等按编码子断言表述，未冒称更广论文域。'),
        ('CONDITIONAL_PASS','F4 DP和direct interpreter业务实现分离，共享输入/行政计量；独立执行/证据核验未运行。'),
        ('PASS_STATIC','COST1累计z+fee保持，CE5_FULL与G64配方真实源码哈希及64参数组合已锁；77实例JSON仍缺。'),
        ('CONDITIONAL_PASS','完整指定编码域且独立参考、资源及证据合规后，才可给各实际INV和F4-P1…P6有限结论。'),
        ('PASS_STATIC','原生C09/MR/B1、秘密/密码学/PBFT实现、完整资源/部署、无限状态及原创性继续独立未证。'),
        ('BLOCKED','有成熟内核能力和历史代码可参考；合格完整FO监督器0，Windows v3明确拒绝，Linux入口依赖旧原生门。'),
        ('CONDITIONAL_PASS','访问单位和预扣位置明确；独立namespace计量器、损坏/并发/重启责任及其资格尚缺，不能直接复用旧账。'),
        ('BLOCKED','数值来自READ1待批政策；父/collector成本、终止时延等强制字段null，CPU/FD等完整前置执行证书未取得。'),
        ('BLOCKED','256/212MiB为政策上限；已知196输入/结果路径，全部原件目录和单记录/错误/流字节界仍未闭合。'),
        ('BLOCKED','当前driver会在部分inconclusive/覆盖缺口后继续；独立stage barrier及有界停止/回收证据尚未实现。'),
        ('CONDITIONAL_PASS','需要Import、I/O、Resource、Input lock、Evidence及first-failure六类适配，原模型/原入口保持。'),
        ('PASS_STATIC','八个明确PROPOSED_ABSENT文件及函数/保持式/负向/资源/回退已有新许可申请，当前code许可0。'),
        ('BLOCKED','执行锁不完整：92实际输入、adapter/launcher/meter/output/oracle hashes、实际argv/资源生效凭据均缺。'),
        ('CONDITIONAL_PASS','F4 h≤2参考及重放范围明确；F1同模型edge replay来源明确，完整absence独立证据方案待补。'),
        ('BLOCKED','FORMAL_ONLY_RESOURCE_GATE仍NOT_OBTAINED，当前缺项不支持取得资格。'),
        ('BLOCKED','FO-P3只保留草案，PREPARED_NOT_SUBMITTABLE；本轮不提交可执行授权或运行。'),
        ('PASS_STATIC','B1/旧256257/MR/原完整资源门保持原状态，政策批准没有传播。'),
        ('PASS_STATIC','严格分离实例0，成熟隔离/计量被G覆盖，IMPLEMENTATION_GATE=CLOSED。'),
        ('CONDITIONAL_PASS','下一步仅可审精确基础设施实施/输入物化/硬界和oracle验证准备许可；具体执行待全部门与专项许可。')]
    save('FINAL_TWENTY_ANSWERS.json',{'answers':[{'number':i,'status':s,'answer':a} for i,(s,a) in enumerate(answers,1)]})
    save('FINAL_MACHINE_DECISION.json',{'verdict':'FORMAL_ONLY_ADMISSION_BLOCKED','FO_POLICY_STATUS':'USER_APPROVED_SCOPE_ONLY',
        'FO_P1':'APPROVED_POLICY_ONLY','FO_P2':'BLOCKED_NOT_EFFECTIVE','FO_P3':'PREPARED_NOT_SUBMITTABLE',
        'FORMAL_ONLY_OUTPUT_BOUND':'UNRESOLVED','FORMAL_ONLY_RESOURCE_GATE':'NOT_OBTAINED','FORMAL_ONLY_STATUS':'UNRUN_PERMISSION',
        'PASS_FORMAL_ONLY':[],'RESOURCE_GATE_PASS':'NOT_OBTAINED','F1':'UNRUN_RESOURCE_GATE','F4':'UNRUN_RESOURCE_GATE','PASS_BOUNDED':[],
        'B1':'B1_BLOCKED_BY_CLOSE_RESERVE','MR_CROSS_INSTANCE_ADMISSION':'PROPOSED_NOT_EFFECTIVE',
        'STRICT_SEPARATION_INSTANCES':0,'IMPLEMENTATION_GATE':'CLOSED','missing_runtime_JSON':92,
        'old_scalar_journal_fullcap_lower_bytes':1000000*scalar_min,
        'old_scalar_fullcap_journal_fits212MiB':False,'frozen_model_reaches_fullcap_claimed':False,
        'model_imports':0,'fixture_calls':0,'F1_runs':0,'F4_runs':0,'source_edits':0,'new_adapter_or_supervisor_code':0,
        'WSL_calls':0,'platform_queries':0,'new_batch':None,'new_T0':None,'new_budget':None,
        'next_action':'stop current static review after delivery; await precise infrastructure/preparation permission or materially completed input/resource evidence'})
    print(json.dumps({'policy':'USER_APPROVED_SCOPE_ONLY','admission':'BLOCKED','F1_recipes':15,'F4_recipes':77,
        'runtime_JSON_missing':92,'output_bound':'UNRESOLVED','new_infrastructure_slots':8,'model_runs':0}))

if __name__=='__main__':main()
