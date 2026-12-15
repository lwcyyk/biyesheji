"""Single frozen-input adapter. Static maintenance only; execution needs a new grant.

This file implements call/IO bindings, never model semantics or a supervisor.
Runtime support is deliberately Linux CPython 3.12.3 only. External root/PID1
qualification and a fresh, PID-bound execution authorization are prerequisites.
Source functions are compiled from their original, hash-locked AST definitions;
business modules, guard and the old batch driver are never imported or patched.
"""
import argparse
import ast
import copy
import functools
import hashlib
import itertools
import json
import os
from pathlib import Path
import stat
import sys
import time
from collections import Counter, deque
from types import SimpleNamespace

QUALIFICATION = "EXPLORATORY_NOT_FORMAL_ONLY_QUALIFIED"
PROJECT = Path("/mnt/d/毕业设计/research_main_innovation/decentralized_credential_lifecycle")
STAGE = PROJECT / "DCL-R6-FAST-EXEC-02"
SOURCE = Path("/mnt/d/毕业设计/DCL-R6-isolated-verification/ra01/src")
INPUTS = PROJECT / "DCL-R6-FO-InputBound/inputs"
AUTHORITY = Path("/run/dcl-fo-exploratory")
PYTHON_SHA256 = "e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f"
MEMORY_BYTES = 512 * 1024 * 1024
STREAM_BYTES = 8 * 1024 * 1024
WORK_BYTES = 32 * 1024 * 1024
FD_MAX = 32
RUNS = {"f1-smoke": "fast02-f1-smoke-01", "f4-cost1": "fast02-f4-cost1-01"}
INPUT_PINS = {
    "f1-smoke": ("F1/SMOKE_UNKNOWN.json", 252,
                 "6a3e2477c1ef971c3a5be12f97c0a222dd2f9abf1527d19a6bade27bb4809181"),
    "f4-cost1": ("F4/COST1.json", 3362,
                 "4937e61aefcd8522991fee5c2487d8011850795158b56b5078d392810b33488c"),
}
SOURCE_PINS = {
    "f1_model.py": "5669c8486d00f56085ef1a69ad7b40c3fc328bd41ae1a8424f1cd68018911d35",
    "f1_check.py": "1ed89b7da8a03593d49cd91c409e161eb8a118584d8e066423feefbaf6e21645",
    "f4_dp.py": "a07194f1dbec98efc2932186777f5bdb084012e3d8b5784d9b3c27b6ecbb50c5",
    "f4_reference.py": "9d1fcbc5752bfe7c6cd0308fb06a838174834dfe0b2f23a75c352418c3047e2b",
    "compare.py": "3848301c699b5a25a284e5747bb37d38d61ddb144cf49e0506e3ea82a5b7244f",
    "run_batch.py": "c88fc3b07e6feddf5d2aa96adf3b3b63fc3f6f9897d585f42d6882a5279a63e7",
    "guard.py": "30a8443ded71e02325362f16eb2cc3547153f34426a7975dd9e9762b42fbc099",
}
FUNCTIONS = {
    "f1_model.py": ("canonical", "root", "business", "initial", "heads", "children", "commit", "successors"),
    "f1_check.py": ("violations", "run"),
    "f4_dp.py": ("validate", "decide"),
    "f4_reference.py": ("input_problem", "interpret", "solve"),
    "compare.py": ("check_case",),
}


class EntryBlocked(RuntimeError):
    pass


