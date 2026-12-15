"""Derive only a cold read-only verifier; frozen candidate sources stay untouched."""
import ast
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
OLD = BASE / 'G2_V577_PRIVATE_OBSERVER_ENTRY_HOST_V1/accept_actual.py'
raw = OLD.read_bytes()
assert len(raw) == 7908 and sha256(raw).hexdigest() == 'd10088bdec5e8b589223bd137ca48adcae4525365eccbc8e4c10ad7352aedb52'
text = raw.decode('utf-8')
helper = (HERE / 'archive_checks.py').read_text(encoding='utf-8')
replacements = [
    ('HERE=Path(__file__).resolve().parent;BASE=HERE.parent',
     "HERE=Path(__file__).resolve().parent.parent/'G2_V577_PRIVATE_OBSERVER_ENTRY_HOST_V1';BASE=HERE.parent"),
    ('def main():', helper + '\n\ndef main():'),
    ('        rechecks=[(witness_handle,witness_id)]',
     '        archive_graph=verify_archive_graph(held,package,witness,manager,observer,native,manager_raw,observer_raw,stdout_raw,stderr_raw)\n        rechecks=[(witness_handle,witness_id)]'),
    ("'state':'PASS_SCOPED_PRIVATE_HOST_AND_ENTRY_REFUSAL','formal_native_starts':0", 
     "'state':'PASS_SCOPED_PRIVATE_HOST_ENTRY_REFUSAL_AND_ARCHIVE_GRAPH','formal_native_starts':0"),
    ("            'control_frames':observer['control_frame_proof'],'source_guard':manager['source_guard_before_observer_create'],",
     "            'archive_graph':archive_graph,\n            'control_frames':observer['control_frame_proof'],'source_guard':manager['source_guard_before_observer_create'],"),
    ("    path=HERE/'acceptance.actual.json'", "    path=HERE/'acceptance.actual.v2.json'"),
]
for old, new in replacements:
    assert text.count(old) == 1, old
    text = text.replace(old, new)
ast.parse(text)
compile(text, str(HERE/'accept_actual_v2.py'), 'exec')
target = HERE / 'accept_actual_v2.py'
with target.open('xb') as out: out.write(text.encode('utf-8'))
result = {'schema':'g2-v580-readonly-verifier-preparation/1', 'state':'SOURCE_DERIVED_SYNTAX_PASS_REVIEW_PENDING',
          'original':{'path':str(OLD),'bytes':len(raw),'sha256':sha256(raw).hexdigest()},
          'verifier':{'path':str(target),'bytes':target.stat().st_size,'sha256':sha256(target.read_bytes()).hexdigest()},
          'candidate_source_changes':0,'candidate_process_starts':0,'actual_acceptance_executed':False,
          'scope':'same frozen V577 candidate; cold-read archive checks only; no novel research mechanism or performance claim'}
with (HERE/'preparation.actual.json').open('x',encoding='utf-8') as out:json.dump(result,out,ensure_ascii=True,indent=2)
print(json.dumps(result))
