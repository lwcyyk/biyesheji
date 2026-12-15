"""Prepare one V619 protected publication using the verified V26 path."""

from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import types


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
V619=BASE/'G2_V619_R56_FORMAL_T01_SOURCE_JOIN_V1'
V26=BASE/'G2_V457_REGRESSION_PROTECTED_PREPARATION_V1'/'r56_publication_candidate'
ENTRY=BASE/'G2_V465_R56_V26_EXISTING_CONSOLE_ENTRY_V2'
READBACK=BASE/'G2_V464_R56_INDEPENDENT_ORDINARY_READBACK_V1'/'readback.py'
OLD_PLAN_SHA='1c7fbc8dae7ca53bca011a9ebee4a343f3bee4fb8faf139107eb057cb40d5420'
OLD_PUB_SHA='655b60d0857c3136bde68b79e763c47d31919964c181c2fc9b6b44920aaa7e66'
OLD_LEAF='G2_R56_DIRECT_SOURCE_V26'


def check(value,issue):
    if not value:
        raise ValueError(issue)


def ref(path,raw):
    return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}


def read(path,digest):
    raw=path.read_bytes()
    check(sha256(raw).hexdigest()==digest,f'V620_PIN:{path.name}')
    return raw


def exact(row):
    p=Path(row['path'])
    raw=read(p,row['sha256'])
    check(len(raw)==row['bytes'],'V620_PIN_WIDTH')
    return raw


def wire(value):
    return (json.dumps(value,ensure_ascii=True,indent=2)+'\n').encode('ascii')


def save(path,raw):
    with path.open('xb') as stream:
        check(stream.write(raw)==len(raw),'V620_RECEIPT_WRITE')
    return ref(path,raw)


def replace(text,old,new,count=1):
    check(text.count(old)==count,f'V620_TEMPLATE_SITE:{old[:66]}')
    return text.replace(old,new)


def publisher(old,plan,payload,root):
    text=old.decode('utf-8')
    text=replace(text,OLD_LEAF,root.name)
    text=replace(text,OLD_PLAN_SHA,plan['sha256'])
    text=replace(text,'PLAN_BYTES = 7337',f'PLAN_BYTES = {plan["bytes"]}')
    text=replace(text,'325796',str(payload),2)
    text=replace(text,'sdk.verified_admin(api, job_free=False)','sdk.verified_admin(api, job_free=True)')
    begin=text.index('        api.flush(output)')
    end=text.index('    row_result =',begin)
    text=text[:begin]+'''        api.flush(output)
        rewind(output)
        facts = check(output, target)
        sdk.need(facts["identity"] == initial["identity"] and facts["bytes"] == row["bytes"], "PUBLICATION_TARGET_IDENTITY")
        checksum, remaining = sha256(), row["bytes"]
        while remaining:
            size = min(65536, remaining)
            part = api.read(output, size)
            sdk.need(len(part) == size, "PUBLICATION_TARGET_SHORT")
            checksum.update(part)
            remaining -= len(part)
        sdk.need(api.read(output, 1) == b"" and checksum.hexdigest() == row["sha256"], "PUBLICATION_TARGET_HASH")
        api.source_end_identity(output, facts)
'''+text[end:]
    text=replace(text,'"sha256": checksum.hexdigest()}',
                 '"sha256": checksum.hexdigest(), "same_original_handle": True, "EOF": True, "original_closed": True}')
    width=len(text.encode('utf-8'))
    text=replace(text,'PUBLISHER_BYTES = 11992',f'PUBLISHER_BYTES = {width}')
    result=text.encode('utf-8')
    check(len(result)==width and text.count('api.open(target, 0xc0020080, create=True')==1,'V620_PUBLISHER_SIZE_OR_CREATE')
    return result


def entry(old,plan,pub,payload,root):
    text=replace(old.decode('utf-8'),'HOME = BASE / "G2_V457_REGRESSION_PROTECTED_PREPARATION_V1" / "r56_publication_candidate"','HOME = HERE')
    text=replace(text,'One exact R56 V26','One exact R56 V619')
    text=replace(text,OLD_LEAF,root.name)
    text=replace(text,OLD_PLAN_SHA,plan['sha256'])
    text=replace(text,OLD_PUB_SHA,pub['sha256'])
    text=replace(text,'325796',str(payload))
    text=replace(text,'exact(PLAN, 7337, PLAN_SHA)',f'exact(PLAN, {plan["bytes"]}, PLAN_SHA)')
    text=replace(text,'11992',str(pub['bytes']),2)
    text=replace(text,'f.read(11993)',f'f.read({pub["bytes"]+1})')
    text=replace(text,'and all(name in observed and','and all(name in observed and observed[name].get("same_original_handle") is True\n'
                 '                    and observed[name].get("EOF") is True and observed[name].get("original_closed") is True and')
    return text.replace('V465_','V620_').encode('utf-8')


