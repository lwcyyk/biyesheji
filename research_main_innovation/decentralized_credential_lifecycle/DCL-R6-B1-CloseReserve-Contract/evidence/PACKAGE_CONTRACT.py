"""Package authorized research artifacts and preserve navigation history.

Administrative file/hash operations only; no target imports or DCL execution.
"""
from datetime import datetime, timezone
from pathlib import Path
import hashlib
import json
import re
import time
import zipfile
from READ_INPUTS import ROOT, PREVIOUS, OUT, E, ISOLATED, NAV, read, sha, record, save, copy


def main():
    started = time.perf_counter()
    manifest_path = OUT / 'B1CRC_MANIFEST.json'
    archive_path = OUT / 'B1CRC_EVIDENCE.zip'
    checksum_path = OUT / 'B1CRC_EVIDENCE.zip.sha256'
    receipt_path = E / 'DELIVERY_CHECK.json'
    assert all(not path.exists() for path in (manifest_path, archive_path, checksum_path, receipt_path))
    review = read(E / 'DELIVERABLE_REVIEW.json')
    assert review['status'] == 'PASS_RESEARCH_ARTIFACTS_ONLY'
    assert review['links_checked'] == 87 and review['link_errors'] == []
    assert review['required_reports'] == 14 and review['final_answers'] == 20
    assert review['close_status'] == 'B1_CLOSE_RESERVE_COUNTEREXAMPLE'
    assert review['admission'] == 'B1_BLOCKED_BY_CLOSE_RESERVE'
    contract = read(OUT / 'proposals/B1_MINIMAL_CLOSE_RESERVE_DRAFT.json')
    assert contract['B_B1_close'] is None and contract['source_implementation_request'] == 'SUSPENDED'
    assert all(contract[key] is False for key in ('approved', 'user_approved', 'effective', 'runtime_enabled'))
    binding = read(E / 'CONTRACT_BINDING.json')
    for item in binding.values():
        if isinstance(item, dict) and 'path' in item:
            assert sha(item['path']) == item['sha256']
    prior_bindings = read(E / 'PREVIOUS_APPROVAL_BINDINGS.json')
    for item in prior_bindings['files']:
        assert sha(item['path']) == item['sha256']
        prior = read(item['path'])
        assert all(prior[key] is False for key in ('approved', 'user_approved', 'effective', 'runtime_enabled'))
        assert prior['user_decision'] is None
    assert sha(prior_bindings['MR_original_rule']['path']) == prior_bindings['MR_original_rule']['sha256']

    # The fourteen requested prior reports and the exact inherited proof inputs.
    inputs = [
        (PREVIOUS, 'FINAL_DECISION.md'),
        (PREVIOUS, 'USER_APPROVAL_CHECKLIST.md'),
        (PREVIOUS, 'B1_SCOPE_AND_DEPENDENCY.md'),
        (PREVIOUS, 'B1_SEMANTIC_DIFF_PLAN.md'),
        (PREVIOUS, 'B1_FILE_LEVEL_MAINTENANCE_REQUEST.md'),
        (PREVIOUS, 'CAPACITY_NULL_BLOCKERS.md'),
        (PREVIOUS, 'RESOURCE_AND_TIME_IMPACT.md'),
        (PREVIOUS, 'FULLCHAIN_ADMISSION_DEPENDENCY.md'),
        (ROOT / 'DCL-R6-ResidualBounds-Decision', 'FINAL_DECISION.md'),
        (ROOT / 'DCL-R6-ResidualBounds-Decision', 'RESIDUAL_15_GAP_MATRIX.md'),
        (ROOT / 'DCL-R6-C09-PendingQuota-Closure', 'FINAL_DECISION.md'),
        (ROOT / 'DCL-R6-C09-CloseReserve-Closure', 'FINAL_DECISION.md'),
        (ROOT / 'DCL-R6-C09-CloseReserve-Closure', 'CLOSE_RESERVE_BOUND_PROOF.md'),
        (ROOT / 'DCL-R6-C09-CloseReserve-Closure', 'UNRESOLVED_BOUND_CHECKLIST.md'),
        (PREVIOUS, 'evidence/RESOURCE_IMPACT_MODEL.json'),
        (PREVIOUS, 'evidence/FUTURE_FILE_SLOTS.json'),
        (PREVIOUS, 'evidence/APPROVAL_OBJECT_BINDINGS.json'),
        (PREVIOUS, 'proposals/B1_MAINTENANCE_REQUEST_DRAFT.json'),
        (PREVIOUS, 'proposals/CAPACITY_LOGICAL_CLAUSES_DRAFT.json'),
        (PREVIOUS, 'proposals/FOUR_PERMISSION_REVIEW_DRAFT.json'),
        (ROOT / 'DCL-R6-C09-CloseReserve-Closure', 'evidence/CLOSE_SCHEMA_BYTE_ALGEBRA.json'),
        (ROOT / 'DCL-R6-C09-CloseReserve-Closure', 'evidence/CLOSE_COUNT_DERIVATION.json'),
        (ROOT / 'DCL-R6-C09-CloseReserve-Closure', 'evidence/SOURCE_CALL_CENSUS.json'),
        (ROOT / 'DCL-R6-C09-CloseReserve-Closure', 'evidence/MR_CLOSE_ORACLE_COMPATIBILITY.json'),
        (ROOT / 'DCL-R6-C09-PendingQuota-Closure', 'evidence/QUOTA_AND_MINIMAL_MARKER_ALGEBRA.json'),
        (ROOT / 'DCL-R6-C09-PendingQuota-Closure', 'evidence/RECORD_BYTE_ALGEBRA.json'),
        (ROOT / 'DCL-R6-C09-PendingQuota-Closure', 'proposals/C09_PENDING_QUOTA_FINAL_PROPOSAL.json'),
        (ROOT / 'DCL-R6-C09-BoundClosure', 'proposals/MR_CROSS_INSTANCE_FINAL_RULE_DRAFT.json')]
    copies = []
    for base, relative in inputs:
        source = base / relative
        destination = E / 'PRIOR_INPUT_COPIES' / base.name / relative
        copy(source, destination)
        assert sha(source) == sha(destination)
        copies.append({'original': record(source), 'copy': str(destination)})
    save('PRIOR_INPUT_COPY_LOCK.json', {'required_prior_reports': 14, 'files': copies})
    save('ADMIN_REVIEW_NOTES.json', {
        'scope': 'research artifact generation, arithmetic checks, hashes, copies and archive only',
        'administrative_edit_notes': 'Two earlier research-script patch hunks had context mismatches and made no edits. Subsequent edits used the actual context; the artifact review passed.',
        'DCL_runtime_or_protocol_failure_tests': 0,
        'independent_oracle_execution': 0,
        'provenance': 'source-bound static analysis and same-agent independent algebra review'})

    # Every old file is checked, including prior maintenance/contract review trees.
    baseline = read(E / 'ALL_PRIOR_BASELINE.json')['files']
    assert len(baseline) == len({item['path'] for item in baseline}) == 10595
    mismatches = []
    for item in baseline:
        path = Path(item['path'])
        if not path.is_file() or path.stat().st_size != item['bytes'] or sha(path) != item['sha256']:
            mismatches.append(str(path))
    assert not mismatches, mismatches
    expected = {item['path'] for item in baseline}
    actual = {str(path) for base in (ROOT, ISOLATED) for path in base.rglob('*')
              if path.is_file() and not path.is_relative_to(OUT)
              and not (path.parent == ROOT and path.name in NAV)}
    extra = sorted(actual - expected)
    missing = sorted(expected - actual)
    assert not extra and not missing, (extra, missing)
    sources = read(E / 'FROZEN_SOURCE_LOCK.json')['files']
    assert len(sources) == 64
    for item in sources:
        assert sha(item['path']) == sha(item['copy']) == item['sha256']
    duplicate = read(ROOT / 'DCL-R6-batch02-Perf/evidence/DUPLICATE_REGISTER.json')
    assert len(duplicate['files']) == 47
    duplicate_errors = [item['relative'] for item in duplicate['files']
                        if sha(Path(duplicate['path']) / item['relative']) != item['duplicate_sha256']]
    assert not duplicate_errors, duplicate_errors
    slots = read(PREVIOUS / 'evidence/FUTURE_FILE_SLOTS.json')
    assert not Path(slots['future_review_root']).exists()
    assert all(not Path(item['file']).exists() for item in slots['files'])

    incident = review['scope_E']
    save('FINAL_MACHINE_DECISION.json', {
        'schema': 'DCL-B1CRC-STATIC-DECISION/1',
        'client_date': '2026-11-16', 'timezone': 'Asia/Shanghai',
        'task_status': 'AUTHORIZED_STATIC_ANALYSIS_AND_CONTRACT_PREPARATION_COMPLETE',
        'close_status': 'B1_CLOSE_RESERVE_COUNTEREXAMPLE',
        'B1_admission': 'B1_BLOCKED_BY_CLOSE_RESERVE',
        'counterexample_kind': 'source-bound trajectory against proposed retention guarantee; native execution0',
        'scope_E': incident, 'healthy_receiver_data_writes': 14, 'healthy_receiver_stable_paths': 9,
        'B_B1_close': None, 'B_close': None, 'B_other': None,
        'PHYSICAL_STORAGE_RESERVED': 'NOT_OBTAINED', 'storage_provider': None, 'caller_exit_provider': None,
        'capacity': 'CAPACITY_CONTRACT_NOT_READY',
        'source_implementation_request': 'SUSPENDED_UNTIL_MINIMAL_CONTRACT_SUFFICIENT',
        'contract_binding': binding, 'approval_received': False,
        'RESOURCE_GATE_PASS': 'NOT_OBTAINED', 'F1': 'UNRUN_RESOURCE_GATE', 'F4': 'UNRUN_RESOURCE_GATE',
        'MR_CROSS_INSTANCE_ADMISSION': 'PROPOSED_NOT_EFFECTIVE',
        'STRICT_SEPARATION_INSTANCES': 0, 'PASS_BOUNDED': [], 'IMPLEMENTATION_GATE': 'CLOSED',
        'runtime_source_edits': 0, 'runnable_patch_generated': False, 'new_execution_instances': 0,
        'T0': None, 'deadline': None, 'R': None, 'new_budget_accounts': 0,
        'WSL_calls': 0, 'dynamic_tests': 0, 'native_faults': 0, 'F1_runs': 0, 'F4_runs': 0})

    def link(name):
        return '[' + name + '](' + (OUT / name).as_posix() + ')'

    common = (
        '## DCL-R6-B1-CloseReserve-Contract 最小关闭合同（2026-11-16）\n\n'
        '**B1_CLOSE_RESERVE_COUNTEREXAMPLE；B1_BLOCKED_BY_CLOSE_RESERVE。** '
        '本轮完成14份报告、20项验收答复、18节点调用图、18项必要证据、20字段合同及12项CR测试规格。'
        '反例为当前无物理保留组合的静态源码轨迹：最后main/cursor持久后，新增关闭staging可能ENOSPC。'
        '本轮原生故障执行0；实际回收仍可尝试，必要持久信息与native/admin结果按证据保留UNKNOWN。\n\n'
        '推荐候选为固定既有异常，先释放H，再进入guard808/817两层abort。限定E域为A6/S8/W1/Q3/H0，'
        '核心59次生产尝试、23稳定路径、47失败staging路径粗界；Receiver健康串行例为14次数据发布/9路径。'
        '正常handoff为6次发布/4载体，全冻结作用域继续使用212次尝试/54路径的原条件。\n\n'
        'B_B1-close=null；物理data/inode/metadata/temp保留及排他保障、定量wire输入与Receiver自身退出的独立保留来源仍待闭合。'
        '预付266752 bytes已包含512行journal的122112 bytes，按实际对象一次计量。'
        'CAPACITY_CONTRACT_NOT_READY，MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE。\n\n'
        '运行源/预算核心/256与257/native/admin/D1和D2改动0，可运行补丁0，新实例/T0/预算0，'
        'WSL/动态/真实故障/F1和F4执行0。RESOURCE_GATE_PASS=NOT_OBTAINED，'
        'STRICT_SEPARATION_INSTANCES=0，PASS_BOUNDED=[]，IMPLEMENTATION_GATE=CLOSED。\n\n')
    ending = (
        link('FINAL_DECISION.md') + ' · ' + link('B1_MINIMAL_CLOSE_RESERVE_CONTRACT.md') + ' · '
        + link('B1_IMPLEMENTATION_ADMISSION_REQUEST.md') + ' · ' + link('EVIDENCE_INDEX.md') + '\n\n'
        '下文完整保留此前导航原字节。\n\n---\n\n')
    specific = {
        'CURRENT_VERDICT.md': '当前实施准入为BLOCKED；报告完成只表示研究交付完成。\n\n',
        'NEXT_ACTION.md': '下一步补齐各必需载体的定量wire上界、真实存储保留/排他凭据，以及独立退出见证provider。'
                          '当前暂停源码实施申请。容量条款、MR承认、源码授权、完整动态授权继续分别审议。\n\n',
        'README.md': '本项目最新研究入口为本轮FINAL_DECISION和EVIDENCE_INDEX；合同保持待批且所有生效标志为false。\n\n',
        'DECISION_HISTORY.md': '本轮将原关闭保留量阻断收敛到具体容量分配反例和最小缺失条件；原历史裁决原文保留。\n\n'}
    navigation = read(E / 'NAV_BASELINE.json')['files']
    assert len(navigation) == 4
    for item in navigation:
        path = Path(item['path'])
        assert path.read_bytes() == Path(item['copy']).read_bytes()
        assert sha(item['copy']) == item['sha256']
    nav_check = []
    for item in navigation:
        path = Path(item['path'])
        prefix = common + specific[path.name] + ending
        assert '不是' not in prefix
        old = Path(item['copy']).read_bytes()
        path.write_bytes(prefix.encode('utf-8') + old)
        assert path.read_bytes().endswith(old)
        destination = E / 'NAV_UPDATED_COPIES' / path.name
        copy(path, destination)
        assert sha(destination) == sha(path)
        nav_check.append({'path': str(path), 'old_suffix_sha256': item['sha256'],
                          'original_suffix_preserved': True, 'current_sha256': sha(path),
                          'current_copy': str(destination)})
    save('FINAL_IMMUTABILITY_CHECK.json', {
        'historical_files_unchanged': 9867, 'prior_delivery_files_unchanged': 728,
        'all_prior_files_unchanged': 10595, 'mismatches': mismatches,
        'missing': missing, 'extra_outside_delivery': extra,
        'runtime_source_inputs_unchanged': 64,
        'prior_maintenance_objects': 8, 'prior_contract_review_objects': 21,
        'prior_object_coverage': 'transitively covered by complete 10595-file baseline hash comparison',
        'mispath_files_unchanged': 47, 'mispath_errors': duplicate_errors,
        'navigation': nav_check, 'future_review_directory_created': False})

    parsed_json = 0
    for path in OUT.rglob('*.json'):
        read(path)
        parsed_json += 1
    links = 0
    link_errors = []
    for path in OUT.glob('*.md'):
        content = path.read_text(encoding='utf-8')
        assert '不是' not in content
        for value in re.findall(r'\]\(([^)]+)\)', content):
            links += 1
            target = re.sub(r':\d+$', '', value.strip('<>'))
            if not Path(target).exists() and target != receipt_path.as_posix():
                link_errors.append({'report': path.name, 'target': target})
    assert links == 87 and not link_errors, link_errors
    assert not list(OUT.rglob('*.patch')) and not list(OUT.rglob('*.diff'))
    assert not list(OUT.rglob('__pycache__'))

    excluded = {'B1CRC_MANIFEST.json', 'B1CRC_EVIDENCE.zip', 'B1CRC_EVIDENCE.zip.sha256',
                'evidence/DELIVERY_CHECK.json'}
    members = [{'relative': path.relative_to(OUT).as_posix(),
                'bytes': path.stat().st_size, 'sha256': sha(path)}
               for path in sorted(OUT.rglob('*'))
               if path.is_file() and path.relative_to(OUT).as_posix() not in excluded]
    manifest = {
        'schema': 'DCL-B1CRC-RESEARCH-MANIFEST/1', 'client_date': '2026-11-16',
        'scope': 'authorized static close-contract research, frozen inputs, pending draft and navigation copies',
        'status': 'ADMINISTRATIVE_RESEARCH_DELIVERY_ONLY',
        'files': members, 'excluded_from_preimages': sorted(excluded),
        'runtime_seal': 'NOT_APPLICABLE_NO_RUNTIME', 'receipt_outside_archive': True}
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    with zipfile.ZipFile(archive_path, 'x', zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for item in members:
            archive.write(OUT / item['relative'], item['relative'])
        archive.write(manifest_path, manifest_path.name)
    with zipfile.ZipFile(archive_path) as archive:
        names = archive.namelist()
        assert len(names) == len(set(names)) == len(members) + 1
        assert set(names) == {item['relative'] for item in members} | {manifest_path.name}
        assert archive.read(manifest_path.name) == manifest_path.read_bytes()
        for item in members:
            data = archive.read(item['relative'])
            assert len(data) == item['bytes'] and hashlib.sha256(data).hexdigest() == item['sha256']
    archive_digest = sha(archive_path)
    checksum_path.write_text(archive_digest + '  B1CRC_EVIDENCE.zip\n', encoding='ascii')
    save('DELIVERY_CHECK.json', {
        'schema': 'DCL-B1CRC-RESEARCH-DELIVERY/1', 'client_date': '2026-11-16', 'timezone': 'Asia/Shanghai',
        'status': 'PASS_ADMINISTRATIVE_RESEARCH_DELIVERY_ONLY',
        'task_status': 'AUTHORIZED_STATIC_ANALYSIS_AND_CONTRACT_PREPARATION_COMPLETE',
        'close_status': 'B1_CLOSE_RESERVE_COUNTEREXAMPLE', 'B1_admission': 'B1_BLOCKED_BY_CLOSE_RESERVE',
        'counterexample_provenance': 'source-bound static trajectory; native fault execution0',
        'reports': 14, 'index': 1, 'answers': 20, 'call_nodes': 18, 'evidence_items': 18,
        'contract_fields': 20, 'CR_specifications': 12, 'fault_matrix_rows': 10,
        'scope_E': incident, 'healthy_receiver_data_writes': 14, 'healthy_receiver_stable_paths': 9,
        'normal_handoff_data_publications': 6, 'normal_handoff_stable_carriers': 4,
        'B_B1_close': None, 'B_close': None, 'B_other': None,
        'PHYSICAL_STORAGE_RESERVED': 'NOT_OBTAINED', 'reserved_data_bytes': None,
        'reserved_inodes': None, 'reserved_metadata_bytes': None,
        'storage_provider': None, 'caller_exit_provider': None,
        'capacity': 'CAPACITY_CONTRACT_NOT_READY',
        'source_implementation_request': 'SUSPENDED_UNTIL_MINIMAL_CONTRACT_SUFFICIENT',
        'historical_files_unchanged': 9867, 'prior_delivery_files_unchanged': 728,
        'all_prior_files_unchanged': 10595, 'runtime_source_inputs_unchanged': 64,
        'historical_mismatches': mismatches, 'extra_outside_delivery': extra,
        'prior_maintenance_objects_unchanged': 8, 'prior_contract_review_objects_unchanged': 21,
        'prior_object_check_scope': 'complete baseline hash comparison, including both historical review scopes',
        'mispath_files_unchanged': 47, 'navigation_original_suffixes_preserved': 4,
        'prior_inputs_copied': len(copies), 'prior_archive_members_rechecked': 138,
        'approval_received': False, 'drafts_effective': False, 'drafts_runtime_enabled': False,
        'MR_rule_sha256': prior_bindings['MR_original_rule']['sha256'], 'MR_rules': 14,
        'prepay_data_write_bytes_conditional_upper': 266752,
        'journal_bytes_within_prepay_conditional_upper': 122112,
        'journal_rows_within_prepay': 512, 'Root_healthy_prepay_fsync': 2304,
        'runtime_mechanism_edits': 0, 'budget_core_edits': 0, 'D1_D2_edits': 0,
        'runnable_patches_generated': 0, 'new_execution_instances': 0, 'new_budget_accounts': 0,
        'T0': None, 'deadline': None, 'R': None, 'WSL_calls': 0, 'dynamic_tests': 0,
        'native_faults': 0, 'F1_runs': 0, 'F4_runs': 0, 'independent_oracle_executions': 0,
        'RESOURCE_GATE_PASS': 'NOT_OBTAINED', 'F1': 'UNRUN_RESOURCE_GATE', 'F4': 'UNRUN_RESOURCE_GATE',
        'MR_CROSS_INSTANCE_ADMISSION': 'PROPOSED_NOT_EFFECTIVE', 'STRICT_SEPARATION_INSTANCES': 0,
        'PASS_BOUNDED': [], 'IMPLEMENTATION_GATE': 'CLOSED',
        'native_seal': 'NOT_APPLICABLE_NO_RUNTIME',
        'administrative_runtime_seal': 'NOT_APPLICABLE_NO_ENTRY',
        'research_archive': 'FULLY_READ_CRC_SIZE_SHA_SET_VERIFIED',
        'JSON_parsed_before_manifest_and_receipt': parsed_json,
        'links_checked': links, 'link_errors': link_errors,
        'manifest_files': len(members), 'ZIP_members': len(names),
        'manifest_sha256': sha(manifest_path), 'ZIP_sha256': archive_digest,
        'ZIP_bytes': archive_path.stat().st_size, 'receipt_excluded_from_preimages': True,
        'utc_recorded': datetime.now(timezone.utc).isoformat(),
        'administrative_packaging_seconds': time.perf_counter() - started})
    assert read(receipt_path)['ZIP_sha256'] == archive_digest
    assert read(manifest_path)['files'] == members
    print(json.dumps({'delivery': 'PASS_RESEARCH_ONLY', 'reports': 14, 'answers': 20,
                      'all_prior': 10595, 'source64': 'UNCHANGED',
                      'close': 'B1_CLOSE_RESERVE_COUNTEREXAMPLE',
                      'admission': 'B1_BLOCKED_BY_CLOSE_RESERVE',
                      'ZIP_members': len(names), 'ZIP_bytes': archive_path.stat().st_size,
                      'ZIP_sha256': archive_digest, 'runtime_runs': 0}, ensure_ascii=False))


if __name__ == '__main__':
    main()
