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
ledger=checked(ROOT/"G2_V1361_PARTIAL_LEDGER_V1.json","7e307271f5a480f9d87e78d13a773e8a6bed699b2bac2f37950583d05d95679b")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1361'
assert prior['acceptance']['sha256']=='ffdb53bf8b4365c02fd73da677d0837ecbba26bf14bf5229bc71e684bcab43a1'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
import itertools
base=checked(ROOT/'G2_V1363_P14_ALL_FILES_AND_WIRE_ACCOUNT_V1'/'normal.json','8738add6bcc99c70f4883af26e5575ed297eb6f8fda2166b93725976ec12e49d')
prev=doc(base)
assert prev['anchor']==ledger and not prev['formal_dispatch_allowed']
prog=read(prev['verifier']).decode('utf8')
assert prog.count('frames,received,unpacked=encode_messages()')==1
setup=prog[:prog.index('frames,received,unpacked=encode_messages()')]
serialize=prog[prog.index('witness='):prog.index('artifacts,empty,sigs=archive(')]
env=dict(__name__='offline',__file__=__file__)
exec(compile(setup,'<frozen P14 data functions>','exec'),env)
assert env['native']==prev['P14']
exec(compile(serialize,'<frozen P14 archive>','exec'),env)
source=read(prev['P14']).decode('utf8')
tree=ast.parse(source)
def exact(name):
    owner=tree
    for part in name.split('.'):owner=env['pick'](owner,part)
    return ast.get_source_segment(source,owner)
def tags(name):
    obj=ast.parse(__import__('textwrap').dedent(exact(name)))
    return [x.args[0].value for x in sorted(ast.walk(obj),key=lambda n:getattr(n,'lineno',0))
        if isinstance(x,ast.Call) and isinstance(x.func,ast.Attribute)and x.func.attr in ('call','good')
        and x.args and isinstance(x.args[0],ast.Constant)]

def require_tokens(name,tokens):
    body=exact(name)
    for t in tokens:assert t in body,(name,t)
require_tokens('child_role',['_, packet, _ = bus.receive()','bus.send(handles[1], "HOST_BARRIER_LATCHED"',
    'bus.send(handles[1], "CHILD_SUSPENDED"','bus.send(handles[1], "WORKER_READY"','bus.send(handles[1], "RELAY"',
    'bus.send(descendant["input"], value["event"], value["body"])','"native_prefix": native.log[:]'])
require_tokens('controller',['channel, original, wire = bus.receive()', 'if event["event"] == "CHILD_SUSPENDED"',
    'bus.send(hs["input"], "RESUME", {"role": "L_s"', 'bus.send(hs["input"], "RESUME", {"role": "W_s"',
    'bus.send(hs["input"], "ARM_BARRIER"'])
require_tokens('Bus.reader',['prefix = exact(4)','raw = exact(size)','self.native.bytes_read(handle, n - total)'])
require_tokens('resume',['native.membership(', 'native.close(child["thread"])','bus.send(child["input"], "BOOTSTRAP"'])
require_tokens('Native.primary_token_metadata',['for name, kind in (("type", 8), ("elevation", 20)):','self.close(token.value)'])
assert tags('Native.primary_token_metadata')==['GetCurrentProcess','OpenProcessToken','GetTokenInformation','GetTokenInformation']
assert tags('Native.working_set_metadata')==['GetCurrentProcess','GetProcessWorkingSetSizeEx']
assert tags('Native.identity')==['GetProcessId','GetProcessTimes','QueryFullProcessImageNameW']
assert tags('Native.job')==['CreateJobObjectW','SetInformationJobObject']
assert tags('Native.pipe')==['CreatePipe','SetHandleInformation']
assert tags('Native.membership')==['IsProcessInJob'] and tags('Native.close')==['CloseHandle'] and tags('resume')==['ResumeThread']
assert tags('Native.bytes_read')==['ReadFile'] and tags('Native.bytes_write')==['WriteFile']
assert tags('spawn')==['InitializeProcThreadAttributeList']*2+['UpdateProcThreadAttribute']*2+['CreateProcessW','AssignProcessToJobObject','DeleteProcThreadAttributeList']
assert exact('spawn').count('native.pipe(')==3
require_tokens('spawn',['if birth_job:', 'if not birth_job:', 'for handle in (rin, wout, werr):','native.close(handle)'])
initial=env['floors']['initial_calls_per_role']
spawn=env['floors']['spawn_minima']
assert sum(initial.values())==12 and sum(spawn.values())==19
common=sum(initial.values())+2
branch=common+len(tags('Native.job'))+sum(spawn.values())
worker=common+2
assert branch==35 and worker==16
# Counts include CHILD_SUSPENDED but exclude the final write whose prefix is being bounded.
h_delta={'send_H_CHILD':1,'read_P_RESUME_L':2,'membership_resume_close_boot':4,
         'read_L_CHILD':2,'send_H_RELAY_L':1,'read_P_RESUME_W':2,'send_H_FORWARD_W':1,
         'read_L_RELAY_W':2,'send_H_RELAY_W':1,'read_P_ARM':2}
