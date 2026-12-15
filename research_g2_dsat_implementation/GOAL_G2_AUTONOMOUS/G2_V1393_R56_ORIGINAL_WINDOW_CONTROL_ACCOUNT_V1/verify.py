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
ledger=checked(ROOT/"G2_V1385_PARTIAL_LEDGER_V1.json","28f11ffda2d478d3b7666379f623cf28aac5fc417c31be1ad66c6973b3ffcf03")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1385'
assert prior['acceptance']['sha256']=='2b086e42d59fea9c5083cf86068cac05fc65601e85709bdba6ab698c00588cce'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
def acc(key):
    x,=[t for k,t in a.items() if key in k]
    return x
def d(n):
    p,=[p for p in ROOT.glob('G2_V'+str(n)+'_*') if p.is_dir()]
    return p
def at(v,name):return (d(v)/name).read_text('utf8')
def make(p):return ref(p,p.read_bytes())
def show(s,i,j):print('\n'.join(f'{n} {t[:190]}' for n,t in enumerate(s.splitlines(),1)if i<=n<=j))
def match(s,terms,lim=13):return [(i,t.strip()[:140])for i,t in enumerate(s.splitlines(),1) if any(k in t for k in terms)][:lim]
def functions(s):return [(x.lineno,x.name)for x in ast.walk(ast.parse(s)) if isinstance(x,(ast.FunctionDef,ast.ClassDef))]

j=acc("r56_V1336")
cat=doc(j['catalogue'])
candidate=doc(j['candidate'])
files={Path(r['path']).name:r for r in candidate['files']}
def code(name):return read(files[name+'.py']).decode()
Ldr,WH,W,Rp=[code(n) for n in ['direct_loader','trusted_h','targeted_validator','root_provider']]
pr=acc("r56_V1310")
win=doc(pr['inputs'])

corrected=acc("r56_V1355")
book=doc(corrected["catalogue"])
prior_group=acc("r56_V1357")
records=doc(prior_group["ordinary"])
roster=doc(doc(corrected["actual"])["originals"])[:111]
assert len(roster)==111 and sum(t['bytes']+1 for t in roster)==24732458

pair=acc('r56_V1371')
verify=acc('r56_V1373')
tree=acc('r56_V1376')
driver=acc('r56_V1378')
sdk=acc('r56_V1382')
receipts=[doc(ref)for ref in (pair['independent'],verify['independent'],tree['independent'],driver['lookup'],driver['independent'],sdk['independent'])]
p72,p75,p77,p79,p81,p83=receipts
catalogue=doc(driver['catalogue'])
primary=p79['current_physical']
assert len(primary)==114 and not catalogue['approved'] and not catalogue['execution_authorized']

