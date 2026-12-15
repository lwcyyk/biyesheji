"""Verify the W chapter against original files. Does not start a role or experiment."""
import re,ast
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
ledger=checked(ROOT/"G2_V1205_PARTIAL_LEDGER_V1.json","07a67ba5d59ca3ab76d870c986c264c530df78f08c7e38a1129f963e9d3a0148")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1205'
assert prior['acceptance']['sha256']=='cf4556a791e99d44fdcdd8ba9fc454f7fadf140f20c60ee79afb87906aa028a2'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

if not __debug__:raise RuntimeError('assertions required')
paper=checked(HERE/'G2_R56_COMPONENT_EVIDENCE_V10.md','44dac6268eee26a253dfe29944a43e822ec6bea19eaadbda9318f900087ffa83')
evidence={}
def add(tag,info):
    evidence[tag]=info
    return doc(info)
def fixed(tag,file,sha):
    return add(tag,checked(ROOT/file,sha))
s=fixed('V1223','G2_V1223_R56_TERMINAL_WINDOW_CLOSED_BUILD_V1/candidate_source_set.json',
        '7da02379d1e41eab7e2fbb614ebe94075f4ae7d501b63385d5dbde6b6dcb18d6')
last=add('V1220',s['V1220'])
exit_audit=add('V1222',s['V1222'])
final=add('V1217',last['source_binding'])
cap=add('V1218',last['terminal_tests'])
oldcap=add('V1216',final['controls'])
staged=add('V1215',final['previous'])
earlier=add('V1214',staged['V1214'])
window=add('V1211',earlier['source_binding'])
small=add('V1212',earlier['counter_controls'])
initial=add('V1210',window['prior_review'])
trace=add('V1207',doc(initial['intent'])['build'])
features=add('V1206',trace['features'])
unit=add('V1208',initial['controls'])
images=add('V1221',exit_audit['outer'])
assert all(item['anchor']==ledger for item in (s,last,exit_audit,final,staged,earlier,window,initial,trace))
checkers={}
for tag,path,sha in [
    ('V1210','G2_V1210_R56_CAPPED_W_ORIGINAL_READBACK_V1/verify.py','eaf12ddee50e16e92c91a927761b7a01692ce7c3b86b568bb6ad2dd05cef74df'),
    ('V1214','G2_V1214_R56_W_INPUT_COST_AND_CUSTODY_V1/verify.py','3a0b93bb09ad5acdaa9d049ada155c7b2f4140e7632e9a254815290dce8aa8a7'),
    ('V1215','G2_V1215_R56_FOUR_ROLE_CANDIDATE_AND_COST_V1/stage.py','13a46758fa4b305f4b2d21d060d649c8301c72dfe960c376dab4789daecebda9'),
    ('V1220','G2_V1220_R56_METERED_W_AND_IMAGE_CENSUS_V1/verify.py','3ed18ae468252449545065452004ae61185b7404e591dc9e5e88943e31c205f1'),
    ('V1222','G2_V1222_R56_FIXED_IMAGE_READBACK_AND_EXIT_AUDIT_V1/verify.py','145117825728e71e7c01f2f62d93f13f3bd8ab5871139ab681950085f2147081'),
    ('V1223','G2_V1223_R56_TERMINAL_WINDOW_CLOSED_BUILD_V1/stage.py','407594ba38fd09dfeb22137ebf6f116cf60eccee19cc09ec90b44076764c37f4')]:
    checkers[tag]=checked(ROOT/path,sha)
for rec in (s,staged):
    assert len(rec['files'])==22 and not rec['formal_loader_enabled'] and not rec['protected_publication_done']
    payloads={Path(o['path']).name:read(o) for o in rec['files']}
    assert sum(map(len,payloads.values()))==rec['new_payload']
    def const(n,key):
        return ast.literal_eval(next(x.value for x in ast.parse(payloads[n]).body if isinstance(x,ast.Assign)
            and any(getattr(t,'id',None)==key for t in x.targets)))
    assert const('direct_loader.py','_QUALIFIED_LOADER_READY') is False
    specs=const('direct_loader.py','_SPECS')
    assert len(specs)==21 and all((len(payloads[leaf]),digest(payloads[leaf]))==(length,sha)
                                  for leaf,length,sha in specs.values())
    assert const('trusted_h.py','VALIDATOR_SHA')==digest(payloads['targeted_validator.py'])
    read(rec['minimum_lists'])
for obj in (trace,window,final):
    read(obj['scope']);read(obj['worktree'])
for name in ('caught','uncaught'):
    rows=[q for q in features['rows'] if q['case']==name]
    assert rows[1]['total']-rows[0]['total']==4096 and rows[2]['total']==rows[3]['total']
