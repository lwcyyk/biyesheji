"""Rebind the verified R478 single-file publication to the current R615 bytes."""

import ast
from hashlib import sha256
import json
from pathlib import Path


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
V480=BASE/'G2_V480_R47_CANDIDATE_PROTECTED_PUBLICATION_V1'
V615=BASE/'G2_V615_R47_JOINED_READ_BUDGET_AND_T20_V1'
TARGET_DIR=Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\r47_code')
OLD_SHA='713ec86a7e3257436f86db772d04731d59a927a1fb9b6d296dbedeb96edfdd29'


def check(condition,label):
    if not condition:
        raise ValueError(label)


def ref(path,raw):
    return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}


def read(path,digest):
    raw=path.read_bytes()
    check(sha256(raw).hexdigest()==digest,f'V616_REFERENCE_CHANGED:{path.name}')
    return raw


def create(path,raw):
    with path.open('xb') as f:
        check(f.write(raw)==len(raw),'V616_STAGE_WRITE')
    return ref(path,raw)


def record(path,data):
    return create(path,(json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))


def once(text,old,new):
    check(text.count(old)==1,f'V616_TEMPLATE_SITE:{old[:100]}')
    return text.replace(old,new,1)


def publisher(raw,source,previous):
    text=raw.decode('utf-8')
    text=once(text,'G2_V478_R47_REBOUND_SYSTEM_RUNTIME_CANDIDATE_V1/run_dsat_poison28_supervisor_r478.py',
              V615.name+'/'+source.name)
    text=text.replace('r478','r615').replace('R478','R615')
    text=once(text,'SOURCE_BYTES = 85687',f'SOURCE_BYTES = {previous["bytes"]}')
    text=once(text,OLD_SHA,previous['sha256'])
    a=text.index('                api.flush(output)')
    b=text.index('            after_parent = authority',a)
    text=text[:a]+'''                api.flush(output)
                api.budget.charge("SetFilePointerEx_target_original_rewind")
                api.win(rewind(output.value, 0, None, 0), "rewind original target")
                facts = authority(api, output, TARGET, ordinary, directory=False)
                sdk.need(facts["identity"] == initial["identity"] and facts["bytes"] == SOURCE_BYTES,
                         "R615_TARGET_IDENTITY")
                digest, remaining = hashlib.sha256(), SOURCE_BYTES
                while remaining:
                    block = api.read(output, min(65536, remaining))
                    sdk.need(bool(block) and len(block) <= remaining, "R615_TARGET_SHORT")
                    digest.update(block)
                    remaining -= len(block)
                sdk.need(not api.read(output, 1) and digest.hexdigest() == SOURCE_SHA, "R615_TARGET_DIGEST")
                api.source_end_identity(output, facts)
'''+text[b:]
    text=once(text,'target_EOF=True, same_target_identity=True,',
              'target_EOF=True, same_target_identity=True, same_target_original_handle=True,')
    check('api.open(TARGET, 0x80020080' not in text and
          text.count('api.open(TARGET, 0xc0020080, create=True')==1,'V616_TARGET_CREATE_SCOPE')
    return text.encode('utf-8')


def launcher(raw,source,publisher_ref,scope_ref):
    text=raw.decode('utf-8').replace('R478','R615').replace('r478','r615')
    text=once(text,'5fdb7ad813147b7c3bb3fdf2785ed7ec71a75ef8ceb2648a14c2a638e1808ae6',publisher_ref['sha256'])
    text=once(text,'cfbc45bb218f420eada0bfdc5ff0ef9e1a4544af5d2767deed41302b60898250',scope_ref['sha256'])
    text=once(text,'f.read(9599)',f'f.read({publisher_ref["bytes"]+1})')
    check(text.count('9598')==2 and text.count('85687')==1,'V616_LAUNCHER_LEGACY_WIDTH')
    text=text.replace('9598',str(publisher_ref['bytes'])).replace('85687',str(source['bytes']))
    text=once(text,'exact(PLAN, 1518, PLAN_SHA)',f'exact(PLAN, {scope_ref["bytes"]}, PLAN_SHA)')
    text=once(text,OLD_SHA,source['sha256'])
    return once(text,'actual.get("same_target_identity") is True and target.get(',
                'actual.get("same_target_identity") is True and\n'
                '            actual.get("same_target_original_handle") is True and target.get(').encode('utf-8')


