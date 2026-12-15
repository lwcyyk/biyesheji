"""Correct only derived cold-reader raw paths to the frozen console wrapper."""
import ast
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
old = HERE / 'accept_actual_v2.py'
body = old.read_bytes()
assert len(body) == 16141 and sha256(body).hexdigest() == '99b555c9e9fccf5ee6a31a664b194d2af0615813aa6af25fb44d764d0892f999'
source = body.decode('utf-8')
assert source.count('publisher.stdout.raw') == 2 and source.count('publisher.stderr.raw') == 2
source = source.replace('publisher.stdout.raw', 'host.stdout.raw').replace('publisher.stderr.raw', 'host.stderr.raw')
source = source.replace("path=HERE/'acceptance.actual.v2.json'", "path=HERE/'acceptance.actual.v3.json'")
target = HERE / 'accept_actual_v3.py'
ast.parse(source)
compile(source, str(target), 'exec')
with target.open('xb') as out: out.write(source.encode('utf-8'))
raw = target.read_bytes()
report = {'schema':'g2-v580-readonly-verifier-preparation/2', 'state':'RAW_PATHS_CORRECTED_SYNTAX_PASS_REVIEW_PENDING',
          'supersedes':'accept_actual_v2.py', 'old_verifier_retained':True,
          'verifier':{'path':str(target),'bytes':len(raw),'sha256':sha256(raw).hexdigest()},
          'allowed_changes':['publisher.* raw paths -> frozen host.* names', 'new versioned acceptance record'],
          'candidate_source_changes':0,'candidate_process_starts':0,'actual_acceptance_executed':False}
with (HERE/'preparation.corrected.actual.json').open('x',encoding='utf-8') as out:json.dump(report,out,indent=2)
print(json.dumps(report))
