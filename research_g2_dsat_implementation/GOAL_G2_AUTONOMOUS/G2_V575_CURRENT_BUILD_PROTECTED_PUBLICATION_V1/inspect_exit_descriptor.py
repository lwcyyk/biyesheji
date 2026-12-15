"""Read only the new witness and one reference code object's descriptors."""
from contextlib import ExitStack
import json
from pathlib import Path
import struct
import sys
import types
from hashlib import sha256

HERE=Path(__file__).resolve().parent
source=HERE/'publish_frozen_v3.py';body=source.read_bytes()
assert len(body)==16723 and sha256(body).hexdigest()=='1c494d701c96718f09d2340e9a5ec7e9f759ebb5de223510ccdb472b4169aaef'
module=types.ModuleType('_v575_exit_metadata');module.__file__=str(source);sys.modules[module.__name__]=module
exec(compile(body,str(source),'exec'),module.__dict__)
pub=module.publisher();sdk,api=module.api_for(pub)
def sid(raw,at):
    count=raw[at+1];authority=int.from_bytes(raw[at+2:at+8],'big')
    sub=struct.unpack_from('<'+'I'*count,raw,at+8)
    return 'S-'+str(raw[at])+'-'+str(authority)+''.join('-'+str(n) for n in sub)
def acl(raw):
    revision,unused,control,owner,group,sacl,dacl=struct.unpack_from('<BBHIIII',raw)
    arev,sbz,size,count,sbz2=struct.unpack_from('<BBHHH',raw,dacl)
    at=dacl+8;aces=[]
    for index in range(count):
        kind,flags,length=struct.unpack_from('<BBH',raw,at)
        assert kind==0 and length>=12
        mask=struct.unpack_from('<I',raw,at+4)[0]
        aces.append({'type':kind,'flags':flags,'mask':mask,'sid':sid(raw,at+8)})
        at+=length
    assert at==dacl+size
    return {'descriptor_revision':revision,'descriptor_control':control,'owner':sid(raw,owner),
            'group':sid(raw,group),'acl_revision':arev,'aces':aces}
rows=[]
with pub.ordinary_actor(sdk,api) as (actor,token),ExitStack() as held:
    for name in ('g2_native_publication_v575.exit.json','g2_native_source_issuer_v572.exe'):
        path=pub.CODE/name;handle=held.enter_context(api.open(path,0x80020080,share=1))
        identity=api.identity(handle,path);descriptor=api.descriptor(handle)
        rows.append({'path':str(path),**identity,'owner':descriptor['owner'],'protected':descriptor['protected'],
                     'descriptor_sha256':descriptor['sha256'],'ordinary_maximum':api.allowed_mask(descriptor['raw'],token),
                     'parsed':acl(descriptor['raw'])})
assert not api.budget.retained and api.budget.live_handles==0
result={'schema':'g2-v575-exit-descriptor-readonly-diagnostic/1','actor':actor,'rows':rows,
        'new_protected_writes':0,'role_starts':0,'formal_native_starts':0,'counter_before_record':api.budget.snapshot()}
with (HERE/'exit_descriptor.diagnostic.actual.json').open('x',encoding='utf-8') as out:json.dump(result,out,ensure_ascii=True,indent=2)
print(json.dumps(rows,ensure_ascii=True))
