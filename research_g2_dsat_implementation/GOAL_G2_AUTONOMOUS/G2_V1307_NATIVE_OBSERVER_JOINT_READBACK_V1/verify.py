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
ledger=checked(ROOT/"G2_V1300_PARTIAL_LEDGER_V1.json","6c0ba374fe1174a261ff2ae045ca181817f3a0ebaa5dbb19421538c329623235")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1300'
assert prior['acceptance']['sha256']=='b68a4bf63b3dd2684b1b33f9687ac6727750c951f9cdf308293dd0334551457d'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
import ast
import threading
scope=checked(ROOT/'G2_V1306_NATIVE_OBSERVER_FILE_ENVELOPE_V1'/'SCOPE.md','7159dc75ae0a76df166c0cefaf271837b5b1088c02f12ed2ca0d6af3e6b52420')
route=a['native_V1150_current_console_draft_and_ordinary_source_window']['source_route']
units=doc(route)['selected_components']
assert route['sha256']=='379adb44cf3688b642c511764d68be78c501f2e1097be97e033f7adb50caffa3'
pins=dict(PositiveDriver='0f301c8030bdd4d016d97abdbcaf33bfdb645887749d3f576339cf26ad10a9c6',
    Observer='00d2b12192f3180bd9784fcd48b07f986e4b0fa474f2681c690191e3dcd07790',
    WindowsHostSDK='1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d')
refs={k:checked(Path(units[k]['path']),v) for k,v in pins.items()}
driver,obs,sdk=[read(row).decode('utf8') for row in refs.values()]
pair=a['native_V1291_to_V1298_management_ack_and_terminal_wait']['worktree']
binder=pair['binder']['local'];manager=pair['manager']['local']
assert binder['sha256']=='0a6be689347c119330fc152c07ebacf561835c5c2ecc09c53385bd98fd62d7cc'
assert manager['sha256']=='9ed50d1942d2fc61ca849930337364e5bfb12d3872613b6c01f715a820c51257'
late=read(binder).decode()
read(manager)
prior_width=a['native_V1252_to_V1254_joint_clock_and_control_width']['widths']
widths=doc(prior_width)
assert prior_width['sha256']=='2f39ec39e033b468b49bd556250e5794b974fba2557c5c89ca952d28684fdd16'
assert widths['source_refs']['PositiveDriver']['sha256']==pins['PositiveDriver']
prior_reservation=doc(widths['baseline'])
old=prior_reservation['selected_observer_local_retention_bytes']
assert old==123875
def selected(source,names,env):
    nodes=[x for x in ast.parse(source).body if getattr(x,'name',None) in names]
    assert len(nodes)==len(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'<pinned definitions>','exec'),env)
    return env
Observer=selected(obs,['require','R7ObserverReservation'],dict(threading=threading))['R7ObserverReservation']
def recorder(folder,reservation):
    return selected(driver,['require','record'],dict(DIRECTORY=folder,observer_retention=reservation,
        PRIVATE_SDDL='UNUSED_LOCAL_FILE_ADAPTER',json=json,sha256=sha256))['record']
assert 'type(raw) is bytes and len(raw)<=32768' in driver and 'range(0,len(raw),8192)' in driver
assert 'return self.record(self.api, path, None, raw=body)' in driver
assert 'require(len(expected)<=8192' in obs and "path=self.directory/'issuer_birth_receipt.json'" in obs
assert "require(len(self.raw)+len(body)<=self.cap" in obs
assert 'EventCapture(self.api,pout,16384,events=True),EventCapture(self.api,perr,8192)' in obs
assert 'MAX_RECORD = 8192' in sdk and 'self.budget.charge("WriteFile", write=len(raw), tail=tail)' in sdk
assert 'self.api.write(self.pipes[1],raw)' in obs and 'len(raw)<4096' in obs
def callsites(src,pattern):
    calls=[n for n in ast.walk(ast.parse(src)) if isinstance(n,ast.Call) and ast.unparse(n.func)==pattern]
    return sorted(calls,key=lambda c:c.lineno)
