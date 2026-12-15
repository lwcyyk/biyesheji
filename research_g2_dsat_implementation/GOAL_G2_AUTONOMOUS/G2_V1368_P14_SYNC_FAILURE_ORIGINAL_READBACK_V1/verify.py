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
ledger=checked(ROOT/"G2_V1361_PARTIAL_LEDGER_V1.json","7e307271f5a480f9d87e78d13a773e8a6bed699b2bac2f37950583d05d95679b")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1361'
assert prior['acceptance']['sha256']=='ffdb53bf8b4365c02fd73da677d0837ecbba26bf14bf5229bc71e684bcab43a1'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
top=ROOT/'G2_V1367_P14_REAL_READER_RECEIPT_FAILURE_DATA_V1'
folder=top/'actual'
outside=checked(folder/'outside.actual.json','10d19a8d99909631470d614dc60df4e74710bdaff95bae8b22c0f3eb8edb5e30')
run=doc(outside)
ticket=doc(run['intent'])
cfg=doc(ticket['plan'])
audit=doc(cfg['control'])

def make(path):return ref(path,path.read_bytes())
assert run['state']=='ORDINARY_TWO_EXPECTED_RECEIPT_SYNC_FAILURES_ARCHIVED'
assert not run['automatic_retries'] and run['ordinary_remaining']==0 and not run['formal_native_starts']
assert ticket['owner']['sha256']=='fdad6b48762e47200f20e7c305b1d61beca0d621053eadca85ad5d7c73f03e93'
assert ticket['quota_each']==1 and not ticket['automatic_retries'] and ticket['anchor']==ledger==cfg['anchor']==run['anchor']
assert cfg['script']['sha256']=='c48ce4dc699276a1fc60e432eafa1ad1b827afc97b3518439353b2e2ac01b571'
assert audit['formal_native_starts']==0 and not cfg['approved'] and cfg['fixture_only']
originals=doc(run['held_records'])
assert len(originals)==len({v['identity']for v in originals})==run['held']==run['released']==22
byname={t['path']:t for t in originals}
assert byname[cfg['reader']['path']]['identity']==cfg['reader']['identity']
for orig in originals:
    assert orig['links']==1 and orig['body_and_EOF_requested']==orig['bytes']+1
    read(orig)
for rec in [cfg['reader'],cfg['scope'],cfg['preparation'],cfg['script'],*cfg['fixed_inputs'],ticket['plan'],ticket['owner'],
            ticket['helper'],ticket['control'],cfg['control'],*[z['data'] for z in cfg['vectors'].values()]]:
    assert all(byname[rec['path']][k]==rec[k]for k in ('sha256','bytes'))
causal=doc(audit['causal']);normal=doc(causal['source'])
assert causal['P14']==cfg['reader']
slots=doc(cfg['prior_slots'])['conditional_current_build_account']['existing_native_fixed_slots']
assert cfg['outer_comparison']==slots['outer_stderr.raw']==409600
assert slots['outer_stdout.raw']==0 and slots['supervisor_receipt.json']==262143
prev=doc(a['native_V1351_V1352_terminal_field_widths']['independent'])
assert prev['fixed_five']['keeper_raw']==434176 and sum(slots.values())+73728+8192==prev['sum_five']
assert prev['sum_five']==1413691 and prev['local']==113286
A=655360
BH=2097152-A
def segment(item,blob):
    p=item['offset'];n=item['bytes']
    raw=blob[p:p+n]
    assert len(raw)==n and digest(raw)==item['sha256']
    return raw
