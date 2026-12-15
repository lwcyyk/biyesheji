"""Cross-check paired byte comparisons and account for original ROOT source read sites."""
import ast,types
from collections import Counter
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

if not __debug__:raise RuntimeError("assertions required")
outer=checked(ROOT/'G2_V1227_R56_COMMON_LIBRARY_OWNER_AND_READERS_V1/actual/owner.actual.json',
    '7b032966baabde63c2d1198d1145b1c032bb66ad8960aeff6567a19e60577cfc')
r=doc(outer)
assert r['anchor']==ledger and r['state']=='OBSERVED_FOUR_ORDINARY_PAIRED_SOURCE_READERS'
i=doc(r['intent'])
assert i['formal_role_starts']==i['automatic_retries']==0 and r['remaining']==0
for label in ('scope','owner','reader','holder'):read(i[label])
study=doc(i['inputs'])
assert study['anchor']==ledger and len(study['first_failures'])==14
read(study['scope']);read(study['checker'])
codec=types.ModuleType('_verify_archive_only')
exec(compile(read(study['verifier']),study['verifier']['path'],'exec'),codec.__dict__)
rows=study['sources']
codec.validate(rows)
control=doc(r['manifest'])
assert control['owner']==i['parent_pid'] and control['deadline_ns']==i['deadline_ns']
assert control['rows']==rows and control['archive']==r['archive'] and control['official_roles']==0
assert len(read(r['archive']))==study['single_stream_bytes']==312840
assert r['archive']['sha256']==study['single_stream_sha256']
org=doc(r['retained'])
assert len(org)==r['original_close_returns']==len({o['identity'] for o in org})==111
assert len({o['path'] for o in org})==111
assert i['start']<r['held_before']<r['held_after']<=r['closed_ns']<i['deadline_ns']
groups={}
for kind in ('runtime','compressed','manifest','fixture_source'):
    selected=[o for o in org if o['kind']==kind]
    assert all(o['body_and_EOF_requested']==o['bytes']+1 and o['reads']==(o['bytes']+65535)//65536+1 for o in selected)
    groups[kind]=dict(count=len(selected),body_requests=sum(o['body_and_EOF_requested'] for o in selected),
                      calls=sum(o['reads'] for o in selected),four_file_id_requests=96*len(selected))
assert groups['runtime']['count']==106 and groups['runtime']['body_requests']==24265598
expected={row['path']:row for row in doc(study['source_catalogue'])['source_rows']}
for o in org:
    if o['kind']=='runtime':assert all(o[k]==expected[o['path']][k] for k in ('identity','links','sha256','bytes'))
    else:read(o)
    if o['kind']=='compressed':assert o['identity']==control['archive']['identity']
assert [v['identity'] for v in org[:50]]==[v['identity'] for v in rows]
loaders={}
seen=set()
order_digest=digest(''.join(v['identity'] for v in rows).encode('ascii'))
rates={'plain':Counter(),'packed':Counter()}
extra=Counter()
previous=r['held_before']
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
    extra.update(data['additional_input_requests'])
    times={}
    for mode in data['order']:
        packed=int(mode=='packed')
        cell=data['results'][mode]
        c=cell['counts']
        assert cell['identity_order_sha256']==order_digest and c['source_items']==50 and c['logical_hashed']==1324179
        assert c['opened']==c['closed']==50+packed and c['identity_calls']==4*(50+packed)
        assert c['metadata']==24*c['identity_calls'] and cell['peak_files']==1+packed
        assert c['body_requests']==c['body_returns']+c['body_calls']==(312841 if packed else 1324229)
        assert c['body_calls']==(1 if packed else 50)
        assert cell['named_requests']==c['body_requests']+c['metadata']
        assert cell['calls']==sum(c[n] for n in ('lstat','opened','closed','identity_calls','body_calls'))
        assert data['begin']<=cell['start']<cell['stop']<=data['end']
        times[mode]=cell['stop']-cell['start']
        if packed:
            dec=cell['decode']
            assert dec['stream_end'] and dec['files']==50 and dec['logical_bytes']==1324179 and dec['largest_output_block']<=16384
        rates[mode].update(c)
        rates[mode].update(named_requests=cell['named_requests'],calls=cell['calls'])
    loaders[key]=dict(terminal=end,order=data['order'],elapsed_ns=times,readback=info['stdout'])
assert len(seen)==4
fixture_delta=rates['plain']['named_requests']-rates['packed']['named_requests']
assert fixture_delta==4045168
assert rates['plain']['calls']-rates['packed']['calls']==144
assert rates['plain']['logical_hashed']==rates['packed']['logical_hashed']==5296716
archive_bytes=control['archive']['bytes']+r['manifest']['bytes']
total_owner=sum(gr['body_requests']+gr['four_file_id_requests'] for gr in groups.values())
pair_sdk=total_owner+sum(c['named_requests'] for c in rates.values())+sum(extra.values())
# A single-route sensitivity uses only compressed reads and includes even the control/ABI
# reads. Old scenario already charges source intake and its own terminal metadata.
new_owner=sum(sum(groups[k][field] for field in ('body_requests','four_file_id_requests')) for k in ('compressed','manifest','fixture_source'))
old_group=sum(row['bytes']+1 for row in rows)*4
transport=rates['packed']['named_requests']+sum(extra.values())+new_owner
saving=old_group-transport
assert old_group==5296916
build=doc(study['stage'])
assert study['stage']==a['r56_V1221_to_V1223_image_profile_and_staged_set']['prepared_only']
prev=doc(doc(build['V1220'])['older_R2'])
readers=doc(prev['reader_measurement'])
candidate={Path(z['path']).name:z for z in build['files']}
def source(name):return read(candidate[name]).decode('utf8')
root,host,leaf=map(source,('root_provider.py','trusted_h.py','targeted_validator.py'))
api=source('direct_sdk.py')
facade=source('file_facade.py')
def const(body,key):
    return ast.literal_eval(next(n.value for n in ast.parse(body).body if isinstance(n,ast.Assign) and any(getattr(t,'id',None)==key for t in n.targets)))
sdk_ref=checked(Path(const(root,'SDK')),const(root,'SDK_SHA'))
assert sdk_ref['bytes']==const(root,'SDK_BYTES')==187148
assert 'raw = reader(SDK, SDK_BYTES)' in root
assert 'protection = Protection(initial_read,' in root
assert 'protection = helper.Protection(bounded_read,' in host
assert 'protection = helper.Protection(read_bytes,' in leaf
assert 'and all(sources.get(r["path"]) == r for r in manifest["host_sources"])' in root
assert 'master["sources"] == manifest["host_sources"]' in root
assert 'for reference in sources.values():' in root
assert all(x in root for x in ('protection.pin_read_source(reference)','root_source_pin = protection.pin_single_link_source(reference)',
                               'protection.pin_source(reference)','SELF, HOST, LEAF, SDK, PYTHON'))
assert 'expected = {SELF: None, VALIDATOR: VALIDATOR_SHA' in host
assert 'set(sources) == set(expected)' in host
assert 'api.read(handle, 1)' in api and 'remaining' in root
fixed=[row for row in readers['measured']['H']['files'] if row['group']=='fixed_source']
assert len(fixed)==6
initial={}
for row in fixed:
    name=row['leaf']
    n=candidate[name]['bytes'] if name in candidate else checked(Path(row['path']),row['sha256'])['bytes']
    initial[name]=n+1
initial['root_provider.py']=candidate['root_provider.py']['bytes']+1
initial['SDK']=sdk_ref['bytes']+1
assert len(initial)==8
extra_bootstrap={'ROOT':187149,'H':187149,'L':187149}
assert not any('SDK' in k for k in prev['new_distinct_read_sites'])
assert initial['root_provider.py']+build['conditional_source_cost_deltas']['root_reuse_adjustment']+prev['reconstructed_V1164_minimum']['original_root_reuse']==0

assert 'self.protected(handle, reference["path"])' in root and 'self.protected(handle, path)' in root
assert 'self._info(handle, 18, 24' in facade and 'self._info(handle, 1, 24' in facade
assert 'self._info(handle, 9, 8' in facade and 'read=capacity * 2' in facade
assert 'read=4096, calls=5' in facade and 'charge("descriptor_stability_recheck", read=4096)' in facade
assert 'charge("AccessCheck_maximum", read=1024)' in facade
def facts_width(path):
    n=4+len(str(path).encode("utf-16le"))//2
    assert n<=511
    return 24+24+8+2*(n+1)
def root_metadata(path,host_body=False):
    # ROOT source pin: first identity + final identity. H-body pin does not add a separate 48-byte close probe.
    return 2*facts_width(path)+2*4096+1024+(0 if host_body else 48)
projected_runtime=doc(build['minimum_lists'])['ROOT']['runtime_files']
shared={Path(n) for n in doc(build['V942'])['proposed_shared_image_rows']}
old_abi,=[p for p in shared if p.suffix.lower()=='.pyd']
assert candidate[old_abi.name]['parent_sha256']==candidate[old_abi.name]['sha256']
shared.remove(old_abi)
shared.add(Path(candidate[old_abi.name]['future_path']))
std={Path(row['path']) for row in rows}
root_set={Path(o['path']) for o in projected_runtime}-shared-{Path(candidate['root_provider.py']['future_path'])}
assert len(root_set)==73 and std<=root_set
initial_paths={item['leaf']:Path(item['path']) for item in fixed}
initial_paths.update({k:Path(candidate[k]['future_path']) for k in ('root_provider.py','targeted_validator.py','trusted_h.py')})
initial_paths['SDK']=Path(sdk_ref['path'])
assert set(initial)==set(initial_paths)
root_initial_security=sum(root_metadata(p,n=='trusted_h.py') for n,p in initial_paths.items())
root_runtime_security=sum(root_metadata(p) for p in root_set)
# The sensitivity retains old ROOT path, descriptor and rights checks. All of them are
# additional to the compressed experiment's own before/after identities.
mandatory=dict(ROOT_fixed_bodies_and_EOF=sum(initial.values()),SDK_bootstrap_three_owners=sum(extra_bootstrap.values()),
               ROOT_initial_eight_access_and_identity=root_initial_security,ROOT_nonshared_73_access_and_identity=root_runtime_security)
assert sum(initial.values())==792594 and sum(extra_bootstrap.values())==561447
routes={}
for name,row in build['possible_image_rows'].items():
    gaps=row['conditional_gap']
    corrected=[number+sum(mandatory.values()) for number in gaps]
    adjusted=[number-saving for number in corrected]
    routes[name]=dict(V1223_gap=gaps,with_newly_itemized_sites=corrected,
                      conditional_gap_after_transport=adjusted,official_credit=0)
assert all(x['conditional_gap_after_transport'][0]>0 for x in routes.values())
amounts={'ordinary_all_comparison_requests':pair_sdk,'explicit_body_saving':old_group-4*(len(read(r['archive']))+1),
      'paired_saving_with_identity':fixture_delta,'selected_new_owner_requests':new_owner,
      'selected_new_reader_inputs':sum(extra.values()),'projected_replacement_subtotal':transport,
      'net_against_old_body_only':saving,'new_archive_and_manifest_writes':archive_bytes}
summary=dict(schema='g2-v1228-ordinary-common-stdlib-and-root-cost/1',anchor=ledger,
    state='PAIR_VERIFIED_ADDITIONAL_ROOT_AND_SDK_COSTS_OPEN',owner=outer,profiles=loaders,held=groups,
    evidence= i['inputs'],paired= rates,additional_inputs=extra,amounts=amounts,
    prior_build=study['stage'],prior_R2=doc(build['V1220'])['older_R2'],sdk=sdk_ref,
    initial_files=initial,additional_items=mandatory,access_total=sum(mandatory.values()),
    scenarios=routes,elapsed_until_close_ns=r['closed_ns']-i['start'],
    scope=['The four readers are independent ordinary comparator processes, not dispatched roles.',
      'Explicit logical bytes hashed are unchanged. Archive bytes are verification-only. Control and ABI inputs are charged to the new route, even when a formal loader might already hold them.',
      'The original 106-source intake and historical issuer metadata already have their own rows. The test harness reads, serialization, implicit interpreter I/O, broader ACL checks, handoff and late failure costs are not fully priced.',
      'Recomputed ROOT security amounts are from V1223 paths and first successful identity queries only. No final-path fallback, cache artifact protection or allocation of shared costs is implied.',
      'The proposed assignment preserves every old ROOT name, descriptor and access probe in addition to the new identity checks. No new policy, archive trust or acceptance was granted.'],
    formal_approved_resources=a['formal_approved_resources'],formal_native_starts=0,
    formal_native_remaining=1,formal_R56_starts=0,formal_dispatch_allowed=False,
    actual_formal_overrun='UNKNOWN',protected_writes=0,automatic_retries=0)

target=HERE/'selected_sites.actual.json'
body=encode(summary)
if target.exists():assert target.read_bytes()==body
else:create(target,body)
print(json.dumps([ref(target,body),ref(Path(__file__),Path(__file__).read_bytes()),mandatory,amounts,routes]))