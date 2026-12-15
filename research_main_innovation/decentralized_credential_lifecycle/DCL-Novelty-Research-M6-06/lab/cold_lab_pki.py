"""Generate lab-only PKI artifacts and test offline CMS verification with OpenSSL."""
from pathlib import Path
from hashlib import sha256
from datetime import datetime, timezone, timedelta
from ipaddress import ip_address
import json
import secrets
import subprocess

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.serialization import pkcs7
from cryptography.x509.oid import NameOID, ExtendedKeyUsageOID

public=Path('evidence/trust')
private=Path('private/pki')
public.mkdir(exist_ok=False)
private.mkdir(exist_ok=False)
stamp=datetime.now(timezone.utc)
rootkey=rsa.generate_private_key(65537,2048)
rootname=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,'DCL M6-06 isolated lab CA')])
root=(x509.CertificateBuilder().subject_name(rootname).issuer_name(rootname).public_key(rootkey.public_key())
      .serial_number(x509.random_serial_number()).not_valid_before(stamp-timedelta(minutes=5))
      .not_valid_after(stamp+timedelta(days=7)).add_extension(x509.BasicConstraints(ca=True,path_length=0),True)
      .sign(rootkey,hashes.SHA256()))
rootfile=public/'root.pem'
rootfile.write_bytes(root.public_bytes(serialization.Encoding.PEM))
passphrase=secrets.token_hex(24).encode()
(private/'offline-root.key').write_bytes(rootkey.private_bytes(serialization.Encoding.PEM,
    serialization.PrivateFormat.PKCS8, serialization.BestAvailableEncryption(passphrase)))
(private/'offline-passphrase.txt').write_bytes(passphrase)
images={'bao':'sha256:01bdba095690b1fe7cc1ec956ca422cfe01fd9a994ea28d9a6a2f84886dc9569',
        'gitea':'sha256:301a793e34be8c6295d982e508b7ebd7607cb44eb53fa6fa2c1777891c462894'}
for app,digest in images.items():
    p=subprocess.run(['docker','compose','ps','-q',app],check=True,capture_output=True)
    container_id=p.stdout.decode().strip()
    assert container_id
    got=subprocess.run(['docker','inspect',container_id,'--format','{{.Image}} {{.State.Running}}'],
                       check=True,capture_output=True).stdout.decode().strip()
    assert got==digest+' true', (app,got)

certs={}
for epoch in (1,2):
    claims=[]
    for app,digest in images.items():
        key=rsa.generate_private_key(65537,2048)
        name=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,app+'.m606.test')])
        cert=(x509.CertificateBuilder().subject_name(name).issuer_name(rootname).public_key(key.public_key())
             .serial_number(x509.random_serial_number()).not_valid_before(stamp-timedelta(minutes=5))
             .not_valid_after(stamp+timedelta(days=3))
             .add_extension(x509.BasicConstraints(ca=False,path_length=None),True)
             .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]),False)
             .add_extension(x509.SubjectAlternativeName([x509.DNSName(app),x509.DNSName(app+'.m606.test'),
                  x509.IPAddress(ip_address('127.0.0.1'))]),False).sign(rootkey,hashes.SHA256()))
        certs[(app,epoch)]=cert
        path=public/f'{app}-epoch{epoch}.crt'
        path.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
        (private/f'{app}-epoch{epoch}.key').write_bytes(key.private_bytes(serialization.Encoding.PEM,
             serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
        claims.append({'application_id':app+'.m606.test','service':app,'key_epoch':epoch,
                       'application_image_manifest_digest':digest,
                       'certificate_der_sha256':sha256(cert.public_bytes(serialization.Encoding.DER)).hexdigest()})
    doc={'scope':'LAB_ONLY_TRUST_ANCHOR','epoch':epoch,'applications':claims,
         'root_certificate_der_sha256':sha256(root.public_bytes(serialization.Encoding.DER)).hexdigest()}
    raw=(json.dumps(doc,indent=2,sort_keys=True)+'\n').encode()
    (public/f'manifest-epoch{epoch}.json').write_bytes(raw)
    sig=(pkcs7.PKCS7SignatureBuilder().set_data(raw).add_signer(root,rootkey,hashes.SHA256())
         .sign(serialization.Encoding.DER,[pkcs7.PKCS7Options.DetachedSignature,pkcs7.PKCS7Options.Binary]))
    (public/f'manifest-epoch{epoch}.p7s').write_bytes(sig)

tamper=public/'manifest-bad-signature-input.json'
tamper.write_bytes((public/'manifest-epoch2.json').read_bytes().replace(b'bao.m606.test',b'bad.m606.test'))
valid_cases=[]
for verifier in ('bao-peer-profile','gitea-peer-profile'):
    directory=public/verifier
    directory.mkdir(exist_ok=False)
    for name,doc,signature,trusted in [
        ('current','manifest-epoch2.json','manifest-epoch2.p7s',True),
        ('previous','manifest-epoch1.json','manifest-epoch1.p7s',True),
        ('altered','manifest-bad-signature-input.json','manifest-epoch2.p7s',True),
        ('root-unavailable','manifest-epoch2.json','manifest-epoch2.p7s',False),
    ]:
        arguments=['openssl','cms','-verify','-binary','-inform','DER','-purpose','any',
            '-in',str((public/signature).resolve()),'-content',str((public/doc).resolve()),'-out','NUL',
            '-no-CApath','-no-CAstore']
        arguments += ['-CAfile',str(rootfile.resolve())] if trusted else ['-no-CAfile']
        outcome=subprocess.run(arguments,cwd=directory,capture_output=True,timeout=15)
        row={'verifier':verifier,'case':name,'openssl_exit':outcome.returncode,
            'signature_valid':outcome.returncode==0,'explicit_lab_root_available':trusted,
            'stderr':outcome.stderr.decode('utf-8','replace')}
        (directory/(name+'.json')).write_text(json.dumps(row,indent=2)+'\n',encoding='utf-8')
        valid_cases.append(row)
for row in valid_cases:
    assert row['signature_valid']==(row['case'] in {'current','previous'}),row['case']
previous=json.loads((public/'manifest-epoch1.json').read_bytes())
current=json.loads((public/'manifest-epoch2.json').read_bytes())
assert all(a['certificate_der_sha256']!=b['certificate_der_sha256'] for a,b in zip(previous['applications'],current['applications']))
(public/'OFFLINE_VERIFICATION.json').write_text(json.dumps({
    'scope':'LAB_ONLY_TRUST_ANCHOR',
    'assurance':'Two empty directories and fresh OpenSSL verifier processes. No native service CMS validation.',
    'current_fixture_epoch':2,
    'signed_prior_epoch':1,
    'previous_manifest_cms_still_valid':True,
    'rollback_classification':'signature valid, but lower than separately selected current fixture epoch; not native anti-rollback',
    'both_leaf_keys_differ_by_epoch':True,
    'private_root_mounted_in_containers':False,
    'records':valid_cases
},indent=2)+'\n',encoding='utf-8')
print('Generated lab-only roots and eight independent OpenSSL outcomes.')
