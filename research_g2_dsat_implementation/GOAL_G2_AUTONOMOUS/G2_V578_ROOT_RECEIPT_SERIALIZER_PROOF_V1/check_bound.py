"""Deterministic arithmetic/source bindings for the independent R7 proof.

The reviewer supplies phase/reachability arguments; this checker verifies the
immutable inputs, path width and numerical envelope without running ROOT.
"""
from pathlib import Path
from hashlib import sha256
import json
import re

HERE=Path(__file__).resolve().parent;BASE=HERE.parent
ROOT=BASE/'G2_V572_ROOT_S_ISSUER_BINDING_V1/ROOT'
def ref(path):
    raw=path.read_bytes();return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}
root=ref(ROOT/'root_candidate.c');core=ref(ROOT/'core_trace_guard_diagnostic.c')
assert root['sha256']=='110643f0d911ce63c45d64cf7e92c31ccc7a3d1f33635cf93b04d428ddd46508'
assert core['sha256']=='d1e593207dc5e4390a70663d23737c57675ec9093eab8f60bd1558a81d191b2d'
root_text=(ROOT/'root_candidate.c').read_text(encoding='utf-8')
core_text=(ROOT/'core_trace_guard_diagnostic.c').read_text(encoding='utf-8')
assert 'C.handle_cap=64;' in root_text
prefix_match=re.search(r'^#define RESEARCH_PATH L"((?:\\.|[^"\\])*)"',core_text,re.M)
prefix=json.loads('"'+prefix_match.group(1)+'"')
paths=[prefix+'\\G2_NATIVE_FORMAL_ATTEMPT_'+'9'*6+'_ROOT\\'+name for name in ('ROOT_S_STDOUT.raw','ROOT_S_STDERR.raw')]
path_widths=[len(json.dumps(path,ensure_ascii=True))-2 for path in paths]
assert max(path_widths)<=140,(paths,path_widths)
samples_path=BASE/'G2_V550_ROOT_STDOUT_BIRTH_NOTICE_CANDIDATE_V1/CONTROL/control.actual.json'
samples=json.loads(samples_path.read_text(encoding='utf-8'))
sample_rows=[row for row in samples['rows'] if 'conditional_upper' in row]
assert max(row['conditional_upper'] for row in sample_rows)==139805
prior=139805;old_slots=160;reachable_slots=64;per_slot=143
added_fields={'issuer_witness':601,'issuer_basis':82,'six_API_groups':1625}
small_fields={'state_name_extra':45,'five_diagnostic_DWORD_extra':45,'four_boolean_extra':4,
              'readback_owner_extra':3,'failed_path_state_extra':12,'static_byte_number_extra':19}
assert sum(small_fields.values())==128
current=prior-(old_slots-reachable_slots)*per_slot+sum(added_fields.values())+sum(small_fields.values())
cap=131072
assert current==128513 and cap-current==2559
late={'ACK_notice_optional_max':422,'prior_API_aggregation_ACK_delta':357,
      'captured_phase_surplus_failed_object':5331,'captured_phase_surplus_image_path':2868}
assert late['ACK_notice_optional_max']+late['prior_API_aggregation_ACK_delta']==779
assert late['captured_phase_surplus_failed_object']+late['captured_phase_surplus_image_path']==8199
assert 8199>=779+(3068-200)*2
result={'schema':'g2-v578-current-root-receipt-serializer-bound/1',
    'state':'PASS_STATIC_SELECTED_ROOT_BODY_CAPACITY','evidence_kind':'SOURCE_DERIVATION_NOT_RUNTIME',
    'source_root':root,'source_core':core,'old_synthetic_samples':ref(samples_path),
    'Root_immutable_image':{'bytes':300032,'sha256':'3567e8938eac312b79057484723e5b0b623bc4a49e8a3e7f5ced4bd07a360669',
                            'binding':'V572 compiler result and V575 actual protected publication/cold readback'},
    'preconfiguration_and_failure_slot_cap':64,'pre_snapshot_trace_cap':704,'backing_trace_cap':18,
    'old_sample_bound':prior,'removed_unreachable_slot_bytes':(old_slots-reachable_slots)*per_slot,
    'added_current_fields':added_fields,'small_field_envelope':small_fields,
    'current_body_upper':current,'body_cap':cap,'body_margin':cap-current,
    'selected_raw_path_JSON_widths':dict(zip(paths,path_widths)),
    'late_phase_dominance':late,
    'historical_160_slot_conditional_upper':142113,'historical_gap':11041,'historical_actual_overrun':'UNKNOWN',
    'limits':['current root_report entry only; component modes and S separate',
              'snapshot-after publish/deferred-sidecar failure and tail resources OPEN',
              'actual child/handle terminal and unknown-custody lifetime OPEN',
              'complete all-owner R1-R8 and formal resource approvals OPEN'],
    'formal_native_starts':0,'formal_native_remaining':1,'source_or_cap_changes':0,
    'review_assurance':'same-family/provisional'}
with (HERE/'bound.actual.json').open('x',encoding='utf-8',newline='\n') as out:json.dump(result,out,ensure_ascii=True,indent=2);out.write('\n')
print(json.dumps({'state':result['state'],'body_upper':current,'cap':cap,'margin':cap-current,
                  'source_or_cap_changes':0,'formal_native_starts':0}))
