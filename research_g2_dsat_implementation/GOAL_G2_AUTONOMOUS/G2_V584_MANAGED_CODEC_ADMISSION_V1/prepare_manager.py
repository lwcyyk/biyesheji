"""Bind the checked source manifest to the existing manager source, with dispatch closed."""
import ast
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V577 = BASE / 'G2_V577_PRIVATE_OBSERVER_ENTRY_HOST_V1'
V583 = BASE / 'G2_V583_COMMAND_PRECREATE_V1'
ROLE_RUN = 'candidate-entry-birth-refusal-v584'
SDK_SHA = '1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d'


def ref(path, raw):
    return {'path': str(path), 'bytes': len(raw), 'sha256': sha256(raw).hexdigest()}


def read_ref(reference):
    path = Path(reference['path'])
    with path.open('rb', buffering=0) as handle:
        raw = handle.read(reference['bytes'] + 1)
    if ref(path, raw) != reference:
        raise ValueError(f'Source reference differs: {path.name}')
    return raw


def replace_one(source, before, after):
    if source.count(before) != 1:
        raise ValueError(f'Unexpected manager source anchor: {before[:80]}')
    return source.replace(before, after)


def write(path, raw):
    with path.open('xb') as handle:
        handle.write(raw)
    return ref(path, raw)


def serialize(value):
    return (json.dumps(value, ensure_ascii=True, indent=2) + '\n').encode('ascii')


def main():
    original = json.loads((V577 / 'package.frozen.v4.json').read_bytes())
    v583 = json.loads((BASE / 'G2_V583_PARTIAL_ACCEPTANCE_V1.json').read_bytes())
    plan = json.loads(read_ref(original['inputs']))
    manager_bytes = read_ref(original['management_host'])
    if original['management_host']['sha256'] != 'b652576b43f7e43d0629c3d0db00ebdf0ead445fe69749f7d3788d099f18c928':
        raise ValueError('Unexpected V577 management host')
    codec = json.loads(read_ref(v583['readonly_source_sample']))
    fragment = json.loads(read_ref(v583['runtime_manifest_fragment']))
    read_ref(v583['driver'])
    added = fragment['codec_additions']
    if fragment['runtime_sources'] != plan['runtime_sources'] + added or len(added) != 2:
        raise ValueError('V583 fragment exceeds the declared source delta')
    if [{key: row[key] for key in ('path', 'bytes', 'identity', 'sha256')} for row in codec['rows']] != added:
        raise ValueError('V583 authority does not match the manifest delta')
    plan['schema'] = 'g2-v584-private-observer-entry-candidate-source/1'
    plan['scope'] = ROLE_RUN
    plan['dispatch_enabled'] = False
    plan['candidate_attempt_remaining'] = 0
    plan['runtime_sources'] = fragment['runtime_sources']
    plan['runtime_source_count'] = codec['source_count']
    plan['runtime_body_bytes'] = codec['source_body_bytes']
    plan['command_codec_objects'] = codec['rows']
    plan['driver'] = v583['driver']
    input_path = HERE / 'inputs.source.v1.json'
    input_raw = serialize(plan)
    input_ref = ref(input_path, input_raw)

    manager = manager_bytes.decode('utf-8')
    for before, after in (
        ("DIRECTORY=BASE/'G2_NATIVE_FORMAL_ATTEMPT_577'", "DIRECTORY=BASE/'G2_NATIVE_FORMAL_ATTEMPT_584'"),
        ("INPUTS=HERE/'inputs.frozen.v4.json'", f"INPUTS=HERE/{input_path.name!r}"),
        ('INPUT_BYTES=51067', f"INPUT_BYTES={input_ref['bytes']}"),
        (f"INPUT_SHA={original['inputs']['sha256']!r}", f"INPUT_SHA={input_ref['sha256']!r}"),
        ("ROLE_RUN='candidate-entry-birth-refusal-v577'", f'ROLE_RUN={ROLE_RUN!r}'),
        ('def pin_source(stack,ref):', 'def pin_source(stack,ref,*,require_unique_link=False):'),
        ('before=api.identity(handle,path,require_unique_link=False)',
         'before=api.identity(handle,path,require_unique_link=require_unique_link)'),
        ('def duplicate_query(original,remote,label):',
         (HERE / 'source_custody.py').read_text(encoding='utf-8') + '\n\ndef duplicate_query(original,remote,label):'),
        ('def main():\n', "def main():\n"
         "    require(plan['dispatch_enabled'] is True and plan['candidate_attempt_remaining']==1,\n"
         "            'MANAGEMENT_SUCCESSOR_ADMISSION')\n"),
        ("'scope':'before private observer creation through actual terminal; trusted management bootstrap is separate'}",
         "'scope':'before private observer creation through actual terminal; trusted management bootstrap is separate',\n"
         "            'command_codec_objects':[row for _,row in codec_rows]}"),
    ):
        manager = replace_one(manager, before, after)
    begin = manager.index('        parents={}\n')
    end = manager.index("        result['source_guard_before_observer_create']", begin)
    manager = (manager[:begin] + '        source_rows, runtime_parents, codec_rows = pin_runtime_sources(held, ordinary, plan)\n'
               '        parent_rows.extend(runtime_parents)\n' + manager[end:])
    before = '        recheck(source_rows,parent_rows)'
    if manager.count(before) != 2:
        raise ValueError('Expected two source lifecycle rechecks')
    manager = manager.replace(before, '        recheck_runtime_sources(source_rows, parent_rows, codec_rows, ordinary)')
    manager_path = HERE / 'management_host.source.v1.py'
    tree = ast.parse(manager, filename=str(manager_path))
    compile(tree, str(manager_path), 'exec')
    original_functions = {n.name: ast.dump(n) for n in ast.parse(manager_bytes).body if isinstance(n, ast.FunctionDef)}
    derived_functions = {n.name: ast.dump(n) for n in tree.body if isinstance(n, ast.FunctionDef)}
    if {name for name, body in original_functions.items() if derived_functions[name] != body} != {'main', 'pin_source'}:
        raise ValueError('Unrelated manager functions changed')
    if manager.count('api.create_process(') != 1 or manager.count("'G2_NATIVE_FORMAL_ATTEMPT_577'"):
        raise ValueError('Manager launch path count or output scope changed')
    write(input_path, input_raw)
    manager_ref = write(manager_path, manager.encode('utf-8'))
    result = {'schema': 'g2-v584-managed-codec-source-package/1', 'state': 'BOUND_SOURCE_ONLY',
              'manager': manager_ref, 'inputs': input_ref, 'driver': v583['driver'],
              'previous_manager': original['management_host'], 'codec_source_sample': v583['readonly_source_sample'],
              'formal_native_starts': 0, 'dispatch_enabled': False, 'V577_candidate_remaining': 0,
              'successor_attempt_remaining': 0, 'candidate_roles_started': 0}
    write(HERE / 'package.source.v1.json', serialize(result))
    print(json.dumps({'state': result['state'], 'runtime_sources': plan['runtime_source_count'],
                      'manager_bytes': manager_ref['bytes'], 'manager_sha256': manager_ref['sha256']}))


if __name__ == '__main__':
    main()
