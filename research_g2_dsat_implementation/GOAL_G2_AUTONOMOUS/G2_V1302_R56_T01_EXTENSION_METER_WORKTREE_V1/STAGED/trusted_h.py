"""R56 trusted H: static implementation, no import-time execution or imports.

ROOT must independently approve and contain H before Python initialization.
All eight resource approvals are currently null. This source grants no run.
H supervises the R55 launcher L and its worker W, never the original 28 suite.
"""

PROJECT = r"D:\毕业设计\auth-lifecycle"
R56_ROOT = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V1302"
ROOT_PROVIDER_PATH = R56_ROOT + r"\root_provider.py"
DIRECT_LOADER = R56_ROOT + r"\direct_loader.py"
DIRECT_COMPONENT_PATHS = frozenset(R56_ROOT + '\\' + leaf for leaf in ('direct_loader.py', 'g2_platform_abi.cp312-win_amd64.pyd', 'r56_direct_memory.py', 'r56_descriptor.py', 'file_facade.py', 'process_facade.py', 'r56_native_direct.py', 'h_bootstrap_direct.py', 'root_bootstrap_direct.py', 'directory_recovery.py', 'file_bridge_v2.py', 'direct_sdk.py', 'driver_import_guard.py')) | frozenset(R56_ROOT + '\\' + leaf for leaf in ('serial_image_consumer.py', 'shared_runtime_catalogue.py', 'shared_runtime_startup.py')) | {R56_ROOT + '\\descendant_startup.py'} | frozenset(R56_ROOT + '\\' + leaf for leaf in ('dual_origin_grant.py', 'authenticated_serial_resolver.py'))
PROTECTION_SDK = r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py"

BASE = r"D:\毕业设计\research_g2_dsat_implementation"
SELF = R56_ROOT + r"\trusted_h.py"
VALIDATOR = R56_ROOT + r"\targeted_validator.py"
DRIVER = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PROJECT_INPUTS_V1\tests\test_dsat_runner_poison_classification.py"
RUNNER = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PROJECT_INPUTS_V1\scripts\run_dsat_current_build_regressions.py"
SUPERVISOR = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PROJECT_INPUTS_V1\scripts\run_dsat_poison28_supervisor.py"
PYTHON = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe"
HOST_OUTPUT = BASE + r"\2026-11-17_r54\host_runs\local_main_001"
INNER_OUTPUT = BASE + r"\2026-11-17_r52\verification_runs\main_fault_001"
VALIDATOR_SHA = '304849024befb605fc63fc43d188c191faaa7fbe54d05004cc93ee2c4927f247'
OLD_VALIDATOR_SHA = "1ddb3a34cc845950ed1dfc481039bad25c439af9a7706ffdd5d8daa60ada3a45"
DRIVER_SHA = "d578403369d3e65e8b0dec0748975f14cac9815cb4a80c856097fba269fbb238"
RUNNER_SHA = "245a35d4786fdf4e43b532d11a70a9db1b9be1d5d81d1f6a3f78e1ecfd96646f"
SUPERVISOR_SHA = "2bb2c5daeca2b668f756978aa93f1d1cccad909a40c79e3836677a266bbc2777"
PYTHON_SHA = "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
R55_LOCK = BASE + r"\2026-11-17_r55\R55_FINAL_SOURCE_LOCK.json"
R55_LOCK_SHA = "8d70c8cf93d10d0c1b814c32211c8620735ae6e9c4bd9b8abc5c86b06ec114e1"
R54_LOCK = BASE + r"\2026-11-17_r54\SOURCE_LOCK.json"
R54_LOCK_SHA = "b4f61ca8843e0e9c335e0ea574d287e5455ceb91b0c5635b8b5b0ac44d41e50f"
SELECTOR = "R52-14x20"
EXPECTED_VARIANTS = (
    "R52-MF-T01/BASE", "R52-MF-T02/BASE", "R52-MF-T03/PRE_STORE", "R52-MF-T03/POST_STORE",
    "R52-MF-T04/BASE", "R52-MF-T05/PRE_STORE", "R52-MF-T05/POST_STORE", "R52-MF-T06/BASE",
    "R52-MF-T07/BASE", "R52-MF-T08/BASE", "R52-MF-T09/BASE",
    "R52-MF-T10/SYSTEM_EXIT_0", "R52-MF-T10/SYSTEM_EXIT_17", "R52-MF-T10/KEYBOARD_INTERRUPT",
    "R52-MF-T11/SYSTEM_EXIT_0", "R52-MF-T11/SYSTEM_EXIT_17", "R52-MF-T11/KEYBOARD_INTERRUPT",
    "R52-MF-T12/BASE", "R52-MF-T13/BASE", "R52-MF-T14/BASE",
)
RESOURCE_NAMES = (
    "fault injection/clock-transition arms total",
    "metadata/read/write/flush/fsync/open/close call ceilings",
    "lock objects and in-memory fixture/stream counts",
    "maximum newly created directories",
    "whole interpreter RSS/working-set budget and enforcement",
    "actual total cumulative payload write-byte ceiling",
    "complete normal/failure evidence demand within each artifact cap",
    "120s external supervision/abort/cleanup contract",
)
RESOURCE_FIELDS = (
    ("host_control_events", "host_clock_queries"),
    ("host_io_calls", "host_read_bytes", "host_native_calls", "host_polls", "joint_explicit_calls"),
    ("host_handles", "outer_job_count", "tree_processes", "attribute_bytes", "pipe_buffer_bytes"),
    ("host_directories", "joint_directories"),
    ("host_peak_working_set_bytes", "tree_working_set_bytes", "process_commit_bytes", "tree_commit_bytes"),
    ("host_payload_bytes", "joint_payload_bytes"),
    ("per_record_bytes", "witness_bytes", "failure_reserve_bytes", "artifact_caps"),
    ("work_seconds", "read_seconds", "hard_seconds", "poll_ms", "automatic_reruns", "approved_runs"),
)
HOST_FILES = ("HOST_GUARD.json", "LOCAL_POLICY.json", "LOCAL_APPROVAL.json", "H_WITNESS.jsonl",
              "H_STDOUT.raw", "H_STDERR.raw", "H_RECEIPT.json")


# The isolated candidate requires a separately qualified component loader.
_DIRECT_COMPONENTS = None

class AdmissionError(RuntimeError):
    pass


def require(condition, code):
    if not condition:
        raise AdmissionError(code)


def runtime():
    global argparse, ast, copy, ctypes, hashlib, json, os, Path, stat, subprocess, sys, time, traceback
    global IO_STATE
    import argparse, ast, copy, hashlib, json, os, stat, subprocess, sys, time, traceback
    from pathlib import Path
    IO_STATE = {"calls": _DIRECT_COMPONENTS["loader_charge"]["io"], "read_bytes": _DIRECT_COMPONENTS["loader_charge"]["read_bytes"], "bootstrap_native_calls": _DIRECT_COMPONENTS["loader_charge"]["win32"], "budget": None}
    ctypes = _DIRECT_COMPONENTS["native"].install(sys.modules[__name__], _DIRECT_COMPONENTS["backend"], "H")


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True,
                      allow_nan=False).encode("utf-8") + b"\n"


def io_call(operation, action, *args, **kwargs):
    IO_STATE["calls"] += 1
    require(IO_STATE["calls"] <= min(10000, IO_STATE.get("pending_io_limit", 10000)), "MAX_READ_CALLS_EXCEEDED")
    budget = IO_STATE["budget"]
    if budget is not None:
        budget.io_admit(operation)
        budget.take("io")
    return action(*args, **kwargs)


