"""SC2 bounded instance of the preserved A/AB and B interfaces; costs are model units."""
import copy,json,tempfile
from pathlib import Path
import workbench as wb
def scenario():
    c=wb.read(wb.FILES['simple_acquisition'])
    for ix,(world,v) in enumerate(c['worlds'].items()):
        v['budgets']['approvals']=2
        paths=v['paths']
        v['paths']={'job_z':dict(paths['job_x'],grants=['z']),
                    'keep_x':dict(paths['keep_z'],grants=['x']),
                    'keep_y':dict(paths['keep_z'],grants=['y'])}
        for tag,row in v['paths'].items():
            row['delegate']=dict(row['delegate'],interface='delegate_'+tag)
        for rec in list(v['tasks'].values())+list(v['credentials'].values()):rec['account']='study_account'
        other='xy'[ix];common='yx'[ix]
        rz=v['revocations']['z']
        v['revocations']={'z':dict(rz,affects=sorted(['z',common])),
           'extra':dict(v['revocations']['x'],affects=[other],coverage='all_material')}
        for k,r in v['revocations'].items():r['evidence']='controlled-fixture:'+k
    c['account']='study_account'
    c['budget']['approvals']=2
    return c
def plan():
    x=scenario()
    with tempfile.TemporaryDirectory() as d:
        f=Path(d)/'input.json';f.write_text(json.dumps(x),encoding='utf8')
        a=wb.offline('a_cli.py','solve',f,'--method','AB1')
        return a

def observed_path(plan,slots,realm):
    from auth_lifecycle.a.compiler import compile_model
    policy=plan['result']['policy']
    if plan['evaluation']['policy_check']!='ACCEPTED' or policy['action']!='probe:z_native':
        raise RuntimeError('SC2_NO_AUTHORIZED_PROBE')
    # Issuer facts are available only from the separately approved test client.
    # This mapping is limited to a controlled realm with independently obtained sessions.
    views={slot:realm.inspect(cid,realm.sessions[cid][0]) for slot,cid in slots.items()}
    if not all(v.get('active') and v.get('sub')==realm.sub and
               v.get('iss')==realm.issuer and 'updates.read' in v.get('scope','').split()
               for v in views.values()):raise RuntimeError('SC2_EVIDENCE_UNKNOWN')
    if len({v.get('sid')for v in views.values()})!=2 or any(not v.get('sid')for v in views.values()):
        raise RuntimeError('SC2_UNCONFIRMED_SESSIONS')
    if {v.get('client_id') for v in views.values()}!={'publisher','reader'}:raise RuntimeError('SC2_UNSUPPORTED')
    obs='m0' if views['x']['client_id']=='reader' else 'm1'
    choice=policy['children'][obs]['action']
    conf=compile_model(scenario()).bundle['catalog'][choice]['configuration']
    channels=[q[-1]for q in conf if q in ('keep_x','keep_y')]
    if len(channels)!=1 or slots[channels[0]]!='reader':raise RuntimeError('SC2_PATH_CONFLICT')
    return dict(observation=obs,choice=choice,configuration=conf,selected=slots[channels[0]],scope='controlled two-client realm; dependency checked again after actual revocation')
