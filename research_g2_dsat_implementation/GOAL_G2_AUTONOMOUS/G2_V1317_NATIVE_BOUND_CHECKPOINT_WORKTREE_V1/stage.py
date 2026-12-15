from hashlib import sha256
import json
import os
from pathlib import Path


def digest(data):
    return sha256(data).hexdigest()


def ref(path, data):
    return {"path": str(path.resolve()), "bytes": len(data), "sha256": digest(data)}


def checked(path, expected):
    data = path.read_bytes()
    assert digest(data) == expected, path
    return ref(path, data)


def read(info):
    path = Path(info["path"])
    body = path.read_bytes()
    assert all(info[k] == v for k, v in ref(path, body).items()), path
    return body


def doc(info):
    return json.loads(read(info))


def encode(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def create(path, data):
    with path.open("xb") as stream:
        assert stream.write(data) == len(data)
        stream.flush()
        os.fsync(stream.fileno())
    assert path.read_bytes() == data


ROOT=Path(__file__).resolve().parent.parent
HERE=Path(__file__).resolve().parent
ledger=checked(ROOT/"G2_V1315_PARTIAL_LEDGER_V1.json","8f734d68e24f9fd22bb0f3001f22d70ad5769d47cb45986b594405b0126272e1")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1315'
assert prior['acceptance']['sha256']=='13c4e8b722e2104bc7e9bfe905898030217f758720f11f1ea2211123b357ea86'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
import ast
import threading
from contextlib import ExitStack
from types import SimpleNamespace as NS
from functools import wraps
from copy import deepcopy
scope=checked(ROOT/'G2_V1316_NATIVE_TERMINAL_PRODUCER_CONSUMER_CASE_V1'/'SCOPE.md','5470af73c4fe7b3f778453e0491cf15b5163d569e13d7570f0f006cb7444dfa3')
previous=a['native_V1150_current_console_draft_and_ordinary_source_window']
route_ref=previous['source_route']
assert route_ref['sha256']=='379adb44cf3688b642c511764d68be78c501f2e1097be97e033f7adb50caffa3'
route=doc(route_ref)
units=route['selected_components']
pair=a['native_V1291_to_V1298_management_ack_and_terminal_wait']['worktree']
base=doc(previous['unapproved_base'])
assert not base['dispatch_enabled'] and base['formal_approved_resources']==a['formal_approved_resources']
assert not route['formal_dispatch_allowed'] and len(base['runtime_sources'])==167
pins={'Observer':'00d2b12192f3180bd9784fcd48b07f986e4b0fa474f2681c690191e3dcd07790',
      'PositiveDriver':'0f301c8030bdd4d016d97abdbcaf33bfdb645887749d3f576339cf26ad10a9c6',
      'PositiveManager':'2fd57eb9daad900beb01853f53e9ca61d712fde8043d3b2f67f2a114a3ad95ef',
      'AuthorityTerminalStreamEvidence':'8740d1e144d13b6c7bdd4ae79649900931e10ec38b5f249481419937a4c4cd51',
      'AuthorityReceiptSeal':'5b73a8fdbda23657548c038a7c91e74d924bd585b53b2c222e1ba8e082f23599',
      'WindowsHostSDK':'1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d'}
for key,h in pins.items():
    assert units[key]['sha256']==h
    read(units[key])
published={k:units[k] for k in ('Observer','PositiveDriver','PositiveManager','LateManagerPlan')}
prior={**published,'PositiveManager':pair['manager']['local'],'LateManagerPlan':pair['binder']['local']}
assert prior['PositiveManager']['sha256']=='9ed50d1942d2fc61ca849930337364e5bfb12d3872613b6c01f715a820c51257'
assert prior['LateManagerPlan']['sha256']=='0a6be689347c119330fc152c07ebacf561835c5c2ecc09c53385bd98fd62d7cc'
for t in prior.values():read(t)
def node(src,name):
    return next(t for t in ast.parse(src).body if getattr(t,'name',None)==name)
def subset(info,names,env):
    src=read(info)
    nodes=[node(src,k) for k in names]
    exec(compile(ast.Module(body=nodes,type_ignores=[]),info['path'],'exec',dont_inherit=True),env)
    return NS(**{k:env[k] for k in names})
def lib(info):
    env={'__name__':'_isolated_data_functions_','__file__':info['path']}
    exec(compile(read(info),info['path'],'exec',dont_inherit=True),env)
    return NS(**{k:x for k,x in env.items() if not k.startswith('__')})
proof_api=lib(units['AuthorityTerminalStreamEvidence'])
assert proof_api.ROLES==('observer','issuer','entry') and proof_api.LANES==('stdout','stderr')
sdk_tree=node(read(units['WindowsHostSDK']),'Win32')
def submethod(owner,k):return next(x for x in owner.body if getattr(x,'name',None)==k)
def result_fields(name):
    fn=submethod(sdk_tree,name)
    r,=[x for x in ast.walk(fn) if isinstance(x,ast.Return)]
    return [k.value for k in r.value.keys]
identity_fields=result_fields('identity')
assert identity_fields==['identity','bytes','directory']
terminal_fields=result_fields('terminal_fingerprint')
assert set(terminal_fields)=={'pid','created','exited','image','in_job','image_and_job_observed','same_original_handle'}
def wire(x):return (json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':'))+'\n').encode('ascii')
def fake_id(i):return f'{i:048x}'

