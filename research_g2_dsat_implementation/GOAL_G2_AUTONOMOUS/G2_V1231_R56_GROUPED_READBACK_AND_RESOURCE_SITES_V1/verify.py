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
ledger=checked(ROOT/"G2_V1225_PARTIAL_LEDGER_V1.json","6e5027e8392495b62facc5d86a3cf1eb2ed981a56c75f2b03ccd94df931067c0")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1225'
assert prior['acceptance']['sha256']=='57321a81d255b385e0a049345698a441881ef6de46678a6ce686cad4fe457cba'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import zlib,types
from contextlib import contextmanager
from collections import Counter
if not __debug__:raise RuntimeError('debug checks required')
current=ROOT/'G2_V1230_R56_GROUPED_ORIGINAL_WINDOWS_V1'
folder=current/'actual'
outer=checked(folder/'owner.actual.json','eaed517a25d103d8dc85199ad08817684c5abab08c5cdbedbeb83b3bdaaa9086')
r=doc(outer)
assert r['anchor']==ledger and r['state']=='OBSERVED_FOUR_GROUPED_ORDINARY_READERS'
assert r['remaining']==r['automatic_retries']==r['formal_native_starts']==r['formal_R56_starts']==r['protected_writes']==0
assert r['formal_native_remaining']==1 and not r['formal_dispatch_allowed']
i=doc(r['intent'])
assert i['formal_role_starts']==i['automatic_retries']==0 and i['maximum_per_slot']==1
for label in ('scope','owner','reader','holder'):read(i[label])
assert i['owner']['sha256']=='492614817339f70f2d7dac32082b59a3708e83f73f89c14a496f5a4397f699f3'
assert i['inputs']['sha256']=='de5d96e673de42f3b984bea5abaf978f295c92d430814d0151da08005c28dda3'
study=doc(i['inputs'])
assert study['anchor']==ledger and study['helper']==i['holder']
for key in ('scope','checker'):read(study[key])
build=doc(study['staged'])
p=doc(study['previous'])
assert study['previous']['sha256']=='2bb9f965dc28a2c0c40babbe68d518a268a92cba1cf948f49dfcf6ec1208bb2d'
assert p['prior_build']==study['staged'] and p['anchor']==ledger and p['access_total']==2136693
assert study['staged']==a['r56_V1221_to_V1223_image_profile_and_staged_set']['prepared_only']
assert not build['formal_loader_enabled'] and not build['protected_publication_done']
assert study['original']==build['V942']
cat=doc(study['original'])
worker=doc(study['worker_r2'])
base=doc(p['prior_R2'])
assert base['reader_measurement']==study['worker_r2']
matrix=doc(base['R54_matrix'])
assert matrix['all_approved_limits']==[None]*8
checked_codec=checked(Path(i['inputs']['path']).with_name('verify_only.py'),'6e3958e8692474b03cbc5dd5524ec17bfc4c7e25ef9ef01a8dff49acdeb16634')
codec=types.ModuleType('_data_only')
exec(compile(read(checked_codec),checked_codec['path'],'exec'),codec.__dict__)
cfg=doc(r['manifest'])
assert cfg['owner']==i['parent_pid'] and cfg['deadline_ns']==i['deadline_ns'] and cfg['official_roles']==0
assert tuple(cfg['groups'])==tuple(study['profiles'])==('A','B','C')
org=doc(r['retained'])
by_path={x['path']:x for x in org}
assert len(org)==len(by_path)==len({x['identity'] for x in org})==r['original_close_returns']==118
assert i['start']<r['held_before']<r['held_after']<=r['closed_ns']<i['deadline_ns']==i['start']+35_000_000_000
def bound(row):
    obj=by_path[row['path']]
    assert all(obj[k]==row[k] for k in ('bytes','sha256','identity','links') if k in row)
    return obj
