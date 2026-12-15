"""Compile the new post-Commit receive boundary and preserve prior builds."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
PRIOR = BASE/'G2_V608_R8_ISSUER_CLOCK_BINDING_V1'
PRODUCER = BASE/'G2_V609_R8_MANAGER_WINDOW_PRODUCER_V1'
ORDER = ('S','ROOT','Entry','issuer')


def pinned(path,digest):
    raw=path.read_bytes()
    if sha256(raw).hexdigest()!=digest:
        raise ValueError(f'PREDECESSOR_CHANGED:{path.name}')
    return raw


def edit_code(text, relative, one):
    nl='\r\n' if '\r\n' in text else '\n'
    def edit(before,after):
        return one(text,before.replace('\n',nl),after.replace('\n',nl),relative)
    if relative=='issuer_clock_admission.inc':
        text=edit('static char issuer_clock_window_sha[65];',
                  'static char issuer_clock_window_sha[65];\n'
                  'static double issuer_approval_until;\n'
                  'static unsigned issuer_approval_polls,issuer_approval_interval;')
        text=edit('    G2IssuerClock clock = {0};',
                  '    G2IssuerClock clock = {0};\n'
                  '    uint64_t approval=0,entry_work=0,polls=0,interval=0;')
        text=edit('        !issuer_clock_record_digest(contract, record, issuer_clock_window_sha))',
                  '        !number_member(contract,entry,"work_until_qpc",&entry_work) ||\n'
                  '        !number_member(contract,record,"approval_until_qpc",&approval) ||\n'
                  '        !(clock.epoch<approval && approval<entry_work && entry_work<clock.entry_hard) ||\n'
                  '        !number_member(contract,record,"approval_poll_cycles",&polls) ||\n'
                  '        polls<2 || polls>G2_START_MAX_POLLS ||\n'
                  '        !number_member(contract,record,"approval_poll_interval_ms",&interval) ||\n'
                  '        !interval || interval>G2_START_MAX_INTERVAL_MS ||\n'
                  '        !issuer_clock_record_digest(contract, record, issuer_clock_window_sha))')
        return edit('    C.deadline = issuer_work_deadline;',
                    '    issuer_approval_until=nextafter(nextafter((double)approval/(double)clock.frequency,0.0),0.0);\n'
                    '    if(!(issuer_approval_until<issuer_work_deadline) || C.last_qpc>=approval)\n'
                    '        return fail("LIVE_CONTROL_APPROVAL_WINDOW_EXPIRED",WAIT_TIMEOUT);\n'
                    '    issuer_approval_polls=(unsigned)polls;\n'
                    '    issuer_approval_interval=(unsigned)interval;\n'
                    '    C.deadline = issuer_work_deadline;')
    if relative=='issuer/live_issuer.c':
        text=edit('#include "../issuer_clock_admission.inc"',
                  '#include "../g2_post_commit_poll_v1.h"\n#include "../issuer_clock_admission.inc"')
        text=edit('static BOOL issuer_control_message(Json *view,char body[LIVE_CONTROL_CAP])',
                  'static BOOL issuer_control_message(Json *view,char body[LIVE_CONTROL_CAP],BOOL post_commit)')
        text=edit('    DWORD used=0;\n    if(!input || input==INVALID_HANDLE_VALUE)return FALSE;\n'
                  '    for(unsigned poll=0;poll<LIVE_NAMED_POLL_LIMIT;++poll) {',
                  '    DWORD used=0,requested=0;\n'
                  '    unsigned limit=post_commit?issuer_approval_polls:LIVE_NAMED_POLL_LIMIT;\n'
                  '    if(!input || input==INVALID_HANDLE_VALUE)return FALSE;\n'
                  '    for(unsigned poll=0;poll<limit;++poll) {')
        text=edit('            request=available;\n            if(!CALL_IO(O_READ,request,0,ReadFile(input,body+used,request,&got,NULL),got) || !got)',
                  '            if(post_commit && available>G2_START_MAX_MESSAGE-requested)\n'
                  '                return fail("LIVE_START_INPUT_REQUEST_BOUND",0);\n'
                  '            request=available;requested+=request;\n'
                  '            if(!CALL_IO(O_READ,request,0,ReadFile(input,body+used,request,&got,NULL),got) || !got)')
        text=edit('        if(!CALL(O_SLEEP,0,0,(Sleep(25),1)))return FALSE;\n'
                  '    }\n    return fail("LIVE_OBSERVER_CONTROL_DEADLINE",WAIT_TIMEOUT);',
                  '        if(post_commit){\n'
                  '            if(poll+1U<limit && !CALL(O_SLEEP,0,0,(Sleep(g2_start_poll_delay(issuer_approval_interval,\n'
                  '                (double)C.active->before/(double)C.frequency.QuadPart,issuer_approval_until)),1)))return FALSE;\n'
                  '        }else if(!CALL(O_SLEEP,0,0,(Sleep(25),1)))return FALSE;\n'
                  '    }\n    return fail("LIVE_OBSERVER_CONTROL_DEADLINE",WAIT_TIMEOUT);')
        text=edit('static BOOL issuer_live_message(char *body,DWORD room,DWORD *length)',
                  '#include "../issuer_post_commit_admission.inc"\n\nstatic BOOL issuer_live_message(char *body,DWORD room,DWORD *length)')
        text=edit('if(fflush(stdout) || !issuer_control_message(&view,control) ||',
                  'if(fflush(stdout) || !issuer_control_message(&view,control,FALSE) ||')
        text=edit('       !issuer_control_message(&view,control) || !issuer_observe_commit(&view) ||\n'
                  '       !issuer_control_message(&view,control) || !issuer_observe_start(&view) ||',
                  '       !issuer_control_message(&view,control,FALSE) || !issuer_observe_commit(&view) ||\n'
                  '       !issuer_receive_post_commit_approval(&view,control) ||')
        return text
    if relative=='observer':
        text=edit('    return work*ns//frequency',
                  '    approval=window.get("approval_until_qpc")\n'
                  '    entry=window.get("entry",{}).get("work_until_qpc")\n'
                  '    cycles=window.get("approval_poll_cycles");interval=window.get("approval_poll_interval_ms")\n'
                  '    require(all(type(value) is int for value in (approval,entry,cycles,interval)) and\n'
                  '            epoch<approval<entry and approval<work and sampled_ns*frequency<approval*ns and\n'
                  '            2<=cycles<=128 and 1<=interval<=1000,"OBSERVER_POST_COMMIT_WINDOW_REQUIRED")\n'
                  '    return work*ns//frequency,approval*ns//frequency')
        text=edit('        return observer_clock_work_deadline(body.get("r8_qpc_window"),frequency.value,',
                  '        work_until,self.approval_until_ns=observer_clock_work_deadline(body.get("r8_qpc_window"),frequency.value,')
        text=edit('self.api.budget,self.sdk.moment_ns())\n    def archive_raw',
                  'self.api.budget,self.sdk.moment_ns())\n        return work_until\n    def archive_raw')
        return edit("        self.send({'op':'START','approval':approval_ref})",
                    "        require(self.sdk.moment_ns()<self.approval_until_ns,'OBSERVER_POST_COMMIT_DECISION_EXPIRED')\n"
                    "        self.send({'op':'START','approval':approval_ref})")
    if relative=='producer':
        text=edit('offsets.keys() == set(ordered)',
                  "offsets.keys() == set(ordered)|{'approval_until_ms','approval_poll_cycles','approval_poll_interval_ms'}")
        text=edit("    absolute = {key: origin_ns + offsets[key]*1_000_000 for key in ordered}",
                  "    approval=offsets['approval_until_ms']\n"
                  "    cycles=offsets['approval_poll_cycles'];interval=offsets['approval_poll_interval_ms']\n"
                  "    require_clock(all(type(value) is int for value in (approval,cycles,interval)) and\n"
                  "                  0<approval<offsets['entry_work_ms'] and 2<=cycles<=128 and 1<=interval<=1000,\n"
                  "                  'MANAGEMENT_R8_POST_COMMIT_OFFSETS')\n"
                  "    absolute = {key: origin_ns + offsets[key]*1_000_000 for key in ordered}")
        return edit("    for role in ROLE_FIELDS:\n        window[role] =",
                    "    approval_qpc=(origin_ns+approval*1_000_000)*frequency//NANOSECONDS\n"
                    "    require_clock(sampled_ns*frequency<approval_qpc*NANOSECONDS and approval_qpc<ticks['entry_work_ms'],\n"
                    "                  'MANAGEMENT_R8_POST_COMMIT_CUTOFF_EXPIRED_OR_QUANTIZED')\n"
                    "    window.update(approval_until_qpc=approval_qpc,approval_poll_cycles=cycles,approval_poll_interval_ms=interval)\n"
                    "    for role in ROLE_FIELDS:\n        window[role] =")
    return text


def main():
    old_file=PRIOR/'build_chain.actual.json'
    old_raw=pinned(old_file,'108a8c8f0e618d8c29da835815abeb64ca10e5cbad4ab26dc27670567c351ce7')
    old=json.loads(old_raw)
    producer_file=PRODUCER/'producer.actual.json'
    producer_raw=pinned(producer_file,'3d3c5854f3053ba19661c6940df2ec84e351e39acfa2030bd323a991ee6fefae')
    producer=json.loads(producer_raw)
    original=BASE/'G2_V590_NATIVE_P14_REBIND_BUILD_V1'/'build_chain.py'
    helper_code=pinned(original,'14700854539b863aa7b890cc101cafe1df826c3b3ca060c7761c9edc61848f0d')
    env={'__file__':str(original),'__name__':'g2_build_functions'}
    exec(compile(helper_code,str(original),'exec'),env)
    one,width,create,record,ref,read=(env[k] for k in ('swap_once','swap_define_number','create','record','ref','pinned'))
    native=old['builds']
    names={r:Path(native[r]['binary']['path']).name for r in ORDER}
    names['Observer']=Path(old['Observer']['path']).name
    new_names={r:one(name,'v608','v610',r) for r,name in names.items()}
    env['NEW_NAMES']=new_names
    env['SOURCE_DIRS']={r:Path(native[r]['source']['path']).parent for r in ORDER}
    env['BUILD_FILES']=dict.fromkeys(ORDER,'build.actual.json')
    for r,dir in env['SOURCE_DIRS'].items():
        if json.loads((dir/'build.actual.json').read_bytes())!=native[r]:
            raise ValueError(f'CANDIDATE_BUILD_CHANGED:{r}')
    code=HERE/'CANDIDATE'
    code.mkdir()
    additions={}
    for name in ('g2_post_commit_poll_v1.h','issuer_post_commit_admission.inc'):
        raw=(HERE/name).read_bytes()
        create(code/name,raw)
        additions[name]=ref(code/name,raw)
    rows=[r['candidate'] for r in old['isolated_sources']]+list(old['added_sources'].values())
    builds,sources={},[]

    def stage(row):
        rel=Path(row['path']).relative_to(PRIOR/'CANDIDATE')
        raw=read(row)
        text=edit_code(raw.decode('utf-8'),'observer' if row==old['Observer'] else rel.as_posix(),one)
        for role,name in names.items():
            text=text.replace(name,new_names[role])
        if rel.as_posix() in ('ROOT/g2_s36_reference_v1.h','Entry/entry_candidate.c'):
            target,macro=('S','G2_FIXED_S_BYTES') if rel.parts[0]=='ROOT' else ('ROOT','G2_ROOT_BYTES')
            a,b=native[target]['binary'],builds[target]['binary']
            text=one(text,a['sha256'],b['sha256'],rel.name)
            text=width(text,macro,a['bytes'],b['bytes'])
        if rel.as_posix()=='issuer/issuer_role_images_v1.inc':
            for target in ('Entry','ROOT','S'):
                a,b=native[target]['binary'],builds[target]['binary']
                text=one(text,f'{a["bytes"]}ULL, "{a["sha256"]}"',f'{b["bytes"]}ULL, "{b["sha256"]}"',target)
        new=code/new_names['Observer'] if row==old['Observer'] else code/rel
        new.parent.mkdir(exist_ok=True)
        changed=text.encode('utf-8')
        if row==old['P'] and changed!=raw:
            raise ValueError('P_BYTES_CHANGED')
        create(new,changed)
        sources.append({'baseline':row,'candidate':ref(new,changed),'changed':raw!=changed})

    for row in rows:
        if Path(row['path']).parent==PRIOR/'CANDIDATE':
            stage(row)
    for role in ORDER:
        for row in rows:
            if Path(row['path']).parent==PRIOR/'CANDIDATE'/role:
                stage(row)
        builds[role]=env['build'](role,code/role/Path(native[role]['source']['path']).name)
    if len(sources)!=len(rows):
        raise ValueError('CANDIDATE_STAGED_SOURCE_SET')
    observer=code/new_names['Observer']
    manager=HERE/'management_host.clock_candidate_v610.py'
    manager_bytes=edit_code(read(producer['staged_manager']).decode('utf-8'),'producer',one).replace(
        'G2_NATIVE_FORMAL_ATTEMPT_609','G2_NATIVE_FORMAL_ATTEMPT_610').encode('utf-8')
    create(manager,manager_bytes)
    create(HERE/'inputs.bound.v1.json',read(producer['frozen_disabled_inputs']))
    compile(manager_bytes,str(manager),'exec')
    compile(observer.read_bytes(),str(observer),'exec')
    fixture=HERE/'poll_fixture.c'
    exe=fixture.with_suffix('.exe')
    args0=native['S']['args']
    args=[args0[0],'/nologo','/TC','/std:c11','/W4','/WX','/MT']
    args.extend(a for a in args0 if a.startswith('/IC:'))
    args.extend(('/Fo'+str(exe.with_suffix('.obj')),str(fixture),'/link'))
    args.extend(a for a in args0 if a.startswith('/LIBPATH:'))
    args.append('/OUT:'+str(exe))
    compile_result=subprocess.run(args,cwd=HERE,capture_output=True,timeout=30,check=False)
    create(HERE/'fixture.compiler.stdout.raw',compile_result.stdout)
    create(HERE/'fixture.compiler.stderr.raw',compile_result.stderr)
    compile_result.check_returncode()
    run=subprocess.run([str(exe)],cwd=HERE,capture_output=True,timeout=5,check=False)
    create(HERE/'fixture.stdout.raw',run.stdout)
    create(HERE/'fixture.stderr.raw',run.stderr)
    run.check_returncode()
    receipt=json.loads(run.stdout)
    if receipt['passed']!=8 or run.stderr:
        raise ValueError('POST_COMMIT_POLL_FIXTURE')
    record(HERE/'build_chain.actual.json',{
        'schema':'g2-v610-post-commit-window-candidate/1','state':'COMPILED_BOUNDED_POST_COMMIT_RECEIVE',
        'baseline':ref(old_file,old_raw),'V609':ref(producer_file,producer_raw),
        'scope':ref(HERE/'SCOPE.md',(HERE/'SCOPE.md').read_bytes()),'added_sources':additions,
        'isolated_sources':sources,'builds':builds,'observer':ref(observer,observer.read_bytes()),
        'disabled_manager':ref(manager,manager_bytes),'native_fixture':receipt,
        'fixture_stdout':ref(HERE/'fixture.stdout.raw',run.stdout),
        'protected_publications':0,'production_role_starts':0,'formal_native_starts':0,'formal_native_remaining':1,
        'formal_R8_approved':None,'qualified_for_dispatch':False})


if __name__=='__main__':
    main()
