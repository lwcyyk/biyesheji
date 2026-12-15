from pathlib import Path
from _sha2 import sha256
import os,sys,json,types,time
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def ref(p):
    raw=p.read_bytes()
    return dict(path=str(p.resolve()),bytes=len(raw),sha256=sha256(raw).hexdigest())
def read(row):
    p=Path(row['path'])
    with p.open('rb',buffering=0) as fd:
        raw=fd.read(row['bytes']+1)
        require(len(raw)==row['bytes'] and sha256(raw).hexdigest()==row['sha256'],'PIN_'+p.name)
    return raw
def doc(row):return json.loads(read(row))
def module(row,key):
    mod=types.ModuleType(key)
    mod.__file__=row['path']
    sys.modules[key]=mod
    exec(compile(read(row),mod.__file__,'exec',dont_inherit=True),mod.__dict__)
    return mod

import gc
import _winapi
import msvcrt
from contextlib import ExitStack

def restrict(event,args):
    if event.startswith(('socket.','sqlite3.','subprocess.')) or event in ('os.exec','os.spawn','os.system',
       'os.remove','os.rename','os.rmdir','os.link','os.symlink'):
        raise RuntimeError('COMPONENT_EXTERNAL_ACTION')
    if event in ('open','os.mkdir') and type(args[0]) is not int:
        if event=='os.mkdir' or args[2] & (os.O_WRONLY|os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND):
            require(Path(os.path.abspath(args[0])).is_relative_to(HERE),'COMPONENT_OUTPUT_ONLY')

def invoke(abi,op,*args):
    call=abi.Frame()
    key=abi.API_NAMES.index(op)
    abi.invoke(call,key,args)
    out=call.snapshot()
    require(out['stage']==2 and out['opcode']==key,'ABI_STATUS')
    call.ack()
    return out['raw_return']
import threading
LIVE=HERE/'observations'
def stamp(abi,h,pid):
    times=[bytearray(8) for _ in range(4)]
    require(invoke(abi,'GetProcessId',h)==pid and invoke(abi,'GetProcessTimes',h,*times)==1 and
            not any(times[1]),'LIVE_ORIGINAL')
    return dict(pid=pid,created=str(int.from_bytes(times[0],'little')))
def wire(obj):return json.dumps(obj,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')
def main():
    require(__debug__ and len(sys.argv)==2 and sys.argv[1]=='--local-meter-only','LOCAL_SCOPE')
    require(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode,'RUNTIME')
    launch=json.loads(sys.stdin.buffer.read(8193))
    require(os.getppid()==launch['holder']['pid'] and os.getpid()==launch['child']['pid'],'ORIGINALS')
    require(time.perf_counter_ns()<launch['deadline'] and Path(sys.executable)==Path(launch['image']),'INPUT')
    start=time.monotonic()
    sys.addaudithook(restrict)
    loader=module(launch['loader'],'_component_only')
    here=Path(launch['loader']['path']).parent
    require(here==ROOT/'G2_V1302_R56_T01_EXTENSION_METER_WORKTREE_V1'/'STAGED' and not loader._QUALIFIED_LOADER_READY,'CLOSED_GATE')
    require(Path(loader._ROOT)==Path(launch['loader']['future_path']).parent,'LOCAL_SOURCE')
    loader._ROOT=str(here)
    target,charge=loader.prepare('W')
    target.runtime()
    require(loader._QUALIFIED_LOADER_READY is False and target._prepared_role_arguments is None,'NO_ROLE_MAIN')
    abi=target._DIRECT_COMPONENTS['backend']
    require(stamp(abi,invoke(abi,'GetCurrentProcess'),os.getpid())==launch['child'],'CURRENT_BIRTH')
    require(not set(target.T01_FIXED_SOURCES).intersection(sys.modules),'INITIAL_SIX_ABSENT')
    budget=target.Budget.__new__(target.Budget)
    budget.limits=launch['limits']
    budget.used=dict.fromkeys(budget.limits,0)
    budget.take('io',charge['io']);budget.take('win32',charge['win32'])
    budget.deadline=start+20
    budget.read_deadline=start+25
    budget.hard_deadline=start+30
    budget.current_row=None
    budget.attempt_witnesses=[]
    target.ACTIVE_BUDGET=budget
    native=target.Native(budget,{'_capacity':{'successor_native_cleanup_reserve':88}})
    first=dict(target.PRE_IO)
    finder,consumed=target.make_t01_source_finder(native)
    sys.meta_path.insert(0,finder)
    try:
        for name in ('shutil','bz2','lzma','_compression'):
            __import__(name)
    finally:sys.meta_path.remove(finder)
    loaded=target.observe_t01_loaded_paths()
    require(set(consumed)==set(target.T01_PYTHON_MODULES),'FOUR_REAL_SOURCES')
    before=dict(target.PRE_IO)
    require(before['read_bytes']-first['read_bytes']==sum(r['source_read_request']+r['native_metadata_request'] for r in consumed.values()),'SOURCE_SUM')
    observed=[]
    call=native.good
    def priced(name,*args,**kw):
        width=None
        if name=='K32EnumProcessModulesEx':width=args[2]+len(args[3])
        if name=='K32GetModuleFileNameExW':width=args[3]*2
        if name=='GetFileInformationByHandleEx':width=args[3]
        if width is not None:
            cumulative=target.PRE_IO['read_bytes']-before['read_bytes']
            observed.append([name,width,cumulative])
            require(cumulative==sum(row[1] for row in observed),'METADATA_BEFORE_CALL')
        return call(name,*args,**kw)
    native.good=priced
    try:proof=target.verify_t01_extension_images(native)
    finally:del native.good
    after=dict(target.PRE_IO)
    require(after['read_bytes']-before['read_bytes']==proof['metadata_request_bytes']==sum(x[1] for x in observed),'DELTA')
    require(not (native.handles or native.ownership_unknown or native.direct_views or native.native_return_slots or native.pending_api),'CLOSE_UNKNOWN')
    require(time.monotonic()<budget.deadline and time.perf_counter_ns()<launch['deadline'],'TIME')
    require(after['read_bytes']<=33554432 and after['calls']<=10000,'LIMIT')
    record=dict(state='ORDINARY_T01_METADATA_CHARGED',child=launch['child'],intent=launch['intent'],method=launch['source'],
                loader=charge,first=first,consumed=consumed,loaded=loaded,before=before,after=after,metadata=observed,
                proof=proof,used=budget.used,handles=0,views=0,pending=0,role_main_invocations=0,ended_ns=time.perf_counter_ns())
    encoded=wire(record)
    require(len(encoded)<32768,'LOCAL_OUTPUT')
    sys.stdout.buffer.write(encoded)
    sys.stdout.buffer.flush()
if __name__=='__main__':main()
