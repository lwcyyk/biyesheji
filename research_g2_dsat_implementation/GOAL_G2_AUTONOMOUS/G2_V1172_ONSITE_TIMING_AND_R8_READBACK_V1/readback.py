"""Offline readback of V1168. Run with Python -I -S -B. No approval or dispatch."""
import ast
from datetime import datetime
from types import SimpleNamespace
import subprocess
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
ledger=checked(ROOT/"G2_V1171_PARTIAL_LEDGER_V1.json","ba4df5a5f409d7c2cb5340411e5a5f2ee30a5288071d32ada197f9113c3949d0")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1171'
assert prior['acceptance']['sha256']=='f138639278b49b463eb219e4e83af94b50a91be51f3705724b61f551ec455593'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

assert __debug__
hist=a["native_V1168_timing_only_window"]
intent=checked(Path(hist["intent_path"]),"ff5e33f1743572ef05b2ca24e877b9925beeb7b2906116a60b065aafeb3cf086")
result=checked(Path(hist["result_path"]),"180d910f91d661b287f86f5790103fdc47cbc8d04195bcc2439e920836b299df")
i,o=doc(intent),doc(result)
assert o['intent']==intent and i['source']==hist['program']
read(i['source'])
assert datetime.fromisoformat(hist['observed_window']['observed_utc']) < datetime.fromisoformat(i['at_utc'])
assert hist['observed_window']['pid']==i['fixture_pid']==o['fixture_pid']==44996
src=i['sources']
anchor=doc(src["anchor"])
assert anchor["state"]=="COMMITTED" and anchor["acceptance"]==a['previous_acceptance']
assert src['designation']==a['native_V1166_decision_owner_designation']['receipt']
owner=doc(src['designation'])
assert owner['designation']['role']=='researcher_in_person' and owner['post_commit_decision'] is None
assert src['independent_archive']==a['native_V1154_V1109_actual_transport']['readback']
arc=doc(src['independent_archive'])
assert arc['evidence']['transport.actual.json']==src['diagnostic']
transport=doc(src['diagnostic'])
assert arc['diagnostic_attempts_remaining']==arc['documents_issued']==transport['documents_issued']==0
examples=[]
for case in ('normal','stale'):
    row=arc['cases'][case]
    observed=transport['exchanges']['consumer']['effects'][case]
    assert observed['writes']==[row['reconstructed_request']] and observed['state']==row['consumer']
    examples.append(row['request_payload_sha256'])
assert src['examples']==examples and len(set(examples))==2
assert set(i['options'])=={'A','B'} and set(i['options'].values())==set(examples)
correct,=[k for k,v in i['options'].items() if v==i['target']]
assert correct==o['choice']==o['expected']=='A' and o['state']=='MATCH_OBSERVED'
duration=o['observed_ns']-o['start_ns']
assert 0<duration==o['elapsed_ns']<i['measurement_ceiling_ns']==20_000_000_000
assert not o['site_decision_issued'] and not o['formal_dispatch_allowed'] and o['formal_native_remaining']==1
assert o['automatic_retries']==i['automatic_retries']==i['formal_native_starts']==o['formal_native_starts']==i['approval_files_created']==0
assert src['conditional_R8']==a['native_V1007_current_R8_receive_coverage']['current_manager_and_issuer_control']
old=doc(src['conditional_R8'])
h=old['phase_window_predicates']['covers_boundary']
ready={p:{k:v['candidate_'+k+'_ms'] for k in ('earliest','latest')} for p,v in h.items()}
budget_after=lambda ms: {k:(ms-v)*1_000_000-duration for k,v in ready['approval'].items()}
assert budget_after(20000)==o['conditional_residual_ns_before_other_costs']
assert src['example_windows_ms']=={k:20000-v for k,v in ready['approval'].items()}
route=a['native_V1150_current_console_draft_and_ordinary_source_window']['source_route']
roles=doc(route)['selected_components']
components={n:{k:roles[n][k] for k in ('path','bytes','sha256')} for n in ('PositiveManager','Observer','LateManagerPlan','issuer')}
build_ref=old['sources'][1]
build=doc(build_ref)
issuer=build['builds']['issuer']
assert issuer['binary']['sha256']==components['issuer']['sha256']
read(components['issuer'])
original=read(issuer['source'])
assert b'issuer_receive_post_commit_approval(&view,control)' in original
files={Path(r['candidate']['path']).name:r['candidate'] for r in build['staged_sources']}
headers=['g2_issuer_clock_bound_v1.h','g2_qpc_window_v1.h','g2_post_commit_poll_v1.h']
assert files[headers[2]]==old['sources'][2]
for name in headers+['issuer_clock_admission.inc','issuer_post_commit_admission.inc']:
    read(files[name])

