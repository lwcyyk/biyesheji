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
def make(p):return ref(p,p.read_bytes())

j=acc("r56_V1336")
cat=doc(j['catalogue'])
candidate=doc(j['candidate'])
files={Path(r['path']).name:r for r in candidate['files']}
def code(name):return read(files[name+'.py']).decode()
Ldr,WH,W,Rp=[code(n) for n in ['direct_loader','trusted_h','targeted_validator','root_provider']]
pr=acc("r56_V1310")
win=doc(pr['inputs'])

diagnostic=checked(ROOT/'G2_V1354_R56_H_ORIGIN_DIGEST_RECONSTRUCTION_V1'/'independent.json','7a52aef7e0fdaeb098a0581f21ffe5f2c52bc1120deab01b1888dac9cc999691')
failure=doc(diagnostic)
assert failure['state']=='UNKNOWN_NO_RETRY' and not failure['ordinary_remaining']
run=doc(failure['receipt'])
old=doc(run['intent'])
basis=doc(old['inputs'])
assert basis['build']==j['candidate'] and basis['catalogue']==j['catalogue']
new_path=Path(failure['new_module'][1])
cache_path=Path(failure['new_module'][2])
assert new_path==Path(win['python']).parent/'Lib'/'encodings'/'utf_16_le.py' and not cache_path.exists()
assert new_path.is_file() and new_path.stat().st_nlink==1 and not new_path.lstat().st_file_attributes&0x400
extractor=doc(doc(j['actual'])['spec'])['extractor']
assert extractor['sha256']=='919eec8caf1c5a70265ca3c93a5dfcd74daef26df3d4b582cf8aafae0fdab0d0'

from collections import Counter
from contextlib import contextmanager,ExitStack
import types,zlib
s56=checked(ROOT/'G2_V1356_R56_CODEC_CATALOGUE_AND_ROOT_COST_V1'/'independent.json','f2e0abffe38667b7ac981c21fbf2786e20af80e64c959fd3cc8853fdd93f2232')
gate=doc(s56)
now=doc(gate['source'])
current=doc(now['originals'])[:111]
profiles=doc(gate['catalogue'])
assert len(current)==len({t['identity'] for t in current})==111 and not profiles['approved']
assert sum(t['bytes']+1 for t in current)==gate['partial_read']['external_current_once']
assert current[110]['path']==str(new_path)
prev=acc("r56_V1229")
oldbook=doc(prev['groups'])
receipt=doc(prev['readback'])
codec_ref=receipt['codec']
assert codec_ref['sha256']=='6e3958e8692474b03cbc5dd5524ec17bfc4c7e25ef9ef01a8dff49acdeb16634'
rows={Path(r['path']):r for r in current}
def rebind(record):
    q=Path(record['path'])
    if q not in rows:
        assert q.name in files and q.parent.name=='STAGED'
        src=files[q.name]
        q=Path(src['path'])
        assert rows[q]['sha256']==src['sha256']
    else:assert all(rows[q][k]==record[k] for k in ('sha256','bytes','identity'))
    assert rows[q]['links']==1
    return {k:rows[q][k] for k in ('path','identity','bytes','sha256')}
ab={k:sorted([rebind(t) for t in oldbook['profiles'][k]['rows']],key=lambda z:Path(z['path'])) for k in ('A','B')}
assert len(ab['A'])==71 and len(ab['B'])==8 and len({r['identity'] for key in ab for r in ab[key]})==79
assert ab['B']==oldbook['profiles']['B']['rows']
for extra in ('direct_loader.py','root_provider.py','utf_16_le.py','shutil.py','_compression.py','bz2.py','lzma.py'):
    assert not any(Path(x['path']).name==extra for v in ab.values() for x in v)
measured=doc(doc(doc(j['actual'])['terminal'])['stdout'])['cases']
role_amounts={}
for label in ('H','L','W'):
    selected,=[s for s in measured if s['role']==label and s['edition']=='new']
    available=Counter((Path(t['path']),t['requested']) for t in selected['items'] if t['phase'] in ('nonshared','fixed'))
    expected=Counter((Path(t['path']),t['bytes']+1) for key in ab for t in ab[key])
    assert expected<=available,expected-available
    role_amounts[label]=sum(width for path,width in expected.elements())