def main():
    previous=V615/'joined_readback.actual.json'
    build_raw=read(previous,'aa7f94050b362405a958f15d37b60dd5246b1bd1ce84602cdefe4d68ea45b662')
    build=json.loads(build_raw)
    source=build['new_supervisor']
    path=Path(source['path'])
    candidate=read(path,source['sha256'])
    target=TARGET_DIR/path.name
    check(not build['qualified_for_dispatch'] and build['formal_native_starts']==0 and
          source['bytes']==len(candidate)==96628 and str(target).encode() in candidate,
          'V616_R615_SOURCE_AND_SCOPE')
    check(TARGET_DIR.is_dir() and not target.exists() and not (HERE/'launch.slot.json').exists(),
          'V616_TARGET_OR_SLOT_PRESENT')
    old_pub=V480/'publish.py'
    old_launcher=V480/'launch_from_existing_console.py'
    pub_raw=read(old_pub,'5fdb7ad813147b7c3bb3fdf2785ed7ec71a75ef8ceb2648a14c2a638e1808ae6')
    launch_raw=read(old_launcher,'3e6275cc80785f667e14d26b7f81d31d3f9c5de07f51b230cea72f1dbb0ad31e')
    pub_path=HERE/'publish.py'
    p=publisher(pub_raw,path,source)
    compile(p,str(pub_path),'exec')
    pub=ref(pub_path,p)
    scope_path=HERE/'scope.json'
    scope={'schema':'g2-r47-single-supervisor-publication/1','state':'USER_AUTHORIZED_PENDING_ELEVATED_CONSOLE',
           'decision_basis':'existing G2 authorization for necessary local candidate protected publication',
           'publisher':pub,'source':source,'target':str(target),
           'target_parent_identity':'ea66413a66410931750e1c00000001000000000000000000',
           'objects_to_create':1,'directories_to_create':0,'create_new_attempts_max':1,
           'preparation_limits':{'work_calls':512,'tail_calls':128,'work_read_bytes':1048576,
                                 'tail_read_bytes':131072,'write_bytes':262144,'retained_bytes':262144,'handles':16},
           'formal_native_starts':0,'formal_regression_starts':0,'automatic_retries':0}
    plan=(json.dumps(scope,ensure_ascii=False,indent=2)+'\n').encode()
    scope_ref=ref(scope_path,plan)
    entry_path=HERE/'launch_from_existing_console.py'
    entry=launcher(launch_raw,source,pub,scope_ref)
    tree=ast.parse(entry)
    compile(tree,str(entry_path),'exec')
    block=entry.decode('utf-8')
    check(block.count('subprocess.Popen(')==1 and 'win.birth(parent)' in block and
          'win.token_kind(win.current()) != expected_token' in block and 'original.Close()' in block,
          'V616_LAUNCH_AND_CUSTODY')
    meta=ref(entry_path,entry)
    cmd=("if ($PID -ne 30756) { throw 'R615_EXISTING_ADMIN_CONSOLE_REQUIRED' }; "
         "& 'C:\\Program Files\\Python314\\python.exe' -I -S -B -X utf8 -c "
         f"\"import sys;from pathlib import Path;from _sha2 import sha256;p=Path(sys.argv[1]);"
         f"f=p.open('rb',buffering=0);b=f.read({len(entry)+1});f.close();"
         f"assert len(b)=={len(entry)} and sha256(b).hexdigest()=='{meta['sha256']}';"
         "exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})\" "
         f"'{entry_path}'; \"R615 publication exit=$LASTEXITCODE\"")
    fence=chr(96)*3
    doc=("# R615 单文件保护发布\n\n在 PID 30756 的原管理员 Windows PowerShell 窗口执行整行一次。"
         "回传最后一行，报错时回传原样输出。\n\n"+fence+'powershell\n'+cmd+'\n'+fence+'\n')
    targets=[pub_path,scope_path,entry_path,HERE/'SITE_COMMAND.md',HERE/'package.frozen.json']
    check(all(not dest.exists() for dest in targets),'V616_STAGE_ALREADY_PRESENT')
    create(pub_path,p)
    create(scope_path,plan)
    create(entry_path,entry)
    manual=create(HERE/'SITE_COMMAND.md',doc.encode('utf-8'))
    result={'schema':'g2-v616-r615-frozen-publication/1','state':'PENDING_ORIGINAL_ADMIN_CONSOLE_PUBLICATION',
            'R615_build':ref(previous,build_raw),'R478_publisher_reference':ref(old_pub,pub_raw),
            'R478_launcher_reference':ref(old_launcher,launch_raw),'scope':scope_ref,'publisher':pub,
            'launcher':meta,'command':manual,'target':str(target),'target_absent_at_freeze':True,
            'same_original_target_readback_required':True,'protected_creates_observed':0,
            'formal_R47':'NOT_RUN','formal_native_starts':0,'formal_native_remaining':1}
    record(HERE/'package.frozen.json',result)
    print(json.dumps({'state':result['state'],'launcher_bytes':meta['bytes'],'launcher_sha256':meta['sha256']}))


if __name__=='__main__':
    main()
