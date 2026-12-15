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
ledger=checked(ROOT/"G2_V1323_PARTIAL_LEDGER_V1.json","1f8c0421f78f43e572bb1cf8d3690f0b6112121c1f40eb29ed72b5c67ebfec1b")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1323'
assert prior['acceptance']['sha256']=='5f6a0a15d2e33264ea9bb18eabe2ac06ad698dcae4f7e28ac4f951d5711f40e3'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
import re
scope=checked(HERE/'SCOPE.md','b465a30f2fbd49fd901ba7d0458b63a72c6568183d08ebb27b00221f657416b7')
old=a['V1010_bound_console_combined_handoff']['combined_entry']
assert old['sha256']=='79521700d72012ef832544954239c99a91b82525eb1d055ea2b0d1c8abb8b208'
original=read(old).decode()
first=checked(ROOT/'G2_V1324_NATIVE_CHECKPOINT_AND_BINDER_PUBLICATION_V1'/'package.frozen.json','1b62f95e5251b61519b42734a62e88320c4d79f83d984dbd7bb1fe80690603b9')
second=a['r47_V1273_V1274_pair_publication_preparation']['frozen']
assert second['sha256']=='f9548ae27b5f927c90959ba84a1dfd04d9ee69d1b0b3904653f2216db0fa498c'
packages={'V1324':first,'V1274':second}
host=doc(first)['host']
source_bytes=0;targets=[];tested_paths=[]
for role,ref0 in packages.items():
    package=doc(ref0)
    for key in ('wrapper','publisher','inputs','ordinary_preflight','site_command','framework_parser'):
        read(package[key])
    prefix=Path(ref0['path']).parent
    assert package['state']=='AWAITING_BOUND_ADMIN_CONSOLE' and package['host']==host
    assert package['automatic_retries']==package['publication_starts']==package['ordinary_preflight_attempts_remaining']==0
    assert package['maximum_publication_attempts']==package['publication_attempts_remaining']==package['independent_readback_remaining']==1
    assert not package['formal_dispatch_allowed'] and package['formal_native_starts']==0 and package['formal_native_remaining']==1
    assert host['pid']==14520 and host['created']=='134413599898703617'
    size=4 if role=='V1324' else 2
    rows=doc(package['inputs'])['entries']
    assert len(rows)==package['maximum_code_creations']==len(package['protected_targets'])==size
    for r,t in zip(rows,package['protected_targets'],strict=True):
        assert r['protected_target']==t and r['desired_disposition']=='CREATE_NEW_ONLY'
        source_bytes+=len(read(r['frozen_source']))
    targets.extend(package['protected_targets'])
    assert doc(package['ordinary_preflight'])['state']=='PASS_ORDINARY_PREPUBLICATION_SOURCE_ONLY'
    assert Path(package['wrapper']['path'])==prefix/'publish_from_existing_console.ps1'
    for p in (Path(package['protected_exit']),*[Path(z) for z in package['protected_targets']],
        *[prefix/name for name in ('publisher.outer.intent.json','publication.journal.jsonl','publication.actual.json',
                               'publisher.stdout.raw','publisher.stderr.raw','independent_readback.actual.json')]):
        try:p.lstat()
        except FileNotFoundError:tested_paths.append(str(p))
        else:raise RuntimeError('EXISTING_ATTEMPT_PRESERVED:'+str(p))
assert len(set(tested_paths))==len(tested_paths)==20 and len(set(targets))==6 and source_bytes==374327
def keep(name,raw):
    p=HERE/name
    if p.exists():assert p.read_bytes()==raw
    else:create(p,raw)
    return ref(p,raw)

entry=checked(HERE/'run_once.ps1','a31a3a411b2ff9a5885bdf41972758b2fd3a78fafa64d7aeb4c3113c50dc87c3')
guide=checked(HERE/'SITE_COMMAND.md','7b648559d2253e2f0c4e821fbe002b6dbbd2a7f6f8f0b26f6ff61c71f33b52bc')
inspect=checked(HERE/'check_inputs.ps1','b58055cd3c8335363667627f0cdea30ba28423abfb37a48a3b094b7c18cf76c5')
base=read(entry).decode('utf-8-sig')
inspection=read(inspect).decode('utf-8-sig')
start=base.index('function Read-V1325Pinned')
stop=base.index('$frozen=@(Get-V1325FrozenInputs)')
assert base[start:stop] in inspection
assert base.count('$results=@(& $plan.script -ExpectedWrapperSha256 $plan.sha)')==1
assert base.index("id='V1324'")<base.index("id='V1274'")<stop<base.index('foreach($plan in $plans)')
assert 'V1325_CONSOLE_INSTANCE_CHANGED' in base[:start] and '14520' in base[:start]
assert 'if($results -cnotcontains $plan.expected)' in base
assert all(q['sha256'] in base for q in packages.values())
assert entry['sha256'] in read(guide).decode() and str(entry['bytes']) in read(guide).decode()
def own(name):
    p=HERE/name
    return ref(p,p.read_bytes())
