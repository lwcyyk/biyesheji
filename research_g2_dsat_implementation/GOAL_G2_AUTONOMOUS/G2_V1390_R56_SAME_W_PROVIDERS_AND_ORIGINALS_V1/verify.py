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
ledger=checked(ROOT/"G2_V1385_PARTIAL_LEDGER_V1.json","28f11ffda2d478d3b7666379f623cf28aac5fc417c31be1ad66c6973b3ffcf03")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1385'
assert prior['acceptance']['sha256']=='2b086e42d59fea9c5083cf86068cac05fc65601e85709bdba6ab698c00588cce'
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

import sys,types,ctypes,time,subprocess,traceback,zlib,struct
from ctypes import wintypes
from contextlib import ExitStack
def compact(data):return json.dumps(data,ensure_ascii=True,sort_keys=True,separators=(',',':')).encode('ascii')
def method(src,k):return next(t for t in ast.parse(src).body if getattr(t,'name',None)==k)
def raw_reference(item):return {k:item[k]for k in ('path','bytes','identity','sha256')}
def unique_load(x,name):
    candidate=types.ModuleType(name)
    candidate.__file__=x['path']
    exec(compile(read(x),candidate.__file__,'exec',dont_inherit=True),candidate.__dict__)
    return candidate
assert __debug__ and not ctypes.windll.shell32.IsUserAnAdmin()
helper=win['helper']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
assert win['owner']['sha256']=='e0feed5c58d7abce2d7689d5e2c5c604282f83e2dd8b17eb4ee2e2bf750f4beb'
mod=unique_load(helper,'_held')
exec(compile(ast.Module([method(read(win['owner']),k) for k in ('Handles','stamp','guard','recheck')],type_ignores=[]),'<fixed-custody>','exec'),globals())
api=ctypes.WinDLL('kernel32.dll',use_last_error=True)
api.GetProcessTimes.argtypes=[wintypes.HANDLE]+[ctypes.POINTER(ctypes.c_ulonglong)]*4
api.GetProcessTimes.restype=wintypes.BOOL
api.GetProcessId.argtypes=[wintypes.HANDLE];api.GetProcessId.restype=wintypes.DWORD
clock=time.perf_counter_ns
previous_assembly=doc(p72['inputs'])
groups=previous_assembly['group_inputs']
assert p72['checker']['sha256']=='f5d658498cb21c4492d70c895f37b9a3be26a1558115a7614ed2976458a2ff14'
codec=unique_load(p72['checker'],'_verification_only')
index={t['path']:t for t in primary}
for k,v in groups.items():
    codec.validate(k,v)
    assert all(index[row['path']]['links']==1 and raw_reference(index[row['path']])==row for row in v)
    assert digest(compact(v))==codec.PROFILES[k][4]
assert set(groups)=={'A','B'} and sum(len(v)for v in groups.values())==79
prices={k:p72['streams'][k]['stream']['bytes'] for k in groups}
weights={k:1+len([role for role,g in previous_assembly['members'].items()if k in g])for k in groups}
assert weights=={'A':5,'B':4} and prices=={'A':429436,'B':45213}
cap=33554432
assert p83['terms']['conditional_total']-cap==71828
assert p83['terms']['plus_earlier_fallback_gap']==240788

ref86=checked(ROOT/'G2_V1386_R56_DEFLATE_PROVIDER_COMPARISON_V1'/'actual'/'outside.actual.json','c1de83db32c66756c16fdb1eba99562c378758bbe01514e927ab209fcab1c249')
attempt=doc(ref86)
ticket=doc(attempt['intent'])

report87=checked(ROOT/'G2_V1387_R56_ENCODER_INDEPENDENT_READBACK_V1'/'independent.json','aeaab1fd97c81aaf8039dbde9b2d890f5053d29ced3684fc75383be5e0d5c74d')
check87=doc(report87)
assert check87['offline']==ref86 and check87['projection']['reduction']==100738
prev=doc(tree['actual'])
assert prev['state']=='UNKNOWN_NO_RETRY' and not prev['ordinary_remaining']
template=doc(prev['intent'])
prior_inputs=doc(template['inputs'])
controls=doc(prev['ready'])
lib88=checked(ROOT/'G2_V1388_R56_BOUNDED_CONTROL_ENVELOPES_V1'/'bounded_control.py','8e69d06c3c8fa00426bb1fb32d9b79bc7b04a30bdd1b3e4619b92b34aca1ea35')
control=unique_load(lib88,'_data_bound')

