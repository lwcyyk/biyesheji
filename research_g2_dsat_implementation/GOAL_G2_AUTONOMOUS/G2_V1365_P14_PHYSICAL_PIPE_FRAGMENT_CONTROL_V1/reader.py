"""Data-only in-process pipe fixture for the frozen P14 reader."""
import sys,os,json,ast,queue,threading,time,traceback,_winapi
from pathlib import Path
from _sha2 import sha256
def digest(raw):return sha256(raw).hexdigest()
def fetch(ref):
    with Path(ref['path']).open('rb',buffering=0)as stream:raw=stream.read(ref['bytes']+1)
    assert len(raw)==ref['bytes'] and digest(raw)==ref['sha256']
    return raw
def output(name,content):
    assert Path(name).name==name
    p=folder/name
    raw=content if isinstance(content,bytes) else (json.dumps(content,ensure_ascii=True,indent=2)+'\n').encode('ascii')
    with p.open('xb',buffering=0)as f:
        assert f.write(raw)==len(raw)
        f.flush()
        os.fsync(f.fileno())
    assert p.read_bytes()==raw
    return dict(path=str(p),bytes=len(raw),sha256=digest(raw))
def protect(key,args):
    if key.startswith(('subprocess.','socket.','sqlite3.')) or key in ('os.remove','os.rename','os.system','os.link','os.symlink','os.exec','os.spawn','os.mkdir','os.rmdir'):
        raise RuntimeError(key)
    if key=='open' and type(args[0])is not int and args[2] & (os.O_RDWR|os.O_WRONLY|os.O_TRUNC|os.O_CREAT|os.O_APPEND):
        if Path(args[0]).parent!=folder or not args[2]&os.O_EXCL:raise RuntimeError('OUTPUT_SCOPE')
def piece(tree,key):return next(n for n in tree.body if getattr(n,'name',None)==key)
def load(raw):
    tree=ast.parse(raw)
    node=piece(tree,'Bus')
    node.body=[piece(node,k)for k in ('__init__','capture_raw','reader')]
    nodes=[piece(tree,k)for k in ('Refusal','need','canonical','diagnostic')]+[node]
    env=dict(threading=threading,traceback=traceback,json=json,queue=queue)
    exec(compile(ast.Module(nodes,type_ignores=[]),'<pinned-ordinary-reader>','exec',dont_inherit=True),env)
    return env['Bus']
totals=dict(requested=0,returned=0,written=0)
clock=time.perf_counter_ns
class Native:
    def __init__(self,pipe,deadline):
        self.pipe=pipe;self.deadline=deadline
        self.reads=[];self.reader_threads=[];self.meter=self;self.messages=0
        self.split=threading.Event()
    def take(self,kind):
        assert kind=='messages' and self.messages<8
        self.messages+=1
    def bytes_read(self,pipe,n):
        assert pipe==self.pipe and 0<n<=65536 and len(self.reads)<4096
        assert totals['requested']+n<=33554432 and clock()<self.deadline
        row={'requested':n,'issued':clock()}
        self.reads.append(row);totals['requested']+=n
        try:raw,err=_winapi.ReadFile(pipe,n)
        except OSError as ex:
            if ex.winerror!=109:raise
            raw,err=b'',109
        assert (0<len(raw)<=n and err==0)or(not raw and err==109)
        row.update(returned=len(raw),error=err,sha256=digest(raw),at=clock())
        totals['returned']+=len(raw)
        if len(self.reads)==2 and len(raw)==1:self.split.set()
        return raw
