"""Keep the corrected pre-QPC floor and terminal T20 reader in one candidate."""

import ast
from hashlib import sha256
import json
import os
from pathlib import Path
import stat
from types import SimpleNamespace


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
V585=BASE/'G2_V585_R47_PRE_QPC_READ_AUDIT_V1'
V614=BASE/'G2_V614_R47_T20_TERMINAL_READBACK_V1'
V446=BASE/'G2_V446_R47_CHECKPOINT_PREDEBIT_GUARD_V1'
V544=BASE/'G2_V544_R47_RUNTIME_FLOOR_ADMISSION_CANDIDATE_V1'
NEW='run_dsat_poison28_supervisor_r615.py'
HEADROOM='''\
def require_t20_qpc_headroom(api, readback_attempt_cap):
    # One admission for each non-close call, one after each close, and one
    # at group completion. The original native cleanup reserve stays held.
    need = readback_attempt_cap + 1
    require(sum(api.counts.values()) + need <= api.max_calls - CLEANUP_API_RESERVE,
            "T20_PARENT_QPC_ALLOWANCE")


'''


def need(value,label):
    if not value:
        raise ValueError(label)


def ref(path,raw):
    return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}


def pinned(path,digest):
    raw=path.read_bytes()
    need(sha256(raw).hexdigest()==digest,f'V615_SOURCE_CHANGED:{path.name}')
    return raw


def write_new(path,raw):
    with path.open('xb') as f:
        need(f.write(raw)==len(raw),'V615_SHORT_MESSAGE')


def replace(text,old,new):
    need(text.count(old)==1,f'V615_WIRING_SITE:{old[:65]}')
    return text.replace(old,new,1)


def method(raw,cls,name):
    node=next(n for n in ast.parse(raw).body if isinstance(n,ast.ClassDef) and n.name==cls)
    return next(n for n in node.body if isinstance(n,ast.FunctionDef) and n.name==name)


def same_method(a,b,cls,name):
    return ast.dump(method(a,cls,name))==ast.dump(method(b,cls,name))


def import_functions(raw,names):
    selected=[n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef) and n.name in names]
    need(len(selected)==len(names),'V615_HELPER_FUNCTIONS')
    env={'ast':ast,'json':json,'Path':Path,'os':os,'stat':stat}
    exec(compile(ast.Module(body=selected,type_ignores=[]),'<v615-pinned-controls>','exec'),env)
    return env


def rebuild(raw,helper,reader):
    stage=helper['stage']
    # The V614 transform only differs here in the old and future leaf names.
    old_leaf='run_dsat_poison28_supervisor_r585.py'
    t=replace(raw.decode('utf-8'),old_leaf,'run_dsat_poison28_supervisor_r544.py')
    t=stage(t.encode('utf-8'),reader).decode('utf-8')
    t=replace(t,'run_dsat_poison28_supervisor_r614.py',NEW)
    t=replace(t,'class T20ReadbackBudget:',HEADROOM+'class T20ReadbackBudget:')
    marker='                t20_meter=T20ReadbackBudget(policy["_explicit_io"],deadline.admit,policy["t20_parent_readback_limits"])'
    return replace(t,marker,'                require_t20_qpc_headroom(api,policy["t20_parent_readback_limits"]["calls"])\n'
                   +marker).encode('utf-8')


def floor_controls(old,new,checker):
    ordinary=r'D:\research\synthetic.bin'
    system=r'C:\Windows\System32\catalogue_example.dll'
    check=checker['admitted']
    previous=checker['method_from'](old,{Path(system)})
    current=checker['method_from'](new,{Path(system)})
    used={'attempts':5,'read_requested':7,'read_returned':4}
    single=[{'path':ordinary,'bytes':1}]
    mixed=[{'path':system,'bytes':65536},{'path':ordinary,'bytes':1}]
    cases=[
        ('legacy_eof_shortage',single,9,6,16,False),
        ('return_eof_shortage',single,10,5,16,False),
        ('call_shortage',single,10,6,15,False),
        ('exact_ordinary',single,10,6,16,True),
        ('exact_system_plus_ordinary',mixed,65643,65638,32,True),
    ]
    output={}
    for label,files,requested,returned,calls,expected in cases:
        cap={'read_requested_bytes':requested,'read_returned_bytes':returned,'io_attempts':calls}
        result=check(current,files,cap,used)
        need(result==expected and check(previous,files,cap,used),'V615_FLOOR_CONTROL:'+label)
        output[label]=result
    return output


def room_controls(raw,env):
    t=ast.parse(raw)
    method=next(n for n in t.body if isinstance(n,ast.FunctionDef) and n.name=='require_t20_qpc_headroom')
    fixed=next(n for n in t.body if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name)
               and n.targets[0].id=='CLEANUP_API_RESERVE')
    exec(compile(ast.Module(body=[fixed,method],type_ignores=[]),'<v615-t20-qpc-headroom>','exec'),env)
    require_room=env[method.name]
    results={}
    for label,maximum,expected in (('exact_with_reserve',370,True),('short_one',369,False),
                                   ('consuming_original_cleanup_reserve',338,False)):
        api=SimpleNamespace(counts={'previous_io':40},max_calls=maximum)
        try:
            require_room(api,297)
        except env['AdmissionError'] as error:
            need(str(error)=='T20_PARENT_QPC_ALLOWANCE','V615_QPC_REFUSAL')
            ok=False
        else:
            ok=True
        need(ok==expected and api.counts=={'previous_io':40},'V615_QPC_CONTROL:'+label)
        results[label]=ok
    return results


