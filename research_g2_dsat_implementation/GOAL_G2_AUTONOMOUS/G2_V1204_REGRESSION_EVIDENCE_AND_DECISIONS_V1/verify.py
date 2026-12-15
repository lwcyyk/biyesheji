"""Reconcile the two regression chapters without dispatching any validation entry."""
import re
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
ledger=checked(ROOT/"G2_V1197_PARTIAL_LEDGER_V1.json","d400d1e86787731e532e1583802284b3a1ed89eb10b4f6af766ad2d065b48653")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1197'
assert prior['acceptance']['sha256']=='a774334d13f150f9dbc54382aa3d1ead5b37ebc0c27745a45cf796ab2221c88a'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError("required assertions disabled")
paper=checked(HERE/'G2_REGRESSION_EVIDENCE_V9.md','c4f0d7d61c1573a43b11479b31ea6efb6587dc5c058c487b99f64bc75ff06ac7')
resources=checked(ROOT/'G2_V1200_R47_R997_DECISION_INPUTS_V1/resources.review-only.json',
                  'd27312e216da556261b0e4a03d6cfb5a892ae114c3c957427335297e11527002')
readcost=checked(ROOT/'G2_V1203_R56_DISJOINT_R2_AND_TRACE_GATE_V1/selection.actual.json',
                 '27ca716a85b6ecbc5d0b176f95312c937acd9784c6683b7a7ab2d36c355caef6')
r=doc(resources)
h=doc(readcost)
evidence=dict(V1196=a['thesis_V1196_scoped_evidence']['report'],V1198=r['refs']['old_unknown'],
              V1199=r['refs']['R812_width'],V1200=resources,V1201=h['trace_basis'],
              V1202=h['reader_measurement'],V1203=readcost)
ref_checks={'V1199':r['refs']['R812_audit'],'V1202':h['measurement_source']}
for key,source,sha in [('V1200','reconcile.py','d1f60b56ce4cb44dedf4077186852a821ece5baa6d0e89cdd4affcf15882431f'),
        ('V1201','verify.py','233dd2d110d2d1d1eb10a37fb02e5d7f9306f15cef68d65af56f2fd38fcf0d4e'),
        ('V1203','verify.py','d5e9a4e63b1e25db4f3d2ba97651e1663790ad5d74855d92a8152a36c7044742')]:
    ref_checks[key]=checked(Path(evidence[key]['path']).with_name(source),sha)
for x in (*evidence.values(),*ref_checks.values()):read(x)
failure=doc(evidence['V1198'])
assert failure['state']=='UNKNOWN_NO_RETRY' and failure['formal_R47_starts']==0 and failure['attempts_remaining']==0
assert failure['traceback'].strip().endswith('ValueError: T20_RESULT_EVENT_KINDS')
arch=doc(evidence['V1199'])
assert doc(failure['intent'])==arch['input_refs']
for z in arch['input_refs'].values():
    if type(z)==dict and {'path','sha256','bytes'}<=z.keys():read(z)
assert not arch['observer_probe_repeated'] and not arch['official_values_issued']
read(arch['proposed_correction'])
assert r['fields']==sum(len(row) for row in r['candidate_numbers'].values())==36
assert len(r['driver_mappings'])==9 and not r['execution_authorized'] and not r['full_envelope_closed']
assert r['historical_timeout']=='UNKNOWN_NO_RETRY' and r['undecided']==a['formal_approved_resources']
for refitem in r['refs'].values():read(refitem)
for case in ('normal','timeout'):
    receipt=doc(resources)['case_limits_and_observations'][case]
    assert receipt['waits']+2==receipt['sample_count']
    assert (receipt['preflight_included'],receipt['after_snapshot_selected'])==(4464,5)
assert [r['same_timeout_first_sample_ideal_sensitivity'][k]['work']['ideal_samples_with_two_bookends'] for k in ('200','1000')]==[448,92]
checks=0
for depth,x in arch['projected_by_depth'].items():
    n=x['named_cost']
    assert n['control_events']==84+int(depth)
    assert n['observation_events']==2938+77+n['control_events']
    assert n['child_native_api_calls']==n['native_events']+2*(n['observation_events']-9+15)
    assert x['joint_state_width']==x['state_width']+sum(f['conditional_bytes'] for f in x['phase_files'].values())==72851
    assert sum(k['delta'] for k in x['phase_files'].values())==424
    assert x['joint_state_width']-arch['child_shared_prior_bytes']==427
    checks+=len(x['phase_files'])
assert checks==56
fx=arch['failure_shape']
assert fx['at_maximum']==65535 and fx['one_more']-fx['cap']==11 and fx['reachability_from_frozen_test']=='UNKNOWN'
tr=doc(evidence['V1201'])
cost=doc(evidence['V1202'])
assert all(u['anchor']==ledger for u in (tr,cost,h,r,arch))
assert tr['R52_approved'] is None and tr['counter_boundary']['first_refusal']==20481
assert tr['R52_proposed_only']==doc(tr['sources']['R52_budget'])['resources'][0]['proposed_maximum']
check_w=[]
for key,entry in tr['archived_ordinary_results'].items():
    w=doc(entry['raw_source'])['roles']['W']
    assert w['connected']['birth']==entry['original']
    assert w['role_receipt']['workload']['budget']['trace']==entry['counts']['trace_callbacks']
    assert entry['counts']['trace_callbacks']+entry['margin_to_R52']['trace_callbacks']==20480
    assert sum(len(row['witness']['events']) for row in map(json.loads,read(entry['witness']).splitlines()))==1121
    check_w.append(digest(read(entry['witness'])))
assert len(set(check_w))==1 and tr['trace_counts']==[31856,32036,32116]
call_counts={}
for k,group in cost['measured'].items():
    call_counts[k]=sum(row['calls'] for row in group['files'])
    assert call_counts[k]==group['explicit_calls']
    assert sum(row['read_requested'] for row in group['files'])==group['explicit_reads']
assert sum(call_counts.values())==cost['three_reader_calls']==4086
assert sum(h['reconstructed_V1164_minimum'].values())==h['prior_interval'][0]
delta=sum(h['new_distinct_read_sites'].values())
assert [z+delta for z in h['prior_interval']]==h['current_selected_range']
assert [z-33554432 for z in h['current_selected_range']]==h['current_proof_gap']==[2318842,2318854]
assert h['explicit_call_sensitivity']['remaining_before_other_costs']==1657
index=dict(schema='g2-v1204-regression-claims-index/1',anchor=ledger,paper=paper,verifier=ref(Path(__file__),Path(__file__).read_bytes()),
       evidence=evidence,checkers=ref_checks,counter_shape_checks=checks,
       R997_candidate_fields=r['fields'],R812_failed_case=arch['original_unknown'],R812_limit_probe_retried=False,
       R56_calls=call_counts,R56_trace_counts=tr['trace_counts'],R56_trace_limit=20480,R56_joint_proof_gap=h['current_proof_gap'],
       actual_formal_overrun='UNKNOWN',formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,
       formal_R56='NOT_RUN',formal_28_54='NOT_RUN',goal_complete=False)
if __name__=='__main__':
    path=HERE/'evidence_index.json'
    assert path.read_bytes()==encode(index)
    links=re.findall(r'\]\(([^)]+)\)',read(paper).decode('utf8'))
    assert all((HERE/p).is_file() for p in links)
    print(json.dumps([ref(path,path.read_bytes()),index['verifier'],len(links),'VERIFIED_REGRESSION_EVIDENCE_ONLY']))
