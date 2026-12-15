"""Stage the supervisor reader and verify it against retained V446 files."""

import ast
from hashlib import sha256
import json
import os
from pathlib import Path
import stat


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
V544=BASE/'G2_V544_R47_RUNTIME_FLOOR_ADMISSION_CANDIDATE_V1'
V446=BASE/'G2_V446_R47_CHECKPOINT_PREDEBIT_GUARD_V1'
DRIVER=BASE/'G2_V457_REGRESSION_PROTECTED_PREPARATION_V1'/'r47_sources'/'r47_code'/'test_dsat_runner_poison_classification.py'


def need(value,label):
    if not value:
        raise ValueError(label)


def ref(path,raw):
    return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}


def pinned(path,digest):
    raw=path.read_bytes()
    need(sha256(raw).hexdigest()==digest,f'R47_PIN_CHANGED:{path.name}')
    return raw


def new(path,raw):
    with path.open('xb') as f:
        need(f.write(raw)==len(raw),'SHORT_EVIDENCE_WRITE')


def stage(raw,reader):
    text=raw.decode('utf-8')
    nl='\r\n' if '\r\n' in text else '\n'
    def edit(old,new):
        old=old.replace('\n',nl)
        need(text.count(old)==1,f'R47_CHANGE_SITE:{old[:67]}')
        return text.replace(old,new.replace('\n',nl),1)

    text=edit('import struct','import stat\nimport struct')
    text=edit('run_dsat_poison28_supervisor_r544.py','run_dsat_poison28_supervisor_r614.py')
    text=edit('class WindowsApi:',reader.decode('utf-8').rstrip()+'\n\n\nclass WindowsApi:')
    marker='        policy["_policy_sha256"] = hashlib.sha256(raw).hexdigest()'
    text=edit(marker,'        phase_limits=policy.get("t20_parent_readback_limits")\n'
              '        require(type(phase_limits) is dict and set(phase_limits)=={"calls","read_requested_bytes"},\n'
              '                "T20_PARENT_BUDGET_REQUIRED")\n'
              '        approved=rows[1]["approved_maximum"]\n'
              '        for name,cap in phase_limits.items():\n'
              '            require(positive_int(cap,"T20_PARENT_LIMIT_REQUIRED")<=\n'
              '                    positive_int(approved.get("t20_parent_"+name),"T20_PARENT_LIMIT_UNAPPROVED"),\n'
              '                    "T20_PARENT_LIMIT_EXCEEDS_APPROVAL")\n'
              '        policy["_t20_driver_output_root"]=child["output_root"]\n'+marker)
    text=edit('    terminal_memory_committed = False',
              '    terminal_memory_committed = False\n    t20_readback = None')
    marker='            terminal_memory_committed = True'
    text=edit(marker,'            if child.exit_code==0 and not job.termination_requested:\n'
              '                t20_meter=T20ReadbackBudget(policy["_explicit_io"],deadline.admit,policy["t20_parent_readback_limits"])\n'
              '                t20_readback=read_t20_terminal_evidence(policy["_t20_driver_output_root"],t20_meter)\n'
              '                output.append("T20_PHASE_READBACK",t20_readback)\n'+marker)
    text=edit('                "receipt_close_confirmation": "REQUIRES_EXTERNAL_EXIT_AND_FILE_OBSERVATION",',
              '                "T20_readback": t20_readback["state"] if t20_readback else "UNKNOWN",\n'
              '                "receipt_close_confirmation": "REQUIRES_EXTERNAL_EXIT_AND_FILE_OBSERVATION",')
    text=edit('                 and terminal_memory_committed and all(output.eof.values()) and job.closed_confirmed',
              '                 and terminal_memory_committed and t20_readback is not None and\n'
              '                 all(output.eof.values()) and job.closed_confirmed')
    return text.encode('utf-8')


def extract(candidate):
    tree=ast.parse(candidate)
    functions={'require','checked_path','t20_readback_file','t20_phase_cap','t20_check_phase','read_t20_terminal_evidence'}
    classes={'AdmissionError','ExplicitIO','T20ReadbackBudget'}
    fields={'T20_TERMINAL_PHASES','T20_TERMINAL_TAGS','T20_TERMINAL_COLUMNS','T20_TERMINAL_STATE_CAP'}
    nodes=[]
    for node in tree.body:
        if isinstance(node,ast.FunctionDef) and node.name in functions or isinstance(node,ast.ClassDef) and node.name in classes:
            nodes.append(node)
        elif isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id in fields for t in node.targets):
            nodes.append(node)
    need(len(nodes)==len(functions)+len(classes)+len(fields),'T20_EXACT_FUNCTIONS')
    env={'Path':Path,'os':os,'json':json,'stat':stat,'hashlib':__import__('hashlib')}
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'<R614-terminal-actual-definitions>','exec'),env)
    return env


