"""Exact P12 methods with fixed memory providers; native APIs and main0."""
from pathlib import Path
from hashlib import sha256
import ast,json,queue,stat,threading,traceback,types
R=Path(r'D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS')
record=json.loads((R/'G2_P12_REQUESTED_READ_ACCOUNT_SOURCE_ACTUAL_V1.json').read_bytes());source=Path(record['source']['path']);b=source.read_bytes()
assert sha256(b).hexdigest()==record['source']['sha256'];tree=ast.parse(b)
def node(t,n):return next(x for x in t.body if getattr(x,'name',None)==n)
clock=types.SimpleNamespace(value=0.0);clock.monotonic=lambda:clock.value
ns=dict(threading=threading,time=clock,stat=stat,traceback=traceback,queue=queue,MAX_EXPLICIT_IO_CALLS=10000,MAX_SOURCE_READ_BYTES=33554432)
parts=[node(tree,x)for x in ('Refusal','need','canonical','Meter','io','read_input','diagnostic','Bus')]+[node(node(tree,'Native'),'bytes_read')]
exec(compile(ast.Module(body=parts,type_ignores=[]),str(source),'exec'),ns)
checks=[];rows=[]
def check(n,v):checks.append(dict(name=n,state='PASS'if v else'FAIL'));assert v,n
def meter(limit):
    m=ns['Meter'].__new__(ns['Meter']);m.role='P';m.lock=threading.RLock();m.start=0.0
    m.limits=dict(read_bytes=limit,clock=20000,io=4000,native=240,polls=10000,messages=1024,payload=2097152,control=4);m.used={k:0 for k in m.limits};return m
class MemoryFile:
    def __init__(self,body,kind):self.body=body;self.kind=kind;self.requests=[];self.closed=False
    def read(self,n):
        self.requests.append(n)
        if self.kind=='error':raise OSError(5,'FIXED_MEMORY_READ_FAILURE')
        return self.body[:1]if self.kind=='short'else self.body[:n]
    def close(self):self.closed=True
class MemoryPath:
    def __init__(self,body,kind):self.body=body;self.stream=MemoryFile(body,kind);self.opens=0;self.stats=0;self.kind=kind
    def stat(self):
        self.stats+=1;return types.SimpleNamespace(st_mode=stat.S_IFREG|0o600,st_size=len(self.body),st_dev=1,st_ino=3 if self.kind=='identity'and self.stats>1 else 2,st_mtime_ns=4)
    def open(self,*a,**k):self.opens+=1;return self.stream
ns.update(plain_path=lambda p,c='control':p,path_metadata=lambda p:None)
def file_case(name,limit,with_meter,kind='normal',now=0.0):
    clock.value=now;m=meter(limit)if with_meter else None;p=MemoryPath(b'abc',kind)
    ns['INPUT']=dict(calls=0,bytes=0,meter=m,pending_calls=10000,pending_bytes=limit);result=None;issue=None
    try:result=ns['read_input'](p)
    except BaseException as e:issue=e.args[0]if isinstance(e,ns['Refusal'])else type(e).__name__
    row=dict(name=name,requests=p.stream.requests,returned=result.hex()if result is not None else None,issue=issue,INPUT_file_requested=ns['INPUT']['bytes'],meter_reserved=m.used['read_bytes']if m else None,opens=p.opens,closed=p.stream.closed)
    rows.append(row);return row
a=file_case('bootstrap_read3_requests4',100,False);check('Bootstrap_charges_request4_not_return3',a['requests']==[4]and a['INPUT_file_requested']==4 and a['returned']=='616263')
a=file_case('meter_read3_requests4',100,True);check('Metered_file_request_charged_exactly_once',a['requests']==[4]and a['INPUT_file_requested']==a['meter_reserved']==4 and a['returned']=='616263'and a['closed'])
a=file_case('exact_remaining3_has_no_extra_probe',3,True);check('Exact_remaining3_requests3',a['requests']==[3]and a['INPUT_file_requested']==a['meter_reserved']==3 and a['returned']=='616263')
a=file_case('insufficient_remaining2',2,True);check('File_size_gate_before_open_or_read',a['issue']=='SOURCE_READ_CAPACITY'and a['requests']==[]and a['opens']==0 and a['meter_reserved']==0)
a=file_case('short_read1_of_request4',100,True,'short');check('Short_file_keeps_full_request_reservation',a['issue']=='SOURCE_IDENTITY_UNKNOWN'and a['requests']==[4]and a['INPUT_file_requested']==a['meter_reserved']==4 and a['closed'])
a=file_case('read_raises_after_entry',100,True,'error');check('Read_error_still_prices_issued_callback_request',a['issue']=='OSError'and a['requests']==[4]and a['INPUT_file_requested']==a['meter_reserved']==4 and a['closed'])
a=file_case('identity_changed_after_read',100,True,'identity');check('Identity_error_preserves_request_and_close',a['issue']=='SOURCE_IDENTITY_UNKNOWN'and a['meter_reserved']==4 and a['closed'])
a=file_case('collection_cutoff_before_open',100,True,now=26.0);check('Cutoff_has_no_read_reservation_or_callback',a['issue']=='PHASE_CUTOFF_UNCONFIRMED'and not a['requests']and a['meter_reserved']==0 and a['INPUT_file_requested']==0)
class Buffer:
    def __init__(self,n):self.data=bytearray(n)
    @property
    def raw(self):return bytes(self.data)
