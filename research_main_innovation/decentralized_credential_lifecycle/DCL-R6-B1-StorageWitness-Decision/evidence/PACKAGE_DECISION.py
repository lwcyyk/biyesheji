"""Administrative research delivery; no runtime seal, deployment or mechanism."""
from datetime import datetime, timezone
from pathlib import Path
import ast
import hashlib
import json
import re
import time
import zipfile
from AUDIT_INPUTS import ROOT, PREVIOUS, OUT, E, ISOLATED, NAV, read, sha, save, copy


def main():
    started=time.perf_counter()
    manifest_path=OUT/'B1SW_MANIFEST.json'
    archive_path=OUT/'B1SW_EVIDENCE.zip'
    checksum_path=OUT/'B1SW_EVIDENCE.zip.sha256'
    receipt_path=E/'DELIVERY_CHECK.json'
    assert all(not path.exists() for path in (manifest_path,archive_path,checksum_path,receipt_path))
    review=read(E/'DELIVERABLE_REVIEW.json')
    assert review['status']=='PASS_RESEARCH_ARTIFACTS_ONLY'
    assert review['route']=='B' and review['reports']==12 and review['answers']==20
    decision=read(E/'PROVIDER_ROUTE_DECISION.json')
    assert decision['verdict']=='B1_REQUIRES_NEW_TCB_CONTRACT'
    assert decision['B1_admission']=='B1_BLOCKED_BY_CLOSE_RESERVE'
    binding=read(E/'CONTRACT_BINDING.json')
    for key in ('new_storage_witness','four_permissions','prior_minimal_close'):
        assert sha(binding[key]['path'])==binding[key]['sha256']
    for item in binding['prior_bindings'].values():
        if isinstance(item,dict) and 'path' in item:assert sha(item['path'])==item['sha256']
    for name in ('B1_STORAGE_WITNESS_CONTRACT_DRAFT.json','FOUR_PERMISSION_DECISIONS_DRAFT.json'):
        draft=read(OUT/'proposals'/name)
        assert all(draft[key] is False for key in ('approved','user_approved','effective','runtime_enabled'))
        assert draft['user_decision'] is None
    prior_flags=read(PREVIOUS/'evidence/PREVIOUS_APPROVAL_BINDINGS.json')
    for item in prior_flags['files']:
        assert sha(item['path'])==item['sha256']
        prior=read(item['path'])
        assert all(prior[key] is False for key in ('approved','user_approved','effective','runtime_enabled'))
        assert prior['user_decision'] is None
    assert sha(prior_flags['MR_original_rule']['path'])==prior_flags['MR_original_rule']['sha256']

    baseline=read(E/'ALL_PRIOR_BASELINE.json')['files']
    assert len(baseline)==len({item['path'] for item in baseline})==10750
    mismatches=[]
    for item in baseline:
        path=Path(item['path'])
        if not path.is_file() or path.stat().st_size!=item['bytes'] or sha(path)!=item['sha256']:
            mismatches.append(str(path))
    assert not mismatches,mismatches
    actual={str(path) for base in (ROOT,ISOLATED) for path in base.rglob('*')
        if path.is_file() and not path.is_relative_to(OUT)
        and not (path.parent==ROOT and path.name in NAV)}
    expected={item['path'] for item in baseline}
    extra=sorted(actual-expected);missing=sorted(expected-actual)
    assert not extra and not missing,(extra,missing)
    sources=read(E/'FROZEN_SOURCE_LOCK.json')['files']
    assert len(sources)==64
    for item in sources:
        assert sha(item['path'])==sha(item['copy'])==item['sha256']
    copies=read(E/'PRIOR_INPUT_COPY_LOCK.json')['files']
    for item in copies:
        assert sha(item['original']['path'])==sha(item['copy'])==item['original']['sha256']
    duplicate=read(ROOT/'DCL-R6-batch02-Perf/evidence/DUPLICATE_REGISTER.json')
    assert len(duplicate['files'])==47
    duplicate_errors=[item['relative'] for item in duplicate['files']
        if sha(Path(duplicate['path'])/item['relative'])!=item['duplicate_sha256']]
    assert not duplicate_errors,duplicate_errors
    slots=read(ROOT/'DCL-R6-B1-ApprovalGate/evidence/FUTURE_FILE_SLOTS.json')
    assert not Path(slots['future_review_root']).exists()
    assert all(not Path(item['file']).exists() for item in slots['files'])

    def link(name):
        return '['+name+']('+(OUT/name).as_posix()+')'

    common=(
        '## DCL-R6-B1-StorageWitness-Decision 存储与退出见证裁决（2026-11-16）\n\n'
        '**唯一路线B：B1_REQUIRES_NEW_TCB_CONTRACT；当前B1_BLOCKED_BY_CLOSE_RESERVE。** '
        '本轮完成12份报告、20项答复、18事实/载体映射、7候选provider、8类退出对象、6类observer、'
        '7场景故障矩阵、3项分离声明审查与25条有限合同。当前合格物理provider为0，'
        'B_reserve/B_B1-close及Receiver独立退出留存provider均为null。\n\n'
        'ENOSPC反例保持静态source-bound轨迹：最后main/cursor持久后，STOP_REQUEST先在root_private'
        '创建新的.publish临时inode，零可用inode输入可使该open失败。本轮原生故障执行0。'
        '已有父waitpid、pidfd、systemd单位及host客户端观察能力分别成立；新增受保护留存责任尚待合同。\n\n'
        'E域仍为59生产尝试/23稳定路径/47暂存创建条件粗界，健康Receiver9路径稳定编码≤7419+2ΣV。'
        '物理data/inode/目录/journal/COW/临时底线、排他、wire/见证/索引及新增TCB资源未闭合。'
        '物理保留与独立退出留存两项TCB责任可按标准工程合同审议，实际服务、权限和backend均未部署。\n\n'
        'COVERED_BY_G，STRICT_SEPARATION_INSTANCES=0，IMPLEMENTATION_GATE=CLOSED。'
        '四类许可仍独立待批，MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE，'
        'RESOURCE_GATE_PASS=NOT_OBTAINED，F1/F4=UNRUN_RESOURCE_GATE，PASS_BOUNDED=[]。'
        '原256/257守卫保持；运行源/机制/补丁/服务/权限改动0，WSL/动态/故障/F1/F4执行0，新批次/T0/预算账0。\n\n')
    specific={
        'CURRENT_VERDICT.md':'本轮研究交付完成；当前部署的物理保存与独立退出留存资格仍为BLOCKED。\n\n',
        'NEXT_ACTION.md':'原两文件直接实施暂停，同冻结证据的重复审查在交付后停止。重开需实际provider保留/排他凭据、'
            '独立收据/留存、定量wire/资源合同或明确用户信任范围决定。\n\n',
        'README.md':'本项目最新研究入口为本轮最终裁决、provider路线和有限合同；所有新草案生效标志仍为false。\n\n',
        'DECISION_HISTORY.md':'本轮选择新TCB合同路线B，保留先前容量反例和UNKNOWN边界；旧源码、执行记录与审批草案原字节保留。\n\n'}
    ending=(link('FINAL_DECISION.md')+' · '+link('B1_PROVIDER_DECISION.md')+' · '
        +link('B1_MINIMAL_CONTRACT_APPROVAL.md')+' · '+link('EVIDENCE_INDEX.md')+'\n\n'
        '下文完整保留先前导航原字节。\n\n---\n\n')
    navigation=read(E/'NAV_BASELINE.json')['files']
    assert len(navigation)==4
    for item in navigation:
        assert Path(item['path']).read_bytes()==Path(item['copy']).read_bytes()
        assert sha(item['copy'])==item['sha256']
    nav_checks=[]
    for item in navigation:
        path=Path(item['path']);old=Path(item['copy']).read_bytes()
        prefix=common+specific[path.name]+ending
        assert '不是' not in prefix
        path.write_bytes(prefix.encode('utf-8')+old)
        assert path.read_bytes().endswith(old)
        destination=E/'NAV_UPDATED_COPIES'/path.name
        copy(path,destination)
        assert sha(destination)==sha(path)
        nav_checks.append({'path':str(path),'old_suffix_sha256':item['sha256'],
            'original_suffix_preserved':True,'current_sha256':sha(path),'current_copy':str(destination)})
    save('FINAL_IMMUTABILITY_CHECK.json',{'historical_files_unchanged':9867,'prior_delivery_files_unchanged':883,
        'all_prior_files_unchanged':10750,'mismatches':mismatches,'missing':missing,'extra_outside_delivery':extra,
        'runtime_source_inputs_unchanged':64,'prior_maintenance_objects':8,'prior_contract_review_objects':21,
        'prior_object_check_scope':'all transitively covered by the complete10750-file hash comparison',
        'mispath_files_unchanged':47,'mispath_errors':duplicate_errors,'navigation':nav_checks,
        'prior_contract_and_approval_hashes_preserved':True,'future_review_directory_created':False})

    json_count=0
    for path in OUT.rglob('*.json'):
        read(path);json_count+=1
    for path in E.glob('*.py'):ast.parse(path.read_text(encoding='utf-8'))
    links=0;external=0;link_errors=[]
    for path in list(OUT.glob('*.md'))+[E/'PRIMARY_REFERENCE_NOTES.md']:
        content=path.read_text(encoding='utf-8')
        assert '不是' not in content
        for value in re.findall(r'\]\(([^)]+)\)',content):
            if value.startswith('https://'):external+=1;continue
            links+=1
            target=re.sub(r':\d+$','',value.strip('<>'))
            if not Path(target).is_file() and target!=receipt_path.as_posix():
                link_errors.append({'report':path.name,'target':target})
    assert links==review['local_links_checked']==73 and not link_errors
    assert external==review['external_reference_links']==9
    assert not list(OUT.rglob('*.patch')) and not list(OUT.rglob('*.diff'))
    assert not list(OUT.rglob('__pycache__'))

    excluded={'B1SW_MANIFEST.json','B1SW_EVIDENCE.zip','B1SW_EVIDENCE.zip.sha256','evidence/DELIVERY_CHECK.json'}
    members=[{'relative':p.relative_to(OUT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)}
        for p in sorted(OUT.rglob('*')) if p.is_file() and p.relative_to(OUT).as_posix() not in excluded]
    manifest={'schema':'DCL-B1SW-RESEARCH-MANIFEST/1','client_date':'2026-11-16',
        'scope':'static storage/witness decision, inactive contracts, frozen inputs and navigation copies',
        'status':'ADMINISTRATIVE_RESEARCH_DELIVERY_ONLY','files':members,
        'excluded_from_preimages':sorted(excluded),'receipt_outside_archive':True,
        'runtime_seal':'NOT_APPLICABLE_NO_RUNTIME'}
    manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    with zipfile.ZipFile(archive_path,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
        for item in members:archive.write(OUT/item['relative'],item['relative'])
        archive.write(manifest_path,manifest_path.name)
    with zipfile.ZipFile(archive_path) as archive:
        names=archive.namelist()
        assert len(names)==len(set(names))==len(members)+1
        assert set(names)=={item['relative'] for item in members}|{manifest_path.name}
        assert archive.read(manifest_path.name)==manifest_path.read_bytes()
        for item in members:
            data=archive.read(item['relative'])
            assert len(data)==item['bytes'] and hashlib.sha256(data).hexdigest()==item['sha256']
    archive_digest=sha(archive_path)
    checksum_path.write_text(archive_digest+'  B1SW_EVIDENCE.zip\n',encoding='ascii')
    save('DELIVERY_CHECK.json',{'schema':'DCL-B1SW-RESEARCH-DELIVERY/1','client_date':'2026-11-16','timezone':'Asia/Shanghai',
        'status':'PASS_ADMINISTRATIVE_RESEARCH_DELIVERY_ONLY','task_status':'AUTHORIZED_REVIEW_AND_CONTRACT_DECISION_COMPLETE',
        'route':'B','verdict':'B1_REQUIRES_NEW_TCB_CONTRACT','B1_admission':'B1_BLOCKED_BY_CLOSE_RESERVE',
        'counterexample_provenance':'source-bound static ENOSPC trajectory; native execution0',
        'reports':12,'index':1,'answers':20,'provider_candidates':7,'qualified_provider_count':0,
        'evidence_items':18,'witness_categories':8,'observer_categories':6,'fault_scenarios':7,
        'separation_statements':3,'contract_clauses':25,'permission_decisions':4,
        'B_reserve':None,'B_B1_close':None,'physical_storage_provider':None,'Receiver_exit_retention_provider':None,
        'physical_data_reserved_bytes':None,'physical_inode_floor':None,'physical_metadata_bytes':None,
        'new_TCB_resource_deltas':None,'capacity':'CAPACITY_CONTRACT_NOT_READY',
        'healthy_receiver_stable_constant':7419,'healthy_receiver_stable_sumV_coefficient':2,
        'healthy_receiver_stable_paths':9,'scope_E_production_attempts':59,'scope_E_stable_paths':23,
        'scope_E_staging_create_attempt_upper':47,'full_frozen_core_production_upper':212,
        'historical_files_unchanged':9867,'prior_delivery_files_unchanged':883,'all_prior_files_unchanged':10750,
        'runtime_source_inputs_unchanged':64,'historical_mismatches':mismatches,'extra_outside_delivery':extra,
        'prior_maintenance_objects_unchanged':8,'prior_contract_review_objects_unchanged':21,
        'prior_object_check_scope':'complete inherited baseline hashes including both earlier review scopes',
        'mispath_files_unchanged':47,'navigation_original_suffixes_preserved':4,
        'prior_inputs_copied':len(copies),'prior_archive_members_rechecked':152,
        'approval_received':False,'drafts_effective':False,'drafts_runtime_enabled':False,
        'contract_binding':binding,'original_MR_rules':14,'old_guards':'ADMIN256_NATIVE257_UNCHANGED',
        'runtime_mechanism_edits':0,'source_edits':0,'budget_core_edits':0,'D1_D2_edits':0,
        'runnable_patches_generated':0,'new_services':0,'new_permissions':0,'new_runtime_instances':0,
        'new_budget_accounts':0,'T0':None,'deadline':None,'R':None,'WSL_calls':0,'dynamic_tests':0,
        'native_faults':0,'F1_runs':0,'F4_runs':0,'independent_native_oracle_executions':0,
        'RESOURCE_GATE_PASS':'NOT_OBTAINED','F1':'UNRUN_RESOURCE_GATE','F4':'UNRUN_RESOURCE_GATE',
        'MR_CROSS_INSTANCE_ADMISSION':'PROPOSED_NOT_EFFECTIVE','STRICT_SEPARATION_INSTANCES':0,
        'PASS_BOUNDED':[],'IMPLEMENTATION_GATE':'CLOSED','same_evidence_reaudit':'STOP_AFTER_DELIVERY_UNTIL_MATERIAL_REOPEN_TRIGGER',
        'native_seal':'NOT_APPLICABLE_NO_RUNTIME','administrative_runtime_seal':'NOT_APPLICABLE_NO_ENTRY',
        'research_archive':'FULLY_READ_CRC_SIZE_SHA_SET_VERIFIED','JSON_parsed_before_manifest_and_receipt':json_count,
        'local_links_checked':links,'external_reference_links':external,'link_errors':link_errors,
        'manifest_files':len(members),'ZIP_members':len(names),'manifest_sha256':sha(manifest_path),
        'ZIP_sha256':archive_digest,'ZIP_bytes':archive_path.stat().st_size,'receipt_excluded_from_preimages':True,
        'utc_recorded':datetime.now(timezone.utc).isoformat(),'administrative_packaging_seconds':time.perf_counter()-started})
    assert read(receipt_path)['ZIP_sha256']==archive_digest
    assert read(manifest_path)['files']==members
    print(json.dumps({'delivery':'PASS_RESEARCH_ONLY','reports':12,'answers':20,'all_prior':10750,
        'source64':'UNCHANGED','route':'B','verdict':'B1_REQUIRES_NEW_TCB_CONTRACT',
        'admission':'B1_BLOCKED_BY_CLOSE_RESERVE','ZIP_members':len(names),'ZIP_bytes':archive_path.stat().st_size,
        'ZIP_sha256':archive_digest,'runtime_runs':0}))


if __name__=='__main__':
    main()
