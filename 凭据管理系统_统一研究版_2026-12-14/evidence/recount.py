"""重算随文描述性统计。Python 3.10+，标准库，仅读随文 CSV，不联网。"""
import csv
from collections import Counter
from pathlib import Path
from datetime import datetime, timezone
from decimal import Decimal
base = Path(__file__).resolve().parent

def load(name):
    with (base / name).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def ns(s):
    # 所有源时间都明确标有 UTC。保留小数点后至多九位。
    assert s.endswith(("Z","+00:00"))
    raw = s.removesuffix("Z").removesuffix("+00:00")
    whole, _, tail = raw.partition(".")
    assert len(tail) <= 9
    return int(datetime.fromisoformat(whole).replace(tzinfo=timezone.utc).timestamp())*10**9 + int(tail.ljust(9,"0"))

calls = load("calls.csv")
assert len(calls) == len({r["event_hash"] for r in calls}) == 101
print("selection",dict(Counter(r["subset"] for r in calls)))
sample = [r for r in calls if r["subset"]=="complete"]
assert len({r['provider_hash'] for r in sample})==len(sample)==35
print('complete rows',len(sample),'top-level paths',len({r['src'].split('/')[0] if '/' in r['src'] else '.' for r in sample}))
for app in ("A","B"):
    sub = [r for r in sample if r["app"]==app]
    offsets=[]
    for r in sub:
        t,a,b = map(ns,(r["server_time"],r["start"],r["end"]))
        assert a<=b
        offsets.append(t-min(b,max(a,t)))
    print(app,"early/in/late",sum(g<0 for g in offsets),offsets.count(0),sum(g>0 for g in offsets))
    print("range_ms",min(offsets)/1e6,max(offsets)/1e6)
    print("margin_ms, hits",[(m,sum(abs(x)<=m*10**6 for x in offsets)) for m in (0,10,25,50,100,150,200,500,1000)])
    if app=="B":print("intersects second",sum(ns(r["server_time"])<=ns(r["end"]) and ns(r["server_time"])+10**9>ns(r["start"]) for r in sub))

all_writes=sample+[r for r in calls if r["subset"]=="no_end"]
pairs=[]
for b in [r for r in all_writes if r['app']=='B' and r["version"]]:
    assert b["git_blob_ok"]=="1"
    match=[a for a in all_writes if a["app"]=="A" and (a["biz_hash"],a["version"])==(b["biz_hash"],b["version"])]
    if not match:
        print("unpaired",b['row'])
        continue
    assert len(match)==1
    a=match[0]
    receipt=a["provider_hash"]==b["embedded_A_hash"]
    delta=ns(b['server_time'])-ns(a['server_time'])
    if not a['end'] or not b['end']:
        print("no end",a['row'],b['row'],receipt,delta/1e6)
        continue
    if ns(a['end'])<ns(b['start']):
        ref="AB"
        gap=ns(b['start'])-ns(a['end'])
    elif ns(b['end'])<ns(a['start']):
        ref="BA"
        gap=ns(a['start'])-ns(b['end'])
    else:
        raise ValueError('Overlapping intervals require separate reporting')
    point='AB' if delta>0 else 'BA' if delta<0 else '?'
    bucket='AB' if delta>0 else 'BA' if delta<=-10**9 else '?'
    pairs.append((a,b,ref,point,bucket,receipt,delta))
    print(a["row"],b["row"],ref,'gap_ms',gap/1e6,'delta_ms',delta/1e6,point,bucket,receipt)
print('business groups',len({b['biz_hash'] for a,b,*_ in pairs}))
for name,group in [('full',pairs),('no local assertion', [p for p in pairs if p[0]['assertion_same_dir']=='0' and p[1]['assertion_same_dir']=='0']),('v2',[p for p in pairs if p[1]['version']=='2'])]:
    print(name)
    for j in (3,4):
        print("agree/disagree/undecided",sum(p[j]==p[2] for p in group),sum(p[j] not in (p[2],'?') for p in group),sum(p[j]=='?' for p in group))
print('near to far by signed time',[(p[0]['row'],p[2],p[-1]/1e6)for p in sorted(pairs,key=lambda p:p[-1])])
for m in (0,50,100,150,200):
    labels=[]
    for p in pairs:
        diff=p[-1]
        labels.append("AB" if diff>m*10**6 else "BA" if diff+10**9<=-m*10**6 else "?")
    print("margin on difference, ms",m,labels)
R=load('restore.csv')
assert len({r['fixed_blob_sha256']for r in R})==1
for r in R:
    print(r['case'],r['state_version'],r['same_business_value'],r['created_time'],r['write_id_hash']==r['ref_id_hash'] if r['write_id_hash'] else 'NA')
print("recorded separation (s)", Decimal(ns(R[2]['created_time'])-ns(R[1]['created_time']))/10**9)

print("OpenBao intervals: host start - created to host end - created (ns)")
A=[(r,ns(r['start'])-ns(r['server_time']),ns(r['end'])-ns(r['server_time'])) for r in sample if r['app']=='A']
print("global max L, min U, max overlap",max(t[1] for t in A),min(t[2] for t in A),max(sum(l<=x<=u for _,l,u in A)for _,x,_ in A))
print("domain, left_id, right_id, I1, I2, overlap_signed, midpoint_in_second")
for a,l,u in A:
    for b,m,n in A:
        if (a['version'],b['version'])==('1','2') and a['biz_hash']==b['biz_hash']:
            print(a['biz_hash'],a['row'],b['row'],l,u,m,n,min(u,n)-max(l,m),2*m<=l+u<=2*n)
print('unadjusted v2 hits',sum(l<=0<=u for r,l,u in A if r['version']=='2'))
for scope,sub in [('all',sample),('no local assertion',[r for r in sample if r['assertion_same_dir']=='0'])]:
    for app in ['A','B']:
        rows=[r for r in sub if r['app']==app]
        print(scope,app,len(rows),sum(ns(r['start'])<=ns(r['server_time'])<=ns(r['end']) for r in rows))
