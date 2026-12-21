"""Local joint study. Reuses the original online services, finite models and PSCD.
An explicit owner action switches two local workers on one common authority.
No consensus implementation, new cryptographic primitive or delegation endpoint.
"""
from pathlib import Path
import hashlib, json, secrets, time, datetime, threading
import workbench as wb
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
import existing_models as frozen

def require(test,text):
    if not test:raise ValueError(text)

def stamp():
    return datetime.datetime.now().astimezone().isoformat(timespec='seconds')

def canonical(obj):
    return json.dumps(obj,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')

def digest(obj):return hashlib.sha256(canonical(obj)).hexdigest()

class Pair:
    """Two local execution directories. Exactly one controller is launched at a time."""
    def __init__(self,root):
        self.main=wb.Laboratory(root)
        self.secondary=None
        self.active=self.main
        self.generation=0
        self.failed=False
    @property
    def name(self):return 'E1' if self.active is self.main else 'E2'
    def start_all(self):
        return self.main.start_all()
    def client(self,identity='user',role='controller',timeout=3):
        require(not self.failed,'执行器待恢复，请结束本轮会话后重新核验。')
        worker=self.active if role=='controller' else self.main
        return worker.client(identity,role=role,timeout=timeout)
    def restart_controller(self):
        result=self.active.restart_controller()
        self.generation+=1
        return result
    def close(self):
        try:
            if self.secondary is not None:self.secondary.close()
        finally:self.main.close()
    def view(self):
        z=self.client().call('status',{})
        require(z.get('status')=='RECOVERED','当前授权权威不可用，暂停交接。')
        return z
    def _standby(self):
        if self.secondary is None:
            other=wb.Laboratory(self.main.root.parent/('standby-'+secrets.token_hex(12)))
            try:
                config=other.configs['controller']
                original=self.main.configs['controller']
                # Reuse the original authority and provider, not the other lab's empty stores.
                # The new controller keeps its own port, caller tokens and cache/working files.
                for k in ('authority_url','authority_token','provider_url','provider_token','certificate','tls_key'):
                    config[k]=original[k]
                path=other.root/'secure/controller.json'
                path.write_text(json.dumps(config,ensure_ascii=True),encoding='ascii')
                self.secondary=other
            except Exception:
                other.close()
                raise
        return self.secondary if self.active is self.main else self.main
    def switch(self,before):
        dest=self._standby()
        old=self.active;sender=self.name
        require(digest(self.view())==digest(before),'交接前授权记录发生变化。')
        oldpid=old.processes['controller'].pid
        t=time.monotonic_ns()
        old.stop('controller')
        self.generation+=1
        try:
            launched=dest.start('controller')
            after=dest.client().call('recover',{})
            require(after.get('status')=='RECOVERED' and before==after,'执行器交接前后记录不一致。')
            self.active=dest
        except Exception as problem:
            try:
                dest.stop('controller')
                old.start('controller')
                if self.view()!=before:self.failed=True
            except Exception:self.failed=True
            raise ValueError('备用执行器未通过核对。请重查原进程状态和未决请求。') from problem
        return dict(sender=sender,receiver=self.name,previous_pid=oldpid,pid=launched['pid'],
            elapsed_ms=round((time.monotonic_ns()-t)/1e6,2),version=after['version'],
            generation=self.generation,matched=True,before=digest(before),after=digest(after),
            grants=len(after['approvals']),requests=len(after['requests']),open=len(after['obligations']),
            charged=sum(g['spent'] for g in after['approvals']),reserved=sum(g['reserved'] for g in after['approvals']),
            scope='all_current_session_entries',topology='one_host_one_authority_two_workers',
            at=stamp())

def context(m,x,live):
    # Only a fixed-length digest leaves the local manager. Exclude item secret, host,
    # username, vault key, bearer handles and user-supplied descriptive text.
    latest=x['versions'][-1]
    return dict(item=x['id'],write=latest['write'],n=latest['n'],published=x['head'],
                applied=x['applied'],study=x.get('study'),approval_projection=digest(live),
                pending=[(r['rid'],r['phase'])for r in x['pending']],
                session=m.session,host=m.lab.name,generation=m.lab.generation)

def vault_readback(m):
    from vault_storage import opened
    try:
        raw=(m.place/'vault.bin').read_bytes()
        match=opened(raw,m.key,m.salt)==m.data
    except Exception:match=False
    require(match,'本地加密快照未能认证或与内存不一致，交接已暂停，请保留现场核查。')
    return hashlib.sha256(raw).hexdigest()

def prerequisites(m,x):
    vault_readback(m)
    a=x['assign'].get('A');b=x['assign'].get('B')
    require(m.lab and a and a['stop'] and a['token'] in m.runtime,'请先让甲准备本轮版本，再撤回甲。')
    require(b and m.active(b),'乙需要独立的当前批准。')
    last=x['versions'][-1]
    require(a['write']==b['write']==last['write'] and last['n']==x['pub']+1 and b['base']==x['head'],
            '须由甲准备待发布版本，并由乙取得同一次写入的独立批准。')
    require(b['limit']>=b['spent'],'乙的额度记录不一致。')
    live=m.lab.view()
    for name,g in [('A',a),('B',b)]:
        real=next((item for item in live['approvals'] if item['grant_id']==m.runtime[g['token']]['grant_id']),None)
        require(real and real['account']==x['id'] and real['caller']=='agent'+name and real['task']==name+g['token']
             and real['active']==(name=='B') and real['generation']=='v'+str(g['v'])
             and real['spent']==g['spent'] and real['limit']==g['limit'],'任务、版本或额度与在线权威不一致。')
    return live

def start_check(m,b):
    x=m.data['items'].get(b.get('id'))
    require(x and not x['archived'],'请选择有效凭据条目。')
    profile=b.get('profile')
    require(profile in ('P0','P1','P2'),'请选择私密核验档位。')
    mode=b.get('mode')
    require(mode in ('separate','shared','local'),'请选择服务条件。')
    live=prerequisites(m,x)
    # Only this approval funds the two new requests. Match the authority's admission accounting.
    grant_id=m.runtime[x['assign']['B']['token']]['grant_id']
    grant=next(g for g in live['approvals'] if g['grant_id']==grant_id)
    remaining=grant['limit']-grant['spent']-grant['reserved']
    require(not getattr(m,'in_review',None),'已有核验正在运行。')
    m.project(x,mode)
    m.record(x,'发起联合复核','本人','D2 · '+mode+' · '+profile)
    x.pop('joint',None)
    m.save()
    token=secrets.token_hex(12)
    file_digest=vault_readback(m)
    m.in_review=token
    obs=context(m,x,live)
    ticket=dict(ref=token,vault=file_digest,session=m.session,id=x['id'],mode=mode,profile=profile,
        revision=len(m.data['history']),at=stamp(),scope=digest(obs),
        model_ok=mode=='separate' and all(row.get('status')=='FEASIBLE' for row in x['study']['rows'].values()),
        remaining=remaining,
        unknown=sum(r['phase']=='UNKNOWN' and r['token']==x['assign']['A']['token'] for r in x['pending']),
        version=obs['n'],write=obs['write'],head=obs['published'],generation=m.lab.generation)
    # A correlation key for a controlled test, never an assertion of TLS origin.
    ticket['test_input']=hashlib.sha512(canonical([obs,profile,token,file_digest])).hexdigest()
    return ticket

def review(ticket):
    result={'id':ticket['ref'],'at':ticket['at'],'scope':ticket['scope'],'mode':ticket['mode'],
            'version':ticket['version'],'write':ticket['write'],'base':ticket['head'],
            'generation':ticket['generation'],'profile':ticket['profile'],'state':'BLOCKED',
            'vault_snapshot':ticket['vault'],'vault_readback':True,'execution_authorized':False,'provider_origin':'UNVERIFIED',
            'model_ok':ticket['model_ok'],'unknown':ticket['unknown']}
    result['cost']=frozen.d2_cost()
    result['allocation']=frozen.d2_item(ticket['remaining'],ticket['model_ok'])
    result['fi']=frozen.fi_review()
    if not ticket['model_ok']:
        result['reason']='此条件未证明远端停止甲且保留乙，保留本地状态，不进入交接演示。'
    elif not result['allocation']['feasible']:
        result['reason']='乙未保留足够的发布和读取额度，请核实批准。'
    elif ticket['unknown']>1:
        result['reason']='存在多笔未确认甲请求，超过本次 F1 单请求回放范围。'
    else:
        result['model']=frozen.d1_replay(ticket['unknown']==1)
        z=frozen.diagnostic(ticket['test_input'],ticket['profile'])
        result['diagnosis']=z
        if z.get('status')=='COMMITTED' and z.get('owner_match') is True and not z.get('negative'):
            result['state']='REVIEWED'
            result['reason']='受控记录核对完成。需由本人单独确认本机会话切换。'
        else:result['reason']='二方核验未建立一致结果，交接演示暂停。可重新核验。'
    return result

def accept(m,ticket,result,git_head):
    require(m.session==ticket['session'] and m.data is not None,'会话已结束，丢弃核验结果。')
    x=m.data['items'].get(ticket['id'])
    require(x and not x['archived'] and len(m.data['history'])==ticket['revision'],'核验期间记录改变，结果不再适用。')
    live=prerequisites(m,x)
    require(digest(context(m,x,live))==ticket['scope'] and git_head(m.repo,x['id'])==x['head'],
            '核验期间授权、版本或仓库发生变化，结果不再适用。')
    require(vault_readback(m)==ticket['vault'],'核验期间加密快照已变化。')
    require(result['id']==ticket['ref'] and result['scope']==ticket['scope'],'复核上下文不一致。')
    m.record(x,'联合复核 · '+result['state'],'本人',ticket['profile']+' · v'+str(ticket['version'])+' · '+ticket['ref'][:10])
    result['revision']=len(m.data['history'])
    result['live_session']=m.session
    x['joint']=result
    m.save()
    return dict(m.state(),message=result['reason'])

def handoff(m,x,b,git_head):
    j=x.get('joint') or {}
    require(j.get('state')=='REVIEWED' and b.get('ref')==j['id'],'需要该条目本轮的有效复核。')
    require(b.get('confirm') is True,'请确认交接范围。')
    require(j['allocation']['feasible'] and j['diagnosis'].get('owner_match') is True,'原检查记录不完整。')
    require(j['revision']==len(m.data['history']),'操作记录已变化，须重新复核。')
    live=prerequisites(m,x)
    require(j['scope']==digest(context(m,x,live)) and git_head(m.repo,x['id'])==x['head'],
            '当前状态与复核记录不一致。')
    j['state']='IN_PROGRESS'
    m.record(x,'本人确认交接','本人',j['id'][:10]+' · 本次会话全部条目')
    m.save()
    try:
        receipt=m.lab.switch(live)
    except Exception:
        j['state']='INTERRUPTED'
        m.record(x,'交接未确认','本人','保留原来待核事项，不重试业务请求')
        m.save()
        raise
    j['switch']=receipt
    j['state']='TRANSFERRED'
    m.record(x,'执行进程交接','本人',receipt['sender']+' → '+receipt['receiver']+' · '+receipt['after'][:12])
    m.save()

def verification_job(m,body,gate,expire,git_head):
    # The old MPC runner must not block withdrawal while it works.
    with gate:
        expire()
        require(m.data is not None and body.get('session')==m.session,'会话已锁定，请重新打开。')
        require(body.get('version')==len(m.data['history']),'页面已经过期，请刷新后重试。')
        m.last=time.monotonic()
        ticket=start_check(m,body)
    try:
        result=review(ticket)
        with gate:
            expire()
            if m.in_review==ticket['ref']:m.in_review=None
            return accept(m,ticket,result,git_head)
    finally:
        with gate:
            if getattr(m,'in_review',None)==ticket['ref']:m.in_review=None