def controls(env,root):
    maximum={'calls':500,'read_requested_bytes':131081}
    outputs={}
    def execute(name,admit,limits,scenario=None,expected=None):
        io=env['ExplicitIO']()
        io.phase='QPC_SCOPED_COST'
        meter=env['T20ReadbackBudget'](io,lambda:admit(meter),limits)
        original=env['t20_readback_file']
        if scenario:
            def injected(path,cap,budget):
                raw,identity=original(path,cap,budget)
                if path.name=='STATE_WITNESS.json':
                    witness=json.loads(raw)
                    files=witness['T20_phase_seals']['files']
                    if scenario=='bad_digest':
                        files['T20_V01_PRIMARY.json']['sha256']='0'*64
                    else:
                        del files['T20_V02_CLEANUP.json']
                    raw=json.dumps(witness,separators=(',',':')).encode()
                return raw,identity
            env['t20_readback_file']=injected
        try:
            try:
                result=env['read_t20_terminal_evidence'](root,meter)
            except env['AdmissionError'] as error:
                need(str(error)==expected,f'R614_UNEXPECTED_CONTROL_STOP:{name}:{error}')
                result={'refused':str(error)}
            else:
                need(expected is None,f'R614_NEGATIVE_CONTROL_PASSED:{name}')
        finally:
            env['t20_readback_file']=original
        counted=io.snapshot()['totals']
        need(not meter.live and counted.get('attempts',0)==meter.calls and
             counted.get('read_requested',0)==meter.requested,f'R614_METER_OR_OWNERSHIP:{name}')
        outputs[name]={'result':result,'calls':meter.calls,'read_requested':meter.requested,'live':meter.live}

    accept=lambda _:None
    execute('eight_actual_v446_files',accept,maximum)
    execute('wrong_digest',accept,maximum,'bad_digest','T20_RESULT_ALIAS_LENGTH_OR_SHA')
    execute('missing_cleanup',accept,maximum,'missing_cleanup','T20_RESULT_INDEX_INCOMPLETE')
    execute('before_open_expired',lambda _:env['require'](False,'SUPERVISOR_DEADLINE'),maximum,None,'SUPERVISOR_DEADLINE')
    execute('after_open_expired',lambda m:env['require'](not m.live,'SUPERVISOR_DEADLINE'),maximum,None,'SUPERVISOR_DEADLINE')
    execute('request_over_cap',accept,maximum|{'read_requested_bytes':1},None,'T20_READBACK_BYTE_CAP')
    execute('close_reserved_call_cap',accept,maximum|{'calls':1},None,'T20_READBACK_CALL_CAP')
    return outputs


def main():
    root=V446/'phase_files'/'run'
    state=root/'STATE_WITNESS.json'
    observed=pinned(state,'7540eb6fd6cae166a166daded9c2a742ae8c0e25fead90785cb5d307f61a74bf')
    fixture=V446/'fixture.actual.json'
    saved=pinned(fixture,'6c93c26f9308bfa8cf4cda9adf7558e29765e73f29d2f89a673f07b73592da56')
    predecessor=V544/'run_dsat_poison28_supervisor_r544.py'
    raw=pinned(predecessor,'46f759e6072289770cc344e1a6e37541b8e2bacb5a57521fa1f3489069206c39')
    driver=pinned(DRIVER,'0ea192f97dd639e94666985eeff8acae89fa0b804f077bb4b649676ad4025d49')
    need(b'T20_phase_seals' in driver and b'DRIVER_SHA = "0ea192f97dd639e94666985eeff8acae89fa0b804f077bb4b649676ad4025d49"' in raw,
         'CURRENT_PROTECTED_DRIVER_BINDING')
    reader=HERE/'phase_readback.py.txt'
    reader_raw=reader.read_bytes()
    candidate=stage(raw,reader_raw)
    target=HERE/'run_dsat_poison28_supervisor_r614.py'
    compile(candidate,str(target),'exec')
    receipt=controls(extract(candidate),root)
    positive=receipt['eight_actual_v446_files']['result']
    need(positive['state']=='ALL_EIGHT_T20_PHASE_FILES_READ_BACK' and len(positive['files'])==8 and
         positive['state_witness_sha256']==sha256(observed).hexdigest(),'ALL_V446_PHASES_REQUIRED')
    need(receipt['after_open_expired']['calls']>receipt['before_open_expired']['calls']==0 and
         not receipt['after_open_expired']['live'],'DEADLINE_CLOSE_NOT_RETAINED')
    new(target,candidate)
    summary={'schema':'g2-v614-r47-terminal-readback-component/1','state':'CURRENT_SUPERVISOR_T20_TERMINAL_READER_STAGED',
             'V544':ref(predecessor,raw),'driver_preserved':ref(DRIVER,driver),'V446':ref(fixture,saved),
             'state_witness':ref(state,observed),'reader':ref(reader,reader_raw),'supervisor_candidate':ref(target,candidate),
             'controls':receipt,'formal_28_54':'NOT_RUN','formal_R56':'NOT_RUN','formal_native_starts':0,
             'formal_native_remaining':1,'formal_R2_approved':None,'qualified_for_dispatch':False}
    new(HERE/'readback_component.actual.json',(json.dumps(summary,indent=2,ensure_ascii=False)+'\n').encode())
    print(json.dumps({'state':summary['state'],'calls':positive['file_io_calls'],
                      'request_bytes':positive['read_requested_bytes'],'controls':len(receipt)}))


if __name__=='__main__':
    main()
