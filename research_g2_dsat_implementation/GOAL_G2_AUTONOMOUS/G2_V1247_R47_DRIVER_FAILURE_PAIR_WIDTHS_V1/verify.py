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
ledger=checked(ROOT/"G2_V1245_PARTIAL_LEDGER_V1.json","e05689a4e6ac4012ff901ab2782bee8d6d245ea58e90421328ffdf20c165a80b")
prior=doc(ledger)
assert prior['state']=='COMMITTED' and prior['revision']=='V1245'
assert prior['acceptance']['sha256']=='cc7c1c152b6a84a4967ad5628983bef91cd86e0bd659b7d19539133e33635ef0'
a=doc(prior['acceptance'])
assert a['formal_native_starts']==0 and a['formal_native_remaining']==1 and not a['formal_dispatch_allowed']
assert a['formal_R56']==a['formal_28_54']=='NOT_RUN' and not a['goal_complete']
assert a['formal_approved_resources']=={f'R{x}':None for x in range(1,9)}

import ast,sys,traceback
if not __debug__:raise RuntimeError()
review=a['r47_V1200_R997_resource_decision_inputs']['review']
catalogue=doc(review)
prior_width=catalogue['refs']['R812_width']
prior_data=doc(prior_width)
source=catalogue['refs']['driver']
assert source['sha256']=='a22408e1a22562dea7e5aafd373e41f6a49e5d0dc90dd035b42776ecf4a25760'
executable=prior_data['input_refs']['executable']
assert sys.version_info[:2]==(3,12) and Path(sys.executable)==Path(executable['path']) and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
read(executable)
raw=read(source)
text=raw.decode()
tree=ast.parse(raw)
def value(key):
    expr,=[node.value for node in tree.body if isinstance(node,ast.Assign) and any(getattr(t,'id',None)==key for t in node.targets)]
    return ast.literal_eval(expr)
def fn(key):
    result,=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==key]
    return result
ids=value('TEST_IDS')
caps=value('EVIDENCE_CAPS')
assert len(ids)==28 and caps==prior_data['driver_artifact_caps']
assert caps['EARLY_FAILURE.json']==65536 and caps['RESULTS.json']==524288
assert sum(n for k,n in caps.items() if k!='physical_journal.jsonl')==933888
main=fn('main')
sites={c.args[2].value:c for c in ast.walk(main) if isinstance(c,ast.Call) and getattr(c.func,'id',None)=='emit_owned_evidence'}
assert len(sites)==8 and set(sites)==set(caps)-{'physical_journal.jsonl'}
assert sites['EARLY_FAILURE.json'].lineno<sites['RESULTS.json'].lineno
assert ast.unparse(sites['EARLY_FAILURE.json'].args[3])=='failure'
assert 'failure = result["failure"]' in text
assert 'except Exception as error:\n        failure = record_bounded_failure(error)' in text
encode_data,=[n.value for n in fn('emit_owned_evidence').body if isinstance(n,ast.Assign)
                and any(getattr(t,'id',None)=='data' for t in n.targets)]
encoder=compile(ast.Expression(encode_data),source['path'],'eval')
def pack(v):return eval(encoder,{'json':json,'value':v})
results_body=compile(ast.Expression(sites['RESULTS.json'].args[3]),source['path'],'eval')
env={'traceback':traceback}
exec(compile(ast.Module(body=[fn('record_bounded_failure')],type_ignores=[]),source['path'],'exec'),env)
formatter=env['record_bounded_failure']
def cases(pos,diagnostic,success=False):
    rows=[dict(test_id=t,status=('PASS' if i<pos else 'NOT_RUN')) for i,t in enumerate(ids)]
    if pos<len(ids):rows[pos].update(status='ERROR',failure=diagnostic)
    return pack(eval(results_body,dict(results=rows,passed=success)))
assert len(cases(28,None,True))==prior_data['conditional_widths_normal']['RESULTS.json']==1400
# If D includes LF, embedding the same dictionary contributes D - 1 bytes.
widths={}
for pos,name in enumerate(ids):
    empty=formatter(ValueError(''))
    fixed=len(cases(pos,empty))-len(pack(empty))
    sample=formatter(OSError(22,'SYNTHETIC_BOUNDARY_FAULT'))
    assert fixed==len(cases(pos,sample))-len(pack(sample))
    widths[name]=dict(extra_over_diagnostic_including_LF=fixed,maximum_results_if_same_failure_fits=fixed+65536,
                      combined_if_diagnostic_at_cap=fixed+2*65536)
largest=max(row['maximum_results_if_same_failure_fits'] for row in widths.values())
assert largest<caps['RESULTS.json']
def width(n,which):
    diag=formatter(ValueError(chr(0x1f9ea)*n))
    early=pack(diag)
    embedded=cases(0,diag)
    second=pack(formatter(AssertionError('COMPLETE_ARTIFACT_DOES_NOT_FIT')))
    return dict(codepoints=n,first_bytes=len(early),results_bytes=len(embedded),
                first_sha=digest(early),results_sha=digest(embedded),
                selected_early_bytes=len(second if which=='replaced' else early),
                selected_early_fits=len(second if which=='replaced' else early)<=65536,
                results_fit=len(embedded)<=524288)
boundary=prior_data['failure_shape']['maximum_fitting_codepoints']
one=width(boundary,'same')
two=width(boundary+1,'same')
assert one['first_bytes']==65535 and two['first_bytes']==65547
step=width(0,'same')['results_bytes']
n=(524288-step)//12
at=width(n,'replaced')
beyond=width(n+1,'replaced')
assert at['results_fit'] and beyond['selected_early_fits'] and not beyond['results_fit']
assert beyond['results_bytes']-at['results_bytes']==12
assert all(row['maximum_results_if_same_failure_fits']<524288 for row in widths.values())
saved=dict(schema='g2-v1247-r812-two-diagnostic-destinations/1',anchor=ledger,source=source,review=review,prior=prior_width,
    executable=executable,version=sys.version.split()[0],state='ONE_DIAGNOSTIC_PAIR_WIDTH_PROVED_REPLACEMENT_OPEN',
    rows=widths,maximum_results_if_same_failure_fits=largest,minimum_results_margin=524288-largest,
    maximum_pair_if_same_failure_fits=largest+65536,unchanged_failure=[one,two],replacement_examples=[at,beyond],
    early_failure_slot=65536,results_slot=524288,original_slot_sum_excluding_journal=933888,
    scope=['In-memory use of R812 original serializer expressions and traceback formatter only. All 28 first-error positions. No main, runner, test pair, official inputs or role invocation.',
      'The same diagnostic must survive from the caught case through EARLY_FAILURE. The LF in the independent file is accounted for once per file. An earlier unbounded diagnostic may remain embedded after the outer handler replaces its reference.',
      'The input family uses unraised ValueError objects with no traceback or chain. The second independent diagnostic is also unraised. This tests sizes only. Neither example is claimed reachable under the frozen data, nor do they establish a whole-failure or memory bound.'],
    official_inputs_issued=False,formal_native_starts=0,formal_native_remaining=1,formal_dispatch_allowed=False,
    formal_R47_starts=0,formal_R56='NOT_RUN',protected_writes=0,actual_formal_overrun='UNKNOWN')
target=HERE/'pair_cost.json'
body=encode(saved)
if target.exists():assert target.read_bytes()==body
else:create(target,body)
print(json.dumps([ref(target,body),ref(Path(__file__),Path(__file__).read_bytes()),largest,at,beyond]))
