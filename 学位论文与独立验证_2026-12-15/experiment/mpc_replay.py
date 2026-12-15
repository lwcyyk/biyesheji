"""Frozen external vectors, unmodified run_cell and receiver. Run in Ubuntu WSL as nobody."""
from pathlib import Path
import sys,os,json,hashlib,shutil,contextlib,io,tempfile,gzip,base64,traceback
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
P=Path(__file__).resolve().parent
app=P.parents[1]/'全生命周期密码与凭据管理系统_整合版'/'联合研究'
def read(f):return json.loads(f.read_text(encoding='utf8'))
assert os.getuid()!=0 and __debug__
os.umask(0o077)
for path,d in read(app/'mp_runtime.json').items():
    assert hashlib.sha256((app/'vendor/mp-spdz-0.4.4'/path).read_bytes()).hexdigest()==d
def fixture(x):
    key=bytes.fromhex(x['Key'])
    cipher=AESGCM(key)
    assert cipher.decrypt(bytes.fromhex(x['IV']),bytes.fromhex(x['CT']+x['Tag']),bytes.fromhex(x['AAD']))==bytes.fromhex(x['PT'])
    records=[dict(nonce=x['IV'],aad=x['AAD'],plain=x['PT'],ciphertext=x['CT'],tag=x['Tag'])]
    for j in range(1,4):
        nonce=j.to_bytes(12,'big')
        assert nonce.hex()!=x['IV']
        block=bytes([j])*16
        aad=bytes([100+j])*16
        enc=cipher.encrypt(nonce,block,aad)
        records.append(dict(nonce=nonce.hex(),aad=aad.hex(),plain=block.hex(),ciphertext=enc[:16].hex(),tag=enc[16:].hex()))
    return dict(kind='SYNTHETIC_TEST_ORACLE_NOT_PRODUCTION_SECRET',key=x['Key'],records=records)
def emit(row):
    print(json.dumps(row,separators=(',',':')),flush=True)
with tempfile.TemporaryDirectory(dir='/tmp',prefix='cv-rep-') as tmp:
    work=Path(tmp)/'pscd'
    shutil.copytree(app/'pscd',work,ignore=shutil.ignore_patterns('__pycache__','private','compile_cache'))
    runtime=work/'vendor/mp-spdz-0.4.4'
    shutil.copytree(app/'vendor/mp-spdz-0.4.4',runtime)
    (runtime/'bin/Linux-adx/mascot-party.x').chmod(0o700)
    root=work/'revisions/pscd'
    os.chdir(root)
    sys.path.insert(0,str(root))
    from run_protocol import run_cell,public_reply
    from receive_private import export_for_receiver,decode
    (root/'private').mkdir()
    groups=[('P0','pscd'),('P0','pad_only'),('P1','pscd'),('P2','pscd')]
    for i,x in enumerate(read(P/'cavp.json')['rows']):
        assert i==int(x['Count'])
        case=['valid','bad_tag','scheduled','boundary','dense'][i%5]
        (root/'private/source_n8.json').write_text(json.dumps(fixture(x)))
        for profile,method in groups[i%4:]+groups[:i%4]:
            out=root/f'case{i}_{profile}_{method}'
            row=dict(count=i,profile=profile,method=method,case=case)
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    r=run_cell(dict(n=8,profile=profile,repeat=int(case=='scheduled'),case=case,method=method,variant='r5'),out,timeout=110)
                row.update(status=r['status'],metrics=r.get('metrics'),exits=[p.get('exit_code') for p in r['attempts']],error=r.get('error'),wall=r.get('runtime_wall_seconds'),compile=r.get('compile',{}).get('wall_ns'))
                for party in range(2):
                    log=out/f'party{party}.log'
                    if log.is_file():row[f'log{party}']=base64.b64encode(gzip.compress(log.read_bytes())).decode('ascii')
                if (out/'public_context.json').exists():
                    row['records']=read(out/'public_context.json')['public_records']
                    row['claims']=read(out/'private_fixture.json')['frozen']['claims_hex']
                row['reply']=public_reply(out)
                if profile=='P0' and row['reply']['state']=='COMMITTED':
                    rec=export_for_receiver(out)
                    row['decoded']=decode(read(rec/'public_reply.json'),read(rec/'private_receiver_material.json'),read(rec/'public_model.json'))
            except Exception:
                row['exception']=traceback.format_exc()
            emit(row)
