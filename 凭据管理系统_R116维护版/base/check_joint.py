"""Cross-component regression on a disposable, synthetic vault.
No changes to the user's vault. Full run needs the existing WSL PSCD backend.
"""
import json, sys, tempfile, threading, time
from pathlib import Path
from unittest.mock import patch
import joint, existing_models as engine
import system

def run():
    results=[]
    def ok(s,fact):
        if not fact:raise AssertionError(s)
        results.append(s)
    def fails(s,fn):
        try:fn()
        except ValueError:ok(s,True);return
        raise AssertionError(s)
    guard=threading.RLock()
    with tempfile.TemporaryDirectory(prefix="joint-test-") as tmp:
        m=system.Manager(Path(tmp)/'profile')
        try:
            z=m.api({'action':'demo'})
            i=z['items'][0]['id']
            def body(a,**kw):
                return dict(action=a,id=i,version=len(m.data['history']),session=m.session,**kw)
            def act(a,**kw):return m.api(body(a,**kw))
            def item():return m.state()['items'][0]
            def review(mode='separate',profile='P0'):
                z=joint.verification_job(m,body('jointCheck',mode=mode,profile=profile),guard,lambda:None,system.head)
                return z['items'][0]['joint']
            def transfer(j):return act('transfer',confirm=True,ref=j['id'])
            ok('FI retained certificate',engine.fi_review()['comparisons']==3194)
            ok('FI real recalculation',engine.verify_fi_sources()['count']==3194)
            ok('F4 COST1 full crosscheck',engine.d2_cost()['minima']==[None,15,10])
            ok('F1 shadow retires previous node',engine.d1_replay(False)['retired'])
            fails('no transfer on unapproved item',lambda:act('transfer',confirm=True,ref='fake'))
            act('grant',role='A',budget=4)
            act('execute',role='A',op='observe')
            act('execute',role='A',op='stage')
            act('grant',role='B',budget=1)
            fails('A must be revoked first',review)
            act('revoke',role='A')
            first=review()
            ok('D2 denies insufficient B allowance',not first['allocation']['feasible'] and first['state']=='BLOCKED')
            act('revoke',role='B')
            act('grant',role='B',budget=4)
            shared=review('shared')
            ok('shared root rejected by two solvers',not shared['model_ok'] and shared['state']=='BLOCKED')
            fails('blocked record is not permission',lambda:transfer(shared))
            with patch.object(engine,'diagnostic',return_value={'status':'ABORT'}):
                fault=review()
                ok('abort does not pass',fault['state']=='BLOCKED')
            with patch.object(engine,'diagnostic',return_value={'status':'COMMITTED','owner_match':False}):
                fail=review()
                ok('mismatched diagnostic does not pass',fail['state']=='BLOCKED')
            def during(*args):
                act('revoke',role='B')
                return dict(status='COMMITTED',owner_match=True)
            with patch.object(engine,'diagnostic',side_effect=during):
                fails('authorization changed during review',review)
            ok('revocation remains effective after stale review',not item()['assign']['B']['active'])
            act('grant',role='B',budget=4)
            current_file=m.place/'vault.bin'
            original=current_file.read_bytes()
            try:
                current_file.write_bytes(original[:-1]+bytes([original[-1]^1]))
                fails('manual encrypted snapshot change blocks joint preflight',review)
            finally:
                current_file.write_bytes(original)
            j=review(profile='P1')
            ok('P1 actual two-party profile',j['state']=='REVIEWED' and j['diagnosis']['fields']==16)
            fails('owner confirmation is mandatory',lambda:act('transfer',ref=j['id']))
            act('restart')
            fails('stale review after controller restart',lambda:transfer(j))
            j=review(profile='P2')
            ok('P2 actual two-party profile',j['state']=='REVIEWED' and j['diagnosis']['fields']==8)
            standby=m.lab._standby()
            with patch.object(standby,'start',side_effect=RuntimeError('disposable standby failure')):
                fails('failed worker start',lambda:transfer(j))
            ok('previous worker recovered after failed handoff',m.lab.name=='E1' and m.lab.view()['status']=='RECOVERED')
            fails('failed review cannot be reused',lambda:transfer(j))
            j=review(profile='P0')
            ok('P0 actual two-party profile',j['state']=='REVIEWED' and j['diagnosis']['fields']==17 and j['diagnosis']['public_status_hidden'])
            fails('wrong evidence identifier refused',lambda:act('transfer',confirm=True,ref='wrong'))
            before=m.lab.view()
            new=transfer(j);receipt=item()['joint']['switch']
            ok('E1 to E2 with one live controller',new['worker']=='E2' and m.lab.main.processes['controller'].poll() is not None and
                m.lab.active.processes['controller'].poll() is None and receipt['previous_pid']!=receipt['pid'])
            ok('preserved complete authority projection',before==m.lab.view() and receipt['before']==receipt['after'])
            fails('handoff cannot be repeated',lambda:transfer(j))
            ok('post-switch A rejected', '未放行' in act('execute',role='A',op='publish')['message'])
            act('settle',rid=item()['pending'][0]['rid'])
            ok('late A result isolated after transfer',item()['pending'][0]['phase']=='QUARANTINED')
            act('execute',role='B',op='publish');act('execute',role='B',op='consume')
            end=item()['joint']
            ok('B published and consumer read same reference',end['state']=='READ_CONFIRMED' and
                 end['consumption']['commit']==end['publication']['commit']==item()['applied'])
            ok('vault read-back bound to study',end['vault_readback'] and len(end['vault_snapshot'])==64)
            ok('B charged twice',item()['assign']['B']['spent']==2)
            ok('no exposed secret or handle',not any(k in json.dumps(m.state())for k in ['synthetic_ref_','handle_',m.data['items'][i]['versions'][-1]['value'],'private_material','private_input_sha256','field_output']))
            for role in ('A','B'):
                if item()['assign'][role]['active']:act('revoke',role=role)
            act('grant',role='A',budget=2);act('execute',role='A',op='stage')
            act('grant',role='B',budget=2);act('revoke',role='A')
            j2=review()
            transfer(j2)
            ok('return to E1 without double activation',m.lab.name=='E1' and m.lab.secondary.processes['controller'].poll() is not None)
            act('send');act('adopt')
            j2=item()['joint']
            ok('owner takes over with separate attribution',j2['state']=='READ_CONFIRMED' and j2['publication']['actor']=='本人')
            probe=engine.diagnostic('0'*128,'P1',negative=True)
            ok('real negative fixture is committed but not matched',probe['status']=='COMMITTED' and probe['owner_match']==False)
            return dict(scope='local synthetic integration, no physical fault independence',passed=results,
                        first=end,second=j2,negative=probe)
        finally:
            m.lock();m.guard.stream.close()
if __name__=='__main__':
    r=run()
    print(json.dumps(r,ensure_ascii=False,indent=2))
