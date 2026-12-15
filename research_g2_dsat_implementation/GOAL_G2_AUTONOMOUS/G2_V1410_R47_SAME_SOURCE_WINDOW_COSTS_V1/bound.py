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

m7=checked(d(1407)/'boundary.json','7e53989fa760d22af452ef2ef7923049c38f7c2730d7f7da28085fbcccd71d30')
r7=doc(m7)
assert r7['prior']==m6 and r7['original']==sref and len(r7['cases'])==21
updated=r7['candidate']
u=read(updated).decode()

m9=checked(d(1409)/'verified.json','84b572ca03fe5a30737fc6e5ea9cdd819875d99105b9a288ab216c9472a9c19f')
r9=doc(m9)
for item in r9['inventory']:read(item)
assert r9['candidate']==m7 and r9['after_boundary_ticks']==109681

# Reuse pinned sizing functions with their old source invariants checked first.
work=read(study['program']).decode()
snippet=work[work.index('from collections import Counter'):work.index('# Isolate the wait')]
ns=globals().copy()
exec(compile(snippet,'<V1358 width definitions>','exec'),ns)
admit=ns['admit'];final=ns['final']
opening=ns['opening'];closing=ns['closing']
assert ns['maxima']==study['fixed_widths'] and ns['branches']==study['final']
c,names,columns,sysrows=admit.path_and_read_shape(u.encode())
assert c==20 and sysrows==22
caps=ns['caps']
def admit_for(n,api):
    return admit.byte_envelope(opening,{**caps,'supervisor_api_calls':api},c,n,sysrows,names,columns)
assert admit_for(154,8192)==study['admitted']
facts=final.audited_source(u.encode(),closing['value'])
old_apis=facts[0].copy()
assert 'NtWaitForSingleObject' not in old_apis and u.count('self.functions["NtWaitForSingleObject"] = wait')==1
facts[0].add('NtWaitForSingleObject')
newfinal={k:final.final_bound(closing,policy,*facts,t20_possible=k.startswith('T20')) for k in study['final']}

# Add rather than displace the deployed supervisor. The separate control read changes size.
from math import ceil
target=Path(r7['target'])
assert not target.exists() and len(target.parts)==len(Path(sref['path']).parts)==5
q=doc(study['raw'])
srcrows=[r for r in q['sources'] if r.get('sha256')==sref['sha256']]
assert {r['kind'] for r in srcrows}=={'runtime','control'} and len(srcrows)==2
assert all(r['read_calls']==3 and r['read_requested']==sref['bytes']+2 for r in srcrows)
assert ceil(updated['bytes']/65536)==2 and updated['bytes']%65536 and not target.name.startswith('.')
prior_cost=study['conditional_preflight']
extra_attempts=3*5+6+3
increase=updated['bytes']+2+(updated['bytes']-sref['bytes'])
pre_reads=prior_cost['request_upper_before_extra_data_reads']+increase
extra_reads=(caps['read_requested']-pre_reads)//65536
pre_files=prior_cost['fixed_rows']['files_opened']+1
pre_attempts=prior_cost['attempt_upper_before_extra_data_reads']+extra_attempts+extra_reads
floor=prior_cost['preflight_clock_floor_from_fixed_items']+extra_attempts-1
pre=2+pre_attempts-pre_files-7
add=dict(current_manifest=study['verified_runtime'],if_additive_runtime_rows=155,
    if_additive_runtime_bytes=study['verified_runtime']['bytes']+updated['bytes'],
    new_runtime_read_requested=updated['bytes']+2,changed_separate_read=updated['bytes']-sref['bytes'],
    added_preflight_attempts=extra_attempts,extra_reads_covered=extra_reads,preflight_io_attempts=pre_attempts,
    requested_if_extra_consumed=pre_reads+extra_reads*65536,preflight_minimum=floor,preflight_clocks=pre)
