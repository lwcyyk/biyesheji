"""Verify the V7 evidence supplement without starting any experimental role."""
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
ledger=checked(ROOT/"G2_V1173_PARTIAL_LEDGER_V1.json","c059528b3f2f016f42aacf99ed04893466ecefc5dceb3cf08ce6989bf2c07349")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1173'
assert prior['acceptance']['sha256']=='c0567c991a019e54a254a9ae55580d42b2416b0f335c380cc62c82703651b67c'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError("run without -O")
references={}
def check_one(name,path,hashcode):
    references[name]=checked(ROOT/path,hashcode)
    return doc(references[name]) if path.endswith('.json') else read(references[name])
timeref=a['native_V1172_in_person_comparison_and_R8']['readback']
r8=doc(timeref)
references['R8']=timeref
timing=doc(r8['result'])
intent=doc(r8['intent'])
assert timing['intent']==r8['intent'] and intent['options'][timing['choice']]==intent['target']
elapsed=timing['observed_ns']-timing['start_ns']
assert elapsed==19249198100 and not timing['site_decision_issued']
assert r8['original']['residual_ns_if_review_begins_at_original_ready_edges']=={'earliest':9000000000-elapsed,'latest':250000000-elapsed}
coord=r8['coordinated_unapproved_example']
assert coord['offsets_ms_and_poll_controls']['supervisor_work_ms']-coord['offsets_ms_and_poll_controls']['approval_until_ms']==5000
assert 42_000_000_000-19_750_000_000-elapsed==3000801900
r47=check_one('R47','G2_V1174_R47_R997_PREFLIGHT_AND_WITNESS_V1/R997_envelope.actual.json',
    'dfd3ce75138d327762b9b9116f86e7865b1aa009b8ebc8210bd8315588486e90')
r56=check_one('R56','G2_V1175_R56_SAME_ATTEMPT_R2_WINDOW_V1/readback.actual.json',
    '078377cc33ce90df0a52b23e03509e38f632a44cb820b6ad8df53914dcd9b534')
native=check_one('Native','G2_V1176_NATIVE_RETAINED_TERMINAL_CONTROLS_V1/terminal_controls.actual.json',
    '81d5c2707824abd156a1d36d343ecce0cfc54e99f9a5fc62142206a2f657336f')
for info in [r47,r56,native]:
    assert info['anchor']==ledger and not info['formal_dispatch_allowed']
    assert info['formal_native_starts']==0 and info['formal_native_remaining']==1
assert native['selected_joint_bytes']-native['historical_reference']==native['proof_gap']==1782166
assert native['formal_approved_resources']==a['formal_approved_resources']
assert sum(t['state']=='UNKNOWN_ORIGINALS_RETAINED' for t in native['surrogate_terminal_checks'])==9
assert len(native['retained_stdout'])==10 and native['intercepted_no_deadline_wait_requests']['report']==20
assert all(r['record_success_and_failure_both_request_untimed_wait'] for r in native['retained_stdout'].values())
read(native['selected_components']['PositiveManager'])
limits=r47['conditional_explicit_R2']
assert limits['fixed_rows']['read_requested']+7*(2097152+1)==limits['request_upper_before_extra_data_reads']
assert limits['request_upper_before_extra_data_reads']+53*65536==67076683
assert r47['conditional_nonfinal_peak']+r47['conditional_final_peak']==r47['conditional_inner_bytes']==512796
assert r47['selected_sizing']['witness_bytes']-r47['conditional_inner_bytes']==11492
for name,r in r47['observed'].items():
    data=read(r['witness'])
    assert len(data)-r['confirmed_prefix_bytes']==r['retained_unconfirmed']
    assert r['charged_unconfirmed']-r['retained_unconfirmed']==r['charged_unretained']
    assert r['charged_unretained']==(17549 if name=='first_failure' else 0)
    for ev in r['T20_originals']:read(ev)
    assert r['T20_chain_verified'] and r['recovery_wrong_predecessor_refusals']==['V01','V02']
    assert sum(t['bytes']+1 for t in r['T20_originals'])==r['T20_request']
