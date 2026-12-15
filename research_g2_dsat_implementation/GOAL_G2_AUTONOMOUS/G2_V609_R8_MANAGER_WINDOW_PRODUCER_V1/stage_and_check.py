"""Compile the disabled management successor and exercise its clock exporter."""

import ast
import ctypes as ct
from ctypes import wintypes as wt
from hashlib import sha256
import json
from pathlib import Path
import sys
import time
import types


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V592 = BASE / 'G2_V592_V590_MANAGEMENT_ADMISSION_BINDER_V1'
V608 = BASE / 'G2_V608_R8_ISSUER_CLOCK_BINDING_V1'
SDK = Path(r'D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py')
NS = 1_000_000_000


def require(condition, label):
    if not condition:
        raise ValueError(label)


def ref(path, data):
    return {'path':str(path),'bytes':len(data),'sha256':sha256(data).hexdigest()}


def read_pin(path, digest):
    data = path.read_bytes()
    require(sha256(data).hexdigest() == digest, f'CLOCK_PRODUCER_INPUT_CHANGED:{path.name}')
    return data


def write_new(path, data):
    with path.open('xb') as stream:
        require(stream.write(data) == len(data), 'PRODUCER_RECORD_SHORT_WRITE')


def exact_replace(text, before, after):
    require(text.count(before) == 1, f'MANAGER_PRODUCER_SITE:{before[:80]}')
    return text.replace(before, after, 1)


def stage_manager(predecessor, producer):
    original = predecessor.decode('utf-8')
    nl = '\r\n' if '\r\n' in original else '\n'
    text = original
    def edit(old, new):
        return exact_replace(text, old.replace('\n',nl), new.replace('\n',nl))

    text = edit("DIRECTORY=BASE/'G2_NATIVE_FORMAL_ATTEMPT_592'",
                "DIRECTORY=BASE/'G2_NATIVE_FORMAL_ATTEMPT_609'")
    text = edit('def record(path,value):\n    raw=(json.dumps(value,ensure_ascii=True,indent=2)+\'\\n\').encode(\'ascii\')',
                'def record(path,value,*,window_raw=None):\n'
                '    raw=(json.dumps(value,ensure_ascii=True,indent=2)+\'\\n\').encode(\'ascii\')\n'
                '    if window_raw is not None:raw=attach_clock_window(value,window_raw)')
    helper = '''\
def sample_manager_clock_window(offsets):
    api.budget.charge("manager_clock_win32_load_resolve_query",calls=3,read=8)
    kernel=ctypes.WinDLL(r"C:\\Windows\\System32\\kernel32.dll",use_last_error=True)
    frequency=ctypes.c_int64()
    query=kernel.QueryPerformanceFrequency
    query.argtypes=[ctypes.POINTER(ctypes.c_int64)];query.restype=wintypes.BOOL
    api.win(query(ctypes.byref(frequency)),"manager clock frequency")
    return manager_clock_window(api.budget,frequency.value,offsets,sdk.moment_ns())


'''
    # Keep the actual SDK budget initialization in its original position.
    start = producer.decode('utf-8').split('import json\n\n\n',1)[1]
    text = edit('\ndef record(path,value,*,window_raw=None):',
                '\n'+start.rstrip()+'\n\n\n'+helper+'def record(path,value,*,window_raw=None):')
    text = edit("    require(sys.argv[1:]==['--one-candidate-birth-refusal'],'MANAGEMENT_MODE')",
                "    require(sys.argv[1:]==['--one-candidate-birth-refusal'],'MANAGEMENT_MODE')\n"
                "    window_raw=sample_manager_clock_window(plan.get('r8_window_offsets_ms'))")
    text = edit("        contract_ref=record(DIRECTORY/'issuer_control_contract.json',contract)",
                "        contract_ref=record(DIRECTORY/'issuer_control_contract.json',contract,window_raw=window_raw)")
    return text.encode('utf-8')


