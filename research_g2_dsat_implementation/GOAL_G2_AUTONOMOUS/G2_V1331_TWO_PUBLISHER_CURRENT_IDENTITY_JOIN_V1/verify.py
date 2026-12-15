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
ledger=checked(ROOT/"G2_V1327_PARTIAL_LEDGER_V1.json","e2252b412c614d003a679cc098b876787e6433b88ad0b7d6f9330f9c9080ac96")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1327'
assert prior['acceptance']['sha256']=='d31d47ad835a4f49d2141f886b6c7d7cb8ca353f26cd0a486dab07d00a1d7ab4'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import sys,types
if not __debug__:raise RuntimeError('assertions required')
cross=a['V1325_V1326_combined_handoff_and_preread_check']
presentation=doc(cross['checked'])
controls=doc(cross['existing_control'])
assert presentation['packages_in_order']==cross['ordered']==controls['current_packages']
assert cross['verifier']['sha256']=='365009083b5d056ed0b0882cda1bd8377bc42212b22546ed1b9cea038997b74f'
checker=types.ModuleType('_verified_publication_data_only')
checker.__file__=cross['verifier']['path']
exec(compile(read(cross['verifier']),checker.__file__,'exec',dont_inherit=True),checker.__dict__)
assert checker.current==cross['ordered']
order=['V1324','V1274']
assert list(checker.current)==order
assert presentation['source_bytes']==374327
def save(path,x):
    data=x if isinstance(x,bytes) else encode(x)
    create(path,data)
    return ref(path,data)

import ast
from collections import Counter
folder=ROOT/'G2_V1330_TWO_PUBLISHER_ORIGINALS_AND_READBACKS_V1'/'actual'
outside=checked(folder/'outside.actual.json','0af9439f5dc6553907bef4a4f679135cf6613abc0c54b8a70518e0c578ecb3dd')
batch=doc(outside)
issued=doc(batch['intent'])
assert batch['anchor']==issued['anchor']==ledger and batch['state']=='BOTH_FROZEN_INDEPENDENT_READBACKS_COMPLETED'
assert issued['checker']==cross['verifier'] and issued['wrapper']==cross['checked'] and issued['order']==order
assert issued['source']['sha256']=='b9455b905a63b7f2fbd5aee7dc14d260bb8cb11613c5036eeaff1abdb6f8e6c4' and issued['one_readback_each'] and issued['automatic_retries']==0
read(issued['source'])

assert issued['order']==order and batch['automatic_retries']==batch['protected_writes']==0
assert batch['formal_native_starts']==batch['formal_R47_starts']==batch['formal_R56_starts']==0 and batch['formal_native_remaining']==1
assert not batch['formal_dispatch_allowed']
assert issued['source']['sha256']==digest(read(issued['source']))
def one_assignment(src,key):
    return ast.literal_eval(next(n.value for n in ast.parse(src).body if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)==key))
assert digest(one_assignment(read(issued['source']),'bootstrap').encode())==issued['bootstrap_sha']
rows={};joined={};loc=[outside,batch['intent']]
role_physical={};procs=set();all_ids=set()
meter_keys=['calls','tail_calls','read_requests','tail_read_requests','write_requests','tail_write_requests','clock_reads']
for k in order:
    spec=checker.plan_info(k)
    item=issued['inputs'][k];out=batch['statuses'][k]
    assert item['entry']==spec['docs']['publisher'] and item['wrapper']==spec['docs']['wrapper']
    pub_info,data=checker.gather(spec)
    status=checker.verify(k,spec,pub_info,data)
    assert status==out['comparison'] and status['independent_record_present'] and not status['mandatory_physical_verification_outstanding']
    pre_info={n:q for n,q in pub_info.items() if n!='readback'}
    assert pre_info==item['artifacts'] and pub_info['readback']==out['readback']
    assert checker.verify(k,spec,pre_info,{n:r for n,r in data.items() if n!='readback'})==item['evidence']
    assert data['exit']==item['exit'] and item['package']==spec['package']
    terminal=doc(out['terminal'])
    first=doc(terminal['birth'])
    intent=doc(first['intent'])
    assert intent['origin']==k and intent['before']==item['evidence'] and intent['source']==item['entry'] and intent['wrapper']==item['wrapper']
    assert intent['mode']=='--independent-readback' and intent['once']==1 and intent['automatic_retries']==0
    assert intent['at']<=first['at']<terminal['at']
    assert terminal['close_returned'] and terminal['exit']==0 and not terminal['late']
    assert terminal['stdout_end'] and terminal['stderr_end'] and read(terminal['stderr'])==b''
    assert doc(terminal['stdout'])==dict(state=data['readback']['state'],objects=status['files'])
    loc.extend([out['terminal'],terminal['birth'],first['intent'],terminal['stdout'],terminal['stderr']])
    reader=data['readback'];who=reader['actor']
    assert first['original']['exited']=='0'
    assert all(str(who[n])==str(first['original'][n])==str(terminal['original'][n]) for n in ('pid','created'))
    assert int(terminal['original']['exited'])>who['created']>int(item['exit']['child_exited'])
    assert who['image']==item['exit']['child_image']
    assert data['output']['original_console']['pid']==presentation['host']['pid']
    assert str(data['output']['original_console']['created'])==presentation['host']['created']
    for x in (who,data['output']['publisher_identity']):procs.add((x['pid'],str(x['created'])))
    source_objects=spec['check']['source_objects']
    for entry,orig,actual in zip(spec['rows'],source_objects,reader['objects'],strict=True):
        source=entry['frozen_source']
        real,_=checker.held(Path(source['path']),source['bytes'])
        assert orig['identity']==real['identity'] and source['sha256']==real['sha256']
        assert entry['role']==actual['role']==orig['role']
        assert actual['identity']!=real['identity'] and not actual['directory'] and actual['eof']
        assert actual['path']==entry['protected_target'] and all(actual[f]==source[f] for f in ('sha256','bytes'))
        assert read(source)==read(actual)
        assert actual['identity'] not in all_ids and real['identity'] not in all_ids
        all_ids.update([actual['identity'],real['identity']])
        role_physical[entry['role']]=dict(**actual,descriptor_protected=True,readback_state='PASS')
    slots=[r['identity'] for r in pub_info.values()]
    assert len(slots)==len(set(slots))
    main=data['output']
    for x in (main,reader):
        m=x['meter_snapshot_before_final_record']
        assert m['live_handles']==m['process_starts']==m['created_directories']==0
    joined[k]=dict(package=spec['package'],inputs=spec['docs']['inputs'],host=spec['host'],approved_scope='PREPARATION_ONLY',
         evidence=pub_info,origin=main['publisher_identity'],publisher_exit=data['exit'],reader_terminal=terminal,
         reader_original=terminal['original'],reader_evidence=out['terminal'],reader_state=reader['state'],objects=reader['objects'],
         journal_entries=len(data['journal']),body_bytes=sum(z['bytes'] for z in reader['objects']),
         publisher_meter=main['meter_snapshot_before_final_record'],reader_meter=reader['meter_snapshot_before_final_record'],
         publication_starts=1,publication_remaining=0,independent_readbacks=1,independent_readback_remaining=0)
