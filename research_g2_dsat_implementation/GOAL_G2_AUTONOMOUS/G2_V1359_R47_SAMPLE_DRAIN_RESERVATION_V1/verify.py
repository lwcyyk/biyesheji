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
source=checked(ROOT/'G2_V1358_R47_R1266_CURRENT_BOUND_RECONCILIATION_V1'/'reconciliation.json','425340b2d7a75af702b49e389dea13ed2b2b964076c82e6e8873ca96d284d29e')
q=doc(source)
s=read(q['supervisor']).decode()
tree=ast.parse(s)
def piece(parent,name):
    return next(n for n in parent.body if getattr(n,'name',None)==name)
def member(cls,method):
    return piece(piece(tree,cls),method)
def statement(node):return ast.unparse(node)

sup=piece(tree,'supervise')
live,=[n for n in ast.walk(sup) if isinstance(n,ast.While) and statement(n.test)=='not child.exited']
expected=['elapsed_ticks = deadline.elapsed_ticks()', 'if elapsed_ticks >= WORK_SECONDS', 'if elapsed_ticks >= READ_SECONDS',
    'output.drain(child)',"output.append('RESOURCE_SAMPLE', observer.sample(child, job))",'child.wait(']
assert len(live.body)==6 and all(statement(n).startswith(v) for n,v in zip(live.body,expected))
assert 'child.resume()\n        while not child.exited:' in statement(sup)
assert 'self.resumed = True'==statement(member('ChildProcessController','resume').body[-1])
assert s.count('self.exited = True')==1 and 'self.exited = True' in statement(member('ChildProcessController','wait'))
flow=member('OutputController','drain').body[0]
assert isinstance(flow,ast.For) and "range(self.policy['observer']['max_drain_chunks'])"==statement(flow.iter)
assert '"max_drain_chunks"' in s and 'positive_int(observer[key], "OBSERVER_LIMIT_NOT_APPROVED")' in s
channels=flow.body[1]
assert isinstance(channels,ast.For) and ast.literal_eval(channels.iter)==('stdout','stderr')
assert statement(channels.body[0].test)=='child.resumed and (not child.exited) and (self.deadline.remaining_ticks(WORK_SECONDS) <= 0)'
assert statement(channels.body[1])=='self.deadline.admit()'
assert statement(channels.body[2].test)=='self.eof[name]'
assert "self.api.check('QueryPerformanceCounter'" in statement(member('DeadlineController','now'))
assert 'self.elapsed_ticks(cleanup)' in statement(member('DeadlineController','remaining_ticks'))
assert 'self.now(cleanup)' in statement(member('DeadlineController','elapsed_ticks'))
assert 'output.drain(child)' in statement(live)
assert 'self.deadline.remaining_ticks' not in statement(member('OutputController','append'))
assert all(line not in statement(channels) for line in ('child.wait(', 'child.exited =','child.resumed ='))
assert s.count('self.resumed =')==2
assert statement(channels).count('self.deadline.admit()')==2
assert statement(channels).count('self.deadline.remaining_ticks(')==1
# The completed frame uses two admits, Peek, ReadFile and the four append checks. Both work cutoffs stay separate.
assert all(statement(channels).count("'"+n+"'")==1 for n in ('PeekNamedPipe','ReadFile'))
assert statement(member('OutputController','append')).count('self.deadline.admit(cleanup=final)')==4
c=q['conditional_preflight']
assert (c['preflight_clock_floor_from_fixed_items'],c['preflight_clock_upper_success_under_assumptions'])==(4507,5191)
assert q['nonfinal_room']==425984
caps=doc(q['original'])['selected_sizing']
def discrete(cap,extra):
    work=cap-32-4507
    result={}
    for name,after_work,after_size in [('NO_EXIT_SAMPLE',0,0),('MEMORY_CONFIRMED',14,1865),('MEMORY_UNKNOWN',12,8265)]:
        fixed=sum(n for key,n in q['fixed_widths'].items()if key!='T20_PHASE_READBACK' or name=='MEMORY_CONFIRMED')
        after=int(after_size>0)
        candidates=[]
        for before in ((1,)if after else (0,1)):
            for m in range(129-before-after) if before else (0,):
                waits=m if after else max(0,m-1)
                # One elapsed call, then a completed normal sample and two disjoint cutoff calls.
                units=14*before+(15+extra)*m+2*waits+after_work
                if work+2<units:continue
                n=(work+2-units)//8
                content=min(caps['raw_stdout']+caps['raw_stderr'],n*caps['pipe_chunk_bytes'])
                chars=4*((content+2*n)//3)
                samples=1862*(m+before)+after_size
                bound=fixed+samples+chars+caps['json_shell_upper_per_frame']*n
                candidates.append(dict(upper=bound,loops=m,frames=n,waits=waits,extra_clocks=extra*m,
                    first=before,disjoint_calls=units,encoded_raw_upper=chars))
        result[name]={**max(candidates,key=lambda z:z['upper']),'cases':len(candidates)}
    return result
def cost(cap,extra):return max(r['upper']for r in discrete(cap,extra).values())
for name,ex in discrete(8192,0).items():
    assert q['branches'][name]['conditional_nonfinal_upper_bytes']==ex['upper']
    assert q['branches'][name]['raw_records']==ex['frames']
def edge(extra):
    low=8192;high=9999
    assert cost(low,extra)<=425984<cost(high,extra)
    while high-low>1:
        mid=(high+low)//2
        if cost(mid,extra)>425984:high=mid
        else:low=mid
    return dict(last_fit=low,peak=cost(low,extra),one_above=cost(high,extra))
boundary=[edge(x) for x in [0,2]]
points=[8192,8428,boundary[0]['last_fit'],boundary[1]['last_fit']]
table={str(t):dict(previous=cost(t,0),refined=cost(t,2),remaining_nonfinal=425984-cost(t,2),
    selected_126_wait_headroom=t-8428) for t in sorted(set(points))}

assert boundary[0]['last_fit']==8352 and boundary[1]['last_fit']==8604
assert table['8428']['previous']>425984 and table['8428']['remaining_nonfinal']==6263
assert discrete(8192,2)['MEMORY_UNKNOWN']['frames']==154
assert all(q['timing']['selected_cases'][i]['selected_work']==29+23*q['timing']['selected_cases'][i]['waits'] for i in range(5))
def take(path):return ref(path,path.read_bytes())
result=dict(schema='g2-v1359-current-loop-overlap/1',state='NARROWER_WITNESS_ENVELOPE_ONLY_R2_AND_R8_NOT_CLOSED',
    anchor=ledger,source=source,scope=take(HERE/'SCOPE.md'),program=take(Path(__file__)),
    original_cap=8192,supervisor=q['supervisor'],old=discrete(8192,0),adjusted=discrete(8192,2),
    boundaries=boundary,table=table,model_effects={'clock_floor':4507,'preflight_upper':5191,'emergency':32,
       'work_cutoffs_per_sample':2,'sampled_executions':128,'peak_reduction':cost(8192,0)-cost(8192,2),
       'failure_reservation_unchanged':98304,'final_peak':q['final_peak'],'charged_nonfinal_ceiling':425984},
    evidence_class='Exact integer comparison of conditional envelopes. No change to the deployed source, deadlines, receipt contents or authorization.',
    caveats=['All earlier serializer, API floor, path length and stream assumptions remain; 4-digit sample of alternative API cap does not change QPC decimal width.',
       '8428 is selected arithmetic with zero space for the omitted steps at the displayed 126-wait upper scenario. 8604 is a witness sensitivity only, not an approved maximum.',
       'The zero-wait saturation example still applies. Actual time, startup, raw fragments, monitoring, first failures and all other resource groups need independent evidence.'],
    formal_native_starts=0,formal_native_remaining=1,formal_R47_starts=0,protected_writes=0,role_starts=0,
    formal_approved_resources=a['formal_approved_resources'],formal_dispatch_allowed=False,actual_formal_overrun='UNKNOWN')
target=HERE/'bounds.json'
create(target,encode(result))
print(take(target),result['model_effects'],table)