def safe_path(value, access="source", exists=True):
    text = os.fspath(value)
    require(isinstance(text, str) and text and "\x00" not in text, "PATH_TYPE")
    # R56 explicitly narrows H's boundary; the R55 implementation stays intact.
    require(not ("/" in text and "\\" in text), "MIXED_SEPARATORS_REJECTED")
    raw = text.replace("/", "\\")
    require(not raw.startswith("\\\\"), "UNC_DEVICE_REJECTED")
    drive, tail = os.path.splitdrive(raw)
    require(len(drive) == 2 and drive[1] == ":" and drive[0].lower() in "abcdefghijklmnopqrstuvwxyz"
            and tail.startswith("\\"), "ABSOLUTE_DRIVE_REQUIRED")
    parts = tail.split("\\")
    require(all(part != ".." for part in parts), "PATH_TRAVERSAL_REJECTED")
    for part in parts:
        if not part or part == ".":
            continue
        require(not part.endswith((".", " ")) and all(ord(c) >= 32 and c not in '<>:"|?*' for c in part),
                "AMBIGUOUS_PATH_REJECTED")
        stem = part.split(".", 1)[0].rstrip(" ").upper()
        require(stem not in ("CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$", "CLOCK$")
                and not (stem[:3] in ("COM", "LPT") and len(stem[3:]) == 1
                         and stem[3:] in "0123456789¹²³"), "DEVICE_COMPONENT_REJECTED")
    path = Path(os.path.normpath(raw))
    require(path.is_absolute() and access in ("control", "source", "host-output", "inner-output"), "PATH_CLASS")
    anchor = None
    if access == "control":
        ticket = Path(R56_ROOT) / "root-ticket.json"
        anchor = Path(R56_ROOT) if path == ticket else Path(BASE)
        require(path.is_relative_to(anchor) and path.suffix == ".json", "CONTROL_SCOPE")
    elif access == "host-output":
        anchor = Path(HOST_OUTPUT).parent
        require(path == anchor or path.is_relative_to(anchor), "HOST_OUTPUT_SCOPE")
    elif access == "inner-output":
        anchor = Path(INNER_OUTPUT)
        require(path.is_relative_to(anchor), "INNER_OUTPUT_SCOPE")
    else:
        if path.is_relative_to(Path(BASE)):
            anchor = Path(BASE)
        elif path.is_relative_to(Path(PYTHON).parent):
            anchor = Path(PYTHON).parent
        elif path.is_relative_to(Path(r"C:\Windows\System32")) and path.suffix.lower() == ".dll":
            anchor = Path(r"C:\Windows\System32")
        require(anchor is not None or str(path) in (SELF, VALIDATOR, DRIVER, RUNNER, SUPERVISOR, PYTHON, PROTECTION_SDK, ROOT_PROVIDER_PATH) or str(path) in DIRECT_COMPONENT_PATHS,
                "SOURCE_SCOPE")
    for item in reversed((path, *path.parents)):
        if not io_call("exists", item.exists):
            require(not exists and item in (path, path.parent), "MISSING_PATH")
            continue
        info = io_call("lstat", item.lstat)
        require(not stat.S_ISLNK(info.st_mode) and not(getattr(info, "st_file_attributes", 0) & 0x400),
                "REPARSE_REJECTED")
        if anchor is not None and item == anchor and str(item) != str(anchor):
            expected = io_call("lstat", anchor.lstat)
            require(stat.S_ISDIR(expected.st_mode) and not stat.S_ISLNK(expected.st_mode)
                    and not(getattr(expected, "st_file_attributes", 0) & 0x400)
                    and info.st_ino and expected.st_ino
                    and (info.st_dev, info.st_ino) == (expected.st_dev, expected.st_ino), "ROOT_ALIAS_UNKNOWN")
    return path


def bounded_read(value, maximum=2097152, access="source"):
    require(type(maximum) is int and 0 <= maximum <= 33554432, "READ_SIZE_SCOPE")
    path = safe_path(value, access)
    before = io_call("stat", path.stat)
    remaining = min(33554432, IO_STATE.get("pending_read_limit", 33554432)) - IO_STATE["read_bytes"]
    if IO_STATE["budget"] is not None:
        remaining = min(remaining, IO_STATE["budget"].limits["read_bytes"] - IO_STATE["budget"].used["read_bytes"])
    require(stat.S_ISREG(before.st_mode) and 0 <= before.st_size <= maximum
            and before.st_size <= remaining, "MAX_READ_BYTES_EXCEEDED")
    require(IO_STATE["calls"] + 4 <= min(10000, IO_STATE.get("pending_io_limit", 10000)), "MAX_READ_CALLS_EXCEEDED")
    budget = IO_STATE["budget"]
    if budget is not None:
        require(budget.used["io"] + 4 <= budget.limits["io"], "RESOURCE_BUDGET_EXCEEDED")
        budget.io_admit("read.open")
    stream = io_call("read.open", path.open, "rb", buffering=0)
    try:
        requested = min(before.st_size + 1, remaining)
        IO_STATE["read_bytes"] += requested
        if budget is not None:
            budget.take("read_bytes", requested)
        data = io_call("read", stream.read, requested)
    finally:
        io_call("read.close", stream.close)
    require(IO_STATE["read_bytes"] <= 33554432, "MAX_READ_BYTES_EXCEEDED")
    after = io_call("stat", path.stat)
    require(len(data) == before.st_size and (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns)
            == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns), "SOURCE_IDENTITY_UNKNOWN")
    return data


def pinned(reference, access="source"):
    require(type(reference) is dict and {"path", "sha256", "bytes"} <= reference.keys(), "PIN_REQUIRED")
    require(type(reference["bytes"]) is int and 0 <= reference["bytes"] <= 33554432, "PIN_SIZE")
    data = bounded_read(reference["path"], reference["bytes"], access)
    require(len(data) == reference["bytes"] and hashlib.sha256(data).hexdigest() == reference["sha256"],
            "SOURCE_LOCK_MISMATCH")
    return data


def document(reference):
    return json.loads(pinned(reference, "control"))


def module_origins(certificate):
    files = {r["path"] for r in certificate["files"]}
    for module in tuple(sys.modules.values()):
        origin = getattr(module, "__file__", None)
        if origin and Path(origin).is_absolute():
            require(str(Path(origin)) in files or str(Path(origin)) == SELF, "RUNTIME_ORIGIN_UNKNOWN")
        cached = getattr(module, "__cached__", None)
        if cached and io_call("cache.exists", Path(cached).exists):
            require(str(Path(cached)) in files, "CACHE_ORIGIN_UNKNOWN")


