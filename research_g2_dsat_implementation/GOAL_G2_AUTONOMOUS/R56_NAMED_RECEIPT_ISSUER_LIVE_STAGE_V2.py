"""Stage one four-receiver metadata control inside the existing tool process boundary."""
import ast,hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
OLD=R/'R56_V20_CUSTODY109_LIVE_DIAGNOSTIC_V1'
SOURCE=R/'R56_NAMED_RECEIPT_ISSUER_CANDIDATE_V3'
PUB=R/'R56_NAMED_RECEIPT_ISSUER_PUBLICATION_V2'
READBACK=R/'R56_NAMED_RECEIPT_V3_ORDINARY_READBACK_V1'
D=R/'R56_NAMED_RECEIPT_ISSUER_LIVE_CONTROL_V2'
assert not D.exists()
published=json.loads((PUB/'publication.actual.json').read_bytes())
readback=json.loads((READBACK/'actual.json').read_bytes())
assert published['state']=='PREPARED_READONLY_RUNTIME_TREE'
assert readback['state']=='PASS_ORDINARY_READONLY_PUBLISHED_V3_OBJECTS'
assert readback['candidate_binary_runs']==readback['receiver_starts']==readback['protected_writes']==0
assert readback['remaining_known_handles']==0 and all(readback['closes'])
file=published['files'][0];seen=next(row for row in readback['objects'] if row['path']==file['path'])
assert seen['first']['identity']==file['identity'] and seen['first']['bytes']==file['bytes']
assert seen['first']==seen['final'] and seen['sha256']==file['sha256'] and seen['eof']
assert seen['descriptor']['sha256']==file['descriptor_sha256']
assert published['preparer']['process']['in_job'] is True

build={'protected_binary_path':file['path'],'protected_binary_identity':file['identity'],
 'binary_bytes':file['bytes'],'binary_sha256':file['sha256'],
 'child_payload_sha256':hashlib.sha256((SOURCE/'receiver_payload.py.txt').read_bytes()).hexdigest(),
 'held_rows_sha256':hashlib.sha256((SOURCE/'held_rows.json').read_bytes()).hexdigest()}
source=(OLD/'supervisor.py').read_text()
def assign(name,expression):
    global source
    n=next(n for n in ast.parse(source).body if isinstance(n,ast.Assign)
           and any(isinstance(t,ast.Name) and t.id==name for t in n.targets))
    lines=source.splitlines(keepends=True);assert n.lineno==n.end_lineno
    lines[n.lineno-1]=name+' = '+expression+'\n';source=''.join(lines)
