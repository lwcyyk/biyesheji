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
ledger=checked(ROOT/"G2_V1415_PARTIAL_LEDGER_V1.json","3afd4d8b72ee18bc9c27963caacd6dc9244ba13853ae8b2abb961b19b6c5614c")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1415'
assert prior['acceptance']['sha256']=='15cde9b3132ecb251e9471e28b39918598b8c8028075a93aa22af288e33faa09'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
def make(p):return ref(p,p.read_bytes())
def d(n):
    p,=[p for p in ROOT.glob(f'G2_V{n}_*')if p.is_dir()];return p
def at(n,name):return (d(n)/name).read_text('utf8')
def pick(t,k):return next(n for n in t.body if getattr(n,'name',None)==k)
def show(s,i,j):print('\n'.join(f'{n} {t[:180]}' for n,t in enumerate(s.splitlines(),1)if i<=n<=j))
def match(s,*terms):return [(n,t[:160]) for n,t in enumerate(s.splitlines(),1)if any(k in t for k in terms)]
idx=doc(a['thesis_V1414_R47_wait_and_headroom']['index'])
assert idx['links']==13
v=idx['refs']
r7=doc(v['V1407'])
r10=doc(v['V1410'])
r13=doc(v['V1413'])
assert r7['candidate']==idx['checkers']['source']
u=read(r7['candidate']).decode()
tree=ast.parse(u)
drv=read(r7['driver']).decode()
trial=r10['limits_by_call_cap']['8704']

m16=checked(d(1416)/'outside.actual.json','2602da4cb12743de01084185391bde1167443bba94a2a7eadcca087fb764b114')
o=doc(m16)
out=doc(o['receipt'])
cases=[doc(r)for r in out['cases']]

m17=checked(d(1417)/'reconstruction.json','175468a77ad83970428aed4bd7dda9bbcb4462594bb1e1cb3bbbc910c680ba57')
r17=doc(m17)
assert r17['actual']==m16 and r17['source']==r7['candidate']

study=doc(v['V1358'])
policy=doc(study['control'][2])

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

