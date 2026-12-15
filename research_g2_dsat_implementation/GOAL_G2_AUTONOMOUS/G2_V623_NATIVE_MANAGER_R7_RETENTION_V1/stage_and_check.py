"""Stage the manager's R7 writer and price the required bootstrap frame."""

import ast
from hashlib import sha256
import json
import os
from pathlib import Path
import threading


HERE=Path(__file__).resolve().parent
BASE=HERE.parent
V610=BASE/'G2_V610_R8_POST_COMMIT_WINDOW_V1'
V622=BASE/'G2_V622_NATIVE_OBSERVER_R7_SHARED_RECORDS_V1'
V592=BASE/'G2_V592_V590_MANAGEMENT_ADMISSION_BINDER_V1'


def require(value,issue):
    if not value:
        raise ValueError(issue)


def reference(path,raw):
    return {'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}


def pinned(path,digest):
    raw=path.read_bytes()
    require(sha256(raw).hexdigest()==digest,f'V623_PIN_CHANGED:{path.name}')
    return raw


def create(path,raw):
    with path.open('xb') as stream:
        require(stream.write(raw)==len(raw),'V623_SHORT_WRITE')
    return reference(path,raw)


def stage(raw,helper):
    text=raw.decode('utf-8')
    new_line='\r\n' if '\r\n' in text else '\n'
    def edit(old,new):
        old=old.replace('\n',new_line)
        require(text.count(old)==1,f'V623_SOURCE_SITE:{old[:74]}')
        return text.replace(old,new.replace('\n',new_line),1)
    text=edit('def record(path,value,*,window_raw=None):',
              helper.decode('utf-8').rstrip()+'\n\n\n'
              +'def record(path,value,*,window_raw=None):')
    text=edit('    with api.open(path,0xc0020080,share=1,create=True,sddl=PRIVATE) as target:\n'
              '        identity=api.identity(target,path)\n'
              "        require(identity['bytes']==0,'MANAGEMENT_CREATE_NEW')\n"
              '        for at in range(0,len(raw),8192):api.write(target,raw[at:at+8192])\n'
              '        api.flush(target)',
              '    identity=persist_manager_file(path,raw,report_identity=True)')
    text=edit('def main():\n    require(plan[','def main():\n    global manager_retention\n    require(plan[')
    text=edit("    window_raw=sample_manager_clock_window(plan.get('r8_window_offsets_ms'))",
              "    manager_retention=ManagerRetention(api.budget.limits['R7']['retained_bytes'],\n"
              "                                       plan.get('r7_manager_unknown_reserve_bytes'))\n"
              "    window_raw=sample_manager_clock_window(plan.get('r8_window_offsets_ms'))")
    text=edit('        with api.open(frame_path,0xc0020080,share=1,create=True,sddl=PRIVATE) as output:\n'
              '            for at in range(0,len(frame),8192):api.write(output,frame[at:at+8192])\n'
              '            api.flush(output)',
              '        persist_manager_file(frame_path,frame)')
    text=edit('            with api.open(path,0xc0020080,create=True,sddl=PRIVATE,share=1) as target:\n'
              '                for at in range(0,len(raw),8192):api.write(target,raw[at:at+8192])\n'
              '                api.flush(target)',
              '            persist_manager_file(path,raw)')
    text=edit('                with api.open(target_path,0xc0020080,create=True,sddl=PRIVATE,share=1) as output:\n'
              '                    for at in range(0,len(raw),8192):api.write(output,raw[at:at+8192])\n'
              '                    api.flush(output)',
              '                persist_manager_file(target_path,raw)')
    return edit("    result['meter_snapshot_before_final_record']=api.budget.snapshot()",
                "    result['meter_snapshot_before_final_record']=api.budget.snapshot()\n"
                "    result['manager_R7_before_final_record']=manager_retention.snapshot()").encode('utf-8')


def functions(raw,home):
    t=ast.parse(raw)
    names={'require','record','persist_manager_file','ManagerRetention'}
    picked=[n for n in t.body if isinstance(n,(ast.ClassDef,ast.FunctionDef)) and n.name in names]
    require(len(picked)==len(names),'V623_EXACT_FIXTURE_DEFINITIONS')
    env={'json':json,'sha256':sha256,'threading':threading,'DIRECTORY':home,'PRIVATE':None}
    exec(compile(ast.Module(body=picked,type_ignores=[]),'<v623-current-exact-functions>','exec'),env)
    return env


class FileApi:
    def __init__(self,short=False):
        self.issued=0
        self.short=short

    def open(self,path,*args,**kwargs):
        self.issued+=1
        return path.open('xb',buffering=0)

    def identity(self,handle,path):
        st=os.fstat(handle.fileno())
        return {'bytes':st.st_size,'identity':str(st.st_ino)}

    def write(self,handle,raw):
        if self.short:
            require(handle.write(raw[:-1])==len(raw)-1,'FIXTURE_PARTIAL_PREFIX')
            raise OSError('V623_SHORT_FIXTURE')
        require(handle.write(raw)==len(raw),'FIXTURE_EXACT_WRITE')

    def flush(self,handle):
        os.fsync(handle.fileno())


def controls(env,home):
    home.mkdir()
    isolated=FileApi()
    env['api']=isolated
    payload={'status':'one record'}
    encoded=(json.dumps(payload,ensure_ascii=True,indent=2)+'\n').encode('ascii')
    unknown={'state':'UNKNOWN_RETAINED_NO_RETRY'}
    unknown_size=len((json.dumps(unknown,ensure_ascii=True,indent=2)+'\n').encode('ascii'))
    normal_size=6+len(encoded)
    meter=env['ManagerRetention'](normal_size+unknown_size,unknown_size)
    env['manager_retention']=meter
    raw=home/'observer.bootstrap.dat'
    env['persist_manager_file'](raw,b'abcdef')
    receipt=home/'management.create.intent.json'
    got=env['record'](receipt,payload)
    require(got['bytes']==len(encoded) and receipt.read_bytes()==encoded,'V623_RECORD_FULL_WIRE')
    try:
        env['persist_manager_file'](home/'too_large.raw',b'x')
    except ValueError as error:
        require(str(error)=='MANAGEMENT_R7_RETENTION_LIMIT' and isolated.issued==2 and not (home/'too_large.raw').exists(),
                'V623_NORMAL_OVERFLOW_BEFORE_CREATE')
    else:
        raise ValueError('V623_NORMAL_OVERFLOW_ACCEPTED')
    sink=home/'management.unknown.json'
    env['record'](sink,unknown)
    require(sink.stat().st_size==unknown_size,'V623_RESERVED_FAILURE_WRITE')
    try:
        env['record'](sink,unknown)
    except ValueError as error:
        require(str(error)=='MANAGEMENT_R7_PATH_ONCE' and isolated.issued==3,'V623_KNOWN_FAILURE_SLOT_REUSE')
    else:
        raise ValueError('V623_FAILURE_SLOT_REUSED')
    env['api']=FileApi(short=True)
    short=env['ManagerRetention'](32,24)
    env['manager_retention']=short
    partial=home/'partial.raw'
    try:
        env['persist_manager_file'](partial,b'12345678')
    except OSError as error:
        require(str(error)=='V623_SHORT_FIXTURE' and partial.read_bytes()==b'1234567' and
                short.snapshot()['normal_reserved']==8,'V623_PARTIAL_RESERVE_LOST')
    else:
        raise ValueError('V623_PARTIAL_RETURN_PROMOTED')
    return {'normal_exact_bytes':normal_size,'whole_unknown_record_bytes':unknown_size,
            'overflow_before_create':True,'failure_slot_reuse_refused':True,'exact':meter.snapshot(),
            'partial':{'visible':7,'reserved':8}}


def frame_lower_bound(previous,old_plan,paired_driver,old_cold,space):
    rows=json.loads(old_plan)['runtime_sources']
    require(len(rows)==167,'V623_REQUIRED_RUNTIME_SOURCE_COUNT')
    fixed_columns=('sha256','identity')
    widths=[len(row[field].encode('ascii')) for row in rows for field in fixed_columns]
    require(widths==[64,48]*167,'V623_FIXED_SOURCE_TAG_WIDTH')
    old_driver=json.loads(old_plan)['driver']
    old_body=pinned(Path(old_driver['path']),old_driver['sha256'])
    require(len(old_body)==old_driver['bytes']==19863,'V623_OLDER_DRIVER_LENGTH')
    require(b"'runtime_sources':plan['runtime_sources']" in previous and
            b"repr(capsule)+'\\n').encode('utf-8')+driver" in previous,'V623_CURRENT_FRAME_HAS_BOTH_SOURCES')
    fixed_bytes=sum(widths)
    older= len(old_body)+fixed_bytes
    successive=len(paired_driver)+fixed_bytes
    observed=json.loads(old_cold)['cold']['frame_bytes']
    return {'required_source_tag_ascii_bytes':fixed_bytes,'V610_driver_bytes':len(old_body),
            'V622_driver_bytes':len(paired_driver),'minimum_frame_on_V610_driver_path':older,
            'minimum_with_V622_driver':successive,'historic_V600_actual_ordinary_frame_bytes':observed,
            'V622_BH_conditional_remaining_before_unpriced':space,'V610_minimum_gap_if_same_domain':max(0,older-space),
            'V622_minimum_gap_if_same_domain':max(0,successive-space),
            'scope':'Arithmetic lower bound if the manager frame is retained in the same B-H domain. Paths, JSON overhead and other records are excluded.'}


def main():
    v610=V610/'build_chain.actual.json'
    current=pinned(v610,'871709904c8a7c3aec1b3bd195bcf0d800523e82c4637c0d7e93cc2803bbe113')
    prev=json.loads(current)['disabled_manager']
    raw=pinned(Path(prev['path']),prev['sha256'])
    v622=V622/'shared_retention.actual.json'
    observer=pinned(v622,'e74720f31e6ee94496eed120795b547086867df5576f04df4e2e7017b6b5dab3')
    driver=json.loads(observer)['driver']
    driver_raw=pinned(Path(driver['path']),driver['sha256'])
    inputs=V592/'inputs.bound.v1.json'
    plan=pinned(inputs,'f4467419dadcb44451f2440f62ec1822d3b3ce3d9c6a1e43685eda1c8a4f784f')
    cold=BASE/'G2_V600_V591_PUBLICATION_AND_ACTUAL_BINDING_V1'/'managed_cold_binding.actual.json'
    cold_raw=pinned(cold,'ad285f4b1c9e5f56eb5b73e96ef2f1220633dcd87bdeb0cd50f93d067af10d39')
    bh_path=BASE/'G2_V622_PARTIAL_ACCEPTANCE_V1.json'
    bh_raw=bh_path.read_bytes()
    remaining=json.loads(bh_raw)['illustrative_BH_remains_before_unpriced_costs']
    lows=frame_lower_bound(raw,plan,driver_raw,cold_raw,remaining)
    require(lows['V610_minimum_gap_if_same_domain']==16099 and
            lows['V622_minimum_gap_if_same_domain']==16485,'V623_BOUND_NUMBERS')
    helper=HERE/'manager_retained_writer.py.txt'
    helper_raw=helper.read_bytes()
    created=stage(raw,helper_raw)
    output=HERE/'management_host.clock_candidate_v623.py'
    compile(created,str(output),'exec')
    home=HERE/'fixtures'
    tests=controls(functions(created,home),home)
    result={'schema':'g2-v623-manager-R7-writer-and-bootstrap-floor/1','state':'MANAGER_R7_WRITER_ORDINARY_CONTROLS_PASS',
            'V610':reference(v610,current),'original_manager':prev,'V622':reference(v622,observer),
            'candidate':create(output,created),'current_frame_source_records':reference(inputs,plan),
            'prior_V600_frame':reference(cold,cold_raw),'prior_conditional_BH':reference(bh_path,bh_raw),
            'controls':tests,'frame_lower_bound':lows,'actual_R7_approved':None,
            'whole_BH_complete':False,'protected_writes':0,'formal_role_starts':0,'formal_native_remaining':1}
    create(HERE/'manager_retention.actual.json',(json.dumps(result,indent=2,ensure_ascii=False)+'\n').encode())
    print(json.dumps({'state':result['state'],'frame_lower_bound':lows,'ordinary_controls':tests}))


if __name__=='__main__':
    main()