assign('GUARD','Path('+repr(file['path'])+')')
assign('PAYLOAD','GOAL / '+repr(SOURCE.name)+' / "receiver_payload.py.txt"')
assign('HELD_ROWS','GOAL / '+repr(SOURCE.name)+' / "held_rows.json"')
source=source.replace('r56-v20-custody109-live-diagnostic/1','r56-named-receipt-issuer-live-control/1',1)
first=source.index('            ordered_receipts = ')
last=source.index('        except subprocess.TimeoutExpired:',first)
replacement='''            ordered_receipts = [m for m in messages if m.get("phase") in ("RECEIPT_WRITER_TERMINAL", "RECEIPT_SENT")]
            if len(ordered_receipts) != 8 or len(native_roles) != 4 or len(native_final) != 1:
                raise RuntimeError("NAMED_ROLE_REPORT_SHAPE")
            for index in range(0, 8, 2):
                first, second = ordered_receipts[index:index+2]
                if (first.get("phase") != "RECEIPT_WRITER_TERMINAL" or second.get("phase") != "RECEIPT_SENT"
                        or first.get("bytes") != second.get("bytes")):
                    raise RuntimeError("NAMED_WRITER_TERMINAL_SEQUENCE")
            result["receipt_writer_records"] = ordered_receipts
            result["guard_final"] = native_final[0]
            sent = {item["role"]: item for item in ordered_receipts if item.get("phase") == "RECEIPT_SENT"}
            for entry in native_roles:
                role = entry.get("role")
                if role not in ("ROOT", "H", "L", "W") or role in result["roles"]:
                    raise RuntimeError("NAMED_RECEIVER_ROLE")
                stdout = base64.b64decode(entry["stdout_b64"], validate=True)
                stderr = base64.b64decode(entry["stderr_b64"], validate=True)
                row = {"native": {key: value for key, value in entry.items() if key not in ("stdout_b64", "stderr_b64")},
                       "stdout": save_raw(role + ".stdout.raw", stdout), "stderr": save_raw(role + ".stderr.raw", stderr)}
                result["roles"][role] = row
                if not (entry.get("state") == "PASS" and entry.get("exit") == 0
                        and entry.get("stdout_eof") and entry.get("stderr_eof") and not stderr
                        and int(entry.get("exited", "0")) > int(entry.get("created", "0")) > 0):
                    raise RuntimeError("NAMED_RECEIVER_TERMINAL_UNKNOWN")
                receiver = json.loads(stdout)
                if not (receiver.get("state") == "PASS_DIAGNOSTIC_NAMED_CLIENT_PID_BIRTH_TOKEN"
                        and receiver.get("role") == role and receiver.get("pid") == entry["pid"]
                        and receiver.get("created") == entry["created"] and receiver.get("issuer_pid") == guard.pid
                        and receiver.get("issuer_created") == guard_initial["created"]
                        and receiver.get("issuer_image", "").casefold() == str(GUARD).casefold()
                        and receiver.get("issuer_token") == {"type": 1, "elevated": 1, "appcontainer": 0}
                        and receiver.get("issuer_sid") == "S-1-5-21-3999791725-3004789629-844009965-1001"
                        and receiver.get("stdin_access") == 0x120089 and receiver.get("receipt_eof_error") == 109
                        and receiver.get("stdin_closed_by_owning_wrapper") is True
                        and receiver.get("remaining_owned") == receiver.get("pending_frames") == 0
                        and len(receiver.get("native_closes", [])) == (22 if role == "W" else 20)
                        and all(item.get("returned") for item in receiver["native_closes"])
                        and receiver.get("receiver_native_calls") == (105 if role == "W" else 97)
                        and receiver.get("receiver_requested_bytes") == (7010 if role == "W" else 6890)
                        and receiver.get("formal_authority") is False
                        and receiver.get("formal_admission_called") is False
                        and receiver.get("source_body_reads_replaced") is False):
                    raise RuntimeError("NAMED_RECEIVER_METADATA_BINDING_UNKNOWN:" + role)
                wire = bytes.fromhex(receiver["receipt_raw_hex"])
                expected = {"schema": "r56-nonformal-guard-receipt/2", "role": role, "pid": entry["pid"],
                            "created": entry["created"], "issuer_created": guard_initial["created"],
                            "plan_sha256": EXPECTED_PLAN_SHA,
                            "records": [dict(sorted(item.items())) for item in EXPECTED_RECEIPT_RECORDS]}
                canonical = json.dumps(expected, ensure_ascii=True, separators=(",", ":")).encode("ascii")
                if not (wire == canonical and len(wire) == receiver["receipt_bytes"] == sent[role]["bytes"]
                        and len(wire) <= 4096 and hashlib.sha256(wire).hexdigest() == receiver["receipt_sha256"]):
                    raise RuntimeError("NAMED_RECEIPT_RAW_BINDING")
                row["receipt_raw"] = save_raw(role + ".receipt.raw", wire)
                row["receiver"] = receiver
'''
source=source[:first]+replacement+source[last:]
# Preserve the already-tested source-copy finish criteria and original process supervision.
old_expected='''and final.get("role_process_starts") == final.get("role_results") == 4'''
assert source.count(old_expected)==1
source=source.replace(old_expected,old_expected+''' and final.get("receipt_pipe_calls") == 66
            and final.get("receipt_pipe_read_requests") == 6208''',1)
source=source.replace('PASS_SCOPED_NATIVE_BATCH_FIXTURE','PASS_SCOPED_NAMED_ISSUER_METADATA_FIXTURE')
launcher=(OLD/'launch.py').read_text().replace('PASS_SCOPED_NATIVE_BATCH_FIXTURE','PASS_SCOPED_NAMED_ISSUER_METADATA_FIXTURE')

