"""Freeze the V610 source-bound copies using the actual V591 publisher."""

from hashlib import sha256
import json
from pathlib import Path


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
V591=BASE/'G2_V591_NATIVE_V590_PROTECTED_PUBLICATION_V1'
V610=BASE/'G2_V610_R8_POST_COMMIT_WINDOW_V1'
ROOT=Path(r'D:\G2-CC02-FormalHostCode-V1')
EXIT_RECORD=ROOT/'g2_native_publication_v617.exit.json'


def require(value,label):
    if not value:
        raise ValueError(label)


def reference(path,raw):
    return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}


def read(path,digest):
    raw=path.read_bytes()
    require(sha256(raw).hexdigest()==digest,f'V617_REFERENCE_CHANGED:{path.name}')
    return raw


def exact(row):
    raw=read(Path(row['path']),row['sha256'])
    require(len(raw)==row['bytes'],'V617_PIN_WIDTH')
    return raw


def create(path,raw):
    with path.open('xb') as f:
        require(f.write(raw)==len(raw),'V617_STAGE_WRITE')
    return reference(path,raw)


def wire(value):
    return (json.dumps(value,ensure_ascii=False,indent=2)+'\n').encode('utf-8')


def set_text(text,before,after,count=1):
    require(text.count(before)==count,f'V617_TEMPLATE_SITE:{before[:78]}')
    return text.replace(before,after)


def publisher(old,inputs,leaves):
    raw=exact(old['publisher'])
    text=raw.decode('utf-8')
    start=text.index('LEAVES=')
    end=text.index('\n',start)
    text=text[:start]+f'LEAVES={leaves!r}'+text[end:]
    text=set_text(text,old['inputs']['sha256'],inputs['sha256'])
    text=set_text(text,f"INPUT_SIZE={old['inputs']['bytes']}",f"INPUT_SIZE={inputs['bytes']}")
    text=set_text(text,Path(old['protected_exit_witness']).name,EXIT_RECORD.name)
    text=text.replace('V591_','V617_').replace('g2-v591-','g2-v617-')
    text=text.replace('current-six','current-five').replace('CURRENT_SIX_ONLY','CURRENT_FIVE_ONLY')
    text=set_text(text,'publication of the six','publication of the five')
    text=set_text(text,'_v575_exact_publisher','_v617_exact_publisher_for_V542')
    compile(text,str(HERE/'publish_frozen.py'),'exec')
    return text.encode('utf-8')


def wrapper(old,pub,inputs):
    raw=exact(old['wrapper'])
    text=raw.decode('utf-8')
    text=set_text(text,str(V591),str(HERE))
    text=set_text(text,Path(old['protected_exit_witness']).name,EXIT_RECORD.name)
    text=set_text(text,old['publisher']['sha256'],pub['sha256'],3)
    text=set_text(text,old['inputs']['sha256'],inputs['sha256'],2)
    text=set_text(text,f"f.read({old['publisher']['bytes']+1})",f"f.read({pub['bytes']+1})")
    text=set_text(text,f"len(b)=={old['publisher']['bytes']}",f"len(b)=={pub['bytes']}")
    text=set_text(text,'PASS_PUBLICATION_CURRENT_SIX_ONLY','PASS_PUBLICATION_CURRENT_FIVE_ONLY')
    return text.replace('V591_','V617_').replace('G2V591Publication','G2V617Publication').replace(
        'g2-v591-','g2-v617-').encode('utf-8')


