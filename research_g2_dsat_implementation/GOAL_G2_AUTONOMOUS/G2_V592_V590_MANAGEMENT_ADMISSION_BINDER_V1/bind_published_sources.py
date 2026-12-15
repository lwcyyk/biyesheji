"""Read back V591 and prepare the closed V590 management input and launcher source."""
import ast
from contextlib import ExitStack
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import types


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
CODE = Path(r'D:\G2-CC02-FormalHostCode-V1')
SITE = BASE / 'G2_V591_NATIVE_V590_PROTECTED_PUBLICATION_V1'
OLD = BASE / 'G2_V584_MANAGED_CODEC_ADMISSION_V1'
ROLE_SET = ('P', 'S', 'ROOT', 'Entry', 'issuer', 'Observer')
FIVE_ROLES = frozenset(ROLE_SET) - {'P'}
CODE_DESCRIPTOR = '226a6add4c98313094c94a82945235a9c4a03bf7ba46659b746d5d199ef812b2'


def require(condition, label):
    if not condition:
        raise ValueError(label)


def ref(path, raw):
    return {'path': str(path), 'bytes': len(raw), 'sha256': sha256(raw).hexdigest()}


def checked(reference):
    path = Path(reference['path'])
    with path.open('rb', buffering=0) as source:
        raw = source.read(reference['bytes'] + 1)
    require(ref(path, raw) == reference, f'BOUND_ARTIFACT_CHANGED:{path.name}')
    return raw


def fixed(path, length, digest):
    return {'path': str(path), 'bytes': length, 'sha256': digest}


def frozen_plans():
    publication_ref = fixed(SITE / 'package.frozen.json', 2591,
                            'b2bc33fa3c0a0bf9b0f6ee3757a32f9ed350e01994b57d5ef69201de6db0338a')
    manager_ref = fixed(OLD / 'package.source.v1.json', 1673,
                        '4d317543c3c84f6fc62b5b2aa3a3737df66910af079e8af03cec8032fabac8f8')
    publication = json.loads(checked(publication_ref))
    manager = json.loads(checked(manager_ref))
    inputs = json.loads(checked(publication['inputs']))
    old_plan = json.loads(checked(manager['inputs']))
    require(tuple(r['role'] for r in inputs['entries']) == ROLE_SET and len(old_plan['runtime_sources']) == 166,
            'BINDER_STAGED_CATALOGUES')
    require(publication['formal_native_starts'] == 0 and old_plan['dispatch_enabled'] is False and
            all(value is None for value in old_plan['formal_approved_resources'].values()), 'BINDER_NO_PREAPPROVAL')
    return publication, inputs, manager, old_plan, {'publication': publication_ref, 'manager': manager_ref}


def classify_authority(entry, actual):
    source = entry['frozen_source']
    require(Path(actual['path']) == Path(entry['protected_target']) and Path(actual['path']).parent == CODE and
            actual['bytes'] == source['bytes'] and actual['sha256'] == source['sha256'] and
            re.fullmatch('[0-9a-f]{48}', actual['identity']) and actual['directory'] is False and
            actual['owner'] == 'S-1-5-32-544' and actual['descriptor_sha256'] == CODE_DESCRIPTOR and
            actual['ordinary_maximum'] == 1179817 and actual['eof'] is True,
            'BINDER_OBJECT_REFERENCE_OR_AUTHORITY')
    return {**actual, 'role': entry['role'], 'descriptor_protected': True, 'readback_state': 'PASS'}


def bind_plan(old, entries, prior, independent, current):
    require(tuple(item['role'] for item in entries) == ROLE_SET and len(prior) == len(independent) == len(current) == 6,
            'BINDER_COMPLETE_ROLES')
    updated = {}
    for entry, old_row, reread_row, actual in zip(entries, prior, independent, current, strict=True):
        require(old_row['same_original_handle'] is True and old_row['original_closed'] is True and
                old_row['role'] == reread_row['role'] == entry['role'], 'BINDER_ORIGINAL_OBJECT_RECORD')
        checked_row = classify_authority(entry, actual)
        for claimed in (old_row, reread_row):
            require(all(claimed[key] == checked_row[key] for key in
                        ('identity', 'path', 'bytes', 'descriptor_sha256', 'sha256', 'ordinary_maximum', 'owner')) and
                    claimed['eof'] is True, 'BINDER_PUBLICATION_OR_READBACK_OBJECT_MISMATCH')
        updated[entry['role']] = checked_row
    require(len({value['identity'] for value in updated.values()}) == 6, 'BINDER_PROTECTED_TARGET_ALIAS')
    plan = deepcopy(old)
    prior_by_id = {row['identity']: row['role'] for row in plan['observer_source_records'] if row['role'] in FIVE_ROLES}
    require(len(prior_by_id) == 5 and len(set(updated[role]['identity'] for role in FIVE_ROLES) & set(prior_by_id)) == 0,
            'BINDER_OLD_IMAGE_ID_REUSE')

    def use(role):
        return {name: updated[role][name] for name in ('path', 'identity', 'bytes', 'sha256')}

    runtime = [use(prior_by_id[row['identity']]) if row['identity'] in prior_by_id else row
               for row in plan['runtime_sources']]
    runtime.append(use('P'))
    require(len({row['identity'] for row in runtime}) == len({row['path'].casefold() for row in runtime}) == len(runtime) == 167,
            'BINDER_RUNTIME_IDENTITY_SET')
    replacement = [updated[row['role']] if row['role'] in FIVE_ROLES else row for row in plan['observer_source_records']]
    require({row['role'] for row in replacement} == (FIVE_ROLES | {'SDK', 'Python'}), 'BINDER_OBSERVER_ROLE_SET')
    plan.update(schema='g2-v592-P14-management-bound-source/1', scope='candidate-entry-birth-refusal-v592',
                runtime_sources=runtime, runtime_source_count=len(runtime),
                runtime_body_bytes=sum(row['bytes'] for row in runtime), observer_source_records=replacement,
                P_source_guard=updated['P'], protected_role_objects=[updated[role] for role in ROLE_SET],
                dispatch_enabled=False, candidate_attempt_remaining=0, formal_native_starts=0)
    return plan


