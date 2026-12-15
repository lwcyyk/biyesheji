"""Record a mixed-cutoff lineage and two bounded single-service failures in the M6-06 lab."""
from pathlib import Path
from datetime import datetime,timezone
from hashlib import md5
from base64 import b64encode,urlsafe_b64encode
from uuid import uuid4
import json,subprocess,time,urllib.request,urllib.parse,urllib.error

out=Path('evidence/dual-app/additional-cases')
out.mkdir(exist_ok=False)
secret=Path('private/gateway-key.txt').read_bytes()
bao=json.loads(Path('private/openbao-bootstrap.json').read_bytes())
gitea=json.loads(Path('private/gitea-bootstrap.json').read_bytes())
gitea_header='Basic '+b64encode((gitea['user']+':'+gitea['lab_only_password']).encode()).decode()
base='http://127.0.0.1:18760'
opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
lineage='m606-mixed-'+uuid4().hex
path_a='/v1/rotation/data/'+lineage
meta_a='/v1/rotation/metadata/'+lineage
path_b='/api/v1/repos/'+gitea['user']+'/'+gitea['repo']+'/contents/reference.json'

def save(label,row):
    with (out/(label+'.json')).open('x',encoding='utf-8') as f:
        json.dump(row,f,indent=2)
        f.write('\n')

def send(label,app,method,path,body=None,cutoff=None):
    route=('/write/' if cutoff else '/read/')+app+path
    url=base+route
    if cutoff:
        mac=urlsafe_b64encode(md5(str(cutoff).encode()+b':'+route.encode()+b':'+secret).digest()).rstrip(b'=').decode()
        url+='?'+urllib.parse.urlencode({'md5':mac,'expires':cutoff})
    call=str(uuid4())
    headers={'X-Lab-Lineage':lineage,'X-Lab-Call':call}
    if app=='bao':headers['X-Vault-Token']=bao['lab_only_root_token']
    else:headers['Authorization']=gitea_header
    data=json.dumps(body).encode() if body is not None else None
    if data:headers['Content-Type']='application/json'
    before=datetime.now(timezone.utc).isoformat()
    try:
        res=opener.open(urllib.request.Request(url,data=data,headers=headers,method=method),timeout=12)
    except urllib.error.HTTPError as exc:
        res=exc
    with res:
        status=res.code
        raw=res.read().decode('utf-8','replace')
    row={'lineage':lineage,'call_id':call,'start_utc':before,
         'end_utc':datetime.now(timezone.utc).isoformat(),'app':app,
         'request':{'method':method,'path':path,'deadline_epoch':cutoff,'body':body},
         'response_status':status,'response_body':raw}
    save(label,row)
    try:
        payload=json.loads(raw)
    except ValueError:
        payload=None
    return status,payload,call

def docker(label,args):
    r=subprocess.run(['docker','compose',*args],capture_output=True,timeout=30)
    stderr=r.stderr.decode('utf-8','replace').replace(bao['lab_only_unseal_key'],'[redacted]')
    save(label,{'exit':r.returncode,'stderr':stderr,'utc':datetime.now(timezone.utc).isoformat()})
    assert r.returncode==0,label

status,initial,_=send('01-original-b-ref','gitea','GET',path_b)
assert status==200
deadline=int(time.time())+9
status,written,_=send('02-first-a-app-commit','bao','POST',path_a,
                     {'options':{'cas':0},'data':{'fixture':'lab-synthetic-mixed','lineage':lineage}},deadline)
assert status==200 and written['data']['version']==1
while time.time()<=deadline+1:
    time.sleep(.5)
ptr={'secret_api_path':path_a,'version':1,'a_request_id':written['request_id'],'lineage':lineage}
put={'sha':initial['sha'],'content':b64encode(json.dumps(ptr).encode()).decode(),
     'message':'M6-06 mixed '+lineage,'branch':'main'}
status,_,late_id=send('03-first-b-attempt-after-deadline','gitea','PUT',path_b,put,deadline)
assert status==410
status,still,_=send('04-b-unchanged','gitea','GET',path_b)
assert status==200 and still['sha']==initial['sha']
status,r,_=send('05-a-still-present','bao','GET',meta_a)
assert status==200 and r['data']['current_version']==1
gate=subprocess.run(['docker','compose','logs','--no-log-prefix','gateway'],check=True,capture_output=True,timeout=20)
matching=[]
for row in gate.stdout.splitlines():
    if late_id.encode() not in row or b'{' not in row:
        continue
    try:
        v=json.loads(row[row.find(b'{'):])
    except ValueError:
        continue
    if v.get('call')==late_id:
        matching.append(v)
assert len(matching)==1 and matching[0]['status']==410 and matching[0]['upstream_status'] in ('-','')
save('06-gateway-late-record',matching[0])

docker('07-stop-only-a',['stop','--timeout','10','bao'])
a_off=send('08-offline-a-query','bao','GET','/v1/sys/seal-status')[0]
b_up=send('09-b-while-a-is-offline','gitea','GET','/api/v1/version')[0]
docker('10-start-only-a',['start','bao'])
local=['docker','compose','exec','-T','-e','BAO_ADDR=https://127.0.0.1:8200',
        '-e','BAO_CACERT=/m606-tls/root.pem','bao','bao']
for _ in range(15):
    status=subprocess.run(local+['status'],capture_output=True,timeout=9)
    if status.returncode==2:
        break
    time.sleep(1)
else:
    raise SystemExit('OpenBao did not enter its expected sealed state')
unseal=subprocess.run(local+['operator','unseal','-format=json',bao['lab_only_unseal_key']],capture_output=True,timeout=12)
assert unseal.returncode==0 and json.loads(unseal.stdout)['sealed'] is False
a_recovered=send('11-a-recovered','bao','GET',meta_a)
assert a_recovered[0]==200 and a_recovered[1]['data']['current_version']==1

docker('12-stop-only-b',['stop','--timeout','10','gitea'])
b_off=send('13-offline-b-query','gitea','GET','/api/v1/version')[0]
a_up=send('14-a-while-b-is-offline','bao','GET',meta_a)[0]
docker('15-start-only-b',['start','gitea'])
for i in range(16):
    restored=send(f'16-b-recovered-{i:02}','gitea','GET',path_b)
    if restored[0]==200:
        break
    time.sleep(1)
assert restored[0]==200 and restored[1]['sha']==initial['sha']
assert a_off in (502,504) and b_off in (502,504) and a_up==200 and b_up==200
save('RESULT',{'lineage':lineage,'mixed_cutoff':'A committed, first B attempt denied at gateway',
                     'a_openbao_request_id':written['request_id'],'b_late_call_id':late_id,
                     'b_upstream_status':matching[0]['upstream_status'],'b_ref_unchanged':True,
                     'a_effect_remained':True,'fault_http':{'a_offline':a_off,'b_while_a_offline':b_up,'b_offline':b_off,'a_while_b_offline':a_up},
                     'both_services_restored':True})
print('Mixed A-commit/B-late and both single-service outage observations recorded.')
