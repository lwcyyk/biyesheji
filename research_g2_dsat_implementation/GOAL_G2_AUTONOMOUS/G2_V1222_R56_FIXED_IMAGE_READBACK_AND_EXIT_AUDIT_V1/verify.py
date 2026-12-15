"""Read the two existing physical lists and verify the wrapper exit translation offline."""
import ast,difflib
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
shell_ref=checked(HERE/'outside_command_observation.json','9f60e6257f1b4f9186ff2e6f41561f63b8af399c74c971e7bd533152901bb064')
cmd=doc(shell_ref)
outer=checked(ROOT/'G2_V1221_R56_INITIAL_IMAGE_SET_BINDING_V1/outside.actual.json',
     '57372ca89fe11eed44fb8ee624cd913c5c00aecca077451e89eeeba7b27a02b1')
receipt=doc(outer)
first=json.loads(cmd['output'].splitlines()[0])
assert first==[outer,receipt['state'],0,None] and cmd['exit_code']==2
birth=doc(receipt['birth'])
init=doc(birth['intent'])
assert init['anchor']==ledger and receipt['intent']==birth['intent']
assert receipt['state']=='ORDINARY_IMAGE_COMPARISON_TERMINAL_AND_GUARDS_CONFIRMED'
assert receipt['exit_code']==0 and receipt['communicate_returned'] and receipt['pipes_closed']
assert receipt['original_close_returned'] and not read(receipt['stderr'])
assert 'initial_timeout' not in receipt and receipt['ordinary_component_remaining']==0
assert all(birth['birth'][k]==receipt['terminal'][k] for k in ('pid','created'))
assert int(receipt['terminal']['exited'])>int(receipt['terminal']['created']) and int(birth['birth']['exited'])==0
read(init['source']);read(init['scope'])
shell_source=read(init['owner']).decode('utf8')
assert init['owner']['sha256']=='a945f8733c97b32cc294349b8120c6cb686f541b5bc3b7445924a68e7d88d10c'
expected='ORDINARY_IMAGE_COMPARISON_TERMINAL_AND_GUARDS_CONFIRMED'
wrong='ORDINARY_W_TERMINAL_AND_GUARDS_CONFIRMED'
def translate(text,state):
    end=ast.parse(text).body[-1]
    assert isinstance(end,ast.Raise) and end.exc.func.id=='SystemExit'
    clause=end.exc.args[0]
    assert isinstance(clause,ast.IfExp)
    return eval(compile(ast.Expression(clause),'_exit_label_control','eval'),{'__builtins__':{},'record':{'state':state}})
assert translate(shell_source,receipt['state'])==cmd['exit_code']
assert shell_source.count(wrong)==1 and shell_source.count(expected)==1
proposed=shell_source.replace(wrong,expected)
assert translate(proposed,expected)==0 and all(translate(proposed,k)==2 for k in ('UNKNOWN_NO_RETRY',wrong,''))
adjust=''.join(difflib.unified_diff(shell_source.splitlines(True),proposed.splitlines(True),
     fromfile='archived/outer.py',tofile='reviewed/outer.py')).encode()
patch=HERE/'exit_label.patch'
if patch.exists():assert patch.read_bytes()==adjust
else:create(patch,adjust)
local=doc(receipt['inside'])
raw_stdout=json.loads(read(receipt['stdout']))
assert raw_stdout[:2]==[receipt['inside'],local['state']] and local['host_pid']==receipt['terminal']['pid']
originals=doc(receipt['ready'])
assert originals['actor']!=local['host_pid'] and originals['intent']==receipt['intent']
assert len(originals['records'])==receipt['handle_closes']==receipt['all_rechecked_after_terminal']==112
assert init['before_ns']<=originals['at']<birth['at']<receipt['termination_seen_ns']<=receipt['sources_final_ns']<=receipt['close_end_ns']
assert receipt['close_end_ns']-init['before_ns']<30_000_000_000
control=doc(local['intent'])
assert control['ready']==receipt['ready']
recent=doc(control['reference'])
assert recent['anchor']==ledger and recent['worktree']==originals['candidate']
dep=doc(init['dependency'])
catalogue=doc(dep['current_catalogue'])
original={Path(r['path']):r for r in originals['records'][:106]}
assert len(original)==106
for item in catalogue['source_rows']:
    physical=original[Path(item['path'])]
    assert all(physical[k]==item[k] for k in ('identity','bytes','sha256','links'))