window=ROOT/'G2_V1389_R56_BOUND_CONTROL_AND_PROVIDER_TREE_V1'
live=window/'observations'
rec89=checked(live/'outside.actual.json','4e38ff361b756a0c3467590ca9098c0435e286bc8ca5c8c89430614be23a3f59')
run=doc(rec89)
owner_intent=doc(run['intent'])
frozen=doc(owner_intent['inputs'])
inside={k.split('.')[0]:doc(t)for k,t in run['reports'].items()}
def localfile(name):return json.loads((live/name).read_bytes())
def packed(ref):
    raw=read(ref)
    full=control.control_unpack(raw,ref['sha256'])
    return json.loads(full)
ready=packed(run['ready'])
common=doc(run['common'])
held=doc(run['held_records'])
order=('ROOT','H','L','W')

from collections import Counter
import re
assert run['anchor']==owner_intent['anchor']==frozen['anchor']==ledger
assert run['state']=='ORDINARY_CURRENT_CODES_GROUPS_AND_W_OBSERVED'
assert owner_intent['owner']['sha256']=='5e3f9e100dd531a46ab3caf5ddcd0283b826d5fd723a72c41043461d593cd094'
assert owner_intent['inputs']['sha256']=='d8bab6f640a85056312d585b869264347c7d07da5fc7c9f82c0cc3326dce65d4'
assert owner_intent['script']==frozen['script']==ready['script']
assert not any(run[k]for k in ('formal_native_starts','automatic_retries','ordinary_remaining','formal_R56_starts','protected_writes','formal_dispatch_allowed'))
assert run['formal_native_remaining']==1 and run['query_and_job_close_returned']
assert not any(frozen[k] for k in ('approved','execution_authorized','formal_dispatch_allowed','automatic_retries','formal_role_starts'))
assert frozen['ordinary_quota']==1 and frozen['maximum_children']==4 and frozen['previous']==tree['actual']
assert frozen['catalogue']==driver['catalogue'] and frozen['provider']==driver['independent'] and frozen['standard_streams']==report87
assert frozen['control_library']==lib88 and frozen['source_pair']==j['candidate'] and not candidate['formal_loader_enabled']
assert frozen['job']==prior_inputs['job'] and frozen['limits']==prior_inputs['limits']==ready['limits']
assert frozen['job']==dict(flags=776,active=4,per_process=134217728,aggregate=268435456,ws_min=204800,ws_max=67108864)
assert ready['holder']==owner_intent['holder'] and ready['files']==files and ready['intent']==run['intent']
assert ready['group_checker']==frozen['checker'] and ready['initial']==controls['initial']
assert read(frozen['control_library']) in read(frozen['script'])
for n in ('workload','owner_budget','drain','launch','role_launch','census','Local','restrict','check_loaded'):
    assert ast.dump(method(read(frozen['script']),n))==ast.dump(method(read(template['script']),n))
for n in ('exercise','run_tree','make_job','check_handle','snapshot','sample'):
    assert ast.dump(method(read(owner_intent['owner']),n))==ast.dump(method(read(template['owner']),n))
for n in ('SourceBatch','validate','verify_only'):
    assert ast.dump(method(read(frozen['checker']),n))==ast.dump(method(read(p72['checker']),n))
assert len(held)==len({t['identity']for t in held})==len({Path(t['path'])for t in held})==run['held']==run['released']==145
pin={Path(t['path']):t for t in held}
for t in held:
    p=Path(t['path']);b=p.read_bytes()
    assert p.resolve()==p and p.stat().st_nlink==t['links'] and len(b)==t['bytes']and digest(b)==t['sha256']
    assert t['body_and_EOF_requested']==t['bytes']+1 and t['reads']==(t['bytes']+65535)//65536+1
for rec in primary:
    assert raw_reference(pin[Path(rec['path'])])==raw_reference(rec)