front=admit_for(155,12288)
assert front['admitted_record_upper_bytes']==90927
assert newfinal==r10['final']
assert ns['samples'].sample_caps(u,tree,589824,128)==(1862,8265)
def wire(data):return json.dumps(data,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()
def raw_frame_width(lane,size):
    return len(wire(dict(schema='r45-supervisor-witness/1',seq=2097153,previous_sha256='0'*64,stage=lane,
        value=dict(raw_bytes=size,base64=''),sha256='0'*64)))+1
shell=max(raw_frame_width(lane,16384) for lane in ('CHILD_STDOUT','CHILD_STDERR'))
widths={**study['fixed_widths'],'ADMITTED':front['admitted_record_upper_bytes']}
def cost_at(loops,t20,tail):
    frames=loops*4+tail
    extra=frames*shell+4*((24576+2*frames)//3)
    cost=5212+65+40+11+32+55*loops+275*t20+12*tail
    total=sum(x for k,x in widths.items() if t20 or k!='T20_PHASE_READBACK')+1862*(loops+1)+8265+extra
    return dict(loops=loops,terminal_positive_slots=tail,frames=frames,raw_archive=extra,calls=cost,call_slack=12288-cost,
                nonfinal=total,nonfinal_slack=589824-98304-total)

assert shell==276 and all(r['live_calls']==0 for r in [r17['rows'][0],r17['rows'][2]])
assert r17['rows'][1]['live_calls']==36*115==4140
assert r17['rows'][1]['witness_bytes']<=cost_at(115,False,2)['raw_archive']
assert sum(r10['fixed_calls']['start'].values())==65 and sum(r10['fixed_calls']['end'].values())==40
assert sum(r10['fixed_calls']['first_failure_extras'].values())==11
assert r10['source_scenario']['preflight_clocks']==5212
assert r10['source_scenario']['preflight_minimum']==4530
assert r10['selected_only']['tail_flag_budget']==32
assert ns['samples'].sample_caps(u,tree,655360,128)==(1862,8265)
assert ast.unparse(pick(pick(tree,'OutputController'),'drain').body[0].iter)=="range(self.policy['observer']['max_drain_chunks'])"
assert '2 * observer["pipe_buffer_bytes"] <=' in u and 'observer["pipe_chunk_bytes"] <= 65536' in u
# Reuse V1410 conditional lower bound on disjoint operations for an already-paid prefix.
# Only the cap and raw frame request and encoding width change, along with the 5th API digit.
body=read(r10['program']).decode()
slice10=body[body.index('def witness(cap)'):body.index('def price_for(cap)')]
assert slice10.count('4096*frames')==slice10.count('274*frames')==1
fixed=widths
floor=r10['source_scenario']['preflight_minimum']
exec(compile(slice10.replace('4096*frames','16384*frames').replace('274*frames','shell*frames'),'<bound/adjusted-width>','exec'))
priced=witness(12288)
peak=max(x['upper'] for x in priced.values())
assert peak==541359 and 589824-98304<peak<=655360-98304
assert max(newfinal.values())==91867 and max(newfinal.values())<=98304
assert shell+4*((16384+2)//3)<=98304
first=checked(HERE/'reconcile.py','5ba91fa6bad0ed266942987e278b716d40ec017eadc6c24a40e3ef73f187e8c0')
boundary=(12288-cost_at(90,True,0)['calls'])//12
pricing={str(n):dict(T20=cost_at(90,True,n),cut=cost_at(115,False,n))for n in [2,8,50,51,139,140,boundary,boundary+1]}
for p in pricing.values():
    for row in p.values():
        row['nonfinal_slack_against_589824']=row.pop('nonfinal_slack')
        row['nonfinal_slack_against_655360']=655360-98304-row['nonfinal']
assert pricing['50']['cut']['call_slack']==3 and pricing['51']['cut']['call_slack']==-9
assert pricing[str(boundary)]['T20']['call_slack']>=0>pricing[str(boundary+1)]['T20']['call_slack']
assert pricing['140']['T20']['call_slack']==23
# Charge only the compressed measured prefix, the minimal preflight and the independently required samples.
conditional_lower=floor+4140+115*14
assert conditional_lower==10280 and conditional_lower>8704
review=doc(study['review'])
prior_values=review['based_on_old_draft_except_these_two_fields']
selected=json.loads(json.dumps(prior_values))
selected['R2'].update(supervisor_api_calls=12288,pre_qpc_runtime_files=155,pre_qpc_runtime_source_bytes=47840240)
selected['R3']['pipe_buffer_bytes']=32768
selected['R7']['supervisor_witness_bytes']=655360
selected['R6']['joint_payload_bytes']=933888+655360+1024
changes={k+'.'+n:dict(before=v,scenario=selected[k][n])for k,x in prior_values.items() for n,v in x.items() if selected[k][n]!=v}
assert len(changes)==6
old_slots=doc(study['original'])['selected_slot_reservations']['historical_outer_13_slots']
result=dict(schema='r47-r1407-r2-and-storage/1',anchor=ledger,program=make(Path(__file__)),source=r7['candidate'],
   calculation_correction=dict(original=first,issue='Offline check assumed boundary 139. 140 still leaves 23 calls. Compute the quotient and verify both adjacent points. No experiment or re-execution.',T20_boundary=boundary),
   previous=v['V1410'],subject=m17,previous_values=study['review'],sensitivity_only=changes,
   observer=dict(max_drain_chunks=2,pipe_buffer_bytes_per_lane=16384,pipe_chunk_bytes=16384,poll_ms=1000,max_samples=128),
   selected=dict(api=12288,witness_bytes=655360,nonfinal=557056,terminal_reserved=98304),
   conditional_lower_on_paced_115=conditional_lower,gap_against_8704=conditional_lower-8704,
   active_cycle_upper=dict(two_rounds=36,sample=14,period=5,total=55),
   scenarios=pricing,cap_limited_witness=priced,max_nonfinal=peak,max_final=max(newfinal.values()),header_upper=shell,
   admitted=front,comparison_589824=589824-98304-peak,nonfinal_room=655360-98304-peak,final_room=98304-max(newfinal.values()),
   inner_slots=selected['R6']['joint_payload_bytes'],old_slots=old_slots,remaining_if_old_outer_only=2097152-selected['R6']['joint_payload_bytes']-old_slots,
   formal_approved_resources=a['formal_approved_resources'],approved=False,execution_authorized=False,
   formal_native_starts=0,formal_native_remaining=1,formal_R47_starts=0,formal_dispatch_allowed=False,actual_formal_overrun='UNKNOWN',
   scope=['Existing numerical controls only. Keep both work clocks and both streams. Windows measurement in V1416 applies to the stream component alone.',
     'Conditional rolling demand with 5212 preflight clocks. Each normal positive attempt per pair can consume one additional admit, ReadFile and four append clocks. Extra pair charged at six calls. Two rounds and two lanes cost up to 36 per active drain. Terminal slots cost at most 12 each under V1410.',
     'Explicit I/O and WindowsApi count different units. Deadline check counts include clock reads around explicit IO. Producer activity is measured separately, not free in a joint ledger.',
     'Even if the payment cap prevents completion, size the paid prefix separately. V1410 lower count, width assumptions and full first-error suffix retained. Raising evidence slot in the sensitivity does not alter an installed policy.',
     '50 terminal slots suffice on either branch under model upper debits. 51 has a proof gap in that comparison only. The normal post-exit loop may continue taking short reads. Emergency drain is one pass of two rounds. No universal terminal completeness or output amount proved.',
     'R5 enforcement, deployed custody, R8 timing, fallback stderr, archive owners and unobserved costs remain open. No formal approval requested on these incomplete values.'])
create(HERE/'joint.review-only.json',encode(result))
print(make(HERE/'joint.review-only.json'),changes,result['remaining_if_old_outer_only'])
