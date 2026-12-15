"""Build the current unpublished deadline producer/consumer chain."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
PRIOR = BASE / 'G2_V607_R8_MANIFEST_DEADLINES_V1'
ORDER = ('S', 'ROOT', 'Entry', 'issuer')


def read_pin(path, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f'SOURCE_CHANGED:{path.name}')
    return raw


def edits(relative, text, replace):
    nl = '\r\n' if '\r\n' in text else '\n'
    def swap(old, new):
        return replace(text, old.replace('\n', nl), new.replace('\n', nl), relative)
    if relative == 'issuer/live_issuer.c':
        marker = 'static BOOL issuer_runtime_contract(const char *expected_sha)'
        text = swap(marker, '#include "../g2_issuer_clock_bound_v1.h"\n#include "../issuer_clock_admission.inc"\n\n' + marker)
        text = swap('    issuer_work_deadline=issuer_epoch+(double)work_ms/1000.0;\n'
                    '    issuer_end_deadline=issuer_epoch+(double)end_ms/1000.0;\n'
                    '    C.deadline=issuer_work_deadline;\n    return now()<issuer_work_deadline;',
                    '    return issuer_accept_clock_window(&contract,work_ms,end_ms,tail_ms);')
        text = swap('    issuer_epoch=C.deadline-30.0;', '    issuer_epoch=C.deadline-30.0;\n    C.start_qpc=C.last_qpc;')
        text = swap('    qualification=member(&plan,0,"qualification");',
                    '    if(!issuer_plan_clock_matches(&plan))return FALSE;\n    qualification=member(&plan,0,"qualification");')
        source = '       !issuer_record_sources(self_sha) ||\n       !CALL(O_SDDL,0,0,ConvertStringSecurityDescriptorToSecurityDescriptorW(\n           G2_ISSUER_PRIVATE_PIPES,1,&C.create_sd,NULL)) || !issuer_prepare_carriers())goto finish;'
        ready = '    prep.protected_image=prep.no_job=prep.private_process=prep.both_ready=TRUE;\n    if(!issuer_sources_end())goto finish;prep.terminal_sources=TRUE;\n    if(!issuer_prepare_entry_launch())goto finish;'
        text = swap(' || !issuer_parent_observer() ||\n' + source + '\n' + ready,
                    ' || !issuer_parent_observer())goto finish;')
        return swap('    if(!issuer_runtime_contract(contract_sha))goto finish;',
                    '    if(!issuer_runtime_contract(contract_sha) ||\n' + source + '\n' + ready)
    if relative == 'Entry/entry_candidate.c':
        return swap('        !entry_bind_manifest()||!entry_pin_ref(&admission.root,NULL,0))\n'
                    '        return fail("NATIVE_ENTRY_BOUND_FILES",C.last_error);',
                    '        !entry_bind_manifest())return fail("NATIVE_ENTRY_BOUND_FILES",C.last_error);\n'
                    '    if(dispatch && !serialized_same(&view,member(&view,0,"r8_qpc_window"),\n'
                    '                                    &C.mj,member(&C.mj,0,"r8_qpc_window")))\n'
                    '        return fail("ENTRY_PLAN_MANIFEST_CLOCK_WINDOW_MISMATCH",0);\n'
                    '    if(!entry_pin_ref(&admission.root,NULL,0))return fail("NATIVE_ENTRY_BOUND_FILES",C.last_error);')
    if relative == 'g2_native_live_observer_v607.py':
        marker = 'def owned_transition(function):'
        addition = (HERE / 'observer_clock_guard.py.txt').read_text(encoding='utf-8').rstrip() + '\n\n\n'
        text = swap(marker, addition + marker)
        marker = '        self.pins.append((pin,actual))\n    def archive_raw'
        text = swap(marker, '        self.pins.append((pin,actual))\n'
                    '        self.api.budget.charge("issuer_clock_win32_load_resolve_query",calls=3,read=8)\n'
                    '        kernel=ctypes.WinDLL(r"C:\\Windows\\System32\\kernel32.dll",use_last_error=True)\n'
                    '        frequency=ctypes.c_int64()\n'
                    '        query=kernel.QueryPerformanceFrequency\n'
                    '        query.argtypes=[ctypes.POINTER(ctypes.c_int64)];query.restype=wintypes.BOOL\n'
                    '        self.api.win(query(ctypes.byref(frequency)),"issuer clock frequency")\n'
                    '        return observer_clock_work_deadline(body.get("r8_qpc_window"),frequency.value,\n'
                    '                                            self.api.budget,self.sdk.moment_ns())\n'
                    '    def archive_raw')
        text = swap('        self.guard_contract()\n', '        issuer_work_ns=self.guard_contract()\n')
        return swap('        self.created=True\n        self.process,self.thread,pid=self.api.create_process(ISSUER,(',
                    '        require(self.sdk.moment_ns()<issuer_work_ns,"OBSERVER_ISSUER_WINDOW_EXPIRED_BEFORE_CREATE")\n'
                    '        self.created=True\n        self.process,self.thread,pid=self.api.create_process(ISSUER,(')
    return text


def observer_controls(source):
    import ast
    tree = ast.parse(source)
    functions = [node for node in tree.body if isinstance(node, ast.FunctionDef)
                 and node.name in ('require', 'observer_clock_work_deadline')]
    if len(functions) != 2:
        raise ValueError('OBSERVER_CLOCK_FIXTURE_EXACT_FUNCTIONS')
    env = {}
    exec(compile(ast.Module(body=functions, type_ignores=[]), '<current-observer-functions>', 'exec'), env)
    guard = env['observer_clock_work_deadline']
    sec = 1_000_000_000
    budget = SimpleNamespace(work_until_ns=620*sec, tail_until_ns=680*sec, limits={'R8':{'work_seconds':120}})
    window = {'schema':'g2-absolute-qpc-window/1','frequency_hz':100,'epoch_qpc':50000,
              'issuer_work_qpc':61000,'issuer_hard_qpc':66000,'outer_hard_qpc':68000}
    good = guard(window,100,budget,505*sec)
    if good != 610*sec:
        raise ValueError('OBSERVER_CLOCK_POSITIVE_FIXTURE')
    bad = [
        ('wrong_epoch', window | {'epoch_qpc':50001}, 100,505*sec),
        ('wrong_frequency', window,101,505*sec),
        ('already_expired', window,100,610*sec),
        ('tail_over_shared_end', window | {'outer_hard_qpc':68001},100,505*sec),
        ('issuer_encroaches_tail', window | {'issuer_hard_qpc':67500},100,505*sec),
    ]
    rows = {}
    for label, data, freq, now in bad:
        try:
            guard(data,freq,budget,now)
        except ValueError as error:
            rows[label] = str(error)
        else:
            raise ValueError(f'OBSERVER_ACCEPTED_BAD_CLOCK:{label}')
    return {'positive_work_until_ns':good,'refusals':rows}


def main():
    prior_path=PRIOR/'build_chain.actual.json'
    prior_raw=read_pin(prior_path,'a36808c18f377b4eea9a699a925f3c893979527a01c13c8f784999e92ae12265')
    prior=json.loads(prior_raw)
    helper_path=BASE/'G2_V590_NATIVE_P14_REBIND_BUILD_V1'/'build_chain.py'
    helper_raw=read_pin(helper_path,'14700854539b863aa7b890cc101cafe1df826c3b3ca060c7761c9edc61848f0d')
    helper={'__name__':'g2_build_functions','__file__':str(helper_path)}
    exec(compile(helper_raw,str(helper_path),'exec'),helper)
    one, width, create, record, ref, pinned=(helper[k] for k in
        ('swap_once','swap_define_number','create','record','ref','pinned'))
    builds={}
    native=prior['builds']
    old_names={r:Path(native[r]['binary']['path']).name for r in ORDER}
    old_names['Observer']=Path(prior['Observer']['path']).name
    new_names={r:one(name,'v607','v608',r) for r,name in old_names.items()}
    helper['NEW_NAMES']=new_names
    helper['SOURCE_DIRS']={r:Path(native[r]['source']['path']).parent for r in ORDER}
    helper['BUILD_FILES']=dict.fromkeys(ORDER,'build.actual.json')
    for role,directory in helper['SOURCE_DIRS'].items():
        if json.loads((directory/'build.actual.json').read_bytes())!=native[role]:
            raise ValueError(f'BUILD_ARGUMENTS_CHANGED:{role}')
    candidate=HERE/'CANDIDATE'
    candidate.mkdir()
    prior_rows=[r['candidate'] for r in prior['isolated_sources']]+list(prior['headers'].values())
    staged=[]
    new_sources={}
    for name in ('g2_issuer_clock_bound_v1.h','issuer_clock_admission.inc'):
        raw=(HERE/name).read_bytes()
        create(candidate/name,raw)
        new_sources[name]=ref(candidate/name,raw)

    def stage(row):
        relative=Path(row['path']).relative_to(PRIOR/'CANDIDATE')
        raw=pinned(row)
        text=edits(relative.as_posix(),raw.decode('utf-8'),one)
        for role,name in old_names.items():
            text=text.replace(name,new_names[role])
        if relative.as_posix() in ('ROOT/g2_s36_reference_v1.h','Entry/entry_candidate.c'):
            target,macro=('S','G2_FIXED_S_BYTES') if relative.parts[0]=='ROOT' else ('ROOT','G2_ROOT_BYTES')
            old,new=native[target]['binary'],builds[target]['binary']
            text=one(text,old['sha256'],new['sha256'],relative.name)
            text=width(text,macro,old['bytes'],new['bytes'])
        if relative.as_posix()=='issuer/issuer_role_images_v1.inc':
            for role in ('Entry','ROOT','S'):
                old,new=native[role]['binary'],builds[role]['binary']
                text=one(text,f'{old["bytes"]}ULL, "{old["sha256"]}"',f'{new["bytes"]}ULL, "{new["sha256"]}"',role)
        new_file=candidate/new_names['Observer'] if row==prior['Observer'] else candidate/relative
        new_file.parent.mkdir(exist_ok=True)
        successor=text.encode('utf-8')
        if row==prior['P'] and successor!=raw:
            raise ValueError('P_BYTES_CHANGED')
        create(new_file,successor)
        staged.append({'baseline':row,'candidate':ref(new_file,successor),'changed':successor!=raw})

    for row in prior_rows:
        if Path(row['path']).parent == PRIOR/'CANDIDATE':
            stage(row)
    for role in ORDER:
        for row in prior_rows:
            if Path(row['path']).parent == PRIOR/'CANDIDATE'/role:
                stage(row)
        source=candidate/role/Path(native[role]['source']['path']).name
        builds[role]=helper['build'](role,source)
    if len(staged)!=len(prior_rows):
        raise ValueError('STAGED_SOURCE_SET')
    observer=candidate/new_names['Observer']
    ordinary=observer_controls(observer.read_bytes())
    source=HERE/'issuer_clock_fixture.c'
    binary=source.with_suffix('.exe')
    previous_args=native['S']['args']
    args=[previous_args[0],'/nologo','/TC','/std:c11','/W4','/WX','/MT']
    args.extend(a for a in previous_args if a.startswith('/IC:'))
    args.extend(('/Fo'+str(source.with_suffix('.obj')),str(source),'/link'))
    args.extend(a for a in previous_args if a.startswith('/LIBPATH:'))
    args.append('/OUT:'+str(binary))
    compiled=subprocess.run(args,cwd=HERE,capture_output=True,timeout=45,check=False)
    create(HERE/'fixture.compiler.stdout.raw',compiled.stdout)
    create(HERE/'fixture.compiler.stderr.raw',compiled.stderr)
    compiled.check_returncode()
    run=subprocess.run([str(binary)],cwd=HERE,capture_output=True,timeout=8,check=False)
    create(HERE/'fixture.stdout.raw',run.stdout)
    create(HERE/'fixture.stderr.raw',run.stderr)
    run.check_returncode()
    native_fixture=json.loads(run.stdout)
    if native_fixture['cases']!=7 or not native_fixture['pass'] or run.stderr:
        raise ValueError('ISSUER_WINDOW_NATIVE_FIXTURE')
    p=candidate/Path(prior['P']['path']).name
    record(HERE/'build_chain.actual.json',{
        'schema':'g2-v608-issuer-clock-binding/1','state':'COMPILED_ISSUER_CONTROL_CLOCK_BINDING_UNPUBLISHED',
        'baseline':ref(prior_path,prior_raw),'scope':ref(HERE/'SCOPE.md',(HERE/'SCOPE.md').read_bytes()),
        'isolated_sources':staged,'added_sources':new_sources,'builds':builds,
        'P':ref(p,p.read_bytes()),'Observer':ref(observer,observer.read_bytes()),
        'observer_fixture':ordinary,'issuer_fixture':native_fixture,
        'fixture_stdout':ref(HERE/'fixture.stdout.raw',run.stdout),
        'formal_producer_qualified':False,'formal_R8_approved':None,'qualified_for_dispatch':False,
        'protected_publications':0,'formal_native_starts':0,'formal_native_remaining':1})


if __name__=='__main__':
    main()
