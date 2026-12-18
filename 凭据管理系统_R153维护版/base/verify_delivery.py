"""Check the immutable delivery and the limited claims, without starting any service."""
import json,hashlib,sys,csv,statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def sha(p):
    with p.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def read(f):return json.loads(f.read_text(encoding='utf-8-sig'))
def require(ok,what):
    if not ok:raise RuntimeError(what)
def main():
    e=ROOT/'evidence'
    for k in ['research.sha256.json','core.sha256.json']:
        d=ROOT/('core' if k.startswith('core') else '联合研究')
        for f,h in read(ROOT/k).items():require(sha(d/f)==h,'base asset changed: '+f)
    pre=read(e/'sc_pair_preflight.json')
    for f,h in pre['sha'].items():require(sha(ROOT/f)==h,'integration code changed: '+f)
    for f,h in read(e/'paired/design.json')['frozen'].items():require(sha(ROOT/f)==h,'comparison code changed: '+f)
    a=read(e/'ab3_fix.json')
    require(a['historical']=='VALID' and a['current']=='INVALID' and a['corrected_sha256']==sha(ROOT/'ab3/independent.py'),'AB3 fix')
    require(read(e/'ab3_scope_suite.json')['pass'] and read(e/'ab3_scope_suite.json')['assertions']==123,'original regression')
    pairs=sorted(e.glob('SC_pair_*/*.json'))
    groups={}
    for f in pairs:groups.setdefault(f.parent,[]).append(f)
    require(bool(groups),'missing orders')
    for group in groups.values():
        require(len(group)==2,'missing branch')
        for j,f in enumerate(group):
            a=read(f);r=a['run'];obs=r['observed']
            require(a['expected']==pre['expected'][j] and a['matched'] and a['expected']['obs']==r['planning']['branch']['observation'],'selection')
            require(r['status']=='PASS' and r['cleaned'] and len(r['checks'])==40 and all(z['pass']for z in r['checks']),'completion')
            require(obs['notes']==1 and obs['B_update_http']==200 and obs['A_old_access_http']==401 and obs['A_access_inactive'] and obs['A_refresh_inactive'],'resource observations')
            require(r['handoff']['before']==r['handoff']['after'] and r['pscd']['owner_match'] and r['pscd']['public_status_hidden'],'handoff and diagnosis')
            require(hashlib.sha256(r['model']['text'].encode()).hexdigest()==obs['SC1_note_digest'],'note digest')
            require(r['model']['weights_sha256']==read(ROOT/'sc_model.json')['hashes']['model_q4.onnx'],'inference weight version')
    q=read(e/'paired_results.json')
    require(q['plan_sha']==sha(e/'paired/design.json') and len(q['rows'])==120,'paired counts')
    for case in read(e/'paired/design.json')['cases']:
        rows=[v for v in q['rows'] if v['case']==case]
        require(len({r['method']for r in rows})==5 and len(set((r['status'],r['Q'],r['G'],r['source_digest']) for r in rows))==1,'paired matching')
    require(len(read(e/'AB边界.json')['rows'])==18,'scope matrix')
    require(len(read(e/'业务检查.json')['passed'])==35 and len(read(e/'integration-check.json')['passed'])==11 and len(read(e/'联合接入验证.json')['passed'])==35,'local checks')
    if '--runtime' in sys.argv:
        import sc_identity as sc
        for k,h in read(e/'dependency_lock.json')['kc_java'].items():require(sha(sc.DIST/k)==h,'KC/JRE: '+k)
        for k,h in read(ROOT/'sc_model.json')['hashes'].items():require(sha(ROOT.parent/'业务验收依赖/Qwen2.5-0.5B-Instruct'/k)==h,'model: '+k)
    print('PASS: frozen artifacts, AB3, 2 branches, 120 matched rows, 18 boundary rows, local reports. Runtime assets checked:', '--runtime' in sys.argv)
if __name__=='__main__':
    import workbench
    main()