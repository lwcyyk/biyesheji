"""Offline verification of the new materials. Original archives are read-only."""
from pathlib import Path
import sys,os,subprocess,shutil,tempfile,json,hashlib,math,collections
P=Path(__file__).resolve().parent
R=P.parent
if not __debug__:raise RuntimeError('Run with default Python, without -O')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def hashfile(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def invoke(path,*args):
    env={**os.environ,'PYTHONPATH':str(P/'.runtime'),'PYTHONIOENCODING':'utf-8'}
    res=subprocess.run([sys.executable,'-X','utf8','-B',str(path),*args],cwd=path.parent,env=env,stdout=subprocess.PIPE,timeout=420,check=True)
    return res.stdout.decode('utf8')
def compare(x,y):
    if isinstance(x,float):
        assert math.isclose(x,y,abs_tol=1e-8,rel_tol=1e-9)
    elif isinstance(x,list):
        for a,b in zip(x,y,strict=True):compare(a,b)
    elif isinstance(x,dict):
        assert x.keys()==y.keys()
        for k in x:compare(x[k],y[k])
    else:assert x==y,(x,y)
def source_check():
    proofs=P/'proof'
    for row in read(proofs/'test_freeze.json'):
        assert hashfile(R/row['path'].replace('\\','/')).upper()==row['Hash']
    source=list(map(json.loads,(proofs/'original.jsonl').read_text(encoding='utf8').splitlines()))
    assert [r['case']for r in source]==['current_before','current_after','historical_after','bad_tag']
    assert [r['source']['state'] for r in source]==[True,False,True,False]
    assert [r['result']['owner_match']for r in source]==[True,True,True,False]
    assert source[0]['source']==source[2]['source'] and source[1]['source']==source[3]['source']
    assert len({r['result']['source_id']for r in source})==4
    for r in source:
        item=r['source'];z=r['result']
        assert hashlib.sha512(json.dumps(item,sort_keys=True,separators=(',',':')).encode()).hexdigest()==r['digest']
        assert item['response']['result']==item['state'] and item['query']=={'input':{'op':'read','id':'z'}}
        assert item['verified_origin'].startswith('https://127.0.0.1:') and len(item['test_certificate_sha256'])==64
        assert z['status']=='COMMITTED' and z['profile']=='P0' and z['public_status_hidden'] and z['successful_parties']==z['parties']==2 and z['fields']==17
    joint=read(proofs/'joint.json')
    assert len(set(joint['passed']))==len(joint['passed'])==35
    for k in ['first','second']:
        assert joint[k]['state']=='READ_CONFIRMED' and joint[k]['execution_authorized'] is False and joint[k]['provider_origin']=='UNVERIFIED'
    assert 'abort does not pass' in joint['passed'] and 'authorization changed during review' in joint['passed']
    print('4 original MPC results and 35 original joint checks (archive, not live)',flush=True)
def main():
    if (P/'MANIFEST.json').is_file():
        pins=read(P/'MANIFEST.json')
        for name,h in pins.items():assert hashfile(R/name)==h,name
        print('manifest',len(pins),flush=True)
    source_check()
    old=R/'学位论文与独立验证_2026-12-15/experiment/contracts.py'
    api=R/'授权预算与隐私披露_正式研究_2026-12-15/holdout/native.py'
    a=R/'全生命周期密码与凭据管理系统_整合版'
    with tempfile.TemporaryDirectory(prefix='live-reg2-check-') as tmp:
        d=Path(tmp)/P.name
        for f in [old,api,a/'core.sha256.json',a/'ab3/independent.py',a/'ab3/bootstrap.py']+[a/'core'/x for x in read(a/'core.sha256.json')]:
            dest=Path(tmp)/f.relative_to(R);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(f,dest)
        for t in ('live','proof'):shutil.copytree(P/t,d/t,ignore=shutil.ignore_patterns('__pycache__','node_modules','.runtime'))
        q=d/'live'
        print(invoke(q/'plans.py').strip(),flush=True)
        invoke(q/'judge.py','run')
        compare(read(q/'run/score.json'),read(P/'live/run/score.json'))
        c=json.loads(invoke(q/'repeat_check.py','repeat2'))
        assert c==dict(rows=600,responses=2306,metered_and_evidence=8564)
        failed=list(map(json.loads,(q/'repeat1/opa.jsonl').read_text().splitlines()))
        assert [t['status']for t in failed[1:]]==['DONE','DONE','ERROR']
        for name,v in read(q/'repeat1/before.json')['hashes'].items():
            assert hashfile((q if name=='freeze.json' else q/'repeat1')/name)==v
        print('REG2+REG2B',c,'first incomplete attempt retained',flush=True)
        t=d/'proof'
        invoke(t/'expand.py');print(invoke(t/'check.py').strip(),flush=True)
        compare(read(t/'results.json'),read(P/'proof/results.json'))
        invoke(t/'check_rect.py');compare(read(t/'rect_results.json'),read(P/'proof/rect_results.json'))
        print('3730 LP checks: rectangular supports',flush=True)
        invoke(t/'check_adaptive.py');compare(read(t/'adaptive_results.json'),read(P/'proof/adaptive_results.json'))
        print('9146 LP checks: adaptive withdrawal',flush=True)
    print('PASS. No live service started.',flush=True)
if __name__=='__main__':main()
