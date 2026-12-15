"""Price the compiled V590 raw-file ownership path and join prior scoped receipts."""
from hashlib import sha256
import json
from pathlib import Path
import re
from struct import calcsize


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V590 = BASE / 'G2_V590_NATIVE_P14_REBIND_BUILD_V1'
NATIVE = BASE.parent.parent / 'auth-lifecycle' / 'native'
V435 = BASE / 'G2_V435_SIX_LANE_TERMINAL_FIXTURE_V3'


def need(ok, label):
    if not ok:
        raise ValueError(label)


def ref(path, body):
    return {'path': str(path), 'bytes': len(body), 'sha256': sha256(body).hexdigest()}


def read_ref(record):
    path = Path(record['path'])
    with path.open('rb', buffering=0) as source:
        body = source.read(record['bytes'] + 1)
    need(ref(path, body) == record, f'BOUND_INPUT_CHANGED:{path.name}')
    return body


def bind(path, size, digest):
    return {'path': str(path), 'bytes': size, 'sha256': digest}


def macro(text, name):
    hits = re.findall(rf'^#define[ \t]+{name}[ \t]+(\d+)[UuLl]*\b', text, re.MULTILINE)
    need(len(hits) == 1, f'EXPECTED_MACRO:{name}')
    return int(hits[0])


def archive_case(reference):
    record = json.loads(read_ref(reference))
    group = record['keeper']
    need(record['state'] == 'PASS_SCOPED_SIX_LANE_TERMINAL' and record['outer_exit'] == 0 and
         record['dual_streams_eof'] and record['outer_original_closed'] and record['formal_native_starts'] == 0 and
         group['passed'] and group['all_six_eof'] and group['raw_finalization_pass'] and group['keeper_inner_join'] and
         group['all_terminal'] and group['active_after'] == 0 and group['snapshot_body_read_bytes'] == 0 and
         group['live_handles'] == 0, 'ARCHIVED_FIXTURE_SCOPE_AND_TERMINAL')
    lanes = record['raw_lanes']
    need(len(lanes) == len({row['file_id'] for row in lanes}) == len(group['lanes']) == 6, 'SIX_ARCHIVED_DISTINCT_OBJECTS')
    retained = []
    for index, (archived, keeper) in enumerate(zip(lanes, group['lanes'], strict=True)):
        lane_path = V435 / record['case'] / f'lane-{index}.raw'
        need(Path(archived['path']) == lane_path and archived['file_id'] == keeper['id'] and keeper['finalized'],
             'ARCHIVED_LANE_PATH_AND_PHYSICAL_ID')
        lane_ref = bind(lane_path, archived['bytes'], archived['sha256'])
        body = read_ref(lane_ref)
        need(body == bytes.fromhex(archived['raw_hex']) and keeper['sha256'] == archived['sha256'] and
             keeper['bytes'] == archived['bytes'], 'ARCHIVED_LANE_BYTES_JOIN')
        retained.append({'file': lane_ref, 'recorded_file_id': keeper['id']})
    body = sum(row['bytes'] for row in lanes)
    need(body == 263 and group['read_requests'] == body + 6 and group['post_stop_lock_conflicts'] == 6,
         'V435_FIXTURE_BODY_EOF_ACCOUNT')
    return {'reference': reference, 'case': record['case'], 'keeper_pid': record['original_pid'],
            'retained_distinct_objects': retained, 'physical_retained_body_bytes': body,
            'keeper_body_and_terminal_EOF_requests': group['read_requests'],
            'other_terminal_observer_read_requests': record['observer_raw_read_requested'],
            'other_observer_creates_additional_retained_raw_objects': False,
            'scope': 'archived narrow ordinary fixture, separate from current chain'}


