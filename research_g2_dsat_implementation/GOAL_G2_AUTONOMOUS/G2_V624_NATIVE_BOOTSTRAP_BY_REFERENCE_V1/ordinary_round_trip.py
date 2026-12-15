"""Reconstruct the bootstrap bytes from inherited read-only source objects."""

from contextlib import ExitStack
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
PLAN=BASE/'G2_V592_V590_MANAGEMENT_ADMISSION_BINDER_V1'/'inputs.bound.v1.json'
DRIVER=BASE/'G2_V622_NATIVE_OBSERVER_R7_SHARED_RECORDS_V1'/'observer_driver.source.v622.py'
PLAN_SHA='f4467419dadcb44451f2440f62ec1822d3b3ce3d9c6a1e43685eda1c8a4f784f'
DRIVER_SHA='1f3a1d786f303529cdaab1788715e44332c45b18a21616d838ff4ae3877a274a'
RECIPE_MAX=4096
KERNEL=ct.WinDLL(r'C:\Windows\System32\kernel32.dll',use_last_error=True)


def need(condition,issue):
    if not condition:
        raise ValueError(issue)


def digest(raw):
    return sha256(raw).hexdigest()


def bind_api(name,args,result):
    f=getattr(KERNEL,name)
    f.argtypes,f.restype=args,result
    return f


def file_id(stream):
    query=bind_api('GetFileInformationByHandleEx',[wt.HANDLE,ct.c_int,ct.c_void_p,wt.DWORD],wt.BOOL)
    data=(ct.c_ubyte*24)()
    handle=msvcrt.get_osfhandle(stream.fileno())
    need(query(handle,18,ct.byref(data),len(data)),'V624_FILE_ID_QUERY')
    raw=bytes(data)
    return f'{int.from_bytes(raw[:8],"little"):016x}'+raw[8:].hex()


def payload_ref(path,raw):
    return {'path':str(path),'bytes':len(raw),'sha256':digest(raw)}


def store(path,raw):
    with path.open('xb') as stream:
        need(stream.write(raw)==len(raw),'V624_FIXTURE_WRITE')
    return payload_ref(path,raw)


def json_blob(value):
    return (json.dumps(value,ensure_ascii=True,separators=(',',':'),allow_nan=False)+'\n').encode('ascii')


def read_source(stream,source):
    before=file_id(stream)
    need(before==source['identity'],'V624_INHERITED_SOURCE_FILE_ID')
    width=source['bytes']
    need(type(width) is int and 0<width<=131072,'V624_SOURCE_LENGTH_SCOPE')
    body=stream.read(width+1)
    need(len(body)==width and digest(body)==source['sha256'],'V624_INHERITED_SOURCE_BYTES')
    need(file_id(stream)==before,'V624_INHERITED_SOURCE_CHANGED')
    return body


def frame_fields(plan_bytes,dynamic):
    data=json.loads(plan_bytes)
    need(data['runtime_source_count']==167 and len(data['runtime_sources'])==167,'V624_RUNTIME_SOURCE_SET')
    return {'directory':dynamic['directory'],'private_sddl':dynamic['private_sddl'],
            'source_records':data['observer_source_records'],'runtime_sources':data['runtime_sources'],
            'contract_ref':dynamic['contract_ref'],'ack_read_handle':dynamic['ack_read_handle'],
            'shared_deadline':dynamic['shared_deadline']}


def prefix(plan,dynamic):
    return ('CAPSULE = '+repr(frame_fields(plan,dynamic))+'\n').encode('utf-8')