for z in [*files.values(),owner_intent['owner'],owner_intent['inputs'],owner_intent['script'],frozen['checker'],frozen['builder'],frozen['control_library'],
          frozen['catalogue_packet'],frozen['scope'],run['ready'],ready['group_control'],*ready['catalogues'].values(),*run['offers'].values()]:
    assert all(pin[Path(z['path'])][k]==z[k] for k in ('path','bytes','sha256'))
def decode(item):
    data=read(item)
    assert data[:8]==b'G2R56D01' and len(data)<=65536
    n=int.from_bytes(data[8:12],'little')
    assert 0<n<=262144
    obj=zlib.decompressobj()
    plain=obj.decompress(data[44:],n+1)
    assert len(plain)==n and sha256(plain).digest()==data[12:44] and obj.eof and not obj.unused_data and not obj.unconsumed_tail
    if 'decoded_bytes' in item:assert item['decoded_bytes']==n and item['decoded_sha256']==digest(plain)
    return plain
assert decode(frozen['catalogue_packet'])==read(driver['catalogue'])
assert json.loads(decode(run['ready']))==ready
group=packed(ready['group_control'])
assert json.loads(decode(ready['group_control']))==group and group['groups']==groups and not group['eligible']and group['fixture_only']
assert group['holder']==owner_intent['holder'] and group['archives']==frozen['prepared']
assert group['end']==ready['deadline_ns']==owner_intent['deadline']
assert doc(run['archives'])['items']==frozen['prepared']
archive_requests=0
for k,item in group['archives'].items():
    assert item==raw_reference(pin[Path(item['path'])])
    assert all(check87['evidence'][k]['compressed'][q]==item[q]for q in ('sha256','bytes','path'))
    original=read(item)
    obj=zlib.decompressobj()
    raw=obj.decompress(original,codec.PROFILES[k][1]+1)
    assert obj.eof and not obj.unused_data and not obj.unconsumed_tail
    cursor=0
    for x in groups[k]:
        next_position=cursor+x['bytes']
        assert raw[cursor:next_position]==read(x)
        assert raw_reference(pin[Path(x['path'])])==x
        cursor=next_position
    assert cursor==len(raw)
    archive_requests+=len(original)+1
initial=ready['initial']
before,after=common['before'],common['after']
assert common['offers']==run['offers'] and inside['W']['sample_bound']==run['common']
mark=doc(common['mark'])
assert mark['used']==inside['W']['before'] and mark['receipt']==inside['W']['witness']
def job(s,members):
    assert s['members']==sorted(members)
    assert all(s[key]==frozen['job'][key]for key in ('active','flags','per_process','aggregate'))
    assert 0<=s['peak_job']<=s['aggregate'] and 0<=s['peak_process']<=s['per_process']
def window_check(step,who):
    assert step['birth']==who and step['ws']['flags']&4 and not step['ws']['flags']&8
    assert step['ws']['maximum']==67108864 and step['ws']['minimum']==204800
    assert 0<step['working_set']<=step['peak_ws'] and step['peak_commit']>0
