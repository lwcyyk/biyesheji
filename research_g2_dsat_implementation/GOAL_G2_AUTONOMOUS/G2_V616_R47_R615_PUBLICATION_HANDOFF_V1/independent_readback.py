"""Read only the new R615 object after the original publisher is terminal."""

import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
from pathlib import Path


HERE=Path(__file__).resolve().parent
PACKAGE_SHA='516bff9a76266f3c7dcdfb8b8b4701c5041da3bcd7d935969b3f050460525ea2'


def need(value,issue):
    if not value:
        raise ValueError(issue)


def load(path,cap,digest=None):
    with path.open('rb',buffering=0) as stream:
        raw=stream.read(cap+1)
    need(len(raw)<=cap and (digest is None or sha256(raw).hexdigest()==digest),'R615_READBACK_INPUT:'+path.name)
    return raw


def main():
    package=json.loads(load(HERE/'package.frozen.json',8192,PACKAGE_SHA))
    output=HERE/'independent_readback.actual.json'
    need(not output.exists(),'R615_READBACK_ALREADY_RECORDED')
    terminal_path=HERE/'launch.actual.json'
    need(terminal_path.is_file(),'R615_ORIGINAL_CONSOLE_TERMINAL_PENDING')
    terminal=json.loads(load(terminal_path,65536))
    need(terminal['state']=='R615_PUBLICATION_PROCESS_TERMINAL_AND_RECEIPT_MATCHED' and terminal['exit_code']==0 and
         terminal['original_identity_confirmed'] is True and terminal['original_handle_closed'] is True and
         terminal['publication_matched'] is True and terminal['formal_starts']==terminal['automatic_retries']==0,
         'R615_PUBLICATION_TERMINAL_UNCONFIRMED')
    slot=terminal['slot']
    bound=json.loads(load(HERE/'launch.slot.json',8192,slot['sha256']))
    need(bound['scope_sha256']==package['scope']['sha256'] and bound['create_new_max']==1 and
         bound['publisher_sha256']==package['publisher']['sha256'] and bound['target']==package['target'],
         'R615_PUBLICATION_SLOT_BINDING')
    for lane in ('stdout','stderr'):
        row=terminal['streams'][lane]
        path=HERE/(lane+'.raw')
        body=load(path,32768,row['sha256'])
        need(row['path']==str(path) and row['bytes']==len(body) and row['EOF'] and row['issue'] is None,
             'R615_ORIGINAL_STREAM_UNCONFIRMED')
    receipt_path=HERE/'publication.actual.json'
    receipt_raw=load(receipt_path,16384,terminal['publication']['sha256'])
    receipt=json.loads(receipt_raw)
    need(len(receipt_raw)==terminal['publication']['bytes'] and receipt['target_create_issued']==1 and
         receipt['same_target_original_handle'] is True and receipt['target_EOF'] is True,'R615_PUBLICATION_BODY')
    pub=package['publisher']
    publisher_path=HERE/'publish.py'
    pub_source=load(publisher_path,pub['bytes'],pub['sha256'])
    scope={'__file__':str(publisher_path),'__name__':'_r615_verified_publisher_definitions'}
    exec(compile(pub_source,str(publisher_path),'exec'),scope)
    need(str(scope['TARGET'])==package['target'],'R615_ACTUAL_TARGET_SCOPE')
    sdk=scope['load_sdk']()
    limits=sdk.default_limits()
    limits['R2'].update(work_calls=256,work_read_bytes=1048576)
    api=sdk.Win32(sdk.new_budget(limits))
    actor=api.token(type('Current',(),{'value':api.GetCurrentProcess()})())
    need(actor['user_sid']==sdk.OWNER_SID and actor['elevated']==0 and actor['type']==1 and not actor['appcontainer'],
         'R615_INDEPENDENT_ORDINARY_TOKEN_REQUIRED')
    primary=wintypes.HANDLE()
    api.budget.charge('independent_R615_query_current_token')
    api.win(api.OpenProcessToken(api.GetCurrentProcess(),0x0A,ctypes.byref(primary)),'query primary token')
    with sdk.OwnedHandle(api,primary.value,'R615_primary') as token:
        temporary=wintypes.HANDLE()
        api.budget.charge('independent_R615_duplicate_identification')
        api.win(api.DuplicateTokenEx(token.value,8,None,1,2,ctypes.byref(temporary)),'duplicate identification')
        with sdk.OwnedHandle(api,temporary.value,'R615_ordinary') as ordinary:
            parent_path=scope['TARGET_DIR']
            target_path=scope['TARGET']
            authority=scope['authority']
            with api.open(parent_path,0x120081,directory=True,share=3) as parent:
                initial_parent=authority(api,parent,parent_path,ordinary,directory=True)
                need(initial_parent['identity']==scope['PARENT_ID']==receipt['parent_after']['identity'],
                     'R615_INDEPENDENT_PARENT_ID')
                handle,facts=sdk.hash_and_pin(api,target_path,scope['SOURCE_SHA'])
                with handle:
                    identity=authority(api,handle,target_path,ordinary,directory=False)
                    need(identity['identity']==facts['identity']==receipt['target']['identity'] and
                         identity['bytes']==scope['SOURCE_BYTES'],'R615_READBACK_OBJECT_DIFFERENT')
                    api.source_end_identity(handle,facts)
                final_parent=authority(api,parent,parent_path,ordinary,directory=True)
                need(initial_parent['identity']==final_parent['identity'] and
                     initial_parent['descriptor_sha256']==final_parent['descriptor_sha256'],'R615_READBACK_PARENT_CHANGED')
    need(api.budget.live_handles==0 and not api.budget.retained,'R615_READBACK_OWNERSHIP')
    report={'state':'PASS_R615_PROTECTED_COPY_INDEPENDENT_ORDINARY_READBACK',
            'target':{**identity,'sha256':scope['SOURCE_SHA'],'EOF':True,'original_readback_handle_closed':True},
            'parent':final_parent,'publication_sha256':sha256(receipt_raw).hexdigest(),
            'independent_ordinary_token':actor,'formal_starts':0,'protected_writes':0,'meter':api.budget.snapshot()}
    wire=(json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
    with output.open('xb') as file:
        need(file.write(wire)==len(wire),'R615_READBACK_RECEIPT_SHORT')
    print(report['state'])


if __name__=='__main__':
    main()
