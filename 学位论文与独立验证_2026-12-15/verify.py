"""Recompute archived results in a temporary copy, without modifying the source tree."""
from pathlib import Path
import json,hashlib,sys,tempfile,subprocess,shutil,os
P=Path(__file__).resolve().parent
A=P.parent/'全生命周期密码与凭据管理系统_整合版'
E=P/'experiment'
assert __debug__, 'run without -O'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def lines(p):return list(map(json.loads,p.read_text(encoding='utf-8-sig').splitlines()))
def run(script,d):
    return subprocess.run([sys.executable,'-X','utf8','-B',str(d/script)],cwd=d,check=True,stdout=subprocess.PIPE,timeout=300).stdout
def main():
    for root,manifest in [(A/'core',A/'core.sha256.json'),(A/'联合研究',A/'research.sha256.json'),(A/'联合研究/vendor/mp-spdz-0.4.4',A/'联合研究/mp_runtime.json')]:
        for file,digest in load(manifest).items():
            assert sha(root/file)==digest,file
    print('core, research and runtime digests OK')
    with tempfile.TemporaryDirectory(prefix='thesis-check-') as tmp:
        r=Path(tmp)
        d=r/P.name/'experiment'
        shutil.copytree(E,d)
        shutil.copytree(A,r/A.name)
        for f in load(E/'freeze.json'):
            rel=Path(f['path'].replace('\\','/'))
            if not (r/rel).is_file():
                (r/rel).parent.mkdir(exist_ok=True,parents=True)
                shutil.copy2(P.parent/rel,r/rel)
        run('cavp.py',d)
        assert load(d/'cavp.json')==load(E/'cavp.json')
        for stem in ('contracts','multi'):
            data=run(stem+'.py',d)
            assert list(map(json.loads,data.decode('utf8').splitlines()))==lines(E/(stem+'.jsonl'))
            (d/(stem+'.jsonl')).write_bytes(data)
            print(stem,'re-execution matches')
        for script in ('check_contracts.py','check_crypto.py','check_extra.py'):run(script,d)
        for name in ('checked.json','extra.json','crypto_score.json'):
            assert load(d/name)==load(E/name),name
        assert (d/'compare.csv').read_text()==(E/'compare.csv').read_text()
        rows=lines(E/'contracts.jsonl')
        shared=[a['methods'] for a in rows if a['methods']['R-control']['Q'] is not None]
        assert [sum(d[k]['Q'] for d in shared) for k in ['R-J','AB1','A1','B-A','R-control']]==[48,56,56,56,51]
        assert sum(len(m['score']['traces']) for v in lines(E/'multi.jsonl') for m in v['methods'].values())==120
        print('archived CAVP, two-party logs, thresholds, LP, geometry and historical SC checks OK')
    print('PASS offline verification. For live MPC use mpc_replay.py in WSL.')
if __name__=='__main__':main()
