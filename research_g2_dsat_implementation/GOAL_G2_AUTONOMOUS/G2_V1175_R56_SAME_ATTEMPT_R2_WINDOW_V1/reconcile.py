"""Reprice only recorded accesses. Never starts a fixture or a role."""
import base64
from hashlib import sha256
import json
import os
from pathlib import Path


def digest(data):
    return sha256(data).hexdigest()


def ref(path, data):
    return {"path": str(path.resolve()), "bytes": len(data), "sha256": digest(data)}


def checked(path, expected):
    data = path.read_bytes()
    assert digest(data) == expected, path
    return ref(path, data)


def read(info):
    path = Path(info["path"])
    body = path.read_bytes()
    assert all(info[k] == v for k, v in ref(path, body).items()), path
    return body


def doc(info):
    return json.loads(read(info))


def encode(obj):
    return (json.dumps(obj, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def create(path, data):
    with path.open("xb") as stream:
        assert stream.write(data) == len(data)
        stream.flush()
        os.fsync(stream.fileno())
    assert path.read_bytes() == data


ROOT=Path(__file__).resolve().parent.parent
HERE=Path(__file__).resolve().parent
ledger=checked(ROOT/"G2_V1173_PARTIAL_LEDGER_V1.json","c059528b3f2f016f42aacf99ed04893466ecefc5dceb3cf08ce6989bf2c07349")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1173'
assert prior['acceptance']['sha256']=='c0567c991a019e54a254a9ae55580d42b2416b0f335c380cc62c82703651b67c'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('requires assertions')
report_ref=a['r56_V1139_current_ordinary_per_branch_R2_read_attribution']['receipt']
report=doc(report_ref)
basis=report['source_evidence']
checks=doc(basis['V1137_readback'])['source_evidence']
old=doc(basis['V1131_first_failure'])
formal=a['r56_V1164_required_T01_source_rows_and_R2']
sources=doc(formal['report'])['sources']
abi_ref=checked(ROOT/'G2_V1064_R56_R47_PINNED_CPYTHON_PEEK_ABI_V1.actual.json',
    '76876947d0b2513012ae2f1c68990e9fdbb010f9c7171387c09bb7dcc0855bcd')
abi=doc(abi_ref)
assert abi['sources'][0]==sources['V942']
catalogue=doc(sources['V942'])
byname={Path(o['path']).name:o for o in catalogue['source_rows']}
dll=byname['python312.dll']
assert any(f['path']==dll['path'] and f['sha256']==dll['sha256'] for f in abi['sources'])
abi_width=sum(abi['ABI']['metadata_outputs'].values())
assert abi_width==abi['ABI']['selected_metadata_request_bytes_per_call']==8
for name in ('python312.dll','python.exe','python312._pth','g2_platform_abi.cp312-win_amd64.pyd'):
    read(byname[name])
normal=doc(basis['V1136_actual'])
negative=doc(basis['V1130_actual'])
assert checks['nested_chain.actual.json']==basis['V1136_actual']==sources['V1136']
assert old['sources'][0]==basis['V1130_actual']
assert negative['downstream_L_or_W_starts']==0 and old['ordinary_H_failure_slot_remaining']==0
deps_ref=checked(Path(basis['V1136_actual']['path']).with_name('fixture.dependencies.json'),
                 '2539becb7edfc3123ff3e09aff9098baffa5d87814ef0756a63afe6acc28c9db')
deps=doc(deps_ref)
payload=read(deps['payload']).decode('utf8')
worker=read(deps['worker_source']).decode('utf8')
helper=read(deps['workload_helper']).decode('utf8')
read(deps['loader'])
assert deps['current_catalogue']['sha256']==sources['V942']['sha256']
assert 'available=bytearray(4)' in payload and "used['lease_peeks']+=1" in payload
assert '"read_bytes": _DIRECT_COMPONENTS["loader_charge"]["read_bytes"]' in worker
assert 'request(len(file_id))' in worker and 'request(len(standard))' in worker
assert '4100 + count // 8 * 2048 + len(rows) * 96' in worker
assert 'raw = source.read(15764)' in payload and 'stream.read(length + 1)' in helper
assert '1516,' in payload and '200249,' in payload and 'body = target.read_bytes(path,524288)' in payload

def measure(key,run,frozen_ref):
    base=report[key]
    ok=key=='normal_V1136'
    frozen=doc(frozen_ref)
    issuer=read(frozen['issuer']).decode('utf-8')
    borrower=read(frozen['borrower']).decode('utf-8')
    assert 'win.PeekNamedPipe(self.handle, 0)' in borrower and 'sys.version_info[:2]==(3,12)' in borrower
    assert 'read_source(ABI,34816,ABI_SHA)' in borrower and 'raw = stream.read(size + 1)' in borrower
    assert byname['g2_platform_abi.cp312-win_amd64.pyd']['sha256'] in borrower
    assert deps['payload']['sha256'] in borrower and '"acquire"' in borrower
    assert 'peek(self.handle, None, 0, None, ctypes.byref(available), None)' in issuer
    assert 'raw=stream.read(width+1)' in issuer and 'read_guard(listeners, IMAGE, 107312' in issuer
    assert 'read_guard(listeners, IMAGE.with_name("python312._pth"), 11' in issuer
    assert 'V945_CP314_CONTROLLER_REQUIRED' in issuer and 'win.PeekNamedPipe(request, 0)' in issuer
    assert run['issuer']==base['issuer'] and run['formal_R56_starts']==run['automatic_retries']==0
    assert set(run['roles'])==set(base['roles'])==({'ROOT','H','L','W'} if ok else {'ROOT','H'})
    side=base['additional_manifest_and_carrier_reads'] if ok else base['issuer_ack_read_and_metadata_requests_separate']
    assert run['full_source_window']['selected_source_body_and_EOF_requests']==base['issuer_runtime_source_body_and_EOF_once']
    before=base['issuer_runtime_source_body_and_EOF_once']+sum(sum(r.values()) for r in base['roles'].values())+side
    assert before==base['selected_R2_read_requests']
    ack=0
    if not ok:
        costs=run['serial_windows']['H']['lease_costs']
        assert side==costs['receiver_ack_peeks']+costs['receiver_ack_read_requested']==9
        assert 'costs["receiver_ack_peeks"]+=4' in issuer
        ack=costs['receiver_ack_peeks']
    adds={'owner_interpreter_and_pth_guard_reads':sum(byname[n]['bytes']+1 for n in ('python.exe','python312._pth'))}
    details={}
    for body in (issuer,borrower):
        assert 'CAP=16384' in body.replace(' ','') and 'data = stream.read(CAP + 1)' in body
        assert 'len(data) <= CAP and stream.read(1)' in body and 'drain(proc.stdout), drain(proc.stderr)' in body
    assert 'sys.stdin.buffer.read(len(expected)+1)' in borrower.replace(' ','')
    known_std={}
    for name,record in run['roles'].items():
        streams=record['streams']
        sizes={k:len(base64.b64decode(streams[k+'_b64'],validate=True)) for k in ('stdout','stderr')}
        assert max(sizes.values())<=16384
        carrier=name=='ROOT' and ok
        marker=('R56-V823-ORIGINAL-STDIN:'+name+'\n').encode('ascii')
        if carrier:assert record['connected']['stdin_carrier_pending']
        else:assert digest(marker)==record['connected']['original_stdin_sha256']
        known_std[name]=dict(retained=sizes,eof_reads=2,output_read_requests=2*(16384+1+1),marker_requests=0 if carrier else len(marker)+1)
    adds['dual_stream_body_and_EOF_requests']=sum(v['output_read_requests'] for v in known_std.values())
    adds['stdin_marker_requests_except_carrier_in_base']=sum(v['marker_requests'] for v in known_std.values())
    for role,record in run['roles'].items():
        original=record['connected']['birth']
        terminal=record['original_end']['terminal']
        assert all(terminal[k]==original[k] for k in ('pid','created'))
        assert record['original_end']['original_closed'] and record['original_end']['exit_code']==0
        streams=record['streams']
        assert streams['stdout_EOF'] and streams['stderr_EOF']
        assert base64.b64decode(streams['stderr_b64'],validate=True)==b''
        rr=json.loads(base64.b64decode(streams['stdout_b64'],validate=True))
        assert rr==record['role_receipt'] and rr['role']==role
        prefix=rr['prefix']
        assert not prefix['formal_gate_open'] and not prefix['formal_role_main_called']
        named=base['roles'][role]
        assert named['owner_read_of_loader_file']==prefix['loader_file_requested']
        assert named['named_loader_read_requests']==prefix['named_loader_charge']['read_bytes']
        observer=run['issuer_side_control_counters'][role]
        peer=rr['control']
        assert observer['transport_writes']==peer['transport_requested_reads']==named['role_control_pipe_read_requests']
        assert peer['transport_writes']==observer['transport_requested_reads']==named['issuer_control_pipe_read_requests']
        charges={'separate_prelude_ABI':byname['g2_platform_abi.cp312-win_amd64.pyd']['bytes']+1,
                 'issuer_control_metadata':observer['transport_peeks']*4,
                 'role_control_metadata':peer['transport_peeks']*abi_width}
        if role!='ROOT':
            edge=prefix['authenticated_edge']
            assert edge['issuer']==run['issuer']
            meter=rr['W_transport'] if role=='W' else edge['named_lease_account']
            proof=rr['image_proof'] if role=='W' else edge['image_proof']
            assert proof['explicit_full_body_read_requests']==0 and proof['all_leases_closed']
            assert proof['acquired_leases']==meter['source_requests']==17
            assert named['role_grant_startup_and_final_body_requests']==meter['grant_body_requests']
            assert named['role_grant_startup_and_final_metadata_requests']==meter['grant_metadata_requests']
            assert named['role_serial_lease_reply_body_requests']==meter['source_reads']==204
            assert named['issuer_serial_lease_request_body_requests']==run['serial_windows'][role]['channel']['read_requested']==170
            match,=[r for r in proof['matched'] if Path(r['path'])==Path(dll['path'])]
            assert match['identity']==dll['identity'] and match['status']==0
            charges['serial_mapping_metadata']=proof['named_native_metadata_requests']
            charges['role_lease_reply_poll_metadata']=meter['lease_peeks']*4
        if role=='W':
            entry=read(frozen['W_entry']).decode('utf8')
            assert 'win.PeekNamedPipe(self.handle, 0)' in entry and 'raw = stream.read(size + 1)' in entry
            assert rr['W_prelude_ABI_read_requests']==charges['separate_prelude_ABI']
            assert 'payload = read_source(' in entry
            charges['W_wrapper_explicit_payload_read']=deps['payload']['bytes']+1
            charges['W_prelude_named_metadata']=sum(x[1] for x in rr['W_prelude_named_calls'])
            work=rr['workload']
            assert work==run['W_workload'] and not work['formal_role_called']
            assert work['additional_locked_input_requested_bytes']==15764+1517+200250
            assert work['budget']['faults']==37 and work['budget']['callbacks']==66
            read(work['witness'])
            charges['W_source_without_inherited_loader']=work['source_meter']['read_bytes']-named['named_loader_read_requests']
            charges['W_separate_helper_and_inputs']=work['additional_locked_input_requested_bytes']
            ext=work['t01']['extension_images']
            assert len(ext['rows'])==2 and all(row['same_ntstatus']==0 and row['source_closed'] for row in ext['rows'])
            charges['W_extension_metadata']=4100+ext['enumerated_modules']*2048+len(ext['rows'])*96
            assert charges['W_extension_metadata']==ext['metadata_request_bytes']
        details[role]={'original':original,'terminal':terminal,'extra':charges,
                       'selected_with_extra':sum(named.values())+sum(charges.values())}
    cp314_polls=sum(r['channel']['peeks'] for r in run['serial_windows'].values())+ack//4
    assert all(r['reservations']['PeekNamedPipe']==r['channel']['peeks']*4 for r in run['serial_windows'].values())
    extra=sum(adds.values())+sum(sum(v['extra'].values()) for v in details.values())
    selected=before-ack+extra
    assert selected==sum(v['selected_with_extra'] for v in details.values())+sum(adds.values())+side-ack+base['issuer_runtime_source_body_and_EOF_once']
    job=run['root_resource']
    assert job['before_resume']['fixture_job_member'] and job['live_after_prefix']['fixture_job_member']
    early=job['live_job']['job_commit_peak']
    end=job['job_after_all_original_role_terminals']['job_commit_peak']
    assert end>early
    r5=dict(early_job_peak=early,terminal_job_peak=end,early_shortfall=end-early,
            job_commit_limit=job['initial_job']['job_commit_limit'],headroom=job['initial_job']['job_commit_limit']-end)
    return dict(stdio=known_std,job_commit=r5,input_state=run['state'],issuer=run['issuer'],source=frozen_ref,roles=details,original_selected=before,
                separate_owner_charges=adds,removed_prior_CP314_ack_metadata=ack,disjoint_added=extra,
                selected_excluding_unverified_CP314_width=selected,CP314_serial_and_ack_peeks=cp314_polls,
                scenario_if_4_bytes_each=selected+4*cp314_polls,scenario_if_8_bytes_each=selected+8*cp314_polls,
                eligible_as_formal_run=False)
rows={'normal':measure('normal_V1136',normal,checks['fixture.frozen.json']),
      'first_failure':measure('first_failure_V1130',negative,old['sources'][2])}

out=dict(schema='g2-v1175-r56-disjoint-reads-and-job-peaks/1',
    state='ORDINARY_BRANCH_ACCOUNTING_RECONCILED_ONLY',anchor=ledger,previous=report_ref,
    source_refs=basis,role_abi=abi_ref,workload_refs=deps_ref,branches=rows,
    formal_projection_evidence=formal['report'],formal_projection_unchanged=formal['conditional_selected_range'],
    formal_proof_gap_unchanged=formal['conditional_proof_gap'],
    controls=['Role CPython 3.12 control poll uses V1064 two DWORD outputs. The direct issuer control path and remote lease reader each pass one DWORD.',
        'The issuer serial request and reply acknowledgement polls use CPython 3.14. Their width is unproved; the earlier 8-byte estimate for two reply polls is removed before either sensitivity calculation.',
        'The W source meter is seeded by the loader. The W loader body, journal read, T01 Python checks and grant release are counted once. Two mapped extensions have separate metadata.',
        'The original streams are charged at the explicit Python read size plus one EOF request. Relaying their encoded bytes over control lanes is separately metered. ROOT normal stdin carrier is already in the manifest account.',
        'The ABI prelude and the later metered loader request are separate invocations. A call that returns no bytes can still request bytes.'],
    limits=['Ordinary attempts only. Raw width and API-buffer arithmetic is source-derived in the stated model, not kernel or physical disk traffic.',
        'Role interpreter binding for ROOT is conditional on the recorded 3.12 path and version, not a new mapped-image measurement.',
        'Job commit is observed per original job; it excludes external owners and does not measure combined resident memory.',
        'Implicit imports, unmetered harness reads including unbounded read_bytes calls, CPython 3.14 original ABI, full formal source closure, other owners and failure tails remain open.'],
    formal_R56_read_cap=None,formal_R56_starts=0,formal_native_starts=0,formal_native_remaining=1,
    actual_formal_overrun='UNKNOWN',formal_dispatch_allowed=False,new_role_starts=0,protected_writes=0)
target=HERE/'readback.actual.json'
body=encode(out)
if target.exists():assert target.read_bytes()==body
else:create(target,body)
print(json.dumps([ref(target,body),ref(Path(__file__),Path(__file__).read_bytes()),
                 {k:{j:z for j,z in v.items() if j not in ('source','roles','stdio')} for k,v in rows.items()}]))
