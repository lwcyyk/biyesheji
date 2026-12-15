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
ledger=checked(ROOT/"G2_V1241_PARTIAL_LEDGER_V1.json","ae7406d2b0d5d85ca0adaab465cd0342f674fb9ed1e9e019896fadcc86e060a6")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1241'
assert prior['acceptance']['sha256']=='6a13655190b7466eb4b5e96b113d706cf9eb282f699a699eadaba1c90b7c6a87'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import re
if not __debug__:raise RuntimeError()
evidence=checked(ROOT/'G2_V1243_NATIVE_DUAL_LATE_AND_REPORT_AUDIT_V1'/'dual_late.actual.json','71337e65c28cc2265168b2cc06ef955d41952614872dca19eb6a97b7c059bed4')
verifier=checked(Path(evidence['path']).with_name('verify.py'),'dc48669db3570c2fbac141ac006c4c8be91e0240482fcfbd1a1f8d4393ad337f')
audit=doc(evidence)
assert audit['anchor']==ledger and audit['ordinary_attempts_remaining']==0
for x in audit['inventory'].values():read(x)
assert audit['program']==a['native_V1237_to_V1239_return_notice']['worktree']
read(audit['program']);read(audit['unchanged_published'])
paper=checked(HERE/'G2_NATIVE_LATE_BODY_EVIDENCE_V13.md','74264d86664b3ccb6371ab8690bc8e571cbd1d6c271f92c60df77cb44383a2e3')
body=read(paper).decode()
links=[(HERE/x).resolve() for x in re.findall(r'\]\(([^)]+)\)',body)]
previous=a['thesis_V1240_native_custody']['paper']
read(previous)
assert len(links)==len(set(links))==8
wanted=[previous,evidence,*[audit['inventory'][k] for k in ('SCOPE.md','launcher.actual.json','actual/cutoff.json',
  'actual/management.unknown.json','actual/outside.before-collector-disposition.json','actual/outside.actual.json')]]
assert set(links)=={Path(x['path']) for x in wanted}
for k,d in audit['streams'].items():
    assert f"| {k} | {d['prefix_bytes']} | {d['late_bytes']} | {d['total_bytes']} | {d['additional_reads']} | {d['elapsed_to_EOF_ns']/1e6:.4f} |" in body
    assert d['EOF'] and d['total_bytes']==d['prefix_bytes']+d['late_bytes']
for label,k in [('最终报告之前','before_last_report'),('封存返回之后','after_report')]:
    t=audit['ordinary_telemetry'][k]
    assert f"| {label} | {t['tail_calls']} | {t['tail_read_requests']:,} | {t['tail_write_requests']:,} | {t['clock_reads']} |" in body
assert len(audit['inventory'])==23 and audit['observed_written_sizes_by_inventory']==38104
assert audit['durations_ns']['owner_final_readback_after_work_fence']==142100100
assert audit['delivered_events']==['BEGIN_ONLY'] and audit['raw_byte_differences']==audit['late_deliveries']==0
assert audit['first']=='UNKNOWN_NO_RETRY' and audit['final_report']['record_returned']
assert audit['retention']['confirmed_four_files']==6555 and audit['retention']['final_notice_bytes']==538
assert audit['retention']['cutoff_notice_bytes']==326 and [x['observed_exit'] for x in audit['originals'].values()]==[73,185]
report=dict(schema='g2-v1244-native-dual-late-body-thesis/1',anchor=ledger,paper=paper,verifier=ref(Path(__file__),Path(__file__).read_bytes()),
 refs={'V1242':audit['inventory']['launcher.actual.json'],'V1243':evidence},checkers={'V1243':verifier},previous=previous,
 links=len(links),formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,goal_complete=False)
path=HERE/'evidence_index.json'
data=encode(report)
if path.exists():assert path.read_bytes()==data
else:create(path,data)
print(json.dumps([ref(path,data),report['verifier'],len(links)]))
