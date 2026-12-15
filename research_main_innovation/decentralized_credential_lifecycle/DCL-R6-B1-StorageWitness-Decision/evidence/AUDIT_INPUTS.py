"""Initialize immutable inputs for the authorized storage/witness review only."""
from pathlib import Path
import hashlib
import json
import shutil
import zipfile

ROOT = Path(r'D:\毕业设计\research_main_innovation\decentralized_credential_lifecycle')
PREVIOUS = ROOT / 'DCL-R6-B1-CloseReserve-Contract'
OUT = ROOT / 'DCL-R6-B1-StorageWitness-Decision'
E = OUT / 'evidence'
RUNTIME = Path(r'D:\毕业设计\DCL-R6-isolated-verification\ra01')
ISOLATED = RUNTIME.parent
NAV = ('CURRENT_VERDICT.md', 'NEXT_ACTION.md', 'README.md', 'DECISION_HISTORY.md')

def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))

def sha(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for data in iter(lambda: stream.read(1048576), b''):
            digest.update(data)
    return digest.hexdigest()

def record(path):
    path = Path(path)
    return {'path': str(path), 'bytes': path.stat().st_size, 'sha256': sha(path)}

def save(name, data):
    target = E / name
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

def copy(source, destination):
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, destination)

def main():
    assert not (E / 'INITIAL_CHECK.json').exists()
    earlier = read(PREVIOUS / 'evidence/ALL_PRIOR_BASELINE.json')['files']
    latest = [record(path) for path in sorted(PREVIOUS.rglob('*')) if path.is_file()]
    assert len(earlier) == 10595
    baseline = earlier + latest
    assert len(baseline) == len({item['path'] for item in baseline})
    for item in baseline:
        assert record(item['path']) == item, item['path']
    current = {str(path) for base in (ROOT, ISOLATED) for path in base.rglob('*')
               if path.is_file() and not path.is_relative_to(OUT)
               and not (path.parent == ROOT and path.name in NAV)}
    assert current == {item['path'] for item in baseline}
    save('ALL_PRIOR_BASELINE.json', {'historical_files': 9867,
        'previous_delivery_files': len(baseline) - 9867, 'latest_delivery_files': len(latest), 'files': baseline})
    sources = []
    lock = read(PREVIOUS / 'evidence/FROZEN_SOURCE_LOCK.json')
    for item in lock['files']:
        assert sha(item['path']) == item['sha256']
        destination = E / 'FROZEN_RUNTIME' / item['relative']
        copy(item['path'], destination)
        sources.append({**item, 'copy': str(destination)})
    assert len(sources) == 64
    save('FROZEN_SOURCE_LOCK.json', {'version': lock['version'], 'files': sources})
    nav = []
    for name in NAV:
        source = ROOT / name
        destination = E / 'NAV_ORIGINALS' / name
        copy(source, destination)
        nav.append({**record(source), 'copy': str(destination)})
    save('NAV_BASELINE.json', {'files': nav})
    copy(Path(r'C:\Users\a1887\.codex\attachments\9c3fb702-f39e-401f-bd5d-6091fa696c3d\Pasted text.txt'), E / 'TASK_REQUEST.txt')
    archive_path = PREVIOUS / 'B1CRC_EVIDENCE.zip'
    manifest_path = PREVIOUS / 'B1CRC_MANIFEST.json'
    assert sha(archive_path) == '35c4cdd5540e22479030b28521081d2d636e28b0e8839dfc19f8e959f7019128'
    manifest = read(manifest_path)
    with zipfile.ZipFile(archive_path) as archive:
        names = archive.namelist()
        assert len(names) == len(set(names)) == 152
        assert set(names) == {item['relative'] for item in manifest['files']} | {manifest_path.name}
        for item in manifest['files']:
            data = archive.read(item['relative'])
            assert len(data) == item['bytes'] and hashlib.sha256(data).hexdigest() == item['sha256']
            assert sha(PREVIOUS / item['relative']) == item['sha256']
        assert archive.read(manifest_path.name) == manifest_path.read_bytes()
    save('PREVIOUS_ARCHIVE_RECHECK.json', {'archive': record(archive_path), 'manifest': record(manifest_path),
        'members': 152, 'CRC_size_SHA_set_match': True})
    save('INITIAL_CHECK.json', {'all_prior_unchanged': len(baseline), 'historical_unchanged': 9867,
        'previous_delivery_unchanged': len(baseline) - 9867, 'frozen_source_inputs': 64,
        'runtime_imports': 0, 'source_edits': 0, 'WSL_calls': 0, 'dynamic_tests': 0, 'new_approval': False})
    print(json.dumps({'all_prior': len(baseline), 'latest_delivery': len(latest), 'source64': 'MATCH',
                      'previous_ZIP': '152_MEMBERS_VERIFIED', 'runtime_runs': 0}))

if __name__ == '__main__':
    main()
