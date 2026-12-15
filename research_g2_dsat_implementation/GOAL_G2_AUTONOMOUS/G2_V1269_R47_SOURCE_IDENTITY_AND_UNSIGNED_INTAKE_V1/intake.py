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
ledger=checked(ROOT/"G2_V1264_PARTIAL_LEDGER_V1.json","2b838f9613b3212db5e900c87a4b3be43cb00fc12efa3b3a1cd23d3a8d6077f9")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1264'
assert prior['acceptance']['sha256']=='88036955cd32c9c8f6dbd490f723f3ae65722a21a1eaf763869e1ee17ea29d5e'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast
if not __debug__:raise RuntimeError('assertions required')
review=a['r47_V1200_R997_resource_decision_inputs']['review']
base=doc(review)
source=base['refs']['driver']
supervisor=base['refs']['R997']
program=doc(base['refs']['R812_width'])['input_refs']['executable']
assert source['sha256']=='a22408e1a22562dea7e5aafd373e41f6a49e5d0dc90dd035b42776ecf4a25760'
assert supervisor['sha256']=='e7a4d60304e613f710bceaf03a354f0384cf0533447e6621c607dd9fdeb4dd59'
assert program['sha256']=='50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869'
original=read(source)
assert source['sha256'] in read(supervisor).decode()
assert all(x is None for x in base['approved'].values()) if 'approved' in base else not base['execution_authorized']
previous=checked(ROOT/'G2_V1265_R47_OUTPUT_LAST_CALL_AND_CLOSE_V1'/'actual'/'files.actual.json','86dae51297d9e5b07a8db8e5df5f9bd86e545b51a3288222d356677a21a9bbb5')
failed=doc(previous)
baseline=doc(failed['intent'])
assert failed['anchor']==ledger and baseline['program']==program and baseline['source']==source
assert failed['ordinary_remaining']==failed['driver_main_starts']==failed['runner_starts']==failed['automatic_retries']==0
assert baseline['code']['sha256']=='9efeda27fb2b12375dc1be17aaa859936f3badb15437e11c5acb7e5d00cb7c82'
read(baseline['code']);read(baseline['scope'])
for label,row in failed['cases'].items():
    x=doc(row['before'])
    expected=label not in ('exact','cannot_open')
    assert x['live_after_driver']==expected and row['fixture_only_closes']==int(expected) and row['all_closed']
    if expected:
        assert x['close_marked'] and x['branch_line']==1129 and x['source_close_line']==1130
        assert x['unclosed_file']['size']==64 and read(row['after'])==read(failed['cases']['exact']['after'])
        assert [e['op'] for e in x['events']]==['open/create','write','flush','fsync']
staging=checked(ROOT/'G2_V1266_R47_PREOPEN_COST_AND_ORIGINAL_RETURNS_V1'/'staged_pair.json','e9cd55f2c3a537db769be300441c1595e7c6a9fc39e3c5e5ea1b9ad1c0f6b142')
pair=doc(staging)
assert pair['anchor']==ledger and pair['original_control']==previous and not pair['protected_publication']
candidate=pair['pairs']['driver']['local']
updated=pair['pairs']['supervisor']['local']
assert candidate['sha256'] in read(updated).decode() and digest(read(candidate))==candidate['sha256']
for k in ('patch','build_program','frozen_runner','previous_policy','previous_runtime','previous_execution_lock'):read(pair[k])
outside=checked(ROOT/'G2_V1267_R47_FINAL_FILE_AND_TOTAL_PAYLOAD_V1'/'outside.actual.json',
    '04301e05cb804b56a5940ebc3f857cddee898b14f59605d7375ee6f5a209e3d9')
owner=doc(outside)
new_result=doc(owner['receipt'])
setup=doc(owner['intent'])
assert new_result['anchor']==owner['anchor']==setup['anchor']==ledger
assert owner['state']=='ORDINARY_PAYLOAD_BOUNDARY_FILES_CLOSED' and owner['ordinary_remaining']==0 and owner['exit']==0
assert new_result['state']=='RECORDED_SINGLE_AND_CUMULATIVE_OUTPUT_BOUNDARIES'
assert setup['staging']==staging and setup['program']==program and setup['ordinary_test_count']==1
assert new_result['supervisor_starts']==new_result['driver_main_starts']==new_result['runner_starts']==0
assert new_result['ordinary_remaining']==new_result['automatic_retries']==new_result['formal_native_starts']==0
for k in ('scope','helper','source','experiment'):read(setup[k])
checked_files=checked(ROOT/'G2_V1268_R47_OUTPUT_CUSTODY_AND_COST_READBACK_V1'/'files_and_returns.json','d492059fc68a2baf16c7d24d25fa1b5ecfb03c09542000a67813a041b959ee99')
closure=doc(checked_files)
assert closure['anchor']==ledger and closure['actual']==outside and closure['pair']==staging
assert closure['inspected_files']==50 and closure['ordinary_remaining']==0
for f in closure['verified_files']:read(f)