assert len(procs)==4 and len(role_physical)==6 and len(all_ids)==12
assert len(loc)==12 and {Path(x['path']) for x in loc}==set(folder.iterdir())
assert int(joined['V1324']['publisher_exit']['child_exited'])<=int(joined['V1274']['publisher_exit']['child_created'])
assert int(joined['V1324']['reader_original']['exited'])<=int(joined['V1274']['reader_original']['created'])
assert sum(q['body_bytes'] for q in joined.values())==374327 and sum(q['journal_entries'] for q in joined.values())==24
assert all(x['publisher_exit']['native_exit']==0 and x['reader_terminal']['exit']==0 for x in joined.values())
native=a['native_V1316_V1317_seal_producer_rebinding']
prior_route=doc(a['native_V1150_current_console_draft_and_ordinary_source_window']['source_route'])
prior_sources=prior_route['current_eight_role_records']
assert len(prior_sources)==8 and not set(x['identity']for x in prior_sources.values()).intersection(all_ids)
assert doc(joined['V1324']['evidence']['readback'])['predecessor_originals']=={k:v['identity']for k,v in prior_sources.items()}
for k,obj in native['components'].items():
    assert obj['future_identity'] is None and role_physical[k]['path']==obj['future_path']
    assert read(role_physical[k])==read(obj['local'])
R47=a['r47_V1265_to_V1268_output_preflight_and_custody']
for k,label in [('driver','R47Driver'),('supervisor','R47Supervisor')]:
    row=R47['source_pair'][k]
    assert row['proposed_path']==role_physical[label]['path'] and read(row['local'])==read(role_physical[label])
def seal(name,obj):
    output=HERE/name
    raw=encode(obj)
    if output.exists():assert output.read_bytes()==raw
    else:create(output,raw)
    print(json.dumps(ref(output,raw)))

record=dict(schema='g2-v1331-two-code-release-joins/1',anchor=ledger,checked_handoff=cross['checked'],provenance_check=cross['verifier'],
    verifier=ref(Path(__file__),Path(__file__).read_bytes()),source=outside,ordinary_inventory=loc,publications=joined,
    objects=role_physical,total_body_bytes=374327,ordered_steps=24,distinct_publisher_and_reader_instances=len(procs),
    state='BOTH_PROTECTED_PUBLICATIONS_AND_TWO_ORIGINAL_READBACKS_CONFIRMED',
    qualifications=['Two publication sequences only, not a formal activation or approved resource certificate.',
        'Reader stream completion is based on communicate returning and both streams closing. Publisher EOF is separately attested per stream.',
        'A protected exit document records the preceding facts. The publisher exit record writer cannot attest its own close return in that same file.',
        'Meters precede the corresponding last record. Do not interpret them as whole-process totals.'],
    protected_code_files=6,protected_exit_records=2,new_approvals=0,automatic_retries=0,
    formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,formal_R47_starts=0,formal_R56_starts=0)
seal('independent.json',record)
