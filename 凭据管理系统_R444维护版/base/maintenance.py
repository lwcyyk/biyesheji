"""Local application glue. Existing authority and planner engines remain unmodified."""
import os, sys, json, base64, hashlib, hmac, secrets, datetime as dt
import tempfile, subprocess, re, time, shutil, threading, webbrowser, argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidTag
import workbench as wb
import joint
import existing_models
from auth_lifecycle.online_state.services import SingleActive
from auth_lifecycle.online_state.lab import protect_directory

HERE=Path(__file__).resolve().parent
from vault_storage import new_keys,derive,seal,unseal,confirm as reauth,opened
TTL=600
GIT=shutil.which("git")
def now():return dt.datetime.now().astimezone().isoformat(timespec='seconds')
def uid():return secrets.token_hex(12)
def make_password(n=26):
    need(12<=n<=96,'生成长度仅支持 12 至 96。')
    groups=['abcdefghijkmnopqrstuvwxyz','ABCDEFGHJKLMNPQRSTUVWXYZ','23456789','!@#$+-_']
    alphabet=''.join(groups)
    while True:
        x=''.join(secrets.choice(alphabet)for _ in range(n))
        if all(any(c in g for c in x)for g in groups):return x
def need(test,msg):
    if not test:raise ValueError(msg)
def atomic(file,raw):
    f=file.with_name('.pending-'+uid())
    try:
        with f.open("xb") as z:
            z.write(raw);z.flush();os.fsync(z.fileno())
        os.replace(f,file)
    finally:
        f.unlink(missing_ok=True)

