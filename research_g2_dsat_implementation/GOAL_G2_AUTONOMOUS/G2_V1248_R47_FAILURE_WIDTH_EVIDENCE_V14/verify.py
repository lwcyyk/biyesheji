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
ledger=checked(ROOT/"G2_V1245_PARTIAL_LEDGER_V1.json","e05689a4e6ac4012ff901ab2782bee8d6d245ea58e90421328ffdf20c165a80b")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1245'
assert prior['acceptance']['sha256']=='cc7c1c152b6a84a4967ad5628983bef91cd86e0bd659b7d19539133e33635ef0'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import re
if not __debug__:raise RuntimeError()
first=checked(ROOT/'G2_V1246_R47_R997_TWO_FAILURE_FRAME_WIDTHS_V1'/'standalone_widths.json','b2ea3b0ba677e20af72926ab6f4bb766bbbfd4c2fc51b41ac9276cbd3dcfa66f')
second=checked(ROOT/'G2_V1247_R47_DRIVER_FAILURE_PAIR_WIDTHS_V1'/'pair_cost.json','7214f829c8c96070dc2c6c19337902b9dffe27ef822f2bcfcb80b0e9558e5b8d')
checks={'V1246':checked(Path(first['path']).with_name('verify.py'),'f0ebbb459e9a065ed58b50c5f3765ff6bcb70bbf3ef407722c0c5343b1901246'),
    'V1247':checked(Path(second['path']).with_name('verify.py'),'d24c159096e4df56b9a2f8152778c0fc9ef9bed3fbe657c4cc09329fd29b61db')}
d1=doc(first);d2=doc(second)
assert d1['anchor']==d2['anchor']==ledger and d1['old_sizing']==d2['review']==a['r47_V1200_R997_resource_decision_inputs']['review']
for item in [d1['source'],d2['source'],d2['executable'],d2['prior'],d1['old_timeout'],d1['old_sizing']]:read(item)
for ex in d1['historical_examples'].values():
    assert len(read(ex['streams']['stdout']))==ex['bytes'] and not read(ex['streams']['stderr'])
assert [v['bytes'] for v in d1['historical_examples'].values()]==[408,628]
assert d1['exclusive_upper']==865 and d1['minimum_margin']==159 and d1['stdout_slot']==1024
assert d1['preflight']['upper']==771 and all(y['rows']==264 for y in d1['terminal'].values())
assert d1['old_timeout_disposition']=='UNKNOWN_NO_RETRY'
assert [v['upper'] for v in d1['terminal'].values()]==[861,865]
assert len(d2['rows'])==28 and all(r['extra_over_diagnostic_including_LF']==1493-i*3 for i,r in enumerate(d2['rows'].values()))
assert d2['maximum_results_if_same_failure_fits']==67029 and d2['maximum_pair_if_same_failure_fits']==132565
x,y=d2['replacement_examples']
assert x['selected_early_bytes']==y['selected_early_bytes']==125 and x['codepoints']==43559 and y['codepoints']==43560
assert x['results_bytes']==524288 and y['results_bytes']==524300
paper=checked(HERE/'G2_R47_FAILURE_WIDTH_EVIDENCE_V14.md','0acc7c5d57c126047404e4326b5a039cd207ad9e6372dd9bec9dc47f2879108e')
body=read(paper).decode()
links=[(HERE/x).resolve() for x in re.findall(r'\]\(([^)]+)\)',body)]
previous=a['thesis_V1244_native_dual_late']['paper']
read(previous)
assert len(links)==len(set(links))==5 and set(links)=={Path(t['path']) for t in [previous,first,second,*checks.values()]}
report=dict(schema='g2-v1248-r47-failure-width-thesis/1',anchor=ledger,paper=paper,verifier=ref(Path(__file__),Path(__file__).read_bytes()),
 refs={'V1246':first,'V1247':second},checkers=checks,previous=previous,
 links=len(links),formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,goal_complete=False)
path=HERE/'evidence_index.json'
data=encode(report)
if path.exists():assert path.read_bytes()==data
else:create(path,data)
print(json.dumps([ref(path,data),report['verifier'],len(links)]))
