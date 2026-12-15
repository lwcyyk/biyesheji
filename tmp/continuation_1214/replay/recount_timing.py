"""Only recount existing local RPC logs. No control or planning decisions."""
from pathlib import Path
import csv,json,statistics
src=Path(__file__).resolve().parent
logs=[json.loads(s) for s in (src/'trace_events.jsonl').read_text(encoding='utf8').splitlines()]
env=json.loads((src/'environment.json').read_text(encoding='utf8'))
assert [(r['block'],r['scenario']) for r in logs]==[(i,n) for i,names in enumerate(env['order'],1)for n in names]
rows=[]
for r in logs:
    valid=(r.get('trace_status')=='OBSERVED' and r.get('verdict')=='PASS' and r.get('score_exit')==r.get('trace_exit')==0)
    row={'block':r['block'],'scenario':r['scenario'],'qualified':int(valid)}
    if valid:
        stream=r['runner']
        assert len({z['pid'] for z in stream})==1
        times=[z['monotonic_ns'] for z in stream]
        assert times==sorted(times)
        a=max(k for k,z in enumerate(stream) if z['operation']=='revoke' and z['status']=='LOCAL_REVOKE_COMMITTED')
        good=[k for k,z in enumerate(stream) if k>a and z['operation']=='call' and z['status']=='RESULT_AVAILABLE']
        assert len(good)==1
        b=good[0]
        assert r['status']['post_ack_A']=='REJECTED' and r['status']['B_result']=='RESULT_AVAILABLE'
        assert all(z['pass'] for z in r['checks']) and r['native']==0
        ops=[z['operation'] for z in r['controller']]
        row.update(local_ack_to_B_ms=round((times[b]-times[a])/1e6,6),B_rpc_ms=round(stream[b]['elapsed_ns']/1e6,6),
                   existing_recovery_window_ms=round(r['B_after_recovery_seconds']*1000,6),checks=len(r['checks']),
                   after_revoke_A=r['status']['post_ack_A'],B_result=r['status']['B_result'],late_result=r['status'].get('late_result','NA'),
                   final_pending='+'.join(r['unresolved']) or 'NONE',perform=ops.count('perform'),lookup=ops.count('lookup'),
                   recorded_effects=r['effects'],native=r['native'])
    rows.append(row)
def table(name,rows):
    fields=list(dict.fromkeys(k for x in rows for k in x))
    with (src/name).open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.DictWriter(f,fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
table('timing_21.csv',rows)
agg=[]
for n in env['order'][0]:
    part=[r for r in rows if r['scenario']==n and r['qualified']]
    new={'scenario':n,'qualified':len(part),'total':sum(r['scenario']==n for r in rows)}
    for var in ['local_ack_to_B_ms','B_rpc_ms','existing_recovery_window_ms']:
        measures=[x[var] for x in part]
        if measures:
            new[var+'_median']=statistics.median(measures)
            new[var+'_max']=max(measures)
    agg.append(new)
table('timing_summary.csv',agg)
print('eligible, checks, pending, actual native',sum(a['qualified']for a in rows),sum(a.get('checks',0)for a in rows),sum(a.get('final_pending','NONE')!='NONE'for a in rows),sum(a.get('native',0)for a in rows))
for a in agg:print(a['scenario'],*[round(x,3)if isinstance(x,float)else x for x in list(a.values())[1:]])