def extract(source, names):
    parsed = ast.parse(source)
    elements = [node for node in parsed.body if
                isinstance(node, ast.FunctionDef) and node.name in names or
                isinstance(node, ast.Assign) and any(isinstance(t,ast.Name) and t.id in names for t in node.targets)]
    require(len(elements) == len(names), 'FIXTURE_EXACT_DEFINITIONS')
    scope = {'json':json}
    exec(compile(ast.Module(body=elements,type_ignores=[]),'<staged-exact-functions>','exec'),scope)
    return scope


def observe_frequency():
    kernel = ct.WinDLL(r'C:\Windows\System32\kernel32.dll',use_last_error=True)
    qpf = kernel.QueryPerformanceFrequency
    qpf.argtypes = [ct.POINTER(ct.c_int64)]
    qpf.restype = wt.BOOL
    sample = ct.c_int64()
    require(qpf(ct.byref(sample)) and sample.value > 0, 'FIXTURE_REAL_QPC_FREQUENCY')
    return sample.value


def test(staged, observer, sdk):
    producer = extract(staged, {'manager_clock_window','require_clock','clock_json',
                                'attach_clock_window','NANOSECONDS','ROLE_FIELDS'})
    make, attach = producer['manager_clock_window'], producer['attach_clock_window']
    guard = extract(observer,{'require','observer_clock_work_deadline'})['observer_clock_work_deadline']
    limits = sdk.default_limits()
    limits['R8'].update(work_seconds=60,tail_seconds=30)
    budget = sdk.new_budget(limits)
    frequency = observe_frequency()
    start = budget.work_until_ns - budget.limits['R8']['work_seconds']*NS
    work_ms = budget.limits['R8']['work_seconds']*1000
    tail_ms = budget.limits['R8']['tail_seconds']*1000
    # Only illustrative ordinary-fixture offsets. The bound plan has no values.
    offsets = {'supervisor_work_ms':work_ms-25000,'supervisor_hard_ms':work_ms-22000,
               'root_work_ms':work_ms-20000,'root_hard_ms':work_ms-17000,
               'entry_work_ms':work_ms-15000,'entry_hard_ms':work_ms-13000,
               'issuer_work_ms':work_ms-5000,'issuer_hard_ms':work_ms+tail_ms-6000,
               'outer_hard_ms':work_ms+tail_ms}
    first_ns = sdk.moment_ns()
    wire = make(budget,frequency,offsets,first_ns)
    time.sleep(0.02)
    second_ns = sdk.moment_ns()
    require(second_ns>first_ns and make(budget,frequency,offsets,second_ns)==wire, 'WINDOW_REBASED_ON_SERIALIZATION')
    parsed = json.loads(wire)
    deadline = guard(parsed,frequency,budget,second_ns)
    require(deadline*frequency<=parsed['issuer_work_qpc']*NS and start<first_ns<second_ns<deadline,
            'OBSERVED_MANAGEMENT_TO_OBSERVER_WINDOW')
    docs = {kind:attach({'schema':'ordinary-r8-carrier-fixture/1','carrier':kind,'approved':False},wire)
            for kind in ('control_contract','execution_plan','manifest')}
    require(all(value.endswith(b',"r8_qpc_window":'+wire+b'}\n') for value in docs.values()),
            'WINDOW_BYTES_DIFFER_ACROSS_DOCUMENTS')
    defects = [
        ('absent_offsets', lambda:make(budget,frequency,None,first_ns)),
        ('expired_issuer_window', lambda:make(budget,frequency,offsets,budget.work_until_ns-1)),
        ('missing_parent_reserve', lambda:make(budget,frequency,offsets|{'root_work_ms':offsets['supervisor_hard_ms']},first_ns)),
        ('quantized_boundaries_coalesce', lambda:make(budget,1,offsets|{'root_hard_ms':offsets['root_work_ms']+1},first_ns)),
        ('outer_tail_lost', lambda:make(budget,frequency,offsets|{'issuer_hard_ms':work_ms+tail_ms-5000},first_ns)),
        ('different_manager_epoch_at_observer', lambda:guard(parsed|{'epoch_qpc':parsed['epoch_qpc']+1},frequency,budget,second_ns)),
        ('duplicate_window', lambda:attach({'r8_qpc_window':{}},wire))]
    refused={}
    for name, invalid in defects:
        try:
            invalid()
        except ValueError as err:
            refused[name]=str(err)
        else:
            raise ValueError(f'BAD_CLOCK_ACCEPTED:{name}')
    return {'frequency_hz':frequency,'budget_epoch_ns':start,'first_sample_ns':first_ns,'second_sample_ns':second_ns,
            'positive_observer_issuer_work_until_ns':deadline,'window':parsed,
            'window_sha256':sha256(wire).hexdigest(),'window_bytes':len(wire),'example_offsets_ms':offsets,
            'all_three_exact_window_bytes_equal':True,'refused':refused}, docs


