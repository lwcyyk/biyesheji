from pathlib import Path
from hashlib import sha256
import json
import math

HERE=Path(__file__).resolve().parent;BASE=HERE.parent
root=BASE/'G2_V572_ROOT_S_ISSUER_BINDING_V1/ROOT/root_candidate.c'
core=root.with_name('core_trace_guard_diagnostic.c')
deferred=Path(r'D:\毕业设计\auth-lifecycle\native\g2_deferred_receipt_publication_v1.h')
def ref(path):
    raw=path.read_bytes();return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}
assert ref(root)['sha256']=='110643f0d911ce63c45d64cf7e92c31ccc7a3d1f33635cf93b04d428ddd46508'
assert ref(core)['sha256']=='d1e593207dc5e4390a70663d23737c57675ec9093eab8f60bd1558a81d191b2d'
root_text=root.read_text(encoding='utf-8')
assert '(deferred_root_receipt?27u:16u)' in root_text
assert '(predicted+8191)/8192' in root_text
assert '(deferred_root_receipt?0u:(predicted+HASH_CHUNK-1)/HASH_CHUNK)' in root_text
bound=json.loads((BASE/'G2_V578_ROOT_RECEIPT_SERIALIZER_PROOF_V1/bound.actual.json').read_text(encoding='utf-8'))
n=bound['current_body_upper'];W=(n+8191)//8192;R=(n+131071)//131072
claim={'schema':'g2-deferred-receipt-readback/1','manifest_sha256':'0'*64,'file_id':'0'*48,
       'bytes':n,'body_sha256':'0'*64}
claim_bytes=len((json.dumps(claim,separators=(',',':'))+'\n').encode('ascii'))
assert claim_bytes<384
rows=[]
for live in range(65):
    for descriptor in (0,1):
        ordinary=16+W+R+live+descriptor
        delayed=27+W+live+descriptor
        rows.append({'live':live,'descriptor':descriptor,'ordinary_success_calls':ordinary,'deferred_success_calls':delayed})
ordinary_max=max(row['ordinary_success_calls'] for row in rows)
deferred_max=max(row['deferred_success_calls'] for row in rows)
assert ordinary_max==98 and deferred_max==108
result={'schema':'g2-v579-source-post-snapshot-tariff/1','state':'SOURCE_DERIVATION_AWAIT_INDEPENDENT_REVIEW',
    'root':ref(root),'core':ref(core),'deferred':ref(deferred),'body_upper':n,'write_chunks':W,'ordinary_hash_chunks':R,
    'claim_upper_at_body_bound':claim_bytes,'live_slot_upper':64,'ordinary_call_upper':ordinary_max,'deferred_call_upper':deferred_max,
    'ordinary_source_read_requests_upper':n+1,'ordinary_metadata_requests':2224,'ordinary_write_requests_upper':n,
    'deferred_producer_source_read_requests_upper':claim_bytes+1,'deferred_metadata_requests':3360,
    'deferred_write_requests_upper':n+claim_bytes,'deferred_keeper_body_read_requests_additional':n+1,
    'R7_producer_receipt_files':{'ordinary':1,'deferred':2},
    'capacity_model_cases':len(rows),'model_scope':'arithmetical slot/descriptor combinations; not OS runs',
    'limits':['first-failure prefix reasoning needs independent source audit','complete pre-snapshot tail/clock allocation not known',
              'independent keeper authority/readback plus all raw/failure retention costs OPEN','UNKNOWN lifetime not bounded by call count'],
    'formal_resource_approved':False,'formal_native_starts':0,'formal_native_remaining':1,'source_or_cap_changes':0}
with (HERE/'tariff.source.actual.json').open('x',encoding='utf-8',newline='\n') as out:json.dump(result,out,ensure_ascii=True,indent=2);out.write('\n')
print(json.dumps({'state':result['state'],'ordinary_calls':ordinary_max,'deferred_calls':deferred_max,
                  'claim_bytes':claim_bytes,'formal_native_starts':0}))
