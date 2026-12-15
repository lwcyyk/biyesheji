"""Join the published V753 startup and existing synthetic suite in one ordinary W."""

import ast
import base64
from contextlib import ExitStack, redirect_stdout
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import runpy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PROTECTED = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V753")
V613 = ROOT / "G2_V613_R56_SAME_W_CONSUMED_SOURCE_COMPONENT_V1"

WORKLOAD = r"""
def run_v760_component(target, output, prior_helper, self_sha):
    import gc
    import os
    from pathlib import Path
    import types

    def require(condition, issue):
        if not condition:
            raise RuntimeError(issue)

    with Path(prior_helper).open('rb', buffering=0) as source:
        raw = source.read(15764)
    require(len(raw) == 15763 and
            sha256(raw).hexdigest() == 'd3c71f5b08362302bcb85627ea834e718a153a27ff3960391855c7f346d48114',
            'V760_PRIOR_COMPONENT_HELPER')
    prior = {'__name__':'_v760_prior_fixture_definitions', '__file__':prior_helper}
    exec(compile(raw, prior_helper, 'exec'), prior)

    class Budget(prior['FixtureBudget']):
        def __init__(self):
            super().__init__()
            self.used['win32'] = 0
            self.limits.update(win32=512, handles=16)
            self.deadline = time.monotonic() + 8
            self.hard_deadline = self.deadline + 2

    base_guard = target._DIRECT_COMPONENTS['driver_guard'].DriverImportGuard
    class TrackingGuard(base_guard):
        instances = []
        def __init__(self, data):
            super().__init__(data)
            self.instances.append(self)

    fixture = json.loads(prior['locked'](prior['FIXTURE'], 1516,
                             '5b797999f4bfcc2b18c9dfe10bbb84e2c4bf3a9c4a9aea47f9136ae00c425ef0'))
    manifest = json.loads(prior['locked'](prior['MANIFEST'], 200249,
                              'aaf20e86f733b2eaa7b09254bfaca86b4d23ca69ef4ebf6fc001e11b9db0219d'))
    policy = {'_inputs':{'R52_LOCAL_FIXTURE_SPEC.json':fixture,'original_manifest':manifest}, '_self_sha':self_sha}
    budget = Budget()
    target.ACTIVE_BUDGET = budget
    target._DIRECT_COMPONENTS['driver_guard'] = types.SimpleNamespace(DriverImportGuard=TrackingGuard)
    component_native = target.Native(budget, {'_capacity':{'successor_native_cleanup_reserve':88}})
    output = Path(output)
    target.OUTPUT = str(output)
    budget.take('directories')
    target.io_call('component.output.mkdir', output.mkdir, exist_ok=False)
    path = output / 'LOCAL_CONTROL_FLOW_WITNESS.jsonl'
    variants, journal_bytes = [], 0
    t01 = None
    journal = target.io_call('suite.witness.open', path.open, 'xb', buffering=0)
    try:
        for test_id, suffixes in target.CASE_VARIANTS:
            for suffix in suffixes:
                variant = test_id + '/' + suffix
                budget.current_row = {'variant_id':variant,'status':'NOT_RUN','executed':False}
                finder = None
                if variant == 'R52-MF-T01/BASE':
                    finder, consumed = target.make_t01_source_finder(component_native)
                    sys.meta_path.insert(0, finder)
                try:
                    result, witness, references = target.exercise(policy, budget, test_id, suffix)
                finally:
                    if finder is not None:
                        sys.meta_path.remove(finder)
                if finder is not None:
                    require(set(consumed)==set(target.T01_PYTHON_MODULES),'V760_CONSUMED_SET')
                    t01 = {'consumed':consumed,'loaded':target.observe_t01_loaded_paths(),
                           'extension_images':target.verify_t01_extension_images(component_native)}
                    witness['V760_t01'] = t01
                require(result['status']=='PASS' and witness['observation_complete'],'V760_VARIANT_FAILED')
                require(len(TrackingGuard.instances)==1 and TrackingGuard.instances[0].hits==1,
                        'V760_DRIVER_IMPORT_GUARD')
                TrackingGuard.instances.clear()
                gc.collect()
                require(all(reference() is None for reference in references),'V760_SUBJECT_CUSTODY')
                line = target.canonical({'variant_id':variant,'result':result,'witness':witness})
                require(journal_bytes+len(line)<=524288,'V760_WITNESS_CAP')
                budget.take('payload',len(line))
                require(target.io_call('suite.witness.write',journal.write,line)==len(line),'V760_WITNESS_SHORT')
                target.io_call('suite.witness.flush',journal.flush)
                target.io_call('suite.witness.fsync',os.fsync,journal.fileno())
                journal_bytes += len(line)
                variants.append(variant)
    finally:
        target.io_call('suite.witness.close',journal.close)
    require(t01 is not None and (len(variants),budget.used['faults'],budget.used['callbacks'])==(20,37,66),
            'V760_COMPLETE_SYNTHETIC_SUITE')
    custody = target.worker_native_custody(component_native)
    require(custody['state']=='RELEASE_CONFIRMED','V760_NATIVE_CUSTODY')
    body = target.read_bytes(path,524288)
    require(len(body)==journal_bytes,'V760_WITNESS_READBACK_LENGTH')
    return {'variants':variants,'budget':budget.used,'source_meter':target.PRE_IO,'t01':t01,
            'native_custody':custody,'witness':{'path':str(path),'bytes':len(body),'sha256':sha256(body).hexdigest()},
            'additional_locked_input_requested_bytes':15764+1517+200250,
            'formal_role_called':False}
"""


