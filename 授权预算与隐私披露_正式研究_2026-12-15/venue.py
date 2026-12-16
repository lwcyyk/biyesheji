import requests, json, concurrent.futures as ft, re,hashlib
from pathlib import Path
def search(q):
 v,y=q
 site={'iclr':'iclr.cc','neurips':'neurips.cc','icml':'icml.cc'}[v]
 urls=[f'https://{site}/static/virtual/data/{v}-{y}-orals-posters.json',f'https://{site}/virtual/{y}/papers.html',f'https://{site}/virtual/{y}/papers.json']
 rec=[]
 for u in urls:
  try:
   a=requests.get(u,timeout=40)
   r=dict(url=u,status=a.status_code,sha=hashlib.sha256(a.content).hexdigest());rec.append(r)
   if not a.ok:continue
   doc=a.json()
   if isinstance(doc,dict):doc=doc['results']
   assert isinstance(doc,list) and len(doc)>200
   pat=re.compile('maximal leakage|causal privacy|selective revocation|hard distortion|total variation.*privacy|privacy.*total variation|(?:authorization|revocation).*agent|agent.*(?:authorization|revocation)|recoverable robust|sequential privacy|privacy.*abstention|causal.*disclosure',re.I)
   r['count']=len(doc);r['hits']=[str(x['name'] if 'name' in x else x.get('title','')) for x in doc if pat.search(x['name'] if 'name' in x else x.get('title',''))];r['sample']=list(doc[0]);break
  except Exception as e:r['error']=type(e).__name__
 Path('literature/list_'+v+str(y)+'.json').write_text(json.dumps(rec,indent=1))
 print(q,[(x['status'],x.get('count'),x.get('hits',[])[:5])for x in rec],flush=True)
with ft.ThreadPoolExecutor(3)as pool:list(pool.map(search,[('iclr',2025),('iclr',2026),('icml',2025),('icml',2026),('neurips',2025),('neurips',2026)]))
