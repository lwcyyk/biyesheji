"""Exact source-bound successor stages for V3; stages themselves perform no runtime operation."""
import ast,hashlib,json,sys
from pathlib import Path
R=Path(__file__).resolve().parent
assert len(sys.argv)==2 and sys.argv[1] in ('publication','readback','live')
phase=sys.argv[1]
locked=json.loads((R/'R56_NAMED_RECEIPT_ISSUER_LEDGER_V1.json').read_bytes())
def original(name):
    p=R/name;raw=p.read_bytes();pin=next(x for x in locked['items'] if x['path']==str(p))
    assert len(raw)==pin['bytes'] and hashlib.sha256(raw).hexdigest()==pin['sha256']
    return raw.decode()
if phase=='publication':
    text=original('R56_NAMED_RECEIPT_ISSUER_PUBLICATION_STAGE_V1.py')
    text=text.replace('R56_NAMED_RECEIPT_ISSUER_CANDIDATE_V2','R56_NAMED_RECEIPT_ISSUER_CANDIDATE_V3')
    text=text.replace('R56_NAMED_RECEIPT_ISSUER_PUBLICATION_V1','R56_NAMED_RECEIPT_ISSUER_PUBLICATION_V2')
    text=text.replace('G2_R56_NAMED_RECEIPT_ISSUER_V2','G2_R56_NAMED_RECEIPT_ISSUER_V3')
    text=text.replace('==249168','==249904')
    target=R/'R56_NAMED_RECEIPT_ISSUER_PUBLICATION_STAGE_V2.py'
elif phase=='readback':
    assert (R/'R56_NAMED_RECEIPT_ISSUER_PUBLICATION_V2'/'publication.actual.json').exists()
    text=original('R56_NAMED_RECEIPT_ISSUER_READBACK_STAGE_V1.py')
    text=text.replace('R56_NAMED_RECEIPT_ISSUER_PUBLICATION_V1','R56_NAMED_RECEIPT_ISSUER_PUBLICATION_V2')
    text=text.replace('R56_NAMED_RECEIPT_ISSUER_INDEPENDENT_READBACK_V1','R56_NAMED_RECEIPT_ISSUER_INDEPENDENT_READBACK_V2')
    target=R/'R56_NAMED_RECEIPT_ISSUER_READBACK_STAGE_V2.py'
else:
    assert (R/'R56_NAMED_RECEIPT_ISSUER_INDEPENDENT_READBACK_V2'/'actual.json').exists()
    text=original('R56_NAMED_RECEIPT_ISSUER_LIVE_STAGE_V1.py')
    text=text.replace('R56_NAMED_RECEIPT_ISSUER_CANDIDATE_V2','R56_NAMED_RECEIPT_ISSUER_CANDIDATE_V3')
    text=text.replace('R56_NAMED_RECEIPT_ISSUER_PUBLICATION_V1','R56_NAMED_RECEIPT_ISSUER_PUBLICATION_V2')
    text=text.replace('R56_NAMED_RECEIPT_ISSUER_INDEPENDENT_READBACK_V1','R56_NAMED_RECEIPT_ISSUER_INDEPENDENT_READBACK_V2')
    text=text.replace('R56_NAMED_RECEIPT_ISSUER_LIVE_CONTROL_V1','R56_NAMED_RECEIPT_ISSUER_LIVE_CONTROL_V2')
    text=text.replace('== 58','== 66').replace('"expected_named_setup_calls":58','"expected_named_setup_calls":66')
    text=text.replace("'custody_acquire','custody_metadata','custody_finish','pinned_digest','pinned_metadata'",
                      "'custody_acquire','custody_metadata','pinned_digest','pinned_metadata'")
    # Raw pid-zero failure packets are retained, but do not count as created children.
    insertion=r'''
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
condition = ''' + repr('''    final = result.get("guard_final", {})
    terminals = result.get("custody_native_role_terminals", [])
    packet_count = result.get("custody_native_packet_count")
    if not (result.get("guard_same_original_identity") and result.get("guard_both_streams_eof")
            and result.get("guard_original_handle_closed") and final.get("closed") == 109
            and final.get("sections_closed") == 20
            and type(packet_count) is int and final.get("role_results") == packet_count
            and final.get("role_process_starts") == len(terminals)
            and all(item.get("pid", 0) > 0 and item.get("stdout_eof") and item.get("stderr_eof")
                    and int(item.get("exited", "0")) > int(item.get("created", "0")) > 0 for item in terminals)):
        custody_retain("CHILD_TERMINALS_UNCONFIRMED")
    result["source_copy_release_basis"] = "ORIGINAL_GUARD_TERMINAL_AND_ALL_ACTUAL_CHILD_TERMINALS_AND_EOF"
''') + r'''
new_finish = old_finish[:begin] + condition + old_finish[end:]
new_finish = new_finish.replace('"guard_terminal": result.get("guard_terminal"), "roles": terminals,',
    '"guard_terminal": result.get("guard_terminal"), "roles": terminals, "guard_final": final, "role_packet_count": packet_count,')
source = source.replace(old_finish, new_finish, 1)
'''
    point='ast.parse(source);ast.parse(launcher)'
    assert text.count(point)==1;text=text.replace(point,insertion+'\n'+point,1)
    target=R/'R56_NAMED_RECEIPT_ISSUER_LIVE_STAGE_V2.py'
ast.parse(text)
assert not target.exists()
raw=text.encode()
with target.open('xb') as f:f.write(raw)
record={'state':'STAGE_SOURCE_GENERATED','phase':phase,'path':str(target),'bytes':len(raw),
        'sha256':hashlib.sha256(raw).hexdigest(),'formal_native_starts':0,'runtime_operations':0,
        'cleanup_rule':'known original guard terminal and all actual created children terminal+EOF; preserve unknown otherwise'}
with (R/('R56_NAMED_RECEIPT_V3_'+phase.upper()+'_STAGE_GENERATION_V1.json')).open('x') as f:json.dump(record,f,indent=2);f.write('\n')
print(json.dumps(record))