ns['ctypes']=types.SimpleNamespace(create_string_buffer=Buffer,c_uint32=lambda:types.SimpleNamespace(value=0),byref=lambda x:x)
def native(limit,pieces):
    n=types.SimpleNamespace(meter=meter(limit),io_results=[],reader_threads=[],callback_requests=[],pieces=list(pieces))
    def call(name,*a,**k):
        assert name=='ReadFile';_,buf,count,got,_=a;n.callback_requests.append(count)
        value=n.pieces.pop(0)if n.pieces else b'';ok=bool(value);err=0 if ok else 109
        assert len(value)<=count;buf.data[:len(value)]=value;got.value=len(value);k['observe'](1 if ok else 0,err);return 1 if ok else 0,err
    n.call=call;n.bytes_read=types.MethodType(ns['bytes_read'],n);return n
clock.value=0.0
n=native(8,[b'xy']);a=n.bytes_read(11,8);check('Pipe_short2_charges_request8_and_preserves_raw',a==b'xy'and n.meter.used['read_bytes']==8 and n.callback_requests==[8]and n.io_results[0]['payload_hex']=='7879')
n=native(8,[b'']);a=n.bytes_read(11,8);check('Pipe_EOF_request8_is_charged',a==b''and n.meter.used['read_bytes']==8 and n.callback_requests==[8]and n.io_results[0]['last_error']==109)
n=native(8,[b'x']);issue=None
try:n.bytes_read(11,9)
except ns['Refusal']as e:issue=e.args[0]
check('Pipe_denial_before_native_callback',issue=='RESOURCE_BUDGET_EXCEEDED/read_bytes'and not n.callback_requests and n.meter.used['read_bytes']==9 and n.io_results[0]['returned']=='UNKNOWN')
policy={'resources':[{}for _ in range(8)]};policy['resources'][2]={'approved_limit':{'queue_items':64}};policy['resources'][6]={'approved_limit':{'artifact_caps':{'stdout.raw':65536,'stderr.raw':4096},'frame_bytes':65536}}
n=native(32768,[b'A'*4096,b'B'*4096]);bus=ns['Bus'](n,policy,{'pid':1},'f'*64);bus.reader('down.err',11,False)
for t,_ in bus.readers:
    while t.is_alive():t.join(1)
check('Unframed_receiver_stops_after_first_excess_chunk',n.callback_requests==[4096,4096]and n.meter.used['read_bytes']==8192 and len(bus.raw_err)==4096 and len(bus.emergency)==2)
check('Both_accepted_chunks_recoverable_without_replacement',bytes(bus.raw_err)==b'A'*4096 and bytes.fromhex(bus.emergency[0]['full_refused_chunk_hex'])==b'B'*4096 and bytes.fromhex(bus.emergency[1]['last_raw_hex'])==b'B'*4096 and [bytes.fromhex(x['payload_hex'])for x in n.io_results]==[b'A'*4096,b'B'*4096])
check('Capacity_refusal_is_not_EOF',bus.queue.qsize()==1 and not any('EOF'in x[1]for x in list(bus.queue.queue)))
result=dict(schema='g2-P12-exact-method-requested-read-memory-boundaries/1',state='PASS_MEMORY_BOUNDARIES_ONLY',source=record['source'],checks=checks,file_cases=rows,
 receiver_case=dict(requested=8192,returned=8192,kept_raw=4096,refused_chunk=4096,refused_hex_copies=2,read_callbacks=2,EOF=False,reader_thread_terminal=True),
 receiver_evidence=dict(raw_err_hex=bytes(bus.raw_err).hex(),io_results=n.io_results,emergency=bus.emergency),
 native_API_dispatches=0,original_module_imports=0,original_admit_controller_main_calls=0,Native_instances=0,Jobs_created=0,formal_Native_starts=0,formal_quota_consumed=0,
 scope='Fixed memory providers and exact source methods; reservations can include denied requests, actual callback counts remain separate; interpreter/CRT implicit I/O unqualified',full_R1_R8=False,G2_GOAL_COMPLETED=False)
out=R/'G2_P12_REQUESTED_READ_MEMORY_ACTUAL_V1.json'
with out.open('xb')as f:f.write(json.dumps(result,ensure_ascii=False,indent=2).encode()+b'\n')
print(json.dumps(dict(state=result['state'],checks=len(checks),receiver=result['receiver_case']),ensure_ascii=True))