def locations(src,names):return {k:[n.lineno for n in callsites(src,k)] for k in names}
checkpoints=[n.args[0].value for n in callsites(obs,'self.checkpoint')]
assert checkpoints==['CREATE_INTENT','ENTRY_ORIGINAL_ADOPTED','COMMIT_OBSERVED','CLOSED_COMPLETE','UNKNOWN_RETAINED']
assert [c.args[0].value for c in callsites(driver,'self.exchange')]==['manifest_ref','commit_refs','start_decision']
assert [ast.literal_eval(c.args[0].values[0]) for c in callsites(obs,'self.send')]==['ACK_ORIGINAL','COMMIT','START']
assert '4 < maximum_request <= sdk.MAX_RECORD' in driver and 'len(request) <= self.maximum_request' in driver
assert [ast.unparse(n.args[1]).split("'")[1] for n in callsites(driver,'record')]==['observer.unknown.json','observer.result.json']
assert len(callsites(obs,'self.record'))==2 and len(callsites(driver,'self.record'))==1
assert len(callsites(obs,'self.archive_raw'))==len(callsites(driver,'session.archive_raw'))==1
assert 'except KnownTerminalFailure as error:' in driver
callsites_index=dict(observer=locations(obs,['self.checkpoint','self.record','self.archive_raw','self.send']),
    driver=locations(driver,['self.record','record','session.archive_raw','self.exchange']))
cap=32768
normal=dict([('create_intent.json',cap),('entry_original_adopted.json',cap),
    ('issuer_birth_receipt.json',8192),('commit_observed.json',cap),
    ('observer.issuer.stdout.raw',16384),('observer.issuer.stderr.raw',8192),
    ('closed_complete.json',cap),('observer.result.json',cap)])
reserves=Observer.FAILURE_CAPS
all_slots={**normal,**reserves}
ceiling=sum(all_slots.values())
assert len(all_slots)==10 and sum(normal.values())==196608 and ceiling==262144
assert len(set(k.casefold() for k in all_slots))==10

from dataclasses import dataclass,field
from typing import Mapping
import ctypes
from ctypes import wintypes
actual=checked(ROOT/'G2_V1306_NATIVE_OBSERVER_FILE_ENVELOPE_V1'/'actual'/'outside.actual.json','c574aedd7a95a6f20f1dd2ea2f531b2bf695dfe2282f90a0bb72f087d70076f7')
run=doc(actual)
launch=doc(run['intent'])
assert run['anchor']==launch['anchor']==ledger and launch['scope']==scope and launch['driver']==refs
assert launch['sites']==callsites_index and run['normal']==normal and run['failure']==reserves
assert launch['script']['sha256']=='7956943a5e9a740cd700cf7659f30cc84c5f6500e4c8e59fe254c38ebeea81c9'
read(launch['script'])
assert run['state']=='CONTROLLED_WIDTHS_AND_FIRST_SHORT_WRITE_RETAINED'
assert run['role_starts']==run['protected_writes']==run['automatic_retries']==run['ordinary_remaining']==run['formal_native_starts']==0
assert [x['first'] for x in run['boundaries']]==['entry_original_adopted.json','observer.result.json']
assert [x['ceiling'] for x in run['boundaries']]==[123875,262143]
records=[actual,run['intent']]
amounts={}
for key in ['full','partial']:
    control=doc(run[key]);records.append(run[key])
    assert list(control['files'])==list(all_slots)
    assert control['all_handles_closed'] and control['repeat_failure_rejections']==2
    assert control['book']==dict(ceiling=262144,normal_limit=196608,normal_reserved=196608,failure_requested=reserves,failure_ceiling=65536)
    if key=='full':assert control['first'] is None
    else:
        assert control['first']['issue']=='LOCAL_FIRST_SHORT_WRITE'
        assert control['first']['reserved']['normal_reserved']==196608 and control['first']['reserved']['failure_requested']=={}
    expected=[]
    for j,(name,width) in enumerate(all_slots.items()):
        info=control['files'][name];records.append(info)
        assert Path(info['path']).name==name and Path(info['path']).parent.name==key
        short=key=='partial' and name=='observer.result.json'
        assert read(info)==bytes([65+j])*(width-8189*short)
        for offset in range(0,width,8192):
            expected.append(dict(leaf=name,offset=offset,requested=8192,returned=3 if short and offset==24576 else 8192))
    assert expected==control['writes'] and len(expected)==32
    assert control['requested']==sum(x['requested'] for x in expected)==ceiling
    assert control['retained']==sum(x['returned'] for x in expected)==sum(x['bytes'] for x in control['files'].values())
    amounts[key]=dict(requested=control['requested'],retained=control['retained'],files=len(control['files']),chunks=len(expected))
