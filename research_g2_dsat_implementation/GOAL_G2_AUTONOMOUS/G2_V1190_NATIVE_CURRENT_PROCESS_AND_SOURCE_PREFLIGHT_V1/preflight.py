"""Current ordinary owner and source checks, without process creation."""
import ast,sys,types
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
ledger=checked(ROOT/"G2_V1187_PARTIAL_LEDGER_V1.json","dd5dada41a04ce63a1ee7cc8968957ef646924f04adbae29ab7a45f456144718")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1187'
assert prior['acceptance']['sha256']=='d7c2f22c8d815cfa0c7a445301bfd758628be4484dc3c7fbb6ebdadad254331f'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
receipt=checked(ROOT/'G2_V1189_NATIVE_OUTSIDE_CONTROL_REPAIR_V1/failure_and_repair.json',
                'e6ae2cd88ec8bc5553e83781e7974adabb5c07e1ea1a2aa16016c651d7dc71b5')
repair=doc(receipt)
assert repair['anchor']==ledger and repair['V1188_attempts_remaining']==0
fixed=repair['repaired']
src=read(fixed)
top=ast.parse(src)
# Load only shared input definitions, token/source checks and the existing SDK.
forbidden={'owner','collector','named_controls'}
top.body=[n for n in top.body if not (isinstance(n,ast.FunctionDef) and n.name in forbidden)]
env={'__file__':fixed['path'],'__name__':'_outside_identity_only'}
exec(compile(top,fixed['path'],'exec',dont_inherit=True),env)
assert not (set(env)&forbidden)
assert 'creator_elevation' not in src.decode()
assert env['sdk_info']==repair['SDK']
sdk=env['sdk']
mod=env['load'](env['preflight'],'_source_preflight_1190')
refs,roles,draft,_=mod.setup()
support=mod.module(refs['publisher_support'],'_ordinary_actor_1190')
helpers=mod.module(refs['helper'],'_ordinary_holder_1190')
assert draft['dispatch_enabled'] is False
limits=env['spec'](0)
limits['R4'].update(files=0,directories=0)
assert limits['R1']['process_starts']==0
intent=HERE/'preflight.intent.json'
create(intent,encode(dict(schema='g2-v1190-local-identification-control/1',source=ref(Path(__file__),Path(__file__).read_bytes()),
         predecessor=receipt,ordinary_start_limit=0,api_process_creation_allowed=False,limits=limits,
         attempts=1,automatic_retries=0,protected_writes=0,credential_reads=0)))
result=dict(schema='g2-v1190-local-original-identification-result/1',anchor=ledger,intent=ref(intent,intent.read_bytes()),
            repaired_source=fixed,formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,
            formal_R56='NOT_RUN',formal_28_54='NOT_RUN',automatic_retries=0,protected_writes=0,
            future_test_attempts_allocated=0,child_creations=0,ordinary_attempts_remaining=0,
            scope='Only the current host, ordinary primary identity, live same-handle PID test and frozen source roster. No attempt to run the failed external case.')
stage='sdk'
try:
    api=sdk.Win32(sdk.new_budget(limits))
    cut=api.budget.work_until_ns
    hard=api.budget.tail_until_ns
    stage='identity'
    initial=api.budget.snapshot()
    lib=env['configure'](api)
    assert lib.actor['pid']==os.getpid() and not lib.actor['exited']
    assert not hasattr(api,'creator_elevation')
    result['normal']=dict(actor=lib.actor,pre_creation_api=True,token_type=1,elevation=0,owner_match=True,
                          no_appcontainer=True,after=api.budget.snapshot())
    stage='wrong-pid'
    api.budget.charge('current_process_negative_control')
    current=types.SimpleNamespace(value=api.GetCurrentProcess())
    try:env['original_identity'](api,current,os.getpid()+1)
    except RuntimeError as e:
        assert str(e)=='ORIGINAL_PID_CHANGED'
        result['negative_pid']=str(e)
    else:raise AssertionError('PID comparison')
    stage='sources'
    with support.ordinary_actor(sdk,api) as (actor,ordinary), helpers.Holder() as held:
        assert actor==lib.actor
        published,observer,recheck=mod.acquire_sources(api,ordinary,held,refs,roles,draft)
        assert digest(published)==env['binding']['old']['sha256'] and digest(observer)==env['obs_info']['sha256']
        before=len([h for h in held.objects if not h.closed])
        pins=dict(repaired=fixed,reader=env['binding']['worktree'],observer=env['obs_info'],SDK=env['sdk_info'],
                  definition=env['preflight'],binding=env['selection']['binding'],scope=receipt)
        additional=env['pin_together'](api,held,pins)
        guarded=[h for h in held.objects if not h.closed]
        assert len(guarded)==before+len(pins) and before>=167
        result['acquisition']=api.budget.snapshot()
        stage='recheck'
        recheck()
        for h,identity in additional:api.source_end_identity(h,identity)
        result['held_source_checks']=dict(roster=167,including_parents_and_guards_before=before,additional=pins,
                  additional_originals=[id_ for h,id_ in additional],while_held=len(guarded),
                  all_open=all(not h.closed for h in guarded),no_source_creations=api.budget.created_files==0)
        assert result['held_source_checks']['all_open']
        current_actor=env['ordinary_identity'](api)
        assert current_actor==actor
        result['work']=api.budget.snapshot()
        api.budget.cleanup=True
        recheck()
        for h,identity in additional:api.source_end_identity(h,identity)
        result['source_end']=api.budget.snapshot()
    stage='release'
    end=sdk.moment_ns()
    assert end<hard and all(h.closed for h in guarded)
    assert not api.budget.retained and api.budget.live_handles==api.budget.process_starts==api.budget.created_files==0
    result.update(state='PASS_REAL_CURRENT_HOST_PRECREATE_AND_SOURCE_SCOPE_ONLY',end_actor=current_actor,
                  end_ns=end,work_cutoff_ns=cut,hard_ns=hard,final=api.budget.snapshot(),closed_all=True,
                  explicit_requests=api.budget.request_account())
except BaseException as error:
    import traceback
    result.update(state='UNKNOWN_NO_RETRY',stage=stage,issue=str(error),traceback=traceback.format_exc()[-1400:])
target=HERE/'preflight.actual.json'
create(target,encode(result))
print(json.dumps([ref(target,target.read_bytes()),ref(intent,intent.read_bytes()),result['state'],result.get('final'),result.get('traceback')]))
raise SystemExit(0 if result['state'].startswith('PASS_') else 2)
