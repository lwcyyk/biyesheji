"""A new control version: terminal identity follows retained process handles."""
import ast,difflib,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OLD=ROOT/'R56_V20_CUSTODY109_KEEPER_TERMINATION_V1'
NEW=ROOT/'R56_V20_CUSTODY109_KEEPER_TERMINATION_V2'
assert not NEW.exists()
disposition=json.loads((ROOT/'R56_V20_CUSTODY109_KEEPER_V1_DISPOSITION_V1'/'actual.json').read_bytes())
assert disposition['state']=='PASS_SCOPED_DISPOSITION_HISTORICAL_CONTROL_UNKNOWN'
assert disposition['custody']['live_handles']==0 and len(disposition['custody']['closes'])==109
old=(OLD/'supervisor.py').read_text();source=old
node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=='stable_terminal')
before=ast.get_source_segment(source,node)
after='''def stable_terminal(process,initial):
    # Windows can return ERROR_GEN_FAILURE for terminal image queries.
    # The original process handle stays owned and open throughout this check.
    assert k.WaitForSingleObject(int(process._handle),0)==0
    assert k.GetProcessId(int(process._handle))==initial["pid"]
    end=snapshot(process)
    assert initial["image"] and initial["exited"]=="0"
    assert end["original_handle_value"]==initial["original_handle_value"]
    assert end["pid"]==initial["pid"] and end["created"]==initial["created"]
    assert int(end["exited"])>int(end["created"])>0
    if "image" in end:
        assert end["image"].casefold()==initial["image"].casefold()
    else:
        assert end.get("image_error")==31
    end["same_original_handle_terminal_confirmed"]=True
    return end'''
source=source.replace(before,after,1)
source=source.replace('CURRENT=k.GetCurrentProcess()',
    'k.GetProcessId.argtypes=[wintypes.HANDLE];k.GetProcessId.restype=wintypes.DWORD\nCURRENT=k.GetCurrentProcess()',1)
source=source.replace('0x40000000,7,None,3,0x00200000','0x40000080,7,None,3,0x00200000',1)
source=source.replace('"access":1073741824','"access":1073741952',1)
source=source.replace('r56-v20-custody109-keeper-termination/1','r56-v20-custody109-keeper-termination/2',1)
source=source.replace('"issues":[]}',
    '"historical_v1":"UNKNOWN_PRESERVED_AND_DISPOSED", "control_version":2,"issues":[]}',1)
ast.parse(source)
# AST delta is limited to terminal identity, its declaration, diagnostic access and version metadata.
def statements(text):return ast.parse(text).body
a,b=statements(old),statements(source)
new_decl=next(n for n in b if isinstance(n,ast.Assign) and ast.unparse(n.targets[0])=='k.GetProcessId.argtypes')
b.remove(new_decl)
new_restype=next(n for n in b if isinstance(n,ast.Assign) and ast.unparse(n.targets[0])=='k.GetProcessId.restype')
b.remove(new_restype)
assert len(a)==len(b)
changed=[(ast.unparse(x).splitlines()[0][:120],ast.unparse(y).splitlines()[0][:120])
         for x,y in zip(a,b) if ast.dump(x)!=ast.dump(y)]
assert len(changed)==3,changed
NEW.mkdir()
def save(name,data):
    with (NEW/name).open('xb') as f:f.write(data)
    return {'path':str(NEW/name),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
items=[save('supervisor.py',source.encode())]
for name in ('launch.py','build_actual.json','leaf.py.txt'):items.append(save(name,(OLD/name).read_bytes()))
save('change.patch',''.join(difflib.unified_diff(old.splitlines(True),source.splitlines(True),fromfile='V1/supervisor.py',tofile='V2/supervisor.py')).encode())
record={'state':'PASS_SCOPED_STATIC_CHECKS','supervisor_sha256':items[0]['sha256'],'items':items,
        'changed_AST_nodes':changed,'new_slot':True,'historical_v1':'UNKNOWN_PRESERVED',
        'terminal_checks':['retained original handle','signaled wait','native PID','same creation FILETIME','positive exit FILETIME'],
        'terminal_image_query':'record ERROR_GEN_FAILURE 31; pre-terminal image remains mandatory',
        'incremental_explicit_calls':4,'source_body_writes':0,'formal_native_starts':0}
save('stage_actual.json',(json.dumps(record,indent=2)+'\n').encode())
print(json.dumps({'state':record['state'],'changed_AST_nodes':changed,'items':items}))
