"""Run the M6-06 dual-app API experiment with standard local adapters only."""
from base64 import b64encode, urlsafe_b64encode
from datetime import datetime, timezone
from hashlib import md5
from pathlib import Path
from uuid import uuid4
import json
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path('evidence/dual-app')
PRIVATE = Path('private/openbao-bootstrap.json')
PORT = 'http://127.0.0.1:18760'

def now():
    return datetime.now(timezone.utc).isoformat()

def save(path, payload):
    with path.open('x', encoding='utf-8') as f:
        json.dump(payload,f,indent=2,ensure_ascii=False)
        f.write('\n')

def call_compose(args, timeout=30):
    return subprocess.run(['docker','compose',*args],capture_output=True,timeout=timeout)

def bao(args, token=None):
    cli=['exec','-T','-e','BAO_ADDR=http://127.0.0.1:8200','-e','VAULT_ADDR=http://127.0.0.1:8200']
    if token:
        cli += ['-e','BAO_TOKEN='+token,'-e','VAULT_TOKEN='+token]
    return call_compose(cli+['bao','bao',*args])

def cli_ok(result, label):
    if result.returncode:
        raise SystemExit(label+' exited '+str(result.returncode))

def unseal(key):
    result=bao(['operator','unseal','-format=json',key])
    cli_ok(result,'OpenBao lab unseal')
    assert json.loads(result.stdout)['sealed'] is False

assert not ROOT.exists(), 'Existing dual-app evidence needs readback before continuing'
if not PRIVATE.exists():
    init=bao(['operator','init','-key-shares=1','-key-threshold=1','-format=json'])
    cli_ok(init,'OpenBao lab init')
    parameters=json.loads(init.stdout)
    save(PRIVATE,{'lab_only_root_token':parameters['root_token'],
                  'lab_only_unseal_key':parameters['unseal_keys_b64'][0]})
auth=json.loads(PRIVATE.read_bytes())
root_token=auth['lab_only_root_token']
service_state=bao(['status','-format=json'])
assert service_state.returncode in (0,2)
if json.loads(service_state.stdout)['sealed']:
    unseal(auth['lab_only_unseal_key'])
for _ in range(12):
    writable=bao(['audit','list','-format=json'],root_token)
    if writable.returncode==0:
        break
    time.sleep(1)
else:
    raise SystemExit('OpenBao leader did not become ready for lab audit')
if 'file/' not in json.loads(writable.stdout):
    raise SystemExit('Declarative OpenBao file audit did not activate')
for header in ('X-Lab-Lineage','X-Lab-Call'):
    cli_ok(bao(['write','sys/config/auditing/request-headers/'+header,'hmac=false'],root_token),'register audit field')
mounted=bao(['secrets','list','-format=json'],root_token)
cli_ok(mounted,'list OpenBao lab mounts')
if 'rotation/' not in json.loads(mounted.stdout):
    cli_ok(bao(['secrets','enable','-path=rotation','kv-v2'],root_token),'enable OpenBao KV')
ROOT.mkdir(exist_ok=False)
gate_key=Path('private/gateway-key.txt').read_bytes()
gitea=json.loads(Path('private/gitea-bootstrap.json').read_bytes())
gitea_auth='Basic '+b64encode((gitea['user']+':'+gitea['lab_only_password']).encode()).decode()
lineage='m606-rotation-'+uuid4().hex
a_path='/v1/rotation/data/'+lineage
a_meta='/v1/rotation/metadata/'+lineage
b_path='/api/v1/repos/'+gitea['user']+'/'+gitea['repo']+'/contents/reference.json'
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
calls=[]

def call(label, app, method, path, payload=None, expiry=None):
    call_id=str(uuid4())
    route=('/write/' if expiry is not None else '/read/')+app+path
    query={}
    if expiry is not None:
        token=urlsafe_b64encode(md5(str(expiry).encode()+b':'+route.encode()+b':'+gate_key).digest()).rstrip(b'=').decode()
        query={'md5':token,'expires':str(expiry)}
    url=PORT+route+('?' + urllib.parse.urlencode(query) if query else '')
    headers={'X-Lab-Lineage':lineage,'X-Lab-Call':call_id}
    if app=='bao':
        headers['X-Vault-Token']=root_token
    else:
        headers['Authorization']=gitea_auth
    body=json.dumps(payload,separators=(',',':')).encode() if payload is not None else None
    if body is not None:
        headers['Content-Type']='application/json'
    start=now()
    req=urllib.request.Request(url,data=body,headers=headers,method=method)
    try:
        response=opener.open(req,timeout=15)
    except urllib.error.HTTPError as e:
        response=e
    with response:
        status=response.code
        date=response.headers.get('Date')
        raw=response.read().decode('utf-8','replace')
    raw=raw.replace(root_token,'[lab token redacted]').replace(gitea['lab_only_password'],'[lab credential redacted]')
    end=now()
    try:
        parsed=json.loads(raw)
    except ValueError:
        parsed=None
    doc={'lineage':lineage,'call_id':call_id,'app':app,
         'request':{'method':method,'path':path,'gateway_route':route,
                    'deadline_unix_seconds':expiry,'body':payload},
         'started_utc':start,'ended_utc':end,'response_http_status':status,
         'server_date':date,'response_body':raw}
    save(ROOT/(label+'.json'),doc)
    calls.append(doc)
    return status,parsed

def require(pair, status):
    if pair[0]!=status:
        raise SystemExit('Unexpected HTTP status '+str(pair[0])+' expected '+str(status))
    return pair[1]