verifier=local['verifier']
held=original[Path(verifier['path'])]
assert verifier['sha256']==held['sha256']
verify_source=read(verifier).decode('utf8')
assert 'path in expected and path not in addresses' in verify_source and 'R56_SERIAL_BACKING_MISMATCH' in verify_source
assert local['state']=='TWO_FIXED_LOCAL_IMAGE_LIST_PREDICATES_OBSERVED'
assert local['fixed_17']==dict(state='REFUSED',issue='R56_SERIAL_LIVE_SET_CHANGED',
             counters={'acquisitions':0,'releases':0,'live':0})
large=local['fixed_18']
assert large['state']=='CONFIRMED_LOCAL_BACKING' and large['counters']==dict(acquisitions=18,releases=18,live=0)
proof=large['proof']
assert proof['explicit_full_body_read_requests']==0 and proof['local_mapped_source_handle_peak']==2
assert proof['all_leases_closed'] and proof['acquired_leases']==len(proof['matched'])==18
matched={Path(r['path']):r for r in proof['matched']}
assert len(matched)==18 and set(matched)==set(map(Path,recent['initial_names']))
for key,row in matched.items():
    assert row['status']==0 and row['lease_closed'] and row['identity']==original[key]['identity']
extra,=set(matched)-set(map(Path,catalogue['proposed_shared_image_rows']))
assert extra.name.lower()=='apphelp.dll' and original[extra]['links']==2
assert original[extra]['identity']==recent['additional_image_current_identity']
assert proof['named_native_calls']==2+12*18 and proof['named_native_metadata_requests']==4100+2200*18
result=dict(schema='g2-v1222-image-set-and-wrapper-audit/1',state='LOCAL_BACKING_CONFIRMED_WRAPPER_EXIT_2_PRESERVED',
  anchor=ledger,command=shell_ref,outer=outer,local=receipt['inside'],image_verifier=verifier,original_pid=receipt['terminal'],
  test_exit=receipt['exit_code'],wrapper_exit=cmd['exit_code'],old_return_literal=wrong,actual_terminal_label=expected,
  proposed_fix=ref(patch,adjust),translation_tests={'expected':0,'prior':2,'unknown':2,'empty':2},
  full_command_status='NONZERO_NO_RETRY',prior_seventeen=local['fixed_17'],physical_eighteen=large,
  extra_exact=original[extra],prior_role_comparison=control['reference'],held_until_terminal=112,
  scope=['V1221 exercised the original verifier in a new ordinary process, with local read-only file handles. It did not issue cross-process grants.',
         'V1219 and V1221 are distinct process originals. V1219 recorded names and V1221 provided the mapping comparison only for its own instance.',
         'Only an isolated return-expression test used the proposed fix. The original command remains exit 2. No historical output was changed or run repeated.',
         'No unconditional eighteenth image is added to other roles. A missing or additional mapping still requires refusal.'],
  formal_dispatch_allowed=False,formal_native_starts=0,formal_native_remaining=1,formal_R56_starts=0,
  protected_writes=0,automatic_retries=0,ordinary_remaining=0)
target=HERE/'image_and_exit.actual.json'
wire=encode(result)
if target.exists():assert target.read_bytes()==wire
else:create(target,wire)
print(json.dumps([ref(target,wire),ref(Path(__file__),Path(__file__).read_bytes()),result['extra_exact'],result['wrapper_exit']]))