facts={}
last=run['ready']
for name,kind in [('captured','without_extra_positive_reads'),('corner','causal_upper')]:
    item=cfg['vectors'][name]
    end=doc(run['terminals'][name]);start=doc(end['birth'])
    assert start['intent']==run['intent'] and start['request']['plan']==ticket['plan']
    assert start['request']['parent']==ticket['holder']['pid'] and start['request']['pid']==end['original']['pid']
    assert start['original']=={**end['original'],'exited':'0'} and int(end['original']['exited'])>int(end['original']['created'])
    assert end['exit']==1 and not end['late'] and end['eof']=={'stdout':True,'stderr':True} and end['closed']
    assert last<=start['start']<=start['at']<end['at']<=run['last_check']
    last=end['at']
    emitted=doc(end['stdout']);err=read(end['stderr'])
    assert emitted['request']==start['request'] and emitted['standard_error_format_only']
    assert emitted['syncs']==252 and emitted['terminal_attempts']==1 and emitted['last']=='PROBE_RECEIPT.json'
    assert b'ExceptionGroup: R58_KNOWN_ERROR_AND_AVAILABLE_CLEANUP_EVIDENCE (2 sub-exceptions)' in err and b'OSError: V1367_INJECTED_RECEIPT_SYNC_FAILURE' in err
    assert err.count(b'AVAILABLE_ROLE_CHANNEL_PREFIX')==1
    line,=[t for t in err.splitlines()if b'AVAILABLE_ROLE_CHANNEL_PREFIX' in t]
    token=b"('AVAILABLE_ROLE_CHANNEL_PREFIX', "
    assert line.endswith(b'})') and token in line
    record=ast.literal_eval(line[line.index(token)+len(token):-1].decode('ascii'))
    assert set(record)=={'raw_stdout_hex','raw_stderr_hex','reader_emergency','native_pending','explicit_IO_prefix'}
    assert not record['raw_stderr_hex']and not record['reader_emergency']and not record['native_pending']
    blob=read(item['data'])
    contents={k:segment(v,blob) for k,v in item['slots'].items()}
    assert sum(map(len,contents.values()))==len(blob)
    assert set(emitted['files'])==set(cfg['order'])==set(contents)-{'io_vectors'}
    for key,res in emitted['files'].items():
        assert res['same'] and res['closed'] and res['close_attempted']
        assert digest(contents[key])==res['digest'] and len(contents[key])==res['width']
    for key,rec in emitted['records'].items():
        assert rec['requested']==rec['returned']==len(contents[key])
        assert rec['protocol']==('UNKNOWN'if key=='PROBE_RECEIPT.json' else 'CONFIRMED')
    assert emitted['witness']==dict(confirmed=len(contents['NATIVE_CALL_WITNESS.jsonl']),unknown=0)
    assert item['modeled_file_requests']==emitted['total']==sum(v['width']for v in emitted['files'].values())
    assert record['explicit_IO_prefix']==json.loads(contents['io_vectors'])==json.loads(contents['OWNERSHIP_LEDGER.json'])['explicit_IO_P']
    sent=b'';returned=b''
    for row in record['explicit_IO_prefix']:
        if row['operation']=='ReadFile':
            if row['payload_hex']=='UNKNOWN':
                assert row['returned']=='UNKNOWN'and row['last_error']==109
            else:
                positive=bytes.fromhex(row['payload_hex'])
                assert row['returned']==len(positive)<=row['requested']
                returned+=positive
        else:
            assert row['operation']=='WriteFile'
            sent+=bytes.fromhex(row['original_payload_hex'])
    assert returned==bytes.fromhex(record['raw_stdout_hex'])==contents['stdout.raw']
    assert len(sent)==item['downward']==3559 and len(returned)==item['upward']
    if name=='captured':
        assert returned==read(audit['lanes']['H_to_P']['original'])
        assert sent==read(audit['lanes']['P_to_H']['original'])
    shape=causal[kind]
    assert item['source_prefix']==shape['prefix']
    assert 4*len(returned)+2*len(sent)==item['diagnostic_content_floor']
    assert len(err)-item['diagnostic_content_floor']==3396
    gap=len(err)-cfg['outer_comparison']
    # Preserve both policies separately. Use one terminal stderr lane with an incremental price only at overflow.
    delta=max(0,gap)
    subP=emitted['total']-len(contents['SOURCE_AND_PLATFORM_LOCK.json'])
    assert all(len(contents[k])==shape['files'][k] for k in cfg['order'] if k not in ('OWNERSHIP_LEDGER.json','PROBE_RECEIPT.json'))
    s_plus_keeper=slots['supervisor_receipt.json']+slots['supervisor_receipt.json.readback.json']+max(cfg['outer_comparison'],len(err))
    selected=emitted['total']+sum(shape['writes'].values())+max(normal['draft_S_in_P'],s_plus_keeper)
    facts[name]=dict(original=end['original'],exit=end['exit'],eof=end['eof'],stdout=end['stdout'],stderr=end['stderr'],
        files_total=emitted['total'],selected_seven=subP,received=len(returned),control_sent=len(sent),
        diagnostic_content=item['diagnostic_content_floor'],stderr_size=len(err),format_overhead=3396,
        receipt_returned=emitted['records']['PROBE_RECEIPT.json']['returned'],receipt_protocol='UNKNOWN',all_close_returned=True,
        outer_stderr_gap=gap,increment_without_recharging=delta,
        reservation_example=dict(supervisor_and_readback_with_lane=s_plus_keeper,
            difference_vs_draft_S=s_plus_keeper-normal['draft_S_in_P'],R6_selected_with_S_once=selected,
            R6_signed_gap=selected-2097152,R7_selected_without_three_additional_owners=prev['sum_five']+delta+subP,
            R7_if_same_five_groups_gap=prev['sum_five']+delta+subP-BH))
assert facts['captured']['outer_stderr_gap']==-110274 and facts['corner']['outer_stderr_gap']==154222
assert facts['corner']['stderr_size']-facts['captured']['stderr_size']==4*(138327-72203)
assert run['closed_ns']<=ticket['end'] and run['last_check']<=run['closed_ns']
inventory=[make(t)for t in sorted(folder.iterdir())]
assert len(inventory)==11
report=dict(schema='g2-v1368-error-dual-stream-prices/1',anchor=ledger,source=outside,program=make(Path(__file__)),
    state='TWO_EXPECTED_EXCEPTIONS_VERIFIED_RECEIPT_PROTOCOL_UNKNOWN',fixture=ticket['plan'],prior=cfg['control'],inventory=inventory,
    inputs=run['held_records'],held=run['held'],released=run['released'],cases=facts,keeper_slot=cfg['outer_comparison'],
    comparison=cfg['prior_slots'],slot_groups=a['native_V1351_V1352_terminal_field_widths']['independent'],
    limits=['Observed diagnostic subprocess stderr and exit in two different processes. Only the first case reuses the measured directional input. Both use simulated final evidence streams and one injected fsync failure each.',
       'A write and close with a failed sync do not establish durable confirmation. The current proof does not establish actual Keeper capture or full failure reachability.',
       'Per-case numbers compare current capped slots with fixture widths. They include the selected S receipt/readback and stderr just once. The diagnostic harness stdout is distinct from the modeled P stream. All additional owners, failure demand, authorization and full runtime are open.'],
    role_starts=0,formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,protected_writes=0,
    automatic_retries=0,ordinary_remaining=0,actual_formal_overrun='UNKNOWN',formal_approved_resources=a['formal_approved_resources'])
out=HERE/'independent.json'
create(out,encode(report))
print(make(out),[t['reservation_example']for t in facts.values()])
