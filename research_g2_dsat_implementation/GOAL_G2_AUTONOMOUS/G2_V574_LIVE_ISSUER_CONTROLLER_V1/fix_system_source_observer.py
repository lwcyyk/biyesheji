"""Use existing inherited-system-source qualification for Python314 only."""
from pathlib import Path
from hashlib import sha256
import ast
import json
import shutil

HERE=Path(__file__).resolve().parent
old=HERE/'FROZEN_V2'
body=(old/'independent_observer.py').read_text(encoding='utf-8')
body=body.replace('self.pins=[];self.pipes=[];self.captures=[]',
                  'self.pins=[];self.namespace_pins=[];self.pipes=[];self.captures=[]')
body=body.replace("ordinary=self.held.enter_context(self.api.linked_ordinary_token())", """ordinary=self.held.enter_context(self.api.linked_ordinary_token())
        self.ordinary=ordinary
        self.guard_python_namespace(ordinary)""")
body=body.replace("descriptor['protected'] and not rights&0xD0156,'OBSERVER_SOURCE_OBJECT_PROTECTION')", """(descriptor['protected'] or
                     (row['role']=='Python' and row['namespace_readback_state']=='PASS' and
                      descriptor['owner']==row['owner'] and descriptor['protected']==row['descriptor_protected'] and
                      descriptor['sha256']==row['descriptor_sha256'])) and
                    not rights&0xD0156,'OBSERVER_SOURCE_OBJECT_PROTECTION')""")
point=body.index('    def checkpoint(')
methods='''    def guard_python_namespace(self,ordinary):
        row=self.sources['Python']
        expected_paths=[Path('C:/'),Path('C:/Program Files'),Path('C:/Program Files/Python314')]
        refs=row.get('namespace_readback',[])
        require(row.get('namespace_readback_state')=='PASS' and len(refs)==3,'PYTHON_NAMESPACE_ACTUAL_REQUIRED')
        for index,(path,ref) in enumerate(zip(expected_paths,refs,strict=True)):
            require(Path(ref['path'])==path and ref.get('readback_state')=='PASS','PYTHON_NAMESPACE_PATH_BINDING')
            handle=self.held.enter_context(self.api.open(path,0x120081,directory=True,share=3))
            actual=self.api.identity(handle,path,directory=True)
            descriptor=self.api.descriptor(handle)
            rights=self.api.allowed_mask(descriptor['raw'],ordinary)
            denied=0xC0040 if index==0 else 0xD0156
            require(actual['identity']==ref['identity'] and descriptor['sha256']==ref['descriptor_sha256'] and
                    descriptor['owner']==ref['owner'] and descriptor['owner'] in ('S-1-5-18','S-1-5-32-544') and
                    descriptor['protected']==ref['descriptor_protected'] and
                    rights==ref['ordinary_maximum'] and not rights&denied,'PYTHON_NAMESPACE_EFFECTIVE_PROTECTION')
            self.namespace_pins.append((handle,ref))
    def recheck_sources(self):
        for handle,row in self.pins:self.api.source_end_identity(handle,row)
        for handle,ref in self.namespace_pins:
            actual=self.api.identity(handle,Path(ref['path']),directory=True)
            descriptor=self.api.descriptor(handle)
            rights=self.api.allowed_mask(descriptor['raw'],self.ordinary)
            require(actual['identity']==ref['identity'] and descriptor['sha256']==ref['descriptor_sha256'] and
                    rights==ref['ordinary_maximum'],'PYTHON_NAMESPACE_CONTINUOUS_GUARD')
'''
body=body[:point]+methods+body[point:]
body=body.replace('for handle,row in self.pins:self.api.source_end_identity(handle,row)\n        require(not self.api.wait',
                  'self.recheck_sources()\n        require(not self.api.wait')
body=body.replace('for pin,row in self.pins:self.api.source_end_identity(pin,row)\n        require(not self.api.wait',
                  'self.recheck_sources()\n        require(not self.api.wait')
body=body.replace('for handle,row in self.pins:self.api.source_end_identity(handle,row)\n        result=',
                  'self.recheck_sources()\n        result=')
ast.parse(body)
path=HERE/'independent_observer_system_source_v2.py'
with path.open('x',encoding='utf-8',newline='\n') as out:out.write(body)
frozen=HERE/'FROZEN_V3'
shutil.copytree(old,frozen)
(frozen/'independent_observer.py').write_text(body,encoding='utf-8',newline='\n')
def ref(path):
    data=path.read_bytes();return {'path':str(path),'bytes':len(data),'sha256':sha256(data).hexdigest()}
manifest={'schema':'g2-v574-fixed-source-snapshot/3','previous_manifest':ref(HERE/'frozen.v2.manifest.json'),
          'scope':'Python314 inherited descriptor plus actually pinned parent namespace; control code leaves remain protected',
          'files':[ref(path) for path in sorted(frozen.rglob('*')) if path.is_file()],
          'new_privileged_role_runs':0,'new_protected_publications':0,
          'new_source_requirement':'Python314 ancestor File IDs, descriptor digests/owners, effective ordinary masks and continuous directory handles'}
with (HERE/'frozen.v3.manifest.json').open('x',encoding='utf-8',newline='\n') as out:
    json.dump(manifest,out,ensure_ascii=False,indent=2);out.write('\n')
print(json.dumps({'manifest':ref(HERE/'frozen.v3.manifest.json'),'observer':ref(frozen/'independent_observer.py')},ensure_ascii=True))
