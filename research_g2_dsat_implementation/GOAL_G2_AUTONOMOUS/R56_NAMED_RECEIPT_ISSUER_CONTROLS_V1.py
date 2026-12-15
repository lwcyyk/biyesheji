"""Pure parser, ownership and reachable first-failure controls; no Windows dispatch."""
import ast,copy,hashlib,json
from pathlib import Path
from types import SimpleNamespace

R=Path(__file__).resolve().parent
D=R/'R56_NAMED_RECEIPT_ISSUER_CANDIDATE_V2'
stage=json.loads((D/'stage_actual.json').read_bytes())
build=json.loads((D/'build_actual.json').read_bytes());assert build['state']=='BUILT_NOT_EXECUTED'
text=(D/'receiver_payload.py.txt').read_text();tree=ast.parse(text)
constants={n.targets[0].id:ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign)
           and isinstance(n.targets[0],ast.Name) and n.targets[0].id.startswith('EXPECTED_')}
function_names=('verify_receipt','call','owned_result','live_birth')
functions=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in function_names]
parser_env={'json':json,'_sha2':hashlib,**constants}
exec(compile(ast.fix_missing_locations(ast.Module(body=[n for n in functions if n.name=='verify_receipt'],type_ignores=[])),
 '<candidate parser only>','exec'),parser_env)
verify=parser_env['verify_receipt']
def frame(role='ROOT',pid=88,born='202',issuer='101'):
    value={'schema':'r56-nonformal-guard-receipt/2','role':role,'pid':pid,'created':born,'issuer_created':issuer,
      'plan_sha256':constants['EXPECTED_PLAN_SHA'],'records':[dict(sorted(x.items())) for x in constants['EXPECTED_RECORDS']]}
    return json.dumps(value,ensure_ascii=True,separators=(',',':')).encode()
parsers=[]
def parser_case(name,raw,expected_error=True,role='ROOT',pid=88,born='202',issuer='101'):
    caught=None
    try:verify(raw,role,pid,born,issuer)
    except (ValueError,TypeError,UnicodeError,RecursionError) as e:caught=type(e).__name__+':'+str(e)[:100]
    assert bool(caught)==expected_error,(name,caught)
    parsers.append({'name':name,'bytes':len(raw) if isinstance(raw,(bytes,str)) else None,
                    'result':'REJECT' if caught else 'ACCEPT','issue':caught})
for role in ('ROOT','H','L','W'):
    for label,pid,birth in [('minimum',1,'1'),('maximum',(1<<32)-1,str((1<<64)-1))]:
        parser_case(role+'_'+label,frame(role,pid,birth,birth),False,role,pid,birth,birth)
maximum=frame('ROOT',(1<<32)-1,str((1<<64)-1),str((1<<64)-1))
assert len(maximum)==4086
for label,raw in [('empty',b''),('oversize',b'x'*4097),('invalid_utf8',b'\xff'),('truncated',frame()[:-1]),
 ('trailing_space',frame()+b' '),('newline',frame()+b'\n'),('BOM',b'\xef\xbb\xbf'+frame()),
 ('top_duplicate',frame().replace(b'"role":"ROOT"',b'"role":"ROOT","role":"ROOT"',1)),
 ('nested_duplicate',frame().replace(b'"bytes":101155',b'"bytes":101155,"bytes":101155',1)),
 ('nonfinite',frame().replace(b'"pid":88',b'"pid":NaN',1)),
 ('deep_unexpected_tree',b'['*1500+b']'*1500),('wrong_input_type',frame().decode())]:
    parser_case(label,raw)
base=json.loads(frame())
changes=[('legacy_schema','schema','r56-nonformal-guard-receipt/1'),('wrong_role','role','W'),
 ('wrong_pid','pid',99),('bool_pid','pid',True),('float_pid','pid',88.0),('zero_pid','pid',0),
 ('wide_pid','pid',1<<32),('wrong_birth','created','203'),('leading_zero_birth','created','0202'),
 ('unicode_birth','created','２０２'),('numeric_birth','created',202),('wrong_issuer_birth','issuer_created','102'),
 ('old_issuer_replay','issuer_created','100'),('leading_zero_issuer','issuer_created','0101'),
 ('zero_issuer','issuer_created','0'),('wide_issuer','issuer_created',str(1<<64)),('wrong_plan','plan_sha256','0'*64)]
