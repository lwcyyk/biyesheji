"""Reconcile archived W receipt, witness, inventory and named I/O without dispatch."""
import ast
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
CALL_REFERENCE = 10000
READ_REFERENCE = 32 * 1024 * 1024
W_ROOT = BASE / 'G2_V500_R56_V26_VOLUME_ROOT_GUARD_COMPONENT_V1'
SCOPE_PATH = BASE / 'G2_V472_R56_V26_PROTECTED_BOOTSTRAP_OBSERVATION_V1' / 'scope.json'
TARGET = Path(r'D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V26\targeted_validator.py')


def check(condition, label):
    if not condition:
        raise ValueError(label)


def ref(path, raw):
    return {'path': str(path), 'bytes': len(raw), 'sha256': sha256(raw).hexdigest()}


def read_locked(reference):
    path = Path(reference['path'])
    with path.open('rb', buffering=0) as stream:
        raw = stream.read(reference['bytes'] + 1)
    check(ref(path, raw) == reference, f'Changed evidence: {path.name}')
    return raw


def fixed(path, length, digest):
    return {'path': str(path), 'bytes': length, 'sha256': digest}


def read_json(reference):
    return json.loads(read_locked(reference))


def normalized(path):
    return str(path).replace('/', '\\').casefold()


def named_read_counts(outer_source, w_source, target_source, scope, outer, observed, witness):
    outer_tree = ast.parse(outer_source)
    locked_catalogue = next(n.value for n in outer_tree.body if isinstance(n, ast.Assign)
                            and isinstance(n.targets[0], ast.Name) and n.targets[0].id == 'LOCKS')
    keyed = {key.id: ast.literal_eval(value)[0] for key, value in zip(locked_catalogue.keys, locked_catalogue.values)
             if isinstance(key, ast.Name)}
    # Six direct locked reads are outside the outer SDK charge. PROBE is hashed
    # by the SDK source guard and is not a seventh direct locked read here.
    direct_outer = ('SDK', 'SCOPE', 'RUNTIME', 'V26', 'OUTER_SOURCE', 'GUARD_SOURCE')
    outer_bytes = sum(keyed[name] + 1 for name in direct_outer)
    w_tree = ast.parse(w_source)
    w_main = next(node for node in w_tree.body if isinstance(node, ast.FunctionDef) and node.name == 'main')
    w_locked_sites = [node for node in ast.walk(w_main) if isinstance(node, ast.Call)
                      and isinstance(node.func, ast.Name) and node.func.id == 'locked']
    check(len(w_locked_sites) == 4, 'W_DIRECT_READ_CALL_SITES')
    w_sizes = [ast.literal_eval(node.args[1]) for node in w_locked_sites if isinstance(node.args[1], ast.Constant)]
    w_sizes.append(scope['loader']['bytes'])
    check(sorted(w_sizes) == [1516, 6341, 39527, 200249], 'W_DIRECT_READ_WIDTHS')
    w_bytes = sum(size + 1 for size in w_sizes)
    w_locked = next(node for node in w_tree.body if isinstance(node, ast.FunctionDef) and node.name == 'locked')
    w_fstat_sites = [node for node in ast.walk(w_locked) if isinstance(node, ast.Call)
                     and isinstance(node.func, ast.Attribute) and node.func.attr == 'fstat']
    check(len(w_fstat_sites) == 2, 'W_DIRECT_FSTAT_SITES')
    # PRE_IO starts with the loader bytes. Budget io is a different counter in
    # this W fixture, initialized empty and attached after the four direct reads.
    target_text = target_source.decode('utf-8')
    check('"read_bytes": _DIRECT_COMPONENTS["loader_charge"]["read_bytes"]' in target_text,
          'W_LOADER_BYTE_CARRY')
    budget_attachment = next(node.lineno for node in ast.walk(w_main) if isinstance(node, ast.Assign)
                             and isinstance(node.targets[0], ast.Attribute) and node.targets[0].attr == 'ACTIVE_BUDGET')
    check(max(node.lineno for node in w_locked_sites) < budget_attachment, 'W_DIRECT_PRE_BUDGET_SCOPE')
    mapping = observed['post_T01_mappings']
    meter = outer['named_budget']
    parts = [
        {'owner': 'guard_sdk', 'calls': meter['calls'] + meter['tail_calls'],
         'read_requested': meter['read_requests'] + meter['tail_read_requests']},
        {'owner': 'W_fixture_and_explicit_source', 'calls': observed['budget']['io'],
         'read_requested': observed['explicit_source']['read_bytes']},
        {'owner': 'W_loader_calls_already_in_explicit_source_bytes', 'calls': observed['loader_charge']['io'],
         'read_requested': 0},
        {'owner': 'W_post_T01_image_observation',
         'calls': mapping['abi_calls'] + mapping['file_opens'] + mapping['handle_closes'],
         'read_requested': mapping['read_requests']},
        {'owner': 'guard_system_input_documents', **outer['system_input_meter'],
         'read_requested': outer['system_input_meter']['read_requests']},
        {'owner': 'guard_direct_locked_reads', 'calls': 3 * len(direct_outer), 'read_requested': outer_bytes},
        {'owner': 'W_direct_locked_reads', 'calls': (3 + len(w_fstat_sites)) * len(w_locked_sites), 'read_requested': w_bytes},
    ]
    old = witness['partial_joint_account']
    missing = len(w_locked_sites) * len(w_fstat_sites)
    named_calls = sum(row['calls'] for row in parts)
    read_requested = sum(row['read_requested'] for row in parts)
    check(named_calls - missing == old['named_calls'] and read_requested == old['read_requested_bytes'],
          'V501_OLD_PARTIAL_SUBTOTAL_RECONSTRUCTION')
    return {'owners': parts, 'historical_named_call_subtotal': old['named_calls'], 'omitted_W_fstat_calls': missing,
            'corrected_named_call_subtotal': named_calls, 'read_requested_subtotal': read_requested,
            'scope': 'selected V500/V501 component operations; bootstrap and full failure/launcher expenses open'}