def admit(master_path, root_path, root_sha):
    path = safe_path(master_path, "control")
    raw = bounded_read(path, access="control")
    master = json.loads(raw)
    require(master.get("schema") == "r56-trusted-H-master/1", "MASTER_SCHEMA")
    rows = master.get("resources", [])
    require(len(rows) == 8, "RESOURCE_LIMIT_NOT_APPROVED")
    for i, row in enumerate(rows):
        limit = row.get("approved_limit")
        require(row.get("resource_id") == "R" + str(i + 1) and row.get("original_name") == RESOURCE_NAMES[i]
                and row.get("approval_status") == "APPROVED" and type(limit) is dict
                and set(limit) == set(RESOURCE_FIELDS[i]), "RESOURCE_LIMIT_NOT_APPROVED")
        for name, value in limit.items():
            if name == "artifact_caps":
                require(type(value) is dict and set(value) == set(HOST_FILES)
                        and all(type(n) is int and n > 0 for n in value.values()), "RESOURCE_LIMIT_NOT_APPROVED")
            else:
                require(type(value) is int and (value > 0 or (name == "automatic_reruns" and value == 0)),
                        "RESOURCE_LIMIT_NOT_APPROVED")
    IO_STATE["pending_read_limit"] = min(33554432, rows[1]["approved_limit"]["host_read_bytes"])
    IO_STATE["pending_io_limit"] = min(10000, rows[1]["approved_limit"]["host_io_calls"])
    require(IO_STATE["read_bytes"] <= IO_STATE["pending_read_limit"]
            and IO_STATE["calls"] <= IO_STATE["pending_io_limit"], "BOOTSTRAP_RESOURCE_LIMIT")
    require(master.get("approved") is True and master.get("execution_authorized") is True,
            "EXECUTION_NOT_AUTHORIZED")
    body = {k: v for k, v in master.items() if k != "approval_record"}
    body_sha = hashlib.sha256(canonical(body)).hexdigest()
    approval = document(master["approval_record"])
    require(approval.get("approved") is True and approval.get("master_body_sha256") == body_sha
            and approval.get("action") == "RUN_ONE_R55_MAIN_SUITE_VIA_TRUSTED_H"
            and approval.get("max_launches") == 1, "MASTER_APPROVAL_BINDING")
    require(master.get("selector") == SELECTOR and master.get("variant_ids") == list(EXPECTED_VARIANTS)
            and master.get("max_launches") == 1 and master.get("automatic_reruns") == 0, "TEST_SCOPE")
    require(master.get("cwd") == PROJECT and os.getcwd() == PROJECT
            and master.get("host_output") == HOST_OUTPUT and master.get("inner_output") == INNER_OUTPUT,
            "OUTPUT_OR_CWD_SCOPE")
    require(os.name == "nt" and sys.executable == PYTHON and sys.flags.isolated and sys.flags.no_site
            and sys.dont_write_bytecode and sys.flags.utf8_mode, "ISOLATED_WINDOWS_REQUIRED")
    require(rows[7]["approved_limit"]["work_seconds"] == 90
            and rows[7]["approved_limit"]["read_seconds"] == 115
            and rows[7]["approved_limit"]["hard_seconds"] == 120
            and rows[7]["approved_limit"]["automatic_reruns"] == 0
            and rows[7]["approved_limit"]["approved_runs"] == 1, "NO_GRACE_OR_RERUN")
    require(rows[1]["approved_limit"]["host_io_calls"] <= 10000
            and rows[1]["approved_limit"]["host_read_bytes"] <= 33554432
            and rows[1]["approved_limit"]["joint_explicit_calls"] <= 10000
            and rows[5]["approved_limit"]["joint_payload_bytes"] <= 2097152, "FROZEN_GUARD_INCREASE")
    require(rows[2]["approved_limit"]["outer_job_count"] == 1
            and rows[2]["approved_limit"]["tree_processes"] == 2
            and rows[2]["approved_limit"]["host_handles"] <= 16
            and rows[3]["approved_limit"]["host_directories"] == 2, "HOST_OBJECT_SCOPE")
    sources = {r["path"]: r for r in master["sources"]}
    expected = {SELF: None, VALIDATOR: VALIDATOR_SHA, DRIVER: DRIVER_SHA, RUNNER: RUNNER_SHA,
                SUPERVISOR: SUPERVISOR_SHA, PYTHON: PYTHON_SHA}
    require(set(sources) == set(expected), "SOURCE_CATALOGUE")
    for name, digest in expected.items():
        data = pinned(sources[name])
        require(digest is None or hashlib.sha256(data).hexdigest() == digest, "SOURCE_ADMISSION_PENDING")
    for name, digest in ((R55_LOCK, R55_LOCK_SHA), (R54_LOCK, R54_LOCK_SHA)):
        lock_raw = bounded_read(name)
        require(hashlib.sha256(lock_raw).hexdigest() == digest, "HISTORICAL_LOCK_CHANGED")
        if name == R54_LOCK:
            archive = json.loads(lock_raw)
        del lock_raw
    matrix_ref = next(r for r in archive["delivery_files"]
                      if Path(r["path"]).name == "R54_EIGHT_RESOURCE_ADMISSION_MATRIX.json")
    matrix = document(matrix_ref)
    require(all(row.get("unit") == original["unit"] for row, original in zip(rows, matrix["rows"])),
            "RESOURCE_UNIT_CHANGED")
    runtime_certificate = document(master["runtime_certificate"])
    capacity = document(master["capacity_certificate"])
    require(runtime_certificate.get("approved") is True and runtime_certificate.get("closure_verified") is True
            and runtime_certificate.get("host_sha256") == sources[SELF]["sha256"], "SOURCE_ADMISSION_PENDING")
    require(capacity.get("approved") is True and capacity.get("host_sha256") == sources[SELF]["sha256"]
            and all(capacity.get(k) is True for k in ("normal_complete", "failure_complete", "receipt_complete",
                "P37_inverse_proved", "bootstrap_costs_bound", "tail_costs_bound", "pipe_acceptance_bound")),
            "ARTIFACT_CAPACITY_UNPROVEN")
    require(len(runtime_certificate["files"]) <= 4096
            and sum(r["bytes"] for r in runtime_certificate["files"]) <= 33554432, "SOURCE_CAPACITY_INCOMPATIBLE")
    shared = _DIRECT_COMPONENTS.get("shared_runtime_catalogue")
    if shared is None:
        for reference in runtime_certificate["files"]:
            pinned(reference)
        module_origins(runtime_certificate)
    root_raw = bounded_read(root_path, access="control")
    require(len(root_sha) == 64 and hashlib.sha256(root_raw).hexdigest() == root_sha, "ROOT_TICKET_HASH")
    ticket = json.loads(root_raw)
    require(ticket.get("approved") is True and ticket.get("scope") == "R56_TRUSTED_H_ONLY"
            and ticket.get("master_body_sha256") == body_sha and ticket.get("host_sha256") == sources[SELF]["sha256"]
            and ticket.get("ROOT_provider") == master.get("ROOT_provider"), "ROOT_ADMISSION_PENDING")
    require(all(ticket.get(k) is True for k in ("pre_H_origin_approved", "pre_H_clock_approved",
            "H_bootstrap_bound_proved", "H_containment_verified", "rss_guard_verified",
            "ROOT_tail_observation_approved", "clock_mapping_approved")), "ROOT_GUARANTEE_UNPROVEN")
    require(ticket["outer_deadline_monotonic"] == ticket["outer_start_monotonic"] + 120
            and ticket["outer_start_monotonic"] <= tick() < ticket["outer_deadline_monotonic"],
            "ROOT_MONOTONIC_EPOCH")
    require(master.get("late_binding_authorized") is True
            and master.get("late_binding_fields") == ["host_guard", "approval_record"], "DERIVATION_NOT_AUTHORIZED")
    inner = document(master["inner_template"])
    require(inner.get("schema") == "r53-local-main-execution/1" and inner.get("approved") is True
            and inner.get("execution_authorized") is True and inner.get("host_guard") is None
            and inner.get("approval_record") is None, "INNER_TEMPLATE_AUTHORITY")
    require(hashlib.sha256(canonical(inner)).hexdigest() == master["inner_template_body_sha256"],
            "INNER_TEMPLATE_BINDING")
    require(inner.get("variant_ids") == list(EXPECTED_VARIANTS) and inner.get("selector") == SELECTOR
            and inner.get("output_root") == INNER_OUTPUT and inner.get("cwd") == PROJECT
            and inner.get("max_launches") == 1 and inner.get("automatic_reruns") == 0, "INNER_SCOPE")
    inner_sources = {r["path"]: r for r in inner["sources"]}
    require(set(inner_sources) == set(expected) - {SELF}
            and inner_sources[VALIDATOR]["sha256"] == VALIDATOR_SHA, "INNER_R55_VERSION")
    require(master.get("sampling_requested") is False, "SAMPLING_NOT_AUTHORIZED")
    validate_inner_and_costs(master, inner, rows, capacity, expected, sources)
    if shared is not None:
        shared.read_catalogue("H", master["runtime_certificate"], runtime_certificate["files"], pinned)
        module_origins(runtime_certificate)
    master.update(_path=str(path), _sha=hashlib.sha256(raw).hexdigest(), _body_sha=body_sha,
                  _self_sha=sources[SELF]["sha256"], _ticket=ticket, _root_sha=root_sha,
                  _runtime=runtime_certificate, _capacity=capacity, _inner=inner)
    return master