import sys,types,ctypes,time,subprocess,traceback,zlib,struct
from ctypes import wintypes
from contextlib import ExitStack
def compact(data):return json.dumps(data,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')
def method(src,k):return next(t for t in ast.parse(src).body if getattr(t,'name',None)==k)
def raw_reference(item):return {k:item[k]for k in ('path','bytes','identity','sha256')}
def unique_load(x,name):
    candidate=types.ModuleType(name)
    candidate.__file__=x['path']
    exec(compile(read(x),candidate.__file__,'exec',dont_inherit=True),candidate.__dict__)
    return candidate
assert __debug__ and not ctypes.windll.shell32.IsUserAnAdmin()
helper=win['helper']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert win['owner']['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
mod=unique_load(helper,'_held')
exec(compile(ast.Module([method(read(win['owner']),k) for k in ('Handles','stamp','guard','recheck')],type_ignores=[]),'<fixed-custody>','exec'),globals())
api=ctypes.WinDLL('kernel32.dll',use_last_error=True)
api.GetProcessTimes.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(ctypes.c_ulonglong)]*4
api.GetProcessTimes.restype=wintypes.BOOL
api.GetProcessId.argtypes=[wintypes.HANDLE];api.GetProcessId.restype=wintypes.DWORD
clock=time.perf_counter_ns
previous_assembly=doc(p72['inputs'])
groups=previous_assembly['group_inputs']
assert p72['checker']['sha256']=='f5d658498cb21c4492d70c895f37b9a3be26a1558115a7614ed2976458a2ff14'
codec=unique_load(p72['checker'],'_verification_only')
index={t['path']:t for t in primary}
for k,v in groups.items():
    codec.validate(k,v)
    assert all(index[row['path']]['links']==1 and raw_reference(index[row['path']])==row for row in v)
    assert digest(compact(v))==codec.PROFILES[k][4]
assert set(groups)=={'A','B'} and sum(len(v)for v in groups.values())==79
prices={k:p72['streams'][k]['stream']['bytes'] for k in groups}
weights={k:1+len([role for role,g in previous_assembly['members'].items()if k in g])for k in groups}
assert weights=={'A':5,'B':4} and prices=={'A':429436,'B':45213}
cap=33554432
assert p83['terms']['conditional_total']-cap==71828
assert p83['terms']['plus_earlier_fallback_gap']==240788

ref86=checked(ROOT/'G2_V1386_R56_DEFLATE_PROVIDER_COMPARISON_V1'/'actual'/'outside.actual.json','c1de83db32c66756c16fdb1eba99562c378758bbe01514e927ab209fcab1c249')
attempt=doc(ref86)
ticket=doc(attempt['intent'])

report87=checked(ROOT/'G2_V1387_R56_ENCODER_INDEPENDENT_READBACK_V1'/'independent.json','aeaab1fd97c81aaf8039dbde9b2d890f5053d29ced3684fc75383be5e0d5c74d')
check87=doc(report87)
assert check87['offline']==ref86 and check87['projection']['reduction']==100738
prev=doc(tree['actual'])
assert prev['state']=='UNKNOWN_NO_RETRY' and not prev['ordinary_remaining']
template=doc(prev['intent'])
prior_inputs=doc(template['inputs'])
controls=doc(prev['ready'])
lib88=checked(ROOT/'G2_V1388_R56_BOUNDED_CONTROL_ENVELOPES_V1'/'bounded_control.py','8e69d06c3c8fa00426bb1fb32d9b79bc7b04a30bdd1b3e4619b92b34aca1ea35')
control=unique_load(lib88,'_data_bound')

window=ROOT/'G2_V1389_R56_BOUND_CONTROL_AND_PROVIDER_TREE_V1'
live=window/'observations'
rec89=checked(live/'outside.actual.json','4e38ff361b756a0c3467590ca9098c0435e286bc8ca5c8c89430614be23a3f59')
run=doc(rec89)
owner_intent=doc(run['intent'])
frozen=doc(owner_intent['inputs'])
inside={k.split('.')[0]:doc(t)for k,t in run['reports'].items()}
def localfile(name):return json.loads((live/name).read_bytes())
def packed(ref):
    raw=read(ref)
    full=control.control_unpack(raw,ref['sha256'])
    return json.loads(full)
ready=packed(run['ready'])
common=doc(run['common'])
held=doc(run['held_records'])
order=('ROOT','H','L','W')

ref90=checked(ROOT/'G2_V1390_R56_SAME_W_PROVIDERS_AND_ORIGINALS_V1'/'independent.json','a342931a0a1ac3120a5093e7c88bcdf4168410b0334133874c4f4073723f603e')
ref92=checked(ROOT/'G2_V1392_R56_VARIANT_FIDELITY_AND_FIRST_ERRORS_V1'/'independent.json','7f55648bebff8174b28dd517e0c93ddecec7fa3737844d408094d3538e19481f')
sr=doc(ref90);sdknew=doc(ref92)
assert sr['source']==rec89 and sdknew['subject']==ref90
assert not any(t['formal_dispatch_allowed']or t['ordinary_remaining'] for t in (sr,sdknew))

from collections import Counter
from pathlib import Path
assert sr['original_channel_requests']==2227303
for row in sr['inventory']:read(row)
for row in sdknew['inventory']:read(row)
subject=read(frozen['script']).decode();owner=read(owner_intent['owner']).decode()
assert 'helper_reads_before_report' in subject and 'helper_reads_before_report' in owner
def label(x):return Path(x['path']).name
def volume(x):return x['bytes']+1
def check_activity(item,key):
    assert item[key]==volume(item)
    p=Path(item['path']);b=p.read_bytes()
    assert p.is_absolute() and len(b)==item['bytes'] and digest(b)==item['sha256']
    return item[key]
primary_ids={r['identity'] for r in primary}
held_primary=[t for t in held if t['identity'] in primary_ids]
assert len(held_primary)==114 and sum(volume(r) for r in held_primary)==24754233
def inspect(rows):
    for item in rows:
        assert item['body_and_EOF_requested']==volume(item)
        assert item['reads']==(item['bytes']+65535)//65536+1
    return sum(volume(x)for x in rows)
by_item={Path(r['path']):r for r in held}
held_packed=[by_item[Path(r['path'])]for r in frozen['prepared'].values()]
other=[r for r in held if r not in held_packed and r not in held_primary]
assert len(other)==29
holder=dict(primary=inspect(held_primary),archives=inspect(held_packed),control=inspect(other),
    recorded_owner_helpers=sum(check_activity(x,'requested')for x in run['helper_reads_before_report']),
    final_record_readback=volume(rec89))
assert holder['archives']==454123
# Verify the counts of held handles at every explicit file identity observation.
assert owner.count('recheck(held)')==5
stages=[116,135,137,139,141,143,144,145]
assert [label(held[n-1]) for n in stages]==['B.zlib','W.catalogue.z','ROOT.offer.raw','H.offer.raw','L.offer.raw','W.offer.raw','W.owner.json','common.json']
assert sum(stages)==1100
holder['file_id_output_bytes']=24*(len(held)*2+sum(stages))
assert 'ctypes.create_string_buffer(24)' in read(helper).decode()
assert len(held)==145
active={}
for k in order:
    z=inside[k];record=z['helper_reads_before_report']
    seq=[label(q)for q in record]
    assert seq[:10]==['ready.z','exercise.py',k+'.intent.json',k+'.owner.json',k+'.owner.json',
         'direct_loader.py',k+'.catalogue.z',k+'.offer.raw','source_batch.py','group_control.z']
    assert all(t['request']==volume(t) for t in record)
    all_helpers=sum(check_activity(item,'request')for item in record)
    group=z['group_receipt']
    first=set(t['path']for t in ready['initial'])
    streamed={t['path']for g in previous_assembly['members'][k]for t in groups[g]}
    remaining=[r for r in catalogue['local'][k] if r['path']not in first|streamed]
    assert len(remaining)==group['other_count']
    omit=record[10:10+len(remaining)]
    assert [t['path']for t in omit]==[q['path']for q in remaining]
    assert sum(volume(t)for t in omit)==z['initial']['nonshared_requests']==group['other_bytes']
    # The two group setup reads and the nonshared per-item reads are charged in the subject and in the helper log.
    duplicate=group['other_bytes']+volume(record[8])+volume(record[9])
    assert group['measure']['read_bytes']==volume(record[8])+volume(record[9])+72*len(group['pairs'])+sum(
        d['counts']['metadata']+d['counts']['body_requests'] for d in group['part'].values())
    charged=z['charged_initial']
    assert charged['requests']==group['measure']['read_bytes']+group['other_bytes']+43548+360
    assert z['counter_after']['read_bytes']==z['counter_before']['read_bytes']+z['proof']['read_reserved']
    startup=z['loader']['read_bytes']
    work=z['counter_before']['read_bytes']-charged['requests']-startup
    if k=='W':
        d=z['driver_window']
        nominal=(d['body_requests']+d['identity_requests']+
                 sum(x['source_read_request']+x['native_metadata_request'] for x in z['T01']['consumed'].values())+
                 z['T01']['extension_images']['metadata_request_bytes']+sr['files']['retained']+76+
                 z['observed_code']['query_bytes'])
        assert work==nominal
    else:assert work==0
    assert z['used']['io']==z['counter_after']['calls']+(374 if k=='W'else 0)
    assert z['used']['win32']==z['loader']['win32']+charged['win32']+z['proof']['calls_reserved']+(202 if k=='W'else 0)
    active[k]=dict(subject_bytes=z['counter_after']['read_bytes'],full_helper_log=all_helpers,
        overlap=duplicate,extra_helpers=all_helpers-duplicate,post_report=volume(run['reports'][k+'.actual.json']),
        loader= startup,initial=charged['requests'],final_mapping=z['proof']['read_reserved'],work=work,
        census=4100+2048*len(z['terminal_names']),stdin=1025,io=z['used']['io'],win32=z['used']['win32'],
        metered_plus_wrappers=z['counter_after']['read_bytes']+all_helpers-duplicate+volume(run['reports'][k+'.actual.json']))

# Price named helper output buffers by their declared width. Separate from observed file body requests.
import ctypes.wintypes as wt
sizes=dict(ctypes=ctypes,wt=wt)
support=read(win['kernel'])
exec(compile(ast.Module([method(support,k)for k in ('Basic','Extended')]+[method(owner,k)for k in ('Memory','ProcessList')],type_ignores=[]),'<size-only>','exec'),sizes)
sz={k:ctypes.sizeof(sizes[k])for k in ('Memory','ProcessList','Extended')}
# 12 check_handle invocations, 8 sample ends, 4 issue checks, 2 ROOT joins, 5 original observations, one owner stamp.
identity_reads=12+8+4+2+5+1
telemetry=dict(stamps=(identity_reads+6)*36,job_extended=9*(sz['Extended']+4),job_pid_lists=13*(sz['ProcessList']+4),
     membership_image=12*(4+1024+4),working_set=8*(20+sz['Memory']),
     mapping_names=sum(z['census']for z in active.values()),stdin=4100,
     stdout_and_stderr=sr['streams']['requests'],peek_available=sr['streams']['peeks']*4)
# Starting at the recorded active interval. Counter reservations are included even if larger than returned bytes.
selected=sum(holder.values())+sum(x['metered_plus_wrappers']for x in active.values())+sum(telemetry.values())
total_calls=sum(t['io']for t in active.values());hlw=total_calls-active['ROOT']['io']
assert hlw==8810 and total_calls==10290
extra_sensitivity=dict(implicit_owner_file=owner_intent['owner']['bytes']+1,
   four_interpreter_script_read_allowance=4*volume(owner_intent['script']),
   separate_variant_reader_sdk=sdknew['requests'],summaries_if_assembled=sum(t['total']for t in sdknew['summary_estimates'].values()))
print(sz,selected,33554432-selected,extra_sensitivity,33554432-selected-sum(extra_sensitivity.values()))
print('main',sum(holder.values()),sum(x['metered_plus_wrappers']for x in active.values()),sum(telemetry.values()))

split=dict(ordinary_subject=sum(z['subject_bytes']for z in active.values()),
    helpers_raw=sum(z['full_helper_log']for z in active.values()),
    already_charged=sum(z['overlap']for z in active.values()),
    extra_helpers=sum(z['extra_helpers']for z in active.values()),
    final_readback=sum(z['post_report'] for z in active.values()),
    holder=sum(holder.values()),telemetry=sum(telemetry.values()),all_selected=selected,partial_room=cap-selected,
    script_and_artifact_sensitivity=extra_sensitivity,partial_room_if_added=cap-selected-sum(extra_sensitivity.values()))
assert split['helpers_raw']-split['already_charged']==split['extra_helpers']
assert sum(split[k] for k in ('ordinary_subject','extra_helpers','final_readback','holder','telemetry'))==selected
assert selected==32714767 and split['partial_room_if_added']==347468
io_totals=dict(inner_H_L_W=hlw,inner_reference=10000,inner_margin=10000-hlw,
    including_ROOT=total_calls,difference_if_shared=total_calls-10000,additional_if_root_output=sdknew['calls'],
    added_helper_pipe_polls=sr['streams']['peeks'],inner_native_L_W=active['L']['win32']+active['W']['win32'],
    ordinary_native_reference=4096)
assert '["host_io_calls"] + inner_io' in WH and '["joint_explicit_calls"] <= 10000' in WH
assert io_totals['inner_native_L_W']==2416
assert run['state']=='ORDINARY_CURRENT_CODES_GROUPS_AND_W_OBSERVED'
prior_core=corrected['partial_read']['partial']
assert p79['meter']['W']['requests']==p79['meter']['L']['requests']==21775
held_cost=holder['primary']+holder['archives']
positions={};credit=0
for k in order:
    v=inside[k]
    selected_items=[r for group in previous_assembly['members'][k]for r in groups[group]]
    accounted={x['path'] for x in catalogue['local'][k]}
    excluded=sorted((r for r in selected_items if r['path']not in accounted),key=lambda x:x['path'])
    assert len(excluded)==4
    assert {Path(r['path']).name for r in excluded}=={'run_dsat_current_build_regressions.py','run_dsat_poison28_supervisor.py',
        'test_dsat_runner_poison_classification.py','targeted_validator.py'}
    other=sum(volume(r)for r in excluded)
    full=sum(volume(r)for r in selected_items)
    partial=full-other
    assert other==365773 and full==records['reader_positions'][k]
    assert partial==frozen['ordinary_intersections'][k]['grouped_bytes']
    assert v['group_receipt']['unpacked_rows']==len(selected_items)-4
    credit+=partial
    prefix=prior_core[k]+(21775 if k in ('L','W')else 0)
    additional=v['group_receipt']['measure']['read_bytes']
    if k=='W':
        reads=v['helper_reads_before_report']
        reread=sum(t['request']for t in reads if Path(t['path']).name in ('struct.py','base64.py'))
        assert reread==2*20894
        additional+=reread//2+v['observed_code']['query_bytes']
    positions[k]=dict(core_if_previous_sites=prefix,selected_group_input=additional,
        grouped_ordinary=partial,excluded_fixed=other,fixed_items=excluded,
        if_all_positions=prefix+additional-full,if_catalogue_only=prefix+additional-partial)
assert credit==6266448 and sum(r['excluded_fixed'] for r in positions.values())==1463092
last_read=sdknew['proposed']+sum(row['total']for row in sdknew['summary_estimates'].values())
assert last_read==296699
normal={}
for mode in ('if_all_positions','if_catalogue_only'):
    subset=sum(t[mode]for t in positions.values())+held_cost+last_read
    normal[mode]=dict(prior_core_substitution=sum(t[mode]for t in positions.values()),retained_primary_and_single_archive_read=held_cost,
       post_run_terms=last_read,selected=subset,margin=cap-subset,with_path_fallback_margin=cap-subset-168960)
assert normal['if_all_positions']['margin']==771308 and normal['if_catalogue_only']['margin']==-691784
# A variant with the original ROOT body charge unchanged is an independently specified sensitivity.
no_root=normal['if_all_positions']['selected']+positions['ROOT']['grouped_ordinary']+positions['ROOT']['excluded_fixed']
assert no_root-cap==1024514
previous_shape=check87['projection']
assert previous_shape['room']==28910
art=sum(t['bytes']for t in sr['inventory'])
assert art==535650
writes=dict(active_files=art,additional_if_retaining_archives=holder['archives']-2,files_plus_two_archives=art+holder['archives']-2,
    selected_role_short_write_delta=sr['files']['charged']-sr['files']['retained'])
note=dict(schema='g2-v1393-current-stream-window-read-account/1',anchor=ledger,program=make(Path(__file__)),
    state='ORDINARY_PRICING_SEPARATED_FROM_FIXED_AND_FIRST_FAILURE_GATES',prior_model=sdk['independent'],active=ref90,artifacts=ref92,
    seed=corrected['independent'],data=report87,role_details=active,held_handle_counts=stages,owner=holder,selected_telemetry=telemetry,
    sampled_shapes=sz,actual_components=split,roles_io=io_totals,artifact_sizes=writes,
    fixed_sensitivity=previous_shape,sites=positions,production_sensitivity=normal,full_charge_for_ROOT_gap=no_root-cap,
    limits=['Recorded active fixture subset begins at outside intent. Bounds include calls reserved by the source, modeled buffer widths and separate helper file readbacks. No pre-intent controller initialization, import/heap traffic, long-term custody or complete return accounting.',
       'The test script, helper headers and ephemeral artifacts differ from a production run. The assignment model is a separate alternative based on earlier fixed read sites. Never add it to the observed diagnostic total.',
       'No blanket controller cost exemption. The previous V1372 support was diagnostic data and not automatically a required or sufficient amount for any future production controller.',
       'Four fixed verification sites per role were independently hashed during delivery, but the original mandatory production reads were not replaced here. No savings granted at those sites. The ROOT origin verification, true issuer, real policy/decision and failure paths still require proof.',
       'The H allocation checks a joint value for H, L and W. Adding ROOT to a single shared limit is a stricter comparison. Auxiliary operations and repeated polls are additional.'],
    formal_approved_resources=a['formal_approved_resources'],formal_credit=0,formal_dispatch_allowed=False,role_starts=0,
    formal_native_starts=0,formal_native_remaining=1,protected_writes=0,actual_formal_overrun='UNKNOWN')
out=HERE/'account.json'
create(out,encode(note))
print(make(out),io_totals,normal)
