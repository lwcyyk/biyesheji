"""Exercise native TLS in the two existing lab containers with only their assigned certificates."""
from datetime import datetime,timezone
from hashlib import sha256
from base64 import b64encode
from pathlib import Path
import json
import subprocess
import time

from cryptography import x509
from cryptography.hazmat.primitives import serialization

pub=Path('evidence/trust')
out=pub/'native-transport'
out.mkdir(exist_ok=False)
secrets=json.loads(Path('private/openbao-bootstrap.json').read_bytes())
git=json.loads(Path('private/gitea-bootstrap.json').read_bytes())
key=secrets['lab_only_unseal_key']

def capture(name, args, log_stdout=True):
    r=subprocess.run(args,capture_output=True,timeout=40)
    text=(r.stdout if log_stdout else b'').decode('utf-8','replace')
    err=r.stderr.decode('utf-8','replace')
    for value in (key,secrets['lab_only_root_token'],git['lab_only_password']):
        text=text.replace(value,'[lab secret redacted]')
        err=err.replace(value,'[lab secret redacted]')
    (out/(name+'.json')).write_text(json.dumps({'utc':datetime.now(timezone.utc).isoformat(),
         'exit':r.returncode,'stdout':text,'stderr':err},indent=2)+'\n',encoding='utf-8')
    return r

def need(r,label,expected=0):
    if r.returncode!=expected:
        raise SystemExit(label+' exit '+str(r.returncode))

compose=Path('compose.yaml')
raw=compose.read_text(encoding='utf-8')
template=raw.replace('      - ./conf/openbao.hcl:/openbao/config/m606.hcl:ro',
'''      - ./conf/openbao.hcl:/openbao/config/m606.hcl:ro
      - ./evidence/trust/root.pem:/m606-tls/root.pem:ro
      - ./evidence/trust/bao-epochEPOCH.crt:/m606-tls/server.crt:ro
      - ./private/pki/bao-epochEPOCH.key:/m606-tls/server.key:ro''')
template=template.replace('      GITEA__server__ROOT_URL: http://localhost:18760/',
'''      GITEA__server__ROOT_URL: http://localhost:18760/
      GITEA__server__PROTOCOL: https
      GITEA__server__CERT_FILE: /m606-tls/server.crt
      GITEA__server__KEY_FILE: /m606-tls/server.key''')
template=template.replace('      - gitea_data:/data',
'''      - gitea_data:/data
      - ./evidence/trust/root.pem:/m606-tls/root.pem:ro
      - ./evidence/trust/gitea-epochEPOCH.crt:/m606-tls/server.crt:ro
      - ./private/pki/gitea-epochEPOCH.key:/m606-tls/server.key:ro''')
template=template.replace('      - ./private/gateway.conf:/etc/nginx/conf.d/default.conf:ro',
'''      - ./private/gateway.conf:/etc/nginx/conf.d/default.conf:ro
      - ./evidence/trust/root.pem:/etc/nginx/m606-root.pem:ro''')
assert template.count('epochEPOCH')==4
p=Path('conf/openbao.hcl')
hcl=p.read_text(encoding='utf-8').replace('api_addr = "http://bao:8200"','api_addr = "https://bao:8200"')
hcl=hcl.replace('  tls_disable = true','  tls_cert_file = "/m606-tls/server.crt"\n  tls_key_file = "/m606-tls/server.key"')
p.write_text(hcl,encoding='utf-8',newline='\n')
p=Path('private/gateway.conf')
edge=p.read_text(encoding='utf-8')
for app,port in (('bao',8200),('gitea',3000)):
    previous=f'        proxy_pass http://{app}:{port}/;'
    assert edge.count(previous)==2
    edge=edge.replace(previous,f'''        proxy_ssl_server_name on;
        proxy_ssl_name {app};
        proxy_ssl_verify on;
        proxy_ssl_trusted_certificate /etc/nginx/m606-root.pem;
        proxy_pass https://{app}:{port}/;''')
p.write_text(edge,encoding='utf-8',newline='\n')
public_gateway=Path('conf/gateway.template.conf')
secret=Path('private/gateway-key.txt').read_text(encoding='ascii')
assert secret in edge
public_gateway.write_text(edge.replace(secret,'GATEWAY_SECRET'),encoding='utf-8',newline='\n')

