"""Read only the installed observer interpreter and its three ancestors."""
from contextlib import ExitStack
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import types

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
path=BASE/'G2_V542_NATIVE_FOUR_OBJECT_PUBLICATION_V1/prepare_protected.py'
body=path.read_bytes()
assert len(body)==15435 and sha256(body).hexdigest()=='bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df'
pub=types.ModuleType('_v574_source_pub');pub.__file__=str(path);sys.modules[pub.__name__]=pub
exec(compile(body,str(path),'exec'),pub.__dict__)
sdk,api=pub.sdk_api()
result={'schema':'g2-v574-system-observer-python-readback/1','state':'UNKNOWN',
        'scope':'file namespace/descriptor/effective ordinary rights/source body only; no live-role credit',
        'new_role_starts':0,'credential_reads':0,'ACL_changes':0}
try:
    with ExitStack() as held:
        actor,ordinary=held.enter_context(pub.ordinary_actor(sdk,api))
        result['ordinary_actor']=actor
        parents=[]
        for index,path in enumerate((Path('C:/'),Path('C:/Program Files'),Path('C:/Program Files/Python314'))):
            handle=held.enter_context(api.open(path,0x120081,directory=True,share=3))
            actual=api.identity(handle,path,directory=True);sd=api.descriptor(handle)
            access=api.allowed_mask(sd['raw'],ordinary)
            denied=0xC0040 if index==0 else 0xD0156
            result['last_observed_parent']={'path':str(path),'owner':sd['owner'],'protected':sd['protected'],'ordinary_maximum':access}
            pub.need(sd['owner'] in ('S-1-5-18','S-1-5-32-544','S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464') and not access&denied,'SYSTEM_PYTHON_PARENT_ACCESS')
            ref={'path':str(path),'identity':actual['identity'],'owner':sd['owner'],
                 'descriptor_protected':sd['protected'],'descriptor_sha256':sd['sha256'],
                 'ordinary_maximum':access,'readback_state':'PASS'}
            parents.append((handle,ref))
        path=pub.PYTHON
        handle=held.enter_context(api.open(path,0x80020080,share=1))
        actual=api.identity(handle,path,directory=False);sd=api.descriptor(handle)
        access=api.allowed_mask(sd['raw'],ordinary)
        pub.need(actual['bytes']==106328 and sd['owner'] in ('S-1-5-18','S-1-5-32-544','S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464') and
                 not access&0xD0156,'SYSTEM_PYTHON_LEAF_ACCESS')
        digest=pub.hash_exact(api,handle,actual['bytes'])
        pub.need(digest=='467014615a5255aca450ae88100dd2caf887da87657f00e3c2171ec44a685aec','SYSTEM_PYTHON_EXACT_BODY')
        api.source_end_identity(handle,actual)
        for guard,ref in parents:
            after=api.identity(guard,Path(ref['path']),directory=True);desc=api.descriptor(guard)
            pub.need(after['identity']==ref['identity'] and desc['sha256']==ref['descriptor_sha256'] and
                     api.allowed_mask(desc['raw'],ordinary)==ref['ordinary_maximum'],'SYSTEM_PYTHON_PARENT_END')
        result['source']={'role':'Python','path':str(path),'identity':actual['identity'],
            'bytes':actual['bytes'],'sha256':digest,'owner':sd['owner'],'descriptor_protected':sd['protected'],
            'descriptor_sha256':sd['sha256'],'ordinary_maximum':access,'readback_state':'PASS',
            'namespace_readback_state':'PASS','namespace_readback':[row for _,row in parents]}
    pub.need(api.budget.live_handles==0 and not api.budget.retained,'READONLY_SOURCE_CLOSE')
    result['state']='PASS_SCOPED_SYSTEM_PYTHON_SOURCE'
except Exception as error:
    result['issue']={'type':type(error).__name__,'message':str(error)[:256]}
result['meter_snapshot_before_final_record']=api.budget.snapshot()
result['final_record_suffix']={'file_create_reservations':1,'selected_open_write_flush_close':4,
                               'write_bytes':'actual final record length'}
raw=(json.dumps(result,ensure_ascii=True,indent=2)+'\n').encode('ascii')
api.budget.creation('files');api.budget.charge('source_readback_final_record',calls=4,write=len(raw),tail=True)
api.budget.hold()
with (HERE/'system_python_source.v2.actual.json').open('xb',buffering=0) as out:
    assert out.write(raw)==len(raw);os.fsync(out.fileno())
api.budget.released()
print(json.dumps({'state':result['state'],'issue':result.get('issue'),'path':str(HERE/'system_python_source.v2.actual.json')},ensure_ascii=True))
raise SystemExit(0 if result['state'].startswith('PASS_') else 2)
