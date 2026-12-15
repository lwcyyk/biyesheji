"""Administrative input lock for authorized read-only TCB qualification."""
from pathlib import Path
import hashlib
import json
import shutil
import zipfile

ROOT=Path(r'D:\毕业设计\research_main_innovation\decentralized_credential_lifecycle')
PREVIOUS=ROOT/'DCL-R6-B1-StorageWitness-Decision'
OUT=ROOT/'DCL-R6-TCB-Qualification'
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
    p=Path(path)
    return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def save(name,value):
    p=E/name;p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def copy(source,destination):
    p=Path(destination);p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,p)

def main():
    assert not(E/'INITIAL_CHECK.json').exists()
    old=read(PREVIOUS/'evidence/ALL_PRIOR_BASELINE.json')['files']
    current=[record(p) for p in sorted(PREVIOUS.rglob('*')) if p.is_file()]
    assert len(old)==10750 and len(current)==148
    baseline=old+current
    assert len(baseline)==len({r['path'] for r in baseline})==10898
    for item in baseline:assert record(item['path'])==item,item['path']
    actual={str(p) for base in(ROOT,ISOLATED) for p in base.rglob('*') if p.is_file()
        and not p.is_relative_to(OUT) and not(p.parent==ROOT and p.name in NAV)}
    assert actual=={r['path'] for r in baseline}
    save('ALL_PRIOR_BASELINE.json',{'historical9867':9867,'prior_deliveries':1031,'files':baseline})
    sources=[]
    lock=read(PREVIOUS/'evidence/FROZEN_SOURCE_LOCK.json')
    for item in lock['files']:
        assert sha(item['path'])==item['sha256']
        target=E/'FROZEN_RUNTIME'/item['relative'];copy(item['path'],target)
        sources.append({**item,'copy':str(target)})
    assert len(sources)==64
    save('FROZEN_SOURCE_LOCK.json',{'version':lock['version'],'files':sources})
    nav=[]
    for name in NAV:
        p=ROOT/name;target=E/'NAV_ORIGINALS'/name;copy(p,target)
        nav.append({**record(p),'copy':str(target)})
    save('NAV_BASELINE.json',{'files':nav})
    copy(Path(r'C:\Users\a1887\.codex\attachments\64878bd8-0757-4dbc-9c97-59043d548aac\Pasted text.txt'),E/'TASK_REQUEST.txt')
    archive_path=PREVIOUS/'B1SW_EVIDENCE.zip';manifest_path=PREVIOUS/'B1SW_MANIFEST.json'
    assert sha(archive_path)=='20496d6108c50a6971b6ee45c606729de0ea6a9d2f43b2c251b8817dd81bac04'
    manifest=read(manifest_path)
    with zipfile.ZipFile(archive_path) as z:
        names=z.namelist();assert len(names)==len(set(names))==145
        assert set(names)=={r['relative'] for r in manifest['files']}|{manifest_path.name}
        for item in manifest['files']:
            data=z.read(item['relative'])
            assert len(data)==item['bytes'] and hashlib.sha256(data).hexdigest()==item['sha256']
            assert sha(PREVIOUS/item['relative'])==item['sha256']
        assert z.read(manifest_path.name)==manifest_path.read_bytes()
    save('PREVIOUS_ARCHIVE_RECHECK.json',{'archive':record(archive_path),'manifest':record(manifest_path),
        'members':145,'CRC_size_SHA_set_match':True})
    save('INITIAL_CHECK.json',{'all_prior_unchanged':10898,'user_named_prior10750_preserved':10750,
        'latest_delivery148_preserved':148,'historical_unchanged':9867,'previous_deliveries_unchanged':1031,
        'frozen_sources':64,'source_edits':0,'DCL_runtime_imports':0,'dynamic_tests':0,'new_approval':False})
    print(json.dumps({'all_prior':10898,'latest_delivery':148,'frozen_sources':64,'archive_members':145}))

if __name__=='__main__':main()