seed={'options':{'cas':0},'data':{'fixture':'lab-synthetic-old','lineage':lineage}}
old=require(call('01-seed-old-credential','bao','POST',a_path,seed,int(time.time())+30),200)
assert old['data']['version']==1
b_initial=require(call('02-read-existing-reference','gitea','GET',b_path),200)
cutoff=int(time.time())+18
save(ROOT/'03-cutoff.json',{'lineage':lineage,'admission_deadline_epoch':cutoff,
                           'source':'NGINX secure_link expiry parameter and gateway clock',
                           'scope':'admission of requests to the two controlled write routes; no claim for earlier in-flight application commits'})
put={'options':{'cas':1},'data':{'fixture':'lab-synthetic-rotated','lineage':lineage}}
a=require(call('04-a-signalled-rotation','bao','POST',a_path,put,cutoff),200)
assert a['data']['version']==2
doc={'secret_api_path':a_path,'kv_version':a['data']['version'],'bao_request_id':a['request_id'],'lineage':lineage}
b_update={'sha':b_initial['sha'],'content':b64encode((json.dumps(doc,sort_keys=True)+'\n').encode()).decode(),
          'message':'M6-06 rotate '+lineage,'branch':'main'}
b=require(call('05-b-reference-commit','gitea','PUT',b_path,b_update,cutoff),200)
b_commit=b['commit']['sha']
repeat_a=call('06-a-repeat-old-cas','bao','POST',a_path,put,cutoff)[0]
repeat_b=call('07-b-repeat-old-sha','gitea','PUT',b_path,b_update,cutoff)[0]
assert repeat_a==400 and repeat_b==422, (repeat_a,repeat_b)
while time.time()<=cutoff+1:
    time.sleep(0.5)
a_late={'options':{'cas':2},'data':{'fixture':'lab-synthetic-late-control','lineage':lineage}}
b_late={**b_update,'sha':b['content']['sha'],'message':'M6-06 late control '+lineage}
late_a=call('08-a-after-cutoff','bao','POST',a_path,a_late,cutoff)[0]
late_b=call('09-b-after-cutoff','gitea','PUT',b_path,b_late,cutoff)[0]
assert (late_a,late_b)==(410,410)
metadata=require(call('10-verify-vault-after-denials','bao','GET',a_meta),200)
assert metadata['data']['current_version']==2
ref=require(call('11-verify-git-after-denials','gitea','GET',b_path+'?ref=main'),200)
assert ref['sha']==b['content']['sha']

gitdir='/data/git/repositories/'+gitea['user']+'/'+gitea['repo']+'.git'
def head():
    ref=call_compose(['exec','-T','-u','git','gitea','git','--git-dir='+gitdir,'rev-parse','refs/heads/main'])
    cli_ok(ref,'Gitea native branch lookup')
    return ref.stdout.decode().strip()

assert head()==b_commit
restart=call_compose(['restart','--timeout','10','bao','gitea'])
cli_ok(restart,'lab app restart')
for _ in range(20):
    if bao(['status','-format=json']).returncode in (0,2):
        break
    time.sleep(1)
unseal(auth['lab_only_unseal_key'])
status,parsed=call('12-read-back-after-restart-a','bao','GET',a_meta)
assert status==200 and parsed['data']['current_version']==2
for i in range(15):
    status,parsed=call(f'13-read-back-after-restart-b-{i:02}','gitea','GET',b_path+'?ref=main')
    if status==200:
        break
    time.sleep(1)
assert status==200 and parsed['sha']==b['content']['sha'] and head()==b_commit

gateway=call_compose(['logs','--no-log-prefix','gateway'])
cli_ok(gateway,'gateway log read')
gateway_rows=[]
for line in gateway.stdout.splitlines():
    if lineage.encode() in line:
        parsed=json.loads(line)
        gateway_rows.append(parsed)
with (ROOT/'gateway-lineage.jsonl').open('xb') as out:
    for row in gateway.stdout.splitlines():
        if lineage.encode() in row:
            out.write(row+b'\n')
late_ids={json.loads((ROOT/name).read_bytes())['call_id'] for name in ('08-a-after-cutoff.json','09-b-after-cutoff.json')}
observed_gateway_denials={r['call'] for r in gateway_rows if r['status']==410 and r['upstream_status'] in ('-','')}
assert late_ids <= observed_gateway_denials
audit=call_compose(['exec','-T','bao','cat','/openbao/data/m606-audit.jsonl'])
cli_ok(audit,'OpenBao lab audit read')
with (ROOT/'openbao-lineage-audit.jsonl').open('xb') as out:
    for row in audit.stdout.splitlines():
        if lineage.encode() in row:
            out.write(row+b'\n')
assert a['request_id'].encode() in (ROOT/'openbao-lineage-audit.jsonl').read_bytes()
save(ROOT/'RESULT.json',{'scope':'actual synthetic dual-app lineage; NGINX admission deadline',
                         'lineage':lineage,'cutoff_unix_seconds':cutoff,'openbao_version':2,
                         'openbao_request_id':a['request_id'],'gitea_native_commit':b_commit,
                         'gitea_content_sha':b['content']['sha'],
                         'repeat_a_stale_cas':repeat_a,'repeat_b_stale_sha':repeat_b,
                         'late_a':late_a,'late_b':late_b,'late_requests_forwarded':False,
                         'both_state_facts_read_back_after_independent_service_restart':True,
                         'physical_disk_barriers_measured':False,'exact_internal_transaction_count':'UNKNOWN'})
print('Both native effects, two deadline admission denials, and both recovery reads recorded.')
