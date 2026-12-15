"""Use an ordinary inert driver to verify the compact bootstrap entry."""

import ast
import ctypes as ct
from ctypes import wintypes as wt
from hashlib import sha256
import json
import msvcrt
import os
from pathlib import Path
import subprocess
import sys


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
V623=BASE/'G2_V623_NATIVE_MANAGER_R7_RETENTION_V1'
V624=BASE/'G2_V624_NATIVE_BOOTSTRAP_BY_REFERENCE_V1'
PLAN=BASE/'G2_V592_V590_MANAGEMENT_ADMISSION_BINDER_V1'/'inputs.bound.v1.json'
TOY=b"assert len(CAPSULE['runtime_sources']) == 167\nprint('ORDINARY_DRIVER_RAN_AFTER_RECONSTRUCTION')\n"


def need(condition,issue):
    if not condition:
        raise ValueError(issue)


def ref(path,raw):
    return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}


def pinned(path,expected):
    raw=path.read_bytes()
    need(sha256(raw).hexdigest()==expected,f'V625_PIN_CHANGED:{path.name}')
    return raw


def save(path,raw):
    with path.open('xb') as f:
        need(f.write(raw)==len(raw),'V625_SHORT_WRITE')
    return ref(path,raw)


def json_wire(value):
    return (json.dumps(value,ensure_ascii=True,separators=(',',':'),allow_nan=False)+'\n').encode('ascii')


def stage(raw,helper,loader):
    text=raw.decode('utf-8')
    line='\r\n' if '\r\n' in text else '\n'
    def edit(old,new):
        old=old.replace('\n',line)
        need(text.count(old)==1,f'V625_MANAGER_SITE:{old[:74]}')
        return text.replace(old,new.replace('\n',line),1)
    marker='def main():'
    text=edit(marker,'BOOT_RECIPE_LOADER='+repr(loader.decode('utf-8'))+'\n\n\n'
              +helper.decode('utf-8').rstrip()+'\n\n\n'+marker)
    start=text.index("        driver=exact(Path(plan['driver']['path'])")
    end=text.index('        stdin=held.enter_context',start)
    text=text[:start]+'''        wire,recipe,boot_originals,boot_facts=prepare_bootstrap_recipe(held,ordinary,capsule)
        bootstrap_ref=record(DIRECTORY/'bootstrap.frame.metadata.json',{'expanded':recipe['expanded'],
            'recipe_bytes':len(wire),'recipe_sha256':sha256(wire).hexdigest(),'driver':plan['driver'],
            'originals':list(boot_facts),'formal_native_starts':0})
        frame_path=DIRECTORY/'observer.bootstrap.recipe.json'
        persist_manager_file(frame_path,wire)
'''.replace('\n',line)+text[end:]
    start=text.index('        loader=("import sys,_sha2;b=sys.stdin.buffer.read(')
    end=text.index('        created=True',start)
    text=text[:start]+'''        arguments=('-I','-S','-B','-u','-X','utf8','-c',BOOT_RECIPE_LOADER,
                   str(len(wire)),sha256(wire).hexdigest(),*(str(item.value) for item in boot_originals))
        p,thread,pid=api.create_process(PYTHON,arguments,[*launch_copies,*boot_originals],stdin,stdout_writer,
                                        stderr_writer,appcontainer=False)
'''.replace('\n',line)+text[end:]
    text=edit('        result[\'observer_birth\']=birth\n        for h in launch_copies:h.close()',
              '        result[\'observer_birth\']=birth\n'
              '        for original in boot_originals:\n'
              '            api.budget.charge("clear_bootstrap_parent_inheritance")\n'
              '            api.win(api.SetHandleInformation(original.value,1,0),"clear bootstrap parent inheritance")\n'
              '        for h in launch_copies:h.close()')
    text=edit("        result['observer_result']={'path':str(DIRECTORY/'observer.result.json'),**child_info,'sha256':sha256(child_bytes).hexdigest()}\n"
              "        recheck_runtime_sources(source_rows, parent_rows, codec_rows, ordinary)",
              "        result['observer_result']={'path':str(DIRECTORY/'observer.result.json'),**child_info,'sha256':sha256(child_bytes).hexdigest()}\n"
              "        for original,before in zip(boot_originals,boot_facts,strict=True):api.source_end_identity(original,before)\n"
              "        recheck_runtime_sources(source_rows, parent_rows, codec_rows, ordinary)")
    need('observer.bootstrap.dat' not in text and 'frame=(\'CAPSULE = \'' not in text,'V625_OLD_FULL_FRAME_RETAINED')
    return text.encode('utf-8')


