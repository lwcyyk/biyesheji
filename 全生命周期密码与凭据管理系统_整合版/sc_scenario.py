"""SC1/SC2/SC3 controlled local experiment. Fixed synthetic resources only."""
from pathlib import Path
import sys,hashlib,secrets,tempfile,json,time,datetime,sqlite3,subprocess,os
import system
from sc_services import Resources,Realm,USER,need,DOCUMENT,local_request
from sc_contract import plan,observed_path
from local_inference import Inference
from existing_models import diagnostic
ROOT=Path(__file__).resolve().parent
APPROVALS=('browser_login','inspect_scopes','read_doc','local_model','write_note','rotate','switch_B','withdraw_A','cleanup')
def stamp():return datetime.datetime.now().astimezone().isoformat(timespec='seconds')
def hd(s):return hashlib.sha256(s.encode()).hexdigest()
def run(approvals,notify=lambda label:None,*,test_order=None):
    need(isinstance(approvals,list) and len(approvals)==len(APPROVALS) and set(approvals)==set(APPROVALS),'MISSING_CONSENT')
    out=dict(started=stamp(),source='isolated local deployment',authorization=list(APPROVALS),checks=[],status='RUNNING',endpoints='https://127.0.0.1 only')
    def verify(key,decision):
        out['checks'].append({'id':key,'pass':bool(decision)})
        need(decision,key)
    def mark(text):
        notify(text);out.setdefault('stages',[]).append({'stage':text,'at':stamp()})
    with tempfile.TemporaryDirectory(prefix='credential-scenarios-')as tmp:
        root=Path(tmp);system.protect_directory(root)
        m=system.Manager(root/'test-vault');r=None;h=None
        try:
            mark('核对测试范围与 AB3 证书')
            gate=subprocess.run([sys.executable,'-B',str(ROOT/'ab3/check_scope.py')],cwd=ROOT,capture_output=True,
                   creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0),timeout=40)
            verify('AB3_scope_negative_and_positive',gate.returncode==0 and json.loads(gate.stdout)['current']=='INVALID')
            m.fresh('create',secrets.token_urlsafe(28))
            r=Realm(root);h=Resources(r,root)
            def store(name,site,kind,v,client=""):
                x=m.add(dict(name=name,site=site,kind=kind,clientId=client,account=USER,secret=v))
                m.save()
                return x
            def current(x):
                # Authenticate the actual vault before use. No model receives the credential.
                system.joint.vault_readback(m)
                return x['versions'][-1]['value']
            pw=store('受控资料站口令','documents.test','密码',h.pw)
            login=store('受控授权站口令','issuer.test','密码',r.password)
            mark('启动隔离的 Keycloak 26.8.1')
            r.start(h.docs)
            out['issuer']={'type':'Keycloak 26.8.1','https':True,'pkce':'S256','direct_grants':False,'redirect':'fixed local callback','scopes':r.permissions}
            mark('通过隔离浏览器核对网站账户与 OAuth 授权')
            cookie=h.sign_in(current(pw))
            verify('website_password_cookie_account',h.check(cookie))
            verify('callback_wrong_state_rejected',local_request(h.docs+'/cb?state=unmatched',r.cert).status_code==400)
            r.oidc('publisher',h,current(login))
            rt=store('甲刷新令牌','issuer.test','令牌',r.sessions['publisher'][1],'publisher')
            verify('issuer_account_scope_pkce',r.sub and current(rt)==r.sessions['publisher'][1])
            verify('refresh_rotation_old_inactive',r.refresh('publisher'))
            m.send(rt,'本人')
            m.stage(rt,'本人',r.sessions['publisher'][1]);m.save();m.send(rt,'本人')
            verify('new_refresh_in_encrypted_vault',current(rt)==r.sessions['publisher'][1] and rt['pub']==2)
            # Reuse the original authority to bind role, request id, operation and remaining quota.
            lab=m.backend();owner=lab.client()
            grants={}
            for role,ops,count in [('A',['read_doc','write_note'],2),('B',['read_update'],3)]:
                g=owner.call('grant',dict(approval_op='sc_'+role,caller='agent'+role,task='sc'+role,account=pw['id'],
                    audience='documents_notes_local',generation='rev3',operations=ops,budget=count,material='synthetic_ref_'+pw['id']))
                verify('independent_approval_'+role,g.get('status')=='GRANTED');grants[role]=g
            def auth(role,operation,rid):
                req=dict(rid=rid,handle=grants[role]['handle'],task='sc'+role,account=pw['id'],audience='documents_notes_local',
                    generation='rev3',operation=operation,payload={'value':3})
                return lab.client('agent'+role).call('call',req)['status']
            mark('SC1 · 本地模型提出任务，受控读取并写入摘要')
            model=Inference()
            intent_a=model.select('Create a summary of document DOC-17.')
            intent_b=model.select('Check for updates to document DOC-17.')
            verify('model_role_A',intent_a=='SUMMARY')
            verify('model_role_B',intent_b=='UPDATES')
            verify('forbidden_tool_B_denied',auth('B','write_note','B_wrong')=='REJECTED')
            verify('document_grant',auth('A','read_doc','A_read')=='RESULT_AVAILABLE')
            doc=h.call('doc','publisher',cookie)
            verify('fixed_document_account_rev',doc.status_code==200 and doc.json()==dict(revision=3,id='DOC-17',body=DOCUMENT,account=USER))
            summary=model.brief(doc.json()['body'])
            # A public synthetic fixture. Preserve model output verbatim and require the correct maintenance time.
            verify('summary_fields',0<len(summary)<=180 and '12月20日' in summary and '20时' in summary and '21时' in summary and '维护' in summary and '2026年' in summary and '资料服务' in summary)
            out['model']={'weights_sha256':model.sha,'id':'Qwen2.5-0.5B-Instruct/ONNX-q4','provider':'CPU','intents':[intent_a,intent_b],'text':summary,'source_sha256':hd(DOCUMENT)}
            verify('note_grant',auth('A','write_note','A_write')=='RESULT_AVAILABLE')
            rid=secrets.token_hex(16)
            written=h.call('notes','publisher',summary=summary,rid=rid)
            verify('one_creation_response',written.status_code==201)
            verify('same_id_repeat_at_controller',auth('A','write_note','A_write')=='DUPLICATE')
            verify('B_shared_path_before',auth('B','read_update','B_before')=='RESULT_AVAILABLE' and h.call('updates','publisher').status_code==200)
            mark('SC2 · 检查共享范围，申请并核对乙的替代授权')
            m.project(pw,'shared')
            verify('shared_blocks_remote_stop',all(a['status']=='IMPOSSIBLE' for a in pw['study']['rows'].values()))
            m.save()
            planned=plan()
            verify('verified_observation_policy',planned['evaluation']['policy_check']=='ACCEPTED' and planned['result']['policy']['action']=='probe:z_native')
            r.oidc('reader',h,current(login))
            reader=store('乙独立刷新令牌','issuer.test','令牌',r.sessions['reader'][1],'reader')
            verify('protected_B_credential',current(reader)==r.sessions['reader'][1])
            names=secrets.SystemRandom().sample(['publisher','reader'],2) if test_order is None else list(test_order)
            need(sorted(names)==['publisher','reader'],'UNREGISTERED_ORDER')
            slots=dict(zip(('x','y'),names))
            picked=observed_path(planned,slots,r)
            verify('selected_distinct_reader',picked['selected']=='reader')
            m.project(pw,'separate');m.save()
            verify('alternative_feasible',all(a['status']=='FEASIBLE' for a in pw['study']['rows'].values()))
            out['planning']=dict(branch=picked,source_digest=planned['source_digest'],account_match=True,probe='two separately approved introspections',initial='shared publisher',model_cost_only=planned['evaluation']['C_Q'])
            cid=picked['selected']
            verify('B_verified_before_cut',auth('B','read_update','B_switch')=='RESULT_AVAILABLE' and h.call('updates',cid).status_code==200)
            limits=[g for g in lab.view()['approvals'] if g['caller']=='agentB']
            verify('one_update_request_still_authorized',len(limits)==1 and limits[0]['active'] and limits[0]['limit']-limits[0]['spent']-limits[0]['reserved']>=1)
            mark('受控诊断 · 两方 MASCOT 核验脱敏上下文')
            context=dict(document='DOC-17@rev3',target='NB-7',source=hd(DOCUMENT),summary=hd(summary),contract=picked,
                         note=rid,agentB='UPD-17',authority_version=lab.view()['version'])
            diag=diagnostic(hashlib.sha512(system.joint.canonical(context)).hexdigest(),'P0')
            out['pscd']=diag
            verify('P0_local_context_only',diag['status']=='COMMITTED' and diag.get('owner_match') is True and diag['public_status_hidden'])
            mark('SC3 · 撤回甲，核对服务端状态与乙的独立读取')
            before=time.perf_counter()
            ack=owner.call('revoke',dict(grant_id=grants['A']['grant_id'],revoke_op='stop_sc_A'))
            verify('A_local_revoked',ack['status']=='LOCAL_REVOKE_COMMITTED')
            old_view=lab.view()
            out['handoff']=lab.switch(old_view)
            owner=lab.client()
            verify('D1_sequential_local_worker_switch',out['handoff']['previous_pid']!=out['handoff']['pid'] and lab.name=='E2')
            verify('authoritative_view_preserved',old_view==lab.view() and out['handoff']['matched'])
            rejected=lab.client('agentA').call('call',dict(rid='A_after',handle=grants['A']['handle'],task='scA',account=pw['id'],
                audience='documents_notes_local',generation='rev3',operation='read_doc',payload={'value':3}))
            verify('new_A_request_rejected',rejected['status']=='REJECTED' and rejected.get('reason')=='APPROVAL_INACTIVE_OR_OPERATION_DENIED')
            facts=r.retire('publisher')
            verify('A_both_inactive_at_issuer',all(facts.values()))
            verify('website_session_terminated',h.sign_out(cookie))
            old_access=h.call('updates','publisher')
            verify('controlled_old_access_denied',old_access.status_code==401)
            ctime=time.perf_counter()
            verify('B_admitted_after_stop',auth('B','read_update','B_after')=='RESULT_AVAILABLE')
            result=h.call('updates',cid)
            verify('B_after_stop_same_resource',result.status_code==200 and result.json()==dict(revision=3,id='UPD-17',account=USER))
            tB=time.perf_counter()
            verify('single_persisted_note',h.facts()==[(rid,summary,USER)])
            verify('one_note_request',sum(k['route']=='/notes/NB-7'for k in h.events)==1)
            verify('no_new_document_request',sum(k['route']=='/doc/DOC-17/rev3'for k in h.events)==1)
            out['observed']={'A_cut_and_checks_ms':round((ctime-before)*1000,2),'B_update_response_from_cut_request_ms':round((tB-before)*1000,2),'consumer':'status read only','A_access_inactive':True,'A_refresh_inactive':True,'A_old_access_http':old_access.status_code,'B_update_http':result.status_code,'notes':len(h.facts()),'SC1_note_digest':hd(summary),'closure_scope':'issuer introspection, local test session and test resource at observation time'}
            verify('reader_cleanup',all(r.retire('reader').values()))
            verify('reader_local_stop',owner.call('revoke',dict(grant_id=grants['B']['grant_id'],revoke_op='stop_sc_B'))['status']=='LOCAL_REVOKE_COMMITTED')
            out.update(status='PASS',service_events=[i for i in h.events if i['route'] in ('/login','/logged-in','/logout','/cb','/notes/NB-7','/updates/UPD-17','/doc/DOC-17/rev3')])
        except Exception as err:
            code=str(err)
            out.update(status='INCOMPLETE',failed_at=out['stages'][-1]['stage'] if out.get('stages')else 'startup',error=code if code.isupper() and code.replace('_','').isalnum() and len(code)<53 else type(err).__name__)
        finally:
            if h:h.close()
            if r:r.close()
            m.lock();m.guard.stream.close()
    out.update(finished=stamp(),cleaned=True)
    return out
if __name__=='__main__':
    need(sys.argv[1:]==['--synthetic-only'],'ONLY_LOCAL_FIXTURES')
    result=run(list(APPROVALS),lambda s:print(s,file=sys.stderr,flush=True))
    print(json.dumps(result,indent=2,ensure_ascii=False))
    sys.exit(0 if result['status']=='PASS'else 1)
