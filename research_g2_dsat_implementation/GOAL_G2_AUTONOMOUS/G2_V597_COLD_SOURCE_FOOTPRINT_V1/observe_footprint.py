"""Record the actual ordinary cold capsule selection while its full source set is held."""
import ast
from hashlib import sha256
import json
from pathlib import Path
import types


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V584 = BASE / 'G2_V584_MANAGED_CODEC_ADMISSION_V1'
REFERENCE = 32 * 1024 * 1024
COLLECTOR = r'''
# All of these modules are already imported by the capsule. Both provider APIs
# query this process only. Record image paths, without mapping a replacement.
from ctypes import wintypes as _wat
_kernel = ctypes.WinDLL(r'C:\Windows\System32\kernel32.dll', use_last_error=True)
_modules = (_wat.HMODULE * 96)()
_required = _wat.DWORD()
_enum = _kernel.K32EnumProcessModulesEx
_enum.argtypes = [_wat.HANDLE, ctypes.c_void_p, _wat.DWORD, ctypes.POINTER(_wat.DWORD), _wat.DWORD]
_enum.restype = _wat.BOOL
_get_name = _kernel.K32GetModuleFileNameExW
_get_name.argtypes = [_wat.HANDLE, _wat.HMODULE, _wat.LPWSTR, _wat.DWORD]
_get_name.restype = _wat.DWORD
_current = api.GetCurrentProcess()
assert _enum(_current, ctypes.byref(_modules), ctypes.sizeof(_modules), ctypes.byref(_required), 3)
assert 0 < _required.value <= ctypes.sizeof(_modules) and not _required.value % ctypes.sizeof(_wat.HMODULE)
_loaded = []
for _i in range(_required.value // ctypes.sizeof(_wat.HMODULE)):
    _name = ctypes.create_unicode_buffer(512)
    _length = _get_name(_current, _modules[_i], _name, len(_name))
    assert 0 < _length < len(_name)
    _loaded.append(_name.value)
_py = []
for _name, _module in tuple(sys.modules.items()):
    _origin = getattr(getattr(_module, '__spec__', None), 'origin', None)
    _file = getattr(_module, '__file__', None)
    if _origin not in ('built-in', 'frozen') and isinstance(_file, str) and _file and not _file.startswith('<'):
        _py.append({'module':_name, 'origin':_file, 'cache_candidate':getattr(_module,'__cached__',None)})
readback = {'observed_code_opens': _code_open_events, 'module_origin_rows': _py, 'mapped_image_paths': _loaded,
            'scope':'ordinary exact-driver capsule definitions and UTF16 preflight; initial bootstrap and Native body excluded'}
'''


def require(ok, label):
    if not ok:
        raise ValueError(label)


def ref(path, raw):
    return {'path': str(path), 'bytes': len(raw), 'sha256': sha256(raw).hexdigest()}


def checked(reference):
    path = Path(reference['path'])
    with path.open('rb', buffering=0) as source:
        raw = source.read(reference['bytes'] + 1)
    require(ref(path, raw) == reference, f'FROZEN_SOURCE:{path.name}')
    return raw


def pinned(path, digest):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == digest, f'FROZEN_SOURCE:{path.name}')
    return raw


def key(path):
    return str(Path(path)).casefold()


def run_guarded_observer():
    previous = V584 / 'check_manager_binding.py'
    raw = pinned(previous, '04c50bb1133cfcf080ec1113f4d08d537339438e16b47d39525f7b356698602a')
    text = raw.decode('utf-8')
    marker = 'print(json.dumps({\'state\':\'PASS_BOUND_CAPSULE_DEFINITIONS_AND_CODEC\','
    require(text.count(marker) == 1 and text.count("HERE/'manager_binding.actual.json'") == 0 and
            text.count("HERE / 'manager_binding.actual.json'") == 1, 'V584_CONTROL_SOURCE_ANCHORS')
    text = text.replace(marker, COLLECTOR + '\n' + marker)
    text = text.replace("'driver_source_open_count':len(_code_open_events),'issuer_starts':api.budget.process_starts}",
                        "'driver_source_open_count':len(_code_open_events),'issuer_starts':api.budget.process_starts,'footprint':readback}")
    text = text.replace("HERE / 'manager_binding.actual.json'", f'Path({str(HERE / "cold_capsule.raw.json")!r})')
    tree = ast.parse(text)
    scope = types.ModuleType('_v597_v584_readonly_control')
    scope.__file__ = str(previous)
    exec(compile(tree, str(previous), 'exec'), scope.__dict__)
    scope.main()
    return ref(previous, raw)


def file_request(rows):
    return {'objects': len(rows), 'body_bytes': sum(row['bytes'] for row in rows),
            'file_read_plus_EOF_requested': sum(row['bytes'] + 1 for row in rows)}


