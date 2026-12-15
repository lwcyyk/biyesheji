"""Check inequalities for the actual V590/V592 deadline formulas without launching roles."""
import ast
from hashlib import sha256
import json
from pathlib import Path
import re
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V590 = BASE / 'G2_V590_NATIVE_P14_REBIND_BUILD_V1'
V592 = BASE / 'G2_V592_V590_MANAGEMENT_ADMISSION_BINDER_V1'
NS = 1_000_000_000


def need(ok, label):
    if not ok:
        raise ValueError(label)


def ref(path, raw):
    return {'path': str(path), 'bytes': len(raw), 'sha256': sha256(raw).hexdigest()}


def read_bound(reference):
    path = Path(reference['path'])
    with path.open('rb', buffering=0) as stream:
        raw = stream.read(reference['bytes'] + 1)
    need(ref(path, raw) == reference, f'FROZEN_R8_INPUT:{path.name}')
    return raw


def pinned(path, size, digest):
    return {'path': str(path), 'bytes': size, 'sha256': digest}


def macro(text, name):
    match = re.search(rf'^#define\s+{name}\s+(\d+)[UuLl]*\s*$', text, re.MULTILINE)
    need(match is not None, f'R8_MACRO:{name}')
    return int(match.group(1))


def exact_methods(source, names, scope):
    tree = ast.parse(source)
    selected = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
    need({node.name for node in selected} == set(names), 'R8_FROZEN_WAIT_METHODS')
    exec(compile(ast.Module(body=selected, type_ignores=[]), '<actual-definitions-simulated-waits>', 'exec'), scope)
    return scope


def wait_case(driver, manager, terminal_s, current_s, cap_s, manager_epoch=0):
    wait_events = []
    process = object()

    def wait(p, milliseconds, *, tail):
        need(p is process and tail is True, 'SAME_SIMULATED_ORIGINAL_AND_TAIL')
        cutoff = current_s + milliseconds / 1000
        wait_events.append({'call_at': current_s, 'requested_wait_ms': milliseconds,
                            'latest_sample': cutoff, 'terminal_if_given_time': terminal_s <= cutoff})
        return terminal_s <= cutoff

    sdk = SimpleNamespace(moment_ns=lambda: current_s * NS)
    api = SimpleNamespace(wait=wait,
                          budget=SimpleNamespace(work_until_ns=(manager_epoch + 60) * NS,
                                                 tail_until_ns=(manager_epoch + cap_s) * NS))
    d = exact_methods(driver, ('tail_seconds', 'wait_tail'), {'api': api, 'sdk': sdk, 'require': need})
    m = exact_methods(manager, ('remaining_seconds', 'wait_tail'), {'api': api, 'sdk': sdk, 'require': need})
    result = {'case_values': {'terminal_s': terminal_s, 'call_s': current_s, 'shared_end_s': cap_s},
              'driver_wait': d['wait_tail'](process, 45000), 'manager_wait': m['wait_tail'](process, 60000),
              'events': wait_events}
    need(len(wait_events) == 2, 'EXACT_TIMED_WAIT_CALLS')
    return result


