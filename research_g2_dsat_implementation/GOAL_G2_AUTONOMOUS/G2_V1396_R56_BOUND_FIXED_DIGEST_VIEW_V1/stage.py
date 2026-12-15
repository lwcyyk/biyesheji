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
ledger=checked(ROOT/"G2_V1395_PARTIAL_LEDGER_V1.json","98cad8de01622469facb31927fb02b782dc9ec4ccaa95f7588e73a61934b8128")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1395'
assert prior['acceptance']['sha256']=='407c9b3cbbcbdb925d3f5dcb28697a1b6687ee1697c7d30a80beace214e47c3d'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
def acc(key):
    x,=[t for k,t in a.items() if key in k]
    return x
def d(n):
    p,=[p for p in ROOT.glob('G2_V'+str(n)+'_*') if p.is_dir()]
    return p
def at(v,name):return (d(v)/name).read_text('utf8')
def make(p):return ref(p,p.read_bytes())
def show(s,i,j):print('\n'.join(f'{n} {t[:190]}' for n,t in enumerate(s.splitlines(),1)if i<=n<=j))
def match(s,terms,lim=13):return [(i,t.strip()[:140])for i,t in enumerate(s.splitlines(),1) if any(k in t for k in terms)][:lim]
def functions(s):return [(x.lineno,x.name)for x in ast.walk(ast.parse(s)) if isinstance(x,(ast.FunctionDef,ast.ClassDef))]

j=acc("r56_V1336")
cat=doc(j['catalogue'])
candidate=doc(j['candidate'])
files={Path(r['path']).name:r for r in candidate['files']}
def code(name):return read(files[name+'.py']).decode()
Ldr,WH,W,Rp=[code(n) for n in ['direct_loader','trusted_h','targeted_validator','root_provider']]
pr=acc("r56_V1310")
win=doc(pr['inputs'])

corrected=acc("r56_V1355")
book=doc(corrected["catalogue"])
prior_group=acc("r56_V1357")
records=doc(prior_group["ordinary"])
roster=doc(doc(corrected["actual"])["originals"])[:111]
assert len(roster)==111 and sum(t['bytes']+1 for t in roster)==24732458

pair=acc('r56_V1371')
verify=acc('r56_V1373')
tree=acc('r56_V1376')
driver=acc('r56_V1378')
sdk=acc('r56_V1382')
receipts=[doc(ref)for ref in (pair['independent'],verify['independent'],tree['independent'],driver['lookup'],driver['independent'],sdk['independent'])]
p72,p75,p77,p79,p81,p83=receipts
catalogue=doc(driver['catalogue'])
primary=p79['current_physical']
assert len(primary)==114 and not catalogue['approved'] and not catalogue['execution_authorized']

