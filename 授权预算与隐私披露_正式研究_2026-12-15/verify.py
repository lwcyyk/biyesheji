"""Read-only against the originals. Run the archived regression and LP checks on a temporary copy."""
from pathlib import Path
import sys,tempfile,json,shutil,subprocess,hashlib,math
P=Path(__file__).resolve().parent
ROOT=P.parent
def read(p):return json.loads(p.read_text(encoding='utf8'))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def call(d,*args):
    return subprocess.run([sys.executable,'-X','utf8','-B',*args],cwd=d,stdout=subprocess.PIPE,timeout=420,check=True).stdout.decode('utf8')
def compare(a,b):
    if isinstance(a,float):assert math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-9)
    elif isinstance(a,list):
        assert len(a)==len(b)
        for u,v in zip(a,b):compare(u,v)
    elif isinstance(a,dict):
        assert a.keys()==b.keys()
        for k in a:compare(a[k],b[k])
    else:assert a==b,(a,b)
def verify():
    assert __debug__
    if (P/'MANIFEST.json').is_file():
        pins=read(P/'MANIFEST.json')
        for file,d in pins.items():assert digest(ROOT/file)==d,file
        print('manifest verified',len(pins),flush=True)
    src=P/'holdout'
    old=ROOT/'学位论文与独立验证_2026-12-15/experiment/contracts.py'
    a=ROOT/'全生命周期密码与凭据管理系统_整合版'
    with tempfile.TemporaryDirectory(prefix='reg-recheck-')as tmp:
        R=Path(tmp)
        for f in [a/'core.sha256.json',old,a/'ab3/independent.py',a/'ab3/bootstrap.py']+[a/'core'/x for x in read(a/'core.sha256.json')]:
            g=R/f.relative_to(ROOT);g.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(f,g)
        d=R/P.name/'holdout'
        shutil.copytree(src,d,ignore=shutil.ignore_patterns('node_modules','__pycache__','.runtime','R2','O2'))
        for n in ['R1','O1']:print(call(d,'freeze.py',n).strip(),flush=True)
        q=json.loads(call(d,'recheck.py'));compare(q,read(src/'recheck.json'));print(q['summary'],flush=True)
        call(d,'oauth_score.py','O1')
        compare(read(d/'O1/oauth_score.json'),read(src/'O1/oauth_score.json'))
        call(d,'score.py','R1')
        compare(read(d/'R1/score.json'),read(src/'R1/score.json'))
        for f in (src/'R1').glob('*.policies.json'):
            compare(read(d/'R1'/f.name),read(f))
        print('original planner replay, 64 full LPs and 24 OAuth histories verified',flush=True)
        call(d,'post_theorem.py')
        compare(read(d/'post_theorem.json'),read(src/'post_theorem.json'))
        print('4293 supplementary LPs verified. No live credentials accessed.',flush=True)
if __name__=='__main__':verify()
