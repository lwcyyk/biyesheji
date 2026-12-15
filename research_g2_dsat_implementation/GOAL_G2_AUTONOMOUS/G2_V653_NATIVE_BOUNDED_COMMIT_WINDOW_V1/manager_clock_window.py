import json
NANOSECONDS = 1_000_000_000
ROLE_FIELDS = ('entry','root','supervisor')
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
    controls={f'{phase}_{name}' for phase in ('commit','approval')
              for name in ('until_ms','poll_cycles','poll_interval_ms')}
    require_clock(type(offsets) is dict and offsets.keys() == set(ordered)|controls and
                  all(type(offsets[key]) is int and 0 < offsets[key] <= 1000*(work_seconds+tail_seconds)
                      for key in ordered), 'MANAGEMENT_R8_APPROVED_OFFSETS_REQUIRED')
    commit=offsets['commit_until_ms']
    approval=offsets['approval_until_ms']
    require_clock(all(type(x) is int for x in (commit,approval))
                  and 0<commit<approval<offsets['entry_work_ms'],'MANAGEMENT_R8_COMMIT_START_ORDER')
    for phase in ('commit','approval'):
        polls=offsets[f'{phase}_poll_cycles']
        interval=offsets[f'{phase}_poll_interval_ms']
        require_clock(type(polls) is int and type(interval) is int and 2<=polls<=128
                      and 1<=interval<=1000,'MANAGEMENT_R8_CONTROL_POLLS')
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
    commit_qpc=(origin_ns+commit*1_000_000)*frequency//NANOSECONDS
    approval_qpc=(origin_ns+approval*1_000_000)*frequency//NANOSECONDS
    require_clock(sampled_ns*frequency<commit_qpc*NANOSECONDS
                  and commit_qpc<approval_qpc<ticks['entry_work_ms'],'MANAGEMENT_R8_CONTROL_CUTOFF')
    window.update(commit_until_qpc=commit_qpc,approval_until_qpc=approval_qpc)
    for phase in ('commit','approval'):
        for name in ('poll_cycles','poll_interval_ms'):
            key=f'{phase}_{name}'
            window[key]=offsets[key]
    for role in ROLE_FIELDS:
        window[role] = {'work_until_qpc': ticks[role+'_work_ms'], 'hard_until_qpc': ticks[role+'_hard_ms']}
    return clock_json(window)