def require(condition, reason):
    if not condition:
        raise EntryBlocked(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read_regular(path, root_owned=False, limit=1024 * 1024):
    """No symlink components; bounded read; authority paths stay root-controlled."""
    path = Path(path)
    require(path.is_absolute() and ".." not in path.parts, "ABSOLUTE_PATH_REQUIRED")
    fd = os.open("/", os.O_RDONLY | os.O_DIRECTORY)
    try:
        for part in path.parts[1:-1]:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = child
            info = os.fstat(fd)
            require(not root_owned or (info.st_uid == 0 and not info.st_mode & 0o022), "UNTRUSTED_AUTHORITY_DIRECTORY")
        file_fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=fd)
        try:
            info = os.fstat(file_fd)
            require(stat.S_ISREG(info.st_mode) and info.st_size <= limit, "REGULAR_BOUNDED_FILE_REQUIRED")
            require(not root_owned or (info.st_uid == 0 and not info.st_mode & 0o022), "UNTRUSTED_AUTHORITY_FILE")
            with os.fdopen(file_fd, "rb", closefd=False) as stream:
                raw = stream.read(limit + 1)
            require(len(raw) == info.st_size, "SOURCE_OR_RECORD_CHANGED_DURING_READ")
            return raw
        finally:
            os.close(file_fd)
    finally:
        os.close(fd)


def typed_input(mode, value):
    """Validate representation types; frozen validators retain semantic authority."""
    if mode == "f1-smoke":
        expected = {"mutant": "none", "params": {"abort": False, "allow_business": False,
                    "children": {"O": ["C"]}, "configs": ["O", "C"], "empty": False,
                    "limit": 1, "recovery": False}}
        require(value == expected, "F1_RECIPE_IDENTITY")
        require(type(value) is dict and type(value["mutant"]) is str and type(value["params"]) is dict, "F1_CONTAINER_TYPES")
        p = value["params"]
        require(type(p["limit"]) is int and all(type(p[k]) is bool for k in ("abort", "allow_business", "empty", "recovery")), "F1_PARAMETER_TYPES")
        require(type(p["configs"]) is list and all(type(x) is str for x in p["configs"]), "F1_CONFIG_TYPES")
        require(type(p["children"]) is dict and all(type(k) is str and type(v) is list and all(type(x) is str for x in v) for k, v in p["children"].items()), "F1_CHILD_TYPES")
        return
    require(type(value) is dict and set(value) == {"id", "actions", "observations", "initial", "states"} and value["id"] == "COST1", "F4_MODEL_IDENTITY")
    for key in ("actions", "observations"):
        require(type(value[key]) is list and all(type(x) is str for x in value[key]), "F4_SYMBOL_TYPES")
    require(type(value["initial"]) is list and type(value["states"]) is dict, "F4_CONTAINER_TYPES")
    for row in value["initial"]:
        require(type(row) is dict and set(row) == {"world", "state", "cost"}, "F4_INITIAL_FIELDS")
        require(type(row["world"]) is int and type(row["cost"]) is int and type(row["state"]) is str, "F4_INITIAL_TYPES")
    for name, row in value["states"].items():
        require(type(name) is str and type(row) is dict and set(row) == {"actions", "goal", "mode", "obligations", "phase", "post_inv", "quota_mode", "safe"}, "F4_STATE_FIELDS")
        require(all(type(row[k]) is bool for k in ("goal", "post_inv", "safe")) and all(type(row[k]) is int for k in ("mode", "quota_mode")), "F4_STATE_SCALARS")
        require(type(row["phase"]) is str and type(row["obligations"]) is list and all(type(x) is str for x in row["obligations"]) and type(row["actions"]) is dict, "F4_STATE_TYPES")
        for action, edges in row["actions"].items():
            require(type(action) is str and type(edges) is dict and set(edges) == {"enabled", "segments"} and type(edges["enabled"]) is bool and type(edges["segments"]) is list, "F4_ACTION_TYPES")
            for edge in edges["segments"]:
                require(type(edge) is dict and set(edge) == {"to", "obs", "steps"} and type(edge["to"]) is str and type(edge["obs"]) is str and type(edge["steps"]) is list, "F4_EDGE_TYPES")
                require(all(type(x) is dict and set(x) == {"cost", "safe"} and type(x["cost"]) is int and type(x["safe"]) is bool for x in edge["steps"]), "F4_STEP_TYPES")


