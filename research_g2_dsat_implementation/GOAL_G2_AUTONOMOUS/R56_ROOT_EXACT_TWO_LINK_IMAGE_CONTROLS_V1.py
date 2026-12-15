"""Pure in-memory controls for the candidate's narrow binding and fail-closed branches."""
import ast,hashlib,json
from pathlib import Path
from types import SimpleNamespace

R=Path(__file__).resolve().parent
D=R/'R56_ROOT_EXACT_TWO_LINK_IMAGE_CANDIDATE_V1'
stage=json.loads((D/'stage_actual.json').read_bytes())
raw=(D/'root_provider.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()==stage['items'][0]['sha256']
tree=ast.parse(raw)
cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='Protection')
selected=[n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name in ('protected','pin_source')]
need=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='need')
scope=stage['exact_scope']
env={'Path':Path,'hashlib':hashlib,'MUTATION':0x000D0156,'_EXACT_TWO_LINK_IMAGE':scope}
subset=ast.Module(body=[need,ast.ClassDef(name='Protection',bases=[],keywords=[],body=selected,decorator_list=[])],type_ignores=[])
exec(compile(ast.fix_missing_locations(subset),'<two candidate methods; mocks only>','exec'),env)
Protection=env['Protection']
class MockFiles:
    def __init__(self,state):self.state=state;self.queries=0
    def _id_and_standard(self,handle):
        assert handle==701
        self.queries+=1
        if self.state.get('metadata_error'):raise RuntimeError('MOCK_METADATA_FAILURE')
        base=(self.state['identity'],self.state['bytes'],self.state['links'],False,False)
        return self.state.get('final_tuple',base) if self.queries==2 else base
class MockAPI:
    def __init__(self,state):self.state=state;self.files=MockFiles(state);self.identity_flags=[]
    def identity(self,handle,path,*,directory=False,require_unique_link=True):
        self.identity_flags.append(require_unique_link)
        if require_unique_link and self.state['links']!=1:raise RuntimeError('MOCK_FILE_OBJECT_SHAPE')
        assert not directory
        return {'identity':self.state['identity'],'bytes':self.state['bytes'],'directory':False}
    def descriptor(self,handle):
        return {'owner':self.state.get('owner','S-1-5-32-544'),'protected':self.state.get('protected',True),'raw':b'MOCK_DACL'}
    def allowed_mask(self,handle,raw,ordinary):return self.state.get('granted',0)
class MockSDK:
    TRUSTED_INSTALLER_SID='MOCK_TRUSTED_INSTALLER'
    def __init__(self,state):self.state=state;self.unique_flags=[]
    def hash_and_pin(self,api,path,expected,*,require_unique_link=True):
        self.unique_flags.append(require_unique_link)
        if require_unique_link and self.state['links']!=1:raise RuntimeError('MOCK_FILE_OBJECT_SHAPE')
        if expected!=self.state['sha256']:raise RuntimeError('MOCK_SOURCE_PIN_DIGEST')
        return SimpleNamespace(value=701),{'path':str(path),'identity':self.state['identity'],
            'bytes':self.state['bytes'],'sha256':self.state['sha256']}
def control(name,changes=None,ref_changes=None,error=None,selected=False):
    state={**scope,**(changes or {})};reference={k:scope[k] for k in ('path','bytes','sha256')}
    reference.update(ref_changes or {})
    obj=Protection.__new__(Protection);obj.api=MockAPI(state);obj.sdk=MockSDK(state)
    obj.pins=[];obj.records=[];obj.ordinary=object()
    caught=None;value=None
    try:value=obj.pin_source(reference)
    except RuntimeError as failure:caught=str(failure)
    assert caught==error,(name,caught,error)
    assert obj.sdk.unique_flags==([False] if selected else [True]),(name,obj.sdk.unique_flags)
    if error is None:
        assert value['identity']==state['identity'] and len(obj.pins)==1
        if selected:
            assert obj.api.files.queries==2 and obj.api.identity_flags==[False]
            assert obj.records[-1]['links']==2 and obj.records[-1]['sha256']==scope['sha256']
        else:assert obj.api.files.queries==0 and obj.api.identity_flags==[True]
    if selected and caught not in ('MOCK_SOURCE_PIN_DIGEST',):assert len(obj.pins)==1
    return {'name':name,'expected':error or 'ACCEPT','observed':caught or 'ACCEPT',
       'selected':selected,'source_unique_flags':obj.sdk.unique_flags,'identity_unique_flags':obj.api.identity_flags,
       'tracked_pins':len(obj.pins),'extra_metadata_calls':2*obj.api.files.queries,
       'extra_metadata_bytes':48*obj.api.files.queries,'Windows_calls':0}