# One ordinary, private bare Git repository. Its commits contain references only.
def git(repo,*args,data=None,empty_ok=False):
    need(GIT,'未找到 Git，请先安装 Git for Windows。')
    env={k:v for k,v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1",GIT_CONFIG_GLOBAL=os.devnull,GIT_TERMINAL_PROMPT="0",
        GIT_AUTHOR_NAME='Local Vault',GIT_AUTHOR_EMAIL='vault@localhost',
        GIT_COMMITTER_NAME='Local Vault',GIT_COMMITTER_EMAIL='vault@localhost')
    cmd=[GIT,'--no-pager','-c','core.hooksPath='+os.devnull,'-c','commit.gpgSign=false','--git-dir='+str(repo),*args]
    x=subprocess.run(cmd,input=data,capture_output=True,env=env,cwd=repo.parent,timeout=12,
        creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    if empty_ok and x.returncode==1:return ''
    need(x.returncode==0,'本机 Git 操作失败或引用已改变，请检查本地仓库。')
    return x.stdout.decode('utf8').strip()
def ref(i):return 'refs/heads/item-'+i
def head(repo,i):return git(repo,'rev-parse','--verify','--quiet',ref(i),empty_ok=True)
def publish(repo,i,v,previous):
    need(head(repo,i)==previous,'引用已变化，请先核对当前版本。')
    payload={'item':i,'version':v['n'],'write':v['write']}
    blob=git(repo,'hash-object','-w','--stdin',data=json.dumps(payload,sort_keys=True).encode())
    tree=git(repo,'mktree',data=('100644 blob '+blob+'\treference.json\n').encode())
    commit=git(repo,'commit-tree',tree,*(['-p',previous] if previous else []),'-m','Publish v'+str(v['n']))
    git(repo,'update-ref',ref(i),commit,previous or '0'*len(commit))
    return commit

class Manager:
    def __init__(self,root):
        self.root=root;self.path=root/'vault.bin'
        if not root.exists():
            root.mkdir(parents=True);protect_directory(root)
        self.guard=SingleActive(root/'instance.lock')
        self.temp=None;self.lab=None;self.data=None;self.key=None;self.salt=None
        self.mode='locked';self.session=None;self.runtime={};self.last=0;self.fail_until=0;self.failed=0
    def lock(self):
        self.data=self.session=self.key=self.salt=None;self.mode='locked'
        self.runtime.clear()
        self.in_review=None
        try:
            if self.lab:self.lab.close()
        finally:
            self.lab=None
            if self.temp:
                self.temp.cleanup();self.temp=None
    def fresh(self,kind,pw):
        need(self.data is None,'请先锁定当前会话。')
        if kind=='demo':
            self.temp=tempfile.TemporaryDirectory(prefix="lc-trial-")
            self.place=Path(self.temp.name)
            self.salt=secrets.token_bytes(16);self.key=new_keys(secrets.token_bytes(32),self.salt)
            self.data={'items':{},'history':[]}
        else:
            self.place=self.root
            if kind=='open':
                need(self.path.is_file(),'尚未创建本地库。')
                need(time.monotonic()>=self.fail_until,'请稍后重试。')
                try:self.data,self.key,self.salt=unseal(self.path.read_bytes(),pw)
                except ValueError:
                    self.failed+=1;self.fail_until=time.monotonic()+min(10,self.failed);raise
                self.failed=0
            else:
                need(not self.path.exists(),'本地库已存在。')
                need(isinstance(pw,str) and len(pw)>=12 and pw.strip(),'主密码至少 12 个字符。')
                self.salt=secrets.token_bytes(16);self.key=new_keys(derive(pw,self.salt),self.salt)
                self.data={'items':{},'history':[]}
        self.repo=self.place/'references.git'
        self.session=uid();self.mode='demo' if kind=='demo' else 'local';self.last=time.monotonic()
        try:
            if not self.repo.exists():
                need(not self.data['items'],'缺少原 Git 引用库。请先找回原数据目录或使用备份。')
                git(self.repo,'init','--bare','--quiet')
            if kind=='demo':
                for name,account,typ,site in [('项目发布服务','release-bot','API 密钥','deploy.example.test'),
                        ('团队知识库','researcher','密码','wiki.example.test'),
                        ('实验数据服务','lab-reader','令牌','data.example.test')]:
                    x=self.add(dict(name=name,account=account,kind=typ,site=site))
                    self.send(x,'本人');self.consume(x,'本人')
            if kind=='open' and self.path.read_bytes().startswith(b'LCVAULT1'):
                oldfile=self.root/('pre-v2-'+uid()+'.lcv')
                atomic(oldfile,self.path.read_bytes())
                self.record(None,'升级到 V2 加密格式','本人','已保留加密旧版副本')
            self.record(None,'打开示例库' if kind=='demo' else '解锁本地库','本人')
            self.save()
        except Exception:self.lock();raise
    def save(self):
        try:atomic(self.place/'vault.bin',seal(self.data,self.key,self.salt))
        except Exception:
            self.lock()
            raise
    def record(self,x,op,actor,detail=''):
        self.data['history'].append(dict(at=now(),item=x['id'] if x else '',action=op,actor=actor,detail=detail))
    def add(self,b):
        def field(k,m):
            v=b.get(k,'')
            need(isinstance(v,str) and v.strip() and len(v)<=m,'请完整填写名称、账户和服务标识。')
            return v.strip()
        i=uid();kind=field('kind',16)
        need(kind in ('密码','API 密钥','令牌'),'凭据类型不支持。')
        site=field('site',120)
        need('://' not in site and not any(q in site for q in ['?','#','@','/','\\']),'请输入域名或服务名，不含路径与参数。')
        name=field('name',64);account=field('account',90)
        client=b.get('clientId','')
        need(isinstance(client,str) and len(client)<=80,'客户端标识过长。')
        client=client.strip()
        if not b.get('importCopy') and any(row['site'].casefold()==site.casefold() and row['account']==account and row['kind']==kind and row.get('clientId','')==client and not row['archived'] for row in self.data['items'].values()):
            raise ValueError('已有同服务、账户及类型的条目，请在原条目更新或先归档。')
        secret=b.get('secret','') or make_password()
        need(isinstance(secret,str) and 1<=len(secret)<=1024,'凭据长度应在 1 到 1024 字符之间。')
        x=dict(id=i,name=name,clientId=client,site=site,account=account,kind=kind,archived=False,versions=[],head='',applied='',pub=0,assign={},pending=[],created=now())
        self.data['items'][i]=x
        self.stage(x,'本人',secret);return x
    def stage(self,x,actor,secret=None):
        need(len(x['versions'])==x['pub'],'已有待发布版本，先处理它。')
        n=x['pub']+1
        v=dict(n=n,write=uid(),value=secret or make_password(),by=actor,at=now())
        x['versions'].append(v);self.record(x,'保存新版本',actor,'v'+str(n)+' · '+v['write'][:10])
    def _note_approval(self,x,j,receipt):
        # Audit only. A new grant replaces the assignment and has a later event.
        if receipt['actor']!='智能体乙':return
        index=x['assign'].get('B',{}).get('approval_event')
        review=j.get('revision')
        history=self.data['history']
        if not (type(index) is int and type(review) is int and
                0<index<=len(history) and 0<review<=len(history) and index!=review):return
        grant_event=history[index-1]
        reviewed_event=history[review-1]
        if (grant_event.get('item')==reviewed_event.get('item')==x['id']
                and grant_event.get('action')=='批准任务乙'
                and reviewed_event.get('action')=='联合复核 · REVIEWED'):
            receipt['usedReviewedApproval']=index<review
    def send(self,x,actor):
        need(len(x['versions'])>x['pub'],'当前没有待发布版本。')
        v=x['versions'][-1]
        # A durable draft exists before an independent repository change.
        self.save()
        x['head']=publish(self.repo,x['id'],v,x['head'])
        j=x.get('joint')
        if (j and j['state']=='TRANSFERRED' and j['write']==v['write']
                and self.lab and j.get('live_session')==self.session and j['switch']['generation']==self.lab.generation):
            j['publication']={'actor':actor,'commit':x['head'],'at':now(),'worker':self.lab.name}
            self._note_approval(x,j,j['publication'])
        x['pub']=v['n'];self.record(x,'发布非秘密引用',actor,'v%d · %s'%(v['n'],x['head'][:10]))
        self.save()
    def consume(self,x,actor):
        need(x['pub']>0,'请先发布版本引用。')
        v=x['versions'][x['pub']-1]
        need(head(self.repo,x['id'])==x['head'],'外部引用已变化，请核对。')
        # Only a local trusted child, never an agent or an external site.
        nonce=secrets.token_hex(16)
        data=dict(secret=v['value'],nonce=nonce,commit=x['head'],item=x['id'],version=v['n'],write=v['write'])
        proc=subprocess.run([sys.executable,'-I','-B',str(HERE/'local_reader.py'),str(self.repo),GIT],
          input=json.dumps(data).encode(),capture_output=True,timeout=12,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        need(proc.returncode==0 and hmac.compare_digest(proc.stdout.strip(),hmac.digest(v['value'].encode(),nonce.encode(),'sha256').hex().encode()),
             '测试进程未确认此版本。')
        x['applied']=x['head']
        j=x.get('joint')
        if (j and j.get('publication',{}).get('commit')==x['head'] and self.lab
                and j.get('live_session')==self.session and j['switch']['generation']==self.lab.generation and not j.get('consumption')):
            j['consumption']={'actor':actor,'commit':x['head'],'at':now(),'worker':self.lab.name}
            self._note_approval(x,j,j['consumption'])
            j['state']='READ_CONFIRMED'
        self.record(x,'本机测试应用已读取',actor,'v%d · %s'%(v['n'],x['head'][:10]))
    def check_head(self,x):
        tip=head(self.repo,x['id'])
        if tip==x['head']:return '当前记录与 Git 一致'
        need(tip and len(x['versions'])>x['pub'],'引用分支不一致，请保留现场核对。')
        v=x['versions'][-1]
        found=json.loads(git(self.repo,'show',tip+':reference.json'))
        parents=git(self.repo,'show','-s','--format=%P',tip)
        need(parents==x['head'] and found=={'item':x['id'],'version':v['n'],'write':v['write']},'写入来源不一致，暂缓接管。')
        x['pub']=v['n'];x['head']=tip
        self.record(x,'核对并认领已发布引用','本人',tip[:10])
        return '已核对原发布记录'

    def backend(self):
        if self.lab is None:
            if not self.temp:self.temp=tempfile.TemporaryDirectory(prefix="lc-session-")
            self.lab=joint.Pair(Path(self.temp.name)/('agents-'+uid()))
            try:self.lab.start_all()
            except Exception:
                self.lab.close();self.lab=None;raise
        return self.lab
    def grant(self,x,role,budget,duration=10):
        need(type(duration)==int and 1<=duration<=60,"有效期应为 1 到 60 分钟。")
        old=x['assign'].get(role)
        need(not old or not self.active(old),'同一角色已有授权，请先撤回。')
        n=len(x['versions'])
        if role=='A':need(n==x['pub'],'请先处理已保存的待发布版本。')
        if role=='B':need(n>0,'条目没有可用版本。')
        need(type(budget)==int and 1<=budget<=8,'次数限额为 1 至 8。')
        token=uid()
        ops=['stage','publish','observe'] if role=='A' else ['publish','consume']
        v=n+1 if role=='A' else n
        payload=dict(approval_op='approve_'+token,caller='agent'+role,task=role+token,account=x['id'],audience='local_project',generation='v'+str(v),
            operations=ops,budget=budget,material='synthetic_ref_'+x['id']+'_'+token)
        res=self.backend().client().call('grant',payload)
        need(res.get('status')=='GRANTED','原控制器没有签发该批准。')
        self.runtime[token]={**res,'deadline':time.monotonic()+60*duration}
        x['assign'][role]=dict(token=token,v=v,role=role,write=None if role=='A' else x['versions'][-1]['write'],base=x['head'],limit=budget,spent=0,stop=False,until=(dt.datetime.now().astimezone()+dt.timedelta(minutes=duration)).isoformat(timespec='seconds'))
        self.record(x,'批准任务'+('甲' if role=='A' else '乙'),'本人','仅 v%d · %d 次 · 本次解锁有效'%(v,budget))
        if role=='B':x['assign'][role]['approval_event']=len(self.data['history'])
    def active(self,g):return not g['stop'] and g['token'] in self.runtime
    def expire_roles(self):
        if not self.data:return
        for x in self.data['items'].values():
            for role,g in x.get('assign',{}).items():
                if self.active(g) and time.monotonic()>=self.runtime[g['token']]['deadline']:
                    try:
                        self.revoke(x,role)
                        g['expired']=True
                        self.record(x,'委托到期','本人','代次 v'+str(g['v'])+' · 本地停止')
                        self.save()
                    except Exception:
                        self.lock()
                        raise ValueError('委托到期，授权服务不可用，已锁定本轮。')
    def revoke(self,x,role):
        g=x['assign'].get(role)
        need(g and self.active(g),'当前没有有效授权。')
        res=self.lab.client().call("revoke",dict(grant_id=self.runtime[g['token']]['grant_id'],revoke_op='revoke_'+g['token']))
        need(res.get('status')=='LOCAL_REVOKE_COMMITTED','撤回结果未确认，请锁定会话并核查。')
        g['stop']=True
        self.record(x,'撤回任务'+('甲' if role=='A' else '乙'),'本人','本地撤回已提交 · '+g['token'][:8])
    def execute(self,x,role,op):
        g=x['assign'].get(role)
        need(g and g['token'] in self.runtime,'该任务尚未获批或会话已结束。')
        actor='智能体甲' if role=='A' else '智能体乙'
        need(op in (['stage','publish','observe'] if role=='A' else ['publish','consume']),'操作超出授权范围。')
        if not g['stop']:
            if op=='stage':
                need(len(x['versions'])==x['pub']==g['v']-1 and not g['write'] and x['head']==g['base'],'原计划已过期，请重新确认。')
            if op=='publish':
                need(g['write'] and x['versions'][-1]['write']==g['write'] and x['head']==g['base'] and x['pub']+1==g['v'],'目标版本或发布前态有变化，请重新确认。')
            if op=='consume':
                need(g['v']==x['pub'] and x['versions'][g['v']-1]['write']==g['write'],'乙只获准读取指定的已发布版本，请核对。')
        rid=role+uid()
        body=dict(rid=rid,handle=self.runtime[g['token']]['handle'],task=role+g['token'],account=x['id'],audience='local_project',
            generation='v'+str(g['v']),operation=op,payload={'value':g['v']})
        lab=self.backend()
        if op=='observe':
            fixture=lab.client('fixture','provider')
            need(fixture.call('hold',{'enabled':True}).get('status')=='CONFIGURED','无法暂扣模拟回执。')
            try:z=lab.client('agent'+role).call('call',body)
            finally:
                if fixture.call('hold',{'enabled':False}).get('status')!='CONFIGURED':
                    self.lock();raise ValueError('测试状态异常，已锁定。')
        else:z=lab.client('agent'+role).call('call',body)
        status=z.get('status')
        view=lab.client().call('status',{})
        current=next((k for k in view.get('approvals',[]) if k['task']==body['task']),None)
        if current:g['spent']=current['spent']
        self.record(x,'控制器 · '+dict(stage='准备',publish='发布',observe='模拟回执',consume='采用')[op],actor,rid[:9]+' · '+str(status))
        if status=='UNKNOWN':
            x['pending'].append({'rid':rid,'role':role,'token':g['token'],'phase':'UNKNOWN','op':op})
            self.save()
            return '已登记待核事项，未自动重试'
        if status!='RESULT_AVAILABLE' or g['stop'] or not current or not current['active']:
            self.save()
            # Report only what this controller reply establishes about this request.
            if status=='QUARANTINED' and z.get('release_version') is not None:
                return '控制器已放行，返回结果已隔离，本地操作未执行。'
            if status=='RECORDED' and z.get('phase')=='CANCELLED' and z.get('release_version') is None and z.get('send') is False:
                return '排队请求已取消，控制器未放行。'
            if status=='REJECTED':
                return '控制器未放行 · '+str(z.get('reason') or status)
            if status=='RESULT_AVAILABLE':
                return '已收到结果，当前授权状态尚待确认，本地操作未执行。'
            return '本地操作未执行，请核对放行记录和服务结果。'
        self.save()
        try:
            if op=='stage':
                self.stage(x,actor)
                g['write']=x['versions'][-1]['write']
            if op=='publish':self.send(x,actor)
            if op=='consume':self.consume(x,actor)
        except Exception:
            # A failed save already locked the vault and cleared its history in memory.
            if self.data is None:
                raise
            self.record(x,'本地操作需核查',actor,'请求 '+rid[:9]+' · 未自动重试')
            self.save();raise
        return '操作已完成，记录已更新'
    def settle(self,x,rid):
        r=next((t for t in x['pending'] if t['rid']==rid),None)
        need(r and r['phase']=='UNKNOWN' and r['token'] in self.runtime,'缺少当前会话的原尝试，请保留待核记录。')
        z=self.lab.client().call('deliver',{'rid':rid})
        if z['status'] in ('QUARANTINED','RESULT_AVAILABLE'):
            r['phase']=z['status']
        elif z['status']=='RESULT_DUPLICATE' and z.get('phase')=='QUARANTINED':
            # A late result may already have been recorded before this lookup.
            origin=z.get('origin')
            grant_id=self.runtime[r['token']].get('grant_id')
            if (isinstance(origin,dict) and grant_id and z.get('rid')==rid
                    and origin.get('grant_id')==grant_id and origin.get('account')==x['id']
                    and origin.get('caller')=='agent'+r['role']
                    and origin.get('task')==r['role']+r['token']
                    and origin.get('audience')=='local_project'):
                r['phase']='QUARANTINED'
        self.record(x,'核对原回执','本人',rid[:9]+' · 本地阶段='+r['phase']+' · '+z['status'])
        return '查询完成 · '+r['phase']
    def project(self,x,mode):
        # Read-only "what if" uses the old finite B input and both old solvers.
        need(mode in ('shared','separate','local'),'未知的服务条件。')
        spec=wb.read(wb.FILES['shared_root_conflict'])
        for rows in (spec['tasks'],spec['credentials']):
            for row in rows.values():row['account']=x['id']
        if mode=='separate':
            import copy
            src=spec['revocations']['account_root']
            spec['revocations']={}
            for alias in ['a','b']:
                root=copy.deepcopy(src)
                root['affects']=['token_bundle_'+alias]
                root['evidence']='synthetic-fixture:per_'+alias
                root['revoke']['interface']='revoke_'+alias
                spec['revocations']['unit_'+alias]=root
        if mode=='local':
            spec['scenarios']['stop']={'local':['a'],'remote':[],'preserve':['b']}
        with tempfile.TemporaryDirectory(prefix='lc-plan-') as tmp:
            file=Path(tmp)/'model.json'
            file.write_text(json.dumps(spec,sort_keys=True),encoding='utf-8')
            results={}
            for k in ['B','reference']:
                row=wb.offline('b_cli.py','solve',file,'--engine',k)
                results[k]=dict(status=row['status'],units=(row.get('metrics')or{}).get('G'))
        x['study']=dict(mode=mode,write=x['versions'][-1]['write'],v=len(x['versions']),rows=results,at=now())
        desc={'shared':'整账户撤销','separate':'独立撤销','local':'仅本地停止'}[mode]
        self.record(x,'配置预检 · '+desc,'本人','v%d · 假设结果 %s'%(len(x['versions']),results['B']['status']))
    def state(self):
        if self.data is None:return dict(mode='locked',exists=self.path.is_file(),legacy=self.path.is_file() and self.path.read_bytes().startswith(b'LCVAULT1'))
        public=[]
        for x in self.data['items'].values():
            v={k:x[k] for k in ('id','name','account','kind','site','pub','head','applied','archived','created')}
            v['clientId']=x.get('clientId','')
            v['versions']=[{k:r[k] for k in ('n','at','by','write')} for r in x['versions']]
            v['assign']={role:{**{k:g[k] for k in ('v','limit','spent','stop','write')},'active':self.active(g),'present':g['token'] in self.runtime,'until':g.get('until'),'expired':g.get('expired',False)}
                         for role,g in x['assign'].items()}
            v['pending']=[dict(rid=r['rid'],role=r['role'],phase=r['phase'],op=r['op'],present=r['token'] in self.runtime) for r in x['pending']]
            v['study']=x.get('study')
            v['joint']={k:val for k,val in (x.get('joint') or {}).items() if k!='live_session'} or None
            if v['joint']:
                v['joint']['sameSession']=self.lab is not None and x['joint'].get('live_session')==self.session
                v['joint']['sameWorker']=bool(v['joint']['sameSession'] and self.lab.generation==v['joint'].get('switch',{}).get('generation'))
            if v['joint']:
                live=v['joint'].get('revision')==len(self.data['history']) and self.lab is not None and self.lab.generation==v['joint']['generation'] and not self.lab.failed
                v['jointCurrent']=live and v['joint']['state']=='REVIEWED'
            public.append(v)
        return dict(mode=self.mode,items=public,events=self.data['history'][-500:][::-1],version=len(self.data['history']),
                    session=self.session,online=bool(self.lab),ttl=TTL,worker=self.lab.name if self.lab else None,
                    generation=self.lab.generation if self.lab else 0,reviewBusy=bool(getattr(self,'in_review',None)))
    def api(self,b):
        a=b['action']
        if a not in ('lock','quit'):self.expire_roles()
        if a=='state':return self.state()
        if a=='lock':
            self.lock()
            return self.state()
        if a in ('demo','create','open'):
            if a=='open' and self.path.exists() and self.path.read_bytes().startswith(b'LCVAULT1'):
                need(b.get('upgrade') is True,'需要先明确确认保留旧库并升级。')
            self.fresh(a,b.get('password',''))
            return self.state()
        need(self.data is not None and b.get('session')==self.session,'会话已锁定，请重新打开。')
        self.last=time.monotonic()
        need(b.get('version')==len(self.data['history']),'页面已经过期，请刷新后重试。')
        msg='已保存';focus=None
        if a in ('backup','reveal','delete','changeMaster') and self.mode=='local':
            need(time.monotonic()>=self.fail_until,'请稍后重试。')
            if not reauth(self.key,self.salt,b.get('confirmPassword','')):
                self.failed+=1;self.fail_until=time.monotonic()+min(10,self.failed)
                raise ValueError('主密码验证失败。')
            self.failed=0
        if a=='changeMaster':
            need(self.mode=='local','示例库没有持久主密码。')
            pw=b.get('newPassword')
            need(isinstance(pw,str) and 12<=len(pw)<=512 and pw.strip(),'请输入至少 12 个字符的新主密码。')
            self.salt=secrets.token_bytes(16)
            self.key=new_keys(derive(pw,self.salt),self.salt)
            self.record(None,'更新保险库主密码及库密钥','本人','历史备份仍使用旧主密码')
            self.save()
            self.lock()
            return self.state()
        if a=='generate':return {'generated':make_password(int(b.get("length",28)))}
        if a=='add':
            focus=self.add({**b,'importCopy':False})['id']
        elif a=='backup':
            need(self.mode=='local','示例库仅作演示，请使用本地库备份。')
            self.record(None,'导出加密备份','本人')
            self.save()
            return {'backup':base64.b64encode((self.place/'vault.bin').read_bytes()).decode(),**self.state()}
        elif a=='restore':
            raw=base64.b64decode(b['file'],validate=True)
            pack,_,_=unseal(raw,b['backupPassword'])
            # Additive recovery, no restoration of grants or online authority.
            count=0
            before=json.dumps(self.data)
            try:
                for row in pack['items'].values():
                    if row['archived']:continue
                    src=row['versions'][max(0,row['pub']-1)]
                    self.add(dict(name=row['name'][:55]+' · 副本',kind=row['kind'],site=row['site'],account=row['account'],clientId=row.get('clientId',''),secret=src['value'],importCopy=True))
                    count+=1
            except Exception:
                self.data=json.loads(before);raise ValueError('备份字段不完整。')
            self.record(None,'从备份创建独立副本','本人',str(count)+' 条')
            msg='已新增 %d 条副本，尚未发布'%count
        elif a=='restart':
            need(self.lab is not None,'请先批准一个任务。')
            self.lab.restart_controller()
            confirm=self.lab.client().call('recover',{})
            need(confirm['status']=='RECOVERED','授权恢复失败。')
            self.record(None,'重启控制器','本人','已重读权威版本 '+str(confirm['version']))
            msg='控制器已重新读取授权记录'
        else:
            x=self.data['items'].get(b.get('id'))
            need(x,'未找到条目。')
            role=b.get('role')
            if a in ('grant','revoke','execute'):need(role in ('A','B'),'未知任务。')
            need(not x['archived'] or a in ['restoreItem','delete','revoke','settle'],'请先恢复已归档条目。')
            if a=='transfer':
                joint.handoff(self,x,b,head)
                return dict(self.state(),message='已切换到 '+self.lab.name+'，预算与未决项核对一致。')
            if a=='reveal':
                v=next((v for v in x['versions'] if v['write']==b.get('write')),None)
                need(v,'无法找到对应版本。')
                self.record(x,'本人查看','本人','v'+str(v['n']))
                self.save()
                return {**self.state(),'value':v['value']}
            elif a=='rename':
                name=b.get('name','')
                need(type(name)==str and 1<=len(name.strip())<=64,'新名称无效。')
                x['name']=name.strip()
                self.record(x,'重命名条目','本人')
            elif a=='stage':
                secret=b.get('secret','')
                need(isinstance(secret,str) and len(secret)<=1024,'长度超限。')
                self.stage(x,'本人',secret)
            elif a=='send':self.send(x,'本人');msg='引用已提交到本地 Git'
            elif a=='adopt':self.consume(x,'本人');msg='本机测试进程已读取本版本'
            elif a=='check':msg=self.check_head(x)
            elif a=='project':self.project(x,b['mode']);msg='已完成条件预检，未更改任何批准'
            elif a=='grant':self.grant(x,role,b.get('budget'),b.get('duration',10));msg='任务已批准'
            elif a=='revoke':self.revoke(x,role);msg='本地授权已撤回'
            elif a=='execute':msg=self.execute(x,role,b['op'])
            elif a=='settle':msg=self.settle(x,b['rid'])
            elif a=='archive':
                need(not any(self.active(g) for g in x['assign'].values()),'请先撤回仍有效的任务。')
                x['archived']=True;self.record(x,'归档条目','本人')
            elif a=='restoreItem':
                x['archived']=False;self.record(x,'移出归档','本人')
            elif a=='delete':
                need(x['archived'] and x['name']==b.get('confirm'),'须先归档并完整填写条目名称。')
                need(not any(r['phase']=='UNKNOWN'for r in x['pending']),'仍有未核结果，请保留归档。')
                self.record(x,'删除库内条目','本人','仅逻辑删除，备份和 Git 历史独立保留')
                del self.data['items'][x['id']]
            else:raise ValueError('未支持的操作。')
        self.save()
        return {**self.state(),'message':msg,'focus':focus}

def start(place,quiet=False):
    from study_job import Study
    study=Study()
    vault=Manager(place)
    gate=threading.RLock()
    access=secrets.token_urlsafe(32)
    def expire():
        if vault.data is not None and time.monotonic()-vault.last>=TTL:study.cancel.set();vault.lock()
        elif vault.data:vault.expire_roles()
    class App(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def reply(self,status,data,mime='application/json'):
            if isinstance(data,dict):data=json.dumps(data,ensure_ascii=False).encode()
            self.send_response(status)
            for k,v in {'Content-Type':mime+'; charset=utf-8','Content-Length':str(len(data)),'Cache-Control':'no-store',
              'Referrer-Policy':'no-referrer','X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY',
              'Content-Security-Policy':"default-src 'none'; img-src data:; style-src 'self' 'unsafe-inline'; connect-src 'self'; script-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"}.items():self.send_header(k,v)
            self.end_headers();self.wfile.write(data)
        def do_GET(self):
            if self.headers.get('Host')!=host:return self.reply(403,{})
            pages={'/':('index.html','text/html'),'/app.js':('maintenance_app.js','text/javascript'),'/joint.js':('maintenance_joint.js','text/javascript'),'/scenario.js':('scenario.js','text/javascript'),'/style.css':('style.css','text/css'),
                '/study':('设计/研究稿.html','text/html'),'/contribution':('设计/联合贡献.html','text/html'),'/design':('设计/系统总体设计.html','text/html'),
                '/records':('工作台.html','text/html'),'/research':('research.json','application/json')}
            if self.path not in pages:return self.reply(404,{})
            f,m=pages[self.path]
            if self.path=='/':
                self.send_response(200)
                body=(HERE/f).read_bytes()
                for k,v in {'Content-Type':'text/html; charset=utf-8','Cache-Control':'no-store','Content-Length':str(len(body)),
                    'Referrer-Policy':'no-referrer','X-Content-Type-Options':'nosniff',
                    'Content-Security-Policy':"default-src 'none'; script-src 'self'; style-src 'self'; img-src data:; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'"}.items():self.send_header(k,v)
                self.end_headers();self.wfile.write(body);return
            self.reply(200,(HERE/f).read_bytes(),m)
        def do_POST(self):
            if self.headers.get("Host")!=host or self.headers.get("Origin")!="http://"+host or self.path not in ('/api','/demo') or not secrets.compare_digest(self.headers.get("X-Local-Session","").encode(),access.encode()):
                return self.reply(403,{'error':'启动地址无效，请使用当前控制台的链接。'})
            try:
                size=int(self.headers.get("Content-Length","0"))
                need(0<size<=16000000,'请求过大，请选择较小的备份。')
                b=json.loads(self.rfile.read(size))
                if self.path=='/api' and b.get('action')=='jointCheck':
                    return self.reply(200,joint.verification_job(vault,b,gate,expire,head))
                if self.path=='/demo' and b.get('cmd')=='fi':
                    return self.reply(200,existing_models.verify_fi_sources())
                with gate:
                    expire()
                    if self.path=='/api' and b.get('action') in ('scStart','scCancel','scStatus'):
                        return self.reply(200,study.handle(vault,b))
                    if self.path=='/api' and b.get('action') in ('lock','quit'):study.cancel.set()
                    if self.path=='/demo':
                        cmd=b['cmd']
                        if cmd.startswith('trace/'):ans=wb.trace(cmd.split('/')[1])
                        elif cmd.startswith('model/'):ans=wb.model(cmd.split('/')[1])
                        elif cmd.startswith('proof/'):
                            name=cmd.split('/')[1]
                            need(name in wb.read(HERE/'evidence/G2核验.json'),'仅处理归档输入。')
                            src=CORE/'proofs'/(name+'.json')
                            m=wb.read(src)['digests']
                            ans=wb.offline('check_dsat_certificate.py',src,'--expected-math-digest',m['math_input_digest'],'--expected-scope-digest',m['scope_digest'],'--expected-dependency-digest',m['dependency_digest'])
                        else:raise ValueError('请通过保险库选择任务。')
                    elif b['action']=='quit':
                        vault.lock();ans={'closed':True}
                        threading.Thread(target=server.shutdown,daemon=True).start()
                    else:ans=vault.api(b)
            except ValueError as err:
                msg=str(err)
                return self.reply(400,{'error':msg if msg and not msg.isascii() and len(msg)<80 else '输入无效，未确认变更。'})
            except Exception as err:
                print(type(err).__name__,flush=True)
                return self.reply(500,{'error':'操作未完成，请核对本机服务和引用状态。'})
            self.reply(200,ans)
    CORE=wb.CORE
    server=ThreadingHTTPServer(('127.0.0.1',0),App)
    host='127.0.0.1:'+str(server.server_port)
    url='http://'+host+'/#'+access
    def sweep():
        while True:
            time.sleep(3)
            with gate:
                try:expire()
                except ValueError:pass
    threading.Thread(target=sweep,daemon=True).start()
    try:
        print(url,flush=True)
        if not quiet:webbrowser.open(url)
        server.serve_forever(0.2)
    except KeyboardInterrupt:pass
    finally:
        study.cancel.set()
        server.server_close()
        with gate:vault.lock()
        vault.guard.stream.close()

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--no-browser',action='store_true')
    p.add_argument('--data-dir',type=Path,default=Path(os.environ.get('LOCALAPPDATA',str(Path.home())))/'CredentialResearchDesktopR444')
    a=p.parse_args()
    start(a.data_dir.resolve(),a.no_browser)