ro=doc(acc('r56_V1313')['proof'])
role_root=set(Path(t['path']) for t in profiles['local']['ROOT'] if t not in basis['initial'] and t['path']!=files['root_provider.py']['path'])
for t in ro['sources']:
    q=Path(t['base'])
    role_root.add(Path(files[q.name]['path']) if q.name in files else q)
assert all(Path(t['path']) in role_root for t in ab['A'])
role_amounts['ROOT']=sum(t['bytes']+1 for t in ab['A'])
assert sum(role_amounts.values())==sum((sum(t['bytes']+1 for t in ab[k]))*len(oldbook['profiles'][k]['members']) for k in ab)

def method(src,key):return next(n for n in ast.parse(src).body if getattr(n,'name',None)==key)
exec(compile(ast.Module([method(read(win['owner']),'Handles')],type_ignores=[]),'<ordinary release>','exec'),globals())
mod=types.ModuleType('readonly_holder')
mod.__file__=win['helper']['path']
exec(compile(read(win['helper']),mod.__file__,'exec',dont_inherit=True),mod.__dict__)
codec=types.ModuleType('data_check')
exec(compile(read(codec_ref),'<V1229 checker>','exec',dont_inherit=True),codec.__dict__)
assert codec.MEMBERS==dict(ROOT=('A','C'),H=('A','B','C'),L=('A','B','C'),W=('A','B'))
class Sink:
    def __init__(self):
        self.z=zlib.compressobj(9)
        self.packed=bytearray()
    def write(self,body):
        self.packed.extend(self.z.compress(body))
        return len(body)
    def finish(self):
        self.packed.extend(self.z.flush())
        return bytes(self.packed)
stack=Handles();held={};probes={};stream_info={}
packed={};checked_files=[]
def check(p):
    fd,h=held[p]
    f=os.fstat(fd)
    rec=rows[p]
    assert f.st_mtime_ns==rec['mtime'] and f.st_nlink==rec['links']
    observed=(mod.file_id(h),f.st_size,f.st_nlink)
    assert observed==(rec['identity'],rec['bytes'],rec['links'])
    return observed
@contextmanager
def matching(record):
    p=Path(record['path'])
    before=check(p)
    yield before
    assert check(p)==before
    checked_files.append(str(p))
def expect(key,items,data,h,why):
    try:codec.verify_only(key,items,data,h,matching)
    except ValueError as err:assert str(err)==why,(why,str(err))
    else:raise AssertionError(why)
    return why
def scenario(roles):
    # ROOT excluded means exactly 3 readers of both A and B. No ROOT catalogue or SDK credit in this row.
    proposed=sum(role_amounts[r] for r in roles)
    reader_archives=sum(len(packed[k])+1 for r in roles for k in ('A',) if r=='ROOT')+sum(len(packed[k])+1 for r in roles if r!='ROOT' for k in ('A','B'))
    once=sum(len(block)+1 for block in packed.values())
    fixed_gap=gate['partial_read']['gap_if_joint']
    optimistic=fixed_gap-proposed+reader_archives+once
    # H,L,W delta includes source checks and archive checks. Preserve all ROOT source check costs, count only its extra archive ID requests.
    fields=(3*(71+8+2)+int('ROOT'in roles)+2)*96
    member_control=receipt['supplemental_widths']
    extra=receipt['subtotal_costs']
    # Retain the entire historical harness, apart from the three archive bodies and IDs calculated on their own.
    other=extra['archives_control_harness_and_actual_ABI']-sum(receipt['owner_groups']['archive_'+k]['body']+96 for k in 'ABC')
    controls=other+extra['independent_reader_preludes']+extra['reader_program_sizes_with_probe']
    controls+=sum(v for k,v in member_control.items() if k not in ('all_SDK_original_reads','H_L_SDK_original_reads'))
    return dict(roles=roles,body_replaced=proposed,reader_streams=reader_archives,one_full_readback=once,
        optimistic_signed_gap=optimistic,additional_identity_requests=fields,
        signed_gap_with_identities=optimistic+fields,
        historical_controls_sensitivity=controls,signed_gap_with_historical_control_sizes=optimistic+fields+controls)