def derive_manager(manager, input_ref):
    template = checked(manager['manager']).decode('utf-8')

    def one(old, new):
        nonlocal template
        require(template.count(old) == 1, f'BINDER_MANAGER_TEMPLATE:{old[:64]}')
        template = template.replace(old, new)

    one("DIRECTORY=BASE/'G2_NATIVE_FORMAL_ATTEMPT_584'", "DIRECTORY=BASE/'G2_NATIVE_FORMAL_ATTEMPT_592'")
    one("INPUTS=HERE/'inputs.source.v1.json'", "INPUTS=HERE/'inputs.bound.v1.json'")
    one(f"INPUT_BYTES={manager['inputs']['bytes']}", f"INPUT_BYTES={input_ref['bytes']}")
    one(f"INPUT_SHA={manager['inputs']['sha256']!r}", f"INPUT_SHA={input_ref['sha256']!r}")
    one("ROLE_RUN='candidate-entry-birth-refusal-v584'", "ROLE_RUN='candidate-entry-birth-refusal-v592'")
    one('g2_native_source_issuer_v572.exe', 'g2_native_source_issuer_v590.exe')
    one('g2_native_entry_authority_v572.exe', 'g2_native_entry_authority_v590.exe')
    one('    return guards\n', '''    for row in plan['protected_role_objects']:
        path = os.path.normcase(row['path'])
        source = by_path.get(path)
        require(source is not None and path not in guards and
                all(source[key] == row[key] for key in ('identity', 'bytes', 'sha256')) and
                row['owner'] in SD_OWNERS and not row['ordinary_maximum'] & 0xD0156,
                'MANAGEMENT_PROTECTED_ROLE_RUNTIME_JOIN')
        guards[path] = row
    require(len(guards) == 8, 'MANAGEMENT_ROLE_AUTHORITY_SET')
    return guards
''')
    one("and len(codec_rows) == 2, 'MANAGEMENT_FULL_SOURCE_SET'", "and len(codec_rows) == 8, 'MANAGEMENT_FULL_SOURCE_SET'")
    one("'command_codec_objects':[row for _,row in codec_rows]", "'authority_checked_source_objects':[row for _,row in codec_rows]")
    tree = ast.parse(template)
    compile(tree, '<V592-manager-source-only>', 'exec')
    main = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'main')
    require('MANAGEMENT_SUCCESSOR_ADMISSION' in ast.get_source_segment(template, main.body[0]),
            'BINDER_DISPATCH_GATE_MOVED')
    return template.encode('utf-8')


def snapshot_read(api, held, path, cap):
    handle = held.enter_context(api.open(path, 0x80020080, share=1))
    identity = api.identity(handle, path)
    require(0 < identity['bytes'] <= cap, 'BINDER_RECORD_WIDTH')
    raw = api.read(handle, identity['bytes'])
    require(len(raw) == identity['bytes'] and not api.read(handle, 1), 'BINDER_RECORD_EOF')
    api.source_end_identity(handle, identity)
    return raw


class ReaderArguments:
    def __init__(self, wrapper_sha):
        self.argv = ['V592-read-only', '--independent-readback', wrapper_sha]

    def __getattr__(self, name):
        return getattr(sys, name)