def external_admission(mode, run_id):
    """Check a separately qualified root provider; establish no limits ourselves."""
    require(sys.platform == "linux" and tuple(sys.version_info[:3]) == (3, 12, 3), "LOCKED_LINUX_RUNTIME_REQUIRED")
    require(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode, "ISOLATED_I_S_B_REQUIRED")
    require(os.geteuid() != 0 and os.getppid() == 1, "UNPRIVILEGED_PID1_MANAGED_WORKER_REQUIRED")
    require(Path(__file__).absolute() == STAGE / "src/exploratory_entry.py", "ENTRY_PATH_IDENTITY")
    expected_argv = ["/usr/bin/python3.12", "-I", "-S", "-B", str(STAGE / "src/exploratory_entry.py"),
                     "--mode", mode, "--run-id", run_id]
    actual_argv = Path("/proc/self/cmdline").read_bytes().rstrip(b"\0").split(b"\0")
    require(actual_argv == [x.encode("utf-8") for x in expected_argv], "KERNEL_ARGV_BINDING")
    require(Path(sys.executable).resolve() == Path("/usr/bin/python3.12") and sha(read_regular(Path(sys.executable).resolve(), limit=32 * 1024 * 1024)) == PYTHON_SHA256, "RUNTIME_HASH_IDENTITY")
    provider_raw = read_regular(AUTHORITY / "provider.json", True)
    provider = json.loads(provider_raw)
    require(provider["schema"] == "FAST02-EXTERNAL-QUALIFICATION/1" and provider["status"] == "QUALIFIED_FOR_EXPLORATORY" and provider["scope"] == QUALIFICATION, "EXTERNAL_QUALIFICATION_REQUIRED")
    proof = read_regular(AUTHORITY / "qualification_evidence.json", True)
    require(sha(proof) == provider["evidence_sha256"], "QUALIFICATION_EVIDENCE_BINDING")
    authorization_raw = read_regular(AUTHORITY / "execution_authorization.json", True)
    authorization = json.loads(authorization_raw)
    require(authorization["schema"] == "FAST02-USER-EXECUTION-AUTHORIZATION/1" and authorization["status"] == "EXPLICIT_USER_EXECUTION_APPROVED", "FUTURE_USER_EXECUTION_APPROVAL_REQUIRED")
    require(authorization["scope"] == "FAST_EXEC_03_TWO_EXPLORATORY_SMOKES" and authorization["max_instances"] == 2 and authorization["runs"] == RUNS, "NEW_EXPLICIT_EXECUTION_GRANT_REQUIRED")
    require(authorization["provider_sha256"] == sha(provider_raw) and authorization["entry_sha256"] == sha(read_regular(Path(__file__))), "AUTHORIZATION_CODE_AND_PROVIDER_BINDING")
    require(authorization["allow_f4_existing_reference"] is True and authorization["allow_mutants"] is False and authorization["allow_f1_replay"] is False, "EXECUTION_SUBSCOPE")
    user_evidence = read_regular(AUTHORITY / "user_execution_evidence.txt", True)
    require(sha(user_evidence) == authorization["user_evidence_sha256"], "USER_EXECUTION_EVIDENCE_BINDING")
    admission_raw = read_regular(AUTHORITY / run_id / "admission.json", True)
    admission = json.loads(admission_raw)
    boot = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
    require(provider["boot_id"] == boot, "CURRENT_BOOT_PROVIDER_QUALIFICATION")
    proc = Path("/proc/self/stat").read_text()
    start_ticks = int(proc[proc.rfind(")") + 2:].split()[19])
    require(admission["schema"] == "FAST02-EXPLORATORY-ADMISSION/1" and admission["mode"] == mode and admission["run_id"] == run_id, "RUN_IDENTITY")
    require(admission["authorization_sha256"] == sha(authorization_raw) and admission["provider_sha256"] == sha(provider_raw), "RUN_AUTHORITY_BINDING")
    require(admission["argv_sha256"] == sha(json.dumps(expected_argv, separators=(",", ":")).encode("utf-8")), "ROOT_ARGV_BINDING")
    require(admission["worker"] == {"pid": os.getpid(), "uid": os.geteuid(), "start_ticks": start_ticks, "boot_id": boot}, "PID_START_BOOT_BINDING")
    require(admission["input_sha256"] == INPUT_PINS[mode][2] and admission["source_sha256"] == SOURCE_PINS, "RUN_FROZEN_ARTIFACT_BINDING")
    require(provider["enforcer"] == "systemd-cgroup-v2-rlimit-private-tmpfs" and provider["kill_mode"] == "control-group" and provider["external_wait_and_export"] is True, "EXTERNAL_STOP_REAP_AND_EXPORT_REQUIRED")
    require(provider["no_retry"] is True and provider["one_shot_root_launch_registry"] is True and provider["readonly_history"] is True, "EXTERNAL_ISOLATION_AND_ONESHOT_REQUIRED")
    now = time.clock_gettime(time.CLOCK_BOOTTIME)
    require(type(admission["start_boottime"]) in (int, float) and type(admission["deadline_boottime"]) in (int, float), "WALL_CLOCK_TYPES")
    require(admission["start_boottime"] <= now < admission["deadline_boottime"] <= admission["start_boottime"] + 60, "EXTERNAL_WALL_DEADLINE")
    require(type(provider["runtime_max_usec"]) is int and 0 < provider["runtime_max_usec"] <= 60000000 and provider["timeout_stop_usec"] == 0 and provider["kill_signal"] == "SIGKILL", "EXTERNAL_WALL_KILL_POLICY")
    import resource
    for key, cap in ((resource.RLIMIT_AS, MEMORY_BYTES), (resource.RLIMIT_CPU, 60),
                     (resource.RLIMIT_NOFILE, FD_MAX), (resource.RLIMIT_FSIZE, STREAM_BYTES),
                     (resource.RLIMIT_NPROC, 1), (resource.RLIMIT_CORE, 0)):
        soft, hard = resource.getrlimit(key)
        require(0 <= soft <= hard <= cap, "KERNEL_RLIMIT_REQUIRED:" + str(key))
    cgroup_rows = Path("/proc/self/cgroup").read_text().splitlines()
    require(len(cgroup_rows) == 1 and cgroup_rows[0].startswith("0::/"), "CGROUP_V2_REQUIRED")
    relative = cgroup_rows[0][3:]
    require(".." not in Path(relative).parts and relative != "/", "DEDICATED_CGROUP_REQUIRED")
    cg = Path("/sys/fs/cgroup") / relative.lstrip("/")
    ci = cg.stat()
    require(admission["cgroup"] == {"path": relative, "device": ci.st_dev, "inode": ci.st_ino}, "CGROUP_IDENTITY")
    require(int((cg / "memory.max").read_text()) <= MEMORY_BYTES and int((cg / "memory.swap.max").read_text()) == 0, "CGROUP_MEMORY_LIMIT")
    require(int((cg / "memory.oom.group").read_text()) == 1 and int((cg / "pids.max").read_text()) == 1, "CGROUP_TREE_LIMIT")
    require((cg / "cgroup.procs").read_text().split() == [str(os.getpid())] and (cg / "cgroup.threads").read_text().split() == [str(os.getpid())], "SINGLE_WORKER_REQUIRED")
    quota, period = map(int, (cg / "cpu.max").read_text().split())
    require(0 < quota <= period and int((cg / "cpu.max.burst").read_text()) == 0, "CGROUP_CPU_LIMIT")
    status = dict(x.split(":", 1) for x in Path("/proc/self/status").read_text().splitlines() if ":" in x)
    require(status["NoNewPrivs"].strip() == "1" and int(status["CapEff"].strip(), 16) == 0 and int(status["CapPrm"].strip(), 16) == 0, "UNPRIVILEGED_NO_NEW_PRIVS_REQUIRED")
    work = STAGE / "runs" / run_id
    require(work.resolve() == work and admission["work_dir"] == str(work), "ISOLATED_WORK_PATH")
    mounts = [line.split() for line in Path("/proc/self/mountinfo").read_text().splitlines()]
    work_mounts = [x for x in mounts if x[4] == str(work)]
    require(len(work_mounts) == 1 and work_mounts[0][work_mounts[0].index("-") + 1] == "tmpfs", "BOUNDED_PRIVATE_TMPFS_REQUIRED")
    require(all("ro" in x[5].split(",") for x in mounts if x[4] != str(work)), "ALL_OTHER_MOUNTS_READONLY_REQUIRED")
    fs = os.statvfs(work)
    require(0 < fs.f_blocks * fs.f_frsize <= WORK_BYTES and 0 < fs.f_files <= 64, "AGGREGATE_BYTE_AND_INODE_LIMIT")
    require(work.stat().st_uid == os.geteuid() and stat.S_IMODE(work.stat().st_mode) == 0o700, "PRIVATE_WORK_OWNER")
    require(set(os.listdir(work)) == {"stdout.raw", "stderr.raw"}, "FRESH_WORK_DIRECTORY_REQUIRED")
    for descriptor, filename in ((1, "stdout.raw"), (2, "stderr.raw")):
        info = os.fstat(descriptor)
        target = (work / filename).lstat()
        require(stat.S_ISREG(info.st_mode) and not stat.S_ISLNK(target.st_mode) and info.st_nlink == 1 and info.st_size == 0, "FRESH_RAW_STREAM_REQUIRED")
        require((info.st_dev, info.st_ino) == (target.st_dev, target.st_ino) and info.st_uid == os.geteuid(), "RAW_STREAM_FD_BINDING")
    require(stat.S_ISCHR(os.fstat(0).st_mode) and os.fstat(0).st_rdev == os.stat("/dev/null").st_rdev, "NULL_STDIN_REQUIRED")
    return work, {"provider_sha256": sha(provider_raw), "authorization_sha256": sha(authorization_raw),
                  "admission_sha256": sha(admission_raw), "worker": admission["worker"],
                  "deadline_boottime": admission["deadline_boottime"], "kernel_limits_checked": True}