def child(para):
    recipe_path,recipe_want,plan_handle,driver_handle=para
    with ExitStack() as sources:
        plan=sources.enter_context(os.fdopen(msvcrt.open_osfhandle(int(plan_handle),os.O_RDONLY|os.O_BINARY),'rb',buffering=0))
        driver=sources.enter_context(os.fdopen(msvcrt.open_osfhandle(int(driver_handle),os.O_RDONLY|os.O_BINARY),'rb',buffering=0))
        with Path(recipe_path).open('rb',buffering=0) as recipe_stream:
            raw=recipe_stream.read(RECIPE_MAX+1)
        need(len(raw)<=RECIPE_MAX and digest(raw)==recipe_want,'V624_RECIPE_WIRE')
        document=json.loads(raw)
        need(document['schema']=='g2-v624-bootstrap-source-recipe/1','V624_RECIPE_SCHEMA')
        try:
            plan_bytes=read_source(plan,document['plan'])
            driver_bytes=read_source(driver,document['driver'])
            header=prefix(plan_bytes,document['dynamic'])
            result=sha256(header)
            result.update(driver_bytes)
            width=len(header)+len(driver_bytes)
            need({'bytes':width,'sha256':result.hexdigest()}==document['expanded'],'V624_EXPANDED_BYTES')
        except ValueError as error:
            print(json.dumps({'state':'REFUSED_BEFORE_EXECUTION','issue':str(error),'role_starts':0}))
            return 2
        print(json.dumps({'state':'EXACT_BOOTSTRAP_BYTES_RECONSTRUCTED','size':width,'sha256':result.hexdigest(),
                          'plan_id':document['plan']['identity'],'driver_id':document['driver']['identity'],
                          'body_read_requested':RECIPE_MAX+1+len(plan_bytes)+1+len(driver_bytes)+1,
                          'role_starts':0}))
        return 0


def launch(plan,driver,path,recipe_bytes,label,expected):
    handles=[msvcrt.get_osfhandle(f.fileno()) for f in (plan,driver)]
    for stream in (plan,driver):
        stream.seek(0)
    info=subprocess.STARTUPINFO(lpAttributeList={'handle_list':handles})
    exe=sys.executable
    argv=[exe,'-I','-S','-B','-u','-X','utf8',str(Path(__file__).resolve()),
          '--ordinary-child',str(path),digest(recipe_bytes),*(str(h) for h in handles)]
    old=[os.get_handle_inheritable(h) for h in handles]
    try:
        for handle in handles:
            os.set_handle_inheritable(handle,True)
        process=subprocess.Popen(argv,cwd=HERE,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                                 startupinfo=info,close_fds=True,creationflags=subprocess.CREATE_NO_WINDOW)
    finally:
        for handle,inherited in zip(handles,old,strict=True):
            os.set_handle_inheritable(handle,inherited)
    with process:
        out,err=process.communicate()
        h=int(process._handle)
        get_pid=bind_api('GetProcessId',[wt.HANDLE],wt.DWORD)
        query=bind_api('GetProcessTimes',[wt.HANDLE]+[ct.POINTER(wt.FILETIME)]*4,wt.BOOL)
        fields=[wt.FILETIME() for _ in range(4)]
        same=query(h,*(ct.byref(f) for f in fields)) and get_pid(h)==process.pid
        born,ended=(f.dwHighDateTime*(1<<32)+f.dwLowDateTime for f in fields[:2])
        code=process.returncode
    a=store(HERE/(label+'.stdout.raw'),out)
    b=store(HERE/(label+'.stderr.raw'),err)
    terminal={'pid':process.pid,'created':str(born),'exited':str(ended),'same_original_handle':bool(same),
              'exit_code':code,'stdout':a,'stderr':b,'stdout_EOF':True,'stderr_EOF':True}
    store(HERE/(label+'.terminal.json'),json_blob(terminal))
    need(same and 0<born<ended and code==expected and not err,'V624_ORDINARY_ORIGINAL_EXIT')
    return json.loads(out),terminal


def original(stream,path,digest_expected):
    begin=file_id(stream)
    raw=stream.read(131073)
    need(len(raw)<=131072 and digest(raw)==digest_expected and file_id(stream)==begin,'V624_OLD_SOURCE_BYTES')
    return raw,{'bytes':len(raw),'sha256':digest_expected,'identity':begin}


