"""Administrative research package, explicitly separate from runtime seals."""
from datetime import datetime,timezone
from pathlib import Path
import ast
import hashlib
import json
import re
import time
import zipfile
from INITIALIZE_REVIEW import ROOT,PREVIOUS,OUT,E,ISOLATED,NAV,read,sha,save,copy

def main():
    started=time.perf_counter()
    manifest_path=OUT/'TCBQ_MANIFEST.json';archive_path=OUT/'TCBQ_EVIDENCE.zip'
    checksum_path=OUT/'TCBQ_EVIDENCE.zip.sha256';receipt_path=E/'DELIVERY_CHECK.json'
    assert all(not p.exists() for p in (manifest_path,archive_path,checksum_path,receipt_path))
    review=read(E/'DELIVERABLE_REVIEW.json')
    assert review['status']=='PASS_RESEARCH_ARTIFACTS_ONLY' and review['reports']==9 and review['answers']==16
    decision=read(E/'FINAL_MACHINE_DECISION.json')
    assert decision['qualification']=='TCB_PROVIDER_NOT_IDENTIFIED'
    assert decision['B1_admission']=='B1_BLOCKED_BY_CLOSE_RESERVE'
    bindings=read(E/'CONTRACT_BINDINGS.json')
    def verify_binding(value):
        if isinstance(value,dict):
            if {'path','bytes','sha256'}<=set(value):
                path=Path(value['path']);assert sha(path)==value['sha256'] and path.stat().st_size==value['bytes']
            for item in value.values():verify_binding(item)
        elif isinstance(value,list):
            for item in value:verify_binding(item)
    verify_binding(bindings)
    for path in (OUT/'proposals').glob('*.json'):
        data=read(path)
        assert all(data[k] is False for k in ('approved','user_approved','effective','runtime_enabled'))
        assert data['user_decision'] is None
    baseline=read(E/'ALL_PRIOR_BASELINE.json')['files']
    assert len(baseline)==len({r['path'] for r in baseline})==10898
    mismatches=[]
    for item in baseline:
        path=Path(item['path'])
        if not path.is_file() or path.stat().st_size!=item['bytes'] or sha(path)!=item['sha256']:mismatches.append(str(path))
    assert not mismatches,mismatches
    expected={r['path'] for r in baseline}
    actual={str(p) for base in (ROOT,ISOLATED) for p in base.rglob('*') if p.is_file()
        and not p.is_relative_to(OUT) and not(p.parent==ROOT and p.name in NAV)}
    extra=sorted(actual-expected);missing=sorted(expected-actual)
    assert not extra and not missing,(extra,missing)
    sources=read(E/'FROZEN_SOURCE_LOCK.json')['files']
    assert len(sources)==64
    for item in sources:assert sha(item['path'])==sha(item['copy'])==item['sha256']
    copies=read(E/'PRIOR_INPUT_COPY_LOCK.json')['files']
    for item in copies:assert sha(item['original']['path'])==sha(item['copy'])==item['original']['sha256']
    duplicate=read(ROOT/'DCL-R6-batch02-Perf/evidence/DUPLICATE_REGISTER.json')
    assert len(duplicate['files'])==47
    duplicate_errors=[r['relative'] for r in duplicate['files'] if sha(Path(duplicate['path'])/r['relative'])!=r['duplicate_sha256']]
    assert not duplicate_errors,duplicate_errors
    slots=read(ROOT/'DCL-R6-B1-ApprovalGate/evidence/FUTURE_FILE_SLOTS.json')
    assert not Path(slots['future_review_root']).exists()
    assert all(not Path(r['file']).exists() for r in slots['files'])
    platform=read(E/'READ_ONLY_PLATFORM_RESULTS.json')
    for row in platform['records']:
        for stream in ('stdout','stderr'):
            raw=Path(row[stream+'_raw']).read_bytes()
            assert len(raw)==row[stream+'_bytes'] and hashlib.sha256(raw).hexdigest()==row[stream+'_sha256']
    assert len(platform['records'])==8 and platform['WSL_Linux_exec_calls']==platform['WSL_distribution_starts']==0

    def link(name):return '['+name+']('+(OUT/name).as_posix()+')'
    common=(
        '## DCL-R6-TCB-Qualification 受信能力核验与独立验证提案（2026-11-16）\n\n'
        '**TCB_PROVIDER_NOT_IDENTIFIED；B1_BLOCKED_BY_CLOSE_RESERVE。** 本轮取得新的宿主平台证据，'
        'provider资格证据为NO_NEW_PROVIDER_EVIDENCE；合格物理provider0，B_reserve/B_B1-close及Receiver独立退出留存provider均null。\n\n'
        '8条完整只读采集命令与注册/卷API、另1次引导查询表明：Ubuntu-24.04为Stopped，'
        'VHDX与host_control共D: NTFS、disk0 partition2。宿主分配单位4096只适用于NTFS，配额接口可用而状态查询权限不足。'
        '当前Linux目标FS/inode/quota及单位事实未取得，Linux boot_id=null；发行版启动和Linux exec均0。\n\n'
        '本轮完成9必需报告、16答复、18条TCB待批合同、6项退出事实与3候选×6输入条件。'
        '原生故障验证保持条件准备、尚未提交可执行申请；下一更小申请TCBQ-READ-1需受控启动后的明确只读权限。\n\n'
        'FORMAL_ONLY_BOUNDED_CHECK可独立审议新的适配/资源资格与执行授权，当前FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED，'
        'FORMAL_ONLY_STATUS=UNRUN_PERMISSION，PASS_FORMAL_ONLY=[]。原run_batch与完整原生门保持原字节；独立结果不能填入原PASS。\n\n'
        'RESOURCE_GATE_PASS=NOT_OBTAINED，F1/F4=UNRUN_RESOURCE_GATE，MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE，'
        'PASS_BOUNDED=[]，COVERED_BY_G，STRICT_SEPARATION_INSTANCES=0，IMPLEMENTATION_GATE=CLOSED。'
        '源码/机制/服务/配置/守卫修改0，DCL业务/原生故障/F1/F4执行0，新T0/预算账0。\n\n')
    specific={
        'CURRENT_VERDICT.md':'当前provider资格未取得；本轮新增宿主事实没有排除STOP_REQUEST首次inode反例。\n\n',
        'NEXT_ACTION.md':'停止相同冻结材料的provider重复审查。先审TCBQ-READ-1受控启动后的只读取证，'
            '补齐真实provider和退出留存证据；FORMAL_ONLY单独审议，不自动运行。\n\n',
        'README.md':'最新入口为本轮平台证据、TCB合同及独立形式化提案；全部新草案批准/生效字段为false。\n\n',
        'DECISION_HISTORY.md':'本轮首次锁定VHD与宿主控制路径共用D:物理分区，并形成独立有限模型类别的审批边界。历史裁决原文继续完整保留。\n\n'}
    ending=(link('FINAL_DECISION.md')+' · '+link('NEW_NATIVE_EVIDENCE.md')+' · '
        +link('B1_TCB_CONTRACT_APPROVAL.md')+' · '+link('FORMAL_ONLY_VERIFICATION_PROPOSAL.md')+' · '
        +link('EVIDENCE_INDEX.md')+'\n\n下文完整保留先前导航原字节。\n\n---\n\n')
    navigation=read(E/'NAV_BASELINE.json')['files'];assert len(navigation)==4
    for item in navigation:
        assert Path(item['path']).read_bytes()==Path(item['copy']).read_bytes()
        assert sha(item['copy'])==item['sha256']
    nav_checks=[]
    for item in navigation:
        path=Path(item['path']);old=Path(item['copy']).read_bytes();prefix=common+specific[path.name]+ending
        assert '不是' not in prefix
        path.write_bytes(prefix.encode('utf-8')+old)
        assert path.read_bytes().endswith(old)
        target=E/'NAV_UPDATED_COPIES'/path.name;copy(path,target);assert sha(target)==sha(path)
        nav_checks.append({'path':str(path),'old_suffix_sha256':item['sha256'],'original_suffix_preserved':True,
            'current_sha256':sha(path),'current_copy':str(target)})
    save('FINAL_IMMUTABILITY_CHECK.json',{'all_prior_files_unchanged':10898,'user_named_prior10750_preserved':10750,
        'previous_delivery148_preserved':148,'historical_files_unchanged':9867,'prior_delivery_files_unchanged':1031,
        'mismatches':mismatches,'missing':missing,'extra_outside_delivery':extra,'runtime_source_inputs_unchanged':64,
        'prior_maintenance_objects':8,'prior_contract_review_objects':21,
        'prior_object_check_scope':'complete10898-file inherited hash baseline including historical review scopes',
        'mispath_files_unchanged':47,'mispath_errors':duplicate_errors,'navigation':nav_checks,
        'future_review_directory_created':False,'prior_approvals_preserved':True})
    parsed=0
    for path in OUT.rglob('*.json'):read(path);parsed+=1
    for path in E.glob('*.py'):ast.parse(path.read_text(encoding='utf-8'))
    links=0;link_errors=[]
    for path in OUT.glob('*.md'):
        content=path.read_text(encoding='utf-8');assert '不是' not in content,path.name
        for value in re.findall(r'\]\(([^)]+)\)',content):
            links+=1;target=re.sub(r':\d+$','',value.strip('<>'))
            if not Path(target).is_file() and target!=receipt_path.as_posix():link_errors.append((path.name,target))
    assert links==review['local_links_checked']==81 and not link_errors
    assert not list(OUT.rglob('*.patch')) and not list(OUT.rglob('*.diff')) and not list(OUT.rglob('__pycache__'))
    excluded={'TCBQ_MANIFEST.json','TCBQ_EVIDENCE.zip','TCBQ_EVIDENCE.zip.sha256','evidence/DELIVERY_CHECK.json'}
    members=[{'relative':p.relative_to(OUT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)}
        for p in sorted(OUT.rglob('*')) if p.is_file() and p.relative_to(OUT).as_posix() not in excluded]
    manifest={'schema':'DCL-TCBQ-RESEARCH-MANIFEST/1','client_date':'2026-11-16',
        'status':'READ_ONLY_HOST_AND_RESEARCH_DELIVERY_ONLY','scope':'platform raw records, inactive contracts and proposals; no runtime seal',
        'files':members,'excluded_from_preimages':sorted(excluded),'receipt_outside_archive':True}
    manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    with zipfile.ZipFile(archive_path,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for item in members:z.write(OUT/item['relative'],item['relative'])
        z.write(manifest_path,manifest_path.name)
    with zipfile.ZipFile(archive_path) as z:
        names=z.namelist();assert len(names)==len(set(names))==len(members)+1
        assert set(names)=={r['relative'] for r in members}|{manifest_path.name}
        assert z.read(manifest_path.name)==manifest_path.read_bytes()
        for item in members:
            raw=z.read(item['relative'])
            assert len(raw)==item['bytes'] and hashlib.sha256(raw).hexdigest()==item['sha256']
    archive_digest=sha(archive_path)
    checksum_path.write_text(archive_digest+'  TCBQ_EVIDENCE.zip\n',encoding='ascii')
    facts=read(E/'NEW_PLATFORM_FACTS.json')
    save('DELIVERY_CHECK.json',{'schema':'DCL-TCBQ-RESEARCH-DELIVERY/1','client_date':'2026-11-16','timezone':'Asia/Shanghai',
        'status':'PASS_READ_ONLY_HOST_AND_RESEARCH_DELIVERY_ONLY','task_status':'AUTHORIZED_QUALIFICATION_REVIEW_AND_PROPOSALS_COMPLETE',
        'qualification':'TCB_PROVIDER_NOT_IDENTIFIED','new_platform_evidence':True,'new_provider_evidence':'NO_NEW_PROVIDER_EVIDENCE',
        'B1_admission':'B1_BLOCKED_BY_CLOSE_RESERVE','qualified_physical_providers':0,'B_reserve':None,'B_B1_close':None,
        'Receiver_exit_retention_provider':None,'reports':9,'supplementary_reports':2,'answers':16,'TCB_clauses':18,
        'witness_facts':6,'candidate_input_cases':18,'complete_host_command_records':8,'bootstrap_host_query':1,
        'raw_command_streams_verified':16,'WSL_host_metadata_query_invocations':5,'WSL_Linux_exec_calls':0,'WSL_distribution_starts':0,
        'Linux_boot_id':None,'read_only_host_queries_authorized_by_current_request':True,
        'host_VHD_and_control_same_partition':True,'host_filesystem':'NTFS','host_allocation_unit':4096,'guest_filesystem':None,
        'host_quota_query':'ERROR5_ACCESS_DENIED_NO_ELEVATION','provider_floor_qualified':False,
        'query_elapsed_sum_for_collector_commands':facts['query_elapsed_seconds_sum'],'query_raw_bytes':facts['query_raw_bytes'],
        'query_CPU_memory_FD_peak':None,'new_TCB_resource_deltas':None,
        'all_prior_files_unchanged':10898,'user_named_prior10750_preserved':10750,'latest_delivery148_preserved':148,
        'historical_files_unchanged':9867,'prior_delivery_files_unchanged':1031,'runtime_source_inputs_unchanged':64,
        'historical_mismatches':mismatches,'extra_outside_delivery':extra,'prior_maintenance_objects_unchanged':8,
        'prior_contract_review_objects_unchanged':21,'mispath_files_unchanged':47,'navigation_original_suffixes_preserved':4,
        'prior_inputs_copied':len(copies),'prior_archive_members_rechecked':145,'contract_bindings':bindings,
        'new_execution_approvals_received':False,'drafts_effective':False,'drafts_runtime_enabled':False,
        'source_edits':0,'new_mechanism_code':0,'new_services':0,'system_configuration_writes':0,'runnable_patches':0,
        'new_DCL_instances':0,'new_T0':None,'new_deadline':None,'new_R':None,'new_budget_accounts':0,
        'DCL_business_runs':0,'native_fault_injections':0,'F1_runs':0,'F4_runs':0,'formal_fixture_generation':0,
        'RESOURCE_GATE_PASS':'NOT_OBTAINED','F1':'UNRUN_RESOURCE_GATE','F4':'UNRUN_RESOURCE_GATE',
        'MR_CROSS_INSTANCE_ADMISSION':'PROPOSED_NOT_EFFECTIVE','capacity':'CAPACITY_CONTRACT_NOT_READY',
        'FORMAL_ONLY_RESOURCE_GATE':'NOT_OBTAINED','FORMAL_ONLY_STATUS':'UNRUN_PERMISSION','PASS_FORMAL_ONLY':[],
        'STRICT_SEPARATION_INSTANCES':0,'IMPLEMENTATION_GATE':'CLOSED','PASS_BOUNDED':[],
        'old_capacity_guards':'ADMIN256_NATIVE257_UNCHANGED','native_probe':'PREPARED_CONDITIONAL_NOT_SUBMITTED',
        'native_seal':'NOT_APPLICABLE_NO_DCL_RUNTIME','administrative_runtime_seal':'NOT_APPLICABLE_NO_ENTRY',
        'research_archive':'FULLY_READ_CRC_SIZE_SHA_SET_VERIFIED','JSON_parsed_before_manifest_and_receipt':parsed,
        'local_links_checked':links,'link_errors':link_errors,'manifest_files':len(members),'ZIP_members':len(names),
        'manifest_sha256':sha(manifest_path),'ZIP_sha256':archive_digest,'ZIP_bytes':archive_path.stat().st_size,
        'receipt_excluded_from_preimages':True,'same_evidence_reaudit':'STOP_UNTIL_NEW_PLATFORM_OR_PROVIDER_INPUT',
        'utc_recorded':datetime.now(timezone.utc).isoformat(),'administrative_packaging_seconds':time.perf_counter()-started})
    assert read(receipt_path)['ZIP_sha256']==archive_digest
    assert read(manifest_path)['files']==members
    print(json.dumps({'delivery':'PASS_READ_ONLY_RESEARCH','reports':9,'answers':16,'all_prior':10898,'source64':'UNCHANGED',
        'provider':'TCB_PROVIDER_NOT_IDENTIFIED','Linux_exec':0,'F1_F4_runs':0,'ZIP_members':len(names),
        'ZIP_bytes':archive_path.stat().st_size,'ZIP_sha256':archive_digest}))

if __name__=='__main__':main()
