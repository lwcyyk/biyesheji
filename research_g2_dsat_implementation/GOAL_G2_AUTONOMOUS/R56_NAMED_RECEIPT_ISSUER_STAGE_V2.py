"""Preserve V1; fix strict C warnings and adopt native handles before frame ACK."""
import ast,difflib,hashlib,json,re,subprocess
from pathlib import Path
R=Path(__file__).resolve().parent
OLD=R/'R56_NAMED_RECEIPT_ISSUER_CANDIDATE_V1'
D=R/'R56_NAMED_RECEIPT_ISSUER_CANDIDATE_V2'
assert not D.exists()
old_stage=json.loads((OLD/'stage_actual.json').read_bytes())
build=json.loads((OLD/'build_actual.json').read_bytes());assert build['state']=='COMPILE_FAILED_NOT_EXECUTED'
for item in old_stage['items']:
    raw=Path(item['path']).read_bytes();assert len(raw)==item['bytes'] and hashlib.sha256(raw).hexdigest()==item['sha256']
role=(OLD/'role_spawn.h').read_text()
pattern=r'if \(!problem\) (problem = [^;]+); return 0;'
first=role.index('static ULONGLONG receipt_issuer_created')
last=role.index('static int run_role(unsigned index)')
helper,count=re.subn(pattern,r'if (!problem) { \1; } return 0;',role[first:last])
assert count==6
role=role[:first]+helper+role[last:]
payload=(OLD/'receiver_payload.py.txt').read_text()
old_call=ast.get_source_segment(payload,next(n for n in ast.parse(payload).body if isinstance(n,ast.FunctionDef) and n.name=='call'))
new_call='''def call(op,*args,read=0):
    global calls,requested
    if calls>=200 or requested+read>32768:raise RuntimeError('RECEIVER_BUDGET')
    calls+=1;requested+=read
    frame=abi.Frame();pending.append(frame)
    abi.invoke(frame,op,args);saved=frame.snapshot()
    if saved['stage']!=2:raise RuntimeError('RECEIVER_CALL_UNKNOWN')
    if op in (20,28):
        if (not saved['raw_return'] or saved['effect']!=2 or saved['handle_count']!=1
                or not saved['handle0'] or saved['handle0'] in owned):
            raise RuntimeError('RECEIVER_HANDLE_UNKNOWN')
        # An adoption allocation failure leaves the native output in pending Frame.
        owned.append(saved['handle0'])
    frame.ack();pending.remove(frame)
    return saved'''
assert payload.count(old_call)==1;payload=payload.replace(old_call,new_call,1)
before=ast.get_source_segment(payload,next(n for n in ast.parse(payload).body if isinstance(n,ast.FunctionDef) and n.name=='owned_result'))
after='''def owned_result(op,*args):
    saved=call(op,*args)
    if saved['handle0'] not in owned:raise RuntimeError('RECEIVER_ADOPTION_UNCONFIRMED')
    return saved['handle0']'''
payload=payload.replace(before,after,1)
needle='''assert len(section_values)==(20 if role=='W' else 18) and len(set(section_values))==len(section_values)'''
assert payload.count(needle)==1
payload=payload.replace(needle,needle+'\nassert all(0<value<(1<<64)-1 for value in section_values)',1)
needle="try:\n    stdin=msvcrt.get_osfhandle(sys.stdin.fileno())"
replacement='''try:
    for section in section_values:
        flags,basic=bytearray(4),bytearray(56)
        assert call(38,section,flags,read=4)['raw_return']==1 and int.from_bytes(flags,'little')==1
        assert call(45,section,basic,read=56)['raw_return']==0 and int.from_bytes(basic[4:8],'little')==4
        assert call(4,section,1,0)['raw_return']==1
    stdin=msvcrt.get_osfhandle(sys.stdin.fileno())'''
assert payload.count(needle)==1;payload=payload.replace(needle,replacement,1)
payload=payload.replace('G2_R56_NAMED_RECEIPT_ISSUER_V1','G2_R56_NAMED_RECEIPT_ISSUER_V2')
ast.parse(payload)
commands=[]
for name in ('ROOT','H','L','W'):
    cmd=subprocess.list2cmdline([r'D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe','-I','-S','-B','-u','-X','utf8','-c',payload,name])
    assert len(cmd)+20*21<32000;commands.append(cmd)
header='static const WCHAR *ROLE_NAMES[4] = {L"ROOT",L"H",L"L",L"W"};\nstatic const WCHAR *ROLE_COMMANDS[4] = {\n'
header+=',\n'.join('L'+json.dumps(c,ensure_ascii=True).replace('?',r'\077') for c in commands)+'\n};\n'
parser=(OLD/'receipt_parser.py.txt').read_text().replace('G2_R56_NAMED_RECEIPT_ISSUER_V1','G2_R56_NAMED_RECEIPT_ISSUER_V2')
D.mkdir()
files={name:(OLD/name).read_bytes() for name in ('guard_fixture.c','source_plan.h','receipt_plan.h','held_rows.json')}
files.update({'role_spawn.h':role.encode(),'commands.h':header.encode(),'receiver_payload.py.txt':payload.encode(),'receipt_parser.py.txt':parser.encode()})
items=[]
for name,data in files.items():
    with (D/name).open('xb') as f:f.write(data)
    items.append({'name':name,'path':str(D/name),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
for name,old,new in [('receiver_payload.py.txt',(OLD/'receiver_payload.py.txt').read_text(),payload),('role_spawn.h',(OLD/'role_spawn.h').read_text(),role)]:
    with (D/(name+'.patch')).open('x') as f:f.write(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='V1/'+name,tofile='V2/'+name)))
record={**{k:v for k,v in old_stage.items() if k!='items'},'schema':'r56-named-receipt-issuer-stage/2','items':items,
 'state':'STAGED_NOT_BUILT','V1':'COMPILE_FAILED_PRESERVED_UNEXECUTED','native_handle_adopted_before_ACK':True,
 'inherited_section_access_checks':True,'receiver_bound_native_calls':105,'receiver_requested_bound':7014,
 'new_handle_unknown':'pending ABI Frame retained; no automatic ACK or retry','C_warning_fixes':6,
 'protected_publications':0,'binary_runs':0}
with (D/'stage_actual.json').open('x') as f:json.dump(record,f,indent=2);f.write('\n')
print(json.dumps({'state':record['state'],'warning_fixes':count,'receiver_bytes':len(payload.encode()),'native_handle_adopted_before_ACK':True}))
