"""Check actual query provenance and conditional contract arithmetic; no query run."""
import ast
import hashlib
from pathlib import Path
import re
import json
from BASELINE_AND_INPUTS import E,OUT,PREVIOUS,read,sha,save

def main():
    listing=read(E/'REPORT_LIST.json')
    assert listing['count']==len(listing['required_reports'])==13
    assert all((OUT/n).is_file() for n in listing['required_reports']+listing['supplementary'])
    authorization=read(E/'AUTHORIZATION_SCOPE.json')
    assert authorization['controlled_Ubuntu2404_start_authorized_max']==1 and authorization['formal_model_execution'] is False
    gate=read(E/'STARTUP_GATE.json')
    assert gate['status']=='PASS_CURRENT_OFFLINE_SCOPE' and gate['DCL_enabled_links']==[]
    assert gate['offline_startup_entries']==190 and gate['offline_runtime_hashes_matched']==10
    catalog=read(E/'STARTUP_OFFLINE_CATALOG.json')
    assert catalog['complete'] is True
    for row in catalog['items']:
        if '.wants\\' in row['Path'] or '.requires\\' in row['Path']:
            assert 'dcl' not in (row['Path']+' '+row.get('Symbolic Link','')).lower()
    off=read(E/'OFFLINE_QUERY_REGISTER.json')['queries']
    assert len(off)==16
    toolhash={r['tool']['sha256'] for r in off};assert len(toolhash)==1
    for row in off:
        assert row['exit_code']==0 and row['limit'] is None and row['VHD_metadata_unchanged']
        if row['operation']=='read':assert '-so' in row['argv']
    runtime=read(E/'OFFLINE_RUNTIME_HASH_CHECK.json')
    assert runtime['complete'] and len(runtime['checks'])==10 and all(r['match'] for r in runtime['checks'])
    claim=read(E/'SINGLE_START_CLAIM.json');session=read(E/'GUEST_SESSION_EXIT.json')
    assert claim['start_attempt_consumed']==claim['maximum_start_attempts']==session['start_attempts']==1
    assert session['Linux_exec_invocations']==1 and session['exit_code']==0 and not session['timed_out']
    assert not session['early_stop'] and not session['parse_errors'] and len(session['complete'])==1
    assert len(session['boot_ids'])==1
    frames=read(E/'GUEST_SESSION_RECORDS.json')['records'];assert len(frames)==33
    assert [r['sequence'] for r in frames]==list(range(1,34))
    assert {r['boot_id'] for r in frames}==set(session['boot_ids'])
    kinds={r['kind']:r['data'] for r in frames if r['kind']!='COMMAND'}
    assert kinds['DCL_STARTUP_CHECK']=={'active_DCL_services':[],'DCL_processes':[]}
    assert len(kinds['RUNTIME_HASHES']['checks'])==10 and all(r['match'] for r in kinds['RUNTIME_HASHES']['checks'])
    assert len(kinds['SOURCE_HASHES']['checks'])==42 and all(r['match'] for r in kinds['SOURCE_HASHES']['checks'])
    assert kinds['COMPLETE']['DCL_imports']==kinds['COMPLETE']['models_executed']==kinds['COMPLETE']['Linux_file_writes']==0
    commands=read(E/'GUEST_COMMAND_REGISTER.json')['commands'];assert len(commands)==21
    allowed={'systemctl','findmnt','df','stat','cat','lsblk','dumpe2fs','tune2fs','quota'}
    for row in commands:
        name=Path(row['argv'][0]).name;assert name in allowed
        if name=='systemctl':assert row['argv'][1] in ('list-units','list-unit-files','show','--version')
        if name=='dumpe2fs':assert row['argv'][1]=='-h'
        if name=='tune2fs':assert row['argv'][1]=='-l'
        assert row['boot_id_start']==row['boot_id_end']==session['boot_ids'][0]
    manifest=read(E/'READONLY_COMMAND_MANIFEST.json')
    assert len(manifest['commands'])==manifest['all_registered_command_invocations']==49
    assert manifest['host_read_queries']==27 and manifest['guest_commands']==21 and manifest['single_start_outer_calls']==1
    for row in manifest['commands']:
        for stream in ('stdout','stderr'):assert sha(row[stream])==row[stream+'_sha256']
    assert sha(E/'GUEST_STDIN_PROGRAM.txt')==claim['stdin_sha256']
    fs=read(E/'FILESYSTEM_AND_QUOTA_FINDINGS.json')
    assert fs['root']['fstype']=='ext4' and fs['root']['source']=='/dev/sdd'
    v=fs['statvfs'];assert v['f_blocks']*v['f_frsize']==fs['df_total_bytes']==1081101176832
    assert v['f_bfree']==237899493 and v['f_bavail']==224473625 and v['f_ffree']==66617324
    assert fs['df_vs_statvfs_available_delta_bytes']==4096
    assert 13421772*4096==fs['reserved_data_bytes']==54975578112
    assert fs['quota_mount_flags_seen']==[] and fs['quota_superblock_feature_seen'] is False
    assert fs['quota_utility_installed'] is False and fs['reserved_B1_inodes'] is None
    paths=read(E/'KEY_PATH_FILESYSTEM_MAP.json');assert paths['guest_DCL_paths_same_device'] is True
    objects=read(E/'PRECREATED_OBJECT_ASSESSMENT.json')
    assert objects['close_object_status']=='PREALLOCATED_CLOSE_OBJECT_NOT_FOUND'
    assert objects['VHD_host_allocated_bytes_before_boot']==82377179136
    assert objects['VHD_virtual_size']==1099511627776 and objects['image_type']=='dynamic'
    ledger=next(r for r in objects['objects'] if r['path'].endswith('/visits.bin'))
    assert ledger['bytes']==24 and ledger['allocated_bytes']==4096
    stop=next(r for r in objects['objects'] if r['path'].endswith('/STOP_REQUEST.json'));assert stop['exists'] is False
    witness=read(E/'SYSTEMD_AND_WITNESS_ASSESSMENT.json')
    assert witness['current_STOP_service_present'] is False and witness['current_Receiver_exit_code'] is None
    assert witness['zero_ExecMain_values_are_exit_evidence'] is False
    assert witness['witness_status']=='WITNESS_OBSERVATION_ONLY' and witness['durable_Receiver_provider'] is None
    provider=read(E/'PROVIDER_QUALIFICATION.json')
    assert provider['physical']==provider['witness']=='PROVIDER_NOT_QUALIFIED'
    assert provider['main_route']=='B' and provider['verdict']=='TCB_REQUIRES_ADDITIONAL_PROVIDER'
    assert provider['B_reserve'] is None and len(provider['physical_criteria'])==12
    formal=read(OUT/'proposals/FORMAL_ONLY_RESOURCE_CONTRACT_DRAFT.json')
    assert formal['status']=='FORMAL_ONLY_CONTRACT_READY_FOR_APPROVAL'
    assert formal['readiness_scope']=='policy/qualification-plan approval only; no execution admission'
    caps=formal['policy_caps']
    assert caps['combined_file_byte_policy_envelope']==(16+64+4+64+64)*1048576==222298112
    assert caps['work_stop_seconds']<caps['wall_total_seconds']==1800
    assert caps['total_visits']==1000000 and caps['qualification_visits_within_total']==100000
    assert caps['whole_tree_tasks_max']==4 and caps['FD_per_process']==64 and caps['automatic_restarts']==0
    assert formal['FORMAL_ONLY_RESOURCE_GATE']=='NOT_OBTAINED' and formal['FORMAL_ONLY_STATUS']=='UNRUN_PERMISSION'
    assert formal['PASS_FORMAL_ONLY']==[] and formal['model_runs']==0 and formal['implementation_code_generated'] is False
    model=read(E/'FORMAL_MODEL_INPUT_LOCK.json')
    assert len(model['files'])==6 and model['instance_input_hashes'] is None and model['model_or_fixture_functions_executed']==0
    for path in (OUT/'proposals').glob('*.json'):
        data=read(path)
        assert all(data[k] is False for k in ('approved','user_approved','effective','runtime_enabled'))
        assert data['user_decision'] is None
    def bind(value):
        if isinstance(value,dict):
            if {'path','bytes','sha256'}<=set(value):
                p=Path(value['path']);assert p.stat().st_size==value['bytes'] and sha(p)==value['sha256']
            for item in value.values():bind(item)
        elif isinstance(value,list):
            for item in value:bind(item)
    bind(read(E/'CONTRACT_BINDINGS.json'))
    answers=read(E/'FINAL_TWENTY_ANSWERS.json')['answers']
    assert [r['number'] for r in answers]==list(range(1,21))
    assert all(r['status'] in ('PROVED','CONDITIONAL_PROVED','PARTIAL','UNRESOLVED','BLOCKED') for r in answers)
    decision=read(E/'FINAL_MACHINE_DECISION.json')
    assert decision['B1_admission']=='B1_BLOCKED_BY_CLOSE_RESERVE'
    assert decision['F1']==decision['F4']=='UNRUN_RESOURCE_GATE' and decision['F1_runs']==decision['F4_runs']==0
    links=0;errors=[]
    for path in OUT.glob('*.md'):
        text=path.read_text(encoding='utf-8');assert '不是' not in text,path.name
        for value in re.findall(r'\]\(([^)]+)\)',text):
            links+=1;target=re.sub(r':\d+$','',value.strip('<>'))
            if not Path(target).is_file() and target!=(E/'DELIVERY_CHECK.json').as_posix():errors.append((path.name,target))
    assert not errors,errors
    for path in E.glob('*.py'):ast.parse(path.read_text(encoding='utf-8'))
    assert not list(OUT.rglob('__pycache__')) and not list(OUT.rglob('*.patch')) and not list(OUT.rglob('*.diff'))
    save('DELIVERABLE_REVIEW.json',{'status':'PASS_READ1_RESEARCH_ARTIFACTS_ONLY','reports':13,'supplementary':2,'answers':20,
        'boot_count':1,'guest_session_invocations':1,'guest_commands':21,'registered_commands':49,
        'command_streams_SHA_verified':98,'guest_runtime_hashes_matched':10,'guest_source_hashes_matched':42,
        'root_FS':'ext4','reserved_data_bytes':54975578112,'physical_provider':'PROVIDER_NOT_QUALIFIED',
        'witness_provider':'PROVIDER_NOT_QUALIFIED','main_route':'B','formal_contract_readiness':'POLICY_APPROVAL_ONLY',
        'formal_execution_admitted':False,'F1_F4_executions':0,'fault_tests':0,
        'local_links_checked':links,'link_errors':errors,'drafts_inactive':True,
        'provenance':'same-agent raw-byte/source/quantity/coverage review; no native fault experiment or formal solver execution'})
    print(json.dumps({'review':'PASS_READ1_ONLY','reports':13,'answers':20,'links':links,'commands':49,'boot':1,'models':0}))

if __name__=='__main__':main()