def load_functions(filename, raw, bindings):
    """Reuse whole original definitions. Do not execute source module initializers."""
    tree = ast.parse(raw.decode("utf-8-sig"), filename=str(SOURCE / filename))
    names = FUNCTIONS[filename]
    definitions = [node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name in names]
    require(tuple(node.name for node in definitions) == names and all(not node.decorator_list for node in definitions), "FUNCTION_IDENTITY")
    require(not any(isinstance(node, (ast.Import, ast.ImportFrom)) for definition in definitions for node in ast.walk(definition)), "FUNCTION_IMPORT_SIDE_EFFECT")
    namespace = {"__builtins__": __builtins__, **bindings}
    exec(compile(ast.Module(body=definitions, type_ignores=[]), str(SOURCE / filename), "exec"), namespace)
    return SimpleNamespace(**{name: namespace[name] for name in names})


def write_once(directory_fd, name, raw):
    require(name in {".started", "input.json", "result.json", "f4_comparison.json"}, "OUTPUT_NAME_WHITELIST")
    descriptor = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=directory_fd)
    try:
        with os.fdopen(descriptor, "wb", closefd=False) as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(descriptor)
    finally:
        os.close(descriptor)


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode("utf-8")


def dispatch_one(mode, work, fd, payload, input_raw, frozen, identity):
    """One top-level model instance. Counter callbacks are untrusted diagnostics."""
    callbacks = Counter()
    budget = SimpleNamespace(visit=functools.partial(callbacks.update, ("visit",)))
    if mode == "f1-smoke":
        model = load_functions("f1_model.py", frozen["f1_model.py"], {"copy": copy, "json": json, "hashlib": hashlib})
        checker = load_functions("f1_check.py", frozen["f1_check.py"], {"M": model, "copy": copy, "deque": deque, "Counter": Counter})
        engine_result = checker.run(payload["params"], payload["mutant"], budget, soft_limit=12000)
    else:
        dp = load_functions("f4_dp.py", frozen["f4_dp.py"], {"json": json, "lru_cache": functools.lru_cache})
        ref = load_functions("f4_reference.py", frozen["f4_reference.py"], {"product": itertools.product, "deque": deque, "json": json, "hashlib": hashlib})

        def with_validation_visits(original):
            # Original run_batch.py:15-20 administrative precharge, no model change.
            def charged(model, *args, **kwargs):
                for _ in model["states"]:
                    budget.visit()
                return original(model, *args, **kwargs)
            return charged

        dp.decide = with_validation_visits(dp.decide)
        ref.solve = with_validation_visits(ref.solve)

        def save_input(value):
            require(value == payload and type(value) is dict and value["id"] == "COST1", "F4_INPUT_BINDING")
            return {"file": "input.json", "sha256": sha(input_raw)}

        def write_comparison(path, report):
            require(path == work / "F4/COST1.json", "F4_OUTPUT_BINDING")
            write_once(fd, "f4_comparison.json", encode({"qualification": QUALIFICATION,
                       "formal_grants": [], "engine_report_unqualified": report}))

        comparison = load_functions("compare.py", frozen["compare.py"], {"DP": dp, "REF": ref,
                         "save_input": save_input, "write": write_comparison, "REPORT_ROOT": work})
        engine_result = comparison.check_case(payload, budget)
    original_status = engine_result.get("status")
    if original_status == "PASS_BOUNDED":
        status, code = "EXPLORATORY_EXECUTED", 0
    elif original_status in ("COUNTEREXAMPLE_FOUND", "MODEL_ERROR"):
        status, code = "EXPLORATORY_COUNTEREXAMPLE", 10
    else:
        status, code = "EXPLORATORY_INCONCLUSIVE", 124
    return {"qualification": QUALIFICATION, "status": status, "model_result_match": original_status == "PASS_BOUNDED",
            "formal_grants": [], "mode": mode, "input_sha256": sha(input_raw), "source_sha256": SOURCE_PINS,
            "external_admission": identity, "engine_result_unqualified": engine_result,
            "diagnostic_visit_callbacks": callbacks["visit"], "trusted_visit_count": None,
            "visit_scope": "In-process callbacks including frozen validation precharge; no trusted/durable meter claim.",
            "external_exit_and_evidence_verdict": "PENDING_EXTERNAL_WAIT_AND_EXPORT"}, code