def extract(key,names,constants=()):
    source=read(components[key])
    tree=ast.parse(source)
    selected=[n for n in tree.body if (isinstance(n,ast.FunctionDef) and n.name in names) or
              (isinstance(n,ast.Assign) and len(n.targets)==1 and getattr(n.targets[0],'id',None) in constants)]
    assert len(selected)==len(names)+len(constants)
    ns={'json':json}
    exec(compile(ast.Module(body=selected,type_ignores=[]),components[key]['path'],'exec'),ns)
    return ns[names[-1]]

clock=extract('PositiveManager',('require_clock','clock_json','manager_clock_window'),('ROLE_FIELDS','NANOSECONDS'))
observe=extract('Observer',('require','observer_clock_work_deadline'))
cover=extract('LateManagerPlan',('require','require_native_receive_horizon'))
envelope=SimpleNamespace(limits={'R8':{'work_seconds':90,'tail_seconds':30}},
                         work_until_ns=91_000_000_000,tail_until_ns=121_000_000_000)
freq=10_000_000
sample=6_000_000_000
baseline=dict(supervisor_work_ms=25000,supervisor_hard_ms=30000,root_work_ms=35000,root_hard_ms=40000,
              entry_work_ms=45000,entry_hard_ms=50000,issuer_work_ms=55000,issuer_hard_ms=60000,outer_hard_ms=115000,
              commit_until_ms=10000,commit_poll_cycles=17,commit_poll_interval_ms=250,
              approval_until_ms=20000,approval_poll_cycles=37,approval_poll_interval_ms=250)
def case(offsets, bounds):
    win=json.loads(clock(envelope,freq,offsets,sample))
    observed=observe(win,freq,envelope,sample)
    assert observed==tuple(1_000_000_000+offsets[key]*1_000_000 for key in ('issuer_work_ms','commit_until_ms','approval_until_ms'))
    horizon=cover(offsets,{'receive_ready_ms':bounds})
    return dict(offsets_ms_and_poll_controls=offsets,control=win,receiver=horizon,
                supervisor_work_ms_after_approval_cutoff=offsets['supervisor_work_ms']-offsets['approval_until_ms'],
                residual_ns_if_review_begins_at_original_ready_edges=budget_after(offsets['approval_until_ms']))
base=case(baseline,ready)
assert base['control']==old['clock_records']['covers_boundary']
expanded={**ready,'approval':{'earliest':6000,'latest':19750}}
single={**baseline,'approval_until_ms':42000,'approval_poll_interval_ms':1000}
bad=case(single,expanded)
assert bad['supervisor_work_ms_after_approval_cutoff']==-17000
shifted={k:v+22000 if k.startswith(('entry_','issuer_','root_','supervisor_')) else v for k,v in single.items()}
test=case(shifted,expanded)
assert test['supervisor_work_ms_after_approval_cutoff']==5000
assert test['residual_ns_if_review_begins_at_original_ready_edges']['latest']==3_000_801_900
negative={}
for key,mods,issue in [('one_poll_short',dict(approval_poll_cycles=36),'LATE_PLAN_R8_RECEIVE_POLL_HORIZON'),
                       ('old_cadence',dict(approval_poll_interval_ms=250),'LATE_PLAN_R8_RECEIVE_POLL_HORIZON'),
                       ('issuer_over_budget',dict(issuer_work_ms=90001,issuer_hard_ms=95001),'MANAGEMENT_R8_OUTER_BUDGET')]:
    try:case({**shifted,**mods},expanded)
    except ValueError as exc:
        assert str(exc)==issue
        negative[key]=str(exc)
    else:raise AssertionError(key)