job(run['job_created'],[]);job(run['job_finished'],[])
parent=owner_intent['holder']
members=[];prior_exit=2**64
terminals={};summary={};streams=Counter()
for ix,role in enumerate(order):
    x=inside[role]
    q=run['root_terminal'] if ix==0 else inside[order[ix-1]]['next_terminal']
    term=doc(q);offer=doc(run['offers'][role]);b=doc(term['birth']);req=doc(x['intent'])
    assert term['birth']==offer['birth'] and term==localfile(role+'.terminal.json')
    who=b['info']['recipient']
    assert req['info']==b['info']==offer['info'] and req['info']['role']==role and req['info']['parent']==parent
    assert req['info']['holder']==owner_intent['holder'] and req['ready']==offer['ready']==b['ready']==run['ready']
    assert offer['member'] and not offer['formal_authority'] and x['outer_record']==run['offers'][role]
    assert b['original']=={**who,'exited':'0'}=={**term['original'],'exited':'0'}
    assert int(parent['created'])<=int(who['created'])<int(term['original']['exited'])<=prior_exit
    if ix==0:
        assert run['root_birth']==term['birth']
        job(run['assigned'],[who['pid']])
    else:
        assert run['descendant_stamps'][role]==term['original']
        assert term['observed']<inside[order[ix-1]]['end']
    members.append(who['pid']);assert len(set(members))==len(members)
    job(offer['job'],members)
    window_check(offer['initial'],who);window_check(common['window'][role],who)
    assert b['began']<=b['observed']<=offer['initial']['begin']<=offer['initial']['end']<=offer['issued']<mark['at']
    assert req['begin']<mark['at']<=before['at']<=common['window'][role]['begin']<=common['window'][role]['end']<=after['at']<x['end']<=term['observed']
    assert x['end']-req['begin']<20000000000 and term['observed']<=run['last_identity_ns']
    assert term['exit']==0 and not term['late'] and term['closed'] and term['stdin_bytes']==len(compact(b['info']))
    assert doc(term['stdout'])['receipt']==run['reports'][role+'.actual.json'] and read(term['stderr'])==b''
    for key,line in term['streams'].items():
        assert x['end']<=line['eof']<=term['observed'] and line['read_calls']>=1 and not line['overflow']
        assert term[key]['bytes']==line['returned']<=line['requests']
        streams.update({k:line[k]for k in ('requests','read_calls','returned','peeks')})
    token=digest(compact(b['info'])+role.encode()+bytes.fromhex(run['ready']['sha256']))
    assert token==offer['attempt']==req['attempt']==x['proof']['attempt']
    cert=ready['catalogues'][role]
    data=json.loads(decode(cert))
    assert data==dict(role=role,ordinary=True,formal_dispatch_allowed=False,rows=catalogue['local'][role])
    assert read(offer['offer'])==compact(dict(schema='r56-shared-runtime-images/1',role=role,attempt=token,
        holder=owner_intent['holder'],recipient=who,certificate=cert,files=initial))
    assert x['role']==x['case']==role and x['state']=='OBSERVED_TERMINAL_BACKING' and x['second_refused']
    assert x['terminal_state']=='ROLE_SUCCESS_CUSTODY_CHECKED' and x['identity_observations']==5
    assert x['handles']==x['views']==x['role_main_invocations']==x['formal_R56_starts']==x['automatic_retries']==0
    assert x['initial']['opened']==x['initial']['closed']==x['initial']['final_ack']==17
    service=x['group_receipt'];used=service['measure']
    pairs=service['pairs']
    assert len(pairs)==used['clock_attempts_reserved']==2+len(previous_assembly['members'][role])
    assert all(p['process']==dict(holder=owner_intent['holder'],recipient=who)for p in pairs)
    assert pairs[-2]['at']<before['at'] and pairs[-1]['at']>after['at']
    assert service['identity_order']==ready['ordered'][role]==previous_assembly['ordered_identity_sha256'][role]
    assert service['state']=='DATA_VERIFIED_ONLY' and service['extra_checks_only']==4
    assert service['proof']==digest(compact(dict(role=role,control=ready['group_control']['decoded_sha256'],
                     process=pairs[0]['process'],parts=service['part'])))
    totals=Counter()
    for label,t in service['part'].items():
        piece=groups[label];meta=group['archives'][label]
        count=len(piece)+1
        assert t['ids_sha256']==digest(compact([r['identity']for r in piece]))
        assert t['max']==2 and t['stats']==check87['evidence'][label]['current']
        assert t['counts']==dict(body_calls=1,body_requests=meta['bytes']+1,body_returns=meta['bytes'],closed=count,opened=count,
            identity_calls=count*4,metadata=96*count,source_items=count-1,logical_hashed=codec.PROFILES[label][1],
            lstat=sum(len(Path(i['path']).parts)for i in [*piece,meta]))
        totals.update(t['counts'])
    assert set(service['part'])==set(previous_assembly['members'][role])
    archive_requests+=totals['body_requests']
    assert used['read_bytes']==totals['body_requests']+totals['metadata']+72*len(pairs)+ready['group_checker']['bytes']+ready['group_control']['bytes']+2
    allocation=frozen['ordinary_intersections'][role]
    assert service['unpacked_rows']==allocation['grouped_count'] and service['other_count']==allocation['ungrouped_count']
    assert service['other_bytes']==allocation['ungrouped_bytes']==x['initial']['nonshared_requests']
    assert used['read_bytes']+service['other_bytes']+43548+5*72==x['charged_initial']['requests']
    proof=x['proof']
    bindings=initial+([pin[Path(row['path'])]for row in inside['W']['T01']['extension_images']['rows']]if role=='W'else [])
    n=len(bindings)
    assert n==len(x['terminal_names'])==proof['release_returns']==proof['matched']
    assert {Path(y) for y in x['terminal_names']}=={Path(z['path'])for z in bindings}
    ordered=''.join(t['identity']for t in sorted(bindings,key=lambda t:os.path.normcase(os.path.normpath(t['path']))))
    assert digest(ordered.encode('ascii'))==proof['ordered_identity_sha256']
    assert proof['holder']==owner_intent['holder'] and proof['recipient']==who and proof['source_epoch_rechecked']
    assert proof['calls_reserved']==proof['calls_observed']+1==3+13*n
    assert proof['read_reserved']==proof['read_observed']+2048==6148+2200*n
    assert x['counter_after']['read_bytes']==x['counter_before']['read_bytes']+proof['read_reserved']
    assert x['counter_after']['calls']==x['counter_before']['calls']+proof['calls_reserved']
    assert x['used']['win32']+x['cleanup_reserve']<=ready['limits']['win32'] and x['used']['io']<=10000
    assert len(x['origins'])=={'ROOT':0,'H':3,'L':2,'W':22}[role]
    assert all(row['calls']==row['calls_after']-row['calls_before']for row in x['origins'])
    assert x['cache_count']==sum(row['calls']for row in x['origins'])
    for f in x['helper_reads_before_report']:
        read(f);assert f['request']==f['bytes']+1
    prior_exit=int(term['original']['exited']);parent=who;terminals[role]=term
    summary[role]=dict(original=term['original'],exit=term['exit'],initial=17,terminal=n,reads=x['counter_after'],
        used=x['used'],origin_checks=len(x['origins']),cache=x['cache_count'],proof=proof,terminal_ref=q,
        stdout=term['stdout'],stderr=term['stderr'],streams=term['streams'],working_set=common['window'][role],group=used,
        elapsed_ns=x['end']-req['begin'])
