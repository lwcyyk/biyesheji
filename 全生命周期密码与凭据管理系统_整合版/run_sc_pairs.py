"""Replay two preselected slot permutations. Does not change the planner."""
from pathlib import Path
import sc_scenario as sc,datetime,hashlib,sys,json,time
ROOT=Path(__file__).resolve().parent
if __name__=='__main__':
    if sys.argv[1:]!=['--synthetic-only']:raise SystemExit('Requires --synthetic-only')
    plan=json.loads((ROOT/'evidence/sc_pair_preflight.json').read_text(encoding='utf-8'))
    for k,h in plan['sha'].items():
        if hashlib.sha256((ROOT/k).read_bytes()).hexdigest()!=h:raise SystemExit('Source differs: '+k)
    out=ROOT/'evidence'/('SC_pair_'+str(time.time_ns()))
    out.mkdir()
    print(out.name,flush=True)
    success=True
    for j,(order,expect) in enumerate(zip(plan['orders'],plan['expected'])):
        r=sc.run(list(sc.APPROVALS),test_order=order)
        p=r.get('planning',{}).get('branch',{});s=r.get('observed',{})
        ok=(r['status']=='PASS' and p.get('observation')==expect['obs'] and expect['path'] in p.get('configuration',[]) and
             s.get('notes')==1 and s.get('A_old_access_http')==401 and s.get('B_update_http')==200 and r['handoff']['matched'] and
             r['pscd']['public_status_hidden'] and r['cleaned'])
        (out/(str(j)+'.json')).write_text(json.dumps({'matched':ok,'expected':expect,'run':r},ensure_ascii=False,indent=2),encoding='utf8')
        print(j,ok,r.get('error'),len(r['checks']),flush=True)
        success=success and ok
    if not success:raise SystemExit(1)
