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
ledger=checked(ROOT/"G2_V1403_PARTIAL_LEDGER_V1.json","a4591969a9b09ac526a9557462bc64fd9f7f7e516939e09a96342f4bd1974225")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1403'
assert prior['acceptance']['sha256']=='e6049477434b77b12c53e9e26a096d422c485563b71ebcd0f95cadd27658307c'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
def make(p):return ref(p,p.read_bytes())
def acc(term):
    x,=[v for k,v in a.items()if term in k];return x
def d(n):
    p,=[p for p in ROOT.glob(f'G2_V{n}_*')if p.is_dir()];return p
def at(n,name):return (d(n)/name).read_text('utf8')
def pick(t,k):return next(n for n in t.body if getattr(n,'name',None)==k)
def show(s,i,j):print('\n'.join(f'{n} {t[:180]}' for n,t in enumerate(s.splitlines(),1)if i<=n<=j))
def match(s,*terms):return [(n,t[:160]) for n,t in enumerate(s.splitlines(),1)if any(k in t for k in terms)]
prior_loop=acc('r47_V1358')
study=doc(prior_loop['current'])
price=doc(prior_loop['independent'])
sref=study['supervisor']
s=read(sref).decode('utf8')
source_tree=ast.parse(s)
driver_ref=study['driver']
drv=read(driver_ref).decode()
lock,roster,policy=map(doc,study['control'])
assert sref['sha256']==policy['supervisor_sha256']==roster['supervisor_sha256']
assert all(v['approved'] is False and v['execution_authorized'] is False for v in (policy,roster,lock))
assert not any(t['approved_maximum'] for t in policy['resources'])
assert study['formal_approved_resources']==a['formal_approved_resources']
assert not study['formal_dispatch_allowed']
numbers=doc(study['review'])['based_on_old_draft_except_these_two_fields']

mref=checked(d(1405)/'candidate.json','081ef9275c4ce59121d084ed3f6e1a169f6e130a04f0be0119438d8eeb35a312')
meta=doc(mref)
assert meta['anchor']==ledger and meta['reference']==sref
sep=read(meta['statement'])
t=read(meta['candidate']).decode()
tree=ast.parse(t)

m6=checked(d(1406)/'branches.json','2657c15d072cfbef76bb01e9e6ed920c61cf8dafac4204c4d65302e6aa872fe9')
r6=doc(m6)
assert r6['inputs']==mref and r6['cases']==32
oldrows={r['case']:r for r in r6['results']}

statement=checked(HERE/'SEPARATION.md','7f11df1e3c34311a4c23c43bd7d1417f2303eb1f720295eec596b1888527e3a2')
assert all(oldrows['head_'+str(k)]['cleanup_errors']==['FINAL_JOB_QUERY']for k in range(5610,5614))
assert t.count('    need = readback_checks + summary_checks + final_job_calls')==1
name='run_dsat_poison28_supervisor_r1407.py'
u=t.replace(Path(meta['target']).name,name).replace('    need = readback_checks + summary_checks + final_job_calls','''    # Both remaining read handles close before the final ordinary Job queries.
    # cleanup=True expands their own ceiling but their charges stay in api.counts.
    reader_closes = 2 * (1 + 1)  # hard-deadline QPC and CloseHandle, per stream
    need = readback_checks + summary_checks + reader_closes + final_job_calls''')
assert len(u.splitlines())==len(t.splitlines())+3
orig_tree=tree
tree=ast.parse(u,feature_version=(3,12))
assert [ast.dump(x)for x in orig_tree.body if getattr(x,'name',None)!='require_t20_terminal_api_headroom' and x.lineno!=26]==[ast.dump(x)for x in tree.body if getattr(x,'name',None)!='require_t20_terminal_api_headroom' and x.lineno!=26]
model=read(r6['program']).decode()
assert r6['program']['sha256']=='8061699340d610ae0eb4dbdb5e3c2553534b21a93e943b1ba9df838061726f1e'
portion=model[model.index('# Execute the unmodified'):model.index('cases=[Lab(')]
exec(compile(portion,'<frozen in-memory lab>','exec'))
# Two simultaneous frontiers, the second includes sustained monitoring and six full frames.
rows=[]
for title,kwargs,bound in [('quiet',{},5614),('long_raw',dict(signal_at=90,raw=(16384,8192)),7715),
     ('corrected_raw',dict(signal_at=180,raw=(16384,8192),correct=1),7895)]:
    for cap in range(bound-5,bound+2):
        r=Lab(title+'_'+str(cap),cap=cap,**kwargs).run()
        assert not r['cleanup_errors'] and r['final'] and r['terminal'] and all(r['eof'].values()),r
        if cap<bound:
            assert not r['t20'] and r['error']=='T20_PARENT_QPC_ALLOWANCE' and r['result']==1
        else:assert r['t20'] and not r['error'] and r['result']==0
        rows.append(dict(group=title,cap=cap,t20=r['t20'],error=r['error'],result=r['result'],
            calls=r['calls'],terminal=r['terminal'],closed=r['closed'],final=r['final'],eof=r['eof'],
            cleanup_errors=r['cleanup_errors'],end=r['chain_end']))
assert tree.body and Path(meta['target']).parent==Path(sref['path']).parent
create(HERE/name,u.encode())
from difflib import unified_diff
delta=''.join(unified_diff(s.splitlines(True),u.splitlines(True),fromfile=Path(sref['path']).name,tofile=name))
create(HERE/'r1266_to_r1407.diff',delta.encode())
result=dict(schema='g2-r47-r1407-model/1',scope='Unpublished candidate, controlled model, rolling T20 headroom only',
    anchor=ledger,original=meta['reference'],wait_component=mref,prior=m6,statement=statement,program=make(Path(__file__)),
    candidate=make(HERE/name),target=str(Path(sref['path']).with_name(name)),delta=make(HERE/'r1266_to_r1407.diff'),
    driver=driver_ref,added_bytes_vs_published=len(u.encode())-sref['bytes'],
    headroom=dict(t20=271,append=4,two_readers=4,last_job=3,total=282,cleanup_guard=32),cases=rows,
    formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,formal_R47_starts=0,protected_writes=0,
    automatic_retries=0,formal_approved_resources=a['formal_approved_resources'])
create(HERE/'boundary.json',encode(result))
print(make(HERE/'boundary.json'),result['candidate'],len(rows))
