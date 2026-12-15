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

import msvcrt, _winapi
def measure(backend,consumer,expected,root):
    counters={'acquisitions':0,'releases':0,'live':0}
    def acquire(n,row):
        require(n==counters['acquisitions']+1 and counters['live']==0,'ORDER')
        path=Path(row['path'])
        require(path in root and row['identity']==root[path]['identity'],'SOURCE')
        # A fresh local read-only file. The outer also keeps its own original.
        handle=_winapi.CreateFile(str(path),0x80000000,1,0,3,0x00200000,0)
        counters['live']=1
        counters['acquisitions']+=1
        return handle
    def released(n,row):
        require(n==counters['releases']+1 and counters['live']==1,'RELEASE')
        counters['live']=0
        counters['releases']+=1
    try:
        value=consumer.verify_serial_images(backend,os.path,expected,acquire,released)
    except ValueError as e:
        require(not counters['live'],'UNCONFIRMED')
        return {'state':'REFUSED','issue':str(e),'counters':counters}
    require(not counters['live'] and value['all_leases_closed'],'UNRELEASED')
    return dict(state='CONFIRMED_LOCAL_BACKING',proof=value,counters=counters)
def trial():
    pin,plan=ordinary_input()
    arch=ref(ROOT/'G2_V1220_R56_METERED_W_AND_IMAGE_CENSUS_V1/current_w.actual.json')
    require(arch['sha256']=='ffa8c6afc8129cd928ee48bd9978bd197bf33990f9380fe0cefeecd0b782e552','CURRENT_AUDIT')
    recent=doc(arch)
    old=doc(plan['trace_conflict'])
    deps=doc(doc(old['sources']['source_refs'])['workload_refs'])
    catalogue=doc(deps['current_catalogue'])
    shared={Path(k) for k in catalogue['proposed_shared_image_rows']}
    extra=Path(recent['extra_path_beyond_prior_17_plus_T01'])
    require(len(shared)==17 and extra.name.lower()=='apphelp.dll' and
            shared|{extra}=={Path(x) for x in recent['initial_names']},'SCOPE')
    ready=ref(HERE/'custody.ready.json')
    hold=doc(ready)
    require(hold['actor']==os.getppid() and hold['candidate']==recent['worktree'] and
            hold['runtime_count']==106 and hold['component']==ref(Path(__file__)),'ORIGINAL_PARENT')
    roots={Path(x['path']):x for x in hold['records'][:106]}
    require(len(roots)==106 and roots[extra]['links']==2,'APPHELP_LINK')
    require(all(roots[extra][k]==next(x for x in catalogue['source_rows'] if Path(x['path'])==extra)[k]
                for k in ('identity','sha256','links','bytes')),'APPHELP_EXACT')
    def rows(paths):
        return [{k:roots[p][k] for k in ('path','identity','sha256','bytes')} for p in sorted(paths)]
    purpose=seal('local.intent.json',dict(scope=ref(HERE/'SCOPE.md'),source=ref(Path(__file__)),reference=arch,
          ready=ready,ordinary_compare_count=1,formal_R56_starts=0,automatic_retries=0))
    result=dict(state='UNKNOWN_NO_RETRY',intent=purpose,host_pid=os.getpid(),remaining=0,driver_invocations=0,
        formal_native_starts=0,formal_R56_starts=0,formal_dispatch_allowed=False,protected_writes=0)
    try:
        loader=module(deps['loader'],'_v1221_prefix_only')
        original,charge=loader.prepare('W')
        target=module(recent['worktree'],'_w_image_control')
        target._DIRECT_COMPONENTS=original._DIRECT_COMPONENTS.copy()
        target.runtime()
        require(not set(target.T01_PYTHON_MODULES).intersection(sys.modules),'T01_ALREADY_LOADED')
        backend=target._DIRECT_COMPONENTS['backend']
        verifier=sys.modules['serial_image_consumer']
        require(Path(verifier.__file__) in roots,'VERIFIER_MISSING')
        result['verifier']=ref(Path(verifier.__file__))
        require(result['verifier']['sha256']==roots[Path(verifier.__file__)]['sha256'],'VERIFIER_CHANGED')
        result['loader_charge']=charge
        result['fixed_17']=measure(backend,verifier,rows(shared),roots)
        result['fixed_18']=measure(backend,verifier,rows(shared|{extra}),roots)
        result['state']='TWO_FIXED_LOCAL_IMAGE_LIST_PREDICATES_OBSERVED'
    except BaseException as exc:
        import traceback
        result.update(error=str(exc),traceback=traceback.format_exc()[-1000:])
    print(json.dumps([seal('local.actual.json',result),result['state'],
        [(k,r['state'],r.get('issue'),r['counters']) for k,r in result.items() if k.startswith('fixed_')],result.get('traceback')]))
    return 0 if result['state'].startswith('TWO_FIXED') else 2
if __name__=='__main__':
    require(sys.argv[1:]==['--local-backing-only'],'CONTROL_ONLY')
    raise SystemExit(trial())
