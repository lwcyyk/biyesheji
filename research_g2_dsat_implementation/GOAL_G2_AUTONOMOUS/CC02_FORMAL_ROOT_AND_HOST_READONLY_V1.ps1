#requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$OutputEncoding=[Text.UTF8Encoding]::new($false)
@'
import hashlib, importlib.util, json, os, pathlib, sys
root=pathlib.Path(r'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS')
receipt=root/'CC02_FORMAL_ROOT_AND_HOST_READONLY_ACTUAL_V1.json'
if receipt.exists():raise RuntimeError('READONLY_RECEIPT_EXISTS')
prepared=json.loads((root/'CC02_FORMAL_PREPARE_ADMIN_ACTUAL_V7.json').read_bytes())
binding=json.loads(prepared['stdout'])
host=pathlib.Path(binding['host']);raw=host.read_bytes()
if hashlib.sha256(raw).hexdigest()!='a336c1aad7108b7bb8052df0e097295bb833fd59aa888df29427d66b90d8c6e7':raise RuntimeError('HOST_SOURCE_DIGEST')
spec=importlib.util.spec_from_loader('_cc02_formal_readonly',loader=None,origin=str(host))
m=importlib.util.module_from_spec(spec);m.__file__=str(host);sys.modules[spec.name]=m
exec(compile(raw,str(host),'exec'),m.__dict__)
api=m.Win32(m.new_budget());actual=m.verified_admin(api,job_free=False)
output={'schema':'cc02-formal-root-and-existing-host-readonly-v1','auditor':actual,
 'formal_starts':0,'formal_input_body_reads':0,'credential_reads':0,'protected_mutations':0}
_,foundation=api.file_bytes(m.ARCHIVE/'foundation.json',4096)
output['foundation']=json.loads(foundation)
with api.linked_ordinary_token() as ordinary:
 output['protections']=[m.ordinary_access_evidence(api,m.ARCHIVE/name if name else m.ARCHIVE,ordinary,directory=True) for name in ('','authority','published','staging','code','audit')]
rows=[]
for parent,dirs,files in os.walk(m.ARCHIVE):
 for name,isdir in [(n,True) for n in dirs]+[(n,False) for n in files]:
  path=pathlib.Path(parent)/name
  with api.open(path,0x20080,directory=isdir,share=3) as handle:
   facts=api.identity(handle,path,directory=isdir)
  rows.append({'relative_path':str(path.relative_to(m.ARCHIVE)),**facts})
output['storage_census']={'directories_including_root':1+sum(r['directory'] for r in rows),
 'files':sum(not r['directory'] for r in rows),'retained_bytes':sum(r['bytes'] for r in rows if not r['directory']),'entries':rows}
try:
 api.budget.charge('open_existing_admin_console_query')
 with m.OwnedHandle(api,api.OpenProcess(0x1000,False,7764),'existing_console_query') as handle:
  facts=api.fingerprint(handle,expected_pid=7764);token=api.token(handle)
 output['existing_console']={'fingerprint':facts,'created_decimal':str(facts['created']),'token':token,
  'state':'PASS' if facts['created']==134401724923287145 and not facts['exited'] and not facts['in_job'] and token['user_sid']==m.OWNER_SID and token['elevated']==1 and pathlib.Path(facts['image'])==pathlib.Path(r'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe') else 'UNKNOWN'}
except BaseException as error:
 output['existing_console']={'state':'UNKNOWN','issue':str(error)}
output['counter']=api.budget.snapshot()
if api.budget.live_handles:raise RuntimeError('READONLY_HANDLE_RELEASE')
with receipt.open('xb') as file:
 file.write((json.dumps(output,ensure_ascii=False,separators=(',',':'))+'\n').encode());file.flush();os.fsync(file.fileno())
'@ | & 'C:\Program Files\Python314\python.exe' -I -S -B -u -X utf8 -
if($LASTEXITCODE -ne 0){throw 'READONLY_EXPORT_FAILED'}