# Test only the three original arithmetic headers. No role source is linked.
import tempfile
fixture=r'''#include <stdio.h>
#include "g2_issuer_clock_bound_v1.h"
#include "g2_qpc_window_v1.h"
#include "g2_post_commit_poll_v1.h"
int main(void) {
    G2StartPollRoom co,ap;
    G2IssuerClock ic={10000000,10000000,1160000000,780000000,830000000,730000000};
    G2QpcWindow qw={10000000,10000000,1160000000,830000000,
                    {{680000000,730000000},{580000000,630000000},{480000000,530000000}}};
    double work,hard;
    if(!g2_bound_issuer_clock(&ic,10000000,61000000,62000000,90.0,95.0,5.0,&work,&hard))return 1;
    if(!(work>77.999 && work<=78 && hard>82.999 && hard<=83))return 2;
    if(g2_bound_issuer_clock(&ic,10000000,61000000,62000000,90.0,95.0,10.0,&work,&hard))return 3;
    for(unsigned i=0;i<3;++i) {
        if(!g2_project_qpc_window(&qw,i,10000000,440000000,440000010,90,95,&work,&hard))return 4;
        if(work<=47.999 || work>=hard)return 5;
    }
    if(g2_project_qpc_window(&qw,2,10000000,440000000,480000000,90,95,&work,&hard))return 6;
    if(!g2_start_poll_room(17,250,7,11,&co))return 7;
    if(!g2_start_poll_room(37,1000,7,43,&ap))return 8;
    if(!g2_start_poll_room(37,1000,20.75,43,&ap))return 9;
    if(g2_start_poll_room(37,1000,6.999,43,&ap))return 10;
    if(g2_start_poll_room(36,1000,7,43,&ap))return 11;
    if(g2_start_poll_delay(1000,20.75,43)!=1000 || g2_start_poll_delay(1000,43,43)!=0)return 12;
    printf("%llu %llu %llu %llu %llu\n", (unsigned long long)(co.selected_calls+ap.selected_calls),
        (unsigned long long)(co.native_calls+ap.native_calls),(unsigned long long)(co.clocks+ap.clocks),
        (unsigned long long)(co.metadata_read+ap.metadata_read),(unsigned long long)(co.input_read+ap.input_read));
    return 0;
}
'''
expected=test['control']
assert [expected[k] for k in ('frequency_hz','epoch_qpc','outer_hard_qpc','issuer_work_qpc','issuer_hard_qpc',
                              'commit_until_qpc','approval_until_qpc')]==[10000000,10000000,1160000000,780000000,830000000,110000000,430000000]
