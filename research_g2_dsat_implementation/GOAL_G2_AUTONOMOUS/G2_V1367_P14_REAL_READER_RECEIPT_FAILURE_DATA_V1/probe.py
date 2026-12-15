"""Offline serialization test only. Every archive stream is an in-memory test double."""
from pathlib import Path
from types import SimpleNamespace as NS
from _sha2 import sha256
import ast,sys,os,json,threading
def fetch(rec):
    with Path(rec['path']).open('rb',buffering=0) as f:body=f.read(rec['bytes']+1)
    assert len(body)==rec['bytes'] and sha256(body).hexdigest()==rec['sha256']
    return body
def restrict(event,args):
    if event.startswith(('subprocess.','sqlite3.','socket.')) or event in ('os.rename','os.link','os.symlink','os.mkdir','os.rmdir','os.remove','os.exec','os.spawn','os.system'):
        raise RuntimeError(event)
    if event=='open'and args[2]&(os.O_RDWR|os.O_WRONLY|os.O_CREAT|os.O_TRUNC|os.O_APPEND):raise RuntimeError('READ_ONLY')
assert __debug__ and sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode
sys.addaudithook(restrict)
req=json.loads(sys.stdin.buffer.read(4097))
assert req['pid']==os.getpid() and req['parent']==os.getppid() and req['case'] in ('captured','corner')
cfg=json.loads(fetch(req['plan']))
assert not cfg['approved'] and cfg['fixture_only'] and sys.executable==cfg['python']
case=cfg['vectors'][req['case']]
raw=fetch(case['data'])
segments={}
for name,slot in case['slots'].items():
    start=slot['offset']
    data=raw[start:start+slot['bytes']]
    assert sha256(data).hexdigest()==slot['sha256']
    segments[name]=data
tree=ast.parse(fetch(cfg['reader']))
def part(root,k):return next(x for x in root.body if getattr(x,'name',None)==k)
evidence=part(tree,'Evidence')
evidence.body=[part(evidence,k)for k in ('write','event','close_stream')]
functions=[part(tree,n)for n in ('Refusal','need','canonical','main')]+[evidence]
meter=[];actions=[]
class Memory:
    def __init__(self,k):self.k=k;self.closed=False;self.body=bytearray()
    def write(self,blob):
        assert not self.closed
        self.body.extend(blob)
        return len(blob)
    def flush(self):assert not self.closed
    def close(self):
        assert not self.closed
        self.closed=True
    def fileno(self):return self.k
def sync(name):
    actions.append(name)
    if name=='PROBE_RECEIPT.json':raise OSError('V1367_INJECTED_RECEIPT_SYNC_FAILURE')
def call(operation,fn,*args):
    assert operation in ('write','write.flush','write.fsync','write.close')
    return fn(*args)
def pay(item,n):
    assert item=='payload'and 0<=n<=1048576
    meter.append(n)
ns=dict(os=NS(fsync=sync),json=json,io=call,INPUT={},WRITE=None,ROLE_BUS=None,runtime=lambda:None)
exec(compile(ast.Module(functions,type_ignores=[]),'<P14-data-and-exception-format>','exec',dont_inherit=True),ns)
def entered(_):
    w=ns['Evidence'].__new__(ns['Evidence'])
    w.lock=threading.RLock()
    names=cfg['order']
    w.streams={k:dict(stream=Memory(k),close_attempted=False)for k in names}
    w.witness=w.streams['NATIVE_CALL_WITNESS.jsonl']['stream']
    w.prefix={'confirmed':0,'unknown':0}
    w.policy={'supervision':json.loads(segments['OWNERSHIP_LEDGER.json'])['external_supervision'],
              'resources':[None]*6+[{'approved_limit':{'failure_reserve_bytes':0}}]}
    w.caps={k:1048576 for k in names}
    w.records={}
    w.meter=NS(take=pay)
    ns['WRITE']=w
    ns['ROLE_BUS']=NS(raw_out=segments['stdout.raw'],raw_err=segments['stderr.raw'],emergency=[],
          native=NS(pending={},io_results=json.loads(segments['io_vectors'])))
    def emit(line):
        contents=json.loads(line)
        value=contents.pop('record')
        w.meter.used=contents.pop('P_counter_snapshot_before_emission')
        w.context=contents
        w.event(value,final=value.get('origin')=='P_STOP_AND_EXIT')
    trace=segments['NATIVE_CALL_WITNESS.jsonl'].splitlines()
    assert len(trace)==245
    for ln in trace[:4]:emit(ln)
    w.context={}
    w.write(names[0],segments[names[0]])
    for ln in trace[4:]:emit(ln)
    w.close_stream('NATIVE_CALL_WITNESS.jsonl')
    w.context={}
    for k in names[2:]:w.write(k,segments[k])
    raise RuntimeError('FAULT_NOT_REACHED')
ns['entered_main']=entered
try:
    ns['main']()
finally:
    w=ns['WRITE']
    receipts={}
    for key,row in w.streams.items():
        stream=row['stream']
        receipts[key]=dict(width=len(stream.body),same=bytes(stream.body)==segments[key],
            digest=sha256(stream.body).hexdigest(),closed=stream.closed,close_attempted=row['close_attempted'])
    result=dict(case=req['case'],request=req,files=receipts,syncs=len(actions),last=actions[-1] if actions else None,
        terminal_attempts=actions.count('PROBE_RECEIPT.json'),records=w.records,witness=w.prefix,total=sum(meter),
        standard_error_format_only=True,role_starts=0,formal_native_starts=0,automatic_retries=0)
    print(json.dumps(result,ensure_ascii=True,separators=(',',':')),flush=True)