def variant_and_inventory_join(rows, inventory, observed):
    variants = [row['variant_id'] for row in rows]
    check(len(variants) == len(set(variants)) == 20 and variants == observed['variants'], 'W_VARIANT_ORDER')
    check(len({item.split('/')[0] for item in variants}) == 14, 'W_TEMPLATE_COUNT')
    expected_sizes = {}
    expected_denials = set()
    counts = Counter()
    for row in rows:
        variant = row['variant_id']
        retained_name = variant.replace('/', '__')
        witness = row['witness']
        check(row['result']['status'] == 'PASS' and witness['variant_id'] == variant and
              witness['observation_complete'] is True, 'W_VARIANT_WITNESS')
        for event in witness['events']:
            counts[event['event']] += 1
            if event['event'] == 'WRITE_ADMISSION_REFUSED':
                expected_denials.add(f"{retained_name}\\{event['artifact']}")
        for leaf, size in witness['output_charges'].items():
            check(Path(leaf).name == leaf, 'W_ARTIFACT_LEAF')
            expected_sizes[f'{retained_name}\\{leaf}'] = size
    check((counts['INJECTED_FAILURE'], counts['SYNTHETIC_CALLBACK'], counts['RESULT_CONTAINER_CAPTURED'],
           sum(counts.values())) == (37, 66, 20, 1121), 'W_RAW_EVENT_TOTALS')

    paths = {row['relative']: row for row in inventory['files']}
    check(len(paths) == len(inventory['files']) == 77 and
          set(inventory['directories']) == {'.', *(name.replace('/', '__') for name in variants)}, 'W_INVENTORY_SHAPE')
    journal = paths.pop('LOCAL_CONTROL_FLOW_WITNESS.jsonl')
    check(set(paths) == set(expected_sizes), 'W_OUTPUT_FILE_SET')
    refused = {}
    for name, declared in expected_sizes.items():
        retained = paths[name]
        check(retained['link_count'] == 1, 'W_OUTPUT_LINK_COUNT')
        if declared != retained['bytes']:
            check(retained['bytes'] == 0 and retained['sha256'] == sha256(b'').hexdigest() and
                  name in expected_denials and declared > 0, 'W_OUTPUT_WIDTH_UNEXPLAINED')
            refused[name] = declared
    check(set(refused) == expected_denials and len(refused) == 2, 'W_REFUSED_ARTIFACT_SET')
    payload = sum(expected_sizes.values()) + journal['bytes']
    retained_bytes = sum(row['bytes'] for row in inventory['files'])
    check(payload == observed['budget']['payload'] == 324220 and
          retained_bytes == inventory['total_retained_bytes'] == payload - sum(refused.values()), 'W_PAYLOAD_JOIN')
    return {'templates': 14, 'variants': len(variants), 'events': sum(counts.values()),
            'injections': counts['INJECTED_FAILURE'], 'callbacks': counts['SYNTHETIC_CALLBACK'],
            'artifact_count': len(paths) + 1, 'payload_charged_bytes': payload, 'retained_bytes': retained_bytes,
            'zero_byte_refused_artifacts': refused, 'journal_inventory_row': journal}


