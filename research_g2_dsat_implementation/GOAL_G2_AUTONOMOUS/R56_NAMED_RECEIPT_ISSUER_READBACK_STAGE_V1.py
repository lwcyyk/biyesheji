"""Reuse the independently tested readback with exact new publication source pins."""
import ast,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
OLD=R/'R56_V20_CUSTODY109_GUARD_INDEPENDENT_READBACK_V1'
PUB=R/'R56_NAMED_RECEIPT_ISSUER_PUBLICATION_V1'
D=R/'R56_NAMED_RECEIPT_ISSUER_INDEPENDENT_READBACK_V1'
assert not D.exists()
locked=json.loads((R/'R56_V20_CUSTODY109_LIVE_LEDGER_V1.json').read_bytes())
for name in ('probe.py','launch.py','plan.json'):
    p=OLD/name;expected=next(i for i in locked['items'] if i['path']==str(p))
    raw=p.read_bytes();assert len(raw)==expected['bytes'] and hashlib.sha256(raw).hexdigest()==expected['sha256']
actual=json.loads((PUB/'publication.actual.json').read_bytes());assert actual['state']=='PREPARED_READONLY_RUNTIME_TREE'
oldplan=json.loads((OLD/'plan.json').read_bytes())
new_plan_sha=hashlib.sha256((PUB/'plan.json').read_bytes()).hexdigest()
new_actual_sha=hashlib.sha256((PUB/'publication.actual.json').read_bytes()).hexdigest()
probe=(OLD/'probe.py').read_text().replace('R56_V20_CUSTODY109_GUARD_PROTECTED_PUBLICATION_V1',PUB.name)
probe=probe.replace(oldplan['publication_plan_sha256'],new_plan_sha).replace(oldplan['publication_actual_sha256'],new_actual_sha)
ast.parse(probe)
launcher=(OLD/'launch.py').read_text();ast.parse(launcher)
D.mkdir()
record={'schema':'r56-named-receipt-issuer-readback-stage/1','state':'PREPARED_NOT_EXECUTED',
 'probe_sha256':hashlib.sha256(probe.encode()).hexdigest(),'publication_plan_sha256':new_plan_sha,
 'publication_actual_sha256':new_actual_sha,'expected_objects':2,'formal_native_starts':0}
for name,data in {'probe.py':probe.encode(),'launch.py':launcher.encode(),'plan.json':(json.dumps(record,indent=2)+'\n').encode()}.items():
    with (D/name).open('xb') as f:f.write(data)
print(json.dumps(record))