assert pre_attempts<=8192 and add['requested_if_extra_consumed']<=67108864
fixed={**study['fixed_widths'],'ADMITTED':admit_for(155,8192)['admitted_record_upper_bytes']}
assert fixed['ADMITTED']==90925 and max(newfinal.values())==91867
widths=doc(study['original'])['selected_sizing']
def witness(cap):
    assert admit_for(155,cap)['admitted_record_upper_bytes']==fixed['ADMITTED']
    available=cap-32-floor
    result={}
    for group,after_charge,after_bytes,cycles,t20 in [
       ('no_after',0,0,115,False),('memory_known',14,1865,115,False),
       ('memory_failed',12,8265,115,False),('readback',14,1865,90,True)]:
        rows=[]
        for before in ([1]if after_charge else [0,1]):
            for m in range((cycles if before else 0)+1):
                # Per live cycle count both work clocks. Read clocks belong to frame charges.
                # All but the last live sample had to cross an interval to start the next.
                # One work-to-read crossing can take only its entry clock. All other
                # transitions require that clock, one wait, and one observation clock.
                previous=max(0,m-1)
                units=14*before+16*m+max(0,3*previous-2)+after_charge
                # Allow all four missing append clocks on one incomplete record.
                frames=max(0,(available+4-units)//8)
                raw=min(24576,4096*frames)
                encoded=4*((raw+2*frames)//3)
                other=sum(v for k,v in fixed.items()if k!='T20_PHASE_READBACK' or t20)
                upper=other+1862*(before+m)+after_bytes+274*frames+encoded
                rows.append(dict(upper=upper,loops=m,frames=frames,sample_calls_floor=units,encoded_upper=encoded))
        result[group]=max(rows,key=lambda r:r['upper'])
    return result
def price_for(cap):
    frame=witness(cap)
    width=max(r['upper']for r in frame.values())
    return dict(paths=frame,max_nonterminal=width,room=425984-width,max_terminal=max(newfinal.values()),
           terminal_room=98304-max(newfinal.values()),inner=width+max(newfinal.values()))

# Keep cleanup and the ordinary guard additive, even in cases where one reaches less.
setup=dict(timer_anchor=2,observer_and_parent=4,witness_and_two_pipes=8,admitted=4,
           work_check_and_job=4,launch=4,suspended_child_and_three_closes=17,
           suspended_record=4,before_sample=14,resume_checks=3,initial_elapsed=1)
end=dict(original_code=1,read_admit=1,terminal_quiet_pair_and_admission=5,after_sample=14,
         read_handle_closes=4,final_job=3,process_thread_job_close=6,receipt_tick_and_append=5,file_close_clock=1)
excess=dict(termination_once=1,cleanup_clock_and_wait=4,emergency_terminal_drain_baseline=5,failure_output_clock=1)
cleanup_marked=dict(attributes=1,handles=16,terminate=1,wait=4,emergency_drain_clock=1,receipt_clock_and_commit=5,file_close=1,failure_clock=1)
assert sum(setup.values())==65 and sum(end.values())==40 and sum(excess.values())==11 and sum(cleanup_marked.values())==30
assert all(r['cleanup_flags']<=30 for r in oldrows.values())
# Number of intervals includes a possible short final live cycle in each segment.
# 6 per empty live pair, 14 per committed sample, max 5 for two waits and three clocks.
# One additional positive-read slot pays 6 for the read/commit and at most 6 for an extra pair.
# For terminal drains a two-stream inspection is at most 4 plus the next outer admission.
def limits(cap):
    result={}
    for name,intervals,read_cost in [('T20',90,275),('failure_or_cutoff_no_T20',115,0)]:
        n=pre+65+40+11+25*intervals+read_cost+32
        result[name]=dict(loops=intervals,required_including_guard_without_raw=n,
            remaining_before_raw=cap-n,selected_six_full_slot_cost=n+6*12,
            six_slot_margin=cap-n-6*12,raw_slot_capacity_if_nonnegative=(cap-n)//12 if n<=cap else None)
    return result
assert oldrows['normal']['post_preflight']==65+23+40+275
assert oldrows['delayed_exit']['post_preflight']==65+115*23+40+2
assert oldrows['mixed_8246']['post_preflight']==65+115*25+40+2+54
assert ns['v915']['work_call_bounds']==dict(completed_raw_frame=8,completed_normal_sample=14,completed_after_exit_sample=12,first_unconfirmed_write_allowance=2)
assert 'poll_ms' in u and u.count('for _ in range(2):')>=1 and u.count('self.functions["NtWaitForSingleObject"]')==1
assert r7['headroom']['total']==282 and 'reader_closes = 2 * (1 + 1)' in u
t7=ast.parse(u)
def part(tree,cls,func):return ast.dump(pick(pick(tree,cls),func))
for cname,fn in [('ResourceObserver','sample'),('ResourceObserver','process_snapshot'),('JobController','accounting'),
    ('OutputController','append'),('OutputController','open'),('ChildProcessController','create'),('ChildProcessController','resume')]:
    assert part(t7,cname,fn)==part(source_tree,cname,fn)
assert price_for(8987)['room']>=0>price_for(8988)['room']
analysis={str(k):dict(calls=limits(k),witness=price_for(k)) for k in (8192,8246,8448,8704,8987,8988)}
sizing=analysis['8704']
assert sizing['calls']['failure_or_cutoff_no_T20']['raw_slot_capacity_if_nonnegative']==39
assert sizing['calls']['T20']['raw_slot_capacity_if_nonnegative']==68
assert sizing['witness']['max_nonterminal']==416029
trial=dict(schema='g2-r47-r1407-conditions/1',anchor=ledger,program=make(Path(__file__)),candidate=m7,fixture=m9,
    fixed_base=prior_loop['current'],prior_lower=prior_loop['independent'],current_published=sref,source_scenario=add,
    prior_width_checks=doc(study['original'])['basis'],drafts=study['control'],
    selected_only=dict(frequency=10_000_000,poll_ms=1000,work_seconds=90,read_seconds=115,hard_seconds=120,
       polls=115,samples=117,tail_flag_budget=32,t20_headroom=282,readback_only_and_summary=275),
    fixed_calls=dict(start=setup,end=end,first_failure_extras=excess,cleanup_flags=cleanup_marked),
    ordinary_interval=dict(silent_drain=6,sample_record=14,period_clock=1,at_most_two_waits_and_returns=4,upper=25),
    positive_slot_extra_upper=12,admitted=admit_for(155,8704),final=newfinal,limits_by_call_cap=analysis,
    inner_slot_sum=933888+524288+1024,inner_remaining_before_others=2097152-933888-524288-1024,
    limits=[
     'Conditional additive runtime successor only. Reuse all earlier checks, names and full fixed-source read assumptions. Extra 48 read attempts across preflight in this scenario. Neither control approval nor current protection granted.',
     'At 10 MHz and 1000 ms polling with monotone QPC, each completed nonsignaled interval advances at least one second or reaches its cutoff. The last period in each phase can be shorter. Entering a different phase during drain cannot increase the count. Failed time checks are terminal. Terminal drain outside the loop has its own progress check.',
     'The 32-call ceiling reduction is retained even while counting each cleanup debit once in total spent. Flagged count is a subset and is not added again. Rounding and controller terms are conservative.',
     'A slot is a positive-peek body attempt including an unsuccessful one. The next additional pair can be charged to an earlier positive body. Slots are not equal to raw byte ceilings divided by 4096. No unconditional slot guarantee. V1406 fragmented stress failed. The proposed new timing helper does not moderate stream producer behavior.',
     'The witness bound only prices reachable paid prefixes under the cap, with assumptions of V915-V919, including widths and the count of covered sites. It is not a completion guarantee. 8987 is the last fit in this conservative calculation. Other representations and tighter lower bounds may differ.',
     'Preflight multiplication, loader and external custody, R5, all Driver failure cases, standalone stderr, binding, policy signatures and R8 whole-process settlement still need confirmation. Historical UNKNOWN unchanged.'],
    actual_formal_overrun='UNKNOWN',formal_approved_resources=a['formal_approved_resources'],protected_writes=0,role_starts=0,
    formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,formal_R47_starts=0)
create(HERE/'envelope.json',encode(trial))
print(make(HERE/'envelope.json'),sizing['calls'],price_for(8987)['room'],price_for(8988)['room'])