job(before,members);job(after,members)
assert run['last_identity_ns']<=run['closed_ns']<owner_intent['deadline'] and run['query_and_job_close_returned']
assert archive_requests==check87['projection']['current_requests']==2227303
assert summary['L']['used']['win32']+summary['W']['used']['win32']<=4096
print('verified',archive_requests,[q['original']['pid']for q in summary.values()],streams)

def setting(src,key):
    node,=[v for v in ast.parse(src).body if isinstance(v,ast.Assign)and getattr(v.targets[0],'id',None)==key]
    return ast.literal_eval(node.value)
historical=doc(pr['independent'])
where=doc(pr['actual'])
old_w=doc(where['reports']['W.actual.json'])
old_target=doc(where['ready'])['files']['targeted_validator.py']
new_target=files['targeted_validator.py']
old_body=read(old_target).decode()
assert old_target['sha256']==new_target['parent_sha256']
variants=setting(W,'CASE_VARIANTS')
assert variants==setting(old_body,'CASE_VARIANTS') and len(variants)==14
expected=[name+'/'+part for name,parts in variants for part in parts]
child=inside['W']
assert len(expected)==len(set(expected))==20 and child['driver_window']==old_w['driver_window']
assert child['driver_window']['uses']==20 and child['driver_window']['original_closed'] and child['driver_window']['body_released']
raw_id=bytes.fromhex(child['driver_window']['original'])
assert len(raw_id)==24
original=f"{int.from_bytes(raw_id[:8],'little'):016x}"+raw_id[8:].hex()
assert original==pin[Path(ready['public']['Driver']['path'])]['identity']
assert child['T01']==old_w['T01'] and len(child['T01']['consumed'])==4
t01=setting(W,'T01_FIXED_SOURCES')
assert len(t01)==len(child['T01']['loaded'])==6
for name,item in t01.items():
    assert raw_reference(pin[Path(item['path'])])==item
    assert child['T01']['loaded'][name]==item['path']
    if name in ('_lzma','_bz2'):
        entry,=[z for z in child['T01']['extension_images']['rows'] if z['path']==item['path']]
        assert entry['identity']==item['identity'] and entry['same_ntstatus']==0 and entry['unmap_returned'] and entry['source_closed']
    else:
        entry=child['T01']['consumed'][name]
        assert raw_reference(entry)==item and entry['source_closed'] and entry['source_read_request']==item['bytes']+1
