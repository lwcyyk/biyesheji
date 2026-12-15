"""Consume the explicit one-start authorization after a current offline gate."""
from pathlib import Path
from datetime import datetime,timezone
import ast
import base64
import hashlib
import json
import os
import subprocess
import time
from BASELINE_AND_INPUTS import E,RUNTIME,read,save,record

def main():
    assert not(E/'SINGLE_START_CLAIM.json').exists()
    assert not(E/'EARLY_STOP.json').exists()
    identity=read(E/'DISTRO_IDENTITY.json')
    assert identity['previous_identity_match'] is True
    catalog=read(E/'STARTUP_OFFLINE_CATALOG.json');assert catalog['complete'] is True
    entries=catalog['items']
    enabled=[r for r in entries if '.wants\\' in r['Path'] or '.requires\\' in r['Path']]
    enabled_dcl=[r for r in enabled if 'dcl' in (r['Path']+' '+r.get('Symbolic Link','')).lower()]
    assert not enabled_dcl
    offline=read(E/'OFFLINE_QUERY_REGISTER.json')['queries'];byid={r['id']:r for r in offline}
    def data(key):
        r=byid[key];assert r['exit_code']==0 and r['limit'] is None and r['VHD_metadata_unchanged']
        return Path(r['streams']['stdout']['path']).read_bytes()
    conf=data('H11_GUEST_WSL_CONF').decode('utf-8')
    assert 'systemd=true' in conf and 'default=root' in conf
    assert not any(line.strip().startswith('command=') for line in conf.splitlines())
    legacy=data('H13_LEGACY_DCL_UNIT').decode()
    assert '[Install]' not in legacy and 'Restart=no' in legacy
    unit_text=data('H14_UNIT_DEFINITIONS').decode('utf-8')
    assert not any('dcl' in line.lower() for line in unit_text.splitlines()
        if line.strip().startswith(('Wants=','Requires=','BindsTo=','OnFailure=','OnSuccess=')))
    hooks=data('H15_BOOT_HOOKS').lower()
    assert b'dcl-r6' not in hooks and b'run_batch.py' not in hooks and b'boot_continuity.py' not in hooks
    runtime_check=read(E/'OFFLINE_RUNTIME_HASH_CHECK.json')
    assert runtime_check['complete'] is True and runtime_check['all_observed_match'] is True
    default=next(r for r in entries if r['Path']==r'usr\lib\systemd\system\default.target')
    assert default['Symbolic Link']=='graphical.target'
    save('STARTUP_GATE.json',{'status':'PASS_CURRENT_OFFLINE_SCOPE','distro_identity':'MATCHED',
        'guest_wsl_conf':'systemd=true/default=root, no boot command',
        'default_target':'graphical.target via vendor default symlink','DCL_enabled_links':enabled_dcl,
        'legacy_DCL_service':'static, no Install, Restart=no; not linked into checked startup targets',
        'DCL_reverse_unit_dependencies_in_checked_definitions':[],
        'DCL_commands_in_checked_cron_SysV_cloud_hooks':[],
        'offline_startup_entries':len(entries),'offline_runtime_hashes_matched':len(runtime_check['checks']),
        'trusted_scope':'current stopped image and standard OS/systemd startup machinery; targeted configuration evidence, not arbitrary-Byzantine-OS proof',
        'first_offline_listing_incomplete':'H09 output cap retained as partial; not used for absence conclusions',
        'source_image_metadata_stable':True,'boot_authorization_received':True})
    source=E/'GUEST_READONLY_QUERIES.py';code=source.read_text(encoding='utf-8');ast.parse(code)
    contract=read(RUNTIME/'inputs/runtime_identity_contract.json')
    expected={'runtime_files':[{'path':r['path'],'sha256':r['sha256']} for r in
        contract['components']+[contract['python']]+contract['loader_configuration']],
        'source_hashes':read(RUNTIME/'inputs/static_manifest.json')['source_hashes']}
    stdin=('import json\nREAD1_EXPECTED=json.loads('+repr(json.dumps(expected))+')\n'+code).encode('utf-8')
    (E/'GUEST_STDIN_PROGRAM.txt').write_bytes(stdin)
    wsl=str(Path(os.environ['SystemRoot'])/'System32/wsl.exe')
    argv=[wsl,'--distribution','Ubuntu-24.04','--user','root','--exec','/usr/bin/python3.12','-I','-S','-B','-']
    claim={'schema':'DCL-READ1-SINGLE-START/1','authorization':'TASK_REQUEST sections1/4/14',
        'start_attempt_consumed':1,'maximum_start_attempts':1,'argv':argv,'stdin_sha256':hashlib.sha256(stdin).hexdigest(),
        'query_script':record(source),'expected_input':expected,'no_automatic_retry':True,
        'start_utc':datetime.now(timezone.utc).isoformat(),'purpose':'single distro activation/session for read-only queries'}
    (E/'SINGLE_START_CLAIM.json').write_text(json.dumps(claim,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    tick=time.perf_counter()
    p=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
        creationflags=subprocess.CREATE_NO_WINDOW)
    timed_out=False
    try:out,err=p.communicate(input=stdin,timeout=120)
    except subprocess.TimeoutExpired:
        timed_out=True;p.terminate();out,err=p.communicate(timeout=5)
    assert len(out)+len(err)<=8388608
    out_path=E/'GUEST_SESSION.stdout.raw';err_path=E/'GUEST_SESSION.stderr.raw'
    out_path.write_bytes(out);err_path.write_bytes(err)
    records=[];parse_errors=[]
    for i,line in enumerate(out.splitlines(),1):
        try:records.append(json.loads(line))
        except (UnicodeError,ValueError) as exc:parse_errors.append({'line':i,'error':type(exc).__name__})
    folder=E/'GUEST_COMMAND_RAW';folder.mkdir(parents=True,exist_ok=True)
    commands=[]
    for frame in records:
        if frame.get('kind')!='COMMAND':continue
        row=frame['data'];key='G'+str(frame['sequence']).zfill(3)
        for stream in ('stdout','stderr'):
            raw=base64.b64decode(row[stream+'_b64']);target=folder/(key+'.'+stream+'.raw');target.write_bytes(raw)
            assert hashlib.sha256(raw).hexdigest()==row[stream+'_sha256']
            row[stream+'_raw']=str(target)
        commands.append({'id':key,'identity':frame['identity'],'boot_id':frame['boot_id'],**row})
    save('GUEST_SESSION_RECORDS.json',{'records':records,'parse_errors':parse_errors})
    save('GUEST_COMMAND_REGISTER.json',{'commands':commands})
    boot_ids=sorted({r['boot_id'] for r in records if r.get('boot_id')})
    early=[r['data'] for r in records if r.get('kind')=='EARLY_STOP']
    complete=[r['data'] for r in records if r.get('kind')=='COMPLETE']
    save('GUEST_SESSION_EXIT.json',{'argv':argv,'Windows_client_PID':p.pid,'exit_code':p.returncode,
        'start_utc':claim['start_utc'],'end_utc':datetime.now(timezone.utc).isoformat(),
        'elapsed_seconds':time.perf_counter()-tick,'timed_out':timed_out,'stdout':record(out_path),'stderr':record(err_path),
        'boot_ids':boot_ids,'parse_errors':parse_errors,'early_stop':early,'complete':complete,
        'start_attempts':1,'Linux_exec_invocations':1,'DCL_business_runs':0,'formal_runs':0,
        'WSL_shutdown_restart_calls':0,'no_service_or_configuration_actions':True})
    print(json.dumps({'client_exit':p.returncode,'boot_ids':boot_ids,'frames':len(records),'commands':len(commands),
        'early_stop':early,'complete':bool(complete),'stderr':err.decode('utf-8',errors='replace')[:2000]},ensure_ascii=True))

if __name__=='__main__':main()