rows=[]
rows.append(control('exact_known_two_link_image',selected=True))
rows.append(control('case_only_path',ref_changes={'path':scope['path'].lower()},selected=True))
rows.append(control('other_two_link_path',ref_changes={'path':r'C:\Windows\SYSTEM32\other.dll'},error='MOCK_FILE_OBJECT_SHAPE'))
rows.append(control('wrong_reference_sha',ref_changes={'sha256':'0'*64},error='MOCK_FILE_OBJECT_SHAPE'))
rows.append(control('wrong_reference_length',ref_changes={'bytes':scope['bytes']+1},error='MOCK_FILE_OBJECT_SHAPE'))
rows.append(control('different_physical_object',changes={'identity':'1'*48},error='EXACT_IMAGE_SOURCE_BINDING',selected=True))
rows.append(control('different_observed_length',changes={'bytes':scope['bytes']+1},error='EXACT_IMAGE_SOURCE_BINDING',selected=True))
rows.append(control('different_observed_digest',changes={'sha256':'1'*64},error='MOCK_SOURCE_PIN_DIGEST',selected=True))
for links in (0,1,3):rows.append(control('exact_object_links_'+str(links),changes={'links':links},error='EXACT_IMAGE_LINK_SHAPE',selected=True))
rows.append(control('untrusted_owner',changes={'owner':'S-1-5-21-untrusted'},error='R56_OBJECT_AUTHORITY',selected=True))
rows.append(control('unprotected_dacl',changes={'protected':False},error='R56_OBJECT_AUTHORITY',selected=True))
rows.append(control('ordinary_mutation_granted',changes={'granted':2},error='R56_OBJECT_AUTHORITY',selected=True))
for suffix,final in [('identity',('1'*48,scope['bytes'],2,False,False)),
 ('length',(scope['identity'],scope['bytes']+1,2,False,False)),
 ('links',(scope['identity'],scope['bytes'],3,False,False)),
 ('delete',(scope['identity'],scope['bytes'],2,True,False)),
 ('directory',(scope['identity'],scope['bytes'],2,False,True))]:
    rows.append(control('final_changed_'+suffix,changes={'final_tuple':final},error='EXACT_IMAGE_LINK_CHANGED',selected=True))
rows.append(control('metadata_exception_keeps_pin',changes={'metadata_error':True},error='MOCK_METADATA_FAILURE',selected=True))
rows.append(control('other_single_link_source',changes={'links':1},ref_changes={'path':r'D:\fixed\one.py'}))
rows.append(control('single_link_wrong_source_hash',changes={'links':1},ref_changes={'path':r'D:\fixed\one.py','sha256':'0'*64},error='MOCK_SOURCE_PIN_DIGEST'))
proof_record={'path':scope['path'],'identity':scope['identity'],'bytes':scope['bytes'],'sha256':scope['sha256'],
              'links':2,'scope':'R56_EXACT_SYSTEM_IMAGE_LINKS_V1'}
canonical=(json.dumps(proof_record,sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n').encode()
result={'schema':'r56-exact-two-link-image-mock-controls/1','state':'PASS_MOCK_BOUNDARY_CONTROLS',
        'candidate_sha256':hashlib.sha256(raw).hexdigest(),'controls':rows,'control_count':len(rows),
        'Windows_calls':0,'production_candidate_imports':0,'executed_AST':'need + two methods with fake SDK',
        'new_proof_record_canonical_bytes':len(canonical),'new_proof_record_sha256':hashlib.sha256(canonical).hexdigest(),
        'maximum_added_success_calls':4,'maximum_added_success_request_bytes':96,
        'original_full_source_hash_eof':'AST_PRESERVED; NOT_OS_REEXECUTED',
        'formal_joint_R1_R8':'UNKNOWN','formal_native_starts':0,'remaining_formal_quota':1}
with (D/'controls_actual.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.write('\n')
with (D/'new_proof_record.raw').open('xb') as f:f.write(canonical)
print(json.dumps({'state':result['state'],'controls':len(rows),'added_calls':4,'added_metadata_bytes':96,
 'new_record_bytes':len(canonical),'Windows_calls':0}))