def main():
    intent=HERE/'fixture.intent.json'
    need(not intent.exists(),'V624_ORDINARY_SLOT_USED')
    recipe_path=HERE/'bootstrap.recipe.json'
    identity_clone=HERE/'identity_negative_driver_copy.py.txt'
    with PLAN.open('rb',buffering=0) as plan,DRIVER.open('rb',buffering=0) as driver:
        plan_raw,plan_ref=original(plan,PLAN,PLAN_SHA)
        body,driver_ref=original(driver,DRIVER,DRIVER_SHA)
        dynamic={'directory':str(HERE/'ordinary-recipe-model'),'private_sddl':'fixture_only',
                 'contract_ref':{'scope':'ordinary control only','path':str(HERE/'ordinary-contract.json')},
                 'ack_read_handle':'1892','shared_deadline':{'--work-until':'350443178745400','--tail-until':'350473178745400'}}
        expanded=prefix(plan_raw,dynamic)+body
        request={'schema':'g2-v624-bootstrap-source-recipe/1','plan':plan_ref,'driver':driver_ref,'dynamic':dynamic,
                 'expanded':{'bytes':len(expanded),'sha256':digest(expanded)}}
        compact=json_blob(request)
        need(len(compact)<4096,'V624_COMPACT_METER')
        recipe=store(recipe_path,compact)
        clone_ref=store(identity_clone,body)
        store(intent,json_blob({'maximum_ordinary_children':2,'formal_roles':0,'recipe':recipe}))
        good,check_good=launch(plan,driver,recipe_path,compact,'same_original',0)
        with identity_clone.open('rb',buffering=0) as clone:
            rejected_id=file_id(clone)
            need(rejected_id!=driver_ref['identity'] and clone_ref['sha256']==driver_ref['sha256'],
                 'V624_NEGATIVE_OBJECT_MUST_DIFFER_AT_SAME_BYTES')
            bad,check_bad=launch(plan,clone,recipe_path,compact,'same_bytes_different_object',2)
        need(good['state']=='EXACT_BOOTSTRAP_BYTES_RECONSTRUCTED' and good['sha256']==digest(expanded) and
             good['size']==len(expanded) and bad['issue']=='V624_INHERITED_SOURCE_FILE_ID','V624_CROSS_PROCESS_JOIN')
        need(file_id(plan)==plan_ref['identity'] and file_id(driver)==driver_ref['identity'],'V624_PARENT_SOURCE_PINS_CHANGED')
    out={'schema':'g2-v624-bootstrap-by-reference-control/1','state':'ORDINARY_INHERITED_SOURCES_RECONSTRUCT_SAME_BOOTSTRAP_BYTES',
         'recipe':recipe,'plan':{**payload_ref(PLAN,plan_raw),'file_id':plan_ref['identity']},
         'driver':{**payload_ref(DRIVER,body),'file_id':driver_ref['identity']},
         'original_frame_reconstructed_without_persisting_expanded_copy':request['expanded'],
         'additional_fixture_only_wrong_ID_copy':{**clone_ref,'wrong_file_id':rejected_id},
         'positive':good,'positive_terminal':check_good,'refusal':bad,'refusal_terminal':check_bad,
         'conditional_retained_bytes_saved':len(expanded)-len(compact),
         'explicit_positive_child_read_request_difference_vs_full_frame':good['body_read_requested']-(len(expanded)+1),
         'scope':'One ordinary fixture. New retained-byte arithmetic applies only when the original two objects are already charged within the accepted contract.',
         'formal_native_starts':0,'formal_native_remaining':1,'formal_source_credit':0,
         'protected_writes':0,'ordinary_children':2,'actual_formal_bootstrap_bound':False}
    target=HERE/'by_reference.actual.json'
    store(target,(json.dumps(out,ensure_ascii=False,indent=2)+'\n').encode('utf-8'))
    print(json.dumps({'state':out['state'],'expanded_bytes':len(expanded),'recipe_bytes':len(compact),
                      'conditional_retention_difference':out['conditional_retained_bytes_saved'],
                      'explicit_child_read_difference':out['explicit_positive_child_read_request_difference_vs_full_frame']}))
    return 0


if __name__=='__main__':
    raise SystemExit(child(sys.argv[2:]) if sys.argv[1:2]==['--ordinary-child'] else main())