def six_origin_join(row, historical, sources, images):
    pinned_by_path = {normalized(source['path']): source for source in sources}
    origins = {item['module']: item['path'] for item in row['origins']}
    mapped = {normalized(image['path']): image for image in images}
    joined = {}
    for name, info in historical['six_sources'].items():
        old = info['protected_guard_pin']
        path = normalized(old['path'])
        current = pinned_by_path[path]
        check(normalized(origins[name]) == path and all(current[key] == old[key] for key in
              ('identity', 'bytes', 'sha256')), 'W_T01_HELD_ORIGIN_JOIN')
        outcome = {'path': old['path'], 'identity': old['identity'], 'bytes': old['bytes'], 'sha256': old['sha256']}
        if name in ('_bz2', '_lzma'):
            check(mapped[path]['identity'] == old['identity'] and mapped[path]['status'] == 0, 'W_T01_NATIVE_BACKING_JOIN')
            outcome['mapping_status'] = 0
        joined[name] = outcome
    check(len(joined) == 6 and sum('mapping_status' in row for row in joined.values()) == 2, 'W_T01_SIX_SOURCE_SET')
    return joined


def main():
    v501_ref = fixed(BASE / 'G2_V501_PARTIAL_ACCEPTANCE_V1.json', 14143,
                     '24443901802da859064527a0a31eb1702adc005e90c243afe8500d2858731bef')
    v433_ref = fixed(BASE / 'G2_V433_R56_T01_SCOPED_READBACK_V1.json', 9483,
                     'b59cb7a834e902ce9f1528742ae69092cbc8c2c7ff6b8f43865aeb758b8a9d83')
    target_ref = fixed(TARGET, 88271, '08d2b291e00a6db61c517553396b0cc359c9a4a572fba32ed4a89b9603715fe5')
    accepted = read_json(v501_ref)['R56']
    outer = read_json(accepted['raw'])
    w = outer['W']
    out, err = [read_locked(reference) for reference in accepted['W_streams']]
    check(bytes.fromhex(w['stdout_hex']) == out and bytes.fromhex(w['stderr_hex']) == err == b'', 'W_RAW_STREAM_JOIN')
    observed = json.loads(out)
    check(observed == w['observed'] and w['birth'] == accepted['W_birth'] and w['terminal'] == accepted['W_terminal']
          and w['birth']['pid'] == w['terminal']['pid'] == observed['pid'] and w['birth']['created'] == w['terminal']['created']
          and w['exit'] == 0 and w['original_process_closed'] and w['terminal']['same_original_handle']
          and all(row['EOF'] and not row['issue'] for row in w['streams']) and outer['terminal_recheck']
          and not observed['formal_main_called'], 'W_ORIGINAL_TERMINAL_JOIN')
    journal = read_locked(accepted['witness'])
    check(observed['journal'] == accepted['witness'] and w['journal_readback']['sha256'] == sha256(journal).hexdigest(),
          'W_JOURNAL_HASH_JOIN')
    inventory_ref = accepted['retained_output_readback']['inventory']
    inventory = read_json(inventory_ref)
    rows = [json.loads(line) for line in journal.splitlines()]
    holdings = variant_and_inventory_join(rows, inventory, observed)
    id_hex = w['journal_identity']
    after = holdings['journal_inventory_row']
    check(after['file_index'] == str(int.from_bytes(bytes.fromhex(id_hex[16:]), 'little')) and
          after['device'] == int(id_hex[:16], 16) and after['sha256'] == accepted['witness']['sha256'] and
          after['bytes'] == len(journal), 'W_JOURNAL_ORIGINAL_PHYSICAL_JOIN')
    component_scope = read_json(accepted['scope_file'])
    check(component_scope['sources']['w_probe.py']['sha256'] == accepted['W_probe']['sha256'] and
          component_scope['sources']['observe.py']['sha256'] == accepted['observer']['sha256'],
          'W_COMPONENT_SCOPE_SOURCE_BINDINGS')
    scope_ref = fixed(SCOPE_PATH, 39527, '0382070dacaec6455a757cd11d7d4fbd64820e0ef97826c8c8c54e0f5e2b7a0a')
    scope = read_json(scope_ref)
    six = six_origin_join(rows[0], read_json(v433_ref), scope['sources'], observed['post_T01_mappings']['rows'])
    counts = named_read_counts(read_locked(accepted['observer']), read_locked(accepted['W_probe']),
                               read_locked(target_ref), scope, outer, observed, accepted)
    min_file_calls = 3 * holdings['artifact_count']
    inventory_calls = inventory['named_calls']
    inventory_bytes = inventory['read_requested_bytes']
    directories = len(inventory['directories'])
    files = holdings['artifact_count']
    check(inventory_calls == 3 * directories - 1 + 7 * files == 601 and
          inventory_bytes == holdings['retained_bytes'] + files == 321924, 'W_INVENTORY_METER_JOIN')
    combined_calls = counts['corrected_named_call_subtotal'] + inventory_calls
    combined_reads = counts['read_requested_subtotal'] + inventory_bytes
    result = {'schema': 'g2-v586-r56-w-evidence-and-cost-join/1', 'state': 'R56_COMPONENT_ARCHIVE_JOIN_AND_R2_CORRECTION',
              'historical': {'V501': v501_ref, 'V433': v433_ref, 'V472_source_scope': scope_ref,
                             'V500_component_scope': accepted['scope_file'], 'V500_outer': accepted['raw'],
                             'W_streams': accepted['W_streams'], 'W_journal': accepted['witness'], 'inventory': inventory_ref},
              'W_pid': observed['pid'], 'W_creation_filetime': str(w['birth']['created']),
              'W_exit': 0, 'W_dual_EOF': True, 'W_original_closed': True,
              'same_W_T01_origin_and_extension_join': six, 'same_W_archive': holdings, 'corrected_named_costs': counts,
              'post_terminal_inventory': {'calls': inventory_calls, 'read_requested': inventory_bytes,
                                          'file_open_read_close_floor': min_file_calls},
              'conditional_unchanged_R2_reference_comparison': {'call_reference': CALL_REFERENCE,
                   'read_reference_bytes': READ_REFERENCE, 'partial_plus_inventory_calls': combined_calls,
                   'call_gap': combined_calls - CALL_REFERENCE, 'partial_plus_inventory_reads': combined_reads,
                   'read_gap': combined_reads - READ_REFERENCE,
                   'partial_plus_only_independent_per_file_open_read_close': counts['corrected_named_call_subtotal'] + min_file_calls,
                   'per_file_route_call_gap': counts['corrected_named_call_subtotal'] + min_file_calls - CALL_REFERENCE},
              'scope': 'same ordinary W fixture and separate current-output inventory; physical journal join only; module origin is not consumed bytecode proof',
              'formal_R56': 'NOT_RUN', 'formal_28_54': 'NOT_RUN', 'formal_native_starts': 0,
              'actual_formal_excess': 'UNKNOWN', 'new_subject_starts': 0, 'formal_source_credit': 0}
    with (HERE / 'archive_cost_join.actual.json').open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(result, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    print(json.dumps({'state': result['state'], 'counts': counts['corrected_named_call_subtotal'],
                      'reference': result['conditional_unchanged_R2_reference_comparison'], 'new_subject_starts': 0}))


if __name__ == '__main__':
    main()
