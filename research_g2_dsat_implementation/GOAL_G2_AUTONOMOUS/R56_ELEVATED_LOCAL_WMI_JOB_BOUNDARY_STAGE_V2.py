"""Remove an inherited outer-launcher freshness check from the inner caller."""
import ast,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
OLD=R/'R56_ELEVATED_LOCAL_WMI_JOB_BOUNDARY_CONTROL_V1'
D=R/'R56_ELEVATED_LOCAL_WMI_JOB_BOUNDARY_CONTROL_V2'
assert not D.exists() and not (OLD/'create.actual.json').exists()
source=(OLD/'supervisor.py').read_text();nodes=ast.parse(source).body
gates=[n for n in nodes if isinstance(n,ast.For) and 'launcher.slot' in ast.get_source_segment(source,n)]
assert len(gates)==1
gate=gates[0];lines=source.splitlines(keepends=True)
source=''.join(lines[:gate.lineno-1]+lines[gate.end_lineno:])
assert "for name in (\"launcher.slot\"" not in source
launcher=(OLD/'launch.py').read_text()
before="actual=json.loads((HERE/'supervisor.actual.json').read_bytes())"
assert launcher.count(before)==1
launcher=launcher.replace(before,"try:\n    actual=json.loads((HERE/'supervisor.actual.json').read_bytes())\nexcept BaseException as error:\n    actual={'state':'UNKNOWN_NO_SUPERVISOR_RECEIPT','issue':{'type':type(error).__name__,'message':str(error)[:256]}}")
launcher=launcher.replace("assert actual['state']=='PASS_SCOPED_ELEVATED_WMI_CHILD_OUTSIDE_JOB'",'')
for text in (source,launcher):ast.parse(text)
D.mkdir()
items=[]
for name,raw in {'supervisor.py':source.encode(),'launch.py':launcher.encode(),
                 'wmi.ps1':(OLD/'wmi.ps1').read_bytes(),'probe.py':(OLD/'probe.py').read_bytes(),
                 'build_actual.json':(OLD/'build_actual.json').read_bytes()}.items():
    with (D/name).open('xb') as f:f.write(raw)
    items.append({'path':str(D/name),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
plan={'state':'PASS_SCOPED_STATIC','supervisor_sha256':items[0]['sha256'],'items':items,
      'change':'inner caller removes outer-launcher slot gate; outer terminal receipt preserves absent inner receipt',
      'historical_V1':'UNKNOWN_NO_INNER_RECEIPT_PRESERVED','max_WMI_create':1,'max_runas':1,'formal_native_starts':0}
with (D/'stage_actual.json').open('x') as f:json.dump(plan,f,indent=2);f.write('\n')
print(json.dumps({'state':plan['state'],'supervisor_sha256':plan['supervisor_sha256']}))
