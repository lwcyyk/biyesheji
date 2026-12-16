"""Existing TLS and existing synthetic record entry, no service actions based on decoder output."""
from pathlib import Path
import hashlib,json,sys,time
P=Path(__file__).resolve().parent
A=P.parents[1]/'全生命周期密码与凭据管理系统_整合版'
sys.path[:0]=[str(P.parent/'live'),str(A)]
import existing_models
from collect import backend,worlds,sha,now
assert __debug__
def snapshot(api,meta,epoch):
    api.h.close()  # discard any pooled connection after previous request
    ok,result=api.ask('read','z')
    return dict(received=now(),epoch=epoch,verified_origin=meta['origin'],test_certificate_sha256=meta['fingerprint'],query=result['request'],response=result['response'],body_hash=result['response_sha256'],state=ok)
def invoke(case,item,out,negative=False):
    digest=hashlib.sha512(json.dumps(item,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    t=time.monotonic()
    reply=existing_models.diagnostic(digest,'P0',negative)
    rec=dict(case=case,source=item,digest=digest,result=reply,seconds=time.monotonic()-t)
    print(json.dumps(rec,separators=(',',':')),file=out,flush=True)
    print(case,reply.get('status'),reply.get('owner_match'),flush=True)
    assert reply['status']=='COMMITTED' and reply['parties']==reply['successful_parties']==2 and reply['public_status_hidden']
    assert reply['owner_match']==(not negative)
if __name__=='__main__':
    name=sys.argv[1]
    with (P/name).open('x',encoding='utf8') as out,backend('opa') as (api,meta):
        api.update('place','-',next(worlds('F')))
        api.update('grant','z',None)
        old=snapshot(api,meta,1)
        assert old['state'] is True
        invoke('current_before',old,out)
        api.update('cut','z',None)
        new=snapshot(api,meta,2)
        assert new['state'] is False
        invoke('current_after',new,out)
        invoke('historical_after',old,out)
        invoke('bad_tag',new,out,True)
