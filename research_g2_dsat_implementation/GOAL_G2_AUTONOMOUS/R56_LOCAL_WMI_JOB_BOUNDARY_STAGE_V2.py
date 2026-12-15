"""New WMI capability sample with the startup provider's default creation flags."""
import hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
OLD=R/'R56_LOCAL_WMI_JOB_BOUNDARY_CONTROL_V1';NEW=R/'R56_LOCAL_WMI_JOB_BOUNDARY_CONTROL_V2'
assert not NEW.exists()
a=json.loads((OLD/'actual.json').read_bytes());c=json.loads((OLD/'create.actual.json').read_bytes())
assert a['return_value']==21 and c['ProcessId'] is None and not (OLD/'child.ready.json').exists()
s=(OLD/'launch.ps1').read_text(encoding='utf-8-sig')
assert s.count(';CreateFlags=[uint32]134217728')==1
s=s.replace(';CreateFlags=[uint32]134217728','',1)
NEW.mkdir()
for name,raw in {'probe.py':(OLD/'probe.py').read_bytes(),'launch.ps1':s.encode('utf-8-sig')}.items():
    with (NEW/name).open('xb') as f:f.write(raw)
plan={'state':'STAGED_NEW_ONE_CALL_SAMPLE','difference':'omit explicit CreateFlags; retain ShowWindow=0',
      'prior_result':'UNKNOWN; WMI returned invalid parameter 21 and no PID',
      'probe_sha256':hashlib.sha256((NEW/'probe.py').read_bytes()).hexdigest(),
      'launch_sha256':hashlib.sha256((NEW/'launch.ps1').read_bytes()).hexdigest(),
      'formal_native_starts':0,'formal_quota_remaining':1,'max_create_calls':1,'retries_of_V1':0}
with (NEW/'stage_actual.json').open('x') as f:json.dump(plan,f,indent=2);f.write('\n')
print(json.dumps(plan))
