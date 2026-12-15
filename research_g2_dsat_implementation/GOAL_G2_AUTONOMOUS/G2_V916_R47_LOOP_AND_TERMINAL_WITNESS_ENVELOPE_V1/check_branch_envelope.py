"""Count the work calls separating R845 loop and terminal witness branches."""

import ast
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
PRIOR = BASE / "G2_V915_R47_SHARED_WITNESS_WORK_ENVELOPE_V1/shared_witness_envelope.unapproved.json"
V914 = BASE / "G2_V914_R47_RAW_WITNESS_ENVELOPE_V1/raw_witness_envelope.unapproved.json"


def pin(path, sha, width=None):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(262145)
    assert len(raw) <= 262144 and (width is None or len(raw) == width) and sha256(raw).hexdigest() == sha, path
    return raw, {"path": str(path), "bytes": len(raw), "sha256": sha}


def find(tree, kind, name):
    return next(node for node in tree.body if isinstance(node, kind) and node.name == name)


def verify_flow(source):
    raw = source.decode("utf-8")
    tree = ast.parse(source)
    supervise = ast.get_source_segment(raw, find(tree, ast.FunctionDef, "supervise"))
    before = supervise.index('output.append("RESOURCE_BEFORE",')
    resumed = supervise.index("child.resume()")
    loop = supervise.index("while not child.exited:")
    clock = supervise.index("elapsed_ticks = deadline.elapsed_ticks()", loop)
    sample = supervise.index('output.append("RESOURCE_SAMPLE",', clock)
    wait = supervise.index("child.wait(deadline.wait_ms(", sample)
    after = supervise.index('output.append("RESOURCE_AFTER_EXIT",', wait)
    memory = supervise.index('"TERMINAL_MEMORY_INCOMPLETE"', after)
    t20 = supervise.index('output.append("T20_PHASE_READBACK",', memory)
    assert before < resumed < loop < clock < sample < wait < after < memory < t20
    assert all(supervise.count(f'output.append("{stage}"') == 1 for stage in
               ("RESOURCE_BEFORE", "RESOURCE_SAMPLE", "RESOURCE_AFTER_EXIT", "T20_PHASE_READBACK"))
    wait_ms = ast.get_source_segment(raw, find(find(tree, ast.ClassDef, "DeadlineController"), ast.FunctionDef, "wait_ms"))
    child_wait = ast.get_source_segment(raw, find(find(tree, ast.ClassDef, "ChildProcessController"), ast.FunctionDef, "wait"))
    assert "self.remaining_ticks(seconds, cleanup=cleanup)" in wait_ms
    assert 'self.api.call("WaitForSingleObject", self.process, milliseconds, cleanup=cleanup)' in child_wait
    assert "self.exited = True" in child_wait


