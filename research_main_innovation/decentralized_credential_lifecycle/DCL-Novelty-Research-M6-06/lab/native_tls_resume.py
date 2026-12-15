"""Resume the cold-start lab after the native API parser did not expose the peer HTTP status."""
from pathlib import Path
from hashlib import sha256
from base64 import b64encode
from datetime import datetime, timezone
import json
import subprocess
import time
from cryptography import x509
from cryptography.hazmat.primitives import serialization

pub=Path('evidence/trust')
e=pub/'native-transport'
auth=json.loads(Path('private/openbao-bootstrap.json').read_bytes())
key=auth['lab_only_unseal_key']
token=auth['lab_only_root_token']

def call(name,args):
    p=subprocess.run(args,capture_output=True,timeout=40)
    stdout=p.stdout.decode('utf-8','replace').replace(key,'[lab secret redacted]').replace(token,'[lab secret redacted]')
    stderr=p.stderr.decode('utf-8','replace').replace(key,'[lab secret redacted]').replace(token,'[lab secret redacted]')
    with (e/(name+'.json')).open('x',encoding='utf-8') as f:
        json.dump({'utc':datetime.now(timezone.utc).isoformat(),'exit':p.returncode,'stdout':stdout,'stderr':stderr},f,indent=2)
        f.write('\n')
    return p

def good(p,label):
    if p.returncode:
        raise SystemExit(label+' exit '+str(p.returncode))

a_to_b=['docker','compose','exec','-T','-e','SSL_CERT_FILE=/m606-tls/root.pem',
         'bao','wget','-T','8','-qO-','https://gitea:3000/api/v1/version']
e1=call('epoch1-bao-wget-verified-peer',a_to_b)
good(e1,'epoch1 Bao peer read')
assert json.loads(e1.stdout)['version']=='1.25.5'
bad=a_to_b.copy()
bad[bad.index('SSL_CERT_FILE=/m606-tls/root.pem')]='SSL_CERT_FILE=/m606-tls/server.crt'
r=call('epoch1-bao-wget-wrong-root',bad)
assert r.returncode==1 and b'certificate verify failed' in r.stderr

compose=Path('compose.yaml')
s=compose.read_text(encoding='utf-8')
assert s.count('epoch1')==4
compose.write_text(s.replace('epoch1','epoch2'),encoding='utf-8',newline='\n')
good(call('epoch2-resumed-deploy',['docker','compose','up','-d','--pull','never','--force-recreate','bao','gitea']),'epoch2 app deployment')
bao_local=['docker','compose','exec','-T','-e','BAO_ADDR=https://127.0.0.1:8200','-e','BAO_CACERT=/m606-tls/root.pem','bao','bao']
for _ in range(20):
    p=subprocess.run(bao_local+['status','-format=json'],capture_output=True,timeout=7)
    if p.returncode==2:
        good(call('epoch2-resumed-unseal',bao_local+['operator','unseal','-format=json',key]),'epoch2 unseal')
        break
    if p.returncode==0:
        break
    time.sleep(1)
else:
    raise SystemExit('epoch2 OpenBao status unavailable')
for i in range(12):
    p=call(f'epoch2-bao-wget-verified-peer-{i:02}',a_to_b)
    if p.returncode==0:
        assert json.loads(p.stdout)['version']=='1.25.5'
        break
    time.sleep(1)
else:
    raise SystemExit('epoch2 Gitea peer cannot be read')
r=call('epoch2-bao-wget-wrong-root',bad)
assert r.returncode==1 and b'certificate verify failed' in r.stderr

def pin(epoch):
    cert=x509.load_pem_x509_certificate((pub/f'bao-epoch{epoch}.crt').read_bytes())
    spki=cert.public_key().public_bytes(serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo)
    return 'sha256//'+b64encode(sha256(spki).digest()).decode()

b_to_a=['docker','compose','exec','-T','-u','git','gitea','curl','-fsS','--max-time','8',
          '--cacert','/m606-tls/root.pem','--pinnedpubkey',pin(2),'https://bao:8200/v1/sys/seal-status']
positive=call('epoch2-gitea-container-verified-new-peer',b_to_a)
good(positive,'epoch2 Gitea peer TLS')
assert json.loads(positive.stdout)['sealed'] is False
b_to_a[b_to_a.index('--pinnedpubkey')+1]=pin(1)
mismatch=call('epoch2-gitea-old-pin-failed',b_to_a)
assert mismatch.returncode==90

good(call('epoch2-resumed-start-verified-gateway',['docker','compose','up','-d','--pull','never','--force-recreate','gateway']),'epoch2 gateway')
v=call('epoch2-resumed-gateway-gitea-native-read',['curl.exe','--noproxy','*','-fsS','--max-time','8',
    'http://127.0.0.1:18760/read/gitea/api/v1/version'])
good(v,'gateway HTTPS upstream')
assert json.loads(v.stdout)['version']=='1.25.5'
expected=json.loads(Path('evidence/dual-app/RESULT.json').read_bytes())
git=json.loads(Path('private/gitea-bootstrap.json').read_bytes())
head=call('git-data-retained-after-tls-rotation',['docker','compose','exec','-T','-u','git','gitea','git',
   '--git-dir=/data/git/repositories/'+git['user']+'/'+git['repo']+'.git','rev-parse','refs/heads/main'])
good(head,'Gitea original ref readback')
assert head.stdout.decode().strip()==expected['gitea_native_commit']
readback=call('vault-data-retained-after-tls-rotation',
    bao_local[:7]+['-e','BAO_TOKEN='+token]+bao_local[7:]+[
     'kv','metadata','get','-format=json','-mount=rotation',expected['lineage']])
good(readback,'OpenBao vault revision retained')
assert json.loads(readback.stdout)['data']['current_version']==2

(e/'RESULT.json').write_text(json.dumps({
    'scope':'LAB_ONLY_TRUST_ANCHOR',
    'actual_native_listener_epochs':[1,2],
    'both_directions_verified_with_container_local_clients':True,
    'Gitea_curl_verified_OpenBao_new_leaf_pin':True,
    'OpenBao_container_wget_verified_Gitea_version_endpoint':True,
    'old_leaf_pin_rejected_against_rotated_live_OpenBao':True,
    'wrong_CA_file_rejected_by_OpenBao_container_wget':True,
    'data_retained_across_tls_recreate':True,
    'native_business_service_CMS_verification':False,
    'offline_root_mounted':False
},indent=2)+'\n',encoding='utf-8')
print('Actual e1/e2 TLS and native persisted effects reverified.')