assert len(records)==24 and {Path(i['path']) for i in records}=={p for p in Path(actual['path']).parent.rglob('*') if p.is_file()}
# Only process the functions that perform local capacity arithmetic.
assigns={'BH_NONLOCAL_GROUPS','MANAGER_TERMINAL_RECORD_CAP','AUTHORITY_AND_MANAGER_KNOWN_OUTER_RESERVE','OWNER_FIELDS'}
parts=[n for n in ast.parse(late).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None) in assigns]
env={}
exec(compile(ast.Module(body=parts,type_ignores=[]),'<limits>','exec'),env)
rules=selected(late,['require','local_retention','retention_proof','require_retention','require_native_joint_bh',
                     'observer_owner_row','observer_reservation_proof','require_observer_reservation'],env)
comparison=a['native_V1252_to_V1254_joint_clock_and_control_width']['control_widths']
fixed=widths['six_group_reference'];mgr_limit=comparison['manager_retention']
assert fixed==prior_reservation['six_nonlocal_groups_in_current_selected_cap_scenario']
assert mgr_limit==1103406 and sum(fixed.values())==2003516
total=sum(fixed.values())+mgr_limit+ceiling
def join(amount,observer):
    return rules['require_native_joint_bh'](dict(joint_retained_bytes=amount,nonlocal_retained_bytes=fixed),
        {'R7':{'retained_bytes':mgr_limit}},{'R7':{'retained_bytes':observer}})
assert join(comparison['selected_joint'],old)==comparison['section_only']
joint=join(total,ceiling)
assert joint['remaining_bytes']==0 and total==3369066
try:join(total-1,ceiling)
except ValueError as error:assert str(error)=='NATIVE_BH_JOINT_CAPACITY'
else:raise AssertionError('one byte short')
# Replay only the numeric SDK meter, in memory. Each output includes the descriptor,
# create, identity, writes, flush and close. No Win32 method is called.
counter=[0]
def tick():
    counter[0]+=1
    return 0
sdk_api=selected(sdk,['FileStandardInfo','Budget','HostRefusal','need'],dict(ctypes=ctypes,wintypes=wintypes,dataclass=dataclass,field=field,
     Mapping=Mapping,threading=threading,moment_ns=tick,__name__='__main__'))
standard=ctypes.sizeof(sdk_api['FileStandardInfo'])
assert standard==24
for fragment in ('"decode_create_descriptor_and_release", calls=2','self.budget.creation("files")','"file_identity", read=24',
                 '"file_standard", read=ctypes.sizeof(standard)','"file_attributes", read=8','"file_final_path", read=1024',
                 '"CloseHandle:" + self.name','"FlushFileBuffers"','"write_bytes": 16 << 10','tail = tail or self.cleanup'):
    assert fragment in sdk,fragment
