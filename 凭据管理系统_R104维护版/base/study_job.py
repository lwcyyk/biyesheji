"""Single-owner, local test job controller. No general command or URL arguments."""
import threading,secrets,time
from pathlib import Path
import json
class Study:
    def __init__(self):
        self.mutex=threading.Lock();self.running=False;self.report=None;self.sid=None;self.stage='准备'
        self.cancel=threading.Event()
    def handle(self,owner,body):
        if not owner.data or owner.session!=body.get('session'):raise ValueError('会话已锁定，请重新打开。')
        owner.last=time.monotonic()
        with self.mutex:
            if body['action']=='scStart':
                from sc_scenario import APPROVALS
                approvals=body.get('approvals')
                if self.running:raise ValueError('已有验收任务在运行。')
                if len(owner.data['history'])!=body.get('version'):raise ValueError('页面已经过期，请刷新后重试。')
                if not isinstance(approvals,list) or len(approvals)!=len(APPROVALS) or set(approvals)!=set(APPROVALS):raise ValueError('业务许可缺项，未启动。')
                self.running=True;self.sid=owner.session;self.report=None;self.stage='准备';self.cancel.clear()
                threading.Thread(target=self.worker,args=(approvals,),daemon=False).start()
            elif body['action']=='scCancel' and owner.session==self.sid:self.cancel.set()
            if self.sid!=owner.session:return {'running':False}
            return dict(stage=self.stage,running=self.running,report=self.report)
    def progress(self,name):
        if self.cancel.is_set():raise RuntimeError('OWNER_CANCELLED')
        with self.mutex:self.stage=name
    def worker(self,approvals):
        try:
            from sc_scenario import run
            r=run(approvals,self.progress)
        except Exception as exc:r={'status':'INCOMPLETE','failed_at':self.stage,'error':type(exc).__name__}
        with self.mutex:self.running=False;self.report=r