held_groups={}
for obj in org:
    assert obj['body_and_EOF_requested']==obj['bytes']+1 and obj['reads']==(obj['bytes']+65535)//65536+1
    if not obj['kind'].startswith('source_'):read(obj)
    entry=held_groups.setdefault(obj['kind'],Counter())
    entry.update(count=1,body=obj['bytes']+1,body_calls=obj['reads'],id_queries=4,id_requests=96)
for row in study['sources']:assert bound(row)['kind'].startswith('source_')
assert len(study['sources'])==len({x['identity'] for x in study['sources']})==110
abi,=[x for x in cat['source_rows'] if x['path'].endswith('g2_platform_abi.cp312-win_amd64.pyd')]
second,=[x for x in study['sources'] if x['path'].endswith('g2_platform_abi.cp312-win_amd64.pyd')]
assert bound(abi)['kind']=='used_ABI' and abi['identity']!=second['identity'] and abi['sha256']==second['sha256']
for label in (checked_codec,i['owner'],i['reader']):assert bound(label)['kind']=='fixture_source'
assert bound(r['manifest'])['kind']=='manifest'
@contextmanager
def witness(row):
    z=bound(row)
    yield z['identity'],z['bytes'],z['links']
group_measures={}
seen_inputs=set()
for name,packet in cfg['groups'].items():
    profile=study['profiles'][name]
    rows=packet['rows']
    arc=packet['archive']
    assert rows==profile['rows'] and arc==r['archives'][name] and bound(arc)['kind']=='archive_'+name
    assert Path(arc['path'])==folder/(name+'.deflate') and arc['sha256']==profile['compressed_sha256']
    assert [z['identity'] for z in org if z['kind']=='source_'+name]==[z['identity'] for z in rows]
    raw=read(arc)
    assert len(raw)==profile['compressed_bytes']
    # Independent bytewise replay, followed by verification of the bounded decoder's counters.
    stream=zlib.decompressobj()
    plain=stream.decompress(raw,profile['raw_bytes']+1)
    assert len(plain)==profile['raw_bytes'] and stream.eof and not stream.unused_data and not stream.unconsumed_tail
    at=0
    for row in rows:
        assert row['identity'] not in seen_inputs and bound(row)['kind']=='source_'+name
        seen_inputs.add(row['identity'])
        assert digest(plain[at:at+row['bytes']])==row['sha256']
        at+=row['bytes']
    assert at==len(plain)
    stats=codec.verify_only(name,rows,raw,arc['sha256'],witness)
    assert stats['stream_end'] and stats['largest_output_block']<=16384 and stats['decoder_calls']<=256
    group_measures[name]=stats