def priced(owner_bytes,with_controls=False):
    row=dict(instances=1,starts=1,work_calls=2000,tail_calls=2000,work_read_bytes=1<<20,
             tail_read_bytes=1<<20,write_bytes=owner_bytes)
    table={'R2':{'owners':{'observer':row}},'R4':{'files':10},'R6':{'write_bytes':owner_bytes}}
    rules['require_observer_reservation']({'manager_limits':table},{'observer_limits':table})
    api=sdk_api['Budget'](table,1,2,role='observer')
    counter[0]=0
    refused=None
    sequence=[]
    if with_controls:sequence.extend([('control',4095)]*3+[('request',8192)]*3)
    sequence.extend((z,n) for z,n in all_slots.items())
    try:
        for name,size in sequence:
            if name in ('control','request'):
                api.charge(name,write=size)
                continue
            api.charge('descriptor',calls=2)
            api.creation('files');api.charge('create')
            for n in (24,standard,8,1024):api.charge('identity',read=n)
            for j in range(0,size,8192):api.charge('write',write=min(size-j,8192))
            api.charge('flush')
            api.charge('close')
    except sdk_api['HostRefusal'] as exc:
        assert str(exc)=='CC02_WRITE_LIMIT'
        refused=dict(file=name,reason=str(exc))
    return dict(owner=owner_bytes,controls=with_controls,first_refusal=refused,
        selected_charge_calls=api.calls,selected_clock_checks=counter[0],metadata_read=api.read_requests,
        billed=api.write_requests,created=api.created_files)
controls=3*4095+3*8192
tests=[]
for include in (False,True):
    base=ceiling+controls*include
    for adjust in (0,16383,16384):
        t=priced(base+adjust,include)
        tests.append(t)
        if adjust<16384:assert t['first_refusal']
        else:
            assert t['first_refusal'] is None and t['billed']==base
            assert t['selected_charge_calls']==122+6*include and t['selected_clock_checks']==112+6*include
            assert t['metadata_read']==10800 and t['created']==10
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

reference=prior_reservation['historical_B_H_reference_bytes']
assert total-reference==1927274
record=dict(schema='g2-v1307-observer-file-and-owner-row/1',anchor=ledger,scope=scope,reference=prior_width,
    inputs=refs,source_lines=callsites_index,verifier=ref(Path(__file__),Path(__file__).read_bytes()),actual=actual,
    controls=amounts,inventory=records,initial=old,scoped_files=all_slots,normal=sum(normal.values()),
    failure=sum(reserves.values()),R4_selected_files=10,R7_selected=ceiling,extra_vs_V1254=ceiling-old,
    other_groups=fixed,manager=mgr_limit,binder=binder,manager_source=manager,conditional_joint=joint,
    historical_reference=reference,conditional_gap=total-reference,joint_short='NATIVE_BH_JOINT_CAPACITY',
    R6_file_writes=ceiling,R6_file_and_pipe_guards=ceiling+controls,observer_sdk_holdback=16384,
    sdk_tests=tests,state='ORDINARY_FILE_WIDTHS_AND_SEPARATE_SDK_DEDUCTION_CONFIRMED',
    limits=['The two sets of real files contain public padding. One is a short write deliberately introduced at the last output chunk. No SDK files or protected records.',
            '10 names include both failure reserves. This is a sum of independent slot caps, not a proof that all maxima coexist in one run. The two issuer streams share the same names on two mutually exclusive branches.',
            'R6 bounds assume three Observer control frames and three authority requests at the interface limits. Manager, peer replies, stdout, stderr and other owners must be considered independently.',
            'SDK charges are numeric replay, pooled for comparison. Work versus cleanup split, endpoint costs, startup, other records and recovery are still required. Charge the SDK deduction once per owner table, not once per request.',
            'V1254 nonlocal groups and manager held fixed, not a recalculation of all current owners. Known outer and authority archives incomplete.',
            'No approval or formal build is inferred.'],
    formal_approved_resources=a['formal_approved_resources'],formal_dispatch_allowed=False,formal_native_starts=0,
    formal_native_remaining=1,role_starts=0,ordinary_remaining=0,actual_formal_overrun='UNKNOWN',protected_writes=0)
seal('independent.json',record)
