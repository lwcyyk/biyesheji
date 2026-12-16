from pathlib import Path
import json,sys,hashlib,datetime,subprocess
P=Path(__file__).resolve().parent
R=P.parents[1]
A=R/'全生命周期密码与凭据管理系统_整合版'
def get(f):return json.loads(f.read_text(encoding='utf8'))
def hashfile(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def inputs():
    files=[P/s for s in ['lock.py','plans.py','judge.py','rule.rego','rule.cedar','follow.py','collect.py','strategies.json','PROTOCOL.md','opa.json','packages.json']]
    files+=[R/'学位论文与独立验证_2026-12-15/experiment/contracts.py',R/'授权预算与隐私披露_正式研究_2026-12-15/holdout/native.py',A/'core.sha256.json',A/'ab3/independent.py',A/'ab3/bootstrap.py']
    assert __debug__
    for f,h in get(A/'core.sha256.json').items():assert hashfile(A/'core'/f)==h
    return {f.relative_to(R).as_posix():hashfile(f) for f in files}
def validate(offline=False):
    manifest=get(P/'freeze.json')
    assert inputs()==manifest['inputs']
    if not offline:
        D=P.parent/'.runtime'
        assert hashfile(D/'opa.exe')==get(P/'opa.json')['sha256']
        for f,h in manifest['cedar'].items():assert hashfile(D/f)==h
    return manifest['time']
if __name__=='__main__':
    if sys.argv[1:] == ['freeze']:
        assert not (P/'run').exists()
        D=P.parent/'.runtime'
        pins={f.relative_to(D).as_posix():hashfile(f) for f in sorted((D/'cedarpy').rglob('*')) if f.is_file() and f.suffix in ('.pyd','.py')}
        obj=dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),inputs=inputs(),cedar=pins,python=sys.version,head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=P).decode().strip())
        with (P/'freeze.json').open('x',encoding='utf8')as f:json.dump(obj,f,indent=2,ensure_ascii=False)
    print(validate(),hashfile(P/'freeze.json'))
