"""Lock immutable research inputs before the authorized READ1 preflight."""
from pathlib import Path
import hashlib
import json
import shutil
import zipfile

ROOT=Path(r'D:\毕业设计\research_main_innovation\decentralized_credential_lifecycle')
PREVIOUS=ROOT/'DCL-R6-TCB-Qualification'
OUT=ROOT/'DCL-R6-TCBQ-READ-1'
E=OUT/'evidence'
RUNTIME=Path(r'D:\毕业设计\DCL-R6-isolated-verification\ra01')
ISOLATED=RUNTIME.parent
NAV=('CURRENT_VERDICT.md','NEXT_ACTION.md','README.md','DECISION_HISTORY.md')
def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):h.update(block)
    return h.hexdigest()
def record(path):
    p=Path(path);return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def save(name,value):
    p=E/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def copy(source,target):
    p=Path(target);p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,p)

def main():
    assert not(E/'INITIAL_CHECK.json').exists()
    prior=read(PREVIOUS/'evidence/ALL_PRIOR_BASELINE.json')['files']
    latest=[record(p) for p in sorted(PREVIOUS.rglob('*')) if p.is_file()]
    assert len(prior)==10898 and len(latest)==165
    baseline=prior+latest
    assert len(baseline)==len({r['path'] for r in baseline})==11063
    for item in baseline:assert record(item['path'])==item,item['path']
    actual={str(p) for base in(ROOT,ISOLATED) for p in base.rglob('*') if p.is_file()
        and not p.is_relative_to(OUT) and not(p.parent==ROOT and p.name in NAV)}
    assert actual=={r['path'] for r in baseline}
    save('ALL_PRIOR_BASELINE.json',{'historical9867':9867,'prior_deliveries':1196,'files':baseline})
    frozen=[];lock=read(PREVIOUS/'evidence/FROZEN_SOURCE_LOCK.json')
    for item in lock['files']:
        assert sha(item['path'])==item['sha256']
        target=E/'FROZEN_RUNTIME'/item['relative'];copy(item['path'],target)
        frozen.append({**item,'copy':str(target)})
    assert len(frozen)==64
    save('FROZEN_SOURCE_LOCK.json',{'version':lock['version'],'files':frozen})
    navigation=[]
    for name in NAV:
        p=ROOT/name;target=E/'NAV_ORIGINALS'/name;copy(p,target)
        navigation.append({**record(p),'copy':str(target)})
    save('NAV_BASELINE.json',{'files':navigation})
    request=Path(r'C:\Users\a1887\.codex\attachments\6b0098d5-7f10-419d-a37c-99f568f7f538\已粘贴的文本.txt')
    copy(request,E/'TASK_REQUEST.txt')
    save('AUTHORIZATION_SCOPE.json',{'task_request':record(E/'TASK_REQUEST.txt'),
        'controlled_Ubuntu2404_start_authorized_max':1,'start_conditional_on_identity_and_side_effect_gate':True,
        'read_only_guest_queries_authorized':True,'source_changes':False,'system_configuration_changes':False,
        'DCL_service_actions':False,'storage_test_writes':False,'fault_injection':False,
        'new_T0_budget':False,'formal_model_execution':False,'WSL_shutdown_restart':False})
    mp=PREVIOUS/'TCBQ_MANIFEST.json';zp=PREVIOUS/'TCBQ_EVIDENCE.zip'
    assert sha(zp)=='9ed0bf75636aaab5e83e3beabdaa0f5d3fb77c30f77b2a37ccd1947134b1aa2d'
    manifest=read(mp)
    with zipfile.ZipFile(zp) as z:
        names=z.namelist();assert len(names)==len(set(names))==162
        assert set(names)=={r['relative'] for r in manifest['files']}|{mp.name}
        assert z.read(mp.name)==mp.read_bytes()
        for item in manifest['files']:
            raw=z.read(item['relative'])
            assert len(raw)==item['bytes'] and hashlib.sha256(raw).hexdigest()==item['sha256']
            assert sha(PREVIOUS/item['relative'])==item['sha256']
    save('PREVIOUS_ARCHIVE_RECHECK.json',{'archive':record(zp),'manifest':record(mp),'members':162,'CRC_size_SHA_set_match':True})
    inputs=[(PREVIOUS,n) for n in ('FINAL_DECISION.md','B1_TCB_CONTRACT_APPROVAL.md','PHYSICAL_RESERVE_CAPABILITY.md',
        'INDEPENDENT_EXIT_WITNESS_CAPABILITY.md','TCB_RESOURCE_AND_TRUST_DELTA.md','CONTROLLED_NATIVE_PROBE_REQUEST.md',
        'FORMAL_ONLY_VERIFICATION_PROPOSAL.md')]
    storage=ROOT/'DCL-R6-B1-StorageWitness-Decision'
    inputs +=[(storage,n) for n in ('FINAL_DECISION.md','B1_PHYSICAL_PROVIDER_INVENTORY.md','B1_INDEPENDENT_EXIT_WITNESS.md',
        'B1_FAILURE_DOMAIN_ANALYSIS.md','B1_MINIMAL_CONTRACT_APPROVAL.md')]
    inputs +=[(ROOT/'DCL-R6-B1-CloseReserve-Contract','FINAL_DECISION.md')]
    inputs +=[(PREVIOUS,'evidence/'+n) for n in ('HOST_WSL_REGISTRATION.json','HOST_TARGET_PATHS.json','HOST_FILESYSTEM_METADATA.json',
        'FORMAL_SOURCE_DEPENDENCIES.json','FORMAL_STATIC_SCOPE_AND_COUNTS.json','CONTRACT_BINDINGS.json','NEXT_READ_ONLY_QUERY_REQUEST.json')]
    inputs +=[(PREVIOUS,'proposals/'+n) for n in ('FORMAL_ONLY_CONTRACT_DRAFT.json','B1_TCB_CONTRACT_DRAFT.json','INDEPENDENT_APPROVALS_DRAFT.json')]
    copied=[]
    for base,relative in inputs:
        source=base/relative;target=E/'PRIOR_INPUT_COPIES'/base.name/relative;copy(source,target)
        assert sha(source)==sha(target)
        copied.append({'original':record(source),'copy':str(target)})
    save('PRIOR_INPUT_COPY_LOCK.json',{'priority_reports':13,'files':copied})
    save('INITIAL_CHECK.json',{'all_prior_unchanged':11063,'user_named10898_preserved':10898,'latest165_preserved':165,
        'historical9867_preserved':9867,'prior_delivery_files1196_preserved':1196,'frozen_sources':64,
        'source_edits':0,'DCL_imports':0,'new_execution_approvals_other_than_READ1':False})
    print(json.dumps({'old_files':11063,'latest_delivery':165,'frozen':64,'archive_members':162,'copied_inputs':len(copied)}))

if __name__=='__main__':main()
