"""New standard-order capability sample: elevate caller, then local WMI Create."""
import ast,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
OLD=R/'R56_LOCAL_WMI_JOB_BOUNDARY_CONTROL_V2'
D=R/'R56_ELEVATED_LOCAL_WMI_JOB_BOUNDARY_CONTROL_V1'
assert not D.exists()
original=(R/'R56_V20_CUSTODY109_KEEPER_V1_DISPOSITION_V1'/'launch.py').read_text()
prefix=original[:original.index("with (HERE/'launcher.slot').open")]
ps=(OLD/'launch.ps1').read_bytes();ps_sha=hashlib.sha256(ps).hexdigest()
supervisor=prefix+r'''
assert token_facts(kernel.GetCurrentProcess())['elevated']==1
in_job=w.BOOL();assert kernel.IsProcessInJob(kernel.GetCurrentProcess(),None,ctypes.byref(in_job))
result={'schema':'r56-elevated-caller-local-wmi-control/1','state':'UNKNOWN',
        'carrier_in_job':bool(in_job.value),'carrier_token':token_facts(kernel.GetCurrentProcess()),
        'formal_native_starts':0,'credential_reads':0,'protected_writes':0,'service_changes':0}
with (HERE/'admin.slot').open('xb') as f:f.write(b'ONE_ELEVATED_CALLER_ONE_WMI_CREATE\n');f.flush();os.fsync(f.fileno())
worker=HERE/'wmi.ps1';assert hashlib.sha256(worker.read_bytes()).hexdigest()=='PS_SHA'
ps=Path(r'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe')
process=subprocess.Popen([str(ps),'-NoProfile','-NonInteractive','-File',str(worker)],
    stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
result['worker_pid']=process.pid;result['worker_initial']=snapshot(process._handle)
out,err=process.communicate(timeout=35)
result['worker_terminal']=snapshot(process._handle)
result['worker_exit']=process.returncode
result['worker_both_streams_eof_via_communicate']=True
for name,raw in [('worker.stdout.raw',out),('worker.stderr.raw',err)]:
    with (HERE/name).open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    result[name]={'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
assert result['worker_initial']['created']==result['worker_terminal']['created']
assert result['worker_terminal']['exited']!='0' and process.returncode==0
process._handle.Close();result['worker_original_handle_released']=True
a=json.loads((HERE/'actual.json').read_bytes());result['WMI_actual']=a
if (a['state']=='PASS_SCOPED_LOCAL_CREATION_SAMPLE' and a['child']['in_job'] is False
    and a['child']['token']=={'type':1,'elevated':1,'appcontainer':0} and a['exit']==0
    and a['handle_closed_after_terminal']):
    result['state']='PASS_SCOPED_ELEVATED_WMI_CHILD_OUTSIDE_JOB'
with (HERE/'supervisor.actual.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
'''.replace('PS_SHA',ps_sha)
launcher=original
launcher=launcher.replace("(HERE/'actual.json').read_bytes()","(HERE/'supervisor.actual.json').read_bytes()")
launcher=launcher.replace("assert first['created']==last['created'] and last['exited']!='0' and code.value==0",
 "assert first['created']==last['created'] and last['exited']!='0' and code.value==0\nassert actual['state']=='PASS_SCOPED_ELEVATED_WMI_CHILD_OUTSIDE_JOB'")
for text in (supervisor,launcher):ast.parse(text)
D.mkdir()
items=[]
for name,raw in {'supervisor.py':supervisor.encode(),'launch.py':launcher.encode(),'wmi.ps1':ps,
                 'probe.py':(OLD/'probe.py').read_bytes(),'build_actual.json':(R/'R56_V20_CUSTODY109_LIVE_DIAGNOSTIC_V1'/'build_actual.json').read_bytes()}.items():
    with (D/name).open('xb') as f:f.write(raw)
    items.append({'path':str(D/name),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
plan={'state':'PASS_SCOPED_SOURCE_STATIC','supervisor_sha256':items[0]['sha256'],'items':items,
      'WMI_create_max':1,'runas_max':1,'source':'same protected Python314; same V2 diagnostic probe',
      'formal_native_starts':0,'remaining_formal_quota':1,'original_WMI_creation_handle':'NOT_EXPOSED',
      'formal_qualification':'UNKNOWN','whole_R1_R8':'UNKNOWN'}
with (D/'stage_actual.json').open('x') as f:json.dump(plan,f,indent=2);f.write('\n')
print(json.dumps({'state':plan['state'],'items':items}))