l_delta={'send_L_CHILD':1,'read_H_FORWARD_W':2,'membership_resume_close_boot':4,'read_W_READY':2}
dh=sum(h_delta.values());dl=sum(l_delta.values())
assert (dh,dl)==(18,9)
maxima=tuple(prev['head_counts'][n] for n in ('H_CHILD','L_CHILD','W_READY','H_BARRIER'))
outer=(maxima[0]-dh,maxima[1]-dl,maxima[2],maxima[3])
tight=(branch,branch,worker,branch+dh)
assert outer==(77,85,31,95) and tight==(35,35,16,53)
assert env['limits']['H_s']-96-1==outer[3] and env['limits']['L_s']-96-1==outer[1]+dl
size=prev['largest_header_record_with_lf']
assert size==271
def calc(vector,pair=128000):
    calls=[]
    def prefix(role):
        i=len(calls)
        assert role==('H_s','L_s','W_s','H_s')[i]
        calls.append(role)
        return [env['record'](role,999)for x in range(vector[i])]
    env['prefix']=prefix
    data,received,unpacked=env['encode_messages']()
    assert len(calls)==4
    env.update(received=received,unpacked=unpacked,sent=[chunk for act,chunk in data.values()if act=='P'])
    widths,context,sigs=env['archive'](pair)
    one={role:sum(len(msg) for act,msg in data.values()if act==role) for role in env['roles']}
    wire={name:len(chunk)for name,(role,chunk) in data.items()}
    p=prev['pipe_P_reservation']
    peer=sum(q for key,q in one.items()if key!='P')
    amount=sum(widths.values())+p+peer+1+prev['draft_S_in_P']
    marginal=sum(widths.values())+1-widths[env['lock']]
    return dict(prefix=list(vector),files=widths,pair=pair,writes=one,messages=wire,context=context,
        file_hashes=sigs,subtotal=amount,gap=amount-2097152,BH=marginal,free_BH=1441792-marginal)
reference=calc(maxima)
assert reference['file_hashes']==prev['shape_digests'] and reference['files']==prev['files'] and reference['messages']==prev['wire_sizes']
first=calc(tight)
refined=calc(outer)

# Extra successful reads on H before its first publication recur in the terminal prefix, too.
# At a fixed number of H extras all components are monotone in the early share.
def vec(h,l,w,late=0):
    assert 0<=late<=h<=42 and 0<=l<=50 and 0<=w<=15
    return (35+h-late,35+l,16+w,53+h)
def predict(h,l,w,late=0):
    v=vec(h,l,w,late)
    heads=2*h-late+l+w
    relayed=2*h-late+2*l+4*w
    raw=size*relayed
    f=first['files'].copy()
    f['stdout.raw']+=raw
    f['NATIVE_CALL_WITNESS.jsonl']+=2*raw+size*heads
    f['PROCESS_AND_JOB_IDENTITIES.json']+=size*heads
    f['OWNERSHIP_LEDGER.json']+=2*raw
    # requested and returned are the two changing decimal widths across all pre-receipt records.
    f['PROBE_RECEIPT.json']+=2*int(f['stdout.raw']>=100000)
    writes=first['writes'].copy()
    writes['H_s']+=raw
    writes['L_s']+=size*(l+2*w)
    writes['W_s']+=size*w
    return {**f,**writes}
def bill(col):
    return sum(col.values())-col['P']+prev['pipe_P_reservation']+1+prev['draft_S_in_P']
def available(col):
    return 1441792-(sum(col[k] for k in env['names']if k!=env['lock'])+1)
rows={}
maxima_by_count={}
tied={}
for h,l,w in itertools.product(range(43),range(51),range(16)):
    z=predict(h,l,w)
    n=h+l+w
    record=rows.setdefault(n,dict(per_slot={},schedule={},largest_total=-1))
    if bill(z)>record['largest_total']:
        record.update(largest_total=bill(z),argmax=(h,l,w))
    for key,value in z.items():
        if value>record['per_slot'].get(key,-1):
            record['per_slot'][key]=value
            record['schedule'][key]=(h,l,w)
    assert z['NATIVE_CALL_WITNESS.jsonl']<1000000 and 10000<=z['PROCESS_AND_JOB_IDENTITIES.json']<100000
    assert 100000<=z['OWNERSHIP_LEDGER.json']<1000000 and 10000<=z['stdout.raw']<1000000
