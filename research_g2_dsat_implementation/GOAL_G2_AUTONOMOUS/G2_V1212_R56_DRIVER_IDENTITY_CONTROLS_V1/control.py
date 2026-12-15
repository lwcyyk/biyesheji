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
def seal(name,data):
    path=HERE/name
    wire=(json.dumps(data,indent=2,ensure_ascii=True)+'\n').encode()
    with path.open('xb',buffering=0) as fd:
        require(fd.write(wire)==len(wire),'RECEIPT_SHORT')
        fd.flush()
        os.fsync(fd.fileno())
    require(path.read_bytes()==wire,'READBACK_CHANGED')
    return ref(path)
def ordinary_input():
    require(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode,'PY312_FLAGS')
    path=ROOT/'G2_V1207_R56_LOCAL_TRACE_WORKTREE_V1/build.json'
    pin=ref(path)
    require(pin['sha256']=='54a035a72d8eb425ae1ce0bd00b97e083eb1e1620c563fa86cfa4a9f726eb38b','V1207_INPUT')
    plan=doc(pin)
    require(not plan['formal_dispatch_allowed'] and not plan['driver_modified'],'LIMITED')
    binary=doc(doc(plan['features'])['intent'])['inputs']
    require(Path(binary[0]['path'])==Path(sys.executable),'PY312_IMAGE')
    for row in binary:read(row)
    return pin,plan
def module(row,key):
    mod=types.ModuleType(key)
    mod.__file__=row['path']
    sys.modules[key]=mod
    exec(compile(read(row),mod.__file__,'exec',dont_inherit=True),mod.__dict__)
    return mod

def check_inputs():
    c=ref(ROOT/'G2_V1211_R56_DRIVER_ORIGINAL_WINDOW_V1/build.json')
    require(c['sha256']=='7b62c957f9d6715c64a3de70b91ab5f68f1a95b5d95820eeafedfafa0ea090ac','V1211_SOURCE')
    plan=doc(c)
    base,previous=ordinary_input()
    require(plan['previous']==previous['worktree'] and plan['anchor']==previous['anchor'],'PREVIOUS_READER')
    read(plan['scope'])
    chk=doc(plan['prior_review'])
    inputs=doc(chk['intent'])['inputs']
    require(plan['driver']==inputs['Driver'] and plan['trace_limit']==20480,'DRIVER')
    require(sha256(read(plan['driver'])).hexdigest()==inputs['Driver']['sha256'],'DRIVER_BYTES')
    other=ref(ROOT.parent.parent/'auth-lifecycle/tests/test_dsat_runner_poison_classification.py')
    require(other['sha256']==plan['driver']['sha256'] and not os.path.samefile(other['path'],plan['driver']['path']),'OTHER')
    return c,plan,inputs,other

def trial():
    c,plan,inputs,other=check_inputs()
    trial=seal('intent.json',dict(build=c,code=ref(Path(__file__)),comparison=other,driver=plan['driver'],
         ordinary_identity_control_max=1,driver_invocations=0,role_starts=0,automatic_retries=0))
    loader=module(inputs['loader'],'_read_check_loader')
    original,cost=loader.prepare('W')
    target=module(plan['worktree'],'_read_check_worker')
    target._DIRECT_COMPONENTS=original._DIRECT_COMPONENTS.copy()
    target.runtime()
    limits=dict(io=10000,win32=512,handles=16)
    budget=target.Budget.__new__(target.Budget)
    budget.limits=limits
    budget.used=dict.fromkeys(limits,0)
    budget.deadline=budget.read_deadline=time.monotonic()+10
    budget.hard_deadline=budget.deadline+2
    target.ACTIVE_BUDGET=budget
    native=target.Native(budget,{'_capacity':{'successor_native_cleanup_reserve':88}})
    def snap():
        return {'io':budget.used['io'],'native':budget.used['win32'],'read':target.PRE_IO['read_bytes']}
    def delta(after,before):
        return {k:after[k]-before[k] for k in after}
    before=snap()
    for k in range(2):
        b=target.read_bytes(target.DRIVER,59734)
        require(len(b)==59734 and sha256(b).hexdigest()==target.DRIVER_SHA,'REPEAT')
    repeated=delta(snap(),before)
    before=snap()
    pin=target.DriverSourceWindow(native)
    pin.begin()
    try:
        for k in range(2):
            b=pin.for_module()
            require(len(b)==59734 and sha256(b).hexdigest()==target.DRIVER_SHA,'ORIGINAL')
    finally:pin.finish()
    receipt=pin.receipt()
    kept=delta(snap(),before)
    require(kept['read']==59735+7*48 and repeated['read']==2*59735,'EXPECTED_WIDTHS')
    tests={}
    def rejected(key,site,expected):
        try:site()
        except target.AdmissionError as err:
            require(str(err)==expected,'UNEXPECTED_'+key+'_'+str(err))
            tests[key]=str(err)
        else:raise AssertionError('no rejection '+key)
    rejected('already_closed',pin.for_module,'DRIVER_SOURCE_WINDOW_REQUIRED')
    rejected('second_finish',pin.finish,'DRIVER_SOURCE_FINISH_ONCE')
    bad=target.DriverSourceWindow(native)
    bad.begin()
    try:
        backup=bad._open
        # Only this negative probe returns the other already-existing, byte-identical read-only file.
        bad._open=lambda requested:backup(Path(other['path']))
        rejected('different_file_same_content',bad.for_module,'DRIVER_SOURCE_OBJECT_CHANGED')
        del bad._open
        require(bad.uses==0 and len(native.handles)==1,'OTHER_HANDLE_LEAK')
    finally:bad.finish()
    raw=target.DriverSourceWindow(native)
    raw.begin()
    try:
        raw.body=b'!'+raw.body[1:]
        shadow=target.Subject.__new__(target.Subject)
        shadow.budget=types.SimpleNamespace(driver_source=raw)
        rejected('altered_retained_bytes',shadow.assemble,'DRIVER_BYTES_CHANGED')
        require(not hasattr(shadow,'module'),'LATE_DIGEST_REFUSAL')
    finally:raw.finish()
    ending=target.worker_native_custody(native)
    require(ending['state']=='RELEASE_CONFIRMED','HOLDER_UNCLOSED')
    result=dict(state='PASS_READ_ONLY_ORIGINAL_REUSE_AND_REJECTION_CONTROLS',intent=trial,
      repeated=repeated,retained=kept,receipts=[receipt,bad.receipt(),raw.receipt()],rejections=tests,
      custody=ending,measured_saving=repeated['read']-kept['read'],role_starts=0,driver_invocations=0,
      formal_native_starts=0,formal_R56_starts=0,ordinary_remaining=0,automatic_retries=0)
    print(json.dumps([seal('actual.json',result),repeated,kept,tests]))

if __name__=='__main__':
    require(__debug__ and sys.argv[1:]==['--read-control'],'CONTROL_ONLY')
    trial()
