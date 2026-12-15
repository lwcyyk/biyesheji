"""Stage the complete default-closed source package with the exact-image adapter."""
import ast,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
D=R/'R56_DIRECT_SOURCE_V21_EXACT_IMAGE_STAGING_V1'
OLD=Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V20')
TARGET=Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V21')
C=R/'R56_ROOT_EXACT_TWO_LINK_IMAGE_CANDIDATE_V1'
assert not D.exists() and not TARGET.exists()
v20=json.loads((R/'R56_DIRECT_SOURCE_V20_STAGING_V1'/'stage_actual.json').read_bytes())
readonly=json.loads((R/'R56_ROOT_EXACT_TWO_LINK_IMAGE_READONLY_CONTROL_V1'/'actual.json').read_bytes())
assert readonly['state']=='PASS_SCOPED_READONLY_TWO_METHOD_SDK' and readonly['live_handles']==0
assert readonly['pin_source_calls']==34 and readonly['pin_source_read_requests']==688137
assert readonly['self_process']['in_job'] is True and readonly['self_token']['elevated']==0
raws={};baselines=[]
for item in v20['files']:
    p=OLD/item['name'];raw=p.read_bytes()
    assert len(raw)==item['bytes'] and hashlib.sha256(raw).hexdigest()==item['sha256']
    raws[item['name']]=raw;baselines.append({'path':str(p),'bytes':len(raw),'sha256':item['sha256']})
assert len(raws)==16 and sum(map(len,raws.values()))==309355
root=(C/'root_provider.py').read_bytes()
assert hashlib.sha256(root).hexdigest()==readonly['candidate_sha256']
next_raw={name:(data.decode().replace('G2_R56_DIRECT_SOURCE_V20','G2_R56_DIRECT_SOURCE_V21').encode()
               if name.endswith('.py') else data) for name,data in raws.items()}
next_raw['root_provider.py']=root.decode().replace('G2_R56_DIRECT_SOURCE_V20','G2_R56_DIRECT_SOURCE_V21').encode()
def replace_assignment(text,name,value):
    node=next(n for n in ast.parse(text).body if isinstance(n,ast.Assign)
              and len(n.targets)==1 and isinstance(n.targets[0],ast.Name) and n.targets[0].id==name)
    assert node.lineno==node.end_lineno
    lines=text.splitlines(keepends=True);lines[node.lineno-1]=name+' = '+repr(value)+'\n'
    return ''.join(lines)
def sha(raw):return hashlib.sha256(raw).hexdigest()
# H's validator binding precedes the loader's package-wide source table.
h=next_raw['trusted_h.py'].decode()
h=replace_assignment(h,'VALIDATOR_SHA',sha(next_raw['targeted_validator.py']))
next_raw['trusted_h.py']=h.encode()
loader=next_raw['direct_loader.py'].decode()
spec_node=next(n for n in ast.parse(loader).body if isinstance(n,ast.Assign)
              and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='_SPECS')
old_specs=ast.literal_eval(spec_node.value)
specs={key:(leaf,len(next_raw[leaf]),sha(next_raw[leaf])) for key,(leaf,_size,_hash) in old_specs.items()}
loader=replace_assignment(loader,'_SPECS',specs)
next_raw['direct_loader.py']=loader.encode()
assert sum(map(len,next_raw.values()))==311191
assert next_raw['g2_platform_abi.cp312-win_amd64.pyd']==raws['g2_platform_abi.cp312-win_amd64.pyd']
checks=[]
for name,raw in next_raw.items():
    if not name.endswith('.py'):continue
    text=raw.decode();tree=ast.parse(text)
    assert 'G2_R56_DIRECT_SOURCE_V20' not in text
    normal=text.replace('G2_R56_DIRECT_SOURCE_V21','G2_R56_DIRECT_SOURCE_V20')
    if name=='trusted_h.py':
        original_tree=ast.parse(raws[name]);old_sha=ast.literal_eval(next(n.value for n in original_tree.body if isinstance(n,ast.Assign)
            and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='VALIDATOR_SHA'))
        normal=replace_assignment(normal,'VALIDATOR_SHA',old_sha)
    if name=='direct_loader.py':normal=replace_assignment(normal,'_SPECS',old_specs)
    expected=root if name=='root_provider.py' else raws[name]
    assert ast.dump(ast.parse(normal))==ast.dump(ast.parse(expected)),name
    checks.append({'name':name,'syntax':'PASS','normalized_AST':'IDENTICAL_TO_TWO_METHOD_CANDIDATE' if name=='root_provider.py' else 'IDENTICAL_TO_V20'})
parsed=ast.parse(loader)
closed=ast.literal_eval(next(n.value for n in parsed.body if isinstance(n,ast.Assign)
       and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='_QUALIFIED_LOADER_READY'))
assert closed is False
assert ast.literal_eval(next(n.value for n in parsed.body if isinstance(n,ast.Assign)
       and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='_ROOT'))==str(TARGET)
assert len(specs)==15 and all(size==len(next_raw[leaf]) and checksum==sha(next_raw[leaf]) for leaf,size,checksum in specs.values())
D.mkdir();fixture=D/'fixture';fixture.mkdir()
files=[]
for name,raw in next_raw.items():
    p=fixture/name
    with p.open('xb') as f:f.write(raw)
    files.append({'name':name,'path':str(p),'bytes':len(raw),'sha256':sha(raw),
                  'proposed_protected_path':str(TARGET/name),'proposed_protected_identity':None})
record={'schema':'r56-direct-v21-exact-image-staging/1','state':'PASS_STATIC_DEFAULT_CLOSED',
 'files':files,'total_bytes':sum(i['bytes'] for i in files),'delta_payload_bytes_vs_V20':1836,
 'baseline_files':baselines,'checks':checks,'loader_specs_checked':15,'validator_binding_checked':True,
 'ABI_byte_identical':True,'qualified_loader_ready':False,'protected_target_exists':False,
 'target_source_physical_identities':'PENDING_NO_PUBLICATION','new_protected_copies':0,'candidate_imports':0,
 'formal_admission_calls':0,'formal_native_starts':0,'formal_quota_remaining':1,
 'H_L_W_full_source_loops_replaced':False,'production_ROOT_gate_changed':False,
 'new_exact_source_success_metadata_calls':4,'new_exact_source_metadata_bytes':96,
 'new_exact_source_record_bytes':251,'source_body_read_savings':0,'whole_R1_R8':'UNKNOWN'}
with (D/'stage_actual.json').open('x') as f:json.dump(record,f,indent=2);f.write('\n')
print(json.dumps({'state':record['state'],'files':len(files),'bytes':record['total_bytes'],
 'delta':1836,'loader_closed':not closed,'protected_publications':0,'formal_starts':0}))