assert len(seen_inputs)==80 and seen_inputs.isdisjoint({x['identity'] for x in cat['current_T01_originals']})
seen=set()
rates={'plain':Counter(),'packed':Counter()}
by_role={}
extra=Counter()
previous=r['held_before']
all_refs=[outer,r['intent'],r['retained'],r['manifest'],*r['archives'].values()]
assert i['ordinary_groups']==list(r['reader_receipts'])==list(codec.MEMBERS)==['ROOT','H','L','W']
for pos,key in enumerate(('ROOT','H','L','W')):
    info=doc(r['reader_receipts'][key])
    born=doc(info['birth_record'])
    b=born['birth'];end=info['terminal']
    assert born['owner']==i['parent_pid'] and born['config']==r['manifest']
    assert int(b['exited'])==0 and int(end['exited'])>int(b['created'])
    assert all(b[k]==end[k] for k in ('pid','created')) and (b['pid'],b['created']) not in seen
    seen.add((b['pid'],b['created']))
    assert info['original_close_returned'] and not info['late'] and info['streams_closed'] and info['exit']==0
    assert read(info['stderr'])==b''
    data=json.loads(read(info['stdout']))
    assert previous<=info['begin']<=born['observed']<info['observed']<r['held_after']
    assert info['begin']<data['begin']<=data['end']<=info['observed']
    previous=info['observed']
    assert data['slot']==key and data['pid']==b['pid'] and data['owner']==i['parent_pid']
    assert data['control_sha256']==r['manifest']['sha256'] and data['original_IO_set_released'] and not data['formal_starts']
    assert data['order']==(['plain','packed'] if pos%2==0 else ['packed','plain'])
    assert info['stdout_eof'] and info['stderr_eof']
    assert all(info['peaks'][n]>0 for n in ('working_set_peak','pagefile_peak'))
    all_refs.extend((r['reader_receipts'][key],info['birth_record'],info['stdout'],info['stderr']))
    assert data['additional_input_requests']==dict(control=r['manifest']['bytes']+1,codec=checked_codec['bytes']+1,ABI=abi['bytes']+1)
    extra.update(data['additional_input_requests'])
    cursor=data['begin']
    per={}
    for mode in data['order']:
        packed=int(mode=='packed')
        assert tuple(data['results'][mode])==codec.MEMBERS[key]
        subtotal=Counter()
        for name,cell in data['results'][mode].items():
            pkt=cfg['groups'][name]
            rows=pkt['rows']
            logical=sum(x['bytes'] for x in rows)
            order_digest=digest(''.join(v['identity'] for v in rows).encode('ascii'))
            count=len(rows)
            c=cell['counts']
            assert cursor<=cell['start']<cell['stop']<=data['end']
            cursor=cell['stop']
            assert cell['identity_order_sha256']==order_digest and c['source_items']==count and c['logical_hashed']==logical
            assert c['opened']==c['closed']==count+packed and c['identity_calls']==4*(count+packed)
            assert c['metadata']==24*c['identity_calls'] and cell['peak_files']==1+packed
            assert c['body_requests']==c['body_returns']+c['body_calls']==(pkt['archive']['bytes']+1 if packed else logical+count)
            assert c['body_calls']==(1 if packed else count)
            assert c['lstat']==sum(len(Path(row['path']).parts) for row in rows)+packed*len(Path(pkt['archive']['path']).parts)
            assert cell['named_requests']==c['body_requests']+c['metadata']
            assert cell['calls']==sum(c[n] for n in ('lstat','opened','closed','identity_calls','body_calls'))
            assert cell['decode']==(group_measures[name] if packed else None)
            subtotal.update(c)
            subtotal.update(named_requests=cell['named_requests'],calls=cell['calls'],decoder_calls=group_measures[name]['decoder_calls']*packed)
        rates[mode].update(subtotal)
        per[mode]=subtotal
    by_role[key]=dict(terminal=end,exit=info['exit'],streams_complete=True,peaks=info['peaks'],order=data['order'],
                      receipts=r['reader_receipts'][key],measurements=per)
assert len(seen)==4 and len(all_refs)==23 and {Path(x['path']) for x in all_refs}==set(folder.iterdir())
for x in all_refs:read(x)
assert rates['plain']['logical_hashed']==rates['packed']['logical_hashed']
assert rates['plain']['body_requests']==8261755
assert rates['plain']['source_items']==rates['packed']['source_items']==311
# Prove each replacement was represented exactly once per role in the projection.
minimum=doc(build['minimum_lists'])
future={x['path']:x['future_path'] for x in build['files']}
fixed_names=set(p['initial_files'])-{'trusted_h.py','SDK','python.exe','root_provider.py'}
assert len(fixed_names)==4
parts={}
for who,names in codec.MEMBERS.items():
    rr=minimum['L_W_shared' if who in ('L','W') else who]
    items={v['path']:v for v in rr.get('files',rr.get('runtime_files'))}
    charges=Counter()
    for name in names:
        for row in cfg['groups'][name]['rows']:
            path=future.get(row['path'],row['path'])
            leaf=Path(path).name
            if name=='C':
                assert who in ('ROOT','H','L') and path==p['sdk']['path'] and row['bytes']+1==p['initial_files']['SDK']
                charges['sdk_pin']+=row['bytes']+1
            elif leaf in fixed_names:
                assert path not in items and p['initial_files'][leaf]==row['bytes']+1
                if who!='ROOT':
                    orig,=[item for item in worker['measured'][who]['files'] if item['group']=='fixed_source' and item['leaf']==leaf]
                    assert orig['size']+(10696 if leaf=='targeted_validator.py' else 0)==row['bytes']
                charges['fixed_check']+=row['bytes']+1
            else:
                assert items[path]['sha256']==row['sha256'] and items[path]['bytes']==row['bytes']
                assert path not in cat['proposed_shared_image_rows'] and Path(path).suffix=='.py'
                charges['role_catalogue']+=row['bytes']+1
    assert sum(charges.values())==by_role[who]['measurements']['plain']['body_requests']
    parts[who]=charges
