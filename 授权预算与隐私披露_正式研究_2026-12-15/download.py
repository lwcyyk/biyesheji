from pathlib import Path
import requests,hashlib,concurrent.futures as ft,sys,tarfile,zipfile,io,re,json
D=Path(__file__).resolve().parent/'.runtime'
D.mkdir(exist_ok=True)
pkgs=[('openfga/openfga','1.23.1','openfga_1.23.1_windows_amd64.tar.gz'),('authzed/spicedb','1.58.0','spicedb_1.58.0_windows_amd64.zip'),('ory/hydra','26.2.0','hydra_26.2.0-windows_sqlite_64bit.zip')]
def grab(t):
 p,v,name=t; short=p.split('/')[1];base=f'https://github.com/{p}/releases/download/v{v}/'
 try:
  for chk in ['checksums.txt','windows_checksums.txt']:
   r=requests.get(base+chk,timeout=24)
   print(short,chk,r.status_code,flush=True)
   lines=[line.split()[0] for line in r.text.splitlines() if line.endswith(name)]
   if lines:break
  if not lines: return
  h=lines[0]
  a=requests.get(base+name,timeout=105)
  print(short,a.status_code,len(a.content),flush=True)
  if hashlib.sha256(a.content).hexdigest()!=h: return
  b=io.BytesIO(a.content)
  if name.endswith('zip'):
   with zipfile.ZipFile(b) as z:
    f=next(f for f in z.namelist() if f.split('/')[-1].lower()==short+'.exe')
    raw=z.read(f)
  else:
   with tarfile.open(fileobj=b,mode='r:gz') as z:
    f=next(f for f in z.getnames() if f.split('/')[-1].lower()==short+'.exe')
    raw=z.extractfile(f).read()
  manifest=Path(__file__).resolve().parent/'holdout'/(short+'.pin.json')
  before=json.loads(manifest.read_text(encoding='utf8'))
  assert before['archive_sha256']==h and before['sha256']==hashlib.sha256(raw).hexdigest() and before['url']==base+name
  (D/(short+'.exe')).write_bytes(raw)
  print('verified',short,h,flush=True)
 except Exception as e: print(short,type(e).__name__,str(e)[:110],flush=True)
with ft.ThreadPoolExecutor(3) as pool:list(pool.map(grab,pkgs))
for name in ('hydra','openfga','spicedb'):
 assert hashlib.sha256((D/(name+'.exe')).read_bytes()).hexdigest()==json.loads((D.parent/'holdout'/(name+'.pin.json')).read_text(encoding='utf8'))['sha256']
