from pathlib import Path
from base64 import b64encode
from datetime import datetime, timezone
from uuid import uuid4
import json
import secrets
import subprocess
import time

EVIDENCE = Path('evidence/gitea-control')
PRIVATE = Path('private/gitea-bootstrap.json')
EVIDENCE.mkdir(exist_ok=False)
if PRIVATE.exists():
    raise SystemExit('An earlier Gitea bootstrap exists; inspect its evidence before any rerun.')

def save(name, payload):
    with (EVIDENCE / name).open('x', encoding='utf-8') as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
        f.write('\n')

def docker(args, stdin=None):
    return subprocess.run(['docker', 'compose', *args], input=stdin,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=35)

def now():
    return datetime.now(timezone.utc).isoformat()

user='m606-lab'
password=secrets.token_urlsafe(24)
repo='credential-refs'
lineage='m606-gitea-control-' + uuid4().hex
with PRIVATE.open('x',encoding='utf-8') as f:
    json.dump({'user':user,'lab_only_password':password,'repo':repo,'lineage':lineage},f)
created=docker(['exec','-T','-u','git','gitea','gitea','admin','user','create',
                '--username',user,'--password',password,'--email','m606-lab@example.invalid',
                '--admin','--must-change-password=false'])
save('00-bootstrap.json',{'at':now(),'synthetic':True,'exit':created.returncode,
                          'lineage':lineage,'synthetic_profile_only':True})
if created.returncode:
    detail=created.stderr.decode('utf-8','replace').replace(password,'[lab credential redacted]')
    raise SystemExit('Gitea lab user creation failed: ' + detail[:320])

def api(label, method, path, payload=None):
    call=uuid4().hex
    args=['exec','-T','-u','git','gitea','curl','--silent','--show-error','--max-time','12',
          '--user',user+':'+password,'-H','X-Lab-Lineage: '+lineage,
          '-H','X-Lab-Call: '+call,'-w','\n%{http_code}', '-X',method,
          'http://127.0.0.1:3000'+path]
    data=None
    if payload is not None:
        args += ['-H','Content-Type: application/json','--data-binary','@-']
        data=json.dumps(payload,separators=(',',':')).encode('utf-8')
    started=now()
    result=docker(args,data)
    stopped=now()
    tail=result.stdout.rsplit(b'\n',1)
    status=int(tail[1]) if len(tail)==2 and tail[1].isdigit() else None
    body=tail[0].decode('utf-8','replace').replace(password,'[lab credential redacted]')
    save(label+'.json',{'lineage':lineage,'call_id':call,'request':{'method':method,'path':path,'body':payload},
                       'started_utc':started,'ended_utc':stopped,'transport_exit':result.returncode,
                       'http_status':status,'response_body':body})
    return status,json.loads(body) if body else None

def require(actual, status):
    if actual[0]!=status:
        raise SystemExit('Unexpected Gitea status: '+str(actual[0]))
    return actual[1]

require(api('01-version','GET','/api/v1/version'),200)
require(api('02-create-repository','POST','/api/v1/user/repos',
            {'name':repo,'private':True,'auto_init':True,'default_branch':'main'}),201)
path='/api/v1/repos/'+user+'/'+repo+'/contents/reference.json'
seed={'content':b64encode(b'{"reference":"unassigned","scope":"lab-only"}\n').decode(),
      'message':'Initialize non-secret reference slot','branch':'main'}
initial=require(api('03-initialize-reference','POST',path,seed),201)
body={'reference':'opaque-m606-control-'+uuid4().hex,
      'scope':'gitea-only-control','lineage':lineage}
update={'content':b64encode((json.dumps(body,sort_keys=True)+'\n').encode()).decode(),
        'message':'M6-06 control '+lineage,'sha':initial['content']['sha'],'branch':'main'}
result=require(api('04-control-commit','PUT',path,update),200)
commit=result['commit']['sha']
expected_blob=result['content']['sha']
replay_status,_=api('05-repeat-old-content-sha','PUT',path,update)
ref=docker(['exec','-T','-u','git','gitea','git','--git-dir=/data/git/repositories/'+user+'/'+repo+'.git','rev-parse','refs/heads/main'])
native_head=ref.stdout.decode().strip()
after_replay=require(api('06-readback','GET',path+'?ref=main'),200)
assert after_replay['sha']==expected_blob
assert native_head==commit, 'API commit does not match repository branch ref'
save('07-native-ref.json',{'lineage':lineage,'api_commit':commit,'native_git_ref':native_head,
                           'content_sha':expected_blob,'repeat_status':replay_status,
                           'scope':'one Gitea application, repeat of old content precondition'})
stop=docker(['restart','--timeout','10','gitea'])
save('08-lab-restart.json',{'at':now(),'exit':stop.returncode,'scope':'only the M6-06 Gitea service'})
if stop.returncode:
    raise SystemExit('Gitea restart failed')
for i in range(20):
    status,version=api(f'09-ready-after-restart-{i:02}','GET','/api/v1/version')
    if status==200:
        break
    time.sleep(1)
else:
    raise SystemExit('Gitea did not return after restart')
recovered=require(api('10-read-after-restart','GET',path+'?ref=main'),200)
git_ref=docker(['exec','-T','-u','git','gitea','git','--git-dir=/data/git/repositories/'+user+'/'+repo+'.git','rev-parse','refs/heads/main'])
assert recovered['sha']==expected_blob and git_ref.stdout.decode().strip()==commit
save('RESULT.json',{'scope':'Gitea-only normalized control, no OpenBao claim',
                    'lineage':lineage,'version':version['version'],'native_commit':commit,
                    'content_sha':expected_blob,'repeat_status':replay_status,
                    'commit_after_repeat':native_head,'git_ref_after_restart':commit,
                    'recovered':True,'deadline_exercised':False,
                    'physical_disk_barrier_measured':False})
print('Gitea control committed, repeat checked, and native commit recovered.')