old_initial=base['reconstructed_V1164_minimum']['outer_intake_106']+build['conditional_source_cost_deltas']['holder_22_sources']
assert old_initial==24276298
added=sum(x['bytes']+1 for x in study['sources'])-old_initial
assert added==447553
total_readbacks=sum(x['body']+x['id_requests'] for x in held_groups.values())
newly_held=sum(x['body']+x['id_requests'] for key,x in held_groups.items() if not key.startswith('source_'))
assert total_readbacks==newly_held+old_initial+added+110*96
file_bytes=sum(x['bytes'] for x in all_refs)
transport_bytes=sum(x['bytes'] for x in r['archives'].values())+r['manifest']['bytes']
remaining_evidence=file_bytes-transport_bytes
assert len(all_refs)==23 and transport_bytes==542278 and file_bytes==612118
# file width + 1 for a hypothetical single verification read of each program/evidence file.
# CPython script startup, unbounded reads and os.stat are not API ceiling observations.
costs=dict(ordinary_reader_groups=rates['packed']['named_requests'],additional_held_originals=added,
    four_extra_file_id_pairs=4*96,archives_control_harness_and_actual_ABI=newly_held,
    independent_reader_preludes=sum(extra.values()),reader_program_sizes_with_probe=4*(i['reader']['bytes']+1))
savings=rates['plain']['body_requests']-sum(costs.values())
assert sum(p['additional_items'].values())==p['access_total']
assert base['reference_bytes']==33554432
extra_controls={'H_L_SDK_original_reads':2*parts['H']['sdk_pin'],
  'all_SDK_original_reads':3*parts['H']['sdk_pin'],
  'all_19_fixture_evidence_reads':remaining_evidence+19,
  'input_list_single_pass':i['inputs']['bytes']+1,
  'helper_source':i['holder']['bytes']+1,
  'catalogue_body':study['original']['bytes']+1}
# A and B are kept constant. No scenario drops any archive or any reader from observed costs.
cases={'replace_all_selected_reads':0,'keep_H_L_initial_SDK':extra_controls['H_L_SDK_original_reads'],
    'keep_three_initial_SDK':extra_controls['all_SDK_original_reads'],
    'keep_three_initial_SDK_plus_selected_controls':sum(extra_controls.values())-extra_controls['H_L_SDK_original_reads']}
scenarios={}
for name,row in build['possible_image_rows'].items():
    prior_pair=p['scenarios'][name]
    corrected=[x+p['access_total'] for x in row['conditional_gap']]
    assert corrected==prior_pair['with_newly_itemized_sites']
    scenarios[name]={'corrected_gap':corrected,'models':{}}
    for case,reserved in cases.items():
        gap=[number-savings+reserved for number in corrected]
        scenarios[name]['models'][case]=dict(signed_gap=gap,subset_bytes=[base['reference_bytes']+g for g in gap])