def collect(publication, inputs):
    publisher_ref = publication['publisher']
    publisher = types.ModuleType('_v592_bound_v591_publisher')
    publisher.__file__ = publisher_ref['path']
    exec(compile(checked(publisher_ref), publisher.__file__, 'exec'), publisher.__dict__)
    publisher.sys = ReaderArguments(publication['wrapper']['sha256'])
    pub = publisher.publisher()
    sdk, api = publisher.api_for(pub)

    with ExitStack() as held:
        held.callback(publisher.retain_if_unknown, api)
        actor, ordinary = held.enter_context(pub.ordinary_actor(sdk, api))
        parents = pub.parents(api, held, ordinary)
        official_raw = snapshot_read(api, held, SITE / 'publication.actual.json', 16384)
        independent_raw = snapshot_read(api, held, SITE / 'independent_readback.actual.json', 32768)
        official, independent = json.loads(official_raw), json.loads(independent_raw)
        witness = publisher.external_exit(pub, api, held, ordinary)
        official_sha = sha256(official_raw).hexdigest()
        require(official['state'] == 'PASS_PUBLICATION_CURRENT_SIX_ONLY' and official['intents'] ==
                official['returned_creates'] == 6 and official['formal_native_starts'] == official['role_starts'] == 0,
                'BINDER_PUBLICATION_STATE')
        require(independent['state'] == 'PASS_INDEPENDENT_READBACK_CURRENT_SIX_ONLY' and
                independent['formal_native_starts'] == 0 and independent['independent_exit'] == witness and
                independent['meter_snapshot_before_final_record']['live_handles'] == 0 and
                independent['publication_sha256'] == witness['publication_sha256'] == official_sha and
                witness['publication_path'] == str(SITE / 'publication.actual.json') and
                witness['child_pid'] == official['publisher_identity']['pid'] and
                str(witness['child_created']) == str(official['publisher_identity']['created']), 'BINDER_EXIT_RECEIPT_JOIN')
        actual = []
        for row in inputs['entries']:
            path = Path(row['protected_target'])
            handle = held.enter_context(api.open(path, 0x80020080, share=1))
            record = pub.target_facts(api, handle, path, ordinary)
            require(record['bytes'] == row['frozen_source']['bytes'], 'BINDER_PROTECTED_FILE_WIDTH')
            record.update(sha256=pub.hash_exact(api, handle, record['bytes']), eof=True)
            actual.append((handle, record))
        for handle, record in actual:
            api.source_end_identity(handle, record)
        for handle, expected, before in parents:
            require(pub.parent_facts(api, expected[0], handle, expected, ordinary) == before, 'BINDER_PARENT_CHANGED')
    require(api.budget.live_handles == 0 and not api.budget.retained, 'BINDER_CLOSE')
    return official['objects'], independent['objects'], [row for _, row in actual], {
        'ordinary_actor': actor, 'witness': witness,
        'publication': ref(SITE / 'publication.actual.json', official_raw),
        'independent_readback': ref(SITE / 'independent_readback.actual.json', independent_raw),
        'meter': api.budget.snapshot()}


def save(path, data):
    with path.open('xb') as out:
        out.write(data)


def main():
    publication, inputs, manager, old, links = frozen_plans()
    prerequisites = [SITE / 'publication.actual.json', SITE / 'independent_readback.actual.json',
                     Path(publication['protected_exit_witness'])]
    missing = [str(path) for path in prerequisites if not path.is_file()]
    if missing:
        print(json.dumps({'state': 'WAITING_FOR_ACTUAL_V591_PUBLICATION_AND_READBACK', 'missing': missing,
                          'bound_plan_created': False, 'formal_native_starts': 0}), flush=True)
        return 3

    issued, independent, actual, receipt = collect(publication, inputs)
    plan = bind_plan(old, inputs['entries'], issued, independent, actual)
    plan['previous_published_sources'] = plan['published_sources']
    plan['published_sources'] = receipt['independent_readback']
    plan_path = HERE / 'inputs.bound.v1.json'
    plan_raw = (json.dumps(plan, ensure_ascii=True, indent=2) + '\n').encode('ascii')
    plan_ref = ref(plan_path, plan_raw)
    manager_path = HERE / 'management_host.bound.v1.py'
    manager_raw = derive_manager(manager, plan_ref)
    report = {'schema': 'g2-v592-V590-managed-bound-source-verification/1', 'state': 'ACTUAL_BINDING_SOURCE_ONLY',
              'checked_frozen_inputs': links, 'protected_objects': actual, 'ordinary_terminal_join': receipt,
              'input': plan_ref, 'manager_source': ref(manager_path, manager_raw), 'dispatch_enabled': False,
              'candidate_attempt_remaining': 0, 'formal_native_starts': 0, 'formal_native_remaining': 1}
    save(plan_path, plan_raw)
    save(manager_path, manager_raw)
    save(HERE / 'actual_binding.json', (json.dumps(report, ensure_ascii=True, indent=2) + '\n').encode('ascii'))
    print(json.dumps({'state': report['state'], 'runtime_sources': plan['runtime_source_count'], 'dispatch_enabled': False}))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