archive=acc('r56_V1386')
tree89=acc('r56_V1389');readback91=acc('r56_V1391');rates93=acc('r56_V1393')
prep=doc(archive['independent']);trial=doc(tree89['actual']);observed=doc(tree89['independent'])
frozen=doc(tree89['intake'])
rates=doc(rates93['account'])
site_review=doc(readback91['independent'])
assignment=doc(p72['inputs'])
groups=assignment['group_inputs']
checker=read(frozen['checker']).decode()
protocol=read(frozen['script']).decode()
issuer=read(doc(trial['intent'])['owner']).decode()
def node(src,key):return next(t for t in ast.parse(src).body if getattr(t,'name',None)==key)
def line(src,key):return ast.get_source_segment(src,node(src,key))
def compact(obj):return json.dumps(obj,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')
def ident(r):return {k:r[k] for k in ('path','identity','sha256','bytes')}
assert observed['anchor']['sha256']==doc(acc('thesis_V1394')['index'])['anchor']['sha256']
assert observed['source']==tree89['actual'] and not observed['ordinary_remaining'] and not trial['ordinary_remaining']
assert rates['active']==tree89['independent'] and rates['production_sensitivity']['if_catalogue_only']['margin']==-691784

import types,sys,time
def take(r):return {k:r[k]for k in ('path','bytes','identity','sha256')}
groupA=groups['A']
fixed=rates['sites']['H']['fixed_items']
assert len(fixed)==4 and sum(x['bytes']+1 for x in fixed)==365773 and len({x['identity']for x in fixed})==4
for k in ('ROOT','H','L','W'):
    present={t['path'] for t in catalogue['local'][k]}
    assert [x for x in groupA if x['path']not in present]==fixed
    assert fixed==rates['sites'][k]['fixed_items']
def literal(src,key):
    return ast.literal_eval(next(item.value for item in ast.parse(src).body if isinstance(item,ast.Assign)and getattr(item.targets[0],'id',None)==key))
def select(name):
    t,=[z for z in fixed if Path(z['path']).name==name]
    return t
expect={}
for key in ('DRIVER','RUNNER','SUPERVISOR'):
    assert literal(WH,key)==literal(W,key)
    t=select(Path(literal(W,key)).name)
    assert t['path']==literal(W,key) and t['sha256']==literal(WH,key+'_SHA')==literal(W,key+'_SHA')
    expect[t['path']]=t['sha256']
v=select('targeted_validator.py')
assert all(v[k]==files['targeted_validator.py'][k]for k in ('path','sha256','bytes'))
assert literal(WH,'VALIDATOR_SHA')==v['sha256']
expect[v['path']]=v['sha256']
assert set(expect)=={q['path']for q in fixed}
assert 'data = pinned(sources[name])' in WH and 'data = read_pin(sources[name])' in W
assert 'require(digest is None or hashlib.sha256(data).hexdigest() == digest' in WH
assert 'require(frozen_hash is None or hashlib.sha256(data).hexdigest() == frozen_hash' in W
assert 'protection.pin_source(reference)' in Rp
assert not any(t['path']==v['path']and t['sha256']!=v['sha256']for t in primary)
assert all(take(next(x for x in primary if x['path']==t['path']))==t for t in fixed)
assert frozen['checker']['sha256']=='9f854d9eeabada0e5079ff94ebd2a56e1529cdd3785166b8bcf43dbf16f733b5'
helper=win['helper'];caller=win['owner']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert caller['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
abi=files['g2_platform_abi.cp312-win_amd64.pyd']
assert abi['sha256']=='6958505a12a4ed288a32a346cf2ae9a437c72d8d1a1a69728e55e09e6da62079'
instrument=doc(doc(j['actual'])['spec'])['extractor']
assert instrument['sha256']=='919eec8caf1c5a70265ca3c93a5dfcd74daef26df3d4b582cf8aafae0fdab0d0'
scope96=checked(ROOT/'G2_V1396_R56_BOUND_FIXED_DIGEST_VIEW_V1'/'SCOPE.md','b02b5ce4bbadc7081513c50f215eb29c96f6d5a9f3c5c3ee5b1bbdcd90bec757')

suffix="\n# A data-only digest observer. Never hands out any decoded bytes.\n_FIXED_BINDING='4c2cf8ea315a59f94e417af48df153e53906877fb101ae411cc5c06fc629b00f'\n\ndef live_pair(value):\n    need(type(value)is dict and set(value)=={'recipient','holder'},'PROCESS_SET')\n    for v in value.values():\n        need(type(v)is dict and set(v)=={'pid','created'} and type(v['pid'])is int and 0<v['pid']<2**32\n             and type(v['created'])is str and 0<len(v['created'])<=20 and v['created'].isascii() and\n             v['created'].isdecimal() and 0<int(v['created'])<2**64 and str(int(v['created']))==v['created'],'PROCESS_INSTANCE')\n    need(value['recipient']['pid']!=value['holder']['pid'],'DISTINCT_HOLDER')\n    return canonical(value)\n\nclass FixedDataSession:\n    \"\"\"One ordinary consumer under a live holder. Never an approval or code loader.\"\"\"\n    def __init__(self,batch,role,certificate,holder_pair,rows,channel_pin,path_probe):\n        need(type(batch) is SourceBatch and role in ('H','L','W') and batch.role==role and batch.state=='CREATED',\n             'FIXED_MEMBER')\n        need(type(certificate)is bytes and 0<len(certificate)<=49152 and\n             type(channel_pin)is str and sha(certificate)==channel_pin,'FIXED_CONFIGURATION')\n        report=json.loads(certificate,object_pairs_hook=unique)\n        need(type(report)is dict and set(report)=={'schema','data_only','role','process','batch','fixed'} and\n             report['schema']=='g2-v1396-data-digests/1' and report['data_only']is True and report['role']==role\n             and report['batch']==batch.ctl,'FIXED_SCOPE')\n        self.instances=live_pair(holder_pair)\n        need(live_pair(report['process'])==self.instances and report['process']['holder']==batch.data['holder'],'FIXED_IDENTITY')\n        need(type(rows)is list and canonical(rows)==canonical(report['fixed']) and sha(canonical(rows))==_FIXED_BINDING,\n             'FIXED_ROWS')\n        need(all(r in batch.data['groups']['A']and r not in batch.data['groups']['B']for r in rows),'MEMBERSHIP')\n        self.batch=batch\n        self.pin=channel_pin\n        self.rows={r['path']:dict(r) for r in rows}\n        self.path_probe=path_probe\n        self.state='INITIAL'\n        self.inflight=None\n        self.counters=[]\n        self.closed=set()\n    def enter(self,key,row,evidence):\n        need(self.state=='VERIFYING' and self.inflight is None,'FIXED_ORDER')\n        if row['path']not in self.rows:return\n        path=row['path']\n        need(key=='A' and row==self.rows[path] and path not in self.closed,'FIXED_SOURCE')\n        need(evidence==(row['identity'],row['bytes'],1),'FIXED_ORIGINAL')\n        # Use the caller's current path predicate, including parent metadata checks.\n        observed=self.path_probe(path,True)\n        need(observed[2]==row['bytes'] and observed[4]==1,'FIXED_INITIAL_SHAPE')\n        self.inflight=(path,observed,sha256(),0)\n    def update(self,row,part):\n        if self.inflight is None:\n            need(row['path']not in self.rows,'FIXED_UNTRACKED')\n            return\n        path,observed,h,n=self.inflight\n        need(row==self.rows[path] and type(part)is bytes and 0<len(part)<=BLOCK and n+len(part)<=row['bytes'],'FIXED_CHUNK')\n        h.update(part)\n        self.inflight=(path,observed,h,n+len(part))\n    def leave(self,row):\n        if self.inflight is None:\n            need(row['path']not in self.rows,'FIXED_MISSING')\n            return\n        path,observed,h,n=self.inflight\n        need(row==self.rows[path] and self.path_probe(path,False)==observed,'FIXED_PATH_DRIFT')\n        need(n==row['bytes'] and h.hexdigest()==row['sha256'],'FIXED_DIGEST')\n        self.closed.add(path)\n        self.counters.append(dict(path=path,identity=row['identity'],bytes=n,sha256=h.hexdigest()))\n        self.inflight=None\n    def check_once(self,observe):\n        need(self.state=='INITIAL','FIXED_ONCE')\n        self.state='VERIFYING'\n        def actual():\n            v=observe()\n            need(live_pair(v)==self.instances,'FIXED_PAIR_CHANGED')\n            return v\n        try:\n            result=self.batch.run(actual,fixed=self)\n            need(self.inflight is None and self.closed==set(self.rows) and\n                 sha(canonical(self.counters))==_FIXED_BINDING,'FIXED_INCOMPLETE')\n            end=self.batch.finish(actual,json.loads(self.instances))\n            need(self.batch.state=='DATA_VERIFIED_ONLY','FIXED_END')\n            receipt=dict(role=self.batch.role,channel=self.pin,proof=result,last=end,\n                process=json.loads(self.instances),verified=[dict(t) for t in self.counters],\n                data_only=True,formal_credit=0)\n            self.state='COMPLETE_DATA_ONLY'\n            return receipt\n        except BaseException:\n            self.inflight=None\n            self.counters.clear()\n            self.state='UNKNOWN_NO_RETRY'\n            raise\n"

def one(t,a,b):
    assert t.count(a)==1,a
    return t.replace(a,b,1)
s=checker
pairs=[
('def verify_only(group,rows,packed,expected,check_original):','def verify_only(group,rows,packed,expected,check_original,*,fixed=None):'),
('            h=sha256()\n            left=',"            if fixed is not None:fixed.enter(group,row,fact)\n            h=sha256()\n            left="),
('                h.update(data)\n                left-=', '                h.update(data)\n                if fixed is not None:fixed.update(row,data)\n                left-='),
("            need(h.hexdigest()==row['sha256'],'FILE_DIGEST')","            need(h.hexdigest()==row['sha256'],'FILE_DIGEST')\n            if fixed is not None:fixed.leave(row)"),
('    def packed(self,codec,group,records,archive):','    def packed(self,codec,group,records,archive,*,fixed=None):'),
("archive['sha256'],self.check_source)","archive['sha256'],self.check_source,fixed=fixed)"),
('    def run(self,check):','    def run(self,check,*,fixed=None):'),
('self.current.packed(self.table,key,inputs,pack)','self.current.packed(self.table,key,inputs,pack,fixed=fixed)')]
for k,v in pairs:s=one(s,k,v)
verify=s
for k,v in reversed(pairs):verify=one(verify,v,k)
assert verify==checker
text=s+suffix
compile(text,'fixed_source_view.py','exec',dont_inherit=True)
assert not any(isinstance(n,ast.Call)and ast.unparse(n.func)in ('exec','eval','compile')for n in ast.walk(ast.parse(text)))
import difflib
diff=''.join(difflib.unified_diff(checker.splitlines(True),text.splitlines(True),fromfile='V1389/source_batch.py',tofile='V1396/fixed_source_view.py',n=1))
assert digest(compact(fixed))=='4c2cf8ea315a59f94e417af48df153e53906877fb101ae411cc5c06fc629b00f'
source=HERE/'fixed_source_view.py'
patch=HERE/'digest_observer.patch'
create(source,text.encode());create(patch,diff.encode())
decision=dict(schema='g2-v1396-fixed-position-observer/1',state='LOCAL_DIAGNOSTIC_VERIFIER_ONLY',anchor=ledger,
    scope=scope96,program=make(Path(__file__)),original=frozen['checker'],source=make(source),patch=make(patch),
    sites=fixed,group=tree89['independent'],prior=tree89['intake'],root=files['root_provider.py'],
    targets=[files['trusted_h.py'],files['targeted_validator.py']],readers=['H','L','W'],
    input_caps=win['limits'],replaced_formal_calls=0,formal_credit=0,role_starts=0,protected_writes=0,
    formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,formal_R56_starts=0)
out=HERE/'component.json';create(out,encode(decision))
print(make(out),make(source),len(text.encode())-len(checker.encode()))
