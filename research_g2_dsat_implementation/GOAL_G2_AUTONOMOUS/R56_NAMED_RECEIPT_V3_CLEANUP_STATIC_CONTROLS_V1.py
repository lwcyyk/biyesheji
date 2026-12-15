"""Model only the staged cleanup condition and its save-before-close order."""
import ast,copy,json
from pathlib import Path
from types import SimpleNamespace
R=Path(__file__).resolve().parent
D=R/'R56_NAMED_RECEIPT_ISSUER_LIVE_CONTROL_V2'
text=(D/'supervisor.py').read_text();tree=ast.parse(text)
node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='custody_finish')
code=compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),'<cleanup model only>','exec')
class Retain(Exception):pass
rows=[]
base_result={'guard_same_original_identity':True,'guard_both_streams_eof':True,'guard_original_handle_closed':True,
 'guard_final':{'closed':109,'sections_closed':20,'role_process_starts':4,'role_results':4},
 'custody_native_packet_count':4,'guard_terminal':{'created':'10','exited':'20'},
 'custody_native_role_terminals':[{'pid':i+1,'created':'11','exited':'19','stdout_eof':True,'stderr_eof':True} for i in range(4)]}
refs=[{'path':'MODEL/'+str(i),'identity':str(i+1).zfill(48),'bytes':7,'links':1,'attributes':32} for i in range(109)]
def case(name,change=None,expected_release=False,metadata_change=False,close_unknown=False):
    result=copy.deepcopy(base_result)
    if change:change(result)
    custody={'copies':[{'index':i,'handle':i+1000} for i in range(109)],'live_handles':109,'peak_handles':109,
     'first':[{'index':i,**row} for i,row in enumerate(refs)],'final':[],'closes':[],'native_calls':0,'read_requests':0}
    events=[];calls=[];saved=[]
    def metadata(handle,reference):
        value={k:reference[k] for k in ('identity','bytes','links','attributes')}
        if metadata_change:value['identity']='f'*48
        return value
    def save(name,body):
        value=json.loads(body);saved.append(value);events.append('SAVE_FSYNC_MODEL')
        assert value['guard_final']==result['guard_final'] and value['role_packet_count']==result['custody_native_packet_count']
        return {'bytes':len(body),'model':True}
    def close(handle):
        events.append('CLOSE_MODEL');calls.append(handle)
        return not close_unknown
    env={'result':result,'custody':custody,'held_rows':refs,'custody_metadata':metadata,
     'custody_charge':lambda **kwargs:None,'custody_retain':lambda reason:(_ for _ in ()).throw(Retain(reason)),
     'save_raw':save,'json':json,'k':SimpleNamespace(CloseHandle=close),'ctypes':SimpleNamespace(get_last_error=lambda:6)}
    exec(code,env);reason=None
    try:env['custody_finish']()
    except Retain as error:reason=str(error)
    released=custody['live_handles']==0
    assert released==expected_release,(name,reason)
    assert len(calls)==len(set(calls)),name
    if released:
        assert len(calls)==109 and events[0]=='SAVE_FSYNC_MODEL' and len(saved)==1
    if reason=='CHILD_TERMINALS_UNCONFIRMED':assert calls==[] and saved==[]
    if close_unknown:assert len(calls)==1 and events[0]=='SAVE_FSYNC_MODEL'
    rows.append({'name':name,'released':released,'retained_reason':reason,'known_live_copies':custody['live_handles'],
                 'close_attempts':len(calls),'saved_before_close':bool(saved),'Windows_calls':0})
case('four_known_actual_children',expected_release=True)
def zero(r):
    r['guard_final'].update(role_process_starts=0,role_results=1)
    r['custody_native_packet_count']=1;r['custody_native_role_terminals']=[]
case('zero_children_one_pid_zero_failure_packet',zero,True)
def partial(r):
    r['guard_final'].update(role_process_starts=1,role_results=1)
    r['custody_native_packet_count']=1;r['custody_native_role_terminals']=r['custody_native_role_terminals'][:1]
case('one_actual_child_known_terminal_failure',partial,True)
case('started_child_missing_terminal',lambda r:r['custody_native_role_terminals'].pop())
case('report_count_mismatch',lambda r:r['guard_final'].update(role_results=3))
case('guard_sources_unclosed',lambda r:r['guard_final'].update(closed=108))
case('guard_sections_unclosed',lambda r:r['guard_final'].update(sections_closed=19))
for key in ('guard_same_original_identity','guard_both_streams_eof','guard_original_handle_closed'):
    case(key+'_missing',lambda r,k=key:r.update({k:False}))
case('child_exit_time_unknown',lambda r:r['custody_native_role_terminals'][0].update(exited='0'))
case('child_stdout_eof_missing',lambda r:r['custody_native_role_terminals'][0].update(stdout_eof=False))
case('child_stderr_eof_missing',lambda r:r['custody_native_role_terminals'][0].update(stderr_eof=False))
case('source_metadata_changed',metadata_change=True)
case('unknown_close_no_retry',close_unknown=True)
record={'schema':'r56-named-v3-cleanup-static-controls/1','state':'PASS_PURE_CLEANUP_CONTROLS','cases':rows,
 'case_count':len(rows),'Windows_calls':0,'candidate_or_receiver_starts':0,'formal_native_starts':0,
 'source_success_claim':'no change; these models establish only cleanup admission and recording order'}
with (D/'cleanup_static_controls.json').open('x') as f:json.dump(record,f,indent=2);f.write('\n')
print(json.dumps({'state':record['state'],'cases':len(rows),'Windows_calls':0,'candidate_starts':0}))
