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

import ast
def acc(term):
    value,=[x for k,x in a.items() if term in k]
    return value
def d(n):return ROOT/'G2_V1353_R56_CURRENT_CATALOGUE_SAME_W_V1'
def make(p):return ref(p,p.read_bytes())

j=acc("r56_V1336")
cat=doc(j['catalogue'])
candidate=doc(j['candidate'])
files={Path(r['path']).name:r for r in candidate['files']}
def code(name):return read(files[name+'.py']).decode()
Ldr,WH,W,Rp=[code(n) for n in ['direct_loader','trusted_h','targeted_validator','root_provider']]
pr=acc("r56_V1310")
win=doc(pr['inputs'])

folder=ROOT/'G2_V1353_R56_CURRENT_CATALOGUE_SAME_W_V1'/'observations'
obs=checked(folder/'outside.actual.json','2579c2ca896b6c0ba6473d7f4b45d8d0b621d1de199d53f6a9f7bd8c3ef8c719')
out=doc(obs)
def getraw(name):return json.loads((folder/name).read_bytes())

h=getraw('H.actual.json')
prior_h=doc(acc('r56_V1328')['actual'])
prior_ref=doc(prior_h['terminals']['H'])['stdout']
r0=doc(prior_ref)['checks'][0]['modules']
assert len(r0)==116
def wire(o):return json.dumps(o,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')
base=Path(win['python']).parent
def recast(item):
 n,path,cached=item
 if n=='__main__':path=doc(out['intent'])['script']['path']
 if n=='_g2_local_module_origin_check':n='_local_prefix'
 if path and 'G2_V1302_R56_' in path:
    assert not cached
    path=files[Path(path).name]['path']
 return [n,path,cached]
m={x[0]:x for x in map(recast,r0)}
m["gc"]=['gc','','']
ordering=list(m)
for n in ('gc','msvcrt','contextlib','_weakrefset','threading'):ordering.remove(n)
i=ordering.index('_local_prefix')
ordering[i:i]=['gc','msvcrt','contextlib','_weakrefset','threading']
first=[m[n] for n in ordering]
last=first+[['encodings.utf_16_le',str(base/'Lib'/'encodings'/'utf_16_le.py'),str(base/'Lib'/'encodings'/'__pycache__'/'utf_16_le.cpython-312.pyc')]]

intent=doc(out['intent'])
assert intent['anchor']==ledger and intent['owner']['sha256']=='7f06f325a43e395288b4f80d5dbd7ab0c0ffbdebf9e60c7c5e5a8e6dc56090c9'
spec=doc(intent['inputs'])
assert spec['script']==intent['script'] and spec['build']==j['candidate'] and spec['catalogue']==j['catalogue']
for x in (intent['owner'],intent['scope'],intent['script'],spec['source'],spec['helper']):read(x)
assert out['ordinary_remaining']==0 and not out['automatic_retries'] and out['state']=='UNKNOWN_NO_RETRY'
assert prior_ref in doc(acc('r56_V1328')['independent'])['inventory']
assert len(out['offers'])==len(out['reports'])==2 and set(out['offers'])=={'ROOT','H'}
assert out['job_finished']['members']==[] and out['held']==out['released']==131
assert out['last_identity_ns']<out['closed_ns']<intent['deadline']
for k in ['protected_writes','formal_native_starts','formal_R56_starts','formal_dispatch_allowed']:assert not out[k]
originals=doc(out['held_records'])
assert len(originals)==len({x['identity'] for x in originals})==131
assert all(x['body_and_EOF_requested']==x['bytes']+1 for x in originals)
spellings=[]
for x in originals:
    path=Path(x["path"])
    obj=make(path)
    if x["path"]!=obj["path"]:
        assert path.parent==Path(r"C:\Windows\System32") and path.suffix.lower()=='.dll'
        assert path==path.resolve() and os.path.samefile(path,path.resolve())
        spellings.append([str(path),obj["path"]])
    assert (obj["bytes"],obj["sha256"])==(x["bytes"],x["sha256"])
seen={x['path']:x for x in originals}
for t in spec['originals']:
    assert all(seen[t['path']][k]==v for k,v in t.items())
ready=doc(out['ready'])
assert ready['intent']==out['intent'] and ready['formal_role_starts']==0
assert all(doc(ready['catalogues'][role])['rows']==cat['local'][role] for role in ('ROOT','H','L','W'))
members=[];terminals={}
parent=intent['holder']
for role in ('ROOT','H'):
    report=doc(out['reports'][role+'.actual.json'])
    terminal=getraw(role+'.terminal.json')
    born=doc(terminal['birth'])
    issued=doc(out['offers'][role])
    attempt=doc(report['intent'])
    key=born['info']['recipient']
    members.append(key['pid'])
    assert key==issued['info']['recipient'] and born['info']==issued['info']==attempt['info']
    assert born['info']['parent']==parent and born['original']=={**key,'exited':'0'} and issued['ready']==out['ready']
    assert issued['formal_authority'] is False and sorted(issued['job']['members'])==sorted(members)
    assert issued['attempt']==attempt['attempt']==digest(wire(born['info'])+role.encode()+bytes.fromhex(out['ready']['sha256']))
    assert terminal['closed'] and not terminal['late'] and terminal['exit']==2
    assert terminal['original']=={**key,'exited':terminal['original']['exited']}
    assert int(terminal['original']['exited'])>int(key['created'])
    if role=='H':assert terminal['original']==out['descendant_stamps'][role]
    if role=='ROOT':assert terminal==doc(out['root_terminal'])
    for name,stream in terminal['streams'].items():
        data=read(terminal[name])
        assert stream['returned']==len(data) and stream['eof'] and not stream['overflow']
        assert stream['eof']<=terminal['observed']
        if name=='stdout':assert json.loads(data)['receipt']==out['reports'][role+'.actual.json']
        else:assert name=='stderr' and not data
    assert not report['role_main_invocations'] and report['state']=='UNKNOWN_NO_RETRY'
    terminals[role]={k:terminal[k] for k in ('original','exit','stdout','stderr','streams','closed','late')}
    parent=key
assert int(terminals['H']['original']['exited'])<int(terminals['ROOT']['original']['exited'])
assert not any((folder/(r+'.birth.json')).exists() for r in ('L','W'))
assert h['issue']['message']=='RUNTIME_ORIGIN_UNKNOWN' and 'after_catalogue' in h['issue']['traceback']
assert getraw('ROOT.actual.json')['issue']['message']=='CHILD_FAILED_H' and 'EARLY_ROOT_END_L.born' in out['issue']
assert len(first)==117 and len(last)==118 and h['origins'][0]['calls']==46
for v,t in zip((first,last),h['origins'],strict=True):
    assert len(v)==t['module_count'] and digest(wire(v))==t['origins_digest']
assert [i[1] for i in first if i[1] and Path(i[1]).is_absolute()]==h['origins'][0]['absolute']
allowed={t['path'] for t in cat['local']['H']}|{intent['script']['path'],files['trusted_h.py']['path']}
assert {str(Path(name)) for _,name,_ in last if name and Path(name).is_absolute()}-allowed=={last[-1][1]}
assert last[-1][1] not in seen and last[-1][2] not in seen
assert all(last[-1][1] not in {x['path'] for x in group} for group in cat['local'].values())
assert 'bytes(text[:used*2]).decode("utf-16-le")' in code('serial_image_consumer')
assert len([x for x in last if x[2]])==47
assert all(digest(wire([*first[:i],last[-1],*first[i:]]))!=h['origins'][1]['origins_digest'] for i in range(117))
assert digest(wire(first+[[last[-1][0],last[-1][1],'']]))!=h['origins'][1]['origins_digest']

inventory=[make(x) for x in sorted(folder.iterdir())]
assert len(inventory)==28 and all(Path(z['path']).is_file() for z in inventory)
dest=HERE/'H.module_tables.reconstructed.json'
create(dest,encode({'schema':'digest-reconstruction-not-runtime-dump/1','prior_H':prior_ref,'script':intent['script'],'prior_component':pr['source'],
    'initial':first,'after_catalogue':last,'wire_sha256':[digest(wire(v)) for v in (first,last)]}))
report={'schema':'g2-v1354-independent-origin-refusal/1','anchor':ledger,'receipt':obs,'program':make(Path(__file__)),
    'inventory':inventory,'held_refs':out['held_records'],'held_and_released':131,'case_only_path_rechecks':spellings,'terminals':terminals,
    'state':'UNKNOWN_NO_RETRY','first_issue':h['issue']['message'],'phase':'H.after_catalogue','derived_consequences':['CHILD_FAILED_H','EARLY_ROOT_END_L.born'],
    'primary_run':out['intent'],'unstarted':['L','W'],'job_returned_empty':out['job_finished'],'reconstruction':make(dest),
    'observed_digests':[q['origins_digest'] for q in h['origins']],'counts':[len(first),len(last)],'new_module':last[-1],
    'not_in_custody_at_run':True,'position_refusals':117,'cache_alias_refusals':1,
    'limits':['Module names and paths reconstructed from equality to two observed SHA-256 values. No runtime dump of the second table.',
    'The codec source content and file identity in this failed attempt remain UNKNOWN. A later read cannot supply the historical missing handle.',
    'No new single-W conclusion and no update to V1311.'],
    'ordinary_remaining':0,'automatic_retries':0,'role_starts_in_audit':0,'formal_R56_starts':0,'formal_native_starts':0,
    'formal_native_remaining':1,'formal_dispatch_allowed':False,'actual_formal_overrun':'UNKNOWN'}
record=HERE/'independent.json'
create(record,encode(report))
print(make(record),report['new_module'],report['counts'])
