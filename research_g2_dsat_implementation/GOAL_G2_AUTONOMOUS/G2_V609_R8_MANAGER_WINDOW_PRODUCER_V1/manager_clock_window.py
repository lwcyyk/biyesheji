"""Project approved relative offsets from a single management budget epoch."""

import json


NANOSECONDS = 1_000_000_000
ROLE_FIELDS = ('entry', 'root', 'supervisor')


def require_clock(condition, issue):
    if not condition:
        raise ValueError(issue)


def clock_json(value):
    return json.dumps(value, ensure_ascii=True, separators=(',', ':'), allow_nan=False).encode('ascii')


def manager_clock_window(budget, frequency, offsets, sampled_ns):
    require_clock(type(frequency) is int and 0 < frequency <= 2**53, 'MANAGEMENT_QPC_FREQUENCY')
    r8 = budget.limits['R8']
    work_seconds, tail_seconds = r8['work_seconds'], r8['tail_seconds']
    require_clock(all(type(value) is int and value > 0 for value in (work_seconds, tail_seconds)),
                  'MANAGEMENT_R8_BUDGET_DURATIONS')
    origin_ns = budget.work_until_ns - work_seconds * NANOSECONDS
    require_clock(0 < origin_ns <= sampled_ns < budget.work_until_ns and
                  budget.tail_until_ns == budget.work_until_ns + tail_seconds * NANOSECONDS,
                  'MANAGEMENT_R8_ACTIVE_BUDGET')
    ordered = ('supervisor_work_ms', 'supervisor_hard_ms', 'root_work_ms', 'root_hard_ms',
               'entry_work_ms', 'entry_hard_ms', 'issuer_work_ms', 'issuer_hard_ms', 'outer_hard_ms')
    require_clock(type(offsets) is dict and offsets.keys() == set(ordered) and
                  all(type(offsets[key]) is int and 0 < offsets[key] <= 1000*(work_seconds+tail_seconds)
                      for key in ordered), 'MANAGEMENT_R8_APPROVED_OFFSETS_REQUIRED')
    absolute = {key: origin_ns + offsets[key]*1_000_000 for key in ordered}
    require_clock(absolute['issuer_work_ms'] <= budget.work_until_ns and
                  absolute['outer_hard_ms'] <= budget.tail_until_ns and
                  absolute['issuer_hard_ms'] < budget.tail_until_ns - 5*NANOSECONDS,
                  'MANAGEMENT_R8_OUTER_BUDGET')

    ticks = {key: ns * frequency // NANOSECONDS for key, ns in absolute.items()}
    epoch = origin_ns * frequency // NANOSECONDS
    boundaries = [epoch, *(ticks[key] for key in ordered)]
    require_clock(all(left < right for left, right in zip(boundaries, boundaries[1:])) and
                  boundaries[-1] < 2**63, 'MANAGEMENT_R8_PHASE_ORDER_OR_TICK_COLLAPSE')
    require_clock(sampled_ns * frequency < ticks['issuer_work_ms'] * NANOSECONDS,
                  'MANAGEMENT_R8_ISSUER_WINDOW_EXPIRED')

    window = {'schema': 'g2-absolute-qpc-window/1', 'frequency_hz': frequency, 'epoch_qpc': epoch,
              'outer_hard_qpc': ticks['outer_hard_ms'], 'issuer_work_qpc': ticks['issuer_work_ms'],
              'issuer_hard_qpc': ticks['issuer_hard_ms']}
    for role in ROLE_FIELDS:
        window[role] = {'work_until_qpc': ticks[role+'_work_ms'], 'hard_until_qpc': ticks[role+'_hard_ms']}
    return clock_json(window)


def attach_clock_window(document, window_raw):
    require_clock(type(document) is dict and document and 'r8_qpc_window' not in document,
                  'MANAGEMENT_R8_UNIQUE_DOCUMENT_WINDOW')
    require_clock(type(window_raw) is bytes and 0 < len(window_raw) <= 1024,
                  'MANAGEMENT_R8_WINDOW_WIDTH')
    window = json.loads(window_raw)
    require_clock(type(window) is dict and window.get('schema') == 'g2-absolute-qpc-window/1' and
                  clock_json(window) == window_raw, 'MANAGEMENT_R8_CANONICAL_WINDOW')
    return clock_json(document)[:-1] + b',"r8_qpc_window":' + window_raw + b'}\n'
