from pathlib import Path
import hashlib,json
r=Path(__file__).resolve().parent;g=r.parent;o=g/'G2_ELEVEN_PROVIDER_CANDIDATES_BUILD_V1';eold=g/'G2_ENTRY_SEAL_FLOOR_BUILD_V1';b=json.loads((r/'builds.json').read_bytes())
read=lambda p:p.read_text(encoding='utf8');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();
old_s=read(o/'g2_native_supervisor_v33_candidate.c');new_s=read(r/'supervisor'/'supervisor_v34_candidate.c');old_r=read(o/'g2_native_outer_entry_v29_candidate.c');new_r=read(r/'root'/'root_v30_candidate.c');old_e=read(eold/'entry_seal_floor_v23.c');new_e=read(r/'entry'/'entry_v24_candidate.c')
supervisor=b['supervisor'];root=b['root'];entry=b['entry'][1];assert sha(Path(supervisor['exe']))==supervisor['sha256'] and sha(Path(root['exe']))==root['sha256'] and sha(Path(entry['exe']))==entry['sha256']
assert old_s.count('g2_native_outer_entry_v26.exe')==1 and old_s.replace('g2_native_outer_entry_v26.exe','g2_native_outer_entry_v30.exe',1)==new_s
pairs=[('g2_native_entry_authority_v2.exe','g2_native_entry_authority_v3.exe'),('g2_native_supervisor_v33.exe','g2_native_supervisor_v34.exe'),('bd490bd7d5c3c66e5bd4aa8ef9cf5e2596be67a21014964834d68c9de937c02d',supervisor['sha256']),('bytes!=302080','bytes!='+str(supervisor['bytes']))]
for a,c in pairs:assert old_r.count(a)==1;old_r=old_r.replace(a,c,1)
assert old_r==new_r
pairs=[('g2_native_outer_entry_v29.exe','g2_native_outer_entry_v30.exe'),('92c996bbdaf1a7bd82a1b7dee001f6ab3e1cc4a755e3ad59d27a87645930167f',root['sha256']),('#define G2_ROOT_BYTES 255488ULL','#define G2_ROOT_BYTES '+str(root['bytes'])+'ULL')]
for a,c in pairs:assert old_e.count(a)==1;old_e=old_e.replace(a,c,1)
assert old_e==new_e
assert not (r/'supervisor'/'g2_formal_provider_root_v3.h').exists() and not (r/'root'/'g2_formal_provider_root_v3.h').exists()
assert (r/'entry'/'g2_formal_provider_root_v3.h').read_bytes()==(eold/'g2_formal_provider_root_v3.h').read_bytes() and (r/'entry'/'g2_native_supervisor_v29.c').read_bytes()==(eold/'g2_native_supervisor_v29.c').read_bytes()
assert 'FORMAL_PROVIDER_S_FORWARDING_PENDING' in new_r and 'ENTRY_PROVIDER_ISSUER_PENDING' in new_e and 'FORMAL_PROVIDER_ISSUER_AND_BUDGET_PENDING' in new_s
assert 'entry_issuer_actual_verified=TRUE' not in new_e and 'g2_s_issuer_actual_verified=TRUE' not in new_s
v={'schema':'g2-chain-path-static-reconciliation/1','state':'PASS_PATH_AND_BYTES_ONLY','old_mismatches':['Entry selected Root29 while S expected Root26','Entry expected Entry v3 while Root expected Entry v2'],'candidate_paths':b['paths'],'binding_checks':{'entry_to_root_sha256':root['sha256'],'root_to_supervisor_sha256':supervisor['sha256'],'entry_release_sha256':entry['sha256'],'sizes':[entry['bytes'],root['bytes'],supervisor['bytes']]},'source_diffs_limited_to_explicit_bindings':True,'isolated_include_resolution_reviewed':True,'issuer_and_forwarding_gates_still_closed':True,'runtime_qualification':False,'published':False,'formal_Native_starts':0}
with (r/'static_check.json').open('xb') as f:f.write((json.dumps(v,indent=2,ensure_ascii=False)+'\n').encode())
print(json.dumps(v))