from copy import deepcopy
from collections import Counter
prior_policy=doc(base['refs']['policy'])
parent_origin=doc(prior_policy['runtime_origin_lock'])
parent_lock=doc(prior_policy['driver_execution_lock'])
prior_cost=doc(base['refs']['step'])
assert prior_cost['draft']==base['refs']['policy'] and prior_cost['catalogue']==prior_policy['runtime_origin_lock']
assert len(parent_origin['files'])==152 and not parent_origin['approved']
assert not parent_lock['approved'] and not prior_policy['approved']
future_paths={k:z['proposed_path'] for k,z in pair['pairs'].items()}
for k,old in [('driver',source),('supervisor',supervisor)]:
    assert pair['pairs'][k]['predecessor']==old and pair['pairs'][k]['future_identity'] is None
    assert Path(future_paths[k]).parent==Path(old['path']).parent
    assert len(Path(future_paths[k]).parts)==len(Path(old['path']).parts)
working=ROOT.parent/'2026-12-12_r1266'

from contextlib import ExitStack
from types import ModuleType
import time
helper=setup['helper']
assert helper['sha256']=='a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c'
api=ModuleType('_readonly_custody')
api.__file__=helper['path']
exec(compile(read(helper),api.__file__,'exec'),api.__dict__)
initial=[dict(t) for t in parent_origin['files']]
prior_by_path={Path(t['path']):t for t in initial}
assert Path(supervisor['path']) not in prior_by_path
assert len(prior_by_path)==152 and Path(source['path']) in prior_by_path
for path,h in parent_lock['input_pins'].items():
    if Path(path) not in prior_by_path:initial.append(checked(Path(path),h))
    else:assert h==prior_by_path[Path(path)]['sha256']
assert len(initial)==157
super_origin=parent_origin['receipt_selected_supervisor']
assert all(super_origin[k]==supervisor[k] for k in ('path','sha256','bytes'))
initial.extend([super_origin,candidate,updated])
assert len(initial)==160 and len({Path(z['path']) for z in initial})==160
def put(name,obj):
    data=encode(obj)
    target=HERE/name
    create(target,data)
    return ref(target,data)
def main():
    assert not working.exists() and not any(Path(x).exists() for x in future_paths.values())
    start=time.perf_counter_ns()
    purpose=put('intent.json',dict(anchor=ledger,proof=checked_files,program=ref(Path(__file__),Path(__file__).read_bytes()),helper=helper,
        scope='One local read-only window over 152 archived physical sources, 5 additional frozen inputs, existing R997 and two staged files. No policy evaluation, promotion or program execution.',
        actors=0,protected_writes=0,formal_native_starts=0,formal_R47_starts=0,attempts=1,automatic_retries=0))
    entries=[];held=[]
    result=dict(schema='g2-v1269-physical-input-window/1',anchor=ledger,claim=purpose,state='UNKNOWN_NO_RETRY',records=entries,
         elapsed_start=start,formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,
         formal_R47_starts=0,automatic_retries=0,protected_writes=0,ordinary_remaining=0)
    try:
        with ExitStack() as stack:
            for n,row in enumerate(initial):
                path=Path(row['path'])
                assert not any(p.lstat().st_file_attributes&0x400 for p in (path,*path.parents))
                fd,h=api.original_source(stack,path)
                st=os.fstat(fd)
                fact,meter=api.check_body(fd,h,row if 'identity' in row else None)
                assert fact['bytes']==row['bytes'] and fact['sha256']==row['sha256']
                assert st.st_nlink==row.get('links',1)
                entries.append(dict(path=str(path),links=st.st_nlink,mtime=st.st_mtime_ns,
                     kind=('runtime' if n<152 else 'other' if n<157 else 'historical_supervisor' if n==157 else 'local_pair'),**fact,**meter))
                held.append((fd,h))
            assert len({t['identity'] for t in entries})==len(entries)==160
            result['all_open_at']=time.perf_counter_ns()
            for (fd,h),r in zip(held,entries,strict=True):
                st=os.fstat(fd)
                assert (st.st_size,st.st_nlink,st.st_mtime_ns,api.file_id(h))==(r['bytes'],r['links'],r['mtime'],r['identity'])
            result['terminal_check']=time.perf_counter_ns()
        result['all_close_returned_at']=time.perf_counter_ns()
        assert result['all_close_returned_at']-start<30_000_000_000
        result['state']='CURRENT_ORIGINALS_AND_WORKSPACE_PAIR_HELD'
    except BaseException as exc:
        import traceback
        result['error']=traceback.format_exc()[-1400:]
    actual=put('intake.actual.json',result)
    print(json.dumps([actual,result['state'],len(entries),result.get('error')]))
    return 2 if result.get('error') else 0
if __name__=='__main__':raise SystemExit(main())
