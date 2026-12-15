"""Exercise the frozen independent readback's witness join in memory."""
import ast
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent


def need(value, label):
    if not value:
        raise ValueError(label)


def load(entry):
    raw = Path(entry['path']).read_bytes()
    need(len(raw) == entry['bytes'] and sha256(raw).hexdigest() == entry['sha256'], 'CHECK_PIN')
    return raw


def main():
    package = json.loads((HERE / 'package.frozen.json').read_bytes())
    publisher = load(package['publisher'])
    wrapper = load(package['wrapper'])
    tree = ast.parse(publisher)
    operation = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == 'external_exit')
    reader = compile(ast.Module(body=[operation], type_ignores=[]), '<frozen-witness-join>', 'exec')
    fixture_trusted = {'owner': 'S-1-5-32-544', 'protected': True, 'raw': b'FIXTURE_DESCRIPTOR',
                       'sha256': 'd2b1b68c9dd6b48e96c97e894e4dc2f4e2bbc0bf19bbbbc6d857c41e5d03a5d8'}
    output_path = HERE / 'publisher.stdout.raw'
    error_path = HERE / 'publisher.stderr.raw'
    lanes = {output_path: b'{"fixture":true}\n', error_path: b''}
    exit_path = Path(package['protected_exit_witness'])
    body = {'schema': 'g2-v591-protected-original-exit/1', 'native_exit': 0, 'parent_pid': 30756,
            'parent_created': '134406621264898708', 'publisher_source_sha256': package['publisher']['sha256'],
            'input_sha256': package['inputs']['sha256'], 'wrapper_source_sha256': package['wrapper']['sha256'],
            'child_pid': 2, 'child_created': '101', 'child_exited': '102', 'original_terminal': True,
            'original_close_returned': True, 'stdout_eof': True, 'stderr_eof': True, 'child_job': False,
            'child_image': r'C:\Program Files\Python314\python.exe', 'stdout_path': str(output_path), 'stderr_path': str(error_path),
            'stdout_bytes': len(lanes[output_path]), 'stderr_bytes': 0,
            'stdout_sha256': sha256(lanes[output_path]).hexdigest(), 'stderr_sha256': sha256(b'').hexdigest()}
    cases = (
        ('qualified_UTF8_paths', {}, {}, 'PASS'),
        ('legacy_ASCII_erasure', {'stdout_path': str(output_path).encode('ascii', 'replace').decode('ascii')}, {}, 'V591_OUTER_RAW_PATH'),
        ('wrong_wrapped_source', {'wrapper_source_sha256': '0' * 64}, {}, 'V591_TRUSTED_ORIGINAL_EXIT_REQUIRED'),
        ('missing_stderr_EOF', {'stderr_eof': False}, {}, 'V591_TRUSTED_ORIGINAL_EXIT_REQUIRED'),
        ('wrong_descriptor', {}, {'sha256': '0' * 64}, 'V591_EXACT_DOTNET_WITNESS_AUTHORITY'),
        ('wrong_stdout_digest', {'stdout_sha256': '0' * 64}, {}, 'V591_OUTER_RAW_CONTENT_BINDING'),
    )
    results = []
    for label, changes, acl_changes, expected in cases:
        witness = {**deepcopy(body), **changes}
        raw = json.dumps(witness, ensure_ascii=False).encode('utf-8')
        reads = iter((raw, b''))
        api = SimpleNamespace(open=lambda path, *_args, **_opts: path,
                              identity=lambda *_args: {'identity': 'MODEL', 'bytes': len(raw)},
                              descriptor=lambda _: {**fixture_trusted, **acl_changes},
                              allowed_mask=lambda *_args: 1179817,
                              read=lambda *_args: next(reads), source_end_identity=lambda *_args: None)
        content = {**lanes, Path(package['publisher']['path']): publisher, Path(package['wrapper']['path']): wrapper}
        scope = {'HERE': HERE, '__file__': package['publisher']['path'], 'EXIT_RECORD': exit_path,
                 'INPUT_SHA': package['inputs']['sha256'], 'Path': Path, 'need': need, 'sha256': sha256, 'json': json,
                 'sys': SimpleNamespace(argv=['fixture', '--independent-readback', package['wrapper']['sha256']]),
                 'owned_read': lambda _api, path, cap: content[path]}
        exec(reader, scope)
        try:
            actual = scope['external_exit'](SimpleNamespace(PYTHON=Path(body['child_image'])), api,
                                             SimpleNamespace(enter_context=lambda handle: handle), object())
            need(actual == witness, 'CHECK_WITNESS_RETURN')
        except ValueError as error:
            outcome = str(error)
        else:
            outcome = 'PASS'
        need(outcome == expected, f'WITNESS_FIXTURE:{label}:{outcome}')
        results.append({'case': label, 'verdict': outcome})
    report = {'schema': 'g2-v591-witness-join-controls/1', 'state': 'PASS_UTF8_WITNESS_JOIN_SIMULATION',
              'publisher': package['publisher'], 'wrapper': package['wrapper'], 'cases': results,
              'scope': 'actual reader predicate with simulated handles, ACL and successful original-exit fields',
              'protected_creates': 0, 'new_subject_starts': 0}
    with (HERE / 'witness_join.simulation.actual.json').open('x', encoding='utf-8', newline='\n') as out:
        json.dump(report, out, ensure_ascii=False, indent=2)
        out.write('\n')
    print(json.dumps({'state': report['state'], 'cases': len(results), 'protected_creates': 0, 'new_subject_starts': 0}))


if __name__ == '__main__':
    main()