def need(value, issue):
    if not value:
        raise RuntimeError(issue)


def locked(path, digest):
    raw = path.read_bytes()
    need(sha256(raw).hexdigest() == digest, "V760_PIN:" + path.name)
    return raw


def create(path, body):
    with path.open("xb") as stream:
        need(stream.write(body) == len(body), "V760_ARCHIVE_SHORT")
    return {"path": str(path), "bytes": len(body), "sha256": sha256(body).hexdigest()}


def save(path, value):
    return create(path, (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def prepare():
    basis = ROOT / "G2_V755_PUBLICATION_READBACK_AND_PHYSICAL_ROUTE_V1/check_protected_v753_resolver.py"
    locked(basis, "d1acb42f739c226740bb8fb8f8f068d9e9e44a38acf86de078feca8597e5753e")
    prior = runpy.run_path(str(basis))
    run = prior["run_role"]
    run.__globals__["HERE"] = HERE
    sender = prior["V750"] / "check_dual_origin_grant.py"
    locked(sender, "78079456aa32245ff5d4c1a6dc01ef8ad2acaf7516a3f043beeed67c7f1f4b8f")
    helpers = runpy.run_path(str(sender))
    holder = prior["V740"] / "check_shared_image_custody.py"
    locked(holder, "a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c")
    source_helpers = runpy.run_path(str(holder))
    history = json.loads(locked(prior["V740"] / "shared_image_custody.actual.json",
                                "2b424c47b4b533ac543c0f9a635bd4ee0f08209207ef150d3c5f5f33d5a7f659"))
    readback = ROOT / "G2_V754_R56_V753_PROTECTED_PUBLICATION_HANDOFF_V1/independent_readback.actual.json"
    physical = json.loads(locked(readback, "df969606117e32440eb687562d620e41970ea859adf12c4edda5ddecf3f01d24"))
    rows = {Path(item["path"]).name: item for item in physical["objects"]["files"]}
    loader, validator = rows["direct_loader.py"], rows["targeted_validator.py"]
    locked(Path(loader["path"]), loader["sha256"])
    target_tree = ast.parse(locked(Path(validator["path"]), validator["sha256"]))
    t01 = next(node for node in target_tree.body if isinstance(node, ast.Assign)
               and isinstance(node.targets[0], ast.Name) and node.targets[0].id == "T01_FIXED_SOURCES")
    six = ast.literal_eval(t01.value)
    need(set(six) == {"shutil", "bz2", "lzma", "_compression", "_bz2", "_lzma"}, "V760_T01_INPUTS")
    previous_fixture = V613 / "w_probe.py"
    locked(previous_fixture, "d3c71f5b08362302bcb85627ea834e718a153a27ff3960391855c7f346d48114")
    piece = prior["CHILD"]
    root_override = next(line for line in piece.splitlines() if line.startswith("loader['_ROOT']="))
    piece = piece.replace(root_override, "if not config['loader'].startswith(loader['_ROOT']+'\\\\'):\n"
                                         "    raise RuntimeError('V760_EXACT_PROTECTED_ROOT')", 1)
    step = "        coverage.before_success_receipt()"
    need(piece.count(step) == 1, "V760_SUITE_JOIN_POINT")
    joined = (f"        try:\n"
              f"            workload=run_v760_component(target,{str(HERE/'outputs')!r},"
              f"{str(previous_fixture)!r},{validator['sha256']!r})\n"
              f"        except ValueError as error:\n"
              f"            raise RuntimeError('V760_WORKLOAD_REJECTED') from error\n"
              f"{step}")
    piece = piece.replace(step, joined, 1)
    summary = "result={'state':'ACCEPTED_FIXTURE','image_proof':captures[0],'loader_charge':read_charge}"
    need(piece.count(summary) == 1, "V760_SUMMARY_JOIN_POINT")
    piece = piece.replace(summary, summary[:-1]+",'workload':workload}", 1)
    child = WORKLOAD + "\n" + piece
    need(len(child) < 14000, "V760_CHILD_COMMAND_CAP")
    compile(child, "<V760 ordinary W component>", "exec")
    return run, helpers, prior, source_helpers, history, loader, six, child


def archive(result, six):
    receiver = result["receiver"]
    workload = result["outcome"]["workload"]
    need(receiver["exit_code"] == 0 and receiver["original_close_returned"] and receiver["stdout_EOF"]
         and receiver["stderr_EOF"] and receiver["birth"]["pid"] == receiver["terminal"]["pid"]
         and receiver["birth"]["created"] == receiver["terminal"]["created"], "V760_ORIGINAL_W_TERMINAL")
    for role, evidence in (("W", receiver), *[(f"sender{i}", s) for i, s in enumerate(result["senders"], 1)]):
        for lane in ("stdout", "stderr"):
            raw = base64.b64decode(evidence[lane+"_base64"], validate=True)
            evidence[lane+"_raw"] = create(HERE/f"{role}.{lane}.raw", raw)
    native = workload["t01"]
    need(all(native["consumed"][name]["source_closed"] and
             {k:native["consumed"][name][k] for k in ("path","identity","bytes","sha256")} == six[name]
             for name in ("_compression","bz2","lzma","shutil")), "V760_T01_ORIGINAL_CONSUMPTION")
    extension_rows = {row["path"]: row for row in native["extension_images"]["rows"]}
    for name in ("_bz2", "_lzma"):
        detail = extension_rows[six[name]["path"]]
        need(detail["identity"]==six[name]["identity"] and detail["bytes"]==six[name]["bytes"]
             and detail["same_ntstatus"]==0 and detail["unmap_returned"] and detail["source_closed"],
             "V760_EXTENSION_SAME_BACKING")
    witness = workload["witness"]
    path = Path(witness["path"])
    need(path == HERE/"outputs/LOCAL_CONTROL_FLOW_WITNESS.jsonl", "V760_WITNESS_PATH")
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(524289)
    need(len(raw) == witness["bytes"] <= 524288 and sha256(raw).hexdigest() == witness["sha256"],
         "V760_WORKER_WITNESS_READBACK")
    records = [json.loads(line) for line in raw.splitlines()]
    need(len(records) == 20 and [row["variant_id"] for row in records] == workload["variants"]
         and len(set(workload["variants"])) == 20 and all(row["result"]["status"] == "PASS" for row in records)
         and records[0]["variant_id"] == "R52-MF-T01/BASE" and records[0]["witness"]["V760_t01"] == native,
         "V760_DURABLE_VARIANT_SEQUENCE")
    inventory = V613/"inventory.py"
    locked(inventory, "de61453d8dfa72d93b7d7e0c3bbe097eff7987a986379bcf4f54afc919b6b1cb")
    entry = runpy.run_path(str(inventory))["main"]
    entry.__globals__["ROOT"] = HERE/"outputs"
    with redirect_stdout(StringIO()) as buffered:
        need(entry() == 0, "V760_POSTRUN_INVENTORY")
    data = json.loads(buffered.getvalue())
    self_manifest = next(row for row in data["files"] if row["relative"]=="LOCAL_CONTROL_FLOW_WITNESS.jsonl")
    need(self_manifest["sha256"]==witness["sha256"] and self_manifest["bytes"]==witness["bytes"],
         "V760_INVENTORY_WITNESS_BINDING")
    data["separate_witness_join_read_requested"] = 524289
    return save(HERE/"output_inventory.actual.json", data)


def main():
    running = HERE/"fixture.execution.intent.json"
    need(not running.exists() and not (HERE/"outputs").exists(), "V760_FIXTURE_ALREADY_ATTEMPTED")
    run, helpers, prior, holder, history, loader, six, child = prepare()
    with ExitStack() as held:
        rows, sources, requested = prior["original_set"](holder, history["holders"], PROTECTED, held)
        pending_t01 = []
        for name, source in six.items():
            fd, handle = holder["original_source"](held, Path(source["path"]))
            checked, meter = holder["check_body"](fd, handle, source)
            pending_t01.append((handle, {"module":name,"path":source["path"],**checked,**meter}))
        need(len(set(sources) | {row["identity"] for _,row in pending_t01}) == 23, "V760_HOLDER_SOURCE_SET")
        save(running, {"W_max":1,"senders_max":2,"formal_R56_starts":0,"automatic_retries":0,
                       "loader":loader,"child_script_sha256":sha256(child.encode("utf-8")).hexdigest()})
        result = run(helpers, rows, sources, loader, child, False)
        need(all(holder["file_id"](handle)==row["identity"] for handle,row in pending_t01)
             and all(holder["file_id"](handle)==identity for identity,handle in sources.items()),
             "V760_SOURCE_SAME_OBJECT_AFTER_W")
    try:
        inventory = archive(result, six)
    except Exception as error:
        save(HERE/"component_join_unknown.actual.json", {"state":"UNKNOWN_NO_RETRY",
             "ordinary_originals":result,"issue":str(error)[:256],"formal_R56_starts":0})
        raise
    report={"state":"PASS_PROTECTED_V753_SAME_ORDINARY_W_T01_AND_20_VARIANTS",
            "ordinary_W":result,"T01_holder":[row for _,row in pending_t01],
            "holder_all_released":True,"holder_source_originals":23,"holder_prior_17_body_and_EOF_requests":requested,
            "independent_output_inventory":inventory,"ordinary_W_count":1,"fixture_sender_count":2,
            "formal_R56_starts":0,"protected_writes":0,"credential_reads":0,"automatic_retries":0}
    save(HERE/"same_W_current_build.actual.json", report)
    print(report["state"])


if __name__=="__main__":
    main()
