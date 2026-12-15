"""Measure a self-owned interpreter Job's tail before writing stream receipts."""

import ast
from hashlib import sha256
import json
from pathlib import Path
import time
from types import FunctionType, SimpleNamespace as N


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V657 = BASE / "G2_V657_NATIVE_R5_LIVE_JOB_CONTROLS_V1"
V659 = BASE / "G2_V659_NATIVE_JOB_ROSTER_LIFETIME_CONTROL_V1"
V660 = BASE / "G2_V660_NATIVE_JOB_SUBSYSTEM_PAIR_V1"
V662 = BASE / "G2_V662_NATIVE_PYTHON_CONSOLE_FLAG_PAIR_V1"


def require(value, issue):
    if not value:
        raise ValueError(issue)


def ref(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def frozen(path, digest):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == digest, "FIXTURE_SOURCE_CHANGED")
    return raw


def load(path, digest, name):
    namespace = {"__file__": str(path), "__name__": name}
    exec(compile(frozen(path, digest), str(path), "exec"), namespace)
    return namespace


def tail_before_archive(api, sdk, worker, query, kernel, job, layouts):
    require(api.wait(worker.process, 2000, tail=True), "FIXTURE_ORIGINAL_SIGNAL")
    signal_seen = sdk.moment_ns()
    require(all(c.done.wait(2) and c.eof and not c.issue for c in worker.captures), "FIXTURE_DUAL_EOF")
    both_seen = sdk.moment_ns()
    original_terminal = api.terminal_fingerprint(worker.process, worker.birth)
    require(original_terminal["same_original_handle"] and api.exit_code(worker.process) == 0,
            "FIXTURE_ORIGINAL_TERMINAL")
    stop = min(both_seen + 250_000_000, api.budget.tail_until_ns)
    samples = []
    initial_cleanup = api.budget.cleanup
    api.budget.cleanup = True
    try:
        for _ in range(128):
            if sdk.moment_ns() >= stop:
                break
            row = query(api, sdk, kernel, job, layouts, "tail_before_archive", worker.birth["pid"])
            samples.append(row)
            if row["account_active"] == row["assigned"] == row["listed"] == 0:
                break
            time.sleep(min(0.002, max(0, stop - sdk.moment_ns()) / 1_000_000_000))
    finally:
        api.budget.cleanup = initial_cleanup
    require(samples, "FIXTURE_TAIL_SAMPLE_REQUIRED")
    first_zero = next((row for row in samples if row["account_active"] == row["assigned"] == row["listed"] == 0), None)
    return {"original_signal_observed_ns": signal_seen, "both_terminal_and_eof_observed_ns": both_seen,
            "first_zero_sample_end_minus_terminal_and_eof_ns": None if first_zero is None else
                first_zero["sampled_after_ns"] - both_seen,
            "state": "JOB_ZERO_OBSERVED_BEFORE_CLOSE" if first_zero else "JOB_ZERO_UNCONFIRMED_AT_FIXTURE_CUTOFF",
            "publication_or_archiving_before_first_sample": False, "samples": samples}


def configure_job_fixture(prior660, arguments):
    record = prior660["harness"]
    p = Path(record["path"])
    raw = frozen(p, record["sha256"])
    env = load(p, record["sha256"], "_v663_ordinary_pattern")
    node = next(n for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef) and n.name == "profile")
    text = ast.get_source_segment(raw.decode(), node)
    changes = (
        ("worker = spawn(held, api, capture, (), True, attach)",
         "worker = spawn(held, api, capture, FIXTURE_ARGUMENTS, True, attach)"),
        ("original = finish(api, worker, label)",
         "tail = tail_before_archive(api, sdk, worker, query, kernel, job, layouts)\n"
         "        original = finish(api, worker, label)"),
        ("api.budget.live_handles == 0 and not api.budget.retained",
         "api.budget.live_handles == 1 and not api.budget.retained"),
        ('"original_terminal": original}', '"original_terminal": original, "observed_tail": tail}'),
    )
    for old, new in changes:
        require(text.count(old) == 1, "FIXTURE_TAIL_TRANSFORM_SITE")
        text = text.replace(old, new, 1)
    env.update(HERE=HERE, FIXTURE_ARGUMENTS=arguments, tail_before_archive=tail_before_archive)
    exec(compile(text, str(p), "exec"), env)
    return env