def main():
    baseline = run_guarded_observer()
    raw_path = HERE / 'cold_capsule.raw.json'
    raw = raw_path.read_bytes()
    record = json.loads(raw)
    cold = record['cold']
    require(record['state'] == 'PASS_MANAGER_BOUND_READONLY_COLD_CAPSULE' and record['source_count'] == 166 and
            cold['ordinary_cold_fixture_starts'] == 1 and cold['issuer_starts'] == 0 and record['formal_native_starts'] == 0,
            'V597_COLD_PROBE_SCOPE')
    footprint = cold['footprint']
    package_path = V584 / 'package.source.v1.json'
    package_raw = pinned(package_path, '4d317543c3c84f6fc62b5b2aa3a3737df66910af079e8af03cec8032fabac8f8')
    package = json.loads(package_raw)
    plan = json.loads(checked(package['inputs']))
    by_path = {key(row['path']): row for row in plan['runtime_sources']}
    require(len(by_path) == len({row['identity'] for row in by_path.values()}) == 166, 'SOURCE_LIST_IDENTITY')
    sources = Counterpart(by_path)
    for path in footprint['observed_code_opens']:
        sources.mark(path, 'audit_open')
    for row in footprint['module_origin_rows']:
        sources.mark(row['origin'], 'module_origin')
        cache = row['cache_candidate']
        if isinstance(cache, str) and key(cache) in by_path:
            sources.mark(cache, 'manifest_cache_candidate')
    for path in footprint['mapped_image_paths']:
        sources.mark(path, 'named_PE_mapping')
    for row in plan['observer_source_records']:
        sources.mark(row['path'], 'mandatory_observer_reference')
    require(not sources.outside, 'OBSERVED_SOURCE_NOT_IN_HELD_SET')
    selected = [row for key_, row in by_path.items() if key_ in sources.domains]
    unselected = [row for key_, row in by_path.items() if key_ not in sources.domains]
    selected_tariff = file_request(selected)
    all_tariff = file_request(list(by_path.values()))
    v587 = BASE / 'G2_V587_NATIVE_PHYSICAL_SOURCE_FLOOR_V1/native_source_floor.actual.json'
    prior_raw = pinned(v587, 'f1f1f0c332340fb2ca084f7cb2dae1706eaf9c2575c9346202993f136b0ed8d9')
    prior = json.loads(prior_raw)
    issuer = prior['intersecting_physical_objects'] + prior['issuer_only_physical_objects']
    require(len(issuer) == 15, 'ISSUER_BASELINE_OBJECTS')
    union = {row['identity']: row for row in selected}
    for object_ in issuer:
        if object_['identity'] in union:
            other = union[object_['identity']]
            require(other['bytes'] == object_['bytes'] and other['sha256'] == object_['sha256'] and
                    key(other['path']) == key(object_['path']), 'COLD_PREFIX_PHYSICAL_IDENTITY_CONFLICT')
        union[object_['identity']] = object_
    union_tariff = file_request(list(union.values()))
    report = {'schema': 'g2-v597-ordinary-cold-source-selection-and-floor/1',
              'state': 'ACTUAL_COLD_PARTIAL_SOURCE_WINDOW_AND_NO_CREDIT_COST_COMPARISON',
              'registered_fixture_source': baseline, 'actual_raw_cold_receipt': ref(raw_path, raw),
              'V584_inputs': package['inputs'], 'V587_issuer_evidence': ref(v587, prior_raw),
              'observation_counts': {'audit_open_events': len(footprint['observed_code_opens']),
                                     'named_PE_mappings': len(footprint['mapped_image_paths']),
                                     'module_origin_rows': len(footprint['module_origin_rows']),
                                     **sources.totals()},
              'observed_plus_mandatory_prefix_source_tariff': selected_tariff,
              'full_V584_manifest_file_tariff': all_tariff,
              'unobserved_in_this_fixture': file_request(unselected),
              'counterfactual_prefix_and_issuer_one_full_read_per_file_id': union_tariff,
              'counterfactual_vs_32MiB': union_tariff['file_read_plus_EOF_requested'] - REFERENCE,
              'selected_sources': [{**row, 'observed_by': sorted(sources.domains[key(row['path'])])} for row in selected],
              'scoped_Loader_file_origins_do_not_prove_consumed_bytes': True,
              'scope_gaps': ['pre-first-audit interpreter initialization, later Win32 calls and complete first failures',
                             'post-import cache presence and module origin do not establish which Python bytes were consumed',
                             'named OS mappings in the cold capsule are not a fresh backing-identity check',
                             'protected dispatch and other Native roles are not covered'],
              'source_read_credit': 0, 'sources_removed': 0, 'formal_native_starts': 0,
              'verification_role_starts': 0, 'ordinary_cold_fixture_starts': 1}
    with (HERE / 'source_footprint.actual.json').open('x', encoding='utf-8', newline='\n') as out:
        json.dump(report, out, ensure_ascii=False, indent=2)
        out.write('\n')
    print(json.dumps({key_: report[key_] for key_ in ('state', 'observation_counts', 'observed_plus_mandatory_prefix_source_tariff',
                                                      'unobserved_in_this_fixture', 'counterfactual_prefix_and_issuer_one_full_read_per_file_id',
                                                      'counterfactual_vs_32MiB', 'source_read_credit')}))


class Counterpart:
    def __init__(self, allowed):
        self.allowed = allowed
        self.domains = {}
        self.outside = []

    def mark(self, path, domain):
        name = key(path)
        if name in self.allowed:
            self.domains.setdefault(name, set()).add(domain)
        else:
            self.outside.append({'path': path, 'kind': domain})

    def totals(self):
        return {kind: sum(kind in value for value in self.domains.values()) for kind in
                ('audit_open', 'module_origin', 'named_PE_mapping', 'manifest_cache_candidate', 'mandatory_observer_reference')}


if __name__ == '__main__':
    main()