initial_terminals = 'result["custody_native_role_terminals"] = [{key: value for key, value in item.items() if key not in ("stdout_b64", "stderr_b64")} for item in native_roles]'
assert source.count(initial_terminals) == 1
source = source.replace(initial_terminals, initial_terminals.replace('for item in native_roles]', 'for item in native_roles if item.get("pid", 0) > 0]'), 1)
needle = '            if len(ordered_receipts) != 8 or len(native_roles) != 4 or len(native_final) != 1:'
assert source.count(needle) == 1
source = source.replace(needle,
    '            result["custody_native_packet_count"] = len(native_roles)\n'
    '            if len(native_final) == 1: result["guard_final"] = native_final[0]\n' + needle, 1)
tree = ast.parse(source)
finish = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'custody_finish')
old_finish = ast.get_source_segment(source, finish)
begin = old_finish.index('    final = result.get("guard_final", {})')
end = old_finish.index('    for item in custody["copies"]:', begin)
condition = '    final = result.get("guard_final", {})\n    terminals = result.get("custody_native_role_terminals", [])\n    packet_count = result.get("custody_native_packet_count")\n    if not (result.get("guard_same_original_identity") and result.get("guard_both_streams_eof")\n            and result.get("guard_original_handle_closed") and final.get("closed") == 109\n            and final.get("sections_closed") == 20\n            and type(packet_count) is int and final.get("role_results") == packet_count\n            and final.get("role_process_starts") == len(terminals)\n            and all(item.get("pid", 0) > 0 and item.get("stdout_eof") and item.get("stderr_eof")\n                    and int(item.get("exited", "0")) > int(item.get("created", "0")) > 0 for item in terminals)):\n        custody_retain("CHILD_TERMINALS_UNCONFIRMED")\n    result["source_copy_release_basis"] = "ORIGINAL_GUARD_TERMINAL_AND_ALL_ACTUAL_CHILD_TERMINALS_AND_EOF"\n'
new_finish = old_finish[:begin] + condition + old_finish[end:]
new_finish = new_finish.replace('"guard_terminal": result.get("guard_terminal"), "roles": terminals,',
    '"guard_terminal": result.get("guard_terminal"), "roles": terminals, "guard_final": final, "role_packet_count": packet_count,')
source = source.replace(old_finish, new_finish, 1)

ast.parse(source);ast.parse(launcher)
def functions(text):return {n.name:ast.dump(n) for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)}
a,b=functions((OLD/'supervisor.py').read_text()),functions(source)
for name in ('custody_acquire','custody_metadata','pinned_digest','pinned_metadata'):
    assert a[name]==b[name]
D.mkdir();items=[]
for name,data in {'supervisor.py':source.encode(),'launch.py':launcher.encode(),'build_actual.json':(json.dumps(build,indent=2)+'\n').encode()}.items():
    with (D/name).open('xb') as f:f.write(data)
    items.append({'path':str(D/name),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
record={'schema':'r56-named-receipt-issuer-live-stage/1','state':'PREPARED_NOT_EXECUTED','supervisor_sha256':items[0]['sha256'],
 'items':items,'scope':'one actual protected guard, four metadata-only receivers, 109 independent source copies',
 'entry':'existing standard owner RunAs, retaining inherited tool Job; no management provider',
 'formal_native_starts':0,'formal_admission_calls':0,'historical_W_workload_repeated':False,
 'source_read_loops_replaced':False,'formal_authority':False,'whole_R1_R8':'UNKNOWN',
 'expected_receiver_native_calls':396,'expected_receiver_requested_bytes':27680,'expected_named_setup_calls':58,'expected_named_setup_read_requests':6208}
with (D/'stage_actual.json').open('x') as f:json.dump(record,f,indent=2);f.write('\n')
print(json.dumps({'state':record['state'],'guard':file['path'],'source_sha256':build['binary_sha256'],'supervisor_sha256':record['supervisor_sha256']}))