def main():
    claim=HERE/'read.intent.json'
    create(claim,encode(dict(scope=make(HERE/'SCOPE.md'),program=make(Path(__file__)),anchor=ledger,catalogue=s56,
        prior=prev['readback'],codec=codec_ref,ordinary_allowed=1,automatic_retries=0,role_starts=0)))
    result=dict(intent=make(claim),state='UNKNOWN_NO_RETRY',ordinary_remaining=0,role_starts=0,protected_writes=0,
        formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,formal_R56_starts=0,
        automatic_retries=0,actual_formal_overrun='UNKNOWN',formal_credit=0)
    try:
        try:
            with stack:
                for p in rows:
                    assert not p.lstat().st_file_attributes&0x400
                    held[p]=mod.original_source(stack,p)
                    check(p)
                cap=0
                for key,items in ab.items():
                    sink=Sink()
                    for item in items:
                        p=Path(item['path'])
                        assert p not in probes
                        fact,bill=mod.check_body(*held[p],item,copy=sink)
                        assert fact['bytes']==item['bytes'] and bill['body_and_EOF_requested']==item['bytes']+1
                        probes[p]=bill['body_and_EOF_requested']
                    packed[key]=sink.finish()
                    raw=sum(t['bytes'] for t in items)
                    row_hash=digest(codec.canonical(items))
                    original=codec.PROFILES[key]
                    limits=(len(items),raw,max(t['bytes'] for t in items),original[3],row_hash)
                    if key=='B':
                        assert limits==original and digest(packed[key])==oldbook['profiles'][key]['compressed_sha256']
                    else:
                        assert limits[0]==original[0] and limits[2]==original[2] and limits[4]!=original[4]
                        assert limits[1]!=original[1] and limits[1]<2097152
                        # Data-only local profile. No modification of the verifier, any executable input or protected file.
                        codec.PROFILES[key]=limits
                    assert len(packed[key])<=limits[3]
                    h=digest(packed[key])
                    m=codec.verify_only(key,items,packed[key],h,matching)
                    assert m['files']==len(items) and m['stream_end'] and m['logical_bytes']==raw
                    bad=[expect(key,items,packed[key],('a' if h[0]!='a' else 'b')+h[1:],'TRANSPORT_DIGEST'),
                         expect(key,items[:-1],packed[key],h,'FILE_COUNT')]
                    stream_info[key]=dict(profile=limits,verification=m,sha256=h,refusals=bad)
                    cap+=original[3]
                assert len(checked_files)==len(set(checked_files))==79
                for p in held:
                    if p not in probes:
                        fact,bill=mod.check_body(*held[p],rows[p])
                        probes[p]=bill['body_and_EOF_requested']
                    check(p)
                assert len(probes)==111 and sum(probes.values())==24732458
                result.update(paired=stream_info,reader_positions=role_amounts,one_body_EOF_per_primary=sum(probes.values()),
                    omitted_from_credits=['SDK all sites','loader and protected program inputs','Driver execution window','T01','codec','identity and access control','provider'],
                    ab_max_stream_sum=cap,ab_encoded_sum=sum(len(v) for v in packed.values()),cases=[scenario(list('HLW')),scenario(['ROOT','H','L','W'])])
        finally:result.update(held=len(held),closed=len(stack.closed))
        assert result['held']==result['closed']==111
        result['state']='CURRENT_AB_MEMORY_CHECK_AND_CONDITIONAL_SUBSTITUTIONS_ONLY'
        result['limits']=['Primary reads and two decodes in one ordinary process. Receiver counts and single readback are priced hypotheses.',
            'ROOT currently requires the body from each pinned source. Replacing that path has no formal credit.',
            'No new protected distribution, no imports from packed data, no new runtime grant. The earlier harness sensitivity is not an upper bound.']
    except BaseException:
        import traceback
        result['issue']=traceback.format_exc()[-1300:]
    dest=HERE/'ordinary.json'
    create(dest,encode(result))
    print(make(dest),result.get('issue'),result.get('paired'),result.get('cases'))
    return 2 if 'issue' in result else 0
if __name__=='__main__':raise SystemExit(main())