case_ref=checked(ROOT/'G2_V1316_NATIVE_TERMINAL_PRODUCER_CONSUMER_CASE_V1'/'counterexample.json','c60be30aad0c478be2e62809850df7b64acc1e8b5a4c4d7233dc6b3fbfbeb90e')
case=doc(case_ref)
assert case['anchor']==ledger and case['prior']==prior and case['scope']==scope and case['protected']==published
assert case['verifier']==units['AuthorityTerminalStreamEvidence']
assert case['state']=='REPRODUCED_STATE_AND_TWO_MISSING_PATHS'
assert [x['verified_lanes'] for x in case['published_and_isolations']]==[0,0,0,6]
harness=lib(case['program'])

import difflib
def change(source,find,replacement):
    assert source.count(find)==1,find
    return source.replace(find,replacement,1)
def variables(src):
    return {x.name:ast.dump(x) for x in ast.parse(src).body if isinstance(x,(ast.FunctionDef,ast.ClassDef))}
old={k:read(v).decode('utf-8') for k,v in prior.items()}
normal='Observer';driver='PositiveDriver';mgr='PositiveManager';binder='LateManagerPlan'
obs=change(old[normal],"        if extra:value.update(extra)","""        if extra is not None:
            require(type(extra) is dict and
                    {'state','schema','automatic_retries','issuer','entry','resume_issued','formal_acceptance'}.isdisjoint(extra),
                    'OBSERVER_CHECKPOINT_RESERVED_FIELD')
            value.update(extra)""")
obs=change(obs,"result={'state':'ORIGINALS_TERMINAL_STREAMS_COMPLETE',","result={'terminal_state':'ORIGINALS_TERMINAL_STREAMS_COMPLETE',")
obs=change(obs,"result['inner_'+lane]={**actual,'sha256':digest.hexdigest(),'EOF':True}",
            "result['inner_'+lane]={**actual,'path':str(path),'sha256':digest.hexdigest(),'EOF':True}")
observer_hash=digest(obs.encode())
drv=change(old[driver],pins[normal],observer_hash)
driver_hash=digest(drv.encode())
management=change(change(old[mgr],pins[normal],observer_hash),pins[driver],driver_hash)
fresh={normal:obs,driver:drv,mgr:management,binder:old[binder]}
for k,text in fresh.items():
    compile(text,k,'exec',dont_inherit=True)
    assert variables(text).keys()==variables(old[k]).keys()
    if k in (driver,mgr):assert pins[normal] not in text and text.count(observer_hash)==1
assert management.count(driver_hash)==1 and pins[driver] not in management
assert drv.replace(observer_hash,pins[normal])==old[driver]
assert management.replace(driver_hash,pins[driver]).replace(observer_hash,pins[normal])==old[mgr]
assert {k for k,v in variables(obs).items() if variables(old[normal])[k]!=v}=={'LiveIssuerObservation'}
b1=node(old[normal],'LiveIssuerObservation')
b2=node(obs,'LiveIssuerObservation')
changed=[x.name for x in b2.body if type(x) is ast.FunctionDef and ast.dump(x)!=ast.dump(submethod(b1,x.name))]
assert changed==['checkpoint','finalize']
assert 'self.api.source_end_identity(pin,actual)' in obs and obs.count('self.api.source_end_identity(pin,actual)')==old[normal].count('self.api.source_end_identity(pin,actual)')
names={normal:'g2_native_live_observer_v1317.py',driver:'observer_driver.positive_v1317.py',
       mgr:'management_host.positive_candidate_v1317.py',binder:Path(pair['binder']['future_path']).name}