parsed=[{"revision":"V1325","state":"PARSED_ONLY","edition":"Core","version":"7.6.9","bound_pid":14520,"bound_created":"134413599898703617","source_sha256":"a31a3a411b2ff9a5885bdf41972758b2fd3a78fafa64d7aeb4c3113c50dc87c3","guide_sha256":"7b648559d2253e2f0c4e821fbe002b6dbbd2a7f6f8f0b26f6ff61c71f33b52bc","errors":0,"role_starts":0,"publication_starts":0},{"revision":"V1325","state":"PARSED_ONLY","edition":"Desktop","version":"5.1.26100.10248","bound_pid":14520,"bound_created":"134413599898703617","source_sha256":"a31a3a411b2ff9a5885bdf41972758b2fd3a78fafa64d7aeb4c3113c50dc87c3","guide_sha256":"7b648559d2253e2f0c4e821fbe002b6dbbd2a7f6f8f0b26f6ff61c71f33b52bc","errors":0,"role_starts":0,"publication_starts":0}]
checked_versions=[{"state":"READONLY_BOTH_INPUTS","edition":"Core","version":"7.6.9","first":"3becfced46dd1b7a5202401b232d4d3e8e269182e2cd37f416a21e61a3f6e990","second":"24413434e80b4a7720fda552f3f66d38db95849c63a5e172f2a8c645ef99c0ee","candidate_count":6,"role_starts":0,"publication_starts":0},{"state":"READONLY_BOTH_INPUTS","edition":"Desktop","version":"5.1.26100.10248","first":"3becfced46dd1b7a5202401b232d4d3e8e269182e2cd37f416a21e61a3f6e990","second":"24413434e80b4a7720fda552f3f66d38db95849c63a5e172f2a8c645ef99c0ee","candidate_count":6,"role_starts":0,"publication_starts":0}]
neg={"state":"READ_ONLY_PRESENCE_MODEL","edition":"Desktop","positions":20,"first":11,"second":9,"publication_starts":0,"role_starts":0}
assert [r['edition'] for r in parsed]==[r['edition'] for r in checked_versions]==['Core','Desktop']
assert all(r['state']=='PARSED_ONLY' and r['bound_pid']==host['pid'] and r['bound_created']==host['created']
          and r['source_sha256']==entry['sha256'] and r['guide_sha256']==guide['sha256'] and r['errors']==0 for r in parsed)
assert all(r['state']=='READONLY_BOTH_INPUTS' and r['candidate_count']==6 and r['first']==doc(first)['wrapper']['sha256']
           and r['second']==doc(second)['wrapper']['sha256'] for r in checked_versions)
assert neg['state']=='READ_ONLY_PRESENCE_MODEL' and (neg['positions'],neg['first'],neg['second'])==(20,11,9)
assert all(r['publication_starts']==r['role_starts']==0 for r in [*parsed,*checked_versions,neg])
record=dict(schema='g2-v1325-two-independent-protected-code-publications/1',anchor=ledger,scope=scope,
    state='TWO_PACKAGES_CHECKED_AWAITING_BOUND_CONSOLE',host=host,packages_in_order=packages,source_bytes=source_bytes,
    previous_template=old,combined_entry=entry,site_command=guide,freeze=own('freeze.py'),verifier=own('verify.py'),
    readonly=inspect,negative_checker=own('test_existing_records.ps1'),prior_presence_model=neg,parser=parsed,
    read_inputs=checked_versions,paths_absent_at_inspection=tested_paths,
    formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,formal_R47_starts=0,
    approved_resources=a['formal_approved_resources'],formal_dispatch_allowed=False,automatic_retries=0,
    protected_writes=0,publication_starts=0,publication_remaining_by_package={k:1 for k in packages},
    independent_readback_remaining_by_package={k:1 for k in packages})
print(json.dumps(keep('handoff.checked.json',encode(record))))