def probe_helpers():
    origin=V624/'ordinary_round_trip.py'
    raw=pinned(origin,'01091a956014bf2b98fb98e7146a2056930409e46fff811ef5beb11de0553ef4')
    tree=ast.parse(raw)
    names={'need','bind_api','file_id','frame_fields','prefix'}
    chosen=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in names]
    need(len(chosen)==len(names),'V625_PINNED_PROBE_HELPERS')
    env={'ct':ct,'wt':wt,'msvcrt':msvcrt,'json':json,
         'KERNEL':ct.WinDLL(r'C:\Windows\System32\kernel32.dll',use_last_error=True)}
    exec(compile(ast.Module(body=chosen,type_ignores=[]),'<v625-pinned-probe-functions>','exec'),env)
    return env,ref(origin,raw)


def launch(loader,wire,plan,driver,lane,expected,needle):
    recipe_path=HERE/(lane+'.recipe.json')
    recipe_ref=save(recipe_path,wire)
    originals=[msvcrt.get_osfhandle(stream.fileno()) for stream in (plan,driver)]
    info=subprocess.STARTUPINFO(lpAttributeList={'handle_list':originals})
    old=[os.get_handle_inheritable(handle) for handle in originals]
    for reader in (plan,driver):
        reader.seek(0)
    try:
        for handle in originals:
            os.set_handle_inheritable(handle,True)
        with recipe_path.open('rb',buffering=0) as recipe_file:
            process=subprocess.Popen([sys.executable,'-I','-S','-B','-u','-X','utf8','-c',
                                      loader.decode('utf-8'),str(len(wire)),recipe_ref['sha256'],
                                      *(str(handle) for handle in originals)],cwd=HERE,stdin=recipe_file,
                                     stdout=subprocess.PIPE,stderr=subprocess.PIPE,close_fds=True,startupinfo=info,
                                     creationflags=subprocess.CREATE_NO_WINDOW)
    finally:
        for handle,flag in zip(originals,old,strict=True):
            os.set_handle_inheritable(handle,flag)
    with process:
        out,err=process.communicate()
        K=ct.WinDLL(r'C:\Windows\System32\kernel32.dll',use_last_error=True)
        query=K.GetProcessTimes
        query.argtypes=[wt.HANDLE]+[ct.POINTER(wt.FILETIME)]*4
        query.restype=wt.BOOL
        pid=K.GetProcessId
        pid.argtypes=[wt.HANDLE]
        pid.restype=wt.DWORD
        handle=int(process._handle)
        values=[wt.FILETIME() for _ in range(4)]
        same=query(handle,*(ct.byref(v) for v in values)) and pid(handle)==process.pid
        created,exited=(v.dwHighDateTime*(1<<32)+v.dwLowDateTime for v in values[:2])
        code=process.returncode
    result={'pid':process.pid,'created':str(created),'exited':str(exited),'exit':code,'same_original':bool(same),
            'recipe':recipe_ref,'stdout':save(HERE/(lane+'.stdout.raw'),out),
            'stderr':save(HERE/(lane+'.stderr.raw'),err),'stdout_EOF':True,'stderr_EOF':True}
    need(same and 0<created<exited and code==expected,'V625_FIXTURE_ORIGINAL_EXIT:'+lane)
    if not expected:
        need(out in (needle,needle.replace(b'\r\n',b'\n')) and not err,'V625_EXPECTED_TOY_DRIVER_ONLY')
    else:
        need(not out and needle in err and b'ORDINARY_DRIVER_RAN' not in err,'V625_NEGATIVE_DRIVER_RAN')
    return result


