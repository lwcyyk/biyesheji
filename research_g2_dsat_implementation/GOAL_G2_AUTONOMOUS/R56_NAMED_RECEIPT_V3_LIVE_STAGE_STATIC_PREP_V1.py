"""Prepare, without launching, a source-bound V3 control and known-terminal cleanup."""
import ast,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
ledger=json.loads((R/'R56_NAMED_RECEIPT_ISSUER_LEDGER_V1.json').read_bytes())
p=R/'R56_NAMED_RECEIPT_ISSUER_LIVE_STAGE_V1.py';pin=next(x for x in ledger['items'] if x['path']==str(p))
raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==pin['sha256']
text=raw.decode()
text=text.replace('R56_NAMED_RECEIPT_ISSUER_CANDIDATE_V2','R56_NAMED_RECEIPT_ISSUER_CANDIDATE_V3')
text=text.replace('R56_NAMED_RECEIPT_ISSUER_PUBLICATION_V1','R56_NAMED_RECEIPT_ISSUER_PUBLICATION_V2')
text=text.replace('R56_NAMED_RECEIPT_ISSUER_INDEPENDENT_READBACK_V1','R56_NAMED_RECEIPT_V3_ORDINARY_READBACK_V1')
text=text.replace('R56_NAMED_RECEIPT_ISSUER_LIVE_CONTROL_V1','R56_NAMED_RECEIPT_ISSUER_LIVE_CONTROL_V2')
before='''read_launch=json.loads((READBACK/'launch.actual.json').read_bytes())
assert published['state']=='PREPARED_READONLY_RUNTIME_TREE' and readback['state']=='PASS'
assert read_launch['state']=='PASS_SCOPED_READBACK' and read_launch['exit']==0
file=published['files'][0];seen=next(row for row in readback['objects'] if row['path']==file['path'])
assert seen['facts']['identity']==file['identity'] and seen['facts']['bytes']==file['bytes']
assert seen['sha256']==file['sha256']'''
after='''assert published['state']=='PREPARED_READONLY_RUNTIME_TREE'
assert readback['state']=='PASS_ORDINARY_READONLY_PUBLISHED_V3_OBJECTS'
assert readback['candidate_binary_runs']==readback['receiver_starts']==readback['protected_writes']==0
assert readback['remaining_known_handles']==0 and all(readback['closes'])
file=published['files'][0];seen=next(row for row in readback['objects'] if row['path']==file['path'])
assert seen['first']['identity']==file['identity'] and seen['first']['bytes']==file['bytes']
assert seen['first']==seen['final'] and seen['sha256']==file['sha256'] and seen['eof']
assert seen['descriptor']['sha256']==file['descriptor_sha256']
assert published['preparer']['process']['in_job'] is True
'''
assert text.count(before)==1;text=text.replace(before,after,1)
text=text.replace('== 58','== 66').replace('"expected_named_setup_calls":58','"expected_named_setup_calls":66')
text=text.replace("'custody_acquire','custody_metadata','custody_finish','pinned_digest','pinned_metadata'",
                  "'custody_acquire','custody_metadata','pinned_digest','pinned_metadata'")
coordinator=(R/'R56_NAMED_RECEIPT_ISSUER_V3_ADVANCE_STAGE_V1.py').read_text()
node=next(n for n in ast.walk(ast.parse(coordinator)) if isinstance(n,ast.Assign)
          and any(isinstance(x,ast.Name) and x.id=='insertion' for x in n.targets))
insertion=eval(compile(ast.Expression(node.value),'<literal cleanup-source generation>','eval'),{'repr':repr})
assert type(insertion) is str and 'source_copy_release_basis' in insertion
point='ast.parse(source);ast.parse(launcher)';assert text.count(point)==1
text=text.replace(point,insertion+'\n'+point,1)
text=text.replace('"expected_receiver_native_calls":396,',
                  '"runtime_boundary_status":"PENDING_CLARIFICATION_NO_LAUNCH", "readback_scope":"own ordinary tool token and immutable published source", "expected_receiver_native_calls":396,')
ast.parse(text)
out=R/'R56_NAMED_RECEIPT_ISSUER_LIVE_STAGE_V2.py';assert not out.exists()
with out.open('xb') as f:f.write(text.encode())
print(json.dumps({'state':'STATIC_STAGE_SOURCE_READY_NO_LAUNCH','path':str(out),'bytes':len(text.encode()),
 'sha256':hashlib.sha256(text.encode()).hexdigest(),'candidate_starts':0,'runtime_boundary':'PENDING_CLARIFICATION'}))
