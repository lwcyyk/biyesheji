
def run_v760_component(target, output, prior_helper, self_sha):
    import gc
    import os
    from pathlib import Path
    import types

    def require(condition, issue):
        if not condition:
            raise RuntimeError(issue)

    with Path(prior_helper).open('rb', buffering=0) as source:
        raw = source.read(15764)
    require(len(raw) == 15763 and
            sha256(raw).hexdigest() == 'd3c71f5b08362302bcb85627ea834e718a153a27ff3960391855c7f346d48114',
            'V760_PRIOR_COMPONENT_HELPER')
    prior = {'__name__':'_v760_prior_fixture_definitions', '__file__':prior_helper}
    exec(compile(raw, prior_helper, 'exec'), prior)

    class Budget(prior['FixtureBudget']):
        def __init__(self):
            super().__init__()
            self.used['win32'] = 0
            self.limits.update(win32=512, handles=16)
            self.deadline = min(time.monotonic() + 8, config['deadline'])
            self.hard_deadline = self.deadline + 2

    base_guard = target._DIRECT_COMPONENTS['driver_guard'].DriverImportGuard
    class TrackingGuard(base_guard):
        instances = []
        def __init__(self, data):
            super().__init__(data)
            self.instances.append(self)

    fixture = json.loads(prior['locked'](prior['FIXTURE'], 1516,
                             '5b797999f4bfcc2b18c9dfe10bbb84e2c4bf3a9c4a9aea47f9136ae00c425ef0'))
    manifest = json.loads(prior['locked'](prior['MANIFEST'], 200249,
                              'aaf20e86f733b2eaa7b09254bfaca86b4d23ca69ef4ebf6fc001e11b9db0219d'))
    policy = {'_inputs':{'R52_LOCAL_FIXTURE_SPEC.json':fixture,'original_manifest':manifest}, '_self_sha':self_sha}
    budget = Budget()
    target.ACTIVE_BUDGET = budget
    target._DIRECT_COMPONENTS['driver_guard'] = types.SimpleNamespace(DriverImportGuard=TrackingGuard)
    component_native = target.Native(budget, {'_capacity':{'successor_native_cleanup_reserve':88}})
    output = Path(output)
    target.OUTPUT = str(output)
    budget.take('directories')
    target.io_call('component.output.mkdir', output.mkdir, exist_ok=False)
    path = output / 'LOCAL_CONTROL_FLOW_WITNESS.jsonl'
    variants, journal_bytes = [], 0
    t01 = None
    journal = target.io_call('suite.witness.open', path.open, 'xb', buffering=0)
    try:
        for test_id, suffixes in target.CASE_VARIANTS:
            for suffix in suffixes:
                variant = test_id + '/' + suffix
                budget.current_row = {'variant_id':variant,'status':'NOT_RUN','executed':False}
                finder = None
                if variant == 'R52-MF-T01/BASE':
                    finder, consumed = target.make_t01_source_finder(component_native)
                    sys.meta_path.insert(0, finder)
                try:
                    result, witness, references = target.exercise(policy, budget, test_id, suffix)
                finally:
                    if finder is not None:
                        sys.meta_path.remove(finder)
                if finder is not None:
                    require(set(consumed)==set(target.T01_PYTHON_MODULES),'V760_CONSUMED_SET')
                    t01 = {'consumed':consumed,'loaded':target.observe_t01_loaded_paths(),
                           'extension_images':target.verify_t01_extension_images(component_native)}
                    witness['V760_t01'] = t01
                require(result['status']=='PASS' and witness['observation_complete'],'V760_VARIANT_FAILED')
                require(len(TrackingGuard.instances)==1 and TrackingGuard.instances[0].hits==1,
                        'V760_DRIVER_IMPORT_GUARD')
                TrackingGuard.instances.clear()
                gc.collect()
                require(all(reference() is None for reference in references),'V760_SUBJECT_CUSTODY')
                line = target.canonical({'variant_id':variant,'result':result,'witness':witness})
                require(journal_bytes+len(line)<=524288,'V760_WITNESS_CAP')
                budget.take('payload',len(line))
                require(target.io_call('suite.witness.write',journal.write,line)==len(line),'V760_WITNESS_SHORT')
                target.io_call('suite.witness.flush',journal.flush)
                target.io_call('suite.witness.fsync',os.fsync,journal.fileno())
                journal_bytes += len(line)
                variants.append(variant)
    finally:
        target.io_call('suite.witness.close',journal.close)
    require(t01 is not None and (len(variants),budget.used['faults'],budget.used['callbacks'])==(20,37,66),
            'V760_COMPLETE_SYNTHETIC_SUITE')
    custody = target.worker_native_custody(component_native)
    require(custody['state']=='RELEASE_CONFIRMED','V760_NATIVE_CUSTODY')
    body = target.read_bytes(path,524288)
    require(len(body)==journal_bytes,'V760_WITNESS_READBACK_LENGTH')
    return {'variants':variants,'budget':budget.used,'source_meter':target.PRE_IO,'t01':t01,
            'native_custody':custody,'witness':{'path':str(path),'bytes':len(body),'sha256':sha256(body).hexdigest()},
            'additional_locked_input_requested_bytes':15764+1517+200250,
            'formal_role_called':False}