def main():
    baseline_path=V585/'run_dsat_poison28_supervisor_r585.py'
    baseline=pinned(baseline_path,'3f8dae748e0ff90a026b17c722eccb7147f00511be4cd304f43750d42cd43bcd')
    old_path=V544/'run_dsat_poison28_supervisor_r544.py'
    old=pinned(old_path,'46f759e6072289770cc344e1a6e37541b8e2bacb5a57521fa1f3489069206c39')
    t20_path=V614/'run_dsat_poison28_supervisor_r614.py'
    t20=pinned(t20_path,'1d7913a0bf0f1e76458915c498910b1828f35df5fceea052b92e971f52108827')
    t20_ref_path=V614/'readback_component.actual.json'
    t20_ref_raw=pinned(t20_ref_path,'fe80c0345b29da73a73f33f671e4aad5fb8cd7fec23673fc9f48235b9535f9c4')
    reader=json.loads(t20_ref_raw)['reader']
    payload=pinned(Path(reader['path']),reader['sha256'])
    t20_helper_path=V614/'stage_and_check.py'
    t20_helper_raw=pinned(t20_helper_path,'a03195eba89c7273a9a2dd92e91d584aedc44dd42bb82c907ea09c892bbf0cb0')
    t20_helper=import_functions(t20_helper_raw,{'need','stage','extract','controls'})
    floor_helper_path=V585/'prepare_floor_correction.py'
    floor_helper_raw=pinned(floor_helper_path,'1c15129e0689667a7aaec9adb6a5ee7c64e3814c4c65149b2efabced48293836')
    floor_helper=import_functions(floor_helper_raw,{'check','method_from','admitted'})
    floor_helper['SimpleNamespace']=SimpleNamespace
    candidate=rebuild(baseline,t20_helper,payload)
    need(same_method(candidate,baseline,'PolicyValidator','require_runtime_read_floor') and
         not same_method(candidate,t20,'PolicyValidator','require_runtime_read_floor'),
         'V615_CORRECTED_FLOOR_EXACT_ADOPTION')
    for cls,method_name in (('ExplicitIO','call'),('WindowsApi','call'),
                            ('PolicyValidator','read_hashed'),('T20ReadbackBudget','call')):
        need(same_method(candidate,t20,cls,method_name),'V615_EXISTING_METER_CHANGED:'+cls)
    target=HERE/NEW
    compile(candidate,str(target),'exec')
    floor_results=floor_controls(old,candidate,floor_helper)
    out=t20_helper['extract'](candidate)
    phase=t20_helper['controls'](out,V446/'phase_files'/'run')
    need(phase==json.loads(t20_ref_raw)['controls'],'V615_PHASE_CONTROL_REGRESSION')
    qpc=room_controls(candidate,out)
    v585=V585/'read_floor.actual.json'
    prior_raw=pinned(v585,'8caede7bffb34110435efb07a2f2de1e55665767d33e448a7f5b15f3e3892652')
    prior=json.loads(prior_raw)['V543_152_catalogue_static_price']
    t20_seen=phase['eight_actual_v446_files']
    joint={'older_152_catalogue_requested_bytes':prior['requested_bytes_minimum'],
           'V446_positive_phase_request_bytes':t20_seen['read_requested'],
           'partial_conditional_read_requests':prior['requested_bytes_minimum']+t20_seen['read_requested'],
           'partial_conditional_read_attempts':prior['minimum_explicit_call_attempts']+t20_seen['calls'],
           'current_fixture_stage_QPC_upper':t20_seen['calls']+1,
           'conditional_scope':'Reference catalogue plus successful existing fixture path. Formal provider, image, child, failure and final receipt costs remain separate.'}
    need(joint['partial_conditional_read_requests']==47611921 and
         joint['partial_conditional_read_attempts']==3054,'V615_CURRENT_CONDITIONAL_SUM')
    write_new(target,candidate)
    result={'schema':'g2-v615-r47-joined-read-budget/1','state':'CURRENT_R47_FLOOR_AND_T20_JOINED_UNPUBLISHED',
            'V585_source':ref(baseline_path,baseline),'V585_floor_ledger':ref(v585,prior_raw),
            'V614_source':ref(t20_path,t20),'V614_controls':ref(t20_ref_path,t20_ref_raw),
            'new_supervisor':ref(target,candidate),'scope':ref(HERE/'SCOPE.md',(HERE/'SCOPE.md').read_bytes()),
            'floor_controls':floor_results,'phase_controls':phase,'qpc_headroom_controls':qpc,
            'named_partial_joint_read':joint,'formal_R2_approved':None,'qualified_for_dispatch':False,
            'formal_28_54':'NOT_RUN','formal_native_starts':0,'formal_native_remaining':1,'protected_publications':0}
    proof=HERE/'joined_readback.actual.json'
    write_new(proof,(json.dumps(result,indent=2,ensure_ascii=False)+'\n').encode())
    print(json.dumps({'state':result['state'],'controls':len(floor_results)+len(phase)+len(qpc),'named_partial':joint}))


if __name__=='__main__':
    main()