def readback(old,plan,payload,root):
    text=old.decode('utf-8').replace('\r\n','\n')
    start=text.index('PROFILES = {')
    end=text.index('def digest',start)
    text=text[:start]+f'PROFILES = {{"V619": (HERE, {plan["sha256"]!r}, None, {root.name!r}, {payload})}}\n\n\n'+text[end:]
    text=replace(text,'    plan_raw = bounded(home / "plan.json", 16384, plan_sha)',
                 '''    terminal_path=HERE/"launch.actual.json"
    if not terminal_path.is_file():
        raise ValueError("V620_ORIGINAL_PUBLICATION_TERMINAL_PENDING")
    if (HERE/"independent_readback.actual.json").exists():
        raise ValueError("V620_INDEPENDENT_READBACK_ALREADY_RECORDED")
    terminal=json.loads(bounded(terminal_path,65536))
    if (terminal["state"]!="PREPARATION_PROCESS_TERMINAL_AND_PUBLICATION_MATCHED" or terminal["exit_code"]!=0
            or not terminal["original_identity_confirmed"] or not terminal["original_handle_closed"]
            or not terminal["publication_matched"] or terminal["formal_starts"]!=0):
        raise ValueError("V620_ORIGINAL_PUBLICATION_TERMINAL_UNCONFIRMED")
    slot=json.loads(bounded(HERE/"launch.slot.json",8192,terminal["slot"]["sha256"]))
    if slot["plan_sha256"]!=plan_sha:
        raise ValueError("V620_ORIGINAL_PLAN_CHANGED")
    for lane in ("stdout","stderr"):
        row=terminal["streams"][lane]
        path=HERE/(lane+".raw")
        body=bounded(path,32768,row["sha256"])
        if str(path)!=row["path"] or len(body)!=row["bytes"] or not row["EOF"] or row["issue"] is not None:
            raise ValueError("V620_ORIGINAL_STREAM_UNCONFIRMED")
    actual_sha=terminal["publication"]["sha256"]
    plan_raw = bounded(home / "plan.json", 16384, plan_sha)''')
    text=replace(text,'    sys.stdout.buffer.write(encoded)',
                 '    with (HERE/"independent_readback.actual.json").open("xb") as output:\n'
                 '        if output.write(encoded)!=len(encoded):raise OSError("V620_READBACK_SHORT_WRITE")\n'
                 '    sys.stdout.buffer.write(encoded)')
    return text.encode('utf-8')


def preflight(root,files):
    helper=BASE/'G2_V542_NATIVE_FOUR_OBJECT_PUBLICATION_V1'/'prepare_protected.py'
    raw=read(helper,'bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df')
    anchors=types.ModuleType('_v620_v542_readonly_helpers')
    anchors.__file__=str(helper)
    exec(compile(raw,str(helper),'exec'),anchors.__dict__)
    sdk,api=anchors.sdk_api()
    with anchors.ordinary_actor(sdk,api) as (actor,ordinary),ExitStack() as scope:
        parents=anchors.parents(api,scope,ordinary)
        anchors.strict_absence(api,root)
        actual=[]
        for row in files:
            path=Path(row['source'])
            handle,record=anchors.pin_source(api,scope,{'path':str(path),'sha256':row['sha256'],'bytes':row['bytes']})
            actual.append((handle,record))
        check(len({record['identity'] for _,record in actual})==16,'V620_ORDINARY_SOURCE_ALIAS')
        for handle,record in actual:
            api.source_end_identity(handle,record)
    check(api.budget.live_handles==0 and not api.budget.retained,'V620_ORDINARY_HANDLE_CLOSE')
    return {'state':'PASS_ORDINARY_R56_SOURCE_AND_EMPTY_TARGET_PREFLIGHT','ordinary_actor':actor,
            'parents':[entry[2] for entry in parents],'sources':[r for _,r in actual],
            'budget':api.budget.snapshot(),'formal_starts':0,'protected_writes':0}


