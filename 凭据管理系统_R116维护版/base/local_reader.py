"""Local test consumer. Receives a single version over stdin and reports no secret."""
import sys, subprocess, json, hmac, os
def run():
    repo,git=sys.argv[1:]
    data=json.loads(sys.stdin.buffer.read())
    env={k:v for k,v in os.environ.items() if not k.startswith('GIT_')}
    env.update(GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL=os.devnull)
    def get(*args):
        return subprocess.check_output([git,'--git-dir='+repo,*args],env=env,timeout=5,
                        creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)).decode().strip()
    ref='refs/heads/item-'+data['item']
    tip=get('rev-parse','--verify',ref)
    if tip!=data['commit']:return 2
    v=json.loads(get('show',tip+':reference.json'))
    if v!={k:data[k] for k in ['item','version','write']}:return 3
    check=hmac.digest(data['secret'].encode(), data['nonce'].encode(),'sha256').hex()
    if get('rev-parse','--verify',ref)!=tip:return 4
    print(check)
    return 0
if __name__=='__main__':sys.exit(run())