def one(key,mode,packets,Bus,end):
    assert clock()<end
    data=b''.join(packets)
    assert len(data)<=262144
    r,w=_winapi.CreatePipe(None,4096)
    native=Native(r,end)
    cfg={'resources':[None,None,{'approved_limit':{'queue_items':12}},None,None,None,{'approved_limit':{
        'frame_bytes':65536,'artifact_caps':{'stdout.raw':262144,'stderr.raw':262144}}}]}
    bus=Bus(native,cfg,{},'')
    info=dict(name=key,mode=mode,writer=[],begin=clock(),reads=native.reads,read_close=False,write_close=False)
    sent=packets
    if mode=='split':sent=[data[:5],data[5:]]
    if mode=='cut':sent=[data[:-1]]
    expected=b''.join(sent)
    def write_all():
        try:
            for i,block in enumerate(sent):
                if mode=='split' and i==1:assert native.split.wait(4)
                assert clock()<end and block
                entry=dict(requested=len(block),sha256=digest(block),begin=clock())
                info['writer'].append(entry)
                size,code=_winapi.WriteFile(w,block)
                entry.update(returned=size,error=code,end=clock())
                assert size==len(block) and code==0
                totals['written']+=size
        except BaseException as exc:info['write_error']=repr(exc)
        finally:
            _winapi.CloseHandle(w)
            info['write_close']=True
    channel=key+('.err' if mode=='empty' else '')
    bus.reader(channel,r,framed=mode!='empty')
    t=threading.Thread(target=write_all,daemon=True)
    t.start()
    reader,handle=bus.readers[0]
    reader.join(timeout=max(0,min(10,(end-clock())/1e9)))
    late=reader.is_alive()
    if late:
        output(key+'.cutoff.json',dict(state='UNKNOWN_NO_RETRY',at=clock()))
        reader.join()
    assert not reader.is_alive() and handle==r
    _winapi.CloseHandle(r)
    info['read_close']=True
    t.join(5)
    if t.is_alive():late=True;t.join()
    raw=bytes(bus.raw_err if mode=='empty' else bus.raw_out)
    info['archive']=output(key+'.raw',raw)
    events=[]
    while not bus.queue.empty():
        name,payload,wire=bus.queue.get_nowait()
        assert name==channel
        events.append(dict(bytes=len(wire),sha256=digest(wire),eof=payload=={'EOF':True}))
    info.update(events=events,messages=native.messages,emergency=bus.emergency,at=clock(),late=late)
    receipt=output(key+'.receipt.json',info)
    assert not late and not info.get('write_error') and info['write_close'] and clock()<end
    assert raw==expected and sum(x['returned']for x in native.reads)==len(raw)
    assert native.reads[-1]['error']==109 and not native.reads[-1]['returned']
    if mode=='cut':
        assert not events and native.messages==0 and len(bus.emergency)==1
        error=bus.emergency[0]['error']
        assert error['type']=='Refusal' and error['args']==('INCOMPLETE_PIPE_FRAME',)and error['complete']
    else:
        assert not bus.emergency and len(events)==len(packets)+1 and events[-1]['eof']
        assert native.messages==len(packets)
        for ev,packet in zip(events[:-1],packets,strict=True):
            assert ev['sha256']==digest(packet) and not ev['eof'] and ev['bytes']==len(packet)
    return receipt
def main():
    global folder
    assert __debug__ and sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.utf8_mode and sys.dont_write_bytecode
    folder=Path(__file__).resolve().parent/'actual'
    sys.addaudithook(protect)
    job=json.loads(sys.stdin.buffer.read(4097))
    assert job['pid']==os.getpid() and job['parent']==os.getppid()
    plan=json.loads(fetch(job['plan']))
    assert plan['fixture_only'] and plan['role_starts']==0 and plan['python']==sys.executable
    Bus=load(fetch(plan['reader']))
    corpus=fetch(plan['fixture'])
    packets={}
    for key,record in plan['frames'].items():
        start=record['offset'];body=corpus[start:start+record['bytes']]
        assert len(body)==int.from_bytes(body[:4],'little')+4 and digest(body)==record['sha256']
        packets[key]=body
    envelope=dict(schema='g2-data-pipe/1',state='UNKNOWN_NO_RETRY',job=job,interpreter=sys.version,
                  receipts={},sums=totals,formal_native_starts=0,role_starts=0,automatic_retries=0)
    try:
        for key,mode,tags in plan['cases']:
            envelope['receipts'][key]=one(key,mode,[packets[n] for n in tags],Bus,job['end'])
        assert len(envelope['receipts'])==11 and totals['returned']==totals['written']
        envelope['state']='DATA_PIPE_OBSERVATIONS_ONLY'
    except BaseException:
        envelope['issue']=traceback.format_exc()[-1800:]
    child=output('reader.actual.json',envelope)
    print(json.dumps(dict(child=child,state=envelope['state'],issue=envelope.get('issue'))),flush=True)
    return int('issue'in envelope)*2
if __name__=='__main__':raise SystemExit(main())