def main():
    stage=V619/'staged_package.json'
    stage_raw=read(stage,'5966761fcbdb4a615fbdf15ca4570ad355195d096959f81cf63fde672a405b85')
    current=json.loads(stage_raw)
    check(not current['loader_ready'] and not current['roles_enabled'] and current['protected_publications']==0,
          'V620_UNPUBLISHED_CLOSED_CANDIDATE')
    root=Path(current['future_target_root'])
    source_root=V619/'CANDIDATE'
    check(root.name=='G2_R56_DIRECT_SOURCE_V619' and not root.exists() and root.parent.is_dir(),'V620_TARGET_SCOPE')
    files=[]
    for row in current['source_files']:
        name=Path(row['path']).name
        check(Path(row['path']).parent==source_root,'V620_WORKSPACE_SOURCE_SCOPE')
        exact(row)
        files.append({'relative':name,'source':row['path'],'target':str(root/name),'bytes':row['bytes'],'sha256':row['sha256']})
    check(len(files)==len({row['relative'].casefold() for row in files})==16,'V620_SIXTEEN_SOURCE_OBJECTS')
    old=V26/'plan.json'
    old_plan=read(old,OLD_PLAN_SHA)
    plan=json.loads(old_plan)
    payload=sum(row['bytes'] for row in files)
    plan.update(source_root=str(source_root),target_root=str(root),directories=[str(root)],source_files=files,
                payload_bytes=payload,previous_plan_sha256=OLD_PLAN_SHA,formal_native_starts=0,credential_reads=0,
                state='PENDING_ORIGINAL_ADMIN_CONSOLE')
    plan_raw=wire(plan)
    plan_ref=ref(HERE/'plan.json',plan_raw)
    pub_path=HERE/'publish.py'
    pub=publisher(read(V26/'publish.py',OLD_PUB_SHA),plan_ref,payload,root)
    pub_ref=ref(pub_path,pub)
    launch_path=HERE/'launch_from_existing_console.py'
    launch=entry(read(ENTRY/'launch_from_existing_console.py',
                     '43c6303f3e3459c67e383de578196b7d2a1924d19ba530ac6e081e9855f6b068'),plan_ref,pub_ref,payload,root)
    launch_ref=ref(launch_path,launch)
    reader=readback(read(READBACK,'c9be6e6b6ba058211825a35d5373fb12ee805bf2c44a7435f837ab23d497f992'),
                    plan_ref,payload,root)
    for raw in (pub,launch,reader):
        compile(raw,'<v620-pinned-publication-syntax>','exec')
    site=HERE/'SITE_COMMAND.md'
    command=("if ($PID -ne 30756) { throw 'V620_EXISTING_ADMIN_CONSOLE_REQUIRED' }; "
             "& 'C:\\Program Files\\Python314\\python.exe' -I -S -B -X utf8 -c "
             "\"import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);"
             f"f=p.open('rb',buffering=0);b=f.read({len(launch)+1});f.close();"
             f"assert len(b)=={len(launch)} and sha256(b).hexdigest()=='{launch_ref['sha256']}';"
             "exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})\" "
             f"'{launch_path}'; \"R56 V619 publication exit=$LASTEXITCODE\"")
    fence=chr(96)*3
    message='# R56 V619 单次保护发布\n\n在 PID 30756 的原管理员 Windows PowerShell 窗口执行整行一次，并回传实际退出码或原样报错。\n\n'
    cmd=(message+fence+'powershell\n'+command+'\n'+fence+'\n').encode('utf-8')
    changed={HERE/'plan.json':plan_raw,pub_path:pub,launch_path:launch,HERE/'independent_readback.py':reader,site:cmd}
    summary=HERE/'package.frozen.json'
    ready=HERE/'ordinary_preflight.actual.json'
    check(all(not path.exists() for path in (*changed,summary,ready)),'V620_STAGING_ALREADY_EXISTS')
    inspection=preflight(root,files)
    controls=save(ready,wire(inspection))
    emitted={path.name:save(path,raw) for path,raw in changed.items()}
    state={'schema':'g2-v620-R56-V619-publication-package/1','state':'FROZEN_AWAIT_ORIGINAL_ADMIN_CONSOLE',
           'V619':ref(stage,stage_raw),'V26_plan':ref(old,old_plan),'artifacts':emitted,'ordinary_preflight':controls,
           'target_root':str(root),'code_files':16,'new_directories':1,'body_write_bytes':payload,
           'publication_attempts_remaining':1,'protected_writes_observed':0,'formal_R56':'NOT_RUN',
           'formal_native_starts':0,'formal_native_remaining':1,'formal_loader_ready':False}
    save(summary,wire(state))
    print(json.dumps({'state':state['state'],'payload':payload,'preflight':inspection['budget']}))


if __name__=='__main__':
    main()
