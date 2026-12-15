"""One current-interpreter standard library provider check, no role or policy execution."""
import sys,os,json,marshal,_imp,types,time,_winapi
from pathlib import Path
from _sha2 import sha256
import importlib.util
def hashbytes(data):return sha256(data).hexdigest()
def fetch(entry):
    with Path(entry['path']).open('rb',buffering=0) as f:data=f.read(entry['bytes']+1)
    assert len(data)==entry['bytes'] and hashbytes(data)==entry['sha256']
    return data
def enforce(op,args):
    if op.startswith(('subprocess.','sqlite3.','socket.')) or op in ('os.exec','os.spawn','os.system','os.link','os.symlink','os.remove','os.mkdir','os.rename','os.rmdir'):
        raise RuntimeError(op)
    if op=='open' and args[2] & (os.O_RDWR|os.O_WRONLY|os.O_APPEND|os.O_CREAT|os.O_TRUNC):
        raise RuntimeError('NO_OUTPUT_FILES')
def invoke(api,key,*args):
    slot=api.Frame()
    code=api.API_NAMES.index(key)
    api.invoke(slot,code,args)
    snap=slot.snapshot()
    assert snap['stage']==2 and snap['opcode']==code
    slot.ack()
    return snap['raw_return']
def library_path(abi):
    me=invoke(abi,'GetCurrentProcess')
    buf=bytearray(2048)
    n=invoke(abi,'K32GetModuleFileNameExW',me,sys.dllhandle,buf,1024)
    assert 0<n<1024
    return bytes(buf[:n*2]).decode('utf-16-le')
def original_checks(table,api,rows):
    opened=[];closed=[]
    def acquire(i,row):
        assert i==len(opened)+1 and len(opened)==len(closed) and row in rows
        handle=_winapi.CreateFile(row['path'],0x80000000,1,0,3,0x00200000,0)
        opened.append(row['identity'])
        return handle
    def release(i,row):
        assert i==len(closed)+1 and opened[-1]==row['identity']
        closed.append(row['identity'])
    status=table.verify_serial_images(api,os.path,rows,acquire,release)
    assert opened==closed and len(opened)==len(rows)==17 and status['all_leases_closed']
    return dict(checked=status,provider=library_path(api),at=time.perf_counter_ns())
def main():
    global importlib
    assert __debug__ and sys.version_info[:2]==(3,12) and sys.flags.no_site and sys.flags.isolated and sys.dont_write_bytecode and sys.flags.utf8_mode
    sys.addaudithook(enforce)
    message=json.loads(sys.stdin.buffer.read(4097))
    assert message['pid']==os.getpid() and message['parent']==os.getppid()
    plan=json.loads(fetch(message['cfg']))
    assert plan['python']==sys.executable and not plan['approved'] and plan['only_self'] and plan['role_starts']==0
    ref=plan['abi']
    fetch(ref)
    spec=importlib.util.spec_from_file_location('g2_platform_abi',ref['path'])
    api=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=api
    spec.loader.exec_module(api)
    check=types.ModuleType('_profile_data_only')
    exec(compile(fetch(plan['verifier']),plan['verifier']['path'],'exec',dont_inherit=True),check.__dict__)
    report=dict(request=message,interpreter=sys.version,role_starts=0,formal_native_starts=0,initial=original_checks(check,api,plan['initial']))
    names=['struct','base64','importlib.machinery']
    recent=set(sys.modules)
    report['prior']=[key for key in names if key in recent]
    opened=[];compiled=[];began=time.perf_counter_ns()
    in_scope=True
    def observe(event,args):
        if not in_scope:return
        if event=='open' and isinstance(args[0],str):
            opened.append(args[0])
        if event=='exec':compiled.append(args[0])
    sys.addaudithook(observe)
    import base64
    import importlib.machinery
    in_scope=False
    ended=time.perf_counter_ns()
    report.update(opened=opened,loaded=[s for s in sys.modules if s not in recent],
        executed=[x.co_filename for x in compiled],import_begin=began,import_end=ended)
    modules={}
    for k in names:
        m=sys.modules[k];sp=m.__spec__
        frozen=_imp.is_frozen(k)
        obj=sp.loader if isinstance(sp.loader,type)else type(sp.loader)
        source=('<frozen '+k+'>') if frozen else m.__file__
        seen=[x for x in compiled if x.co_filename==source]
        data=dict(name=k,origin=sp.origin,loader=obj.__module__+'.'+obj.__name__,path=m.__file__,
            explicit_file_opens=opened.count(m.__file__),frozen=frozen,exec_name=source,matching_events=len(seen))
        if len(seen)==1:
            data['observed_marshal_v2']=hashbytes(marshal.dumps(seen[0],2))
            if frozen:
                frozen_code=_imp.get_frozen_object(k)
                from_loader=sp.loader.get_code(k)
                data['code_equal']=bool(frozen_code==seen[0]==from_loader)
                data['frozen_marshal_v2']=hashbytes(marshal.dumps(frozen_code,2))
                data['loader_marshal_v2']=hashbytes(marshal.dumps(from_loader,2))
            else:
                pin,=[item for item in plan['inputs'] if item['path']==m.__file__]
                raw=fetch(pin)
                expected=compile(raw,m.__file__,'exec',dont_inherit=True)
                data['verified_source']=pin
                data['code_equal']=bool(expected==seen[0])
                data['current_source_marshal_v2']=hashbytes(marshal.dumps(expected,2))
        modules[k]=data
    report['modules']=modules
    report['terminal']=original_checks(check,api,plan['initial'])
    report['same_provider']=Path(report['initial']['provider'])==Path(report['terminal']['provider'])==Path(plan['dll']['path'])
    assert ended<report['terminal']['at']<message['end']
    b=(json.dumps(report,sort_keys=True,ensure_ascii=True,separators=(',',':'))+'\n').encode('ascii')
    assert len(b)<=262144 and sys.stdout.buffer.write(b)==len(b)
    sys.stdout.buffer.flush()
if __name__=='__main__':main()
