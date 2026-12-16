"""Install the pinned Windows verification tools locally. Never writes to the system Python environment."""
from pathlib import Path
import sys,subprocess,requests,tempfile,hashlib,json
P=Path(__file__).resolve().parent;D=P/'.runtime'
if not __debug__:raise RuntimeError('Run without -O')
def get(p):return json.loads((P/'live'/p).read_text(encoding='utf8'))
if sys.platform!='win32' or sys.version_info[:2]!=(3,14):raise SystemExit('Tested wheels: Windows x64, Python 3.14.')
D.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory()as td:
    req=Path(td)/'pinned.txt'
    req.write_text(''.join(f"{k} @ {v['url']} --hash=sha256:{v['hash']}\n" for k,v in get('packages.json').items()),encoding='utf8')
    subprocess.run([sys.executable,'-m','pip','install','--target',str(D),'--only-binary=:all:','--no-deps','--no-compile','--require-hashes','-r',str(req)],check=True)
if '--live' in sys.argv:
    lock=get('opa.json');b=requests.get(lock['url'],timeout=180);b.raise_for_status()
    assert hashlib.sha256(b.content).hexdigest()==lock['sha256']
    (D/'opa.exe').write_bytes(b.content)
    subprocess.run([sys.executable,'-B',str(P/'live/lock.py')],check=True)