def branch(work, params, limit, normal_shell, known_shell, unknown_shell, fixed, aftermath):
    raw_shell = params["json_shell_upper_per_frame"]
    raw_total = params["raw_stdout"] + params["raw_stderr"]
    chunk = params["pipe_chunk_bytes"]
    result = None
    after = int(aftermath != "NO_EXIT_SAMPLE")
    after_work = {"NO_EXIT_SAMPLE":0, "MEMORY_CONFIRMED":14, "MEMORY_UNKNOWN":12}[aftermath]
    after_bytes = {"NO_EXIT_SAMPLE":0, "MEMORY_CONFIRMED":known_shell, "MEMORY_UNKNOWN":unknown_shell}[aftermath]
    other = sum(width for stage, width in fixed.items() if stage != "T20_PHASE_READBACK" or aftermath == "MEMORY_CONFIRMED")
    for before in ((1,) if after else (0,1)):
        for loops in range(limit + 1 - before - after) if before else range(1):
            waits = loops if after else max(0, loops - 1)
            sample_work = before * 14 + loops * 15 + waits * 2 + after_work
            allowed = work + 2 - sample_work
            if allowed < 0:
                continue
            frames = allowed // 8
            raw_upper = frames * raw_shell + 4 * ((min(raw_total, frames * chunk) + 2 * frames) // 3)
            samples = (loops + before) * normal_shell + after_bytes
            proposed = {"resource_before":before,"loop_samples":loops,"charged_loop_waits":waits,
                        "raw_records":frames,"raw_and_sample_upper_bytes":raw_upper+samples,
                        "other_nonfinal_records_fixed_to_observed_bytes":other,
                        "conditional_nonfinal_upper_bytes":raw_upper+samples+other}
            if result is None or proposed["conditional_nonfinal_upper_bytes"] > result["conditional_nonfinal_upper_bytes"]:
                result = proposed
    assert result is not None
    return result


def main():
    old_raw, old_ref = pin(PRIOR,"7f7db2b3be1aa6036a2750020e0a331d8cbe4d6e8616815625249f74f19fab64")
    earlier, earlier_ref = pin(V914,"3a6558811a4cf31984529772947931aaf6672324a5dabf8f770a540837d9d2c4")
    old, previous = json.loads(old_raw), json.loads(earlier)
    assert old["previous_raw_envelope"] == earlier_ref
    source = old["sources"]["supervisor"]
    witness = old["sources"]["witness"]
    content, _ = pin(Path(source["path"]),source["sha256"],source["bytes"])
    verify_flow(content)
    witness_raw, _ = pin(Path(witness["path"]),witness["sha256"],witness["bytes"])
    fixed = {}
    for line in witness_raw.splitlines(keepends=True):
        name = json.loads(line)["stage"]
        if name in ("ADMITTED","LAUNCH_INTENT","CHILD_SUSPENDED","T20_PHASE_READBACK"):
            assert name not in fixed
            fixed[name] = len(line)
    assert fixed == {"ADMITTED":84493,"LAUNCH_INTENT":599,"CHILD_SUSPENDED":398,"T20_PHASE_READBACK":1738}
    params = previous["fixture_parameters"]
    nonfinal = params["witness_bytes"] - params["failure_reserve_bytes"]
    normal_shell = old["serialized_normal_sample_upper"]
    # Known terminal memory has the ordinary numeric shape, with this stage
    # name and true in place of false.
    known_shell = normal_shell + len("RESOURCE_AFTER_EXIT") - len("RESOURCE_SAMPLE") - 1
    unknown_shell = old["serialized_after_exit_sample_upper"]
    work = old["scenarios"]["conditional_with_V856_preflight_calls"]["work_calls_available"]
    assert work == 3699 and nonfinal == 425984 and known_shell <= unknown_shell
    cases = {name:branch(work,params,old["fixed_model_max_samples"],normal_shell,known_shell,unknown_shell,fixed,name)
             for name in ("NO_EXIT_SAMPLE","MEMORY_CONFIRMED","MEMORY_UNKNOWN")}
    max_bytes = max(case["conditional_nonfinal_upper_bytes"] for case in cases.values())
    assert all(case["other_nonfinal_records_fixed_to_observed_bytes"] == sum(fixed.values()) - (
               0 if name == "MEMORY_CONFIRMED" else fixed["T20_PHASE_READBACK"]) for name,case in cases.items())
    result = {"schema":"g2-v916-r47-loop-branch-conditional-nonfinal-envelope/1",
              "state":"R47_CONDITIONAL_NONFINAL_V856_SHAPE_FITS_REFINED_ENVELOPE",
              "V915":old_ref,"V914":earlier_ref,"scope_source":source,"observed_V856_witness":witness,
              "available_work_calls":work,"nonfinal_fixture_cap":nonfinal,
              "fixed_auxiliary_shape_observed":fixed,"branches":cases,"conditional_nonfinal_upper_bytes":max_bytes,
              "conditional_nonfinal_margin_bytes":nonfinal-max_bytes,"formal_R7_upper_bytes":None,
              "formal_R47_starts":0,"new_role_starts":0,
              "scope":"Shared work cap and fixed observed auxiliary frame widths. Not a bound for auxiliary frames under a new policy, the final record, or archive copies."}
    assert max_bytes <= nonfinal
    with (HERE / "loop_terminal_envelope.unapproved.json").open("x",encoding="utf-8",newline="\n") as stream:
        json.dump(result,stream,ensure_ascii=False,indent=2)
        stream.write("\n")
    print(json.dumps({key:result[key] for key in ("state","branches","conditional_nonfinal_upper_bytes","conditional_nonfinal_margin_bytes")}))


if __name__ == "__main__":
    main()
