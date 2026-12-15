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
ledger=checked(ROOT/"G2_V1234_PARTIAL_LEDGER_V1.json","18be852ac10816f5fec1aecedf17a974d9a296304ec3ca457056d613b01d28ca")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1234'
assert prior['acceptance']['sha256']=='d86244b04ddbce8bc4872870d191566f5de0e492f1868dd3324a7fe0da9e3ac4'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}
evidence=checked(ROOT/'G2_V1236_NATIVE_ASYMMETRIC_INDEPENDENT_AUDIT_V1'/'asymmetric.actual.json','621c572c31f646bc2e3515d498839f60c7828c451acf81dc82da410e98e8e731')
audit=doc(evidence)
assert audit['anchor']==ledger and audit['ordinary_attempts_remaining']==0
for x in audit['inventory'].values():read(x)
source=audit['program']
assert source==a['native_V1193_to_V1195_quiet_and_full_fragment']['worktree']
assert not a['native_V1193_to_V1195_quiet_and_full_fragment']['worktree_published']
read(audit['unchanged_published'])

binding=checked(ROOT/'G2_V1237_NATIVE_REPORT_RETURN_WORKTREE_V1'/'notice.binding.json','baf7152ec4810f40e6416987fc45f87780dccfebdfb031e904f03530357fd678')
study=doc(binding)
assert study['anchor']==ledger and study['evidence']==evidence and study['old']==source
assert study['worktree']['sha256']=='916ffc1e22f4c4dd3114c47d822c9b9be403cc23fec512b22074bc469ad47862'
read(study['scope']);read(study['worktree'])
original=audit['inventory']['actual/management.unknown.json']
prior_error=doc(original)
sdk_ref=doc(audit['inventory']['actual/sources-held.json'])['refs']['SDK']
assert sdk_ref['sha256']=='1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d'

import re
if not __debug__:raise RuntimeError()
receipt=checked(ROOT/'G2_V1239_NATIVE_REPORT_NOTICE_INDEPENDENT_READBACK_V1'/'notice.actual.json',
 '09c6f7430acdf769617c660275d7d5b013a435c80ad052fd52f501005ff03c71')
notice=doc(receipt)
assert notice['anchor']==ledger and notice['asymmetric']==evidence and notice['binding']==binding
actual=doc(notice['input'])
assert actual['attempts_remaining']==0
assert len(notice['invalid_inputs'])==15 and notice['old_flush_close_return']=='UNKNOWN'
refs={'V1235':audit['inventory']['launcher.actual.json'],'V1236':evidence,'V1237':binding,'V1238':notice['input'],'V1239':receipt}
checks={'V1236':checked(Path(evidence['path']).with_name('verify.py'),'52134bee619c5e0d00969360a30101108e7833f557a541204877426f819f2e55'),
  'V1239':checked(Path(receipt['path']).with_name('verify.py'),'4db2f31f1dddf1774fa6b38e1834d246856b85c894c45ec5b238ea5517a8d540')}
for k,x in actual['cases'].items():
    assert read(x['file'])==read(original) and bool(doc(x['notice'])['archive'])==(k=='complete')
paper=checked(HERE/'G2_NATIVE_CUSTODY_EVIDENCE_V12.md','5ec649b3b2579093943b7f2d5ea302ff6eb5cd892d012d160eff14c3050288c7')
body=read(paper).decode()
links=[(HERE/p).resolve() for p in re.findall(r'\]\(([^)]+)\)',body)]
previous=a['thesis_V1233_grouped_source_evidence']['paper']
read(previous)
wanted=[previous,*[audit['inventory'][k] for k in ('SCOPE.md','actual/cutoff.json','actual/outside.actual.json','actual/management.unknown.json')],
       evidence,binding,notice['input'],receipt]
assert len(links)==len(set(links))==9 and set(links)=={Path(x['path']) for x in wanted}
for x in wanted:read(x)
for key,ns in audit['durations_ns'].items():
    if key=='remaining_after_readback':
        assert f'{ns/1e9:.7f}' in body
    else:
        n=-ns if key.startswith('early') else ns
        assert f'{n/1e6:,.4f}'.replace('-','−') in body
for k,n in [('writer',184),('collector',185)]:assert audit['originals'][k]['observed_exit']==n
assert audit['retention']['confirmed_four_files']==13421 and audit['source_handles']==204 and len(audit['inventory'])==23
assert [x['notice_bytes'] for x in notice['outcomes'].values()]==[538,90,90]
report=dict(schema='g2-v1240-native-custody-thesis/1',anchor=ledger,paper=paper,verifier=ref(Path(__file__),Path(__file__).read_bytes()),
    refs=refs,checkers=checks,previous=previous,links=len(links),formal_native_starts=0,formal_native_remaining=1,
    formal_dispatch_allowed=False,goal_complete=False)
path=HERE/'evidence_index.json'
data=encode(report)
if path.exists():assert path.read_bytes()==data
else:create(path,data)
print(json.dumps([ref(path,data),report['verifier'],len(links)]))