def main():
    baseline=V591/'package.frozen.json'
    base_bytes=read(baseline,'b2bc33fa3c0a0bf9b0f6ee3757a32f9ed350e01994b57d5ef69201de6db0338a')
    old=json.loads(base_bytes)
    build=V610/'build_chain.actual.json'
    build_bytes=read(build,'871709904c8a7c3aec1b3bd195bcf0d800523e82c4637c0d7e93cc2803bbe113')
    current=json.loads(build_bytes)
    require(not current['qualified_for_dispatch'] and current['formal_native_starts']==0 and
            current['protected_publications']==0,'V617_CURRENT_BUILD')
    history=BASE/'G2_V600_PARTIAL_ACCEPTANCE_V1.json'
    historical=read(history,'a0e9db9614c7d90735550a7b130377bf1715b9e0e04b8c5773e645689139b01e')
    assets=json.loads(exact(json.loads(historical)['independent_ordinary_readback']))['objects']
    p=next(row for row in assets if row['role']=='P')
    staged_p=next(row['candidate'] for row in current['isolated_sources']
                  if Path(row['candidate']['path']).name=='g2_native_job_zip_control_v14.py')
    require(all(p[key]==staged_p[key] for key in ('bytes','sha256')) and
            Path(p['path'])==ROOT/'g2_native_job_zip_control_v14.py' and p['eof'],
            'V617_REUSED_PROTECTED_P14_BINDING')
    values={role:current['builds'][role]['binary'] for role in ('S','ROOT','Entry','issuer')}
    values['Observer']=current['observer']
    entries=[]
    for role,row in values.items():
        path=Path(row['path'])
        exact(row)
        target=ROOT/path.name
        require('v610' in path.name and not target.exists(),'V617_NEW_TARGET:'+path.name)
        entries.append({'role':role,'frozen_source':row,'protected_target':str(target),
                        'desired_disposition':'CREATE_NEW_ONLY'})
    require(not EXIT_RECORD.exists() and not (HERE/'publisher.outer.intent.json').exists(),
            'V617_PUBLICATION_SCOPE_ALREADY_USED')
    body=sum(row['bytes'] for row in values.values())
    require(len(entries)==5 and body==1114215 and body<old['publisher_body_write_bytes'],'V617_PAYLOAD_BOUND')
    input_path=HERE/'inputs.json'
    input_raw=wire({'schema':'g2-v617-current-five-publication/1','entries':entries,'body_bytes':body,
                    'formal_native_starts':0,'automatic_retries':0,'create_new_per_leaf':1})
    input_ref=reference(input_path,input_raw)
    pub_path=HERE/'publish_frozen.py'
    pub_raw=publisher(old,input_ref,{r:Path(o['path']).name for r,o in values.items()})
    pub_ref=reference(pub_path,pub_raw)
    ps=HERE/'publish_from_existing_console.ps1'
    wr_raw=wrapper(old,pub_ref,input_ref)
    wr_ref=reference(ps,wr_raw)
    prior_command=exact(old['site_command']).decode('utf-8')
    command=prior_command.split(chr(96)*3+'powershell\n',1)[1].split('\n'+chr(96)*3,1)[0]
    command=set_text(command,str(V591/'publish_from_existing_console.ps1'),str(ps))
    command=set_text(command,old['wrapper']['sha256'],wr_ref['sha256'],2)
    command=set_text(command,str(old['wrapper']['bytes']),str(wr_ref['bytes']),1)
    command=command.replace('V591_','V617_')
    fence=chr(96)*3
    doc=('# V610 五件保护发布\n\n在 PID 30756 的原管理员 Windows PowerShell 窗口执行整行一次。'
         '回传最后一行，报错时回传原样输出。\n\n'+fence+'powershell\n'+command+'\n'+fence+'\n')
    statement=HERE/'SITE_COMMAND.md'
    interop=HERE/'PublicationInterop.dll'
    interop_raw=exact(old['interop'])
    writes={input_path:input_raw,pub_path:pub_raw,ps:wr_raw,statement:doc.encode('utf-8'),interop:interop_raw}
    package=HERE/'package.frozen.json'
    require(all(not path.exists() for path in (*writes,package)),'V617_STAGING_EXISTS')
    for path,raw in writes.items():
        create(path,raw)
    current={'schema':'g2-v617-protected-publication-package/1','state':'FROZEN_PREPARATION_ONLY',
             'V591_package':reference(baseline,base_bytes),'current_build':reference(build,build_bytes),
             'reuse_existing_P14':{'old_readback':json.loads(historical)['independent_ordinary_readback'],
                                   'actual_object':p,'unchanged_candidate':staged_p},
             'publisher':pub_ref,'inputs':input_ref,'wrapper':wr_ref,'interop':reference(interop,interop_raw),
             'site_command':reference(statement,writes[statement]),
             'protected_exit_witness':str(EXIT_RECORD),'protected_code_files':5,'protected_creates_max':6,
             'publisher_file_creates_max':7,'publisher_body_write_bytes':body,
             'permissions_and_caps_inherited_from':reference(baseline,base_bytes),
             'readback_cli':['--independent-readback',wr_ref['sha256']],
             'automatic_retries':0,'publisher_starts_actual':0,'formal_native_starts':0,
             'formal_native_remaining':1,'verification_role_starts':0,'formal_dispatch_allowed':False}
    create(package,wire(current))
    print(json.dumps({'state':current['state'],'source_objects':len(values),'body_bytes':body,'wrapper':wr_ref}))


if __name__=='__main__':
    main()