inner={x['resource_id']:x['proposed_limit']['inner_R52_proposal'] for x in matrix['rows']}
assert inner['R6']['joint_payload_bytes']==inner['R7']['global_budget_bytes']==2097152
assert inner['R7']['aggregate_artifact_caps_bytes']==1294336
stream_limits=sum(t[3] for t in codec.PROFILES.values())+49152
caps=inner['R7']['aggregate_artifact_caps_bytes']
sizing={'transport_bytes_returned':transport_bytes,'all_ordinary_evidence_returned':file_bytes,
  'transport_with_maximum_control':stream_limits,'ordinary_evidence_excluding_transport':remaining_evidence,
  'old_artifact_caps':caps,'proposed_inner_global':inner['R7']['global_budget_bytes'],
  'room_after_caps_and_current_transport':2097152-caps-transport_bytes,
  'room_after_caps_and_current_all_files':2097152-caps-file_bytes,
  'room_after_caps_and_max_transport':2097152-caps-stream_limits,
  'includes_rewrites_or_full_failure':False}
summary=dict(schema='g2-v1231-cross-reader-fixed-data-only/1',state='PAIRED_WINDOWS_CHECKED_JOINT_BUDGET_OPEN',
    anchor=ledger,owner=outer,groups=i['inputs'],codec=checked_codec,previous=study['previous'],stage=study['staged'],
    base=p['prior_R2'],matrix=base['R54_matrix'],actual_files=all_refs,ordinary_roles=by_role,owner_groups=held_groups,
    stream_results=group_measures,paired_totals=rates,paired_difference=rates['plain']['named_requests']-rates['packed']['named_requests'],
    ordinary_owner_peak=r['owner_peaks'],ordinary_elapsed_ns=r['closed_ns']-i['start'],original_close_returns=len(org),
    named_ordinary_requests_both_methods=total_readbacks+sum(x['named_requests'] for x in rates.values())+sum(extra.values()),
    reader_preludes=extra,credited_sites_by_role=parts,subtotal_costs=costs,subtotal_saving_vs_old_body=savings,
    V1228_new_items_retained=p['additional_items'],reference=base['reference_bytes'],supplemental_widths=extra_controls,
    reservations=cases,scenarios=scenarios,output_widths=sizing,
    limits=['All savings apply only to earlier body sites. No overlap credit for V1228 savings, the V1219 driver, access checks, imports, T01 or bootstrap loads.',
      'H and L SDK reads occur at initial pinning. A row withholding those credits keeps all three streams in the costs. The alternative withholding the three initial reads also protects the ROOT bootstrap and separate ROOT pin.',
      'Actual captures use subprocess communicate on the retained process and standard pipes. Stream EOF follows from the completed pipe read and close path, not an independent Win32 EOF trace.',
      'The 118 holds include separate physical staged and loaded ABI files. No authenticated mapping, permanent installation or original role launch is inferred.',
      'Reader count deltas are paired site counts only. Formal owner calls, implicit file traffic, transfer of custody, archive protection and failure/cleanup limits remain open.',
      'The 32 MiB figure and inner aggregate ceilings are reference comparisons only. Payload sizing excludes unknown retries, rewrites, process streams and terminal failures. Individual RSS and peak pagefile metrics are not joint continuous enforcement.'],
    formal_dispatch_allowed=False,formal_approved_resources=a['formal_approved_resources'],formal_native_starts=0,
    formal_native_remaining=1,formal_R56_starts=0,formal_28_54='NOT_RUN',automatic_retries=0,ordinary_remaining=0,
    actual_formal_overrun='UNKNOWN',upper_bound=None,formal_credit=0,protected_writes=0)
target=HERE/'grouped_sites.actual.json'
out=encode(summary)
if target.exists():assert target.read_bytes()==out
else:create(target,out)
print(json.dumps([ref(target,out),ref(Path(__file__),Path(__file__).read_bytes()),costs,savings,sizing,
    {k:[v['signed_gap'] for v in x['models'].values()] for k,x in scenarios.items()}]))