def pin(app,epoch):
    c=x509.load_pem_x509_certificate((pub/f'{app}-epoch{epoch}.crt').read_bytes())
    public_key=c.public_key().public_bytes(serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo)
    return 'sha256//'+b64encode(sha256(public_key).digest()).decode()

bao_local=['docker','compose','exec','-T','-e','BAO_ADDR=https://127.0.0.1:8200',
           '-e','BAO_CACERT=/m606-tls/root.pem','bao','bao']
for epoch in (1,2):
    stage=f'epoch{epoch}'
    compose.write_text(template.replace('epochEPOCH',stage),encoding='utf-8',newline='\n')
    launch=capture(stage+'-recreate-apps',['docker','compose','up','-d','--pull','never','--force-recreate','bao','gitea'])
    need(launch,stage+' services')
    for _ in range(16):
        state=subprocess.run(bao_local+['status','-format=json'],capture_output=True,timeout=8)
        if state.returncode in (0,2):
            break
        time.sleep(1)
    if state.returncode==2:
        need(capture(stage+'-unseal',bao_local+['operator','unseal','-format=json',key]),stage+' unseal')
    elif state.returncode!=0:
        raise SystemExit(stage+' OpenBao HTTPS server did not come up')
    g_to_a=['docker','compose','exec','-T','-u','git','gitea','curl','-fsS','--max-time','8',
        '--cacert','/m606-tls/root.pem','--pinnedpubkey',pin('bao',epoch),'https://bao:8200/v1/sys/seal-status']
    actual=capture(stage+'-gitea-container-to-bao',g_to_a)
    need(actual,stage+' Gitea peer TLS with certificate pin')
    assert json.loads(actual.stdout)['sealed'] is False
    # Bao CLI verifies TLS before the target returns its expected route status.
    a_to_b=['docker','compose','exec','-T','bao','bao','read','-address=https://gitea:3000',
        '-ca-cert=/m606-tls/root.pem','-format=json','sys/health']
    for i in range(12):
        response=capture(stage+f'-bao-container-to-gitea-{i:02}',a_to_b)
        if b'Code: 404' in response.stderr:
            break
        time.sleep(1)
    else:
        raise SystemExit(stage+' no HTTPS application response from Gitea')
    if epoch==2:
        old=g_to_a.copy()
        old[old.index('--pinnedpubkey')+1]=pin('bao',1)
        need(capture('epoch2-reject-old-bao-pin',old,False),'old Bao certificate pin',90)
        wrong=a_to_b.copy()
        wrong[wrong.index('-ca-cert=/m606-tls/root.pem')]='-ca-cert=/m606-tls/server.crt'
        reject=capture('epoch2-bao-rejects-wrong-trust',wrong,False)
        assert reject.returncode and b'certificate' in reject.stderr.lower()
    need(capture(stage+'-recreate-gateway',['docker','compose','up','-d','--pull','never','--force-recreate','gateway']),stage+' gateway TLS reconfigure')
    need(capture(stage+'-gateway-read',['curl.exe','--noproxy','*','-fsS','--max-time','8',
        'http://127.0.0.1:18760/read/gitea/api/v1/version']),stage+' gateway verified Gitea HTTPS upstream')
(out/'RESULT.json').write_text(json.dumps({
    'scope':'LAB_ONLY_TRUST_ANCHOR',
    'actual_presentation_epochs':[1,2],
    'native_container_peer_tls_checked_in_both_directions':True,
    'Gitea_container_to_OpenBao_verified_certificate_pin_and_got_native_response':True,
    'OpenBao_CLI_from_its_container_validated_Gitea_TLS_then_read_route_received_404':True,
    'old_OpenBao_leaf_pin_rejected_against_new_presentation':True,
    'wrong_certificate_trust_store_rejected':True,
    'native_business_service_CMS_verification':False,
    'offline_root_never_mounted':True
},indent=2)+'\n',encoding='utf-8')
print('Actual peer TLS established and changed to epoch 2; previous leaf pin and wrong root failed.')