assert child['T01']['extension_images']['enumerated_modules']==19
real=child['observed_code']
assert real['dll']==p81['dll'] and real['observed_dll']==real['dll']['path'] and real['dll']in initial
assert set(real['modules'])=={'struct','base64','importlib.machinery'}
for name,z in real['modules'].items():
    observed=p81['metadata'][name]
    assert z['same_prior_marshal'] and z['sha256']==observed['code_digest']
    assert z['origin']==observed['provider'] and z['program_reads']==observed['opens']
    assert z['source']==observed['record']==raw_reference(pin[Path(z['source']['path'])])
assert child['origins'][2]['phase']=='R52-MF-T01/BASE' and child['origins'][2]['calls']==53
for x in [*t01.values(),*p79['identity_rows']]:
    assert x['path'] in child['origins'][2]['entered_paths']
assert [x['phase']for x in child['origins'][2:]]==expected
assert all(x['calls']==53 for x in child['origins'][2:]) and child['cache_count']==1153
prior_journal=read(pr['raw_witness']).splitlines(keepends=True)
current_lines=read(child['witness']).splitlines(keepends=True)
prior_dir=Path(pr['raw_witness']['path']).parent
current_dir=Path(child['witness']['path']).parent
prior_data={Path(t['path']).relative_to(prior_dir):t for t in historical['inventory']if Path(t['path']).parent.parent==prior_dir}
assert len(prior_data)==76
assert len(prior_journal)==len(current_lines)==len(child['rows'])==20
changed=Counter()
def rebase(text):
    def change(found):
        n=int(found.group(1))
        assert old_body.splitlines()[n-1]==W.splitlines()[n-1]
        return 'File "'+new_target['path']+'", line '+str(n)
    return re.sub(r'File "'+re.escape(old_target['path'])+r'", line (\d+)',change,text)
def moved(x,y,filename):
    if filename=='SOURCE_LOCK.json':
        assert x['input_pins'].pop(old_target['path'])==old_target['sha256']
        assert y['input_pins'].pop(new_target['path'])==new_target['sha256']
    elif filename=='EARLY_FAILURE.json':x['full_traceback']=rebase(x['full_traceback'])
    elif filename=='RESULTS.json':
        before=x['cases'][1]['failure']
        before['full_traceback']=rebase(before['full_traceback'])
    else:raise AssertionError(filename)
    assert x==y,filename
case_rows=[]
shorts={}
events=Counter();telemetry=Counter()
charged=retained=0
for seq,(case,rec,oldrow,newrow) in enumerate(zip(expected,child['rows'],prior_journal,current_lines,strict=True),1):
    assert rec['variant']==case and rec['sha256']==digest(newrow) and rec['journal_bytes']==len(newrow)
    assert rec['imports']==1 and rec['driver_main_code']==ready['public']['Driver']['path']
    assert rec['restored'] and rec['subject_released'] and rec['source_uses']==seq
    oldj,newj=map(json.loads,(oldrow,newrow))
    assert oldj['variant_id']==newj['variant_id']==case
    assert oldj['result']==newj['result'] and newj['result']['status']=='PASS'
    assert newj['result']['original28_and54']=='NOT_RUN'
    subject_new=newj['witness']
    assert subject_new['observation_complete'] and oldj['witness']['events']==subject_new['events']
    for desc in oldj['witness']['descriptors']:
        if 'full_traceback'in desc:desc['full_traceback']=rebase(desc['full_traceback'])
    assert oldj==newj,case
    assert [t['seq'] for t in subject_new['events']]==list(range(1,len(subject_new['events'])+1))
    counts=Counter(t['event']for t in subject_new['events'])
    events.update(counts)
    assert sum(rec['events'].values())==rec['trace']
    telemetry.update(rec['events'])
    assert sum(telemetry.values())==rec['trace_cumulative']
    fees=subject_new['output_charges']
    local=Path(case.replace('/','__'))
    assert {p.name for p in (current_dir/local).iterdir()}==set(fees)
    for filename,amount in fees.items():
        charged+=amount
        rel=local/filename
        before,after_raw=read(prior_data.pop(rel)),(current_dir/rel).read_bytes()
        retained+=len(after_raw)
        if amount!=len(after_raw):shorts[case+'/'+filename]=dict(requested=amount,retained=len(after_raw))
        if after_raw!=before:
            moved(json.loads(before),json.loads(after_raw),filename)
            changed[filename]+=1
    case_rows.append(dict(case=case,events=len(subject_new['events']),faults=counts['INJECTED_FAILURE'],
        callbacks=counts['SYNTHETIC_CALLBACK'],trace=rec['trace'],driver_uses=rec['source_uses'],
        lines_equal=oldrow==newrow,prior=digest(oldrow),current=digest(newrow),logical_events_equal=True,verdict='PASS'))