def main(argv=None):
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--mode", choices=tuple(RUNS), required=True)
    parser.add_argument("--run-id", choices=tuple(RUNS.values()), required=True)
    args = parser.parse_args(argv)
    require(args.run_id == RUNS[args.mode], "MODE_RUN_PAIR")
    try:
        work, identity = external_admission(args.mode, args.run_id)
        frozen = {name: read_regular(SOURCE / name) for name in SOURCE_PINS}
        require(all(sha(raw) == SOURCE_PINS[name] for name, raw in frozen.items()), "SOURCE_HASH_MISMATCH")
        relative, size, expected = INPUT_PINS[args.mode]
        raw = read_regular(INPUTS / relative)
        require(len(raw) == size and sha(raw) == expected, "INPUT_HASH_MISMATCH")
        payload = json.loads(raw)
        typed_input(args.mode, payload)
    except EntryBlocked:
        raise
    except Exception as error:
        raise EntryBlocked("PREENTRY:" + type(error).__name__ + ":" + str(error)[:192]) from error
    fd = os.open(work, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        write_once(fd, ".started", encode({"qualification": QUALIFICATION, "mode": args.mode, "worker": identity["worker"]}))
        write_once(fd, "input.json", raw)
        started = time.perf_counter()
        result, code = dispatch_one(args.mode, work, fd, payload, raw, frozen, identity)
        result["observed_adapter_model_section_seconds"] = time.perf_counter() - started
        result["real_peak_memory"] = None
        write_once(fd, "result.json", encode(result))
        print(json.dumps({"qualification": QUALIFICATION, "status": result["status"], "mode": args.mode}), flush=True)
        return code
    finally:
        os.close(fd)


if __name__ == "__main__":
    try:
        exit_code = main()
    except EntryBlocked as error:
        print("EXPLORATORY_PREFLIGHT_BLOCKED:" + str(error)[:256], file=sys.stderr)
        exit_code = 125
    except Exception as error:
        print("EXPLORATORY_INCONCLUSIVE:" + type(error).__name__ + ":" + str(error)[:256], file=sys.stderr)
        exit_code = 124
    sys.exit(exit_code)
