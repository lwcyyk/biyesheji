"""Bound R845 stream and sampling records against one shared work-call cap."""

import ast
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V914 = BASE / "G2_V914_R47_RAW_WITNESS_ENVELOPE_V1/raw_witness_envelope.unapproved.json"
BEFORE_EXIT = ("RESOURCE_BEFORE", "RESOURCE_SAMPLE")
AFTER_EXIT = "RESOURCE_AFTER_EXIT"
RAW = ("CHILD_STDOUT", "CHILD_STDERR")
U64, U32 = (1 << 64) - 1, (1 << 32) - 1


def pin(path, sha, size=None):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(262145)
    assert (size is None or len(raw) == size) and len(raw) <= 262144
    assert sha256(raw).hexdigest() == sha, path
    return raw, {"path": str(path), "bytes": len(raw), "sha256": sha}


def pinned(row):
    return pin(Path(row["path"]), row["sha256"], row["bytes"])[0]


def encode(record):
    return json.dumps(record, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("ascii")


def definition(tree, kind, name):
    return next(node for node in tree.body if isinstance(node, kind) and node.name == name)


def text(raw, tree, klass, method):
    return ast.get_source_segment(raw, definition(definition(tree, ast.ClassDef, klass), ast.FunctionDef, method))


def verify_call_account(raw, tree):
    sample = text(raw, tree, "ResourceObserver", "sample")
    snapshot = text(raw, tree, "ResourceObserver", "process_snapshot")
    job = text(raw, tree, "JobController", "accounting")
    append = text(raw, tree, "OutputController", "append")
    assert sample.count("self.deadline.admit()") == sample.count("self.deadline.now()") == 1
    assert sample.count("self.process_snapshot(") == 2 and sample.count("job.accounting()") == 1
    assert 'require(after_exit, "MEMORY_OBSERVATION_INCOMPLETE")' in sample
    for required in ('"GetProcessIoCounters"', '"K32GetProcessMemoryInfo"', "self.deadline.now()"):
        assert snapshot.count(required) == 1
    assert job.count('self.api.check("QueryInformationJobObject"') == 2
    before, after = append.split('count = self.io.call("witness.write"', 1)
    assert before.count("self.deadline.admit(cleanup=final)") == 2
    assert after.split("persisted = True", 1)[0].count("self.deadline.admit(cleanup=final)") == 2
    assert "self.poisoned = True" in append
    return {"completed_raw_frame": 8, "completed_normal_sample": 14,
            "completed_after_exit_sample": 12, "first_unconfirmed_write_allowance": 2}


def sample_caps(raw, tree, witness_bytes, sample_limit):
    fields = next(item.value for item in tree.body if isinstance(item, ast.Assign)
                  and any(isinstance(target, ast.Name) and target.id == "IO_FIELDS" for target in item.targets))
    names = ast.literal_eval(fields)
    assert len(names) == 6
    error = ast.get_source_segment(raw, definition(tree, ast.FunctionDef, "error_record"))
    lengths = {"type":32,"message":128,"filename":48,"filename2":48}
    assert all(f'{maximum}, "{label}", limited)' in error for label,maximum in lengths.items())
    # ensure_ascii uses two six-byte escapes for a non-BMP character.
    loss = {"operation":"QueryPerformanceCounter", "message_source":"SINGLE_STRING_ARG",
            "errno":-(1<<31), "winerror":-(1<<31),
            "limited_fields":["operation", "type", "message", "filename", "filename2", "errno", "winerror"],
            **{label:"\U0010ffff"*maximum for label,maximum in lengths.items()}}
    io = dict.fromkeys(names, U64)
    memory = dict.fromkeys(("PeakWorkingSetSize","WorkingSetSize","PrivateUsage","PeakPagefileUsage"), U64)
    process = {"io":io,"memory":memory}
    unknown_process = {"io":io,"memory":"UNKNOWN","memory_error":loss}
    accounting = {"io":io,"active_processes":U32,"total_processes":U32,
                  "JobMemoryUsage":"UNKNOWN","JobPeakMemoryUsage":U64,"PeakProcessCommit":U64,
                  "memory_units":"COMMITTED_BYTES","ExtendedLimit_IoInfo":"RESERVED_NOT_USED"}

    def envelope(stage, after_exit, process_info):
        value = {"qpc":U64,"sample":sample_limit,"CHILD_PROCESS_IO":process_info,"SUPERVISOR_PROCESS_IO":process_info,
                 "JOB_AGGREGATE_IO":accounting,"after_confirmed_exit":after_exit,"SIMULTANEOUS_TREE_PEAK":"UNKNOWN",
                 "ETW":"NOT_ENABLED","FULL_IO_COUNT_PROVED":False,"PHYSICAL_DISK_IO_PROVED":False}
        row = {"schema":"r45-supervisor-witness/1","seq":witness_bytes+1,"previous_sha256":"0"*64,
               "stage":stage,"value":value,"sha256":"0"*64}
        return len(encode(row)) + 1

    normal = max(envelope(name,False,process) for name in BEFORE_EXIT)
    final = max(envelope(AFTER_EXIT,True,item) for item in (process,unknown_process))
    return normal, final


def model_limit(tree, field):
    return next(ast.literal_eval(value) for node in ast.walk(tree) if isinstance(node, ast.Dict)
                for key,value in zip(node.keys,node.values)
                if isinstance(key, ast.Constant) and key.value == field)


def envelope(work_calls, params, sample_limit, normal_cap, after_cap, fees):
    best = None
    joint_calls = work_calls + fees["first_unconfirmed_write_allowance"]
    sample_only_upper = 0
    for after in (0,1):
        for normal in range(sample_limit + 1 - after):
            sample_work = fees["completed_normal_sample"] * normal + fees["completed_after_exit_sample"] * after
            if sample_work > joint_calls:
                continue
            raw_count = (joint_calls - sample_work) // fees["completed_raw_frame"]
            raw_body = min(raw_count * params["pipe_chunk_bytes"], params["raw_stdout"] + params["raw_stderr"])
            raw = raw_count * params["json_shell_upper_per_frame"] + 4 * ((raw_body + 2 * raw_count) // 3)
            sample_upper = normal * normal_cap + after * after_cap
            sample_only_upper = max(sample_only_upper, sample_upper)
            candidate = {"normal_samples":normal,"after_exit_samples":after,"raw_records":raw_count,
                         "raw_bytes":raw,"sample_bytes":sample_upper,"combined_bytes":raw+sample_upper}
            if best is None or candidate["combined_bytes"] > best["combined_bytes"]:
                best = candidate
    return {"work_calls_available":work_calls,"case_attaining_arithmetic_upper":best,"sample_only_upper":sample_only_upper}


def main():
    prior, prior_ref = pin(V914, "3a6558811a4cf31984529772947931aaf6672324a5dabf8f770a540837d9d2c4")
    raw_gate = json.loads(prior)
    params = raw_gate["fixture_parameters"]
    refs = raw_gate["sources"]
    supervisor, model, observed = (pinned(refs[key]) for key in ("supervisor","model_fixture","witness"))
    raw, tree = supervisor.decode("utf-8"), ast.parse(supervisor)
    fees = verify_call_account(raw,tree)
    limit = model_limit(ast.parse(model),"max_samples")
    assert limit == 128
    normal_cap, after_cap = sample_caps(raw,tree,params["witness_bytes"],limit)
    checks = {"sample_count":0,"sample_bytes":0,"after_exit_sample_count":0,"sample_largest":0}
    for data in observed.splitlines(keepends=True):
        row = json.loads(data)
        if row["stage"] in BEFORE_EXIT + (AFTER_EXIT,):
            after = row["stage"] == AFTER_EXIT
            assert row["value"]["after_confirmed_exit"] is after and encode(row) + b"\n" == data
            assert len(data) <= (after_cap if after else normal_cap)
            checks["sample_count"] += 1
            checks["after_exit_sample_count"] += int(after)
            checks["sample_bytes"] += len(data)
            checks["sample_largest"] = max(checks["sample_largest"],len(data))

    scenarios = {}
    for name in ("selected_caps_without_preflight_subtraction","conditional_with_V856_preflight_calls"):
        prior_case = raw_gate[name]
        combined = envelope(prior_case["work_api_calls_available"],params,limit,normal_cap,after_cap,fees)
        summed = combined["sample_only_upper"] + prior_case["serialized_raw_frames_upper"]
        joint = combined["case_attaining_arithmetic_upper"]["combined_bytes"]
        assert joint < summed
        scenarios[name] = {**combined,"sum_of_separate_upper_bounds":summed,
                           "shared_budget_tighter_by":summed-joint,
                           "remaining_nonfinal_fixture_space_after_joint_upper":params["witness_bytes"]-params["failure_reserve_bytes"]-joint}
    answer = {"schema":"g2-v915-r47-shared-work-record-envelope/1","state":"R47_JOINT_SAMPLE_RAW_CONDITIONAL_UPPER_RECONCILED",
              "previous_raw_envelope":prior_ref,"sources":refs,"work_call_bounds":fees,
              "fixed_model_max_samples":limit,"serialized_normal_sample_upper":normal_cap,
              "serialized_after_exit_sample_upper":after_cap,"V856_sample_observations":checks,
              "scenarios":scenarios,"formal_R7_upper_bytes":None,"formal_R47_starts":0,"new_role_starts":0,
              "scope":"Two nonfinal record classes only. One uncertain write kept in the frame budget. ADMITTED, T20, final receipt and archive remain separate."}
    with (HERE / "shared_witness_envelope.unapproved.json").open("x",encoding="utf-8",newline="\n") as stream:
        json.dump(answer,stream,ensure_ascii=False,indent=2)
        stream.write("\n")
    print(json.dumps({key:answer[key] for key in ("state","serialized_normal_sample_upper","serialized_after_exit_sample_upper",
                                                "V856_sample_observations","scenarios")}))


if __name__ == "__main__":
    main()
