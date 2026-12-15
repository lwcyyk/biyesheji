"""Bound R845 raw-stream witness records under the recorded fixture parameters."""

import ast
import base64
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
SUPERVISOR = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1\r47_code\run_dsat_poison28_supervisor_r845.py")
FIXTURE = BASE / "G2_V856_R47_PROTECTED_MODEL_JOB_ARCHIVE_V1/check_protected_model_job.py"
STAGES = ("CHILD_STDOUT", "CHILD_STDERR")


def pin(path, checksum, limit=262144):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(limit + 1)
    assert len(raw) <= limit and sha256(raw).hexdigest() == checksum, path
    return raw, {"path":str(path),"bytes":len(raw),"sha256":checksum}


def canonical(record):
    return json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("ascii")


def literal(tree, name):
    return ast.literal_eval(next(item.value for item in tree.body if isinstance(item, ast.Assign)
                                 and any(isinstance(target, ast.Name) and target.id == name for target in item.targets)))


def method(tree, klass, member):
    scope = next(item for item in tree.body if isinstance(item, ast.ClassDef) and item.name == klass)
    return next(item for item in scope.body if isinstance(item, ast.FunctionDef) and item.name == member)


def fixture_number(tree, key):
    return next(ast.literal_eval(value) for item in ast.walk(tree) if isinstance(item, ast.Dict)
                for field, value in zip(item.keys, item.values)
                if isinstance(field, ast.Constant) and field.value == key)


def sample_observation(raw):
    records, lengths = 0, []
    for line in raw.splitlines(keepends=True):
        item = json.loads(line)
        if item["stage"] in STAGES:
            payload = base64.b64decode(item["value"]["base64"], validate=True)
            assert len(payload) == item["value"]["raw_bytes"] and canonical(item) + b"\n" == line
            lengths.append((len(payload), len(line)))
        records += 1
    return {"witness_records": records, "raw_frame_count": len(lengths),
            "raw_bytes": sum(n for n, _ in lengths), "serialized_raw_frame_bytes": sum(n for _, n in lengths)}


