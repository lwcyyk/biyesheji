"""Read-only decoder for the exact executed wrapper's ASCII path erasure.

No source publication or protected witness is changed or reissued. Physical
read locations remain the original frozen constants, with whole stdout/hash
joins and protected authority checks preserved.
"""
from pathlib import Path
from hashlib import sha256
import ast
import json

HERE=Path(__file__).resolve().parent
original=HERE/'publish_frozen_v3.py'
body=original.read_text(encoding='utf-8')
original_raw=original.read_bytes()
assert len(original_raw)==16723 and sha256(original_raw).hexdigest()=='1c494d701c96718f09d2340e9a5ec7e9f759ebb5de223510ccdb472b4169aaef'
body=body.replace("source=owned_read(api,Path(__file__),32768)",
                  "source=owned_read(api,HERE/'publish_frozen_v3.py',16723)")
anchor="    for lane,cap in (('stdout',16384),('stderr',8192)):"
assert body.count(anchor)==1
codec='''    # Only this exact reviewed producer used ASCII.GetBytes on these
    # source-constant strings. Their operational locations are never supplied
    # by the damaged fields. A different producer or different erasure refuses.
    expected={'stdout_path':str(HERE/'publisher.stdout.raw'),
              'stderr_path':str(HERE/'publisher.stderr.raw'),
              'publication_path':str(OUTPUT)}
    loss=False
    for field,wanted in expected.items():
        if value[field]!=wanted:
            need(value['wrapper_source_sha256']=='eaf2ff49168105515a08f59b7deea11c0a55359328fb9926a2a6302b7b55ee64' and
                 value[field]==wanted.encode('ascii',errors='replace').decode('ascii'),
                 'V575_EXACT_PRODUCER_PATH_ENCODING_REQUIRED')
            loss=True
    value['original_serialized_paths']={field:value[field] for field in expected}
    value.update(expected)
    value['path_interpretation']='EXACT_FROZEN_SOURCE_ASCII_ERASURE' if loss else 'EXACT_PATHS'
    value['path_scope']='fixed producer source paths and content hashes; raw protected witness unchanged'
'''
body=body.replace(anchor,codec+anchor)
body=body.replace("need(sys.argv[1:] in (['--publish'],['--independent-readback'],['--ordinary-preflight']),'V575_MODE')",
                  "need(sys.argv[1:]==['--independent-readback'],'V575_READONLY_CODEC_MODE')")
ast.parse(body)
path=HERE/'independent_readback_path_codec_v4.py'
with path.open('x',encoding='utf-8',newline='\n') as out:out.write(body)
raw=path.read_bytes()
scope={'schema':'g2-v575-readonly-path-interpretation/1','decoder':{'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()},
       'executed_publisher_sha256':sha256(original_raw).hexdigest(),
       'executed_wrapper_sha256':'eaf2ff49168105515a08f59b7deea11c0a55359328fb9926a2a6302b7b55ee64',
       'allowed':'interpret exactly three fixed paths through the known source ASCII erasure; open fixed originals only',
       'protected_witness_rewrite':False,'publication_repeated':False,'role_starts':0,
       'preserved_checks':['protected owner/DACL/ordinary rights','original child terminal and dual EOF',
                           'exact publication/stdout full-content SHA','publisher PID/birth','all five source identities/hashes']}
with (HERE/'readback_path_codec.scope.json').open('x',encoding='utf-8') as out:json.dump(scope,out,ensure_ascii=True,indent=2)
print(json.dumps(scope['decoder'],ensure_ascii=True))