assert not prior_data
assert shorts==historical['output']['short_files']
assert events['INJECTED_FAILURE']==child['used']['faults']==37 and events['SYNTHETIC_CALLBACK']==child['used']['callbacks']==66
assert sum(events.values())==child['used']['milestones']==1121 and sum(telemetry.values())==child['used']['trace']
assert charged+child['witness']['bytes']==child['used']['payload'] and retained==57243
print('verified',len(case_rows),events['INJECTED_FAILURE'],events['SYNTHETIC_CALLBACK'],sum(events.values()),telemetry,shorts,changed)

inventory=[make(q)for q in sorted(live.rglob('*')) if q.is_file()]
assert len(inventory)==131 and len({r['path'] for r in inventory})==131
job_peaks=run['job_finished']
for x in run['helper_reads_before_report']:
    read(x);assert x['requested']==x['bytes']+1
assert sum(v['terminal']for v in summary.values())==70
proof=dict(schema='g2-v1390-current-originals-and-W/1',anchor=ledger,source=rec89,scope=frozen['scope'],builder=frozen['builder'],
    program=make(Path(__file__)),state='ORDINARY_INTEGRATED_SAME_W_20_AND_TERMINAL_CUSTODY_VERIFIED',
    intake=owner_intent['inputs'],prepared=report87,checker=frozen['checker'],codec=lib88,
    historical_witness=pr['raw_witness'],historical_receipt=pr['independent'],past_unknown=tree['actual'],
    sources=run['held_records'],inventory=inventory,held=run['held'],released=run['released'],
    activation=run['ready'],streams=streams,owner_processes=summary,
    common=run['common'],complete_window_ns=common['after']['at']-common['before']['at'],total_ns=run['closed_ns']-owner_intent['begin'],
    final_job=job_peaks,release_checks=run['query_and_job_close_returned'],
    terminal_matches=70,initial_matches=68,provider=real,T01=child['T01'],driver=child['driver_window'],
    witness=child['witness'],oracle_rows=case_rows,matched_logical_events=sum(events.values()),
    counts=dict(templates=len(variants),variants=len(expected),faults=events['INJECTED_FAILURE'],callbacks=events['SYNTHETIC_CALLBACK'],
        trace=sum(telemetry.values()),prior_trace=old_w['used']['trace'],cases_with_byte_equal_witness=sum(z['lines_equal']for z in case_rows)),
    files=dict(count=76,source_or_stack_differences=changed,retained=retained,charged=charged,deliberate_short_returns=shorts),
    original_channel_requests=archive_requests,approved=False,formal_approved_resources=a['formal_approved_resources'],
    ordinary_remaining=0,automatic_retries=0,formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,formal_R47_starts=0,
    formal_dispatch_allowed=False,protected_writes=0,actual_formal_overrun='UNKNOWN',
    limits=['Ordinary local process tree. No role main, real grant, formal startup, external issuer qualification or permission inferred.',
        'The ROOT diagnostic is created before assignment to its controlled Job. The Job and working set guard are checked before releasing the input, not before Python initialization.',
        'Application work was confined to the original synthetic Driver calls. Formal post-consumption verification, receipt costs and whole resource bounds remain open.',
        'Program inputs and the two immutable verification-only streams were held through all original terminals. The prior V1376 refusal is preserved.'])
dest=HERE/'independent.json'
create(dest,encode(proof))
print(make(dest),proof['counts'],proof['final_job'])