import json,sys,time,_winapi
from _sha2 import sha256

config=json.loads(sys.argv[1])
with open(config['loader'],'rb',buffering=0) as source:
    body=source.read(config['loader_bytes']+1)
if len(body)!=config['loader_bytes'] or sha256(body).hexdigest()!=config['loader_sha256']:
    raise RuntimeError('V751_FIXTURE_EXACT_LOADER')
loader={'__name__':'_fixture_v751_loader','__file__':config['loader']}
exec(compile(body,config['loader'],'exec'),loader)
if loader['_QUALIFIED_LOADER_READY'] is not False or sys.stdin.buffer.read(1)!=b'X' or sys.stdin.buffer.read(1)!=b'':
    raise RuntimeError('V751_FIXTURE_STDIN_OR_GATE')
loader['_ROOT']=config['loader'].rsplit('\\',1)[0]
for key, item in config['overlay'].items():
    if key not in ('dual_origin_grant','authenticated_serial_resolver','shared_runtime_startup'):
        raise RuntimeError('V822_OVERLAY_SCOPE')
    loader['_SPECS'][key]=(item['path'],item['bytes'],item['sha256'])
used={'grant_native_calls':0,'grant_body_requests':0,'grant_metadata_requests':0,'source_requests':0,
      'source_reads':0,'source_writes':0,'lease_peeks':0,'budget_reservations':[]}
native=None

def charge(name,width):
    used['grant_native_calls']+=1
    used['grant_body_requests' if name=='grant.ReadFile' else 'grant_metadata_requests']+=width
    return used['grant_native_calls']<=1060

def call(name,*args):
    f=native.Frame()
    native.invoke(f,native.API_NAMES.index(name),args)
    r=f.snapshot()
    if r['stage']!=2: raise RuntimeError('V751_FIXTURE_NATIVE_RETURN')
    f.ack()
    return r['raw_return']

def live(handle):
    times=[bytearray(8) for _ in range(4)]
    if call('GetProcessTimes',handle,*times)!=1 or any(times[1]) or call('WaitForSingleObject',handle,0)!=258:
        raise RuntimeError('V751_FIXTURE_ORIGINAL_LIVE')
    return {'pid':call('GetProcessId',handle),'created':str(int.from_bytes(times[0],'little'))}

def originals():
    return {'holder':live(config['issuer_original']),'recipient':live(call('GetCurrentProcess'))}

def reserve_window(wanted):
    used['budget_reservations'].append(wanted)
    return wanted=={'native_calls':207,'native_metadata_read_bytes':43548,'simultaneous_source_handles':2,'source_transfers':17,'issuer_final_release_wire_bytes':12}

def request(tag,ordinal):
    if time.monotonic() >= config['deadline']:
        raise RuntimeError('V822_SHARED_WORK_DEADLINE')
    body=tag+ordinal.to_bytes(4,'little')
    used['source_writes']+=len(body)
    if _winapi.WriteFile(config['serial_request'],body)!=(len(body),0):
        raise RuntimeError('V751_FIXTURE_SERIAL_SEND')

