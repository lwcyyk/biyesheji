"""Preserve the manager's original observer-result object identity in cold acceptance."""
import ast
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
source_path = HERE / 'accept_actual_v3.py'
raw = source_path.read_bytes()
assert len(raw) == 16121 and sha256(raw).hexdigest() == '4e6ff4eb86dff666d30976c7ee67537437501e249b5ff43ee8258ae0de8efbdd'
helper = '''def verify_observer_record(record, actual, raw):
    require(record['path'] == str(DIRECTORY/'observer.result.json') and
            record['identity'] == actual['identity'] and
            record['bytes'] == actual['bytes'] == len(raw) and
            record['sha256'] == sha256(raw).hexdigest(), 'ACCEPT_OBSERVER_ORIGINAL_RECORD')

'''
old_helpers = (HERE / 'archive_checks.py').read_bytes()
with (HERE/'archive_checks_v2.py').open('xb') as out:out.write(helper.encode('utf-8')+old_helpers)
source = raw.decode('utf-8')
anchor = 'def verify_archive_graph('
assert source.count(anchor) == 1
source = source.replace(anchor,helper+anchor)
old_check = "        require(manager['observer_result']['sha256']==sha256(observer_raw).hexdigest(),'ACCEPT_OBSERVER_RESULT_SHA')"
assert source.count(old_check) == 1
source = source.replace(old_check,"        verify_observer_record(manager['observer_result'],observer_id,observer_raw)")
source = source.replace("path=HERE/'acceptance.actual.v3.json'","path=HERE/'acceptance.actual.v4.json'")
target = HERE/'accept_actual_v4.py'
ast.parse(source);compile(source,str(target),'exec')
with target.open('xb') as out:out.write(source.encode('utf-8'))
final=source.encode('utf-8')
result={'schema':'g2-v580-readonly-verifier-preparation/3','state':'ORIGINAL_RECORD_JOIN_CORRECTED_SYNTAX_PASS_REVIEW_PENDING',
        'verifier':{'path':str(target),'bytes':len(final),'sha256':sha256(final).hexdigest()},
        'supersedes':'accept_actual_v3.py','candidate_source_changes':0,'candidate_process_starts':0,
        'actual_acceptance_executed':False,
        'allowed_changes':['cold observer-result fixed path/FileID/length/SHA join','new versioned acceptance record']}
with (HERE/'preparation.join.corrected.actual.json').open('x',encoding='utf-8') as out:json.dump(result,out,indent=2)

# Reuse the prior in-memory controls and add independent byte-identical object substitution cases.
controls=(HERE/'check_archive_controls.py').read_text(encoding='utf-8')
assert controls.count("'archive_checks.py'")==2
controls=controls.replace("'archive_checks.py'","'archive_checks_v2.py'")
marker="report={'schema':'g2-v580-archive-verifier-memory-controls/1'"
assert controls.count(marker)==1
more='''join_module=types.ModuleType('_record_join_controls_memory_only')
join_module.__dict__.update(require=need,Path=Path,sha256=sha256,DIRECTORY=DIRECTORY)
exec(compile((HERE/'archive_checks_v2.py').read_bytes(),str(HERE/'archive_checks_v2.py'),'exec'),join_module.__dict__)
record_raw=b'{}'
record={'path':str(DIRECTORY/'observer.result.json'),'identity':'MODEL_ORIGINAL_OBSERVER_RESULT',
        'bytes':len(record_raw),'sha256':sha256(record_raw).hexdigest()}
original={'identity':'MODEL_ORIGINAL_OBSERVER_RESULT','bytes':len(record_raw)}
join_module.verify_observer_record(record,original,record_raw)
rows.append({'case':'original_observer_result_join','result':'ACCEPTED_MODEL_ONLY'})
for case,actual in (('byte_identical_observer_result_replacement',{'identity':'MODEL_REPLACEMENT_OBSERVER_RESULT','bytes':2}),
                    ('observer_result_length_mismatch',{'identity':'MODEL_ORIGINAL_OBSERVER_RESULT','bytes':3})):
    try:join_module.verify_observer_record(record,actual,record_raw)
    except ValueError as error:
        need(str(error)=='ACCEPT_OBSERVER_ORIGINAL_RECORD',case)
        rows.append({'case':case,'result':'REJECTED_AS_EXPECTED','issue':str(error)})
    else:raise AssertionError(case+'_FALSE_ACCEPT')
'''
controls=controls.replace(marker,more+"report={'schema':'g2-v580-archive-verifier-memory-controls/2'")
controls=controls.replace("'controls.simulation.actual.json'","'controls.simulation.actual.v2.json'")
ast.parse(controls)
with (HERE/'check_archive_controls_v2.py').open('xb') as out:out.write(controls.encode('utf-8'))
print(json.dumps(result))
