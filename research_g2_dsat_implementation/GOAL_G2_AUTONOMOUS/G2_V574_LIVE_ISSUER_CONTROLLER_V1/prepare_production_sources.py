"""Attach the shared lifecycle to the selected protected issuer, preserving history."""
from pathlib import Path
import shutil

HERE=Path(__file__).resolve().parent
BASE=HERE.parent
old=BASE/'G2_V573_AUDIT_CORRECTIONS_V1/ISSUER'
target=HERE/'ISSUER'
target.mkdir(exist_ok=True)
assert not (target/'source_preparation.c').exists(), 'PRESERVE_EXISTING_DERIVED_SOURCE'
for path in old.iterdir():
    if path.suffix in ('.h','.inc') or path.name=='supervisor_candidate.c':
        shutil.copyfile(path,target/path.name)
body=(old/'source_issuer_candidate.c').read_text(encoding='utf-8')
body=body[:body.index('int wmain(')]
body=body.replace('/* Only prepares the source-bound ABI. Original Entry creation and the\n'
                  '   independently finalized birth/plan documents need their own admission. */',
                  '/* Prepare the existing ABI before the shared live controller takes ownership. */')
(target/'source_preparation.c').write_text(body,encoding='utf-8',newline='\n')
core=(target/'supervisor_candidate.c').read_text(encoding='utf-8')
core=core.replace('#define TRACE_CAP 1536','#define TRACE_CAP 4096')
(target/'supervisor_candidate.c').write_text(core,encoding='utf-8',newline='\n')
for name in ('g2_issuer_entry_offer_adopt_v1.h','g2_entry_root_offer_v1.h'):
    shutil.copyfile(BASE/'G2_V562_LIVE_ENTRY_OFFER_AND_TERMINAL_JOIN_V1'/name,target/name)
for name in ('g2_root_release_ack_v1.h','g2_s_birth_prefix_v1.h'):
    shutil.copyfile(BASE/'G2_V572_ROOT_S_ISSUER_BINDING_V1/ROOT'/name,target/name)
