import requests,concurrent.futures as pool,time,json,urllib.parse as url,bs4
from pathlib import Path
P=Path('literature')
queries=[
('adaptive robust optimization','commitment selection recoverable adaptive adversary'),
('causal disclosure','"maximal leakage" adaptive observer disclosure'),
('causal privacy','online hard distortion causal privacy mechanism'),
('authorization','revocation contingent disclosure authorization access'),
('hard distortion','maximal f leakage mechanism release causal privacy'),
('maximal leakage','adaptive adversary interactive privacy maximal leakage'),
('two stage','robust discrete optimization adversary second stage selection recoverable'),
('adaptation','zero error privacy disclosure abstention') ]
def run(src):
 for i,(name,q) in enumerate(queries):
  if src=='arxiv':
   keys=['"recoverable" AND "adaptive adversary"','"maximal leakage" AND "adaptive"','"causal" AND "hard distortion" AND "privacy"','"credential" AND "revocation" AND "leakage"','"hard distortion" AND "leakage"','"maximal leakage" AND "feedback"','"recoverable robust" AND "selection"','"privacy" AND "abstention" AND "zero error"']
   u='https://export.arxiv.org/api/query?'+url.urlencode({'search_query':'all:'+keys[i].replace(' AND ',' AND all:'),'max_results':15})
  elif src=='oa':
   u='https://api.openalex.org/works?'+url.urlencode(dict(search=q,per_page=10,select='title,doi,publication_date,id,abstract_inverted_index'))
  else:u='https://api.crossref.org/works?'+url.urlencode({'query.bibliographic':q,'rows':6,'select':'title,DOI,published,abstract'})
  z={'url':u,'topic':name,'src':src,'items':[]}
  try:
   a=requests.get(u,timeout=13);z['status']=a.status_code
   if a.ok:
    if src=='arxiv':z['items']=[dict(title=x.title.text,url=x.id.text,abstract=x.summary.text)for x in bs4.BeautifulSoup(a.content,'xml').find_all('entry')]
    elif src=='oa':
     z['items']=a.json()['results']
     for e in z['items']:
      terms=e.pop('abstract_inverted_index') or {}
      e['abstract']=' '.join(w for n,w in sorted((n,w)for w,ll in terms.items()for n in ll))
    else:z['items']=a.json()['message']['items']
  except Exception as e:z['error']=type(e).__name__
  print(src,i,z.get('status'),len(z['items']),flush=True)
  (P/(src+str(i)+'.json')).write_text(json.dumps(z,ensure_ascii=False),encoding='utf8')
  time.sleep(3.5 if src=='arxiv' else 1.2)
with pool.ThreadPoolExecutor(3)as t:list(t.map(run,['arxiv','oa','cr']))