def seal_tariff(caps, chunk, path_cap):
    # Two file_identity calls (4 APIs each), UnlockFileEx, FlushFileBuffers,
    # old guard close, fresh same-object reader open, source end identity (2),
    # fresh reader close; hash_handle charges full chunks and distinct EOF.
    fixed_calls = 15
    identity_bytes = 24 + 24 + 8 + (path_cap + 4) * 2
    return {'caps': caps, 'physical_raw_retained_upper': sum(caps),
            'keeper_explicit_body_plus_EOF_request_upper': sum(caps) + len(caps),
            'keeper_success_ReadFile_calls_upper': sum((cap + chunk - 1) // chunk + 1 for cap in caps),
            'keeper_success_non_ReadFile_calls': fixed_calls * len(caps),
            'keeper_success_selected_calls_upper': sum(fixed_calls + (cap + chunk - 1) // chunk + 1 for cap in caps),
            'keeper_success_metadata_buffer_requests': len(caps) * (2 * identity_bytes + 48),
            'scope': 'sink_finalize only after original writers terminal and launch copies released; no whole Job query or failure pricing'}


def main():
    chain_ref = bind(V590 / 'build_chain.actual.json', 42858, 'efd32f5aee20c4d07d4e5b12e553ad37e0b7ea6456d5795e8e3acc0245aed121')
    chain = json.loads(read_ref(chain_ref))
    receipt_ref = bind(BASE / 'G2_V593_NATIVE_RECEIPT_BH_COMPAT_V1/receipt_width_and_BH.actual.json', 4443,
                       '3d406ee4de3fc5f288e2da14aa137ee00a26ee905178e336e55952cd97abe381')
    receipt = json.loads(read_ref(receipt_ref))['reservation']
    keeper_ref = bind(NATIVE / 'g2_native_external_raw_keeper_v1.h', 9071,
                      '57b4057ee1c060b7ba953f7f3a4ef3b8cd6116356f3f0f1db5f62d23ca87a2a5')
    snapshot_ref = bind(NATIVE / 'g2_external_raw_snapshot_v1.h', 2387,
                        'e66f437ed6fe99e90ddf3bc58438a68989e434ea53f6731e06617ba15a7e28a1')
    ctl_ref = bind(BASE / 'G2_V574_LIVE_ISSUER_CONTROLLER_V1/g2_live_entry_controller_v2.h', 11328,
                   '58b0b8cc17623c308f200e7ca0a5ebaaf5947bd4214938e4629d608528fd8b98')
    entry_stdout = read_ref(chain['builds']['Entry']['stdout']).decode('utf-8').casefold()
    issuer_stdout = read_ref(chain['builds']['issuer']['stdout']).decode('utf-8').casefold()
    need(keeper_ref['path'].casefold() in entry_stdout and snapshot_ref['path'].casefold() in entry_stdout and
         ctl_ref['path'].casefold() in issuer_stdout, 'ACTUAL_COMPILER_SELECTED_INCLUDES')
    keeper = read_ref(keeper_ref).decode('utf-8')
    snapshot = read_ref(snapshot_ref).decode('utf-8')
    ctl = read_ref(ctl_ref).decode('utf-8')
    names = re.findall(r'L"([A-Za-z_]+\.raw)"', keeper)
    need(macro(keeper, 'G2_KEEPER_LANES') == len(names) == len(set(names)) == 6 and
         'g2_raw_snapshot_matches(&inner[index], &keeper->lanes[index + 2]' in keeper and
         'memcmp(lane->initial.id, owned_lanes[prior].initial.id' in keeper and
         'memcmp(snapshot->file.id, sealed->final_id.id' in snapshot, 'SIX_LANE_ORIGINAL_OBJECT_TOPOLOGY')
    need('ReadFile(' not in snapshot and 'WriteFile(' not in snapshot and
         'g2_source_observer_identity(metadata' in snapshot, 'SNAPSHOT_METADATA_ONLY')
    need('request>stream->cap-stream->bytes' in ctl and 'write_bytes(stream->raw,block,got)' in ctl,
         'ISSUER_PROTECTED_COPY_LIMIT')

    entry = read_ref(chain['builds']['Entry']['source']).decode('utf-8')
    issuer = read_ref(chain['builds']['issuer']['source']).decode('utf-8')
    entry_core = (V590 / 'CANDIDATE/Entry/g2_native_supervisor_v29.c').read_text(encoding='utf-8')
    issuer_core = (V590 / 'CANDIDATE/issuer/supervisor_candidate.c').read_text(encoding='utf-8')
    status = (V590 / 'CANDIDATE/issuer/g2_issuer_entry_status_grants_v1.h').read_text(encoding='utf-8')
    prep = (V590 / 'CANDIDATE/issuer/source_preparation.c').read_text(encoding='utf-8')
    need('index < 2 ? G2_ENTRY_ROOT_STREAM_CAP : PAYLOAD_CAP' in entry and
         'i?8192:G2_ISSUER_STATUS_REQUEST_CEILING' in issuer and '#define G2_ENTRY_SUMMARY_CAP REPORT_CAP' in prep and
         'G2_ENTRY_SUMMARY_CAP + G2_ISSUER_STATUS_PIPE_CAP' in status, 'RAW_CAP_SOURCE_ROUTING')
    first_pair = macro(entry, 'G2_ENTRY_ROOT_STREAM_CAP')
    issuer_raw = {'issuer.entry.stdout.raw': macro(issuer_core, 'REPORT_CAP') + macro(status, 'G2_ISSUER_STATUS_PIPE_CAP'),
                  'issuer.entry.stderr.raw': 8192}
    need('issuer.trace.prefix.bin' in issuer and 'trace_export_prefix*sizeof(Trace)' in issuer and
         'DWORD error,read,write,transferred;uint64_t returned,before,after,object;} Trace;' in issuer_core,
         'TRACE_EXPORT_FIXED_ROW_ABI')
    trace = macro(issuer_core, 'TRACE_CAP') * calcsize('<HBBIIII4xQQQQ')
    seal = entry_core[entry_core.index('static BOOL sink_finalize('):entry_core.index('static uint64_t ft64(')]
    need('file_identity(s->guard' in seal and 'file_identity(reader,' in seal and 'hash_handle(reader,' in seal and
         'UnlockFileEx' in seal and 'FlushFileBuffers' in seal and 's->eof=TRUE' in seal, 'CURRENT_SEAL_TARIFF_ANCHORS')
    historical_example = [first_pair, first_pair, 0, 8192, 0, 409600]
    need('outer_stderr_cap' in entry and '(unsigned)PAYLOAD_CAP : 409600U' in entry,
         'CAPS_EXAMPLE_COMPILED_FIXTURE')
    work = seal_tariff(historical_example, macro(entry_core, 'HASH_CHUNK'), macro(entry_core, 'PATH_CAP'))
    base_expense = receipt['root_and_S_receipt_retained_upper'] + sum(issuer_raw.values()) + trace
    reserved = base_expense + 2 * first_pair
    combined = base_expense + work['physical_raw_retained_upper']
    bucket = receipt['B_H_original_reservation_target']
    need((reserved, bucket - reserved, combined, bucket - combined) == (911420, 530372, 1329212, 112580),
         'NAMED_BH_RESERVATION_JOINT_ARITHMETIC')
    archives = [archive_case(bind(V435 / name, size, digest)) for name, size, digest in (
        ('normal.actual.json', 7752, '84c2c4ad70dec9c3919e915c3a415b15975df63afbb61dfc848a7df1bc782f9f'),
        ('first_failure.actual.json', 7880, '5c4324e6ebf92d34d4f263ef59a145f8c292e1711bf1b8445f66a63af78f667d'),
    )]
    result = {'schema': 'g2-v594-current-six-raw-lanes-and-issuer-retention/1',
              'state': 'CURRENT_SIX_OBJECT_TOPOLOGY_AND_PARTIAL_BH_LEDGER',
              'actual_sources': {'V590_build': chain_ref, 'V593_receipts': receipt_ref, 'keeper': keeper_ref,
                                 'snapshot': snapshot_ref, 'issuer_copy': ctl_ref},
              'compiled_Entry_unique_lane_names': names,
              'ownership': {'physical_keeper_files': 6, 'root_and_S_terminal_snapshot_bodies_read': 0,
                            'captured_original_DO_NOT_RECOUNT_ON_FORWARD': ['ROOT_S_STDOUT.raw', 'ROOT_S_STDERR.raw',
                                                                               'outer_stdout.raw', 'outer_stderr.raw'],
                            'keeper_EOF_authority': 'original Root terminal plus active-zero Job and scoped seal',
                            'issuer_distinct_file_caps': issuer_raw, 'issuer_trace_distinct_file_cap': trace},
              'archived_V435_examples': archives, 'historical_cap_vector_conditional_keeper_seal': work,
              'partial_B_H': {'available': bucket, 'ROOT_and_S_receipts_and_claims': receipt['root_and_S_receipt_retained_upper'],
                              'plus_issuer_raw_and_trace': base_expense,
                              'plus_fixed_Entry_ROOT_pair': reserved, 'remaining_at_fixed_pair_only': bucket - reserved,
                              'plus_illustrative_full_six_lane_cap_vector': combined,
                              'remaining_for_all_other_producers_in_illustrative_vector': bucket - combined,
                              'scope': 'conservative named capacity planning; no inference of actual simultaneous maximum or formal excess'},
              'unpriced': ['P B–H artifacts, outer observer own records and buffered copies',
                           'unconfirmed write/close prefixes, timeout custody and other actual error branches',
                           'coexistence with authoritative full-run actual manifests and availability of approved caps'],
              'full_B_H': 'OPEN', 'formal_R7_approved': None, 'actual_formal_overrun': 'UNKNOWN',
              'formal_native_starts': 0, 'new_role_starts': 0, 'protected_writes': 0}
    with (HERE / 'raw_lanes_and_BH.actual.json').open('x', encoding='utf-8', newline='\n') as out:
        json.dump(result, out, ensure_ascii=False, indent=2)
        out.write('\n')
    print(json.dumps({'state': result['state'], 'certain_fixed_lane_reservation': reserved,
                      'example_conditional_reservation': combined, 'room_example': bucket-combined,
                      'historical_runtime_cases': len(archives), 'new_role_starts': 0}))


if __name__ == '__main__':
    main()