def main():
    output = HERE / "job_tail.actual.json"
    require(not output.exists(), "FIXTURE_OUTPUT_ALREADY_PRESENT")
    v662 = V662 / "python_console_pair.actual.json"
    prior = json.loads(frozen(v662, "6c85f8261661dc2e351403465f2bd52776e2a122604d5e7be3b14ff527845943"))
    arguments = tuple(prior["fixture_command_args"])
    target_ref = prior["interpreter_pairs"]["py314"]["source"]
    target = Path(target_ref["path"])
    require(target == Path(r"C:\Program Files\Python314\python.exe"), "FIXTURE_PYTHON_PATH")
    v660 = V660 / "subsystem_pair.actual.json"
    prior660 = json.loads(frozen(v660, "54f250b4c90ae5074c4b151ca7df6eff2fa6186182f2321f009a9a4bcbbab968"))
    fixture = configure_job_fixture(prior660, arguments)
    v657 = V657 / "live_r5_job.actual.json"
    prior657 = json.loads(frozen(v657, "91a5142d649c5b356d87fa102e302446cda73b87176a6227c8315eeb33422e2c"))
    former = load(Path(prior657["harness"]["path"]), prior657["harness"]["sha256"], "_v663_launcher")
    v659 = V659 / "job_roster.actual.json"
    roster = json.loads(frozen(v659, "60fd7f67deb9c022a20753669899633dc1655ac16fdc63459c3f22e08a6b6b71"))
    query, layouts = fixture["roster_functions"](roster)

    helper = BASE / "G2_V637_NATIVE_CONTROL_PIPE_READ_ACCESS_V1" / "probe.py"
    h = load(helper, "3ce1c9dc000a74fb8ea2f5940623e4c13deff6b70eb9ecd91cb71d64269bbf60", "_v663_sdk")
    sdk, sdk_ref = h["actual_sdk"]()
    limits = sdk.default_limits()
    limits["R1"]["process_starts"] = 2
    api = sdk.Win32(sdk.new_budget(limits))
    host = N(value=api.GetCurrentProcess())
    token = api.token(host)
    require(token["type"] == 1 and token["elevated"] == 0 and api.fingerprint(host)["in_job"],
            "FIXTURE_ORDINARY_EXISTING_JOB")
    v662_source = prior["harness"]
    reused = load(Path(v662_source["path"]), v662_source["sha256"], "_v663_source_read")
    kernel = former["kernel_calls"]()
    with api.open(target, 0x80020080, share=1) as handle:
        facts = api.identity(handle, target)
        require(facts["identity"] == target_ref["identity"] and facts["bytes"] == target_ref["bytes"]
                and reused["body_on_handle"](api, handle, facts["bytes"]) == target_ref["sha256"],
                "FIXTURE_PYTHON_SOURCE_CHANGED")
        configuration = (sdk, api, former, kernel, query, layouts, target)
        normal = fixture["profile"](*configuration, "create_no_window")
        create = sdk.Win32.create_process
        require(create.__globals__["CREATE_NO_WINDOW"] == 0x08000000, "FIXTURE_CREATE_FLAG_CHANGED")
        detach = FunctionType(create.__code__, {**create.__globals__, "CREATE_NO_WINDOW": 8}, create.__name__)
        detach.__kwdefaults__ = create.__kwdefaults__

        def create_detached(image, argv, inherited, stdin, stdout, stderr, *, appcontainer):
            require(image == target and argv == arguments and not appcontainer, "FIXTURE_PYTHON_ONLY")
            return detach(api, image, argv, inherited, stdin, stdout, stderr, appcontainer=False)

        api.create_process = create_detached
        try:
            detached = fixture["profile"](*configuration, "detached_process")
        finally:
            del api.create_process
        api.source_end_identity(handle, facts)
    require(api.budget.live_handles == 0 and not api.budget.retained, "FIXTURE_HANDLE_CLOSURE")
    proof = {"schema": "g2-v663-job-tail-before-archive-control/1", "state": "ORIGINAL_EXIT_EOF_AND_JOB_TAIL_TIME_SEPARATELY_OBSERVED",
             "V662": ref(v662), "scope": ref(HERE / "SCOPE.md"), "harness": ref(Path(__file__)),
             "SDK": sdk_ref, "interpreter": target_ref, "create_no_window": normal, "detached_process": detached,
             "tail_observation_cap_ms": 250, "tail_poll_count_cap": 128, "meter_before_report": api.budget.snapshot(),
             "foreign_process_queries": 0, "formal_R8_approved": None, "protected_writes": 0,
             "formal_native_starts": 0, "formal_native_remaining": 1, "qualified_for_dispatch": False}
    raw = (json.dumps(proof, ensure_ascii=False, indent=2) + "\n").encode()
    with output.open("xb") as stream:
        require(stream.write(raw) == len(raw), "FIXTURE_SHORT_RECEIPT")
    print(json.dumps(ref(output), ensure_ascii=False))


if __name__ == "__main__":
    main()
