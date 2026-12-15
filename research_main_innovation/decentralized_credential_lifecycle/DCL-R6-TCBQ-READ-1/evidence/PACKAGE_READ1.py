"""Package READ1 evidence and prepend navigation, with no native action."""
from pathlib import Path
from datetime import datetime,timezone
import ast
import hashlib
import json
import re
import time
import zipfile
from BASELINE_AND_INPUTS import ROOT,PREVIOUS,OUT,E,ISOLATED,NAV,read,sha,save,copy

def main():
    tick=time.perf_counter()
    mp=OUT/'READ1_MANIFEST.json';zp=OUT/'READ1_EVIDENCE.zip';sp=OUT/'READ1_EVIDENCE.zip.sha256';rp=E/'DELIVERY_CHECK.json'
    assert all(not p.exists() for p in (mp,zp,sp,rp))
    review=read(E/'DELIVERABLE_REVIEW.json')
    assert review['status']=='PASS_READ1_RESEARCH_ARTIFACTS_ONLY' and review['reports']==13
    decision=read(E/'FINAL_MACHINE_DECISION.json');assert decision['main_route']=='B'
    assert decision['formal_contract_verdict']=='FORMAL_ONLY_CONTRACT_READY_FOR_APPROVAL'
    assert decision['FORMAL_ONLY_RESOURCE_GATE']=='NOT_OBTAINED' and decision['F1_runs']==decision['F4_runs']==0
    baseline=read(E/'ALL_PRIOR_BASELINE.json')['files'];assert len(baseline)==11063
    mismatches=[]
    for item in baseline:
        p=Path(item['path'])
        if not p.is_file() or p.stat().st_size!=item['bytes'] or sha(p)!=item['sha256']:mismatches.append(str(p))
    assert not mismatches,mismatches
    actual={str(p) for base in (ROOT,ISOLATED) for p in base.rglob('*') if p.is_file()
        and not p.is_relative_to(OUT) and not(p.parent==ROOT and p.name in NAV)}
    expected={r['path'] for r in baseline};extra=sorted(actual-expected);missing=sorted(expected-actual)
    assert not extra and not missing,(extra,missing)
    frozen=read(E/'FROZEN_SOURCE_LOCK.json')['files'];assert len(frozen)==64
    for item in frozen:assert sha(item['path'])==sha(item['copy'])==item['sha256']
    copies=read(E/'PRIOR_INPUT_COPY_LOCK.json')['files']
    for item in copies:assert sha(item['original']['path'])==sha(item['copy'])==item['original']['sha256']
    duplicate=read(ROOT/'DCL-R6-batch02-Perf/evidence/DUPLICATE_REGISTER.json')
    assert len(duplicate['files'])==47
    duplicate_errors=[r['relative'] for r in duplicate['files'] if sha(Path(duplicate['path'])/r['relative'])!=r['duplicate_sha256']]
    assert not duplicate_errors
    slots=read(ROOT/'DCL-R6-B1-ApprovalGate/evidence/FUTURE_FILE_SLOTS.json')
    assert not Path(slots['future_review_root']).exists() and all(not Path(r['file']).exists() for r in slots['files'])
    bindings=read(E/'CONTRACT_BINDINGS.json')
    def bind(v):
        if isinstance(v,dict):
            if {'path','bytes','sha256'}<=set(v):
                p=Path(v['path']);assert sha(p)==v['sha256'] and p.stat().st_size==v['bytes']
            for item in v.values():bind(item)
        elif isinstance(v,list):
            for item in v:bind(item)
    bind(bindings)
    for p in (OUT/'proposals').glob('*.json'):
        d=read(p);assert all(d[k] is False for k in ('approved','user_approved','effective','runtime_enabled')) and d['user_decision'] is None
    for row in read(E/'READONLY_COMMAND_MANIFEST.json')['commands']:
        assert sha(row['stdout'])==row['stdout_sha256'] and sha(row['stderr'])==row['stderr_sha256']
    def link(n):return '['+n+']('+(OUT/n).as_posix()+')'
    prefix=(
        '## DCL-R6-TCBQ-READ-1 一次原生只读核验（2026-11-16）\n\n'
        '**主路线B：TCB_REQUIRES_ADDITIONAL_PROVIDER；B1_BLOCKED_BY_CLOSE_RESERVE。** '
        '已完成一次Ubuntu-24.04启动和单boot内21条客体只读命令，boot_id=a12376c0-ed20-4bb0-ab51-54dfb244c59c。'
        '启动前离线配置/身份核验通过；10运行时原件和42客体源码摘要匹配，未发现DCL业务自动运行。\n\n'
        '根FS为/dev/sdd ext4，RootIPC/BC/out同device2096。root保留块计数折合54975578112字节，'
        '旧账本已有块分配；VHDX动态虚拟1TiB，启动前宿主AllocationSize82377179136字节。'
        '通用Root供给、inode/metadata/temp与D:增长空间的B1排他仍缺，物理/见证provider均PROVIDER_NOT_QUALIFIED。'
        'STOP单位本次not-found，默认零ExecMain字段不作为Receiver退出证据。B_reserve/B_B1-close及独立Receiver留存provider均null。\n\n'
        '**独立形式化合同FORMAL_ONLY_CONTRACT_READY_FOR_APPROVAL，仅为政策/资格方案可审议。** '
        '资源、FD、文件/字节、输出失败和隔离scope已有显式待批条款；adapter/输入实例hash、完整树限额和监督/收尾资格仍待取得。'
        'FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED，FORMAL_ONLY_STATUS=UNRUN_PERMISSION，PASS_FORMAL_ONLY=[]。\n\n'
        'RESOURCE_GATE_PASS=NOT_OBTAINED，F1/F4=UNRUN_RESOURCE_GATE，MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE，'
        'PASS_BOUNDED=[]，STRICT_SEPARATION_INSTANCES=0，IMPLEMENTATION_GATE=CLOSED。'
        '源码/软件包/loader/系统配置/DCL服务动作/存储分配测试修改0，DCL业务/故障注入/F1/F4执行0，新T0/预算0。'
        '查询后宿主观察Stopped；本轮主动WSL关闭或重启0，单次启动授权已消耗。\n\n')
    specific={
        'CURRENT_VERDICT.md':'真实只读证据已取得；B1仍需额外受保护供给和独立留存责任。\n\n',
        'NEXT_ACTION.md':'结束重复平台/源码审查。分别审议B1新增TCB职责和独立形式化合同/资格准备；不自动重启WSL、部署或执行F1/F4。\n\n',
        'README.md':'本项目最新入口为READ1最终裁决、原生FS证据和独立形式化资源合同；所有新合同生效标志仍为false。\n\n',
        'DECISION_HISTORY.md':'本轮把guest FS、保留块、现有allocation、动态VHDX与systemd缺席单位分轴核实，历史裁决原文保持。\n\n'}
    ending=(link('READ1_FINAL_DECISION.md')+' · '+link('READ1_GUEST_FILESYSTEM_RESULTS.md')+' · '
        +link('FORMAL_ONLY_RESOURCE_CONTRACT.md')+' · '+link('FORMAL_ONLY_ADMISSION_REQUEST.md')+' · '
        +link('EVIDENCE_INDEX.md')+'\n\n下文完整保留此前导航原字节。\n\n---\n\n')
    nav=read(E/'NAV_BASELINE.json')['files'];assert len(nav)==4
    for item in nav:assert Path(item['path']).read_bytes()==Path(item['copy']).read_bytes() and sha(item['copy'])==item['sha256']
    nav_checks=[]
    for item in nav:
        p=Path(item['path']);old=Path(item['copy']).read_bytes();new=prefix+specific[p.name]+ending
        assert '不是' not in new;p.write_bytes(new.encode('utf-8')+old)
        assert p.read_bytes().endswith(old)
        target=E/'NAV_UPDATED_COPIES'/p.name;copy(p,target);assert sha(target)==sha(p)
        nav_checks.append({'path':str(p),'old_suffix_sha256':item['sha256'],'original_suffix_preserved':True,
            'current_sha256':sha(p),'current_copy':str(target)})
    save('FINAL_IMMUTABILITY_CHECK.json',{'all_prior_unchanged':11063,'user_named10898_preserved':10898,'latest165_preserved':165,
        'historical9867_preserved':9867,'prior_delivery1196_preserved':1196,'mismatches':mismatches,
        'missing':missing,'extra_outside_delivery':extra,'source_inputs64_unchanged':64,
        'prior_maintenance_objects8_preserved':8,'prior_contract_objects21_preserved':21,
        'prior_object_scope':'transitively checked in complete11063-file baseline','mispath47_preserved':47,
        'mispath_errors':duplicate_errors,'navigation':nav_checks,'prior_approval_bindings_preserved':True,
        'guest_image_entire_bytes_unchanged_claim':False,'authorized_OS_boot_effects':'separate from immutable host research/source evidence'})
    parsed=0
    for p in OUT.rglob('*.json'):read(p);parsed+=1
    for p in E.glob('*.py'):ast.parse(p.read_text(encoding='utf-8'))
    links=0;link_errors=[]
    for p in OUT.glob('*.md'):
        text=p.read_text(encoding='utf-8');assert '不是' not in text
        for value in re.findall(r'\]\(([^)]+)\)',text):
            links+=1;target=re.sub(r':\d+$','',value.strip('<>'))
            if not Path(target).is_file() and target!=rp.as_posix():link_errors.append((p.name,target))
    assert links==review['local_links_checked']==73 and not link_errors
    assert not list(OUT.rglob('__pycache__')) and not list(OUT.rglob('*.patch')) and not list(OUT.rglob('*.diff'))
    excluded={'READ1_MANIFEST.json','READ1_EVIDENCE.zip','READ1_EVIDENCE.zip.sha256','evidence/DELIVERY_CHECK.json'}
    members=[{'relative':p.relative_to(OUT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)}
        for p in sorted(OUT.rglob('*')) if p.is_file() and p.relative_to(OUT).as_posix() not in excluded]
    mp.write_text(json.dumps({'schema':'DCL-READ1-RESEARCH-MANIFEST/1','client_date':'2026-11-16',
        'status':'READONLY_PLATFORM_RESEARCH_DELIVERY','files':members,'excluded_from_preimages':sorted(excluded),
        'receipt_outside_archive':True,'DCL_runtime_seal':'NOT_APPLICABLE_NO_BUSINESS_RUN'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    with zipfile.ZipFile(zp,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for item in members:z.write(OUT/item['relative'],item['relative'])
        z.write(mp,mp.name)
    with zipfile.ZipFile(zp) as z:
        names=z.namelist();assert len(names)==len(set(names))==len(members)+1
        assert set(names)=={r['relative'] for r in members}|{mp.name}
        assert z.read(mp.name)==mp.read_bytes()
        for item in members:
            raw=z.read(item['relative']);assert len(raw)==item['bytes'] and hashlib.sha256(raw).hexdigest()==item['sha256']
    digest=sha(zp);sp.write_text(digest+'  READ1_EVIDENCE.zip\n',encoding='ascii')
    save('DELIVERY_CHECK.json',{'schema':'DCL-READ1-DELIVERY/1','client_date':'2026-11-16','timezone':'Asia/Shanghai',
        'status':'PASS_SINGLE_START_READONLY_RESEARCH_DELIVERY','reports':13,'supplementary':2,'answers':20,
        'main_route':'B','main_verdict':'TCB_REQUIRES_ADDITIONAL_PROVIDER','B1_admission':'B1_BLOCKED_BY_CLOSE_RESERVE',
        'physical_provider':'PROVIDER_NOT_QUALIFIED','witness_provider':'PROVIDER_NOT_QUALIFIED',
        'qualified_physical_count':0,'qualified_witness_count':0,'B_reserve':None,'B_B1_close':None,
        'formal_contract_verdict':'FORMAL_ONLY_CONTRACT_READY_FOR_APPROVAL','formal_scope':'policy/qualification-plan approval only; execution blocked',
        'authorized_target':'Ubuntu-24.04','startup_attempts':1,'guest_exec_invocations':1,
        'guest_boot_id':'a12376c0-ed20-4bb0-ab51-54dfb244c59c','guest_complete':True,'unexpected_DCL_autostart':False,
        'guest_commands':21,'host_read_queries':27,'all_registered_commands':49,'command_streams_SHA_verified':98,
        'guest_runtime_hashes_matched':10,'guest_source_hashes_matched':42,'WSL_shutdown_restart_calls':0,
        'post_state':'Stopped observed; exact automatic transition mechanism unmeasured',
        'all_prior_unchanged':11063,'user_named10898_preserved':10898,'latest165_preserved':165,
        'historical9867_preserved':9867,'prior_delivery1196_preserved':1196,'source_inputs64_unchanged':64,
        'historical_mismatches':mismatches,'extra_outside_delivery':extra,'navigation_old_suffixes':4,
        'prior_maintenance8_preserved':8,'prior_contract21_preserved':21,'mispath47_preserved':47,
        'prior_archive_members_rechecked':162,'prior_input_copies':len(copies),'contract_bindings':bindings,
        'source_edits':0,'package_or_loader_changes':0,'system_configuration_changes':0,'DCL_service_actions':0,
        'storage_allocation_tests':0,'new_TCB_mechanism_code':0,'DCL_business_runs':0,'native_faults':0,
        'F1_runs':0,'F4_runs':0,'formal_fixture_generation':0,'new_T0':None,'new_budget_account':None,
        'new_R':None,'new_execution_permission_beyond_READ1':False,'drafts_effective':False,'drafts_runtime_enabled':False,
        'RESOURCE_GATE_PASS':'NOT_OBTAINED','F1':'UNRUN_RESOURCE_GATE','F4':'UNRUN_RESOURCE_GATE',
        'MR_CROSS_INSTANCE_ADMISSION':'PROPOSED_NOT_EFFECTIVE','PASS_BOUNDED':[],
        'FORMAL_ONLY_RESOURCE_GATE':'NOT_OBTAINED','FORMAL_ONLY_STATUS':'UNRUN_PERMISSION','PASS_FORMAL_ONLY':[],
        'STRICT_SEPARATION_INSTANCES':0,'IMPLEMENTATION_GATE':'CLOSED','old_guards':'ADMIN256_NATIVE257_UNCHANGED',
        'native_DCL_seal':'NOT_APPLICABLE_NO_BUSINESS_INSTANCE','administrative_runtime_seal':'NOT_APPLICABLE_NO_DCL_ENTRY',
        'research_archive':'FULLY_READ_CRC_SIZE_SHA_SET_VERIFIED','JSON_parsed_before_manifest_and_receipt':parsed,
        'local_links_checked':links,'link_errors':link_errors,'manifest_files':len(members),'ZIP_members':len(names),
        'manifest_sha256':sha(mp),'ZIP_sha256':digest,'ZIP_bytes':zp.stat().st_size,'receipt_excluded_from_preimages':True,
        'utc_recorded':datetime.now(timezone.utc).isoformat(),'administrative_packaging_seconds':time.perf_counter()-tick})
    assert read(rp)['ZIP_sha256']==digest and read(mp)['files']==members
    print(json.dumps({'delivery':'PASS_READ1','reports':13,'answers':20,'boot_count':1,'guest_commands':21,
        'all_prior':11063,'source64':'UNCHANGED','main':'TCB_REQUIRES_ADDITIONAL_PROVIDER',
        'formal_contract':'READY_FOR_APPROVAL_ONLY','F1_F4':0,'ZIP_members':len(names),'ZIP_bytes':zp.stat().st_size,'ZIP_sha256':digest}))

if __name__=='__main__':main()
