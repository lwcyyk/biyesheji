"""Administrative immutable input snapshot; no model/native execution."""
from pathlib import Path
import hashlib
import json
import shutil
import zipfile

ROOT=Path(r'D:\毕业设计\research_main_innovation\decentralized_credential_lifecycle')
PREVIOUS=ROOT/'DCL-R6-TCBQ-READ-1'
OUT=ROOT/'DCL-R6-FormalOnly-Admission'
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
    old=read(PREVIOUS/'evidence/ALL_PRIOR_BASELINE.json')['files']
    latest=[record(p) for p in sorted(PREVIOUS.rglob('*')) if p.is_file()]
    assert len(old)==11063 and len(latest)==266
    baseline=old+latest
    assert len(baseline)==len({r['path'] for r in baseline})==11329
    for r in baseline:assert record(r['path'])==r,r['path']
    actual={str(p) for base in(ROOT,ISOLATED) for p in base.rglob('*') if p.is_file()
        and not p.is_relative_to(OUT) and not(p.parent==ROOT and p.name in NAV)}
    assert actual=={r['path'] for r in baseline}
    save('ALL_PRIOR_BASELINE.json',{'historical9867':9867,'prior_deliveries1462':1462,'files':baseline})
    sources=[];lock=read(PREVIOUS/'evidence/FROZEN_SOURCE_LOCK.json')
    for r in lock['files']:
        assert sha(r['path'])==r['sha256']
        target=E/'FROZEN_RUNTIME'/r['relative'];copy(r['path'],target)
        sources.append({**r,'copy':str(target)})
    assert len(sources)==64
    save('FROZEN_SOURCE_LOCK.json',{'version':lock['version'],'files':sources})
    nav=[]
    for name in NAV:
        p=ROOT/name;target=E/'NAV_ORIGINALS'/name;copy(p,target)
        nav.append({**record(p),'copy':str(target)})
    save('NAV_BASELINE.json',{'files':nav})
    request=Path(r'C:\Users\a1887\.codex\attachments\c7c7d9d3-ac3f-4075-9868-441156497e9d\已粘贴的文本.txt')
    copy(request,E/'TASK_REQUEST.txt')
    save('AUTHORIZATION_BINDING.json',{'task_request':record(E/'TASK_REQUEST.txt'),
        'FO_P1_user_policy_approval_text':'本次批准的政策范围仅限冻结有限模型的独立验证。',
        'policy_approval_record_authorized':True,'static_admission_review_authorized':True,
        'model_execution_authorized':False,'model_changes_authorized':False,
        'new_resource_supervisor_authorized':False,'new_adapter_implementation_authorized':False,
        'new_WSL_batch_authorized':False,'B1_engineering_reaudit_authorized':False})
    mp=PREVIOUS/'READ1_MANIFEST.json';zp=PREVIOUS/'READ1_EVIDENCE.zip'
    assert sha(zp)=='a431ca63f592302841a29bfa30f5a8bfdc4d2dc64f907b0d89121c96f95c5999'
    manifest=read(mp)
    with zipfile.ZipFile(zp) as z:
        names=z.namelist();assert len(names)==len(set(names))==263
        assert set(names)=={r['relative'] for r in manifest['files']}|{mp.name}
        assert z.read(mp.name)==mp.read_bytes()
        for r in manifest['files']:
            raw=z.read(r['relative']);assert len(raw)==r['bytes'] and hashlib.sha256(raw).hexdigest()==r['sha256']
            assert sha(PREVIOUS/r['relative'])==r['sha256']
    save('PREVIOUS_ARCHIVE_RECHECK.json',{'archive':record(zp),'manifest':record(mp),'members':263,'CRC_size_SHA_set_match':True})
    inputs=[(PREVIOUS,n) for n in ('READ1_FINAL_DECISION.md','FORMAL_ONLY_RESOURCE_CONTRACT.md','FORMAL_ONLY_ADMISSION_REQUEST.md')]
    inputs +=[(ROOT/'DCL-R6-TCB-Qualification',n) for n in ('FORMAL_ONLY_VERIFICATION_PROPOSAL.md','FINAL_DECISION.md')]
    inputs +=[(ROOT/'DCL-R6-ResidualBounds-Decision','FINAL_DECISION.md'),
        (ROOT/'DCL-R6-B1-StorageWitness-Decision','FINAL_DECISION.md'),
        (PREVIOUS,'evidence/FORMAL_MODEL_INPUT_LOCK.json'),(PREVIOUS,'evidence/CONTRACT_BINDINGS.json'),
        (PREVIOUS,'proposals/FORMAL_ONLY_RESOURCE_CONTRACT_DRAFT.json')]
    inputs +=[(ROOT/'DCL-R6',n) for n in ('R6_EXECUTION_MANIFEST.md','R6_RESOURCE_CALIBRATION_REPORT.md',
        'R6_F1_SPECIFICATION.md','R6_F4_SPECIFICATION.md','R6_FORMAL_MODEL_MAPPING.md','evidence/stage_B/RUN_RESULTS.json')]
    copied=[]
    for base,relative in inputs:
        p=base/relative;target=E/'PRIOR_INPUT_COPIES'/base.name/relative;copy(p,target);assert sha(p)==sha(target)
        copied.append({'original':record(p),'copy':str(target)})
    save('PRIOR_INPUT_COPY_LOCK.json',{'priority_reports':7,'files':copied})
    save('INITIAL_CHECK.json',{'all_prior_unchanged':11329,'user_named11063_preserved':11063,'latest266_preserved':266,
        'historical9867_preserved':9867,'prior_delivery1462_preserved':1462,'frozen_sources':64,
        'DCL_or_model_imports':0,'source_edits':0,'WSL_calls':0,'new_policy_approval':'FO-P1 scope only'})
    print(json.dumps({'old_files':11329,'latest':266,'source64':'MATCH','previous_ZIP_members':263}))

if __name__=='__main__':main()