def main():
    original = V592/'management_host.bound.v1.py'
    before = read_pin(original,'53cdd7052ab0f63b15496f82eec1da1acc6e47a05429054c49c23308bd8812a8')
    inputs = V592/'inputs.bound.v1.json'
    plan_raw = read_pin(inputs,'f4467419dadcb44451f2440f62ec1822d3b3ce3d9c6a1e43685eda1c8a4f784f')
    plan = json.loads(plan_raw)
    require(plan['dispatch_enabled'] is False and plan['candidate_attempt_remaining']==0 and
            'r8_window_offsets_ms' not in plan,'CURRENT_MANAGEMENT_SCOPE')
    manifest = V608/'build_chain.actual.json'
    manifest_raw = read_pin(manifest,'108a8c8f0e618d8c29da835815abeb64ca10e5cbad4ab26dc27670567c351ce7')
    observer_ref = json.loads(manifest_raw)['Observer']
    observer = read_pin(Path(observer_ref['path']),observer_ref['sha256'])
    prod_source = HERE/'manager_clock_window.py'
    prod_bytes = prod_source.read_bytes()
    staged_path = HERE/'management_host.clock_candidate_v609.py'
    staged = stage_manager(before,prod_bytes)
    compile(staged,str(staged_path),'exec')
    sdk_raw = read_pin(SDK,'1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d')
    sdk = types.ModuleType('_v609_test_sdk')
    sdk.__file__ = str(SDK)
    sys.modules[sdk.__name__] = sdk
    exec(compile(sdk_raw,str(SDK),'exec'),sdk.__dict__)
    result, docs = test(staged,observer,sdk)
    write_new(staged_path,staged)
    write_new(HERE/'inputs.bound.v1.json',plan_raw)
    doc_refs={}
    for label, doc in docs.items():
        path = HERE/(label+'.ordinary.json')
        write_new(path,doc)
        doc_refs[label]=ref(path,doc)
    summary = {'schema':'g2-v609-manager-window-producer/1','state':'CURRENT_DISABLED_MANAGER_CLOCK_PRODUCER_COMPILED',
               'staged_manager':ref(staged_path,staged),'manager_source':ref(original,before),
               'frozen_disabled_inputs':ref(HERE/'inputs.bound.v1.json',plan_raw),
               'producer':ref(prod_source,prod_bytes),'observer':observer_ref,'V608_build':ref(manifest,manifest_raw),
               'SDK':ref(SDK,sdk_raw),'scope':ref(HERE/'SCOPE.md',(HERE/'SCOPE.md').read_bytes()),
               'ordinary_fixture':result,'ordinary_carriers':doc_refs,'aggregate_R8_approved':None,
               'formal_authority_bound':False,'formal_native_starts':0,'formal_native_remaining':1,
               'protected_writes':0,'role_starts':0,'qualified_for_dispatch':False}
    raw = (json.dumps(summary,indent=2,ensure_ascii=False)+'\n').encode('utf-8')
    write_new(HERE/'producer.actual.json',raw)
    print(json.dumps({'state':summary['state'],'refusals':result['refused'],'wire_bytes':result['window_bytes']}))


if __name__=='__main__':
    main()
