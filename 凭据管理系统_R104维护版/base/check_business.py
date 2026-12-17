"""Local migration, integrity, lifecycle and non-grant tests. No external accounts."""
from pathlib import Path
import copy, hashlib,json, secrets, tempfile,os,sys,time
import system as s
from sc_scenario import run,APPROVALS
from vault_storage import PREFIX,opened
def suite():
    result=[]
    def check(t,v):
        if not v:raise AssertionError(t)
        result.append(t)
    def refuse(title,fn):
        try:fn()
        except ValueError:check(title,True);return
        raise AssertionError(title)
    a=secrets.token_urlsafe(21);pw=secrets.token_urlsafe(23);new=secrets.token_urlsafe(23)
    with tempfile.TemporaryDirectory() as td:
        d=Path(td)/'v'
        m=s.Manager(d)
        try:
            def do(action,**args):
                status=m.state()
                return m.api(dict(action=action,id=i,version=status.get('version'),session=status.get('session'),**args))
            i='test'
            do('create',password=pw)
            z=do('add',name='合成',kind='密码',site='demo.test',account='a',secret=a)
            i=z['focus'];v=z['items'][0]['versions'][0]['write'];do('send')
            refuse('duplicate rejected',lambda:do('add',name='2',kind='密码',site='DEMO.Test',account='a',secret=a))
            allow=do('add',name='同账户另一客户端',kind='密码',clientId='different',site='demo.test',account='a',secret=secrets.token_urlsafe(24))
            check('distinct client on same account allowed',len(allow['items'])==2 and allow['items'][1]['clientId']=='different')
            key2=allow['focus']
            m.api(dict(action='archive',id=key2,session=m.session,version=len(m.data['history'])))
            check('rename',do('rename',name='新条目')['items'][0]['name']=='新条目')
            refuse('sensitive read requires second authentication',lambda:do('reveal',write=v))
            time.sleep(1.1)
            refuse('export requires second authentication',lambda:do('backup'))
            time.sleep(2.1)
            check('authorized disclosure',do('reveal',write=v,confirmPassword=pw)['value']==a)
            do('grant',role='B',budget=3,duration=1)
            g=m.data['items'][i]['assign']['B']
            m.runtime[g['token']]['deadline']=time.monotonic()-1
            do('state')
            check('expired approval rejected at next entry',g.get('expired') and '未放行' in do('execute',role='B',op='consume')['message'])
            check('already stored secrets remain encrypted',a.encode() not in m.path.read_bytes())
            # Construct a V1-format fixture with old encryption at a disposable path.
            legacy_salt=os.urandom(16);nonce=os.urandom(12);header=b'LCVAULT1'+legacy_salt
            old=header+nonce+s.AESGCM(s.derive(pw,legacy_salt)).encrypt(nonce,json.dumps(m.data).encode(),header)
            do('lock');m.path.write_bytes(old)
            refuse('old file requires explicit approval',lambda:do('open',password=pw))
            check('old file remains intact',m.path.read_bytes()==old)
            z=do('open',password=pw,upgrade=True)
            check('migration retains old backup and is v2',next(d.glob('pre-v2-*.lcv')).read_bytes()==old and m.path.read_bytes().startswith(PREFIX))
            check('V1 approval never restored',not z['items'][0]['assign']['B']['active'])
            check('recovered original value',do('reveal',write=v,confirmPassword=pw)['value']==a)
            k=m.key.root
            do('changeMaster',confirmPassword=pw,newPassword=new)
            check('rewrap finishes locked',m.data is None)
            refuse('old key refused',lambda:do('open',password=pw))
            time.sleep(1.1);do('open',password=new)
            check('new random vault root with unchanged value',k!=m.key.root and do('reveal',write=v,confirmPassword=new)['value']==a)
            check('key separation',m.key.use(b'audit')!=m.key.use(b'snapshot'))
            check('fresh encryption on re-save',s.seal(m.data,m.key,m.salt)!=s.seal(m.data,m.key,m.salt))
            for n in [12,16,24,28,32,96]:
                values=[s.make_password(n)for _ in range(32)]
                check('length and local policy '+str(n),all(len(z)==n and any(c.islower()for c in z)and any(c.isupper()for c in z)and any(c.isdigit()for c in z)and any(not c.isalnum()for c in z)for z in values))
            refuse('too short generator refused',lambda:s.make_password(11))
            refuse('too long generator refused',lambda:s.make_password(97))
            for p in APPROVALS:
                try:run([x for x in APPROVALS if x!=p])
                except RuntimeError as err:check('missing consent: '+p,str(err)=='MISSING_CONSENT')
                else:raise AssertionError(p)
        finally:m.lock();m.guard.stream.close()
    return dict(passed=result,scope='disposable inputs; expiry uses an injected monotonic deadline')
if __name__=='__main__':print(json.dumps(suite(),indent=2))
