"""Before execution, bind the hypotheses and all scoring code to the original release."""
from pathlib import Path
import subprocess,sys,datetime,json,hashlib,importlib.metadata as meta
P=Path(__file__).resolve().parent
base=P.parents[1]
app=base/'全生命周期密码与凭据管理系统_整合版'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf8'))
def scope(kind):
    files=[P/z for z in ['freeze.py','REGISTER.md','ERRATUM_PRE_RUN.md','native.py','package-lock.json','package.json']]
    files.extend(sorted(P.glob('*.pin.json')))
    if kind=='A':
        files.extend([P/'score.py',base/'学位论文与独立验证_2026-12-15/experiment/contracts.py',app/'core.sha256.json',app/'ab3/independent.py',app/'ab3/bootstrap.py'])
    elif kind=='B':files.extend([P/'oauth.py',P/'issuer.mjs',P/'oauth_score.py'])
    else:raise ValueError('suite')
    return {f.relative_to(base).as_posix():digest(f)for f in files}
def verify(run):
    p=read(P/(run+'.freeze.json'))
    assert p['files']==scope(p['suite'])
    for f,h in read(app/'core.sha256.json').items():assert digest(app/'core'/f)==h
    return p
if __name__=='__main__':
    run=sys.argv[1]
    if len(sys.argv)==3:
        assert not (P/run).exists()
        d=dict(suite=sys.argv[2],run=run,created_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=P).decode().strip(),files=scope(sys.argv[2]),versions={k:meta.version(k)for k in ('scipy','numpy','cryptography','requests')},python=sys.version)
        with (P/(run+'.freeze.json')).open('x',encoding='utf8')as f:json.dump(d,f,ensure_ascii=False,indent=2)
    print(verify(run)['created_utc'],digest(P/(run+'.freeze.json')))