assert sorted(rows)==list(range(108))
for n,row in rows.items():
    row.update(bound=bill(row['per_slot']),room=2097152-bill(row['per_slot']),remaining_BH=available(row['per_slot']))
    assert row['largest_total']<=row['bound']
assert all(rows[n]['bound']<rows[n+1]['bound']for n in range(107))
assert rows[0]['bound']==first['subtotal'] and rows[107]['bound']==refined['subtotal']
assert predict(42,50,15)=={**refined['files'],**refined['writes']}
manager_projection=doc(a['native_V1351_V1352_terminal_field_widths']['independent'])['local']+1
assert manager_projection==113287
def edge(deduction):
    allowed=max(n for n,x in rows.items()if x['room']>=deduction)
    naive=max(n for n,x in rows.items()if x['largest_total']+deduction<=env['total'])
    def line(n):
        obj=rows[n]
        return dict(extras=n,maximum_trace=obj['largest_total'],separately_required=obj['bound'],room_after_terms=obj['room']-deduction,
                   over_single_trace=obj['bound']-obj['largest_total'],remaining_B_H=obj['remaining_BH'])
    return dict(extra_reserved=deduction,last_fits=line(allowed),one_more=line(allowed+1),if_one_joint_account=naive)
cases={k:edge(fee)for k,fee in [('P_and_S',0),('full_domain_context',4096-first['context']),
   ('plus_typed_manager',manager_projection),('full_domain_plus_typed_manager',4096-first['context']+manager_projection)]}
# Reconstruct real serialized endpoint widths from the pinned formatters. Guard the 5-to-6-digit step on stdout.raw.
levels={0,1,15,16,25,26,27,42,43,50,51,57,58,92,93,107}
for case in cases.values():levels.update([case['last_fits']['extras'],case['one_more']['extras']])
schedules={(1,0,0,1),(0,1,0,0),(0,0,1,0),(1,0,0,0),(0,26,13,0),(0,25,13,0)}
for n in levels:
    schedules.update((*x,0) for x in rows[n]['schedule'].values())
    schedules.add((*rows[n]['argmax'],0))
verified=[]
for args in sorted(schedules):
    actual=calc(vec(*args))
    predicted=predict(*args)
    assert {**actual['files'],**actual['writes']}==predicted
    assert actual['subtotal']==bill(predicted)
    assert max(actual['messages'].values())<=65540
    verified.append(dict(extras=args,prefix=actual['prefix'],subtotal=actual['subtotal'],stdout=predicted['stdout.raw'],
             receipt=predicted['PROBE_RECEIPT.json'],shapes=actual['file_hashes']))

def make(path):return ref(path,path.read_bytes())
cells=HERE/'all_levels.json'
create(cells,encode(rows))
snaps=HERE/'formatter_checks.json'
create(snaps,encode(verified))
result=dict(schema='g2-v1364-p14-causal-prefix/1',anchor=ledger,source=base,prior=prev['verifier'],
    scope=make(HERE/'SCOPE.md'),program=make(Path(__file__)),P14=prev['P14'],earlier_manager=a['native_V1351_V1352_terminal_field_widths']['independent'],
    state='CONDITIONAL_PER_FILE_AND_PER_OWNER_BOUNDS_ONLY',initial=initial,spawn=spawn,between=dict(H=h_delta,L=l_delta),
    initial_minimum=tight,independent_prefix=maxima,causal=outer,held_before_final_write=dict(H=18,L=9),
    typed_delta_per_record=size,amplification=dict(H_before_first=16,L=15,W=29,H_after_first=8),
    original=reference,without_extra_positive_reads=first,causal_upper=refined,
    reduction=reference['subtotal']-refined['subtotal'],retained_reduction=reference['BH']-refined['BH'],
    triples=43*51*16,levels=make(cells),replayed=make(snaps),compared=len(verified),frontiers=cases,
    limits=['Successful fixed causal flow only. Initial counts assume each full frame is received by one successful header and one successful body read. Extra positive reads are input parameters, never a real fragmentation guarantee.',
        'At a fixed H split count, putting all extra reads before the first event dominates every position for width. Schedules are sensitivity hypotheses and may not be physically reachable.',
        'Upper fields can be mutually incompatible. The per-artifact caps account for all allowed traces separately. A model shortfall is not an observed overrun.',
        'Excludes P failure reserves and whole-run controls, additional observers, receipts and ordinary or protected costs. Manager option is conditional V1351 only and not deployed.'],
    formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,role_starts=0,protected_writes=0,
    formal_approved_resources=a['formal_approved_resources'],actual_formal_overrun='UNKNOWN')
out=HERE/'causal.json'
create(out,encode(result))
print(make(out),result['triples'],result['reduction'],result['retained_reduction'],len(verified))