def bound(work_calls, raw_bytes, chunk, shell):
    # Each completed raw record needs eight work API calls. A first record
    # whose write is unconfirmed can begin its write after six of those calls.
    good = work_calls // 8
    with_first_uncertain = 1 + (work_calls - 6) // 8 if work_calls >= 6 else 0
    frames = max(good, with_first_uncertain)
    total_raw = min(raw_bytes, frames * chunk)
    # Sum ceil(n/3) over frames is at most floor((total_raw + 2F)/3).
    base64_bytes = 4 * ((total_raw + 2 * frames) // 3)
    return {"work_api_calls_available":work_calls,"raw_frames_upper":frames,
            "raw_bytes_upper":total_raw,"base64_bytes_upper":base64_bytes,
            "json_shell_bytes_upper":frames * shell,"serialized_raw_frames_upper":frames * shell + base64_bytes}


def main():
    raw, supervisor_ref = pin(SUPERVISOR, "b154a69b7d104f9c2e216106ac5ea5e26f038a39342882c87b3bf548b2c95931")
    source, tree = raw.decode("utf-8"), ast.parse(raw)
    append = ast.get_source_segment(source, method(tree, "OutputController", "append"))
    drain = ast.get_source_segment(source, method(tree, "OutputController", "drain"))
    cutoff = ast.get_source_segment(source, method(tree, "WindowsApi", "call"))
    assert all(phrase in cutoff for phrase in ("self.max_calls - CLEANUP_API_RESERVE", "self.counts[name]"))
    drain_order = ("self.deadline.admit()", 'self.api.call("PeekNamedPipe"',
                   "self.deadline.admit()\n                self.io.call", 'self.api.check("ReadFile"',
                   'self.append("CHILD_"')
    positions = [drain.index(phrase) for phrase in drain_order]
    assert positions == sorted(positions)
    before_write, after_write = append.split('count = self.io.call("witness.write"', 1)
    assert before_write.count("self.deadline.admit(cleanup=final)") == 2
    assert after_write.split("persisted = True", 1)[0].count("self.deadline.admit(cleanup=final)") == 2
    assert "self.poisoned = True" in append and "not self.poisoned" in drain
    assert "or self.stream is None or self.stream.closed or self.poisoned" in ast.get_source_segment(
        source, method(tree, "OutputController", "drain_terminal_once"))
    assert "api.counts.update(preflight_clock_counts)" in source
    assert literal(tree, "CLEANUP_API_RESERVE") == 32

    model_source, model_ref = pin(FIXTURE, "7be7dde8bcbe391e69026af46882761c4295f2e451970a9c1d1d8402cc031195", 16384)
    model = ast.parse(model_source)
    api_cap = literal(model, "API_CAP")
    witness, reserve, chunk = (fixture_number(model, key) for key in ("witness_bytes","failure_reserve_bytes","pipe_chunk_bytes"))
    stdout, stderr = (fixture_number(model, key) for key in ("stdout_raw_bytes","stderr_raw_bytes"))
    assert (api_cap,witness,reserve,chunk,stdout,stderr) == (8192,524288,98304,4096,16384,8192)
    shell = max(len(canonical({"schema":"r45-supervisor-witness/1","seq":witness+1,"previous_sha256":"0"*64,
                               "stage":tag,"value":{"raw_bytes":chunk,"base64":""},"sha256":"0"*64}))+1
                for tag in STAGES)

    acceptance, acceptance_ref = pin(BASE / "G2_V856_PARTIAL_ACCEPTANCE_V1.json",
                                     "f1bcc73018480f336354e357c0098dea2d8c8e69da1b74c934a51c8eb99f5e0a", 16384)
    receipt = json.loads(acceptance)
    witness_ref = receipt["evidence"]["supervisor_witness"]
    sample, checked_witness = pin(Path(witness_ref["path"]), witness_ref["sha256"])
    assert checked_witness == witness_ref
    observed = sample_observation(sample)
    assert observed == {"witness_records":22,"raw_frame_count":1,"raw_bytes":109,"serialized_raw_frame_bytes":417}
    preflight_calls = receipt["selected_joint_budget"]["R2"]["preflight_qpc_calls"]
    assert preflight_calls == 4461
    all_work = bound(api_cap - 32, stdout + stderr, chunk, shell)
    sample_work = bound(api_cap - 32 - preflight_calls, stdout + stderr, chunk, shell)
    assert observed["serialized_raw_frame_bytes"] < sample_work["serialized_raw_frames_upper"]
    result = {"schema":"g2-v914-r47-raw-record-envelope-unapproved/1",
              "state":"R845_RAW_RECORD_CONDITIONAL_UPPER_RECONCILED",
              "sources":{"supervisor":supervisor_ref,"model_fixture":model_ref,"V856":acceptance_ref,"witness":witness_ref},
              "fixture_parameters":{"supervisor_native_calls":api_cap,"reserved_cleanup_calls":32,
                                    "witness_bytes":witness,"failure_reserve_bytes":reserve,"raw_stdout":stdout,
                                    "raw_stderr":stderr,"pipe_chunk_bytes":chunk,"json_shell_upper_per_frame":shell},
              "work_native_call_minima":{"completed_raw_frame":8,"first_unconfirmed_raw_write":6},
              "selected_caps_without_preflight_subtraction":all_work,
              "conditional_with_V856_preflight_calls":{**sample_work,"already_charged_preflight_calls":preflight_calls},
              "observed_existing_witness":observed,"formal_resources_approved":False,"formal_R47_starts":0,
              "scope":"Raw records, including a first uncertain raw write, under the named fixture parameters. Model receipts, final failure record, external archive copies, and other retained evidence are not covered."}
    with (HERE / "raw_witness_envelope.unapproved.json").open("x",encoding="utf-8",newline="\n") as out:
        json.dump(result,out,ensure_ascii=False,indent=2)
        out.write("\n")
    print(json.dumps({key:result[key] for key in ("state","selected_caps_without_preflight_subtraction",
                                                  "conditional_with_V856_preflight_calls","observed_existing_witness")}))


if __name__ == "__main__":
    main()