def acquire(ordinal,row):
    request(b'N',ordinal)
    used['source_requests']+=1
    data=bytearray()
    while len(data)<12:
        if time.monotonic() >= config['deadline'] or used['lease_peeks'] >= 256:
            raise RuntimeError('V822_LEASE_WAIT_CAP')
        available=bytearray(4)
        used['lease_peeks']+=1
        if call('PeekNamedPipe',config['serial_reply'],None,0,None,available,None)!=1:
            raise RuntimeError('V822_LEASE_PEEK')
        size=min(12-len(data),int.from_bytes(available,'little'))
        if not size:
            time.sleep(min(.002,max(0,config['deadline']-time.monotonic())))
            continue
        piece,status=_winapi.ReadFile(config['serial_reply'],size)
        used['source_reads']+=size
        if status!=0 or not piece: raise RuntimeError('V751_FIXTURE_SERIAL_RECEIVE')
        data.extend(piece)
    if int.from_bytes(data[:4],'little')!=ordinal: raise RuntimeError('V751_FIXTURE_SERIAL_ORDINAL')
    return int.from_bytes(data[4:],'little')

def release(ordinal,row):
    request(b'C',ordinal)

authenticated_edge={
    'expected_window':config['window'],
    'reader_arguments':{'read_pipe':_winapi.ReadFile,'reserve':charge,'parent_original':config['parent_original'],
        'issuer_original':config['issuer_original'],'parent_birth':config['parent_birth'],'issuer_birth':config['issuer_birth'],
        'maximum_polls':256,'deadline':config['deadline']},
    'serial_routes':{'observe_originals':originals,'reserve_serial_window':reserve_window,
                     'acquire_source':acquire,'release_source':release,'reply_reader':config['serial_reply']},
    'descendant_control':None,
}
args=['--r56-shared-edge',config['window']['attempt'],str(config['window']['offer_reader']),str(config['window']['grant_reader']),
      '--fixture-original-argv']
result={}
try:
    target,read_charge=loader['prepare']('W',role_arguments=args,authenticated_edge=authenticated_edge)
    native=target._DIRECT_COMPONENTS['backend']
    if target._prepared_role_arguments!=['--fixture-original-argv']: raise RuntimeError('V751_FIXTURE_ORIGINAL_ARGV')
    target.runtime()
    coverage=target._DIRECT_COMPONENTS['shared_runtime_catalogue']
    mapper=sys.modules['serial_image_consumer']
    original=mapper.verify_serial_images
    captures=[]
    def capture(*args):
        observed=original(*args)
        captures.append(target.json.loads(target.json.dumps(observed)))
        return observed
    def refuse_body(row): raise RuntimeError('V751_FIXTURE_SHARED_BODY_READ')
    mapper.verify_serial_images=capture
    try:
        coverage.read_catalogue('W',config['certificate'],config['source_rows'],refuse_body)
        workload=run_v760_component(target,config['output'],config['workload_helper'],config['worker_source_sha256'])
        coverage.before_success_receipt()
    finally:
        mapper.verify_serial_images=original
    if len(captures)!=1 or coverage.state!='ROLE_SUCCESS_CUSTODY_CHECKED':raise RuntimeError('V751_FIXTURE_SERIAL_COMPLETION')
    result={'state':'ACCEPTED_FIXTURE','image_proof':captures[0],'loader_charge':read_charge,'workload':workload}
except ValueError as error:
    result={'state':'REFUSED_FIXTURE','issue':str(error)}
finally:
    for value in (config['window']['offer_reader'],config['window']['grant_reader'],
                  config['parent_original'],config['issuer_original'],config['serial_reply'],config['serial_request']):
        _winapi.CloseHandle(value)
result.update(resolver_paths={name:sys.modules[name].__file__ for name in
                              ('dual_origin_grant','authenticated_serial_resolver')},
              used=used,original_stdio_preserved=True)
print(json.dumps(result,ensure_ascii=True),flush=True)
