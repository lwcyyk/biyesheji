"""Administrative policy/admission archive; no model or platform execution."""
from pathlib import Path
from datetime import datetime,timezone
import ast
import hashlib
import json
import re
import time
import zipfile
from INITIALIZE_ADMISSION import ROOT,PREVIOUS,OUT,E,ISOLATED,NAV,read,sha,save,copy

def main():
    tick=time.perf_counter()
    mp=OUT/'FOA_MANIFEST.json';zp=OUT/'FOA_EVIDENCE.zip';sp=OUT/'FOA_EVIDENCE.zip.sha256';rp=E/'DELIVERY_CHECK.json'
    assert all(not p.exists() for p in (mp,zp,sp,rp))
    review=read(E/'DELIVERABLE_REVIEW.json');assert review['status']=='PASS_STATIC_ADMISSION_ARTIFACTS_ONLY'
    assert review['reports']==12 and review['answers']==20
    policy=read(OUT/'proposals/FO_P1_POLICY_APPROVAL.json')
    assert all(policy[k] is True for k in ('approved','user_approved','effective')) and policy['runtime_enabled'] is False
    assert policy['exact_user_text'] in (E/'TASK_REQUEST.txt').read_text(encoding='utf-8')
    for n in ('FO_P2_RESOURCE_CONTRACT_REVIEW.json','FO_P3_EXECUTION_AUTHORIZATION_DRAFT.json'):
        d=read(OUT/'proposals'/n)
        assert all(d[k] is False for k in ('approved','user_approved','effective','runtime_enabled')) and d['user_decision'] is None
    bindings=read(E/'APPROVAL_OBJECT_BINDINGS.json')
    def check_binding(v):
        if isinstance(v,dict):
            if {'path','bytes','sha256'}<=set(v):
                p=Path(v['path']);assert p.stat().st_size==v['bytes'] and sha(p)==v['sha256']
            for item in v.values():check_binding(item)
        elif isinstance(v,list):
            for item in v:check_binding(item)
    check_binding(bindings)
    baseline=read(E/'ALL_PRIOR_BASELINE.json')['files'];assert len(baseline)==len({r['path'] for r in baseline})==11329
    mismatches=[]
    for r in baseline:
        p=Path(r['path'])
        if not p.is_file() or p.stat().st_size!=r['bytes'] or sha(p)!=r['sha256']:mismatches.append(str(p))
    assert not mismatches,mismatches
    actual={str(p) for base in(ROOT,ISOLATED) for p in base.rglob('*') if p.is_file()
        and not p.is_relative_to(OUT) and not(p.parent==ROOT and p.name in NAV)}
    expected={r['path'] for r in baseline};extra=sorted(actual-expected);missing=sorted(expected-actual)
    assert not extra and not missing,(extra,missing)
    frozen=read(E/'FROZEN_SOURCE_LOCK.json')['files'];assert len(frozen)==64
    for r in frozen:assert sha(r['path'])==sha(r['copy'])==r['sha256']
    copies=read(E/'PRIOR_INPUT_COPY_LOCK.json')['files']
    for r in copies:assert sha(r['original']['path'])==sha(r['copy'])==r['original']['sha256']
    history=read(E/'HISTORICAL_RESOURCE_LOCK.json')['files']
    for r in history:assert sha(r['path'])==sha(r['copy'])==r['sha256']
    changes=read(E/'INFRASTRUCTURE_CHANGE_REQUEST.json')
    assert not Path(changes['future_root']).exists() and all(not Path(r['file']).exists() for r in changes['files'])
    oldslots=read(ROOT/'DCL-R6-B1-ApprovalGate/evidence/FUTURE_FILE_SLOTS.json')
    assert not Path(oldslots['future_review_root']).exists() and all(not Path(r['file']).exists() for r in oldslots['files'])
    duplicate=read(ROOT/'DCL-R6-batch02-Perf/evidence/DUPLICATE_REGISTER.json');assert len(duplicate['files'])==47
    duplicate_errors=[r['relative'] for r in duplicate['files'] if sha(Path(duplicate['path'])/r['relative'])!=r['duplicate_sha256']]
    assert not duplicate_errors,duplicate_errors
    decision=read(E/'FINAL_MACHINE_DECISION.json')
    assert decision['verdict']=='FORMAL_ONLY_ADMISSION_BLOCKED' and decision['missing_runtime_JSON']==92
    def link(n):return '['+n+']('+(OUT/n).as_posix()+')'
    common=(
        '## DCL-R6-FormalOnly-Admission 独立有限模型政策与准入（2026-11-16）\n\n'
        '**FO-P1=USER_APPROVED_SCOPE_ONLY；正式执行FORMAL_ONLY_ADMISSION_BLOCKED。** '
        '本轮按用户明确文本记录FORMAL_ONLY_BOUNDED_CHECK政策批准，approved/effective=true仅为政策，runtime_enabled=false。'
        'FO-P2资源未生效，FO-P3=PREPARED_NOT_SUBMITTABLE，模型执行许可未取得。\n\n'
        '已锁9份源码、15F1与77F4逐测试配方；92份运行输入JSON未找到，真实输入SHA保持null。'
        'COST1正模型z+fee修正保持，stagewise max仅为mutant。F1属性按实际编码子断言限定，F4参考仅h0/1/2；不扩成原生或无限状态证明。\n\n'
        'FO-1/6=PASS_STATIC，FO-2/3/5=BLOCKED，FO-4/7=CONDITIONAL_PASS。'
        '完整FO监督器资格0，强制父/collector/流/停止字段及输出profile未闭合。旧标量journal下界367N；'
        '满百万次已完成标量前缀需至少367000000字节，超过待批212MiB包络，不能直接套用旧账；未声称模型实际达到该前缀。\n\n'
        '八个PROPOSED_ABSENT基础设施文件、12项资源负向规格、独立oracle与首失败stage barrier差异已形成许可准备；代码实现0。'
        'FORMAL_ONLY_RESOURCE_GATE=NOT_OBTAINED，FORMAL_ONLY_STATUS=UNRUN_PERMISSION，PASS_FORMAL_ONLY=[]。'
        'RESOURCE_GATE_PASS=NOT_OBTAINED，F1/F4=UNRUN_RESOURCE_GATE，PASS_BOUNDED=[]。\n\n'
        'B1工程冻结：TCB_REQUIRES_ADDITIONAL_PROVIDER，B1_BLOCKED_BY_CLOSE_RESERVE，B_reserve/B_B1-close=null，'
        'MR_CROSS_INSTANCE_ADMISSION=PROPOSED_NOT_EFFECTIVE。原256/257守卫及D1/D2保持。'
        'STRICT_SEPARATION_INSTANCES=0，IMPLEMENTATION_GATE=CLOSED；模型/夹具调用、WSL/平台查询、新批次/T0/账均0。\n\n')
    specific={
        'CURRENT_VERDICT.md':'政策批准、资源资格、代码实施和模型执行分别记录；当前实际运行未准入。\n\n',
        'NEXT_ACTION.md':'不重复FO-P1政策审批。下一步先审精确基础设施/输入物化许可与强制资源/输出缺项，之后另审资格及FO-P3；无自动执行。\n\n',
        'README.md':'最新入口为本轮最终裁决、政策批准、资源/证据缺口与兼容差异。\n\n',
        'DECISION_HISTORY.md':'本轮首次记录用户FO-P1政策批准，并量化旧标量账367N字节兼容性约束；历史所有待批对象原字节保留。\n\n'}
    ending=(link('FINAL_DECISION.md')+' · '+link('FORMAL_ONLY_POLICY_APPROVAL.md')+' · '
        +link('FORMAL_ONLY_EVIDENCE_CONTRACT.md')+' · '+link('FORMAL_ONLY_COMPATIBILITY_AUDIT.md')+' · '
        +link('EVIDENCE_INDEX.md')+'\n\n下文完整保留此前导航原字节。\n\n---\n\n')
    nav=read(E/'NAV_BASELINE.json')['files'];assert len(nav)==4
    for r in nav:assert Path(r['path']).read_bytes()==Path(r['copy']).read_bytes() and sha(r['copy'])==r['sha256']
    nav_checks=[]
    for r in nav:
        p=Path(r['path']);old=Path(r['copy']).read_bytes();prefix=common+specific[p.name]+ending
        assert '不是' not in prefix;p.write_bytes(prefix.encode('utf-8')+old);assert p.read_bytes().endswith(old)
        target=E/'NAV_UPDATED_COPIES'/p.name;copy(p,target);assert sha(target)==sha(p)
        nav_checks.append({'path':str(p),'old_suffix_sha256':r['sha256'],'original_suffix_preserved':True,
            'current_sha256':sha(p),'current_copy':str(target)})
    save('FINAL_IMMUTABILITY_CHECK.json',{'all_prior_unchanged':11329,'user_named11063_preserved':11063,'READ1_delivery266_preserved':266,
        'historical9867_preserved':9867,'prior_delivery1462_preserved':1462,'mismatches':mismatches,'missing':missing,
        'extra_outside_delivery':extra,'frozen64_unchanged':64,'prior_maintenance8_preserved':8,'prior_contract21_preserved':21,
        'prior_check_scope':'complete11329-file inherited baseline covers historical objects transitively',
        'mispath47_preserved':47,'mispath_errors':duplicate_errors,'navigation':nav_checks,
        'prior_approval_objects_preserved':True,'new_FO_infrastructure_directory_created':False})
    parsed=0
    for p in OUT.rglob('*.json'):read(p);parsed+=1
    for p in E.glob('*.py'):ast.parse(p.read_text(encoding='utf-8'))
    links=0;errors=[]
    for p in OUT.glob('*.md'):
        content=p.read_text(encoding='utf-8');assert '不是' not in content
        for value in re.findall(r'\]\(([^)]+)\)',content):
            links+=1;target=re.sub(r':\d+$','',value.strip('<>'))
            if not Path(target).is_file() and target!=rp.as_posix():errors.append((p.name,target))
    assert links==review['local_links_checked']==80 and not errors
    assert not list(OUT.rglob('__pycache__')) and not list(OUT.rglob('*.patch')) and not list(OUT.rglob('*.diff'))
    excluded={'FOA_MANIFEST.json','FOA_EVIDENCE.zip','FOA_EVIDENCE.zip.sha256','evidence/DELIVERY_CHECK.json'}
    members=[{'relative':p.relative_to(OUT).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)}
        for p in sorted(OUT.rglob('*')) if p.is_file() and p.relative_to(OUT).as_posix() not in excluded]
    mp.write_text(json.dumps({'schema':'DCL-FOA-RESEARCH-MANIFEST/1','client_date':'2026-11-16',
        'status':'STATIC_POLICY_AND_ADMISSION_DELIVERY_ONLY','files':members,'excluded_from_preimages':sorted(excluded),
        'receipt_outside_archive':True,'runtime_seal':'NOT_APPLICABLE_NO_EXECUTION'},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    with zipfile.ZipFile(zp,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for r in members:z.write(OUT/r['relative'],r['relative'])
        z.write(mp,mp.name)
    with zipfile.ZipFile(zp) as z:
        names=z.namelist();assert len(names)==len(set(names))==len(members)+1
        assert set(names)=={r['relative'] for r in members}|{mp.name}
        assert z.read(mp.name)==mp.read_bytes()
        for r in members:
            raw=z.read(r['relative']);assert len(raw)==r['bytes'] and hashlib.sha256(raw).hexdigest()==r['sha256']
    digest=sha(zp);sp.write_text(digest+'  FOA_EVIDENCE.zip\n',encoding='ascii')
    save('DELIVERY_CHECK.json',{'schema':'DCL-FOA-DELIVERY/1','client_date':'2026-11-16','timezone':'Asia/Shanghai',
        'status':'PASS_STATIC_ADMISSION_RESEARCH_DELIVERY','task_status':'AUTHORIZED_POLICY_AND_STATIC_ADMISSION_REVIEW_COMPLETE',
        'verdict':'FORMAL_ONLY_ADMISSION_BLOCKED','FO_P1':'USER_APPROVED_SCOPE_ONLY','FO_P1_policy_effective':True,
        'FO_P1_runtime_enabled':False,'FO_P2':'BLOCKED_NOT_EFFECTIVE','FO_P3':'PREPARED_NOT_SUBMITTABLE',
        'reports':12,'supplementary':2,'answers':20,'source_review_files':9,'F1_recipes':15,'F4_recipes':77,
        'materialized_inputs_missing':92,'F1_property_rows':8,'resource_requirement_rows':16,
        'resource_negative_specs':12,'compatibility_gaps':6,'proposed_absent_infrastructure_files':8,
        'known_runtime_input_result_paths':196,'old_scalar_journal_min_per_visit':367,'old_scalar_fullcap_journal_min_bytes':367000000,
        'fullcap_reachability_claim':False,'output_bound':'FORMAL_ONLY_OUTPUT_BOUND_UNRESOLVED',
        'all_prior_unchanged':11329,'user_named11063_preserved':11063,'READ1_delivery266_preserved':266,
        'historical9867_preserved':9867,'prior_delivery1462_preserved':1462,'frozen_source_inputs64_unchanged':64,
        'historical_mismatches':mismatches,'extra_outside_delivery':extra,'old_nav_suffixes_preserved':4,
        'prior_maintenance8_preserved':8,'prior_contract21_preserved':21,'mispath47_preserved':47,
        'prior_archive_members_rechecked':263,'prior_inputs_copied':len(copies),'approval_bindings':bindings,
        'new_policy_approval_authority':'explicit current user instruction only','resource_approved':False,
        'execution_approved':False,'infrastructure_implementation_approved':False,
        'model_imports':0,'fixture_calls':0,'F1_runs':0,'F4_runs':0,'reference_or_replay_runs':0,
        'resource_tests_executed':0,'source_edits':0,'new_adapter_or_supervisor_code':0,'D1_D2_edits':0,
        'WSL_calls':0,'platform_queries':0,'B1_platform_or_source_reaudit':0,'new_batch':None,'T0':None,'deadline':None,'new_budget':None,
        'FORMAL_ONLY_RESOURCE_GATE':'NOT_OBTAINED','FORMAL_ONLY_STATUS':'UNRUN_PERMISSION','PASS_FORMAL_ONLY':[],
        'RESOURCE_GATE_PASS':'NOT_OBTAINED','F1':'UNRUN_RESOURCE_GATE','F4':'UNRUN_RESOURCE_GATE','PASS_BOUNDED':[],
        'B1':'B1_BLOCKED_BY_CLOSE_RESERVE','B_reserve':None,'B_B1_close':None,'MR':'PROPOSED_NOT_EFFECTIVE',
        'old_capacity_guards':'ADMIN256_NATIVE257_UNCHANGED','STRICT_SEPARATION_INSTANCES':0,'IMPLEMENTATION_GATE':'CLOSED',
        'native_and_runtime_admin_seal':'NOT_APPLICABLE_NO_EXECUTION','research_archive':'FULLY_READ_CRC_SIZE_SHA_SET_VERIFIED',
        'JSON_parsed_before_manifest_and_receipt':parsed,'local_links_checked':links,'link_errors':errors,
        'manifest_files':len(members),'ZIP_members':len(names),'manifest_sha256':sha(mp),'ZIP_sha256':digest,'ZIP_bytes':zp.stat().st_size,
        'receipt_excluded_from_preimages':True,'same_evidence_reaudit':'STOP_AFTER_DELIVERY_UNTIL_NEW_PERMISSION_OR_MATERIAL_EVIDENCE',
        'utc_recorded':datetime.now(timezone.utc).isoformat(),'administrative_packaging_seconds':time.perf_counter()-tick})
    assert read(rp)['ZIP_sha256']==digest and read(mp)['files']==members
    print(json.dumps({'delivery':'PASS_STATIC_ONLY','reports':12,'answers':20,'old_files':11329,'source64':'UNCHANGED',
        'policy':'APPROVED_SCOPE_ONLY','resource':'BLOCKED','execution':'NOT_AUTHORIZED','model_runs':0,
        'ZIP_members':len(names),'ZIP_bytes':zp.stat().st_size,'ZIP_sha256':digest}))

if __name__=='__main__':main()