assert [(expected[k]['work_until_qpc'],expected[k]['hard_until_qpc']) for k in ('entry','root','supervisor')]==[(680000000,730000000),(580000000,630000000),(480000000,530000000)]
def execute():
    args=issuer['args']
    assert Path(args[0]).name.lower()=='cl.exe'
    with tempfile.TemporaryDirectory(prefix="g2-r8-headers-") as temp:
        folder=Path(temp)
        for name in headers:create(folder/name,read(files[name]))
        create(folder/'test.c',fixture.encode('ascii'))
        flags=[s for s in args if s.startswith('/IC:') or s.startswith('/LIBPATH:C:')]
        cmd=[args[0],'/nologo','/TC','/std:c11','/O1','/W4','/WX','/MT','/utf-8','/guard:cf',
             *(s for s in flags if s.startswith('/I')),'test.c','/link','/INCREMENTAL:NO','/NXCOMPAT','/GUARD:CF',
             *(s for s in flags if s.startswith('/LIBPATH:'))]
        proc=subprocess.run(cmd,cwd=temp,capture_output=True,timeout=30,check=False)
        assert proc.returncode==0,(proc.stdout,proc.stderr)
        r=subprocess.run([str(folder/'test.exe')],cwd=temp,capture_output=True,timeout=8,check=False)
        assert r.returncode==0 and not r.stderr,(r.returncode,r.stdout,r.stderr)
        charges=list(map(int,r.stdout.split()))
        assert charges==[324,1944,972,2160,8190]
        return dict(compiler_args=cmd,compiler_exit=proc.returncode,fixture_sha256=digest(fixture.encode('ascii')),
                    compiler_stdout=proc.stdout.decode("ascii"),compiler_stderr=proc.stderr.decode("ascii"),
                    exit=r.returncode,stdout=r.stdout.decode("ascii"),stderr=r.stderr.decode("ascii"),
                    poll_room_for_both_phases=dict(zip(('selected_calls','native_calls','clocks','metadata_read','input_read'),charges)),
                    local_issuer_test_only={'local_work_s_absolute':90,'local_hard_s_absolute':95,'tail_5s':True,'tail_10s':False},
                    projected_role_controls=3,supervisor_at_work_cutoff_rejected=True,one_ms_early_rejected=True)
arith=execute()
receipt=dict(schema='g2-v1172-archived-sample-and-relative-window/1',
    state='MATCH_CONFIRMED_CONDITIONAL_WINDOWS_ONLY',ledger=ledger,acceptance=prior['acceptance'],
    program=hist['program'],intent=intent,result=result,comparison_source_refs=src,
    observation={'previous_state_was_historical':True,'fixture_pid':o['fixture_pid'],'start_ns':o['start_ns'],
                 'observed_ns':o['observed_ns'],'duration_ns':duration,'margin_to_20s_ns':i['measurement_ceiling_ns']-duration,
                 'choice':correct,'matched_prior_example':'stale','scope':o['timing_scope']},
    route=route,components=components,build=build_ref,
    header_refs=[files[k] for k in headers+['issuer_clock_admission.inc','issuer_post_commit_admission.inc']],
    clock_model={'work_s':90,'tail_s':30,'epoch_ns':1_000_000_000,'sample_ns':sample,'frequency':freq},
    original=base,approval_only_counterexample=bad,coordinated_unapproved_example=test,
    python_refusals=negative,header_test=arith,
    poll_cost_change_at_unchanged_counts=0,
    sample_residual_after_one_nominal_poll_at_latest_ns=3_000_801_900-1_000_000_000,
    scope=['Pure parameter tests under a common synthetic clock. Deadlines are offsets from the epoch, except explicit absolute fields.',
           'The expanded lower limit at 6000 ms considers immediate readiness after early Commit. It is a test input, not a measured bound.',
           'The nominal cadence does not bound wakeup, UI start, review, document work, transfer, verification or cleanup.',
           'The 5 s after approval is nominal S headroom before any intervening work. Local deadlines can reduce this interval.',
           'The receiver horizon does not imply a complete last poll before cutoff. The per-phase room is not a total resource bound.',
           'The human exercise used two archived public digests. No approval or authority is inferred.'],
    formal_dispatch_allowed=False,formal_issuer_qualified=False,post_commit_decision=None,
    formal_R8_approved=None,actual_formal_overrun="UNKNOWN",formal_native_starts=0,formal_native_remaining=1,
    diagnostic_retries=0,formal_role_starts=0,protected_writes=0)
target=HERE/'timing_readback.actual.json'
body=encode(receipt)
if target.exists():assert target.read_bytes()==body
else:create(target,body)
print(json.dumps([ref(target,body),ref(Path(__file__),Path(__file__).read_bytes()),arith['poll_room_for_both_phases']]))