v6=a['thesis_V1151_scoped_evidence']
references['V6_index']=v6['index']
references['V6_report']=v6['report']
index=doc(v6['index'])
assert digest(read(v6['report']))==index['paper_sha256']
normal_inputs=doc(r56['workload_refs'])
bridge={}
for name,raw_key in [('normal','V1136_actual'),('first_failure','V1130_actual')]:
    raw=r56['source_refs'][raw_key]
    attempt=doc(raw)
    new=r56['branches'][name]
    frozen=doc(new['source'])
    issuer=read(frozen['issuer']).decode('utf8')
    old=index['R56'][name]
    assert attempt['issuer']==new['issuer']
    assert old['V1139_bytes']==new['original_selected']
    assert old['selected_requests_bytes']==old['V1139_bytes']+sum(old['named_additions_bytes'].values())
    # Reconcile both sets with a single charge for each distinct invocation.
    unique_v6=old['named_additions_bytes'].get('issuer_separate_postrun_witness_read',0)
    if name=='normal':
        assert 'stream.read(witness["bytes"]+1)' in issuer
        witness=attempt['W_workload']['witness']
        assert len(read(witness))+1==unique_v6==128148
    else:assert unique_v6==0
    cp314=new['removed_prior_CP314_ack_metadata']
    extra={'raw_streams':new['separate_owner_charges']['dual_stream_body_and_EOF_requests'],
           'markers':new['separate_owner_charges']['stdin_marker_requests_except_carrier_in_base']}
    if name=='normal':
        w=new['roles']['W']['extra']
        for k in ['W_wrapper_explicit_payload_read','W_prelude_named_metadata','W_extension_metadata']:extra[k]=w[k]
    combined=new['selected_excluding_unverified_CP314_width']+unique_v6
    assert combined==old['selected_requests_bytes']-cp314+sum(extra.values())
    dep_path=Path(raw['path']).with_name('fixture.dependencies.json')
    depref=checked(dep_path,r56['workload_refs']['sha256'])
    dep=doc(depref)
    assert dep==normal_inputs and issuer.count('=hold_W_sources(listeners)')==1
    assert 'raw=handle.read(length+1)' in issuer and 'data=source.read(catalogue_pin["bytes"]+1)' in issuer
    assert 'for name, row in frozen["lease_dependencies"].items()' in issuer
    extras={**dep['lease_dependencies'],'holder':dep['T01_holder_helper'],'catalogue':dep['current_catalogue']}
    reads={k:len(read(row))+1 for k,row in extras.items()}
    assert sum(reads.values())==129172
    selected=combined+sum(reads.values())
    assert selected=={'normal':27728763,'first_failure':25123314}[name]
    job=attempt['root_resource']
    diff=job['job_after_all_original_role_terminals']['job_commit_peak']-job['live_job']['job_commit_peak']
    assert diff==new['job_commit']['early_shortfall']
    bridge[name]=dict(original_issuer=new['issuer'],V6=old['selected_requests_bytes'],V1175=new['selected_excluding_unverified_CP314_width'],
        earlier_ack_estimate_excluded=cp314,V6_exclusive_postrun_witness=unique_v6,V1175_exclusive=extra,
        union_before_dependencies=combined,dependency_reference_now=depref,additional_control_reads_if_same_inputs=reads,
        selected_if_archived_dependencies_match=selected,unpriced_CP314_polls=new['CP314_serial_and_ack_peeks'],
        job_peak_delta=diff)
assert r56['formal_proof_gap_unchanged']==[122770,122782]
summary=dict(schema='g2-thesis-supplement-v7/1',evidence=references,R56_read_bridge=bridge,
        R47_conditional_inner_bytes=r47['conditional_inner_bytes'],native_sample_ns=elapsed,
        R7_selected_gap=native['proof_gap'],formal_projection_gap=r56['formal_proof_gap_unchanged'],
        scope='Per-branch archived measurements and conditional estimates only. The dependency copies agree at review, not an additional original identity attestation.',
        formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,formal_R56='NOT_RUN',formal_28_54='NOT_RUN',
        formal_values=a['formal_approved_resources'],formal_actual_overrun='UNKNOWN',goal_complete=False)

import re
summary['paper']=checked(HERE/'G2_THESIS_EVIDENCE_V7.md','f87d56ca6b780b7fdaf7112d15abfbc0de2c9da1dc24dc9ccc20d3391b6a9852')
summary['verifier']=ref(Path(__file__),Path(__file__).read_bytes())
idx=HERE/'evidence_index.json'
body=encode(summary)
if __name__=='__main__':
    assert idx.read_bytes()==body
    links=re.findall(r'\]\(([^)]+)\)',read(summary['paper']).decode('utf8'))
    assert len(links)>=8 and all((HERE/link).is_file() for link in links)
    print(json.dumps(dict(state='PASS_V7_ARCHIVE_READBACK_ONLY',links=len(links),index=ref(idx,body),verifier=summary['verifier'],
                          new_starts=0,formal_dispatch_allowed=False,goal_complete=False)))