def run(loader,plan_raw,helpers,toy,clone):
    file_id=helpers['file_id']
    prefix=helpers['prefix']
    dynamic={'directory':str(HERE),'private_sddl':'fixture_scope',
             'contract_ref':{'scope':'ordinary'},'ack_read_handle':'200',
             'shared_deadline':{'--work-until':'124000','--tail-until':'134000'}}
    expanded=prefix(plan_raw,dynamic)+TOY
    with PLAN.open('rb',buffering=0) as plan,toy.open('rb',buffering=0) as driver:
        first,second=file_id(plan),file_id(driver)
        recipe={'schema':'g2-v625-observer-bootstrap-source-recipe/1',
                'plan':{'bytes':len(plan_raw),'sha256':sha256(plan_raw).hexdigest(),'identity':first},
                'driver':{'bytes':len(TOY),'sha256':sha256(TOY).hexdigest(),'identity':second},
                'expanded':{'bytes':len(expanded),'sha256':sha256(expanded).hexdigest()},'dynamic':dynamic}
        wire=json_wire(recipe)
        healthy=launch(loader,wire,plan,driver,'same_original_ok',0,b'ORDINARY_DRIVER_RAN_AFTER_RECONSTRUCTION\r\n')
        bad_hash=recipe|{'driver':recipe['driver']|{'sha256':'0'*64}}
        source_bad=launch(loader,json_wire(bad_hash),plan,driver,'source_digest_refused',1,b'BOOT_RECIPE_SOURCE_DIGEST')
        bad_expanded=recipe|{'expanded':recipe['expanded']|{'sha256':'0'*64}}
        expanded_bad=launch(loader,json_wire(bad_expanded),plan,driver,'expanded_digest_refused',1,b'BOOT_RECIPE_EXPANDED_DIGEST')
        with clone.open('rb',buffering=0) as other:
            need(file_id(other)!=second and clone.read_bytes()==TOY,'V625_SAME_BYTES_DIFFERENT_ID_CONTROL')
            identity_bad=launch(loader,wire,plan,other,'wrong_object_refused',1,b'BOOT_RECIPE_ORIGINAL_FILE_ID')
        need(file_id(plan)==first and file_id(driver)==second,'V625_PARENT_ORIGINALS_CHANGED')
    return {'valid':healthy,'wrong_source_digest':source_bad,'wrong_expanded_digest':expanded_bad,'wrong_original':identity_bad,
            'toy_ordinary_execution_count':1,'recipe_bytes':len(wire),'expanded_bytes':len(expanded),
            'child_explicit_read_requests':len(wire)+1+len(plan_raw)+1+len(TOY)+1}


def main():
    intent=HERE/'probe.intent.json'
    need(not intent.exists(),'V625_FIXTURE_ONE_ATTEMPT')
    manager=V623/'management_host.clock_candidate_v623.py'
    original=pinned(manager,'4ad9d2c4ba7eb65904fc68fcac980d875f21259257a1df214ba0a15db1e0a985')
    loader=HERE/'bootstrap_loader.py.txt'
    raw=loader.read_bytes()
    helper=HERE/'manager_bootstrap_writer.py.txt'
    source=stage(original,helper.read_bytes(),raw)
    compile(source,'<v625-staged-manager>','exec')
    compile(raw,'<v625-exact-command-body>','exec')
    helpers,source_ref=probe_helpers()
    plan=pinned(PLAN,'f4467419dadcb44451f2440f62ec1822d3b3ce3d9c6a1e43685eda1c8a4f784f')
    toy=HERE/'ordinary_driver.py.txt'
    clone=HERE/'ordinary_driver_same_bytes_other_id.py.txt'
    save(toy,TOY)
    save(clone,TOY)
    save(intent,json_wire({'scope':'ordinary inert driver only','max_ordinary_children':4,'formal_roles':0}))
    observed=run(raw,plan,helpers,toy,clone)
    output=HERE/'management_host.clock_candidate_v625.py'
    result={'schema':'g2-v625-manager-bootstrap-recipe-entry/1','state':'ORDINARY_EXACT_LOADER_EXECUTION_AND_REFUSALS_VERIFIED',
            'predecessor':ref(manager,original),'manager_candidate':save(output,source),
            'compact_loader':ref(loader,raw),'exact_fixture_source_helpers':source_ref,
            'controls':observed,'new_manager_retained_source_handles_condition':2,
            'formal_startup_sources_approved':False,'qualified_for_dispatch':False,
            'protected_writes':0,'formal_native_starts':0,'formal_native_remaining':1}
    path=HERE/'compact_bootstrap.actual.json'
    save(path,(json.dumps(result,indent=2,ensure_ascii=False)+'\n').encode('utf-8'))
    print(json.dumps({'state':result['state'],'positive_and_negative_processes':4,
                      'recipe_bytes':observed['recipe_bytes'],'expanded_bytes':observed['expanded_bytes']}))


if __name__=='__main__':
    main()
