def verify_observer_record(record, actual, raw):
    require(record['path'] == str(DIRECTORY/'observer.result.json') and
            record['identity'] == actual['identity'] and
            record['bytes'] == actual['bytes'] == len(raw) and
            record['sha256'] == sha256(raw).hexdigest(), 'ACCEPT_OBSERVER_ORIGINAL_RECORD')

"""Read-only additions to V577's terminal verifier; never creates a subject role."""
def verify_archive_graph(held, package, witness, manager, observer, native,
                         manager_raw, observer_raw, stdout_raw, stderr_raw):
    import struct

    def instance(row):
        return int(row['pid']), str(row['created']), row['image']

    def terminal(birth, ended, label):
        require(instance(birth) == instance(ended) and int(birth['exited']) == 0 and
                int(ended['exited']) >= int(ended['created']) and
                not birth['in_job'] and not ended['in_job'], label)

    archives = {}

    def archive(label, record, leaf, cap):
        path = DIRECTORY / leaf
        require(record['path'] == str(path) and record['EOF'] is True,
                'ARCHIVE_PATH_AND_EOF_' + label)
        handle, actual, raw = read_bound(held, path, cap)
        require(len(raw) == record['bytes'] and sha256(raw).hexdigest() == record['sha256'],
                'ARCHIVE_CONTENT_' + label)
        if 'identity' in record:
            require(actual['identity'] == record['identity'], 'ARCHIVE_ID_' + label)
        archives[label] = {'path': str(path), 'bytes': len(raw), 'sha256': sha256(raw).hexdigest(),
                           'identity': actual['identity'], 'EOF': True}
        return raw

    require(len(stdout_raw) == witness['stdout_bytes'] and len(stderr_raw) == witness['stderr_bytes'] and
            not stderr_raw, 'ARCHIVE_OUTER_RAW_LENGTHS')
    require(manager['observer_exit'] == 0 and manager['owned_tree_adopted'] is True and
            observer['commit_messages'] == 0 and observer['start_messages'] == 0 and
            manager['formal_native_starts'] == observer['formal_native_starts'] == 0 and
            manager['automatic_retries'] == observer['automatic_retries'] == 0,
            'ARCHIVE_ROLE_COUNTS_AND_ADOPTION')
    for role in ('observer', 'issuer', 'entry'):
        terminal(manager[role + '_birth'], manager[role + '_terminal'], 'ARCHIVE_MANAGER_' + role)
    for role in ('issuer', 'entry'):
        terminal(observer[role + '_birth'], observer[role + '_terminal'], 'ARCHIVE_OBSERVER_' + role)
        require(instance(manager[role + '_birth']) == instance(observer[role + '_birth']),
                'ARCHIVE_ORIGINAL_INSTANCE_JOIN_' + role)
    require(instance(manager['observer_birth']) == instance(observer['host']['process']) and
            manager['observer_birth']['image'] == r'C:\Program Files\Python314\python.exe' and
            witness['child_image'] == r'C:\Program Files\Python314\python.exe' and
            int(witness['child_exited']) >= int(manager['observer_terminal']['exited']),
            'ARCHIVE_OBSERVER_MANAGER_TERMINAL_JOIN')

    management_stdout = archive('observer_stdout', manager['stdout'], 'management.observer.stdout.raw', 32768)
    management_stderr = archive('observer_stderr', manager['stderr'], 'management.observer.stderr.raw', 8192)
    issuer_stdout = archive('issuer_stdout', observer['issuer_stdout'], 'observer.issuer.stdout.raw', 16384)
    issuer_stderr = archive('issuer_stderr', observer['issuer_stderr'], 'observer.issuer.stderr.raw', 8192)
    require(not management_stderr and not issuer_stderr, 'ARCHIVE_EXPECTED_EMPTY_STDERR')
    messages = [json.loads(line) for line in management_stdout.splitlines() if line]
    require(len(messages) == 2 and messages[0]['event'] == 'OWNED_TREE_OFFER' and
            messages[1]['state'] == observer['state'] and
            messages[1]['path'] == str(DIRECTORY / 'observer.result.json'), 'ARCHIVE_OBSERVER_MESSAGE_GRAPH')
    offer = messages[0]
    for role in ('issuer', 'entry'):
        birth = manager[role + '_birth']
        require(offer[role + '_pid'] == birth['pid'] and str(offer[role + '_created']) == str(birth['created']),
                'ARCHIVE_ADOPTION_OFFER_' + role)
    native_messages = [json.loads(line) for line in issuer_stdout.splitlines() if line]
    require(len(native_messages) == 2 and native_messages[0] == observer['source_native_birth'] and
            native_messages[0]['event'] == 'ENTRY_BORN_SUSPENDED' and native_messages[1] == native,
            'ARCHIVE_NATIVE_MESSAGE_GRAPH')
    birth_event = native_messages[0]
    require(birth_event['pid'] == manager['entry_birth']['pid'] and
            birth_event['created'] == str(manager['entry_birth']['created']) and
            birth_event['issuer_pid'] == manager['issuer_birth']['pid'] and
            birth_event['issuer_created'] == str(manager['issuer_birth']['created']) and
            birth_event['source_guards_live'] is True and birth_event['issuer_same_backing'] is True,
            'ARCHIVE_NATIVE_BIRTH_JOIN')

    trace_path = DIRECTORY / 'issuer.trace.prefix.bin'
    _, trace_id, trace_raw = read_bound(held, trace_path, 1024 * 1024)
    require(trace_id['identity'] == native['trace_file_id'] == observer['trace']['identity'] and
            len(trace_raw) == native['trace_prefix_rows'] * 56 == observer['trace']['bytes'] and
            sha256(trace_raw).hexdigest() == native['trace_sha256'] == observer['trace']['sha256'],
            'ARCHIVE_NATIVE_TRACE_BINDING')
    trace_type = struct.Struct('<HBBIIII4xQQQQ')
    require(trace_type.size == 56 and len(trace_raw) % 56 == 0, 'ARCHIVE_NATIVE_TRACE_ABI')
    reads = [row for row in trace_type.iter_unpack(trace_raw) if row[0] == 6 and row[6] > 0]
    ack = (json.dumps({'op': 'ACK_ORIGINAL', 'pid': manager['entry_birth']['pid'],
                      'created': str(manager['entry_birth']['created'])}, separators=(',', ':')) + '\n').encode('ascii')
    refusal = b'{"op":"NO_COMMIT_CANDIDATE_REFUSAL"}\n'
    lengths = [len(ack), len(refusal)]
    require(len(reads) >= 2 and [row[4] for row in reads[-2:]] == lengths and
            [row[6] for row in reads[-2:]] == lengths and
            all(row[2] == 2 and row[3] == 0 and row[7] == 1 for row in reads[-2:]),
            'ARCHIVE_TWO_DISTINCT_CONTROL_READS')
    require(observer['control_frame_proof']['expected_lengths'] == lengths and
            observer['control_frame_proof']['actual_last_read_requests'] == lengths and
            observer['control_frame_proof']['actual_last_transfers'] == lengths,
            'ARCHIVE_CONTROL_REPORT_AGREES')
    archives['issuer_trace'] = {'path': str(trace_path), 'identity': trace_id['identity'],
                                'bytes': len(trace_raw), 'sha256': sha256(trace_raw).hexdigest()}
    expected_input = exact(Path(package['source_inputs']['path']), package['source_inputs']['bytes'],
                           package['source_inputs']['sha256'])
    frozen = json.loads(expected_input)
    guard = manager['source_guard_before_observer_create']
    require(guard['files'] == len(frozen['runtime_sources']) == frozen['runtime_source_count'] and
            guard['body_bytes'] == sum(row['bytes'] for row in frozen['runtime_sources']) and
            guard['private_code_set'] is True and observer['unknown_code_paths'] == [],
            'ARCHIVE_FROZEN_SOURCE_WINDOW')
    require(manager['meter_snapshot_before_final_record']['live_handles'] == 1 and
            observer['meter_snapshot_before_final_record']['live_handles'] == 0,
            'ARCHIVE_PRE_FINAL_KNOWN_HANDLE_COUNTS')
    return {'state': 'PASS_SCOPED_RAW_ARCHIVE_AND_ORIGINAL_INSTANCE_GRAPH', 'archives': archives,
            'control_read_lengths': lengths,
            'pre_snapshot_handles': {'management': 1, 'observer': 0},
            'source_window_files': guard['files'], 'source_window_body_bytes': guard['body_bytes'],
            'Entry_stream_scope': observer['Entry_stream_scope'],
            'formal_G4_qualified': False, 'formal_native_starts': 0,
            'limits': ['never-resumed Entry; its own EOF is outside this refusal scope',
                       'trusted manager bootstrap and full consumed-code/preinit proof remain separate',
                       'all-owner R1-R8 and final recorder suffix still require their joint accounting']}
