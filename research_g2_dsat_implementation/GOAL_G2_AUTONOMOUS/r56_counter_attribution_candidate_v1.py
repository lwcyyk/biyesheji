"""Pure standard counter attribution. This module grants no execution or admission."""

_STATES = {'UNKNOWN_INTENT', 'RETURNED', 'REJECTED_BEFORE_NATIVE'}
_MODES = {'MODEL', 'STATIC_RECONSTRUCTION', 'PINNED_ARCHIVED_SUBSET'}

def _integer(value, minimum, maximum, label):
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError(label)
    return value

def _text(value, maximum, label):
    if type(value) is not str or not 0 < len(value) <= maximum or not value.isascii():
        raise ValueError(label)
    return value

def _actor(value):
    if type(value) is not dict or set(value) != {'owner', 'pid', 'created', 'code_sha256'}:
        raise ValueError('ACTOR_FIELDS')
    owner = _text(value['owner'], 64, 'ACTOR_OWNER')
    pid = _integer(value['pid'], 1, (1 << 32) - 1, 'ACTOR_PID')
    born = _text(value['created'], 20, 'ACTOR_CREATED')
    if not born.isdecimal() or not 0 < int(born) < (1 << 64) or str(int(born)) != born:
        raise ValueError('ACTOR_CREATED')
    digest = _text(value['code_sha256'], 64, 'ACTOR_CODE')
    if len(digest) != 64 or any(x not in '0123456789abcdef' for x in digest):
        raise ValueError('ACTOR_CODE')
    return owner, pid, born, digest

def _observation(value):
    required = {'actor', 'phase', 'sequence', 'operation', 'state', 'requested_bytes', 'views'}
    if type(value) is not dict or set(value) != required:
        raise ValueError('OBSERVATION_FIELDS')
    owner, pid, born, digest = _actor(value['actor'])
    phase = _text(value['phase'], 64, 'PHASE')
    seq = _integer(value['sequence'], 1, 10000, 'SEQUENCE')
    operation = _text(value['operation'], 128, 'OPERATION')
    if type(value['state']) is not str or value['state'] not in _STATES:
        raise ValueError('NATIVE_STATE')
    request = value['requested_bytes']
    if request is not None:
        _integer(request, 0, 33554432, 'REQUEST_BYTES')
    views = value['views']
    if type(views) is not list or len(views) > 32:
        raise ValueError('VIEWS')
    for view in views:
        _text(view, 64, 'VIEW_NAME')
    if len(set(views)) != len(views):
        raise ValueError('DUPLICATE_VIEW')
    return (owner, pid, born, phase, seq), digest, operation, value['state'], request, set(views)

def reconcile(observations, tariffs=(), *, evidence_mode):
    """Retain independent dimensions; identify one API event without restoring quotas.

    A returned FALSE is still one call. An unresolved invocation remains 0..1.
    Only an ordered UNKNOWN_INTENT -> RETURNED refinement may repeat an identity.
    Tariff units remain a separate column, including reservations for failed paths.
    """
    if type(evidence_mode) is not str or evidence_mode not in _MODES:
        raise ValueError('EVIDENCE_MODE')
    if type(observations) is not list or len(observations) > 20000:
        raise ValueError('OBSERVATIONS')
    events, code_epochs = {}, {}
    refinements = 0
    for value in observations:
        key, digest, operation, state, request, views = _observation(value)
        epoch = key[:3]
        if epoch in code_epochs and code_epochs[epoch] != digest:
            raise ValueError('ACTOR_CODE_EPOCH_CONFLICT')
        code_epochs[epoch] = digest
        if key in events:
            prior = events[key]
            if prior['operation'] != operation:
                raise ValueError('EVENT_OPERATION_CONFLICT')
            if prior['state'] != 'UNKNOWN_INTENT' or state != 'RETURNED':
                raise ValueError('DUPLICATE_OR_INVALID_EVENT_TRANSITION')
            if prior['request'] is not None and request != prior['request']:
                raise ValueError('EVENT_REQUEST_CONFLICT')
            prior.update(state='RETURNED', request=request, views=prior['views'] | views)
            refinements += 1
        else:
            events[key] = {'operation':operation, 'state':state, 'request':request, 'views':views}
    lower = upper = known_requests = missing_requests = 0
    view_counts = {}
    for event in events.values():
        lo, hi = ((1,1) if event['state']=='RETURNED' else (0,1) if event['state']=='UNKNOWN_INTENT' else (0,0))
        lower += lo; upper += hi
        if hi:
            if event['request'] is None:missing_requests += 1
            else:known_requests += event['request']
        for view in event['views']:
            row = view_counts.setdefault(view, {'native_lower':0, 'native_upper':0, 'observations':0})
            row['native_lower'] += lo; row['native_upper'] += hi; row['observations'] += 1
    reservations, reserved_units = set(), 0
    for tariff in tariffs:
        if type(tariff) is not dict or set(tariff) != {'reservation_id', 'units', 'covered_event_keys'}:
            raise ValueError('TARIFF_FIELDS')
        identity = _text(tariff['reservation_id'], 128, 'TARIFF_ID')
        if identity in reservations:raise ValueError('DUPLICATE_TARIFF')
        reservations.add(identity)
        reserved_units += _integer(tariff['units'], 1, 10000, 'TARIFF_UNITS')
        covered = tariff['covered_event_keys']
        if type(covered) is not list:raise ValueError('TARIFF_COVERAGE')
        keys = [tuple(key) for key in covered]
        if len(set(keys)) != len(keys) or any(key not in events for key in keys):
            raise ValueError('TARIFF_COVERAGE')
    return {'state':'ATTRIBUTED_SUBSET_WITH_UNVERIFIED_WHOLE_SCOPE', 'evidence_mode':evidence_mode,
            'distinct_event_identities':len(events), 'native_calls_interval':{'lower':lower,'upper':upper},
            'known_requested_capacity_upper_component':known_requests,
            'requested_capacity_complete':missing_requests==0,
            'total_requested_capacity_upper':None if missing_requests else known_requests,
            'missing_request_event_count':missing_requests, 'views':view_counts,
            'views_are_additive':False,'ordered_intent_refinements':refinements,
            'tariff_units_separate_column':reserved_units,'tariff_plus_native_total':None,
            'automatic_quota_credit':0,'physical_IO':'UNKNOWN','source_authority':'NOT_VERIFIED_BY_THIS_HELPER',
            'whole_R1_R8_complete':False,'formal_admission':False}

def classify_scalar_views(values):
    """Retain old aggregate evidence without inventing event identities/disjointness."""
    if type(values) is not dict:
        raise ValueError('SCALAR_VIEWS')
    for name, count in values.items():
        _text(name, 64, 'SCALAR_VIEW_NAME');_integer(count,0,1000000000,'SCALAR_VALUE')
    return {'state':'UNKNOWN_EVENT_IDENTITY_OR_OVERLAP','original_views':dict(values),
            'native_calls_interval':None,'request_bytes':None,'sum_as_native_calls':None,
            'automatic_quota_credit':0,'formal_admission':False}