def main():
    build_ref = pinned(V590 / 'build_chain.actual.json', 42858,
                       'efd32f5aee20c4d07d4e5b12e553ad37e0b7ea6456d5795e8e3acc0245aed121')
    build = json.loads(read_bound(build_ref))['builds']
    issuer = read_bound(build['issuer']['source']).decode('utf-8')
    entry = read_bound(build['Entry']['source']).decode('utf-8')
    actual_binding = pinned(V592 / 'actual_binding.json', 7439,
                            '738ab67d5ca4557e9c55d50267dfea99e32e54447975e5618a1311cf96734196')
    bound = json.loads(read_bound(actual_binding))
    plan = json.loads(read_bound(bound['input']))
    manager = read_bound(bound['manager_source'])
    driver = read_bound(plan['driver'])
    need(not plan['dispatch_enabled'] and plan['candidate_attempt_remaining'] == 0, 'CURRENT_CANDIDATE_NOT_DISPATCHABLE')
    contract = plan['issuer_candidate_contract']
    work_ms, end_ms, tail_ms = (contract[key] for key in ('work_ms', 'end_ms', 'tail_reserved_ms'))
    need((work_ms, end_ms, tail_ms) == (60000, 90000, 30000), 'V592_ACTUAL_CANDIDATE_TIME_CONTRACT')
    need('issuer_epoch=C.deadline-30.0;' in issuer and
         'issuer_end_deadline=issuer_epoch+(double)end_ms/1000.0;' in issuer and
         'issuer_work_deadline=issuer_epoch+(double)work_ms/1000.0;' in issuer, 'V590_ACTUAL_ISSUER_LOCAL_EPOCH')
    entry_work = macro(entry, 'G2_ENTRY_WORK_SECONDS')
    entry_end = macro(entry, 'G2_ENTRY_DEADLINE_SECONDS')
    need('C.deadline = C.epoch + G2_ENTRY_DEADLINE_SECONDS;' in entry and
         'G2_ENTRY_WORK_SECONDS' in entry and (entry_work, entry_end) == (90, 120), 'V590_ENTRY_LOCAL_WINDOW')
    controls = issuer[issuer.index('static BOOL issuer_control_message('):issuer.index('static Pin *issuer_bound_reference(')]
    available = controls.index('if(available)')
    sleep = re.search(r'Sleep\((\d+)\)', controls)
    need(sleep and available < sleep.start(), 'V590_CONTROL_POLL_STEP')
    polls, sleep_ms = macro(issuer, 'LIVE_NAMED_POLL_LIMIT'), int(sleep[1])
    need(polls == 128 and sleep_ms == 25 and
         issuer.index('!issuer_observe_commit(&view)') < issuer.index('!issuer_observe_start(&view)'),
         'COMMIT_THEN_ONE_CONTROL_MESSAGE_WINDOW')

    earlier = wait_case(driver, manager, terminal_s=84, current_s=64, cap_s=90)
    later = wait_case(driver, manager, terminal_s=88, current_s=64, cap_s=90)
    need(earlier['driver_wait'] and earlier['manager_wait'] and not later['driver_wait'] and not later['manager_wait'],
         'ADJACENT_SEMANTIC_DEADLINE_WITNESS')
    need(all(event['latest_sample'] == 85 for event in later['events']), 'SHARED_OUTER_FINALIZATION_RESERVE')
    model_issuer_birth = 4
    model_issuer_cutoff = model_issuer_birth + end_ms // 1000
    need(85 < later['case_values']['terminal_s'] < model_issuer_cutoff == 94, 'INNER_STILL_ON_TIME_WHEN_OUTER_TIMEOUT')

    # A nominal no-overhead schedule describes the listener's slot count, not a
    # real interval bound. The final Sleep happens after the last peek.
    modeled_peek_ms = [index * sleep_ms for index in range(polls)]
    need(modeled_peek_ms[-1] == 3175 and 3200 not in modeled_peek_ms, 'NO_LATE_PEEK_ON_EXHAUSTED_POLL_COUNT')
    hard_formal = 120
    finalization = 5
    min_possible_local_commit_chain = entry_end + finalization
    need(min_possible_local_commit_chain > hard_formal, 'LOCAL_FIXED_WINDOWS_AND_POSITIVE_OUTER_TAIL')
    result = {'schema': 'g2-v603-current-R8-deadline-domain-join/1',
              'state': 'CURRENT_R8_EPOCH_MISMATCH_AND_CONTROL_POLL_COUNT_PROVED_CONDITIONALLY',
              'evidence': {'current_build': build_ref, 'actually_bound_management_input': actual_binding,
                           'manager': bound['manager_source'], 'driver': plan['driver']},
              'scope': 'source-level clock equations and actual Python wait methods under deterministic time and signals; no role or timeout incidence inferred',
              'actual_V592_candidate_issuer_contract_ms': {'work': work_ms, 'end': end_ms, 'tail_reserve': tail_ms},
              'same_fixture_ordered_epoch_equations': {'outer_effective_wait_cutoff_relative_to_manager_start': 85,
                   'native_local_end_relative_to_issuer_epoch': 90, 'native_ends_after_outer_cutoff_by': '5 + issuer_epoch_offset_seconds',
                   'modeled_issuer_epoch_offset': model_issuer_birth, 'modeled_issuer_end': model_issuer_cutoff},
              'actual_wait_method_counterexample_cases': [earlier, later],
              'compiled_entry_local_work_and_hard_seconds': {'work': entry_work, 'hard': entry_end},
              'required_formal_relationship': {'outer_hard_reference_seconds': hard_formal,
                   'need': 'entry_epoch_offset + whole_entry_path_upper + externally synchronous finalization <= outer_hard',
                   'if_using_whole_entry_local_120_as_upper_and_5_seconds_finalization': min_possible_local_commit_chain,
                   'zero_elapsed_pre_dispatch_does_not_close_this_envelope': True},
              'live_START_after_COMMIT_control_wait': {'poll_iterations': polls, 'Sleep_argument_ms': sleep_ms,
                   'last_nominal_no_overhead_peek_ms': modeled_peek_ms[-1],
                   'nominal_requested_sleep_total_ms': polls * sleep_ms,
                   'scope': 'not a wall-clock bound; clock gate, system calls, scheduler and actual independent response latency remain separate'},
              'missing_before_a_full_R8_claim': ['same-attempt common clock domain, start offsets, owner and close/EOF deadlines',
                   'actual simultaneous ctl timing and highest first-failure terminal/retained branches',
                   'independent post-Commit decision reception without preapproving a future challenge'],
              'formal_R8_approved': None, 'actual_formal_duration_or_overrun': 'UNKNOWN',
              'new_role_starts': 0, 'new_protected_writes': 0, 'formal_native_starts': 0}
    with (HERE / 'R8_epoch_join.actual.json').open('x', encoding='utf-8', newline='\n') as out:
        json.dump(result, out, ensure_ascii=False, indent=2)
        out.write('\n')
    print(json.dumps({'state': result['state'], 'outer_sample_s': 85, 'later_model_terminal_s': 88,
                      'issuer_end_s': model_issuer_cutoff, 'poll_iterations': polls, 'new_role_starts': 0}))


if __name__ == '__main__':
    main()
