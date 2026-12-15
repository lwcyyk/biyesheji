"""Minimal successor for successful named-pipe descriptor queries with LengthNeeded zero."""
import ast,difflib,hashlib,json,subprocess
from pathlib import Path
R=Path(__file__).resolve().parent
OLD=R/'R56_NAMED_RECEIPT_ISSUER_CANDIDATE_V2';D=R/'R56_NAMED_RECEIPT_ISSUER_CANDIDATE_V3'
assert not D.exists()
diagnostic=json.loads((R/'R56_NAMED_PIPE_DESCRIPTOR_LENGTH_CONTROL_V1'/'actual.json').read_bytes())
assert all(x['returned'] and x['descriptor_valid'] and x['length_needed']==0 and x['actual_descriptor_length']==204 for x in diagnostic['rows'])
assert all(diagnostic['closes'])
disposition=json.loads((R/'R56_NAMED_RECEIPT_FAILED_CONTROL_DISPOSITION_V1'/'actual.json').read_bytes())
assert disposition['state']=='PASS_SCOPED_DISPOSITION_HISTORICAL_CONTROL_UNKNOWN' and disposition['custody']['live_handles']==0
assert disposition['known_no_receiver_start'] and len(disposition['custody']['closes'])==109
oldstage=json.loads((OLD/'stage_actual.json').read_bytes())
role=(OLD/'role_spawn.h').read_text()
before='''    if (!named_receipt_charge(sizeof(observed_sd.bytes)) ||
        !GetKernelObjectSecurity(*reader, OWNER_SECURITY_INFORMATION | GROUP_SECURITY_INFORMATION | DACL_SECURITY_INFORMATION,
                                observed_sd.bytes, sizeof(observed_sd.bytes), &used) || used < 20 || used > sizeof(observed_sd.bytes)) {
        if (!problem) { problem = GetLastError(); } return 0;
    }'''
after='''    {
        BOOL got;
        DWORD query_error, actual_length;
        if (!named_receipt_charge(sizeof(observed_sd.bytes))) return 0;
        SetLastError(ERROR_SUCCESS);
        got = GetKernelObjectSecurity(*reader, OWNER_SECURITY_INFORMATION | GROUP_SECURITY_INFORMATION | DACL_SECURITY_INFORMATION,
                                      observed_sd.bytes, sizeof(observed_sd.bytes), &used);
        query_error = GetLastError();
        if (!got) { problem = query_error ? query_error : ERROR_INVALID_SECURITY_DESCR; return 0; }
        if (!named_receipt_charge(0) || !IsValidSecurityDescriptor(observed_sd.bytes)) {
            problem = ERROR_INVALID_SECURITY_DESCR; return 0;
        }
        if (!named_receipt_charge(0)) return 0;
        actual_length = GetSecurityDescriptorLength(observed_sd.bytes);
        if (actual_length < 20 || actual_length > sizeof(observed_sd.bytes) || (used && used != actual_length)) {
            problem = ERROR_INVALID_SECURITY_DESCR; return 0;
        }
    }'''
assert role.count(before)==1;role=role.replace(before,after,1)
payload=(OLD/'receiver_payload.py.txt').read_text().replace('G2_R56_NAMED_RECEIPT_ISSUER_V2','G2_R56_NAMED_RECEIPT_ISSUER_V3')
parser=(OLD/'receipt_parser.py.txt').read_text().replace('G2_R56_NAMED_RECEIPT_ISSUER_V2','G2_R56_NAMED_RECEIPT_ISSUER_V3')
for value in (payload,parser):ast.parse(value)
commands=[]
for name in ('ROOT','H','L','W'):
    cmd=subprocess.list2cmdline([r'D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe','-I','-S','-B','-u','-X','utf8','-c',payload,name])
    assert len(cmd)+20*21<32000;commands.append(cmd)
header='static const WCHAR *ROLE_NAMES[4] = {L"ROOT",L"H",L"L",L"W"};\nstatic const WCHAR *ROLE_COMMANDS[4] = {\n'
header+=',\n'.join('L'+json.dumps(c,ensure_ascii=True).replace('?',r'\077') for c in commands)+'\n};\n'
D.mkdir();items=[]
files={name:(OLD/name).read_bytes() for name in ('guard_fixture.c','source_plan.h','receipt_plan.h','held_rows.json')}
files.update({'role_spawn.h':role.encode(),'receiver_payload.py.txt':payload.encode(),'receipt_parser.py.txt':parser.encode(),'commands.h':header.encode()})
for name,raw in files.items():
    with (D/name).open('xb') as f:f.write(raw)
    items.append({'name':name,'path':str(D/name),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
with (D/'role_spawn.h.patch').open('x') as f:f.write(''.join(difflib.unified_diff((OLD/'role_spawn.h').read_text().splitlines(True),role.splitlines(True),fromfile='V2/role_spawn.h',tofile='V3/role_spawn.h')))
record={**{k:v for k,v in oldstage.items() if k!='items'},'schema':'r56-named-receipt-issuer-stage/3','items':items,
 'state':'STAGED_NOT_BUILT','historical_V2_runtime':'UNKNOWN_PRESERVED_ZERO_RECEIVERS_DISPOSED',
 'difference':'descriptor valid + actual length on successful query; retain owner/protected DACL/ordinary GR predicates',
 'added_guard_calls_per_role':2,'added_guard_requested_bytes':0,'expected_named_setup_calls':66,
 'expected_named_setup_read_requests':6208,'candidate_binary_runs':0,'protected_publications':0,'compiled_issuer_sha256':None,'protected_identity':None}
with (D/'stage_actual.json').open('x') as f:json.dump(record,f,indent=2);f.write('\n')
builder=(R/'R56_NAMED_RECEIPT_ISSUER_BUILD_V1.py').read_text().replace("sys.argv[1] in ('V1','V2')","sys.argv[1] in ('V3',)")
bp=R/'R56_NAMED_RECEIPT_ISSUER_BUILD_V2.py';assert not bp.exists()
with bp.open('xb') as f:f.write(builder.encode())
controls=(R/'R56_NAMED_RECEIPT_ISSUER_CONTROLS_V1.py').read_text().replace("D=R/'R56_NAMED_RECEIPT_ISSUER_CANDIDATE_V2'","D=R/'R56_NAMED_RECEIPT_ISSUER_CANDIDATE_V3'",1)
cp=R/'R56_NAMED_RECEIPT_ISSUER_CONTROLS_V2.py';assert not cp.exists()
with cp.open('xb') as f:f.write(controls.encode())
ast.parse(builder);ast.parse(controls)
print(json.dumps({'state':record['state'],'source_scope':'descriptor result validation only; permissions unchanged',
 'added_guard_calls':8,'added_requested_bytes':0,'old_unknown_preserved':True}))
