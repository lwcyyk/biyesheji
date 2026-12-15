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
ledger=checked(ROOT/"G2_V1350_PARTIAL_LEDGER_V1.json","20d873d67cfcd5c4c3ad309b3942236b58c3060aca1ec3b7fefd0da7f795f498")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1350'
assert prior['acceptance']['sha256']=='55ed3fb7d96d22b59b93590b5ccc52eb5201c9d155936a46284b31b6bf99141d'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

receipt=checked(ROOT/'G2_V1351_NATIVE_PRODUCER_TERMINAL_WIDTHS_V1'/'envelope.json','131feb0e1fca95960366801ee59b2b811c41b46917bafbd5bfea5cd152824520')
p=doc(receipt)

assert __debug__
inventory=[receipt,*(p[k] for k in ('program','scope','draft','shapes','prior','pricing')),*p['sources'].values()]
for item in inventory:read(item)
route=doc(a['V1332_V1334_current_routes_and_R47_inputs']['native_route'])['selected_components']
assert p['sources']=={k:route[k] for k in p['sources']}
# Compute the ASCII widths by counting tokens, escapes, punctuation and indentation. No formatting functions.
def chars(t):
    def unit(c):
        v=ord(c)
        if c in '\t\r\n\b\f"\\':return 2
        if 32<=v<=126:return 1
        return 12 if v>65535 else 6
    return 2+sum(map(unit,t))
def length(value,style,level=0):
    if value is None:return 4
    if type(value) is bool:return 5-int(value)
    if type(value) is int:return len(str(value))
    if type(value) is str:return chars(value)
    assert type(value) in (dict,list)
    n=len(value)
    if not n:return 2
    keys=0
    if type(value) is dict:
        keys=sum(chars(k)+(1 if style=='compact' else 2) for k in value)
        value=value.values()
    punctuation=2+(n-1)*(2 if style=='default' else 1)
    if style=='indent':
        punctuation+=n*(1+2*(level+1))+1+2*level
    return keys+punctuation+sum(length(t,style,level+1) for t in value)
sample=doc(p['shapes'])
assert sample['executable'] is False
obj=sample['samples']
m=p['manager']
actual={k:length(v,'compact' if k in ('evidence','release') else 'indent')+1 for k,v in obj.items()}
actual['stdout']=length(obj['result'],'default')+2
assert [actual[k] for k in ('result','success','max_early','stdout')]==[m[k] for k in ('final_superset','success_superset','early_max','stdout_crlf_superset')]
assert actual['evidence']==p['seal']['authority.terminal_evidence.json']
assert actual['release']==p['seal']['authority.custody_release.json']
assert len(p['early_record_and_notice'])==8
for reason,(n,out) in p['early_record_and_notice'].items():
    assert length({**obj['max_early'],'reason':reason},'indent')+1==n and out<=1024
assert len(obj['result']['source_guard_before_observer_create']['authority_checked_source_objects'])==8
assert len(obj['evidence']['verified_streams'])==3
assert len(obj['max_early']['extra']['failure_capture']['lanes'])==2
assert chars(obj['result']['issue']['message'])==2306
assert chars(obj['result']['child_failure']['path'])==3068
assert set(obj['result'])|set(obj['max_early']['extra'])==set(p['producer_fields'])
# The protected admission predicate has not changed.
pricing=doc(p['pricing'])
prefix=sum(pricing['precreate'].values())+40960
assert prefix==54831
bounds=doc(p['prior'])['maxima']
local=prefix+max(actual['result']+max(bounds.values()),actual['max_early'])
outer=actual['release']+actual['evidence']+max(actual['stdout'],1024)
g=dict(pricing['nonlocal_groups'])
assert g.pop('authority_and_outer_records')==589825
others=sum(g.values())+pricing['observer_file_envelope']
q=p['projection']
assert q['local']==local and q['outer_selected']==outer
assert q['other_owners_unchanged']==local+outer+others
ref14=a['native_V1347_V1348_P14_success_content_floor']['independent']
floor=doc(ref14)['selected_P_minimum']
inventory.append(ref14)
assert q['scenario_gap']==local+outer+others-1441792
assert q['if_P14_separate_gap']==q['scenario_gap']+floor
# Smallest relaxation: even zero bytes for all the revised slots and observer still fails given other selections + P.
no_revised=sum(g.values())+floor
assert no_revised>1441792
answer={'schema':'g2-v1352-reprice/1','anchor':ledger,'source':receipt,'inventory':inventory,'program':ref(Path(__file__),Path(__file__).read_bytes()),
        'state':'CROSSCHECKED_WIDTHS_FIVE_OTHER_GROUPS_STILL_DECISIVE','widths':actual,'local':local,'outer':outer,
        'fixed_five':g,'sum_five':sum(g.values()),'minimum_P_content':floor,'ignoring_manager_observer_and_outer':no_revised,
        'conditional_gap_without_these_three':no_revised-1441792,'full_projection_with_P_floor_gap':q['if_P14_separate_gap'],
        'limit':'Five groups are scenario caps, not proven minima. P14 only selected content. Full native resource qualification still open.',
        'formal_native_starts':0,'formal_native_remaining':1,'formal_dispatch_allowed':False,
        'formal_R56':'NOT_RUN','formal_28_54':'NOT_RUN','protected_writes':0,'role_starts':0,'actual_formal_overrun':'UNKNOWN'}
out=HERE/'independent.json'
create(out,encode(answer))
print(ref(out,out.read_bytes()),actual,no_revised,no_revised-1441792)