def validate_inner_and_costs(master, inner, rows, capacity, expected, sources):
    for reference in inner["sources"]:
        require(reference == sources[reference["path"]], "INNER_SOURCE_BINDING")
    require(type(master.get("ROOT_provider")) is dict, "ROOT_PROVIDER_UNPROVEN")
    pinned(master["ROOT_provider"])
    require(len(inner.get("resources", [])) == 8, "INNER_RESOURCES")
    for index, row in enumerate(inner["resources"]):
        require(row.get("resource_id") == "R" + str(index + 1) and row.get("approval_status") == "APPROVED"
                and type(row.get("approved_maximum")) is dict and bool(row["approved_maximum"]),
                "RESOURCE_LIMIT_NOT_APPROVED")
    require(inner["resources"][7]["approved_maximum"] == {"work_seconds": 20, "read_seconds": 25,
            "hard_seconds": 30, "automatic_reruns": 0, "future_suite_runs": 1}, "INNER_DEADLINE")
    inner_runtime = document(inner["runtime_certificate"])
    inner_capacity = document(inner["capacity_certificate"])
    for certificate in (inner_runtime, inner_capacity):
        require(certificate.get("approved") is True and certificate.get("scope") == "R53_LOCAL_ONLY"
                and certificate.get("harness_sha256") == VALIDATOR_SHA, "INNER_CERTIFICATE_VERSION")
    require(inner_runtime.get("closure_verified") is True, "SOURCE_ADMISSION_PENDING")
    require(len(inner_runtime["files"]) <= 4096
            and sum(r["bytes"] for r in inner_runtime["files"]) <= 33554432,
            "INNER_SOURCE_CAPACITY_INCOMPATIBLE")
    require(all(inner_capacity.get(k) is True for k in ("complete_normal_and_failure_payload",
            "implicit_IO_and_import_costs", "parent_and_worker_RSS", "bootstrap_costs",
            "timeout_and_cleanup_costs")), "ARTIFACT_CAPACITY_UNPROVEN")
    caps = rows[6]["approved_limit"]["artifact_caps"]
    reserve = rows[6]["approved_limit"]["failure_reserve_bytes"]
    record_limit = rows[6]["approved_limit"]["per_record_bytes"]
    witness = rows[6]["approved_limit"]["witness_bytes"]
    require(caps["H_WITNESS.jsonl"] == witness and 0 < record_limit <= reserve <= witness
            and record_limit <= witness - reserve, "FAILURE_RESERVATION_UNPROVEN")
    require(capacity.get("artifact_caps") == caps, "HOST_ARTIFACT_BOUND_CHANGED")
    for row in rows:
        bound = capacity["resource_upper_bounds"][row["resource_id"]]
        require(set(bound) == set(row["approved_limit"]), "HOST_RESOURCE_BOUND_FIELDS")
        for key, limit in row["approved_limit"].items():
            if key == "artifact_caps":
                require(bound[key] == limit, "HOST_ARTIFACT_BOUND_CHANGED")
            else:
                require(type(bound[key]) is int and 0 <= bound[key] <= limit, "HOST_BOUND_EXCEEDS_APPROVAL")
    require(rows[5]["approved_limit"]["host_payload_bytes"] >= sum(caps.values()), "HOST_FILE_ENVELOPE")
    contributions = [capacity[k] for k in ("inner_payload_upper", "host_payload_upper",
                                          "ROOT_tail_payload_upper", "pipe_acceptance_extra_upper")]
    require(all(type(n) is int and n >= 0 for n in contributions)
            and contributions[0] >= inner["resources"][5]["approved_maximum"]["joint_payload_bytes"]
            and contributions[1] >= rows[5]["approved_limit"]["host_payload_bytes"]
            and sum(contributions) <= rows[5]["approved_limit"]["joint_payload_bytes"] <= 2097152,
            "JOINT_PAYLOAD_BOUND_UNPROVEN")
    inner_io = sum(inner_capacity["allocations"][owner]["io"] for owner in ("launcher", "worker"))
    require(rows[1]["approved_limit"]["host_io_calls"] + inner_io
            <= rows[1]["approved_limit"]["joint_explicit_calls"] <= 10000, "JOINT_IO_BOUND_UNPROVEN")
    require(rows[2]["approved_limit"]["attribute_bytes"] <= 65536
            and rows[2]["approved_limit"]["pipe_buffer_bytes"] >= 69632
            and rows[2]["approved_limit"]["host_handles"] >= 9
            and rows[3]["approved_limit"]["joint_directories"] >= 24, "HOST_OBJECT_BOUND_UNPROVEN")
    require(0 < min(caps["H_STDOUT.raw"], caps["H_STDERR.raw"]) <= 65536, "HOST_RAW_BOUND")
    master["host_limits"] = {"io": rows[1]["approved_limit"]["host_io_calls"],
        "read_bytes": rows[1]["approved_limit"]["host_read_bytes"],
        "win32": rows[1]["approved_limit"]["host_native_calls"],
        "clocks": rows[0]["approved_limit"]["host_clock_queries"],
        "control": rows[0]["approved_limit"]["host_control_events"],
        "payload": rows[5]["approved_limit"]["host_payload_bytes"],
        "directories": rows[3]["approved_limit"]["host_directories"],
        "pipe_hint": rows[2]["approved_limit"]["pipe_buffer_bytes"],
        "handles": rows[2]["approved_limit"]["host_handles"],
        "attribute_bytes": rows[2]["approved_limit"]["attribute_bytes"],
        "raw_stream_bytes": min(caps["H_STDOUT.raw"], caps["H_STDERR.raw"]),
        "process_commit_bytes": rows[4]["approved_limit"]["process_commit_bytes"],
        "tree_commit_bytes": rows[4]["approved_limit"]["tree_commit_bytes"]}


def tick():
    IO_STATE["clock_queries"] = IO_STATE.get("clock_queries", 0) + 1
    if IO_STATE["budget"] is not None:
        IO_STATE["budget"].take("clocks")
    return time.monotonic()


class HostBudget:
    def __init__(self, master):
        self.master, self.limits = master, dict(master["host_limits"])
        self.used = {name: 0 for name in ("io", "read_bytes", "win32", "clocks", "control", "payload", "directories", "pipe_hint")}
        self.take("io", IO_STATE["calls"])
        self.take("read_bytes", IO_STATE["read_bytes"])
        self.take("clocks", IO_STATE.get("clock_queries", 0))
        self.take("win32", IO_STATE.get("bootstrap_native_calls", 0))
        start = master["_ticket"]["outer_start_monotonic"]
        self.deadline, self.read_deadline, self.hard_deadline = start + 90, start + 115, start + 120

    def take(self, name, amount=1):
        require(name in self.used and type(amount) is int and amount >= 0, "COUNTER_SCOPE")
        self.used[name] += amount
        require(self.used[name] <= self.limits[name], "RESOURCE_BUDGET_EXCEEDED")

    def admit(self):
        require(tick() < self.deadline, "WORK_CUTOFF")

    def io_admit(self, operation):
        if operation.startswith(("write", "close")) or operation.endswith("close"):
            bound = self.hard_deadline
        elif "mkdir" in operation:
            bound = self.deadline
        else:
            bound = self.read_deadline
        require(tick() < bound, "IO_CUTOFF")


def failure(error, stage):
    record = {"status": "ERROR", "stage": stage, "complete": False, "type": "UNAVAILABLE"}
    fields_complete = True
    for field in ("args", "errno", "winerror", "filename", "filename2", "strerror"):
        try:
            value = getattr(error, field, None)
            canonical(value)
            record[field] = value
            if field == "args":
                record["args_container_type"] = type(value).__name__
        except BaseException:
            record[field + "_availability"] = "UNKNOWN"
            fields_complete = False
    try:
        record["type"] = type(error).__name__
        record["full_traceback"] = "".join(traceback.format_exception(type(error), error, error.__traceback__))
        canonical(record)
        record["complete"] = fields_complete
    except BaseException:
        record["diagnostic_status"] = "FULL_L0_EVIDENCE_UNPROVEN"
    return record


