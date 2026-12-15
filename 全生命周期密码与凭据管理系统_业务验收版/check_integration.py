"""Local integration checks with disposable synthetic secrets. No site or model API."""
import json, tempfile, pathlib, secrets, subprocess,sys, time
import system as app
from pathlib import Path
def trial(root):
    k=secrets.token_urlsafe(18)
    sample=secrets.token_urlsafe(24)
    client=app.Manager(root)
    passed=[]
    def act(action,**kw):
        current=client.state()
        return client.api(dict({'action':action,'session':current.get('session'),'version':current.get('version')},**kw))
    def must_fail(action,reason,**kw):
        try:act(action,**kw)
        except ValueError as err:
            assert reason in str(err),str(err)
        else:raise AssertionError(action)
    try:
        act('create',password=k)
        r=act('add',name="Synthetic Entry",site="sample.example.test",account="user01",kind="密码",secret=sample)
        i=r['focus'];ver=r['version']
        assert sample not in json.dumps(r) and sample.encode() not in client.path.read_bytes()
        passed.append('encrypted file / redacted view')
        act('send',id=i)
        must_fail('stage','页面已经过期',id=i,version=ver)
        passed.append('stale page rejected')
        act('adopt',id=i)
        for mode in ('shared','separate','local'):
            x=act('project',id=i,mode=mode)['items'][0]
            assert x['study']['rows']['B']['status']==x['study']['rows']['reference']['status']==('IMPOSSIBLE' if mode=='shared' else 'FEASIBLE')
            assert not x['assign']
        passed.append('three advisory profiles and no automatic grant')
        act('grant',id=i,role='A',budget=3)
        act('grant',id=i,role='B',budget=1)
        must_fail('archive','请先撤回',id=i)
        act('execute',id=i,role='B',op='consume')
        assert 'BUDGET' in act('execute',id=i,role='B',op='consume')['message']
        passed.append('budget rejection and archive guard')
        act('execute',id=i,role='A',op='stage')
        act('revoke',id=i,role='A')
        assert '未放行' in act('execute',id=i,role='A',op='publish')['message']
        v=client.state()['items'][0];assert v['pub']==1 and len(v['versions'])==2
        v=act('send',id=i)['items'][0]
        assert v['pub']==2 and v['head']!=v['applied'] and len(v['versions'])==2
        must_fail('execute','指定',id=i,role='B',op='consume')
        v=act('adopt',id=i)['items'][0];assert v['head']==v['applied']
        passed.append('manual takeover did not duplicate version; stale B denied')
        blob=app.git(client.repo,'show',v['head']+':reference.json')
        assert sample not in blob and set(json.loads(blob))=={'item','write','version'}
        passed.append('Git contains only three non-secret fields')
        bak=act('backup',confirmPassword=k)['backup']
        raw=bytearray(app.base64.b64decode(bak));raw[-1]^=1
        must_fail('restore','完整性',file=app.base64.b64encode(raw).decode(),backupPassword=k)
        assert len(client.state()['items'])==1
        passed.append('altered backup rejected')
        # Reproduce the gap after Git success and before local receipt storage.
        act('stage',id=i)
        x=client.data['items'][i]
        tip=app.publish(client.repo,i,x['versions'][-1],x['head'])
        must_fail('send','引用已变化',id=i)
        v=act('check',id=i)['items'][0];assert v['head']==tip and v['pub']==3
        passed.append('recover published reference without new Git commit')
        current=client.state()
        act('lock')
        must_fail('reveal','已锁定',id=i,write=v['versions'][0]['write'])
        must_fail('open','主密码',password='wrong test')
        time.sleep(1.1)
        v=act('open',password=k)['items'][0]
        assert v['head']==tip and not any(g['active'] for g in v['assign'].values())
        assert act('reveal',id=i,write=v['versions'][0]['write'],confirmPassword=k)['value']==sample
        passed.append('lock, wrong master password, reopen, grants expired')
        z=act('restore',file=bak,backupPassword=k)
        assert len(z['items'])==2 and z['items'][1]['pub']==0 and not z['items'][1]['assign']
        passed.append('non-overwriting recovery with no stale authority')
        act('archive',id=i)
        act('delete',id=i,confirmPassword=k,confirm="Synthetic Entry")
        assert len(client.state()['items'])==1
        passed.append('archive and confirmed logical deletion')
    finally:
        client.lock()
        client.guard.stream.close()
    return passed

if __name__=='__main__':
    with tempfile.TemporaryDirectory(prefix='lc-check-') as t:
        records=trial(Path(t)/'testprofile')
    print(json.dumps({'local_synthetic_only':True,'python':sys.version.split()[0],'passed':records},ensure_ascii=False,indent=2))