for name,key,value in changes:
    changed=copy.deepcopy(base);changed[key]=value;parser_case(name,json.dumps(changed,separators=(',',':')).encode())
for key in base:
    changed=copy.deepcopy(base);del changed[key];parser_case('missing_'+key,json.dumps(changed,separators=(',',':')).encode())
changed=copy.deepcopy(base);changed['issuer_pid']=77
parser_case('uncontracted_issuer_pid_field',json.dumps(changed,separators=(',',':')).encode())
for key,value in [('index',21.0),('bytes',101155.0),('sha256','0'*64),('identity','0'*48),('path',r'D:\other.py')]:
    changed=copy.deepcopy(base);changed['records'][0][key]=value
    parser_case('record_'+key,json.dumps(changed,separators=(',',':')).encode())
changed=copy.deepcopy(base);changed['records'].reverse();parser_case('reordered_records',json.dumps(changed,separators=(',',':')).encode())
changed=copy.deepcopy(base);changed['records'].pop();parser_case('missing_record',json.dumps(changed,separators=(',',':')).encode())

class RetentionObserved(Exception):pass
class Input:
    closed=False
    def fileno(self):return 0
    def close(self):self.closed=True
class World:
    def __init__(self,env,wire,fault=None,variant=None):
        self.env=env;self.wire=wire;self.fault=fault;self.variant=variant
        self.live=set(env['section_values']);self.flags={x:1 for x in self.live};self.flags[1234]=1
        self.trace=[];self.frames=[];self.reads=0
        owner=self
        class Frame:
            def __init__(self):self.saved={};self.acked=False;self.op=None;owner.frames.append(self)
            def snapshot(self):return dict(self.saved)
            def ack(self):
                if self.saved.get('effect')==2 and self.saved.get('handle_count'):
                    assert self.saved['handle0'] in owner.env['owned'],'ACK_BEFORE_ADOPTION'
                self.acked=True
        self.Frame=Frame
    def address(self,raw):return 100000
    def invoke(self,f,op,args):
        f.op=op;self.trace.append(op)
        saved={'stage':2,'raw_return':1,'last_error':0,'effect':0,'handle_count':0,'handle0':0}
        if len(self.trace)==self.fault:
            if op in (20,28):
                self.live.add(999);saved.update(raw_return=0,effect=3,handle_count=1,handle0=999)
            elif op==45:saved.update(raw_return=0xC0000008,last_error=6)
            elif op==16:saved.update(raw_return=0xffffffff,last_error=6)
            else:saved.update(raw_return=0,last_error=5)
            f.saved=saved;return
        h=args[0] if args else None
        if op==38:args[1][:]=self.flags[h].to_bytes(4,'little')
        elif op==45:
            args[1][4:8]=(0x120089 if h==1234 else 4).to_bytes(4,'little');saved['raw_return']=0
        elif op==4:self.flags[h]=args[2]
        elif op==54:args[1][:]=(77).to_bytes(4,'little')
        elif op==20:
            assert args==(0x101000,False,77);self.live.add(900)
            saved.update(raw_return=900,effect=2,handle_count=1,handle0=900)
        elif op==11:saved['raw_return']=(1<<64)-1
        elif op==12:saved['raw_return']=88 if h==(1<<64)-1 else 77
        elif op==13:
            born=202 if h==(1<<64)-1 else 101
            if self.variant=='issuer_birth_changed' and h==900 and self.reads:born=103
            for buf,num in zip(args[1:],(born,0,0,0)):buf[:]=num.to_bytes(8,'little')
        elif op==16:saved['raw_return']=258
        elif op==14:
            name='D:\\different.exe' if self.variant=='wrong_image' else constants['EXPECTED_ISSUER_IMAGE']
            data=name.encode('utf-16-le');args[2][:len(data)]=data;args[3][:]=(len(data)//2).to_bytes(4,'little')
        elif op==28:
            self.live.add(901);args[2][:]=(901).to_bytes(8,'little')
            saved.update(raw_return=1,effect=2,handle_count=1,handle0=901)
        elif op==29:
            _,kind,buf,_width,used=args
            if kind==1:
                values=[21,3999791725,3004789629,844009965,1001]
                if self.variant=='wrong_sid':values[-1]=1002
                sid=bytes((1,5))+bytes((0,0,0,0,0,5))+b''.join(x.to_bytes(4,'little') for x in values)
                buf[:8]=(100016).to_bytes(8,'little');buf[16:16+len(sid)]=sid
                used[:]=(16+len(sid)).to_bytes(4,'little')
            else:
                value={8:1,20:1,29:0}[kind]
                if kind==20 and self.variant=='ordinary_token':value=0
                if kind==8 and self.variant=='impersonation_token':value=2
                if kind==29 and self.variant=='appcontainer_token':value=1
                buf[:]=value.to_bytes(4,'little');used[:]=(4).to_bytes(4,'little')
        elif op==22:
            self.reads+=1
            if self.reads==1:
                args[1][:len(self.wire)]=self.wire;args[3][:]=len(self.wire).to_bytes(4,'little')
            else:saved.update(raw_return=0,last_error=109);args[3][:]=(0).to_bytes(4,'little')
        elif op==19:
            assert h in self.live,(h,self.live);self.live.remove(h)
        else:raise AssertionError(op)
        f.saved=saved
result_node=next(n for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='result')
wire_node=next(n for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='wire')
try_node=next(n for n in tree.body if isinstance(n,ast.Try) and any(isinstance(x,ast.For) for x in n.body))
model_code=compile(ast.fix_missing_locations(ast.Module(body=functions+[result_node,wire_node,try_node],type_ignores=[])),
                   '<unchanged receiver functions and main try/finally; fake ABI only>','exec')
models=[]
def model_case(name,role='W',fault=None,variant=None,wire=None):
    sections=list(range(500,520 if role=='W' else 518));outputs=[];stdin=Input()
    env={'json':json,'_sha2':hashlib,**constants,'owned':list(sections),'pending':[],'calls':0,'requested':0,
      'role':role,'section_values':sections,'sys':SimpleNamespace(stdin=stdin),
      'msvcrt':SimpleNamespace(get_osfhandle=lambda value:1234),'print':lambda *args,**kw:outputs.append(args[0]),
      'time':SimpleNamespace(sleep=lambda value:(_ for _ in ()).throw(RetentionObserved()))}
    world=World(env,wire if wire is not None else frame(role),fault,variant);env['abi']=world
    try:exec(model_code,env)
    except RetentionObserved:pass
    result=env['result']
    valid=fault is None and variant is None and wire is None
    assert (result['state']=='PASS_DIAGNOSTIC_NAMED_CLIENT_PID_BIRTH_TOKEN')==valid,(name,result)
    assert result['formal_authority'] is False and result['source_body_reads_replaced'] is False
    assert env['calls']<=105 and env['requested']<=7014,(name,env['calls'],env['requested'])
    assert outputs and stdin.closed
    if valid:
        assert not world.live and not env['pending'] and not env['owned']
        assert env['calls']==(105 if role=='W' else 97)
        assert env['requested']==(7010 if role=='W' else 6890)
    row={'name':name,'state':result['state'],'native_calls':env['calls'],'requested':env['requested'],
      'remaining_owned':len(env['owned']),'pending_frames':len(env['pending']),'fake_live_handles':len(world.live),
      'formal_authority':False,'Windows_calls':0}
    models.append(row);return world,env
for role in ('ROOT','H','L','W'):world,normal_env=model_case('normal_'+role,role)
trace=list(world.trace)
for ordinal,op in enumerate(trace,1):
    if op==11:continue
    model_case('first_native_failure_'+str(ordinal)+'_op_'+str(op),fault=ordinal)
for variant in ('wrong_image','wrong_sid','ordinary_token','impersonation_token','appcontainer_token','issuer_birth_changed'):
    model_case(variant,variant=variant)
model_case('wrong_wire_issuer_birth',wire=frame(issuer='100'))

# Allocation/return exceptions must retain unacknowledged native return frames.
call_node=next(n for n in functions if n.name=='call')
call_code=compile(ast.fix_missing_locations(ast.Module(body=[call_node],type_ignores=[])),'<same call ownership controls>','exec')
ownership=[]
class RejectAppend(list):
    def append(self,value):raise MemoryError('MODEL_ADOPTION_ALLOCATION')
for kind in ('normal','adoption_allocation','snapshot_allocation','invoke_after_save','ack_exception','pending_allocation'):
    env={'calls':0,'requested':0,'pending':RejectAppend() if kind=='pending_allocation' else [],
         'owned':RejectAppend() if kind=='adoption_allocation' else []}
    states={'invoked':False,'acked':False}
    class F:
        def __init__(self):self.native={}
        def snapshot(self):
            if kind=='snapshot_allocation':raise MemoryError('MODEL_SNAPSHOT_ALLOCATION')
            return dict(self.native)
        def ack(self):
            assert 707 in env['owned']
            if kind=='ack_exception':raise RuntimeError('MODEL_ACK_EXCEPTION')
            states['acked']=True
    def invoke(f,op,args):
        states['invoked']=True;f.native={'stage':2,'raw_return':707,'effect':2,'handle_count':1,'handle0':707}
        if kind=='invoke_after_save':raise RuntimeError('MODEL_RETURN_EXCEPTION')
    env['abi']=SimpleNamespace(Frame=F,invoke=invoke)
    exec(call_code,env)
    caught=None
    try:env['call'](20,0x101000,False,77)
    except (MemoryError,RuntimeError) as e:caught=type(e).__name__
    if kind=='normal':assert states['acked'] and env['owned']==[707] and env['pending']==[] and caught is None
    elif kind=='pending_allocation':assert not states['invoked'] and not states['acked'] and env['owned']==[]
    else:
        assert caught and not states['acked'] and len(env['pending'])==1
        assert env['pending'][0].native['handle0']==707
        if kind=='ack_exception':assert env['owned']==[707]
    ownership.append({'case':kind,**states,'tracked_owned':len(env['owned']),'retained_frames':len(env['pending']),
                      'exception':caught,'Windows_calls':0})

record={'schema':'r56-named-receipt-issuer-controls/1','state':'PASS_PURE_CONFORMANCE_AND_OWNERSHIP_CONTROLS',
 'candidate_binary':build['binary'],'parser_cases':parsers,'parser_case_count':len(parsers),'maximum_frame_bytes':len(maximum),
 'frame_cap':4096,'frame_headroom':4096-len(maximum),'receiver_models':models,'receiver_model_count':len(models),
 'ownership_cases':ownership,'ownership_case_count':len(ownership),'maximum_modeled_native_calls':max(x['native_calls'] for x in models),
 'maximum_modeled_requested_bytes':max(x['requested'] for x in models),'Windows_dispatches':0,'candidate_binary_runs':0,
 'normal_four_receivers_native_calls':3*97+105,'normal_four_receivers_requested_bytes':3*6890+7010,
 'normal_native_envelope_includes_known_handle_closes':True,
 'excluded_costs':['Python/ABI imports and source reads','owning stdin wrapper close','JSON/SHA/print and outer raw capture',
                  'guard named-pipe setup and descriptor/access checks','whole-process R3/R5/R7/R8 and original formal source loops'],
 'formal_authority':False,'formal_source_read_savings':0,'formal_native_starts':0,'formal_quota_remaining':1}
with (D/'controls_actual.json').open('x') as f:json.dump(record,f,indent=2);f.write('\n')
print(json.dumps({'state':record['state'],'parser_cases':len(parsers),'receiver_models':len(models),'ownership_cases':len(ownership),
 'frame_max':len(maximum),'native_model_calls_max':record['maximum_modeled_native_calls'],'native_model_read_max':record['maximum_modeled_requested_bytes']}))