class Evidence:
    def __init__(self, master, budget):
        self.master, self.budget, self.root = master, budget, Path(HOST_OUTPUT)
        self.caps = master["resources"][6]["approved_limit"]["artifact_caps"]
        self.claims, self.records, self.prefix = set(), {}, {"confirmed_bytes": 0, "unknown_bytes": 0}
        self.streams = {}
        self.stream, self.close_attempted = None, False

    def write_once(self, name, value, raw=False):
        require(name in self.caps and name != "H_WITNESS.jsonl" and name not in self.claims, "OUTPUT_ONCE")
        self.claims.add(name)
        data = value if raw else canonical(value)
        require(type(data) is bytes and len(data) <= self.caps[name], "ARTIFACT_CAPACITY_UNPROVEN")
        self.budget.take("payload", len(data))
        path = safe_path(self.root / name, "host-output", exists=False)
        stream = io_call("write.open", path.open, "xb", buffering=0)
        self.streams[name] = {"stream": stream, "close_attempted": False}
        record = self.records[name] = {"requested": len(data), "returned": "UNKNOWN", "protocol": "UNKNOWN"}
        try:
            record["returned"] = io_call("write", stream.write, data)
            require(record["returned"] == len(data), "SHORT_WRITE")
            io_call("write.flush", stream.flush)
            io_call("write.fsync", os.fsync, stream.fileno())
        finally:
            self.streams[name]["close_attempted"] = True
            io_call("write.close", stream.close)
        require(stream.closed, "EVIDENCE_CLOSE_UNKNOWN")
        record["protocol"] = "CONFIRMED"
        return {"path": str(path), "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data)}

    def open_witness(self):
        path = safe_path(self.root / "H_WITNESS.jsonl", "host-output", exists=False)
        self.claims.add("H_WITNESS.jsonl")
        self.stream = io_call("write.open", path.open, "xb", buffering=0)
        self.streams["H_WITNESS.jsonl"] = {"stream": self.stream, "close_attempted": False}

    def append(self, event, value, final=False):
        require(self.prefix["unknown_bytes"] == 0, "WITNESS_POISONED_NO_RETRY")
        self.budget.take("control")
        data = canonical({"event": event, "value": value})
        limits = self.master["resources"][6]["approved_limit"]
        require(len(data) <= limits["per_record_bytes"], "ARTIFACT_CAPACITY_UNPROVEN")
        bound = limits["witness_bytes"] if final else limits["witness_bytes"] - limits["failure_reserve_bytes"]
        require(self.prefix["confirmed_bytes"] + self.prefix["unknown_bytes"] + len(data) <= bound,
                "FAILURE_RESERVE_REQUIRED")
        self.budget.take("payload", len(data))
        self.prefix["unknown_bytes"] += len(data)
        count = io_call("write", self.stream.write, data)
        require(count == len(data), "SHORT_WITNESS_WRITE")
        io_call("write.flush", self.stream.flush)
        io_call("write.fsync", os.fsync, self.stream.fileno())
        self.prefix["confirmed_bytes"] += len(data)
        self.prefix["unknown_bytes"] -= len(data)

    def close(self):
        if self.stream is None:
            return
        require(not self.close_attempted, "WITNESS_CLOSE_UNKNOWN_NO_RETRY")
        self.close_attempted = True
        self.streams["H_WITNESS.jsonl"]["close_attempted"] = True
        io_call("close.witness", self.stream.close)
        require(self.stream.closed, "WITNESS_CLOSE_UNKNOWN")

    def closed(self):
        return all(record["stream"].closed for record in self.streams.values())


class Native:
    """Owned Win32 operations; constructed only after independent policy admission."""
    def __init__(self, budget, policy):
        require(os.name == "nt" and ctypes.sizeof(ctypes.c_void_p) == 8, "WINDOWS_AMD64_REQUIRED")
        self.budget, self.policy, self.handles = budget, policy, set()
        self.close_attempted = set()
        self.stream_eof, self.stream_requests = {}, {}
        self.cleanup_reserve = policy["_capacity"]["successor_native_cleanup_reserve"]
        require(type(self.cleanup_reserve) is int and self.cleanup_reserve >= 96, "SUCCESSOR_TAIL_RESERVE")
        self.pending_api, self.pending_args = {}, {}
        self.ownership_unknown = False
        H, D, Q = ctypes.c_void_p, ctypes.c_uint32, ctypes.c_uint64
        S, L = ctypes.c_size_t, ctypes.c_int64
        class SA(ctypes.Structure):
            _fields_ = [("length", D), ("descriptor", H), ("inherit", ctypes.c_int32)]
        class FT(ctypes.Structure):
            _fields_ = [("low", D), ("high", D)]
        class IO(ctypes.Structure):
            _fields_ = [("v" + str(i), Q) for i in range(6)]
        class BASIC(ctypes.Structure):
            _fields_ = [("process_time", L), ("job_time", L), ("flags", D),
                        ("min_ws", S), ("max_ws", S), ("active", D),
                        ("affinity", S), ("priority", D), ("scheduling", D)]
        class EXT(ctypes.Structure):
            _fields_ = [("basic", BASIC), ("io", IO), ("process_memory", S),
                        ("job_memory", S), ("peak_process", S), ("peak_job", S)]
        class SI(ctypes.Structure):
            _fields_ = [("cb", D), ("reserved", ctypes.c_wchar_p), ("desktop", ctypes.c_wchar_p),
                        ("title", ctypes.c_wchar_p), ("x", D), ("y", D), ("xs", D), ("ys", D),
                        ("xc", D), ("yc", D), ("fill", D), ("flags", D),
                        ("show", ctypes.c_uint16), ("reserved2n", ctypes.c_uint16),
                        ("reserved2", H), ("stdin", H), ("stdout", H), ("stderr", H)]
        class SIX(ctypes.Structure):
            _fields_ = [("base", SI), ("attributes", H)]
        class PI(ctypes.Structure):
            _fields_ = [("process", H), ("thread", H), ("pid", D), ("tid", D)]
        class ACCOUNT(ctypes.Structure):
            _fields_ = [("user", L), ("kernel", L), ("period_user", L), ("period_kernel", L),
                        ("faults", D), ("total", D), ("active", D), ("terminated", D)]
        class PIDS(ctypes.Structure):
            _fields_ = [("assigned", D), ("listed", D), ("ids", S * 2)]
        require(ctypes.sizeof(ACCOUNT) == 48 and ctypes.sizeof(PIDS) == 24, "WIN32_ACCOUNT_ABI")
        self.ACCOUNT, self.PIDS = ACCOUNT, PIDS
        for structure, size in ((SA, 24), (FT, 8), (IO, 48), (BASIC, 64), (EXT, 144),
                                (SI, 104), (SIX, 112), (PI, 24)):
            require(ctypes.sizeof(structure) == size, "WIN32_ABI_SIZE")
        self.SA, self.FT, self.EXT, self.SIX, self.PI = SA, FT, EXT, SIX, PI
        self.dll = ctypes.WinDLL("kernel32.dll", use_last_error=True, winmode=0x800)
        ptr = ctypes.POINTER
        signatures = {
            "CreatePipe": ([ptr(H), ptr(H), ptr(SA), D], ctypes.c_int32),
            "SetHandleInformation": ([H, D, D], ctypes.c_int32),
            "CreateJobObjectW": ([H, ctypes.c_wchar_p], H),
            "SetInformationJobObject": ([H, ctypes.c_int32, H, D], ctypes.c_int32),
            "QueryInformationJobObject": ([H, ctypes.c_int32, H, D, ptr(D)], ctypes.c_int32),
            "GetCurrentProcess": ([], H),
            "GetProcessId": ([H], D),
            "GetProcessTimes": ([H, ptr(FT), ptr(FT), ptr(FT), ptr(FT)], ctypes.c_int32),
            "QueryFullProcessImageNameW": ([H, D, ctypes.c_wchar_p, ptr(D)], ctypes.c_int32),
            "InitializeProcThreadAttributeList": ([H, D, D, ptr(S)], ctypes.c_int32),
            "UpdateProcThreadAttribute": ([H, D, S, H, S, H, H], ctypes.c_int32),
            "DeleteProcThreadAttributeList": ([H], None),
            "CreateProcessW": ([ctypes.c_wchar_p, ctypes.c_wchar_p, H, H, ctypes.c_int32,
                                D, H, ctypes.c_wchar_p, H, ptr(PI)], ctypes.c_int32),
            "AssignProcessToJobObject": ([H, H], ctypes.c_int32),
            "IsProcessInJob": ([H, H, ptr(ctypes.c_int32)], ctypes.c_int32),
            "ResumeThread": ([H], D),
            "WaitForSingleObject": ([H, D], D),
            "GetExitCodeProcess": ([H, ptr(D)], ctypes.c_int32),
            "TerminateJobObject": ([H, D], ctypes.c_int32),
            "TerminateProcess": ([H, D], ctypes.c_int32),
            "CloseHandle": ([H], ctypes.c_int32),
            "PeekNamedPipe": ([H, H, D, H, ptr(D), H], ctypes.c_int32),
            "ReadFile": ([H, H, D, ptr(D), H], ctypes.c_int32),
            "WriteFile": ([H, H, D, ptr(D), H], ctypes.c_int32),
            "GetFileType": ([H], D),
        }
        self.functions = {}
        for name, (args, returns) in signatures.items():
            function = getattr(self.dll, name)
            function.argtypes, function.restype = args, returns
            self.functions[name] = function
        self.calls = {}

    def call(self, name, *args, cleanup=False):
        require(tick() < self.budget.hard_deadline, "NATIVE_HARD_CUTOFF_UNCONFIRMED")
        if not cleanup:
            self.budget.admit()
            require(self.budget.used["win32"] + self.cleanup_reserve < self.budget.limits["win32"], "CLEANUP_RESERVE")
        self.budget.take("win32", 1)
        sequence = self.budget.used["win32"]
        self.pending_api[sequence], self.pending_args[sequence] = name, args
        ctypes.set_last_error(0)
        result = self.functions[name](*args)
        code = ctypes.get_last_error()
        key = name + "/" + str(code) + ("/cleanup" if cleanup else "/work")
        self.calls[key] = self.calls.get(key, 0) + 1
        self.pending_api.pop(sequence)
        self.pending_args.pop(sequence)
        return result, code

    def good(self, name, *args, cleanup=False):
        value, error = self.call(name, *args, cleanup=cleanup)
        if not value:
            raise OSError(error, "R56_WIN32_" + name)
        return value

    def own(self, handle):
        require(handle and handle != ctypes.c_void_p(-1).value, "INVALID_OWNED_HANDLE")
        value = int(handle)
        require(value not in self.handles, "DUPLICATE_LIVE_OWNERSHIP")
        self.handles.add(value)
        self.close_attempted.discard(value)
        self.stream_eof.pop(value, None)
        self.stream_requests.pop(value, None)
        require(len(self.handles) <= self.budget.limits.get("handles", 16), "OWNED_HANDLE_LIMIT")
        return value

    def close(self, handle):
        require(handle in self.handles, "HANDLE_NOT_OWNED")
        require(handle not in self.close_attempted, "HANDLE_CLOSE_UNCONFIRMED_NO_RETRY")
        self.close_attempted.add(handle)
        self.good("CloseHandle", handle, cleanup=True)
        self.handles.remove(handle)

    def pipe(self, size, child_read=False):
        self.budget.take("pipe_hint", size)
        reader, writer = ctypes.c_void_p(), ctypes.c_void_p()
        sa = self.SA(ctypes.sizeof(self.SA), None, 1)
        self.good("CreatePipe", ctypes.byref(reader), ctypes.byref(writer), ctypes.byref(sa), size)
        r, w = self.own(reader.value), self.own(writer.value)
        self.good("SetHandleInformation", w if child_read else r, 1, 0)
        return r, w

    def identity(self, process):
        pid = self.good("GetProcessId", process)
        times = [self.FT() for _ in range(4)]
        self.good("GetProcessTimes", process, *(ctypes.byref(x) for x in times))
        image, length = ctypes.create_unicode_buffer(32768), ctypes.c_uint32(32768)
        self.good("QueryFullProcessImageNameW", process, 0, image, ctypes.byref(length))
        require(Path(image.value) == Path(PYTHON), "PROCESS_IMAGE_CHANGED")
        return {"pid": pid, "creation_ticks": times[0].low + (times[0].high << 32), "image": image.value}

    def make_job(self):
        job = self.own(self.good("CreateJobObjectW", None, None))
        info = self.EXT()
        info.basic.flags, info.basic.active = 0x2000 | 0x8 | 0x100 | 0x200, 2
        info.process_memory = self.budget.limits["process_commit_bytes"]
        info.job_memory = self.budget.limits["tree_commit_bytes"]
        self.good("SetInformationJobObject", job, 9, ctypes.byref(info), ctypes.sizeof(info))
        return job

    def in_job(self, process, job):
        answer = ctypes.c_int32()
        self.good("IsProcessInJob", process, job, ctypes.byref(answer))
        require(answer.value == 1, "JOB_MEMBERSHIP_UNCONFIRMED")


    def drain(self, handle, target, cleanup=False):
        if self.stream_eof.get(handle):
            return False
        require(time.monotonic() < self.budget.read_deadline, "RAW_READ_CUTOFF")
        available = ctypes.c_uint32()
        ok, error = self.call("PeekNamedPipe", handle, None, 0, None, ctypes.byref(available), None, cleanup=cleanup)
        if not ok:
            require(error == 109, "PIPE_OBSERVATION_FAILED")
            self.stream_eof[handle] = True
            return False
        if available.value:
            amount = min(4096, available.value)
            require(len(target) + amount <= self.budget.limits["raw_stream_bytes"], "RAW_PIPE_CAP_EXCEEDED")
            self.stream_requests[handle] = self.stream_requests.get(handle, 0) + amount
            IO_STATE["read_bytes"] += amount
            self.budget.take("read_bytes", amount)
            data, count = ctypes.create_string_buffer(amount), ctypes.c_uint32()
            self.good("ReadFile", handle, data, amount, ctypes.byref(count), None, cleanup=cleanup)
            require(count.value <= amount, "RAW_PIPE_COUNT")
            target.extend(data.raw[:count.value])
        return True

    def job_snapshot(self, job, cleanup=False):
        account, returned = self.ACCOUNT(), ctypes.c_uint32()
        self.good("QueryInformationJobObject", job, 1, ctypes.byref(account),
                  ctypes.sizeof(account), ctypes.byref(returned), cleanup=cleanup)
        pids = self.PIDS()
        self.good("QueryInformationJobObject", job, 3, ctypes.byref(pids),
                  ctypes.sizeof(pids), ctypes.byref(returned), cleanup=cleanup)
        require(pids.listed <= 2 and account.active <= 2, "OUTER_PROCESS_LIMIT")
        return {"total": account.total, "active": account.active, "terminated": account.terminated,
                "pids": [int(pids.ids[i]) for i in range(pids.listed)]}


def create_launcher(native, master, state, policy_path, protection):
    native.budget.admit()
    stdin_r, stdin_w = native.pipe(4096, child_read=True)
    stdout_r, stdout_w = native.pipe(32768)
    stderr_r, stderr_w = native.pipe(32768)
    state.update(stdout_r=stdout_r, stderr_r=stderr_r,
                 unused_child_ends=(stdin_r, stdin_w, stdout_w, stderr_w))
    control = _DIRECT_COMPONENTS.get("descendant_control")
    require(control is not None or "shared_runtime_catalogue" not in _DIRECT_COMPONENTS,
            "R56_DESCENDANT_CONTROL_REQUIRED")
    original_stdio = (stdin_r, stdout_w, stderr_w)
    edge = None
    if control is not None:
        edge = _DIRECT_COMPONENTS["descendant_startup"].PreparedDescendant(control, native, "H", "L", original_stdio)
        state["unused_child_ends"] = (*state.get("unused_child_ends", ()), *edge.readers)
    handle_vector = original_stdio if edge is None else edge.inherited
    inherited = (ctypes.c_void_p * len(handle_vector))(*handle_vector)
    jobs = (ctypes.c_void_p * 1)(state["job"])
    amount = ctypes.c_size_t()
    ok, error = native.call("InitializeProcThreadAttributeList", None, 2, 0, ctypes.byref(amount))
    require(not ok and error == 122 and 0 < amount.value <= master["host_limits"]["attribute_bytes"],
            "ATTRIBUTE_BUFFER_BOUND")
    storage = ctypes.create_string_buffer(amount.value)
    initialized = False
    try:
        native.good("InitializeProcThreadAttributeList", storage, 2, 0, ctypes.byref(amount))
        initialized = True
        native.good("UpdateProcThreadAttribute", storage, 0, 0x20002, inherited,
                    ctypes.sizeof(inherited), None, None)
        native.good("UpdateProcThreadAttribute", storage, 0, 0x2000D, jobs,
                    ctypes.sizeof(jobs), None, None)
        startup, process = native.SIX(), native.PI()
        startup.base.cb, startup.base.flags = ctypes.sizeof(startup), 0x100
        startup.base.stdin, startup.base.stdout, startup.base.stderr = stdin_r, stdout_w, stderr_w
        startup.attributes = ctypes.cast(storage, ctypes.c_void_p)
        argv = [PYTHON, "-I", "-S", "-B", "-X", "utf8", DIRECT_LOADER, "--r56-role", "L", "--mode", "launcher",
                "--policy", str(policy_path), "--selector", SELECTOR]
        if edge is not None:
            argv = edge.add_role_arguments(argv)
        command = ctypes.create_unicode_buffer(subprocess.list2cmdline(argv))
        environment = ctypes.create_unicode_buffer("SystemRoot=C:\\Windows\0WINDIR=C:\\Windows\0\0")
        state["inner_start_monotonic"] = tick()
        require(state["inner_start_monotonic"] + 30 <= native.budget.deadline, "LOCAL_WINDOW_NOT_AVAILABLE")
        master["_successor_helper"].create_guarded_child(native, protection, state, process,
            (PYTHON, command, None, None, True, 0x4 | 0x80000 | 0x400 | 0x8,
             environment, PROJECT, ctypes.byref(startup), ctypes.byref(process)), "L")
        require(len(native.handles) <= master["host_limits"]["handles"], "HOST_HANDLE_BOUND")
        native.in_job(state["process"], state["job"])
        state["member_at_birth"] = True
        state["launcher_identity"] = native.identity(state["process"])
        if edge is not None:
            state["descendant_grant"] = edge.bind_suspended_original(state["process"], state["launcher_identity"])
        if edge is not None:
            for reader in edge.readers:
                native.close(reader)
        for handle in (stdin_r, stdin_w, stdout_w, stderr_w):
            native.close(handle)
        return argv
    finally:
        if initialized:
            native.call("DeleteProcThreadAttributeList", storage, cleanup=True)


def derive_records(master, native, state, writer, host_identity):
    require(state.get("member_at_birth") is True and not state.get("resumed"), "DERIVATION_PROCESS_SCOPE")
    ticket = master["_ticket"]
    require(ticket.get("approved_memory_policy") == master["resources"][4]["approved_limit"],
            "ROOT_MEMORY_POLICY_MISMATCH")
    nonce = ticket.get("run_nonce")
    require(type(nonce) is str and len(nonce) == 64
            and all(c in "0123456789abcdef" for c in nonce), "ROOT_RUN_NONCE")
    inner_memory = master["_inner"]["resources"][4]["approved_maximum"]
    guard = {"approved": master["approved"], "scope": "R53_LOCAL_ONLY", "harness_sha256": VALIDATOR_SHA,
        "host_sha256": master["_self_sha"], "master_body_sha256": master["_body_sha"],
        "run_nonce_sha256": hashlib.sha256(bytes.fromhex(nonce)).hexdigest(),
        "external_parent_supervision": state["member_at_birth"], "parent_bootstrap_included": True,
        "whole_tree_memory_guard": ticket["rss_guard_verified"],
        "termination_and_exit_confirmation": ticket["ROOT_tail_observation_approved"],
        "memory_limits": inner_memory, "RSS_enforcement_verified": ticket["rss_guard_verified"],
        "windows_build": sys.getwindowsversion().build, "hard_seconds": 30,
        "start_monotonic": state["inner_start_monotonic"],
        "deadline_monotonic": state["inner_start_monotonic"] + 30,
        "launcher_identity": state["launcher_identity"], "host_identity": host_identity,
        "ROOT_provider": master["ROOT_provider"], "authority": ticket["authority"],
        "ROOT_identity": ticket["ROOT_identity"],
        "windows_directory": ticket["windows_directory"]}
    policy = copy.deepcopy(master["_inner"])
    policy["host_guard"] = writer.write_once("HOST_GUARD.json", guard)
    body = {key: value for key, value in policy.items() if key != "approval_record"}
    derived_approval = {"approved": master["approved"], "action": "RUN_ONE_R51_LOCAL_MAIN_14_20",
        "max_launches": 1, "policy_body_sha256": hashlib.sha256(canonical(body)).hexdigest(),
        "derivation_master_sha256": master["_body_sha"], "ROOT_ticket_sha256": master["_root_sha"],
        "late_binding_fields": ["host_guard", "approval_record"]}
    policy["approval_record"] = writer.write_once("LOCAL_APPROVAL.json", derived_approval)
    reference = writer.write_once("LOCAL_POLICY.json", policy)
    state["policy_sha256"] = reference["sha256"]
    require(Path(reference["path"]) == Path(HOST_OUTPUT) / "LOCAL_POLICY.json", "DERIVED_POLICY_PATH")


def observe_exit(native, state, cleanup=False, signaled=False, terminal_reader=None):
    if state.get("EXIT_CONFIRMED"):
        return
    if not (signaled or state.get("terminal_signaled")):
        waited, _ = native.call("WaitForSingleObject", state["process"], 0, cleanup=cleanup)
        require(waited in (0, 258), "WAIT_RESULT_UNKNOWN")
        if waited == 258:
            return
    state["terminal_signaled"] = True
    if terminal_reader is None:
        terminal_reader = native.policy["_successor_helper"].original_terminal
    code = terminal_reader(native, state, state.get("launcher_identity"), cleanup=cleanup)
    state.update(EXIT_CONFIRMED=True, launcher_exit=code)


def stop_owned(native, state):
    if state.get("job") and not state.get("TERMINATION_REQUESTED"):
        state["TERMINATION_REQUESTED"] = True
        native.good("TerminateJobObject", state["job"], 1, cleanup=True)
        state["termination_request_returned"] = True


def monitor(native, master, state, writer, streams):
    for _ in range(master["resources"][1]["approved_limit"]["host_polls"]):
        now = tick()
        if now >= native.budget.deadline or now >= state["inner_start_monotonic"] + 30:
            state["execution"] = "DEADLINE_STOP"
            stop_owned(native, state)
        require(now < native.budget.read_deadline, "COLLECTION_CUTOFF")
        cleaning = state.get("TERMINATION_REQUESTED", False)
        native.drain(state["stdout_r"], streams["H_STDOUT.raw"], cleanup=cleaning)
        native.drain(state["stderr_r"], streams["H_STDERR.raw"], cleanup=cleaning)
        observe_exit(native, state, cleanup=cleaning)
        snapshot = native.job_snapshot(state["job"], cleanup=cleaning)
        state["job_accounting"] = snapshot
        if state.get("EXIT_CONFIRMED") and snapshot["active"] == 0:
            state["TERMINATION_CONFIRMED"] = bool(state.get("TERMINATION_REQUESTED"))
            return
        remaining = min(native.budget.read_deadline - tick(),
                        master["resources"][7]["approved_limit"]["poll_ms"] / 1000)
        require(remaining > 0, "COLLECTION_CUTOFF")
        waited, _ = native.call("WaitForSingleObject", state["process"], max(1, int(remaining * 1000)), cleanup=cleaning)
        require(waited in (0, 258), "WAIT_RESULT_UNKNOWN")
    raise AdmissionError("HOST_POLL_BOUND_EXHAUSTED")


def collect_actual(master, native, state, writer, streams):
    require(state.get("EXIT_CONFIRMED") is True and state["launcher_exit"] == 0
            and state["job_accounting"]["active"] == 0 and state["job_accounting"]["total"] == 2,
            "LAUNCHER_OR_WORKER_EXIT_UNCONFIRMED")
    master["_successor_helper"].final_tail(native, state, streams,
        (("H_STDOUT.raw", "stdout_r"), ("H_STDERR.raw", "stderr_r")))
    base = Path(INNER_OUTPUT)
    scope = json.loads(bounded_read(base / "LOCAL_SCOPE.json", 8192, "inner-output"))
    results = json.loads(bounded_read(base / "LOCAL_RESULTS.json", 32768, "inner-output"))
    exit_record = json.loads(bounded_read(base / "PROCESS_EXIT.json", 8192, "inner-output"))
    cleanup = json.loads(bounded_read(base / "CLEANUP_STATUS.json", 16384, "inner-output"))
    launcher_final = json.loads(bytes(streams["H_STDOUT.raw"]))
    launcher_reads = launcher_final.get("source_read_requests_before_final_report")
    worker_reads = cleanup.get("worker_source_read_requests_before_summary")
    require(launcher_final.get("schema") == "r56-successor-final-counters/1" and launcher_final.get("role") == "L"
            and type(launcher_reads) is int and 0 <= launcher_reads <= 33554432
            and type(worker_reads) is int and 0 <= worker_reads <= 33554432, "CHILD_READ_RECEIPT_UNCONFIRMED")
    state["launcher_source_read_requests_before_final_report"] = launcher_reads
    state["worker_source_read_requests_before_summary"] = worker_reads
    require(scope["parent"] == state["launcher_identity"] and scope["policy_sha256"] == state["policy_sha256"]
            and scope["Driver_SHA256"] == DRIVER_SHA and scope["original28_and54"] == "NOT_RUN"
            and scope["owned_job_membership_confirmed_before_resume"] is True, "TRUSTED_L_SCOPE_MISMATCH")
    require(exit_record["child"] == scope["child"] and exit_record["exit_confirmed"] is True
            and exit_record["actual_exit"] == 0 and cleanup["confirmed"] is True, "TRUSTED_L_WORKER_EXIT_MISMATCH")
    require(results["Driver_SHA256"] == DRIVER_SHA and results["variant_ids"] == list(EXPECTED_VARIANTS)
            and [row["variant_id"] for row in results["variants"]] == list(EXPECTED_VARIANTS)
            and all(row["status"] == "PASS" for row in results["variants"])
            and results["passed"] is True and results["original28_and54"] == "NOT_RUN", "ACTUAL_TEST_RESULTS_REJECTED")
    state["worker_identity"] = scope["child"]
    state["worker_identity_basis"] = "PINNED_TRUSTED_L_OS_RECEIPT_PLUS_H_JOB_ACCOUNTING"
    writer.append("COLLECTED", {"launcher": state["launcher_identity"], "worker": scope["child"],
        "job_accounting": state["job_accounting"], "variant_ids": results["variant_ids"],
        "input_policy_sha256": state["policy_sha256"], "original28_and54": "NOT_RUN"})
    state["execution"] = "LOCAL_EXPECTATIONS_OBSERVED"


def reap_and_close(native, state, streams):
    errors = []
    if state.get("job"):
        try:
            snapshot = native.job_snapshot(state["job"], cleanup=True)
            if snapshot["active"]:
                stop_owned(native, state)
            if state.get("process") and not state.get("EXIT_CONFIRMED"):
                remaining = max(0, int((native.budget.hard_deadline - tick()) * 1000))
                waited, _ = native.call("WaitForSingleObject", state["process"], min(remaining, 5000), cleanup=True)
                require(waited == 0, "LAUNCHER_EXIT_UNKNOWN")
                observe_exit(native, state, cleanup=True, signaled=True)
            snapshot = native.job_snapshot(state["job"], cleanup=True)
            require(snapshot["active"] == 0, "JOB_ACTIVE_UNKNOWN")
            state["TERMINATION_CONFIRMED"] = bool(state.get("TERMINATION_REQUESTED"))
            state["job_accounting"] = snapshot
        except BaseException as error:
            errors.append(failure(error, "STOP_AND_REAP"))
    for handle in state.get("unused_child_ends", ()):
        if handle in native.handles and handle not in native.close_attempted:
            try:
                native.close(handle)
            except BaseException as error:
                errors.append(failure(error, "UNUSED_PIPE_END_CLOSE"))
    try:
        native.policy["_successor_helper"].final_tail(native, state, streams,
            (("H_STDOUT.raw", "stdout_r"), ("H_STDERR.raw", "stderr_r")))
    except BaseException as error:
        errors.append(failure(error, "LAUNCHER_STREAM_TAIL"))
    for handle in tuple(native.handles):
        if handle in native.close_attempted:
            errors.append({"status": "ERROR", "stage": "CLOSE", "availability": "PRIOR_CLOSE_UNKNOWN_NO_RETRY"})
            continue
        try:
            native.close(handle)
        except BaseException as error:
            errors.append(failure(error, "OWNED_CLOSE"))
    state["NATIVE_CLEANUP_CONFIRMED"] = not errors and not native.handles and not native.pending_api and not native.native_return_slots and not native.ownership_unknown and (
        not state.get("created") or state.get("EXIT_CONFIRMED", False))
    return errors


def run(master):
    budget = HostBudget(master)
    IO_STATE["budget"] = budget
    native = Native(budget, master)
    require(master["_ticket"].get("approved_memory_policy") == master["resources"][4]["approved_limit"],
            "ROOT_MEMORY_POLICY_MISMATCH")
    identity = native.identity(native.good("GetCurrentProcess"))
    require(identity == master["_ticket"]["H_identity"] and os.getppid() == master["_ticket"]["ROOT_pid"],
            "ROOT_HOST_IDENTITY_MISMATCH")
    native.in_job(native.good("GetCurrentProcess"), None)
    bootstrap = IO_STATE.get("bootstrap")
    require(type(bootstrap) is dict and bootstrap["read_requests"] == 65 and bootstrap["eof"] is True,
            "ROOT_BOOTSTRAP_UNPROVEN")
    expected_object = master["_ticket"]["bootstrap_file_identity"]
    require(bootstrap["volume"] == int(expected_object[:16], 16)
            and bootstrap["file_id"] == int.from_bytes(bytes.fromhex(expected_object)[8:], "little"),
            "ROOT_BOOTSTRAP_PHYSICAL_BINDING")
    root_limits, returned = native.EXT(), ctypes.c_uint32()
    native.good("QueryInformationJobObject", None, 9, ctypes.byref(root_limits),
                ctypes.sizeof(root_limits), ctypes.byref(returned))
    require(root_limits.basic.flags & 0x2000 and root_limits.basic.flags & 0x8
            and not(root_limits.basic.flags & (0x800 | 0x1000)) and root_limits.basic.active >= 3
            and 0 < root_limits.job_memory <= master["host_limits"]["tree_commit_bytes"],
            "ROOT_CONTAINMENT_UNCONFIRMED")
    require(tick() + 30 <= budget.deadline, "LOCAL_WINDOW_NOT_AVAILABLE")
    base = safe_path(HOST_OUTPUT, "host-output", exists=False)
    require(not io_call("exists", base.parent.exists) and not io_call("exists", base.exists), "HOST_RUN_ALREADY_CLAIMED")
    require(not io_call("exists", Path(INNER_OUTPUT).parent.exists), "INNER_RUN_ALREADY_CLAIMED")
    import types
    reference = master["ROOT_provider"]
    require(reference["path"] == ROOT_PROVIDER_PATH, "ROOT_PROVIDER_SCOPE")
    raw = pinned(reference)
    helper = types.ModuleType("_r56_h_protection")
    helper.__file__ = reference["path"]
    sys.modules[helper.__name__] = helper
    exec(compile(raw, reference["path"], "exec"), helper.__dict__)
    helper._DIRECT_COMPONENTS = _DIRECT_COMPONENTS
    helper.runtime()
    protection = helper.Protection(bounded_read, budget, IO_STATE, native, master["_ticket"]["authority"],
                                   recipient=master["_ticket"]["ROOT_identity"],
                                   direct_components=_DIRECT_COMPONENTS["root"])
    master["_successor_helper"] = helper
    protection.ancestors(base.parent)
    protection.mkdir(base.parent)
    protection.mkdir(base)
    module_origins(master["_runtime"])
    writer = Evidence(master, budget)
    state = {"execution": "NOT_RUN", "resource": "ADMITTED_COUNTER_MODEL",
             "evidence": "UNKNOWN", "exit": "UNKNOWN", "TERMINATION_REQUESTED": False,
             "TERMINATION_CONFIRMED": False, "EXIT_CONFIRMED": False, "CLEANUP_CONFIRMED": False}
    streams = {"H_STDOUT.raw": bytearray(), "H_STDERR.raw": bytearray()}
    error_record, cleanup_errors = None, []
    try:
        writer.open_witness()
        writer.append("ADMITTED", {"host": identity, "master_sha256": master["_sha"],
            "R55_SHA256": VALIDATOR_SHA, "source_scope": "R56_H_LOCAL_ONLY", "counter_start": dict(budget.used)})
        state["job"] = native.make_job()
        policy_path = Path(HOST_OUTPUT) / "LOCAL_POLICY.json"
        argv = create_launcher(native, master, state, policy_path, protection)
        derive_records(master, native, state, writer, identity)
        writer.append("LAUNCH_READY", {"launcher": state["launcher_identity"], "argv": argv,
            "member_at_birth": state["member_at_birth"], "inner_start": state["inner_start_monotonic"]})
        native.in_job(state["process"], state["job"])
        budget.admit()
        resumed, _ = native.call("ResumeThread", state["thread"])
        require(resumed == 1, "SUSPEND_COUNT_UNKNOWN")
        state.update(resumed=True, execution="RUNNING")
        native.close(state["thread"])
        monitor(native, master, state, writer, streams)
        collect_actual(master, native, state, writer, streams)
        shared = _DIRECT_COMPONENTS.get("shared_runtime_catalogue")
        if shared is not None:
            state["terminal_image_proof"] = shared.before_success_receipt(native, ledger=protection.ledger)
    except BaseException as error:
        # Preserve the actual failed outcome before any fallible formatting.
        state["execution"] = "ERROR"
        state["evidence"] = "INCOMPLETE"
        error_record = failure(error, "TRUSTED_H")
    finally:
        cleanup_errors = reap_and_close(native, state, streams)
    try:
        writer.append("STOPPED", {"state": state, "error": error_record,
            "cleanup_errors": cleanup_errors, "Native_counts": native.calls, "usage": dict(budget.used)}, final=True)
    except BaseException as error:
        state["evidence"] = "INCOMPLETE"
        cleanup_errors.append(failure(error, "WITNESS_FINALIZATION"))
    try:
        writer.close()
    except BaseException as error:
        state["evidence"] = "INCOMPLETE"
        cleanup_errors.append(failure(error, "WITNESS_CLOSE"))
    writer.write_once("H_STDOUT.raw", bytes(streams["H_STDOUT.raw"]), raw=True)
    writer.write_once("H_STDERR.raw", bytes(streams["H_STDERR.raw"]), raw=True)
    state["CLEANUP_CONFIRMED"] = bool(state.get("NATIVE_CLEANUP_CONFIRMED")) and writer.closed()
    if state["execution"] == "LOCAL_EXPECTATIONS_OBSERVED" and not cleanup_errors and state["CLEANUP_CONFIRMED"]:
        state["evidence"] = "LOCAL_PROTOCOLS_ROOT_TAIL_PENDING"
        state["resource"] = "WITHIN_EXPLICIT_COUNTER_MODEL"
    receipt = {"state": state, "error": error_record, "cleanup_errors": cleanup_errors,
        "host": identity, "worker_identity_basis": state.get("worker_identity_basis", "UNKNOWN"),
        "witness_prefix": dict(writer.prefix), "file_protocols_before_receipt": writer.records,
        "counter_snapshot_before_receipt": dict(budget.used), "Native_counts": native.calls,
        "pending_native_acknowledgements": native.pending_api, "ownership_unknown": native.ownership_unknown,
        "native_return_slots_pending": len(native.native_return_slots),
        "native_creation_slot": helper.creation_slot_receipt(native),
        "H_native_exit": "UNKNOWN_UNTIL_ROOT", "receipt_own_write_close": "UNKNOWN_WITHIN_RECEIPT",
        "stream_eof": native.stream_eof, "stream_read_requests": native.stream_requests,
        "bootstrap": IO_STATE.get("bootstrap"), "protection_requests_before_final_close": protection.ledger.events,
        "ROOT_tail_required": True, "complete_success": False, "physical_object_identity_proved": False,
        "TOCTOU_resistance_proved": False, "strict120_proved": False, "original28_and54": "NOT_RUN"}
    writer.write_once("H_RECEIPT.json", receipt)
    protection.close()
    helper.final_account("H", budget, protection, io_call)
    local_ok = state["execution"] == "LOCAL_EXPECTATIONS_OBSERVED" and state["CLEANUP_CONFIRMED"] and not cleanup_errors
    return 0 if local_ok else 1


def parser():
    result = argparse.ArgumentParser(add_help=False)
    result.add_argument("--master-policy", required=True)
    result.add_argument("--root-ticket", required=True)
    result.add_argument("--root-digest-stdin", action="store_true", required=True)
    return result


def read_root_digest():
    return _DIRECT_COMPONENTS["bootstrap"].read_root_digest(
        IO_STATE, io_call, _DIRECT_COMPONENTS["backend"], require, sys.stdin)


def main(argv=None):
    if _DIRECT_COMPONENTS is None:
        raise RuntimeError("DIRECT_COMPONENTS_UNQUALIFIED")
    runtime()
    args = parser().parse_args(argv)
    digest = read_root_digest()
    master = admit(args.master_policy, args.root_ticket, digest)
    return run(master)


if __name__ == "__main__":
    raise SystemExit(main())