assert unit['busy']=='TRACE_TOOL_OCCUPIED' and all(r['restored'] for r in unit['cases'])
assert [r['attempted_trace_charges'] for r in oldcap['rows']]==[12,20484]
assert cap['passed'] and [r['attempted_trace_charges'] for r in cap['rows'][:2]]==[8,20480]
assert cap['rows'][3]['returned']==17 and cap['rows'][4]['returned'] is None
assert small['repeated']['read']==119470 and small['retained']['read']==60071 and len(small['rejections'])==4
baseline=doc(trace['trace_conflict'])['archived_ordinary_results']['V1136']
assert baseline['counts']['trace_callbacks']==32116
legacy=list(map(json.loads,read(baseline['witness']).splitlines()))
stats={}
for tag,r in (('V1209',initial),('V1213',earlier),('V1219',last)):
    o=add(tag,r['owner'] if 'owner' in r else r['outside'])
    rows=doc(o['inside'])
    assert o['exit_code']==0 and o['pipes_closed'] and o['original_close_returned'] and not read(o['stderr'])
    assert json.loads(read(o['stdout']))['receipt']==o['inside']
    assert o['terminal']['pid']==rows['host_pid']
    assert rows['tool_free'] and rows['source_handles_closed'] and rows['source_handles_closed']==rows['sources_rechecked']
    assert rows['native']['state']=='RELEASE_CONFIRMED' and not rows['formal_loader_entry_called']
    i=doc(rows['intent'])
    assert i['limited']['trace']==20480
    j=read(rows['witness'])
    parsed=list(map(json.loads,j.splitlines()))
    assert len(parsed)==len(rows['rows'])==20
    for prev,item,m in zip(legacy,parsed,rows['rows'],strict=True):
        assert prev['variant_id']==item['variant_id']==m['variant']
        assert prev['result']==item['result'] and prev['witness']['events']==item['witness']['events']
        assert m['subject_released'] and m['restored']
    calls={k:sum(r['events'][k] for r in rows['rows']) for k in ('call','line','return','exception','unwind')}
    assert sum(calls.values())==rows['budget']['trace']==6138
    assert (rows['budget']['faults'],rows['budget']['callbacks'],rows['budget']['milestones'])==(37,66,1121)
    charged=len(j)+sum(sum(q['witness']['output_charges'].values()) for q in parsed)
    assert charged==rows['budget']['payload']
    inventory=r['variant_files'] if tag=='V1209' else r['output_inventory']
    assert len(inventory)==76
    root=Path(rows['witness']['path']).parent
    stored=len(j)+sum(checked(root/key,v['sha256'])['bytes'] for key,v in inventory.items())
    if tag!='V1209':
        assert o['handle_closes']==o['all_rechecked_after_terminal']==112 and o['sources_final_ns']>=o['termination_seen_ns']
        win=rows['driver_window']
        assert win['original_closed'] and win['body_released'] and win['uses']==20
        assert win['body_requests']+win['identity_requests']==61799
    stats[tag]=dict(terminal=o['terminal'],callbacks=calls,driver_results=20,events=1121,charged=charged,stored=stored,
                    win32=rows['budget']['win32'],io=rows['budget']['io'],read_requests=rows['source_meter']['read_bytes'])
assert len({r['terminal']['created'] for r in stats.values()})==3
first,now=stats['V1209'],stats['V1219']
assert first['read_requests']-now['read_requests']==1132043
assert 20*59735-61799-(now['stored']-first['stored'])==1132043
assert 1132043-last['R2_same_input_comparison']['extra_enumeration_charges']==1000959
assert now['win32']-first['win32']==193 and now['io']-first['io']==-48
assert exit_audit['test_exit']==0 and exit_audit['wrapper_exit']==2 and images['terminal']!=now['terminal']
assert exit_audit['prior_seventeen']['issue']=='R56_SERIAL_LIVE_SET_CHANGED'
assert exit_audit['physical_eighteen']['counters']==dict(acquisitions=18,releases=18,live=0)
assert [len(last[k]) for k in ('initial_names','loaded_paths_at_T01_and_end')]==[18,20]
assert s['V1220']==exit_audit['prior_role_comparison'] and s['worktree_input']==last['worktree']
assert s['projected_selected_range']==[36204467,36204479]
assert [n-33554432 for n in s['projected_selected_range']]==s['projected_proof_gap']==[2650035,2650047]
assert s['possible_image_rows']['L_17_W_18']['conditional_gap']==[3339809,3339821]
assert s['possible_image_rows']['L_and_W_both_18']['conditional_gap']==[2655032,2655044]
index=dict(schema='g2-v1224-W-scope-readback/1',paper=paper,verifier=ref(Path(__file__),Path(__file__).read_bytes()),
  anchor=ledger,refs=evidence,checkers=checkers,ordinary_runs=stats,all_trace_charges=6138,
  original_driver_slice_saving=20*59735-61799,application_selected_sensitivities=s['possible_image_rows'],
  actual_formal_overrun='UNKNOWN',formal_native_starts=0,formal_native_remaining=1,
  formal_R56='NOT_RUN',formal_28_54='NOT_RUN',formal_dispatch_allowed=False,goal_complete=False)
if __name__=='__main__':
    out=HERE/'evidence_index.json'
    assert out.read_bytes()==encode(index)
    links=re.findall(r'\]\(([^)]+)\)',read(paper).decode('utf8'))
    assert all((HERE/p).is_file() for p in links)
    print(json.dumps([ref(out,out.read_bytes()),index['verifier'],len(links),'COMPONENT_EVIDENCE_VERIFIED_ONLY']))
