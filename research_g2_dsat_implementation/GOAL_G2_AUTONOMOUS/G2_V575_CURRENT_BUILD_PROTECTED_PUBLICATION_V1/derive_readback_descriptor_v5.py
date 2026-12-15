"""Read-only descriptor identity for the actual .NET-created protected witness."""
from pathlib import Path
from hashlib import sha256
import ast
import json

HERE=Path(__file__).resolve().parent
source=HERE/'independent_readback_path_codec_v4.py'
body=source.read_text(encoding='utf-8')
anchor='    facts=pub.target_facts(api,handle,EXIT_RECORD,ordinary)'
assert body.count(anchor)==1
body=body.replace(anchor,'''    # The actual .NET creator emits the same four explicit allow ACEs with
    # OWNER RIGHTS first. The original five code objects keep V542's descriptor.
    facts=api.identity(handle,EXIT_RECORD)
    descriptor=api.descriptor(handle)
    allowed=api.allowed_mask(descriptor['raw'],ordinary)
    need(descriptor['owner']=='S-1-5-32-544' and descriptor['protected'] and
         descriptor['sha256']=='d2b1b68c9dd6b48e96c97e894e4dc2f4e2bbc0bf19bbbbc6d857c41e5d03a5d8' and
         allowed==1179817 and not allowed&0xD0156,'V575_EXACT_DOTNET_WITNESS_AUTHORITY')
'''.rstrip())
body=body.replace("    return value\n\ndef ordinary_preflight", "    value['protected_witness_identity']=facts['identity']\n"
    "    value['protected_witness_descriptor_sha256']=descriptor['sha256']\n"
    "    return value\n\ndef ordinary_preflight")
ast.parse(body)
path=HERE/'independent_readback_descriptor_v5.py'
with path.open('x',encoding='utf-8',newline='\n') as out:out.write(body)
raw=path.read_bytes()
record={'schema':'g2-v575-readonly-descriptor-interpretation/1',
        'decoder':{'path':str(path),'bytes':len(raw),'sha256':sha256(raw).hexdigest()},
        'prior_diagnostic':str(HERE/'exit_descriptor.diagnostic.actual.json'),
        'scope':'only fixed protected exit witness: exact observed descriptor hash, BA owner/protected, ordinary1179817/no writes; five code objects retain original strict descriptor',
        'old_hash':'226a6add4c98313094c94a82945235a9c4a03bf7ba46659b746d5d199ef812b2',
        'witness_hash':'d2b1b68c9dd6b48e96c97e894e4dc2f4e2bbc0bf19bbbbc6d857c41e5d03a5d8',
        'reason':'same four allow ACEs, OWNER RIGHTS first in .NET witness',
        'publication_repeated':False,'protected_witness_changed':False,'ACL_changes':0,'formal_native_starts':0}
with (HERE/'readback_descriptor.scope.json').open('x',encoding='utf-8') as out:json.dump(record,out,ensure_ascii=True,indent=2)
with (HERE/'readback_v4.failure.actual.json').open('x',encoding='utf-8') as out:
    json.dump({'schema':'g2-v575-readonly-qualification-stop/1','state':'UNKNOWN_NO_RETRY_PRESERVED',
       'observed_tool_chunk':'cbc8b7','issue':'V542_TARGET_AUTHORITY','source':str(source),
       'classification':'read-only witness exact-descriptor check; original files unchanged; no publisher or role restart'},out,indent=2)
print(json.dumps(record['decoder'],ensure_ascii=True))