dest={k:Path(published[k]['path']).parent/names[k] for k in names}
assert not any(x.exists() for x in dest.values())
for k,link in units.items():
    if k in fresh:continue
    raw=read(link)
    for owner in (normal,driver,mgr,binder):
        for clue in (published[owner]['sha256'],Path(published[owner]['path']).name):
            assert all(clue.lower().encode(enc) not in raw.lower() for enc in ('ascii','utf-16-le')),k
supplement=route['current_eight_role_records']
assert all(supplement[k]['sha256']==published[k]['sha256'] for k in published)
assert base['driver']['sha256']==pins[driver]
for group in ('runtime_sources','observer_source_records','protected_role_objects'):
    hit,=[row for row in base[group] if row['sha256']==pins[normal]]
    assert hit['identity']==published[normal]['identity']
delta={k:dict(prior=len(old[k].encode()),candidate=len(text.encode()),published=published[k]['bytes'],
               blocks_64k=(len(text.encode())+65535)//65536) for k,text in fresh.items()}
draft=deepcopy(base)
def local_only(k):
    return dict(path=str(dest[k]),bytes=delta[k]['candidate'],sha256=digest(fresh[k].encode()),identity=None)
draft['driver']=dict(role=driver,**local_only(driver))
for group in ('runtime_sources','observer_source_records','protected_role_objects'):
    draft[group]=[({**({'role':normal} if group!='runtime_sources' else {}),**local_only(normal)}
                    if r['sha256']==pins[normal] else r) for r in draft[group]]
assert all(published[k]['identity'] not in json.dumps(draft) for k in (normal,driver))
assert not draft['dispatch_enabled'] and draft['formal_approved_resources']==a['formal_approved_resources']
assert len(draft['runtime_sources'])==167 and not draft['issuer_formal_contract']['formal_resources_approved']
draft['document_state']='WORKTREE_BEFORE_PUBLICATION_UNAPPROVED_MISSING_IDENTITIES'
diff=''.join(''.join(difflib.unified_diff(old[k].splitlines(True),fresh[k].splitlines(True),Path(prior[k]['path']).name,names[k],n=1))
       for k in (normal,driver,mgr))
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

def kept(name,data):
    path=HERE/name
    create(path,data)
    return ref(path,data)
def main():
    assert not any((HERE/names[k]).exists() for k in (normal,driver,mgr))
    candidates={k:kept(names[k],fresh[k].encode()) for k in (normal,driver,mgr)}
    candidates[binder]=prior[binder]
    components={k:dict(local=row,prior=prior[k],last_published=published[k],future_path=str(dest[k]),future_identity=None)
        for k,row in candidates.items()}
    for k,item in components.items():assert read(item['local'])==fresh[k].encode()
    proposal=kept('unapproved_inputs.json',encode(draft))
    changes=kept('producer.patch',diff.encode())
    smoke=harness.before_after(candidates)
    assert smoke['verified_lanes']==6 and smoke['external_edits']==0 and smoke['issue'] is None
    assert smoke['seal_state']=='CLOSED_COMPLETE'
    record=dict(schema='g2-v1317-fixed-checkpoint-producer-and-bindings/1',anchor=ledger,scope=scope,
        state='WORKSPACE_RECEIPT_SHAPE_REPAIRED_UNPUBLISHED',case=case_ref,builder=ref(Path(__file__),Path(__file__).read_bytes()),
        components=components,modified_methods=changed,base=previous['unapproved_base'],draft=proposal,patch=changes,
        corrected_data_control=smoke,widths=delta,prior_route=route_ref,consuming_verifier=case['verifier'],
        limits=['Receipt data controls only. No issuer, manager, user decision, protected publication or formal authority.',
                'Base plan remains an unapproved inventory template. No identity, ACL or protected readback is carried over for replacements.',
                'Only names and digest literals in the 34 selected components were checked for additional bindings. Source continuity and current certificates remain open.'],
        formal_approved_resources=a['formal_approved_resources'],formal_native_starts=0,formal_native_remaining=1,
        formal_dispatch_allowed=False,protected_published=False,role_starts=0,protected_writes=0)
    seal('worktree.json',record)
if __name__=='__main__':main()
