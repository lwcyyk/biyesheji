"""Standard source-binding candidate only; original supervisor/Driver remain untouched."""
import ast,difflib,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
D=R/'R47_CURRENT_DRIVER_BINDING_CANDIDATE_V1';assert not D.exists()
SUP=Path(r'D:\毕业设计\auth-lifecycle\scripts\run_dsat_poison28_supervisor.py')
DRIVER=Path(r'D:\毕业设计\auth-lifecycle\tests\test_dsat_runner_poison_classification.py')
lock_path=Path(r'D:\毕业设计\research_g2_dsat_implementation\2026-11-17_r51\SOURCE_LOCK.json')
lock=json.loads(lock_path.read_bytes())
raw=SUP.read_bytes();driver=DRIVER.read_bytes()
def sha(b):return hashlib.sha256(b).hexdigest()
assert sha(raw)=='2bb2c5daeca2b668f756978aa93f1d1cccad909a40c79e3836677a266bbc2777'
assert sha(driver)==lock['Driver_after_snapshot']['sha256']=='d578403369d3e65e8b0dec0748975f14cac9815cb4a80c856097fba269fbb238'
sealed=Path(lock['Driver_after_snapshot']['path']).read_bytes();assert driver==sealed
assert lock['Supervisor_binding']['matches'] is False
text=raw.decode();tree=ast.parse(text)
node=next(n for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='DRIVER_SHA')
old_sha=ast.literal_eval(node.value);new_sha=sha(driver)
assert old_sha==lock['Supervisor_binding']['frozen_Driver_SHA'] and old_sha!=new_sha
before=ast.get_source_segment(text,node);after='DRIVER_SHA = '+json.dumps(new_sha)
assert text.count(before)==1;candidate=text.replace(before,after,1)
parsed=ast.parse(candidate)
left=list(tree.body);right=list(parsed.body)
assert len(left)==len(right)
changed=[i for i,(a,b) in enumerate(zip(left,right)) if ast.dump(a)!=ast.dump(b)]
assert changed==[left.index(node)]
assert candidate.replace(after,before,1).encode()==raw
# Hash gates, all approval checks, parser/main, limits and all function/class ASTs remain identical.
assert all(ast.dump(a)==ast.dump(b) for a,b in zip(left,right) if isinstance(a,(ast.FunctionDef,ast.ClassDef)))
driver_tree=ast.parse(driver)
ids=ast.literal_eval(next(n.value for n in driver_tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='TEST_IDS'))
assert len(ids)==len(set(ids))==28 and lock['original28tests']=='NOT_RUN' and lock['internal_variants']==54
checks=[{'case':'current sealed R51 Driver','old_binding_match':False,'new_binding_match':new_sha==sha(driver)},
        {'case':'prior sealed Driver digest','old_binding_match':True,'new_binding_match':new_sha==old_sha},
        {'case':'one-byte-corrupted current Driver','new_binding_match':new_sha==sha(driver+b'\n')}]
assert checks[0]['new_binding_match'] and checks[1]['new_binding_match'] is False and checks[2]['new_binding_match'] is False
D.mkdir()
def save(name,data):
    with (D/name).open('xb') as f:f.write(data)
    return {'path':str(D/name),'bytes':len(data),'sha256':sha(data)}
items=[save('run_dsat_poison28_supervisor.py',candidate.encode()),save('binding.patch',''.join(difflib.unified_diff(text.splitlines(True),candidate.splitlines(True),fromfile='frozen_R47/supervisor.py',tofile='candidate/supervisor.py')).encode())]
report={'schema':'r47-current-driver-binding-static/1','state':'PASS_ONE_CONSTANT_STATIC_CANDIDATE_NOT_DEPLOYED',
 'sources':{'supervisor':{'path':str(SUP),'bytes':len(raw),'sha256':sha(raw)},
            'driver':{'path':str(DRIVER),'bytes':len(driver),'sha256':new_sha},
            'R51_lock':{'path':str(lock_path),'sha256':sha(lock_path.read_bytes())}},
 'items':items,'old_driver_binding':old_sha,'candidate_driver_binding':new_sha,'changed_AST_assignments':['DRIVER_SHA'],
 'all_function_class_ASTs_identical':True,'original28_ids_preserved':list(ids),'internal_variants_existing_frozen_count':54,
 'original28_historical_run_status':lock['original28tests'],
 'checks':checks,'candidate_imports':0,'tests_run':0,'original_sources_modified':0,'protected_publications':0,
 'approval_and_proof_gates_unchanged':True,'evidence_caps_and_time_contract_unchanged':True,
 'required_followup':['actual candidate source/hash in the future policy','new bindings for resource/runtime/evidence certificates',
                      'current interpreter/source qualification','all original approval and resource gates','true runtime results'],
 'candidate_ready_for_run':False,'formal_native_starts':0,'original_28_54_runs':0}
save('static_actual.json',(json.dumps(report,indent=2)+'\n').encode())
assert SUP.read_bytes()==raw and DRIVER.read_bytes()==driver
print(json.dumps({'state':report['state'],'candidate':items[0],'changed_assignments':['DRIVER_SHA'],'test_runs':0}))
