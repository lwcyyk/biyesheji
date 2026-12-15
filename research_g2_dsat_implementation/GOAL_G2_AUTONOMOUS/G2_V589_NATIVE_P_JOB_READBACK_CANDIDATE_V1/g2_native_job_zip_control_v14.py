"""R58 synthetic Job qualification source. Static assembly only; no run granted.

One future scenario, three Jobs, three synthetic children. All imports, reads,
Native loading and execution are behind main. This module has no pytest cases.
Controller observations and child protocol statements retain separate provenance.
"""

SELF = r'D:\G2-CC02-FormalHostCode-V1\g2_native_job_zip_control_v14.py'
PROJECT = r"D:\毕业设计\auth-lifecycle"
BASE = r"D:\毕业设计\research_g2_dsat_implementation"
OUTPUT = BASE + r'\g2_supervised_native_qualification_runs\job_semantics_001'
PYTHON = r"D:\G2-CC02-FormalHostCode-V1\G2_PY312_MINZIP_V1\python.exe"
PYTHON_SHA = "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"
IMPLEMENTATION_AUTH = r"C:\Users\a1887\.codex\attachments\2ef5dfc9-9c38-4ebf-8dab-cc4d78d7f0eb\已粘贴的文本.txt"
IMPLEMENTATION_SHA = "866c30950d8f97577c036d7a7911d94ed8b74d9e9694c0b75ff14b1e89abf607"
SCENARIO = "R58-NQ-ONE-BARRIER-ANCESTOR-TERMINATE"
ROLES = ("P", "H_s", "L_s", "W_s")
FILES = ("SOURCE_AND_PLATFORM_LOCK.json", "NATIVE_CALL_WITNESS.jsonl",
         "PROCESS_AND_JOB_IDENTITIES.json", "OWNERSHIP_LEDGER.json",
         "EXIT_AND_CLEANUP.json", "PROBE_RECEIPT.json", "stdout.raw", "stderr.raw")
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
RESOURCE_UNITS = (
    "vector: injected raises, variants, clock reads/transitions and host control actions; distinct dimensions",
    "counts by owner and API operation; source bytes distinct from file write bytes/physical I/O",
    "counts: created totals/live peaks, streams/handles/Job/processes, byte buffers",
    "new directory count; retained coexistence",
    "bytes: per-process peak Working Set/RSS, private commit and Job commit distinct",
    "bytes returned/accepted by payload write calls, cumulative across all owners",
    "canonical serialized bytes per required artifact/record; completeness separate from guard",
    "seconds from authoritative epochs; attempts/polls and confirmed exits/cleanup",
)
DEFAULT_APPROVED_LIMITS = (None, None, None, None, None, None, None, None)
NATIVE_PROBE_AUTHORIZED = False
EXECUTION_AUTHORIZED = False
MAX_JOBS = 3
MAX_SYNTHETIC_CHILDREN_TOTAL = 3
MAX_EVIDENCE_BYTES = 2097152
MAX_SOURCE_READ_BYTES = 33554432
MAX_EXPLICIT_IO_CALLS = 10000


class Refusal(RuntimeError):
    pass


def need(condition, label):
    if not condition:
        raise Refusal(label)


def runtime():
    global argparse, hashlib, json, os, Path, stat, struct, sys
    global time, traceback, threading, queue, INPUT, WRITE, ROLE_BUS
    global SOURCE_IO, SOURCE_ZIP, SOURCE_FILE_OPEN, SOURCE_FILE_VIEW
    import argparse, json, os, stat, struct, sys, ast
    import _io as SOURCE_IO, zipimport as SOURCE_ZIP, linecache
    import io as source_file_io
    import _sha2
    hashlib = type("R62BuiltinSHA256", (), {"sha256": staticmethod(_sha2.sha256)})
    import time, traceback, threading, queue
    from pathlib import Path
    INPUT = {"calls": 0, "bytes": 0, "meter": None,
             "_source_raw": {}, "_source_lines": {}, "_source_view_state": "NOT_PREPARED",
             "_source_view_bytes": 0, "_source_view_line_count": 0}
    # Qualified sources stay immutable through the independently held pins.
    # Before that proof, the standard traceback still retains frames/locations;
    # the existing pre-Writer INCOMPLETE evidence path remains authoritative.
    linecache.getlines = _source_view_lines
    linecache.checkcache = lambda filename=None: None
    # Match only the measured original C traceback reader. Path.open's
    # full signature and all forensic raw reads retain their original path.
    SOURCE_FILE_OPEN = getattr(source_file_io.open, "_g2_original_source_open", source_file_io.open)
    _source_view_file_open._g2_original_source_open = SOURCE_FILE_OPEN
    # The unchanged C formatter requires a real readonly fd for encoding
    # detection and its lseek. Its subsequent line reads use paid raw bytes.
    class SourceFileView(SOURCE_IO.BytesIO):
        def __init__(self, data, source_file):
            super().__init__(data)
            self._source_file = source_file

        def fileno(self):
            return self._source_file.fileno()

        def close(self):
            source_file = getattr(self, "_source_file", None)
            self._source_file = None
            try:
                if source_file is not None:
                    source_file.close()
            finally:
                super().close()

    SOURCE_FILE_VIEW = SourceFileView
    source_file_io.open = _source_view_file_open
    WRITE = None
    ROLE_BUS = None


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode("utf-8") + b"\n"


def plain_path(value, category="control"):
    text = os.fspath(value)
    need(type(text) is str and text and "\x00" not in text, "PATH_TYPE")
    need(not ("/" in text and "\\" in text), "MIXED_PATH_SEPARATORS")
    raw = text.replace("/", "\\")
    need(not raw.startswith("\\\\"), "DEVICE_OR_UNC_PATH")
    drive, tail = os.path.splitdrive(raw)
    need(len(drive) == 2 and drive[1] == ":" and tail.startswith("\\"), "ABSOLUTE_PATH")
    for part in tail.split("\\"):
        need(part != "..", "PATH_TRAVERSAL")
        if not part or part == ".":
            continue
        need(not part.endswith((".", " ")) and
             all(ord(c) >= 32 and c not in '<>:"|?*' for c in part), "AMBIGUOUS_PATH")
        name = part.split(".", 1)[0].upper()
        need(name not in ("CON", "NUL", "AUX", "PRN", "CONIN$", "CONOUT$", "CLOCK$") and
             not (name[:3] in ("COM", "LPT") and name[3:] in tuple("0123456789¹²³")), "DEVICE_PATH")
    path = Path(os.path.normpath(raw))
    if category == "control":
        need(path.is_relative_to(Path(BASE)) and path.suffix == ".json", "CONTROL_SCOPE")
    elif category == "output":
        need(path == Path(OUTPUT).parent or path == Path(OUTPUT) or
             (path.parent == Path(OUTPUT) and path.name in FILES), "OUTPUT_SCOPE")
    else:
        need(str(path) in (SELF, PYTHON, IMPLEMENTATION_AUTH, DIRECT_ABI_BINARY) or
             path.is_relative_to(Path(PYTHON).parent) or
             path.is_relative_to(Path(DIRECT_CACHE_PREFIX)) or
             (path.parent == Path(r"C:\Windows\System32") and path.suffix.lower() == ".dll") or
             path.is_relative_to(Path(BASE)), "SOURCE_SCOPE")
    return path


def io(operation, action, *args, **kwargs):
    meter = INPUT["meter"]
    INPUT["calls"] += 1
    need(INPUT["calls"] <= min(MAX_EXPLICIT_IO_CALLS, INPUT.get("pending_calls", MAX_EXPLICIT_IO_CALLS)),
         "MAX_READ_CALLS_EXCEEDED")
    if meter is not None:
        meter.admit(cleanup=operation.startswith("write") or operation.endswith("close"),
                    collection=operation.startswith("read") or operation in ("stat", "lstat"))
        meter.take("io")
    if operation == "mkdir":
        # CPython3.12.14 on Windows implements mode0700 as a protected
        # creator/administrator directory. Historical parents stay intact.
        kwargs = dict(kwargs, mode=0o700)
    if operation == "read":
        need(len(args) == 1 and type(args[0]) is int and args[0] >= 0,
             "READ_REQUEST_TYPE")
        requested = args[0]
        if meter is not None:
            meter.take("read_bytes", requested)
        INPUT["bytes"] += requested
        need(INPUT["bytes"] <= min(MAX_SOURCE_READ_BYTES,
             INPUT.get("pending_bytes", MAX_SOURCE_READ_BYTES)), "SOURCE_READ_CAPACITY")
    return action(*args, **kwargs)


def path_metadata(path, allow_new=False):
    for item in reversed((path, *path.parents)):
        try:
            info = io("lstat", item.lstat)
        except FileNotFoundError:
            need(allow_new and item in (path, path.parent), "MISSING_PATH")
            continue
        need(not stat.S_ISLNK(info.st_mode) and not(getattr(info, "st_file_attributes", 0) & 0x400),
             "REPARSE_REJECTED")


def read_input(name, category="control", maximum=2097152):
    path = plain_path(name, category)
    path_metadata(path)
    before = io("stat", path.stat)
    remaining = min(MAX_SOURCE_READ_BYTES, INPUT.get("pending_bytes", MAX_SOURCE_READ_BYTES)) - INPUT["bytes"]
    if INPUT["meter"] is not None:
        remaining = min(remaining, INPUT["meter"].limits["read_bytes"] - INPUT["meter"].used["read_bytes"])
    need(stat.S_ISREG(before.st_mode) and 0 <= before.st_size <= maximum and
         before.st_size <= remaining, "SOURCE_READ_CAPACITY")
    stream = io("read.open", path.open, "rb", buffering=0)
    try:
        raw = io("read", stream.read, min(before.st_size + 1, remaining))
    finally:
        io("read.close", stream.close)
    after = io("stat", path.stat)
    need(len(raw) == before.st_size and
         (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) ==
         (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns), "SOURCE_IDENTITY_UNKNOWN")
    return raw


def pinned(reference, category="control"):
    need(type(reference) is dict and set(reference) == {"path", "sha256", "bytes"}, "EXACT_PIN")
    need(type(reference["bytes"]) is int and 0 <= reference["bytes"] <= MAX_SOURCE_READ_BYTES, "PIN_SIZE")
    raw = read_input(reference["path"], category, reference["bytes"])
    need(len(raw) == reference["bytes"] and
         hashlib.sha256(raw).hexdigest() == reference["sha256"], "SOURCE_LOCK_MISMATCH")
    if reference["path"] in (SELF, str(Path(PYTHON).parent / "stdlib.zip")):
        INPUT["_source_raw"][reference["path"]] = raw
    return raw


def verify_module_origins(policy):
    # Logical origins are checked here. The protected independent launcher
    # owns full physical publication, source pins and bootstrap continuity.
    import zipimport
    certificate = policy["_origin"]
    files = {x["path"] for x in certificate["files"]}
    frozen = set(certificate["frozen_modules"])
    archive = certificate.get("code_archive")
    provider = certificate.get("frozen_code_provider")
    archive_path = Path(PYTHON).parent / "stdlib.zip"
    provider_path = Path(PYTHON).parent / "python312.dll"
    need(type(archive) is dict and archive.get("path") == str(archive_path)
         and archive.get("path") in files and archive.get("sha256") ==
         "002cb3205697f247004dd442834b7686a78a989e2c561c8e764af4b914ef2e26",
         "STANDARD_CODE_ARCHIVE_REFERENCE")
    need(type(provider) is dict and provider.get("path") == str(provider_path)
         and provider.get("authority") == "INDEPENDENT_PINNED_PE_AND_IMMUTABLE_NAMESPACE",
         "FROZEN_CODE_PROVIDER_REFERENCE")
    members = set(archive.get("members", []))
    need(members and len(members) <= 4096 and all(type(s) is str and s and
         "\\" not in s and not s.startswith("/") and ".." not in s.split("/")
         for s in members), "STANDARD_ARCHIVE_MEMBER_SET")
    for name, module in tuple(sys.modules.items()):
        spec = getattr(module, "__spec__", None)
        origin = getattr(spec, "origin", None)
        if origin == "frozen":
            need(name in frozen, "FROZEN_MODULE_ORIGIN_UNKNOWN")
            # __file__ is a source-location hint for frozen code. Its executed
            # bytes are in the independently pinned interpreter PE.
            continue
        location = getattr(module, "__file__", None)
        loader = getattr(spec, "loader", None)
        if isinstance(loader, zipimport.zipimporter):
            need(Path(loader.archive) == archive_path and type(location) is str
                 and type(origin) is str and Path(location) == Path(origin),
                 "ZIP_IMPORTER_ORIGIN_BINDING")
            prefix = str(archive_path) + "\\"
            need(location.startswith(prefix), "ZIP_MEMBER_NAMESPACE")
            member = location[len(prefix):].replace("\\", "/")
            need(member in members, "ZIP_MEMBER_SOURCE_UNDECLARED")
            continue
        if location and Path(location).is_absolute():
            need(str(Path(location)) in files or str(Path(location)) == SELF,
                 "MODULE_ORIGIN_UNKNOWN")
        cache = getattr(module, "__cached__", None)
        if cache:
            path = plain_path(cache, "source")
            if io("stat", path.exists):
                need(str(path) in files, "CACHE_ORIGIN_UNKNOWN")



def admit(args):
    need(args.policy is not None, "RESOURCE_LIMIT_NOT_APPROVED")
    evidence_state = INPUT["cc01_input_state"]
    evidence_state["policy_raw"] = "EVIDENCE_UNKNOWN"
    raw = read_input(args.policy)
    evidence_state.update(policy_raw="RAW_CAPTURED", policy_observed_bytes=len(raw))
    need(len(raw) <= 128000, "CC01_INPUT_DOMAIN_EXCEEDED")
    policy = json.loads(raw)
    rows = policy.get("resources", [])
    need(len(rows) == 8, "RESOURCE_LIMIT_NOT_APPROVED")
    for i, row in enumerate(rows):
        need(row.get("resource_id") == "R" + str(i + 1) and
             row.get("original_name") == RESOURCE_NAMES[i] and
             row.get("unit") == RESOURCE_UNITS[i] and
             row.get("approval_status") == "APPROVED" and
             type(row.get("approved_limit")) is dict and row["approved_limit"],
             "RESOURCE_LIMIT_NOT_APPROVED")
    bootstrap_limit = rows[1]["approved_limit"].get(args.role, {})
    need(all(type(bootstrap_limit.get(k)) is int and bootstrap_limit[k] > 0
             for k in ("io", "read_bytes")), "RESOURCE_LIMIT_NOT_APPROVED")
    INPUT["pending_calls"] = min(10000, bootstrap_limit["io"])
    INPUT["pending_bytes"] = min(33554432, bootstrap_limit["read_bytes"])
    need(INPUT["calls"] <= INPUT["pending_calls"] and INPUT["bytes"] <= INPUT["pending_bytes"],
         "PUBLIC_POLICY_BOOTSTRAP_OVER_APPROVED_ALLOCATION")
    need(policy.get("execution_authorized") is True and policy.get("native_probe_authorized") is True
         and policy.get("approved") is True, "NATIVE_PROBE_NOT_AUTHORIZED")
    need(args.approval is not None and args.approval_sha256 is not None, "DYNAMIC_APPROVAL_REQUIRED")
    evidence_state["approval_raw"] = "EVIDENCE_UNKNOWN"
    approval_raw = read_input(args.approval)
    evidence_state.update(approval_raw="RAW_CAPTURED", approval_observed_bytes=len(approval_raw))
    raw_pair_bytes = len(raw) + len(approval_raw)
    need(raw_pair_bytes <= 128000, "CC01_INPUT_DOMAIN_EXCEEDED")
    need(hashlib.sha256(approval_raw).hexdigest() == args.approval_sha256, "APPROVAL_PIN")
    approval = json.loads(approval_raw)
    need(approval.get("approved") is True and approval.get("action") == SCENARIO and
         approval.get("policy_sha256") == hashlib.sha256(raw).hexdigest() and
         approval.get("runs") == 1 and approval.get("automatic_reruns") == 0,
         "APPROVAL_SCOPE")
    need(policy.get("schema") == "r58-native-job-policy/1" and policy.get("scenario") == SCENARIO
         and policy.get("roles") == list(ROLES) and policy.get("max_jobs") == 3
         and policy.get("max_children_total") == 3 and policy.get("max_children_live") == 3
         and policy.get("runs") == 1 and policy.get("automatic_reruns") == 0,
         "FROZEN_SYNTHETIC_SCOPE")
    need(policy.get("output") == OUTPUT and os.getcwd() == PROJECT, "OUTPUT_OR_CWD_SCOPE")
    need(os.name == "nt" and sys.executable == PYTHON and sys.flags.isolated and
         sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode, "ISOLATED_PYTHON")
    need(hashlib.sha256(read_input(IMPLEMENTATION_AUTH, "source", 1048576)).hexdigest() ==
         IMPLEMENTATION_SHA, "IMPLEMENTATION_AUTHORIZATION_CHANGED")
    need(policy["source"]["path"] == SELF and Path(__file__).absolute() == Path(SELF), "SELF_PATH")
    pinned(policy["source"], "source")
    need(policy["python"]["path"] == PYTHON and policy["python"]["sha256"] == PYTHON_SHA, "PYTHON_PIN")
    python_bytes = pinned(policy["python"], "source")
    pe = struct.unpack_from("<I", python_bytes, 0x3C)[0]
    need(python_bytes[pe:pe + 4] == b"PE\0\0" and
         struct.unpack_from("<H", python_bytes, pe + 4)[0] == 0x8664, "AMD64_IMAGE_REQUIRED")
    origin = json.loads(pinned(policy["runtime_certificate"]))
    capacity = json.loads(pinned(policy["capacity_certificate"]))
    for cert in (origin, capacity):
        need(cert.get("approved") is True and cert.get("source_sha256") == policy["source"]["sha256"]
             and cert.get("scope") == SCENARIO, "CERTIFICATE_SCOPE")
    need(all(origin.get(k) is True for k in ("closure_verified", "physical_origin_verified",
         "bootstrap_and_shutdown_included", "documented_API_prerequisites_approved")), "SOURCE_ADMISSION_PENDING")
    need(all(capacity.get(k) is True for k in ("normal_complete", "failure_complete", "P37_complete",
         "whole_process_memory_bound", "pre_P_bootstrap_covered", "controller_tail_covered",
         "pipe_acceptance_bound", "reader_thread_costs_bound", "strict_deadline_failure_model_approved")),
         "ARTIFACT_CAPACITY_UNPROVEN")
    need(len(origin["files"]) <= 4096 and sum(x["bytes"] for x in origin["files"]) <=
         MAX_SOURCE_READ_BYTES, "SOURCE_CAPACITY_INCOMPATIBLE")
    for reference in origin["files"]:
        pinned(reference, "source")
    # Source/approval provenance is supplied by the protected independent launcher.
    # These comparisons do not establish physical loaded-origin on their own.
    platform = policy["platform"]
    need(type(platform.get("windows_build")) is int and platform["windows_build"] >= 10240
         and sys.getwindowsversion().build == platform["windows_build"] and
         platform.get("process_arch") == "AMD64" and platform.get("elevation") is False,
         "PLATFORM_BINDING_REQUIRED")
    need(policy.get("external_launch_coverage_approved") is True, "PRE_P_SUPERVISION_UNPROVEN")
    validate_limits(policy, rows, capacity, raw_pair_bytes)
    policy.update(_raw=raw, _approval_raw=approval_raw, _origin=origin,
                  _sha=hashlib.sha256(raw).hexdigest(),
                  _approval_sha=args.approval_sha256, _policy_path=str(plain_path(args.policy)),
                  _approval_path=str(plain_path(args.approval)))
    verify_module_origins(policy)
    _source_view_prepare(origin)
    return policy


def validate_limits(policy, rows, certificate, raw_pair_bytes):
    limits = [row["approved_limit"] for row in rows]
    for group, keys in ((limits[0], {"clock", "control", "messages"}),
                        (limits[1], {"io", "read_bytes", "native", "polls"})):
        need(set(group) == set(ROLES), "OWNER_ALLOCATION")
        for role in ROLES:
            need(set(group[role]) == keys and all(type(v) is int and v > 0
                 for v in group[role].values()), "POSITIVE_OWNER_LIMITS")
    need(sum(x["io"] for x in limits[1].values()) <= 10000 and
         sum(x["read_bytes"] for x in limits[1].values()) <= 33554432, "SOURCE_GUARD_INCREASE")
    need(limits[2]["jobs"] == 3 and limits[2]["children_total"] == 3 and
         limits[2]["children_live"] == 3 and limits[2]["reader_threads"] == 9 and
         limits[2]["watchdog_threads"] == 1 and
         type(limits[2]["queue_items"]) is int and limits[2]["queue_items"] > 0 and
         set(limits[2]["handles"]) == set(ROLES) and
         all(type(v) is int and 9 <= v <= 32 for v in limits[2]["handles"].values()), "OBJECT_SCOPE")
    need(limits[3] == {"new_directories": 2}, "DIRECTORY_SCOPE")
    need(set(limits[4]["per_role"]) == set(ROLES) and
         all(set(x) == {"working_set_bytes", "commit_bytes"} and
             all(type(v) is int and v > 0 for v in x.values()) for x in limits[4]["per_role"].values())
         and type(limits[4]["tree_commit_bytes"]) is int and limits[4]["tree_commit_bytes"] > 0,
         "MEMORY_BOUND_REQUIRED")
    need(set(limits[5]["per_role"]) == set(ROLES) and
         all(type(v) is int and v > 0 for v in limits[5]["per_role"].values()) and
         type(limits[5]["joint_payload_bytes"]) is int and
         sum(limits[5]["per_role"].values()) <= limits[5]["joint_payload_bytes"] <= 2097152,
         "PAYLOAD_ALLOCATION")
    need(set(limits[6]["artifact_caps"]) == set(FILES) and
         all(type(v) is int and v > 0 for v in limits[6]["artifact_caps"].values()) and
         sum(limits[6]["artifact_caps"].values()) <= 2097152 and
         type(limits[6]["frame_bytes"]) is int and
         type(limits[6]["failure_reserve_bytes"]) is int and
         0 < limits[6]["frame_bytes"] <= 65536 and
         0 < limits[6]["failure_reserve_bytes"] < limits[6]["artifact_caps"]["NATIVE_CALL_WITNESS.jsonl"],
         "ARTIFACT_CAPACITY_UNPROVEN")
    need(all(type(v) is int for v in limits[7].values()) and
         limits[7] == {"work_seconds": 20, "read_seconds": 25, "hard_seconds": 30,
         "outer_work_seconds": 90, "outer_read_seconds": 115, "outer_hard_seconds": 120,
         "runs": 1, "automatic_reruns": 0}, "NO_GRACE_OR_RERUN")
    need(certificate.get("approved_limits") == limits, "COST_CERTIFICATE_BINDING")
    need(type(policy.get("external_start_monotonic")) in (int, float), "EXTERNAL_EPOCH_REQUIRED")
    profile = {
        "profile_id": "R60-A-S128000-C4096-M4096-v1",
        "profile_sha256": "8a9b24926932669336e5a12f6c2e6886784842904646aaf4f7a72bc4ef5f4895",
        "event_id": "R61-CC01-APPROVE-001",
        "event_sha256": "0b426a74ccdff8a88c163d082afbac9100eb4861d44821f98a55feb5ace45ecd",
        "raw_pair_max_bytes": 128000,
        "empty_hex_context_max_bytes": 4096,
        "full_archive_manifest_refs_max_bytes": 4096,
        "inline_A_slice_proposal": 262144,
        "A_package_envelope_proposal": 655360,
        "global_evidence_bytes_unchanged": MAX_EVIDENCE_BYTES,
    }
    for claim in (policy.get("cc01_profile"), certificate.get("cc01_profile")):
        need(type(claim) is dict and claim == profile and
             all(type(claim[key]) is type(value) for key, value in profile.items()),
             "CC01_PROFILE_MISMATCH")
    need(raw_pair_bytes <= profile["raw_pair_max_bytes"], "CC01_INPUT_DOMAIN_EXCEEDED")
    decision_pin = {
        "path": BASE + r"\2026-11-18_r61\R61_CC01_DECISION_RECORD.json",
        "bytes": 8792,
        "sha256": "073acf19fef7ea98ae655cb0ff191597bdeddb13fce8c3bafda92b22eefe9824",
    }
    try:
        decision = json.loads(pinned(decision_pin, "control"))
    except Exception as error:
        raise Refusal("CC01_APPROVAL_UNVERIFIED") from error
    events = decision["approval_events"]
    need(decision["user_decision_received"] is True and
         decision["CC01_USER_DECISION"] == "APPROVE" and
         decision["CC01_PRINCIPLE_OR_CONTRACT_APPROVED"] is True and len(events) == 1 and
         events[0]["event_id"] == profile["event_id"] and events[0]["decision"] == "APPROVE" and
         events[0]["profile_id"] == profile["profile_id"] and
         events[0]["profile_sha256"] == profile["profile_sha256"] and
         hashlib.sha256(canonical(events[0])).hexdigest() == profile["event_sha256"],
         "CC01_APPROVAL_UNVERIFIED")
    # The pinned decision, Policy and capacity certificate bind the same profile.
    # The certificate does not need a hash of the Policy that already pins it.
    policy["_cc01_profile"] = profile


class Meter:
    def __init__(self, policy, role):
        self.policy, self.role = policy, role
        rows = [r["approved_limit"] for r in policy["resources"]]
        self.limits = dict(rows[0][role], **rows[1][role], payload=rows[5]["per_role"][role])
        if role == "P":
            reserve = policy["supervision"]["reserved_from_P"]
            for name in self.limits:
                need(type(reserve.get(name)) is int and 0 <= reserve[name] < self.limits[name],
                     "EXTERNAL_OWNER_RESERVATION_REQUIRED")
                self.limits[name] -= reserve[name]
        self.used = {k: 0 for k in self.limits}
        self.lock = threading.RLock()
        self.start = policy["external_start_monotonic"]
        self.take("io", INPUT["calls"])
        self.take("read_bytes", INPUT["bytes"])

    def take(self, name, amount=1):
        with self.lock:
            need(type(amount) is int and amount >= 0, "COUNTER_TYPE")
            self.used[name] += amount
            need(self.used[name] <= self.limits[name], "RESOURCE_BUDGET_EXCEEDED/" + name)

    def now(self):
        self.take("clock")
        return time.monotonic()

    def admit(self, cleanup=False, collection=False):
        bound = 30 if cleanup else 25 if collection else 20
        now = self.now()
        need(now < self.start + bound, "PHASE_CUTOFF_UNCONFIRMED")
        return now


def diagnostic(error):
    record = {"status": "ERROR", "complete": False, "type": type(error).__name__}
    try:
        for key in ("args", "errno", "winerror", "filename", "filename2", "strerror"):
            value = getattr(error, key, None)
            canonical(value)
            record[key] = value
        record["args_container_type"] = type(error.args).__name__
        record["full_traceback"] = "".join(traceback.format_exception(type(error), error, error.__traceback__))
        canonical(record)
        record["complete"] = True
    except BaseException:
        record["diagnostic_status"] = "FULL_ORIGINAL_ERROR_UNAVAILABLE"
    return record


class Evidence:
    def __init__(self, policy, meter):
        global WRITE
        self.policy, self.meter = policy, meter
        self.context = {"run_id": policy["run_id"], "source_digest": policy["source"]["sha256"],
                        "policy_digest": policy["_sha"], "windows_build": policy["platform"]["windows_build"],
                        "Python_version": sys.version, "process_arch": "AMD64",
                        "controller": "UNKNOWN_PRE_IDENTITY"}
        self.caps = policy["resources"][6]["approved_limit"]["artifact_caps"]
        self.claims, self.records, self.lock = set(), {}, threading.RLock()
        self.streams, self.prefix = {}, {"confirmed": 0, "unknown": 0}
        WRITE = self
        root = plain_path(OUTPUT, "output")
        path_metadata(root, allow_new=True)
        need(not io("exists", root.parent.exists) and not io("exists", root.exists), "RUN_ALREADY_CLAIMED")
        io("mkdir", root.parent.mkdir)
        io("mkdir", root.mkdir)
        self.witness = self.open("NATIVE_CALL_WITNESS.jsonl")
        # Reserve every output stream during work admission. Late failure
        # publication then needs no new metadata/read/open after collection ends.
        for name in FILES:
            if name != "NATIVE_CALL_WITNESS.jsonl":
                self.open(name)

    def open(self, name):
        need(name in FILES and name not in self.claims, "ARTIFACT_ONCE")
        self.claims.add(name)
        path = plain_path(Path(OUTPUT) / name, "output")
        path_metadata(path, allow_new=True)
        stream = io("write.open", path.open, "xb", buffering=0)
        self.streams[name] = {"stream": stream, "close_attempted": False}
        return stream

    def write(self, name, data):
        if name.endswith(".json"):
            value = json.loads(data)
            need(type(value) is dict, "JSON_OBJECT_ARTIFACT")
            if name == "OWNERSHIP_LEDGER.json":
                value["external_supervision"] = self.policy["supervision"]
            data = canonical(dict(self.context, **value))
        need(type(data) is bytes and len(data) <= self.caps[name], "ARTIFACT_CAPACITY_UNPROVEN")
        need(name != "NATIVE_CALL_WITNESS.jsonl" and name not in self.records, "ARTIFACT_ONCE")
        self.meter.take("payload", len(data))
        stream = self.streams[name]["stream"]
        need(not self.streams[name]["close_attempted"], "ARTIFACT_STREAM_UNAVAILABLE")
        rec = self.records[name] = {"requested": len(data), "returned": "UNKNOWN", "protocol": "UNKNOWN"}
        try:
            rec["returned"] = io("write", stream.write, data)
            need(rec["returned"] == len(data), "PARTIAL_WRITE")
            io("write.flush", stream.flush)
            io("write.fsync", os.fsync, stream.fileno())
        finally:
            self.close_stream(name)
        rec["protocol"] = "CONFIRMED"

    def event(self, value, final=False):
        with self.lock:
            data = canonical(dict(self.context, record=value,
                                  P_counter_snapshot_before_emission=dict(self.meter.used)))
            cap = self.caps["NATIVE_CALL_WITNESS.jsonl"]
            if not final:
                cap -= self.policy["resources"][6]["approved_limit"]["failure_reserve_bytes"]
            need(self.prefix["unknown"] == 0 and self.prefix["confirmed"] + len(data) <= cap,
                 "WITNESS_CAPACITY_OR_PREFIX_UNKNOWN")
            self.meter.take("payload", len(data))
            self.prefix["unknown"] += len(data)
            n = io("write", self.witness.write, data)
            need(n == len(data), "PARTIAL_WITNESS_WRITE")
            io("write.flush", self.witness.flush)
            io("write.fsync", os.fsync, self.witness.fileno())
            self.prefix["confirmed"] += len(data)
            self.prefix["unknown"] -= len(data)

    def close_stream(self, name):
        record = self.streams[name]
        need(not record["close_attempted"], "CLOSE_ALREADY_ATTEMPTED_UNKNOWN")
        record["close_attempted"] = True
        io("write.close", record["stream"].close)
        need(record["stream"].closed, "FILE_CLOSE_UNKNOWN")


# Direct ABI is an engineering replacement; no native API runs during import.
DIRECT_ABI_BINARY = r'D:\G2-CC02-FormalHostCode-V1\g2_platform_abi_935353e17715ad15_rx.cp312-win_amd64.pyd'
DIRECT_CACHE_PREFIX = 'D:\\G2-CC02-FormalHostCode-V1\\R62_FROZEN_EMPTY_CACHE_V1'

class _Buffer:
    def __init__(self, size, initial=b"", *, root=None, offset=0):
        self._size = size
        self._root = bytearray(size) if root is None else root
        self._offset = offset
        self._keep = []
        if initial:
            need(len(initial) <= size, "ABI_BUFFER_INITIAL_SIZE")
            self.view()[:len(initial)] = initial
    def view(self):
        return memoryview(self._root)[self._offset:self._offset+self._size]
    @property
    def raw(self):
        return bytes(self.view())

class _ScalarMeta(type):
    def __mul__(cls, count):
        class Array(_Buffer):
            _size = cls._size * count
            def __init__(self, *values, root=None, offset=0):
                super().__init__(type(self)._size, root=root, offset=offset)
                need(len(values) <= count, "ABI_ARRAY_INITIAL_SIZE")
                for i, value in enumerate(values):
                    self.view()[i*cls._size:(i+1)*cls._size] = (int(value)&((1<<(8*cls._size))-1)).to_bytes(cls._size,"little")
            def __getitem__(self, index):
                need(0 <= index < count, "ABI_ARRAY_INDEX")
                return int.from_bytes(self.view()[index*cls._size:(index+1)*cls._size],"little",signed=cls._signed)
        return Array

class _Scalar(_Buffer, metaclass=_ScalarMeta):
    _size, _signed = 8, False
    def __init__(self, value=0):
        super().__init__(type(self)._size)
        self.value = value
    @property
    def value(self):
        return int.from_bytes(self.view(),"little",signed=self._signed)
    @value.setter
    def value(self, value):
        self.view()[:] = (int(value)&((1<<(8*self._size))-1)).to_bytes(self._size,"little")

class _U32(_Scalar):
    _size = 4
class _I32(_U32):
    _signed = True
class _I64(_Scalar):
    _signed = True

class _Wide(_Buffer):
    def __init__(self, value):
        if type(value) is int:
            super().__init__(2*value)
        else:
            data = value.encode("utf-16-le") + bytes(2)
            super().__init__(len(data),data)
    @property
    def value(self):
        raw = self.raw
        end = next((i for i in range(0,len(raw),2) if raw[i:i+2] == bytes(2)),len(raw))
        return raw[:end].decode("utf-16-le")

class _Address:
    def __init__(self, backend, owner):
        self.owner, self.value = owner, backend.address(owner.view())
    def __int__(self):
        return self.value

class _Struct(_Buffer):
    _layout = {}
    def __init__(self, *values, root=None, offset=0):
        super().__init__(type(self)._size,root=root,offset=offset)
        for name,value in zip(self._layout,values):
            setattr(self,name,value)
    def __getattr__(self,name):
        offset,kind = self._layout[name]
        if issubclass(kind,_Struct) or not issubclass(kind,_Scalar):
            return kind(root=self._root,offset=self._offset+offset)
        return int.from_bytes(self.view()[offset:offset+kind._size],"little",signed=kind._signed)
    def __setattr__(self,name,value):
        if name.startswith("_"):
            object.__setattr__(self,name,value); return
        offset,kind = self._layout[name]
        if value is None: value=0
        if isinstance(value,_Address): self._keep.append(value.owner)
        self.view()[offset:offset+kind._size]=(int(value)&((1<<(8*kind._size))-1)).to_bytes(kind._size,"little")

def _struct(name,size,layout):
    return type(name,(_Struct,),{"_size":size,"_layout":layout})

class _DirectMemory:
    c_void_p = c_size_t = c_uint64 = _Scalar
    c_uint32, c_int32, c_int64 = _U32, _I32, _I64
    def __init__(self,backend): self.backend=backend
    @staticmethod
    def sizeof(value): return value._size
    @staticmethod
    def byref(value): return value.view()
    @staticmethod
    def create_unicode_buffer(value): return _Wide(value)
    @staticmethod
    def create_string_buffer(value,size=None):
        return _Buffer(value) if type(value) is int else _Buffer(len(value)+1 if size is None else size,value)
    def cast(self,value,target):
        need(target is _Scalar,"ABI_POINTER_CAST")
        return _Address(self.backend,value)
    @staticmethod
    def arguments(values):
        return tuple(v.view() if isinstance(v,_Buffer) else int(v) if isinstance(v,_Address) else v for v in values)

def _load_direct_abi(policy):
    import importlib.util
    need(sys.pycache_prefix == DIRECT_CACHE_PREFIX and sys.dont_write_bytecode, "IMMUTABLE_EMPTY_CACHE_PREFIX_REQUIRED")
    need(sys.version_info[:2] == (3,12) and sys.maxsize > 0xffffffff,"CP312_AMD64_ABI_REQUIRED")
    references=[v for v in policy["_origin"]["files"] if v["path"] == DIRECT_ABI_BINARY]
    need(len(references)==1,"DIRECT_ABI_EXACT_SOURCE_REQUIRED")
    reference=references[0]
    need(type(reference["bytes"]) is int and 0 < reference["bytes"] <= 704055,"DIRECT_ABI_SOURCE_SIZE")
    pinned(reference,"source")
    # The accepted source/authority package must independently establish the
    # physical immutable publication and mapped-image continuity before use.
    spec=importlib.util.spec_from_file_location("g2_platform_abi",DIRECT_ABI_BINARY)
    need(spec is not None and spec.loader is not None,"DIRECT_ABI_LOADER")
    backend=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=backend
    spec.loader.exec_module(backend)
    need(tuple(backend.API_NAMES) == PLATFORM_API_NAMES, "FIXED_PLATFORM_API_SURFACE")
    verify_module_origins(policy)
    return backend

PLATFORM_API_NAMES = ('CreateJobObjectW', 'SetInformationJobObject', 'QueryInformationJobObject', 'CreatePipe', 'SetHandleInformation', 'InitializeProcThreadAttributeList', 'UpdateProcThreadAttribute', 'DeleteProcThreadAttributeList', 'CreateProcessW', 'AssignProcessToJobObject', 'IsProcessInJob', 'GetCurrentProcess', 'GetProcessId', 'GetProcessTimes', 'QueryFullProcessImageNameW', 'ResumeThread', 'WaitForSingleObject', 'GetExitCodeProcess', 'TerminateJobObject', 'CloseHandle', 'OpenProcess', 'DuplicateHandle', 'ReadFile', 'WriteFile', 'CreateFileW', 'GetFileInformationByHandleEx', 'GetFinalPathNameByHandleW', 'GetKernelObjectSecurity', 'OpenProcessToken', 'GetTokenInformation', 'K32EnumProcessModulesEx', 'K32GetModuleFileNameExW', 'K32GetProcessMemoryInfo', 'GetProcessWorkingSetSizeEx', 'SetProcessWorkingSetSizeEx', 'PeekNamedPipe', 'GetFileType', 'TerminateProcess', 'GetHandleInformation', 'LookupPrivilegeValueW', 'AdjustTokenPrivileges')

# CPython3.12 subprocess.list2cmdline; Python Software Foundation License v2.
def _list2cmdline(seq):
    """
    Translate a sequence of arguments into a command line
    string, using the same rules as the MS C runtime:

    1) Arguments are delimited by white space, which is either a
       space or a tab.

    2) A string surrounded by double quotation marks is
       interpreted as a single argument, regardless of white space
       contained within.  A quoted string can be embedded in an
       argument.

    3) A double quotation mark preceded by a backslash is
       interpreted as a literal double quotation mark.

    4) Backslashes are interpreted literally, unless they
       immediately precede a double quotation mark.

    5) If backslashes immediately precede a double quotation mark,
       every pair of backslashes is interpreted as a literal
       backslash.  If the number of backslashes is odd, the last
       backslash escapes the next double quotation mark as
       described in rule 3.
    """
    result = []
    needquote = False
    for arg in map(os.fsdecode, seq):
        bs_buf = []
        if result:
            result.append(' ')
        needquote = ' ' in arg or '\t' in arg or (not arg)
        if needquote:
            result.append('"')
        for c in arg:
            if c == '\\':
                bs_buf.append(c)
            elif c == '"':
                result.append('\\' * len(bs_buf) * 2)
                bs_buf = []
                result.append('\\"')
            else:
                if bs_buf:
                    result.extend(bs_buf)
                    bs_buf = []
                result.append(c)
        if bs_buf:
            result.extend(bs_buf)
        if needquote:
            result.extend(bs_buf)
            result.append('"')
    return ''.join(result)

class Native:
    def __init__(self, policy, meter, evidence=None):
        global ctypes
        self._abi = _load_direct_abi(policy)
        ctypes = _DirectMemory(self._abi)
        verify_module_origins(policy)
        self.policy, self.meter, self.evidence = policy, meter, evidence
        self.owned, self.close_attempted, self.pending, self.log = {}, set(), {}, []
        self.io_results = []
        self.lock, self.fatal, self.ownership_unknown = threading.RLock(), [], False
        self.reader_threads, self.watchdogs, self.stop_requests = [], [], {}
        self.quarantined, self.deadline_stop = set(), False
        self.native_return_slots = {}
        self.return_slot_recovery_attempted = set()
        self.active_native_calls = set()
        self.actual_primary_token = None
        self._api_codes = {name:i for i,name in enumerate(self._abi.API_NAMES)}
        H,D,S,Q,B = _Scalar,_U32,_Scalar,_Scalar,_I32
        SA = _struct("SA",24,{"length":(0,D),"descriptor":(8,H),"inherit":(16,B)})
        FT = _struct("FT",8,{"low":(0,D),"high":(4,D)})
        IO = _struct("IO",48,{"v"+str(i):(8*i,Q) for i in range(6)})
        BASIC = _struct("BASIC",64,{"process_time":(0,_I64),"job_time":(8,_I64),"flags":(16,D),"min_ws":(24,S),"max_ws":(32,S),"active":(40,D),"affinity":(48,S),"priority":(56,D),"scheduling":(60,D)})
        EXT = _struct("EXT",144,{"basic":(0,BASIC),"io":(64,IO),"process_memory":(112,S),"job_memory":(120,S),"peak_process":(128,S),"peak_job":(136,S)})
        SI = _struct("SI",104,{"cb":(0,D),"reserved":(8,H),"desktop":(16,H),"title":(24,H),"x":(32,D),"y":(36,D),"xs":(40,D),"ys":(44,D),"xc":(48,D),"yc":(52,D),"fill":(56,D),"flags":(60,D),"show":(64,type("U16",(_Scalar,),{"_size":2})),"reserved2n":(66,type("U16B",(_Scalar,),{"_size":2})),"reserved2":(72,H),"stdin":(80,H),"stdout":(88,H),"stderr":(96,H)})
        SIX = _struct("SIX",112,{"base":(0,SI),"attributes":(104,H)})
        PI = _struct("PI",24,{"process":(0,H),"thread":(8,H),"pid":(16,D),"tid":(20,D)})
        ACCOUNT = _struct("ACCOUNT",48,{"u":(0,_I64),"k":(8,_I64),"pu":(16,_I64),"pk":(24,_I64),"faults":(32,D),"total":(36,D),"active":(40,D),"limited":(44,D)})
        PIDS = _struct("PIDS",32,{"assigned":(0,D),"listed":(4,D),"pids":(8,S*3)})
        self.SA,self.FT,self.EXT,self.SIX,self.PI,self.ACCOUNT,self.PIDS=SA,FT,EXT,SIX,PI,ACCOUNT,PIDS
        self.actual_primary_token = self.primary_token_metadata()
        need(self.actual_primary_token["type"] == 1 and self.actual_primary_token["elevation"] == 0,
             "ACTUAL_ORDINARY_PRIMARY_REQUIRED")
        self.actual_working_set = self.working_set_metadata()
        guard = self.policy["supervision"]
        need(self.actual_working_set["maximum"] == guard["working_set_max_bytes"]
             and self.actual_working_set["minimum"] == guard["working_set_min_bytes"]
             and self.actual_working_set["flags"] & 4 and not self.actual_working_set["flags"] & 8,
             "ACTUAL_INHERITED_WORKING_SET_GUARD")

    def primary_token_metadata(self):
        """Observe the actual primary token; manifest elevation never substitutes."""
        current = self.good("GetCurrentProcess")
        token = ctypes.c_void_p()
        self.good("OpenProcessToken", current, 8, ctypes.byref(token),
                  capture=lambda _: self.adopt(token.value, "actual-primary-query", "token"))
        facts = {}
        try:
            used = ctypes.c_uint32()
            for name, kind in (("type", 8), ("elevation", 20)):
                data = ctypes.create_string_buffer(8)
                self.good("GetTokenInformation", token.value, kind, data, 4, ctypes.byref(used))
                need(used.value == 4, "PRIMARY_TOKEN_FIELD_WIDTH")
                facts[name] = int.from_bytes(data.raw[:4], "little")
            data = ctypes.create_string_buffer(512)
            self.good("GetTokenInformation", token.value, 1, data, 512, ctypes.byref(used))
            pointer = int.from_bytes(data.raw[:8], "little")
            offset = pointer - self._abi.address(data.view())
            raw = data.raw[:used.value]
            need(0 <= offset <= len(raw)-8 and raw[offset] == 1, "TOKEN_USER_POINTER")
            count = raw[offset+1]
            need(count <= 15 and offset+8+4*count <= len(raw), "TOKEN_USER_SID_WIDTH")
            facts["user_sid"] = "S-1-" + str(int.from_bytes(raw[offset+2:offset+8], "big")) + "".join(
                "-"+str(int.from_bytes(raw[offset+8+i*4:offset+12+i*4], "little")) for i in range(count))
        finally:
            self.close(token.value)
        return facts

    def working_set_metadata(self):
        current = self.good("GetCurrentProcess")
        minimum, maximum, flags = ctypes.c_size_t(), ctypes.c_size_t(), ctypes.c_uint32()
        self.good("GetProcessWorkingSetSizeEx", current, ctypes.byref(minimum),
                  ctypes.byref(maximum), ctypes.byref(flags))
        return {"minimum": minimum.value, "maximum": maximum.value, "flags": flags.value}

    def process_memory_metadata(self, process, cleanup=False):
        data = ctypes.create_string_buffer(80)
        data.view()[:4] = (80).to_bytes(4, "little")
        self.good("K32GetProcessMemoryInfo", process, data, 80, cleanup=cleanup)
        raw = data.raw
        return {"peak_working":int.from_bytes(raw[8:16],"little"),
                "current_working":int.from_bytes(raw[16:24],"little"),
                "peak_commit":int.from_bytes(raw[64:72],"little"),
                "current_private":int.from_bytes(raw[72:80],"little")}

    def adopt(self, value, label, kind):
        need(value and int(value) != ctypes.c_void_p(-1).value, "INVALID_OWNED_HANDLE")
        handle = int(value)
        try:
            with self.lock:
                need(handle not in self.owned, "DUPLICATE_ACTIVE_OWNERSHIP")
                # A newly returned owned handle may reuse a retired numeric value.
                # Re-arm one-close tracking only at an explicit fresh adoption.
                self.close_attempted.discard(handle)
                self.owned[handle] = {"label": label, "kind": kind}
                need(len(self.owned) <= self.policy["resources"][2]["approved_limit"]["handles"][self.meter.role],
                     "HANDLE_BUDGET_EXCEEDED")
        except BaseException:
            self.ownership_unknown = True
            raise

    def call(self, name, *args, cleanup=False, capture=None, read_handle=None, observe=None):
        admitted = self.meter.admit(cleanup=cleanup)
        with self.lock:
            if not cleanup:
                need(self.meter.used["native"] + 96 < self.meter.limits["native"], "NATIVE_CLEANUP_RESERVE")
            self.meter.take("native")
            seq = self.meter.used["native"]
            record = {"api": name, "sequence": seq, "role": self.meter.role,
                      "returned": "UNKNOWN", "read_handle": read_handle, "cleanup": cleanup,
                      "admitted_monotonic": admitted, "returned_monotonic": "UNKNOWN"}
            self.pending[seq] = record
        slot = self._abi.Frame()
        arguments = ctypes.arguments(args)
        self.native_return_slots[seq] = slot
        with self.lock:
            self.active_native_calls.add(seq)
        try:
            self._abi.invoke(slot, self._api_codes[name], arguments)
            result, error = slot.result, slot.last_error
            # Register newly returned handles before any fallible evidence emission.
            if result and capture is not None:
                capture(result)
            owning = name in ("CreatePipe", "CreateProcessW", "CreateJobObjectW", "DuplicateHandle",
                              "OpenProcess", "CreateFileW", "OpenProcessToken")
            ambiguous_ownership = owning and (not result or
                (name == "CreateFileW" and result == (1 << 64) - 1))
            if ambiguous_ownership:
                self.ownership_unknown = True
            if observe is not None:
                observe(result, error)
            record.update(returned=None if result is None else int(result), last_error=error)
            record["returned_monotonic"] = self.meter.now()
            # Existing returned/error/ownership facts stay in their original fields.
            # Additional C slots persist when the native ownership result is unclear.
            if ambiguous_ownership:
                record["abi_return_slot"] = slot.snapshot()
            with self.lock:
                self._append_log_once(seq, record)
                self.pending.pop(seq, None)
            if self.evidence is not None:
                self.evidence.event({"origin": "P_NATIVE", "record": record}, final=cleanup)
            if not ambiguous_ownership:
                slot.ack()
                self.native_return_slots.pop(seq)
            return result, error
        finally:
            with self.lock:
                self.active_native_calls.discard(seq)

    def _append_log_once(self, sequence, record):
        with self.lock:
            for existing in self.log:
                if existing["sequence"] == sequence:
                    return
            self.log.append(record)

    def recover_returned_slots(self, *, final=False):
        recovered = []
        kinds = {0: ("Job",), 3: ("pipe", "pipe"),
                 8: ("process", "thread"), 20: ("observer_process",),
                 21: ("Job_query",), 24: ("file",), 28: ("token",)}
        for sequence, slot in tuple(self.native_return_slots.items()):
            with self.lock:
                if self.native_return_slots.get(sequence) is not slot:
                    continue
                if sequence in self.active_native_calls:
                    if final:
                        self.ownership_unknown = True
                        recovered.append({"sequence": sequence, "state": "PYTHON_CALL_ACTIVE",
                                          "saved": slot.snapshot(), "ownership_recovery": "DEFERRED"})
                    continue
                if sequence in self.return_slot_recovery_attempted:
                    continue
                saved = slot.snapshot()
                if saved["stage"] != 2:
                    self.ownership_unknown = True
                    recovered.append({"sequence": sequence, "state": "NATIVE_PENDING", "saved": saved})
                    continue
                self.return_slot_recovery_attempted.add(sequence)
                self.ownership_unknown = True  # Keep the original failed outcome.
                adopted = []
                if saved["effect"] == 2:
                    expected = kinds.get(saved["opcode"], ())
                    need(len(expected) == saved["handle_count"], "ABI_SAVED_OWNERSHIP_SHAPE")
                    for index, kind in enumerate(expected):
                        handle = saved["handle" + str(index)]
                        if handle not in self.owned:
                            self.adopt(handle, "ABI_RETURN_" + str(sequence) + "." + str(index), kind)
                            adopted.append(handle)
                record = self.pending.get(sequence)
                if record is not None:
                    record.update(returned=slot.result, last_error=slot.last_error,
                                  abi_return_slot=saved,
                                  returned_monotonic="UNKNOWN_RECOVERED_AFTER_EXCEPTION",
                                  recovered_after_exception=True)
                    self._append_log_once(sequence, record)
                    self.pending.pop(sequence, None)
                recovered.append({"sequence": sequence, "saved": saved, "newly_adopted": adopted,
                                  "argument_pins": "RETAINED_FOR_ORIGINAL_FAILURE_EVIDENCE"})
        return recovered

    def good(self, name, *args, **kwargs):
        value, error = self.call(name, *args, **kwargs)
        if not value:
            raise OSError(error, "R58_" + name)
        return value

    def close(self, handle):
        need(handle in self.owned and handle not in self.close_attempted, "OWNERSHIP_OR_CLOSE_UNKNOWN")
        need(handle not in self.quarantined, "JOB_CONTROL_QUARANTINED")
        need(not any(h == handle and t.is_alive() for t, h in self.reader_threads),
             "LIVE_READER_HANDLE_QUARANTINED")
        need(not any(h == handle and t.is_alive() for t, h in self.watchdogs),
             "LIVE_WATCHDOG_JOB_QUARANTINED")
        need(not any(r["read_handle"] == handle for r in self.pending.values()), "PENDING_READ_QUARANTINED")
        self.close_attempted.add(handle)
        self.good("CloseHandle", handle, cleanup=True)
        self.owned.pop(handle)

    def identity(self, process):
        pid = self.good("GetProcessId", process)
        times = [self.FT() for _ in range(4)]
        self.good("GetProcessTimes", process, *(ctypes.byref(t) for t in times))
        buf, count = ctypes.create_unicode_buffer(32768), ctypes.c_uint32(32768)
        self.good("QueryFullProcessImageNameW", process, 0, buf, ctypes.byref(count))
        need(Path(buf.value) == Path(PYTHON), "PROCESS_IMAGE_CHANGED")
        return {"pid": int(pid), "creation_ticks": times[0].low | (times[0].high << 32), "image": buf.value}

    def membership(self, process, job, expected=True):
        answer = ctypes.c_int32()
        self.good("IsProcessInJob", process, job, ctypes.byref(answer))
        need(bool(answer.value) == expected, "P_OUTSIDE_R_UNPROVEN" if not expected else "JOB_MEMBERSHIP_BLOCKED")
        return {"actual": bool(answer.value), "expected": expected, "process_handle": process,
                "job_handle": job, "provenance": self.meter.role + "_NATIVE_QUERY"}

    def inner_job_limits(self, active):
        memory = self.policy["resources"][4]["approved_limit"]
        limits = [row["commit_bytes"] for row in memory["per_role"].values()]
        tree_commit = memory["tree_commit_bytes"]
        size_t_max = (1 << 64) - 1  # The admitted Windows ABI uses eight-byte SIZE_T fields.
        need(type(active) is int and active in (1, 2, 3) and bool(limits) and
             all(type(value) is int and 0 < value <= size_t_max for value in (*limits, tree_commit)),
             "INNER_JOB_LIMIT_APPROVAL_WIDTH")
        flags = 0x2000 | 0x8 | 0x100 | 0x200
        return flags, active, max(limits), tree_commit

    def job(self, label, active):
        flags, process_limit, process_commit, tree_commit = self.inner_job_limits(active)
        handle = self.good("CreateJobObjectW", None, None,
                           capture=lambda h: self.adopt(h, label, "Job"))
        info = self.EXT()
        info.basic.flags, info.basic.active = flags, process_limit
        info.process_memory = process_commit
        info.job_memory = tree_commit
        self.good("SetInformationJobObject", handle, 9, ctypes.byref(info), ctypes.sizeof(info))
        return handle

    def verify_job(self, handle, active):
        flags, process_limit, process_commit, tree_commit = self.inner_job_limits(active)
        info, returned = self.EXT(), ctypes.c_uint32()
        width = ctypes.sizeof(info)
        self.good("QueryInformationJobObject", handle, 9, ctypes.byref(info), width, ctypes.byref(returned))
        need(returned.value == width and info.basic.flags == flags and info.basic.active == process_limit and
             info.process_memory == process_commit and info.job_memory == tree_commit, "JOB_LIMITS_CHANGED")

    def snapshot(self, job, cleanup=False):
        account, pids, n = self.ACCOUNT(), self.PIDS(), ctypes.c_uint32()
        self.good("QueryInformationJobObject", job, 1, ctypes.byref(account), ctypes.sizeof(account), ctypes.byref(n), cleanup=cleanup)
        self.good("QueryInformationJobObject", job, 3, ctypes.byref(pids), ctypes.sizeof(pids), ctypes.byref(n), cleanup=cleanup)
        need(pids.assigned == pids.listed and pids.listed <= 3, "JOB_PID_SET_INCOMPLETE")
        return {"active": account.active, "total": account.total, "limit_terminated": account.limited,
                "pids": [int(pids.pids[i]) for i in range(pids.listed)], "atomic_snapshot": False}

    def pipe(self, label, child_read=False):
        r, w = ctypes.c_void_p(), ctypes.c_void_p()
        sa = self.SA(ctypes.sizeof(self.SA), None, 1)
        self.good("CreatePipe", ctypes.byref(r), ctypes.byref(w), ctypes.byref(sa), 4096,
                  capture=lambda _: (self.adopt(r.value, label + ".r", "pipe"), self.adopt(w.value, label + ".w", "pipe")))
        self.good("SetHandleInformation", w.value if child_read else r.value, 1, 0)
        return int(r.value), int(w.value)

    def bytes_read(self, handle, count):
        data, n = ctypes.create_string_buffer(count), ctypes.c_uint32()
        record = {"operation": "ReadFile", "handle": handle, "requested": count, "returned": "UNKNOWN"}
        self.io_results.append(record)
        def observed(result, error):
            record.update(returned=int(n.value) if result else "UNKNOWN", last_error=error,
                          payload_hex=data.raw[:min(n.value, count)].hex() if result else "UNKNOWN")
        self.meter.take("read_bytes", count)
        ok, err = self.call("ReadFile", handle, data, count, ctypes.byref(n), None,
                            read_handle=handle, observe=observed)
        if not ok:
            if err == 109:
                return b""
            raise OSError(err, "R58_ReadFile")
        need(n.value <= count, "READ_COUNT")
        return data.raw[:n.value]

    def bytes_write(self, handle, raw):
        self.meter.take("payload", len(raw))
        data, n = ctypes.create_string_buffer(raw, len(raw)), ctypes.c_uint32()
        record = {"operation": "WriteFile", "handle": handle, "requested": len(raw),
                  "returned": "UNKNOWN", "original_payload_hex": raw.hex()}
        self.io_results.append(record)
        def observed(result, error):
            record.update(returned=int(n.value) if result else "UNKNOWN", last_error=error)
        self.good("WriteFile", handle, data, len(raw), ctypes.byref(n), None, observe=observed)
        need(n.value == len(raw), "PIPE_WRITE_UNCONFIRMED_NO_RETRY")

    def request_stop(self, job):
        with self.lock:
            if job in self.stop_requests:
                return self.stop_requests[job]
            record = {"TERMINATION_REQUESTED": True, "TERMINATION_API_RETURNED": False,
                      "error": None}
            self.stop_requests[job] = record
        try:
            self.good("TerminateJobObject", job, 1, cleanup=True)
            record["TERMINATION_API_RETURNED"] = True
        except BaseException as error:
            record["error"] = diagnostic(error)
        return record


class Bus:
    def __init__(self, native, policy, identity, nonce):
        global ROLE_BUS
        self.native, self.policy, self.identity, self.nonce = native, policy, identity, nonce
        self.queue = queue.Queue(policy["resources"][2]["approved_limit"]["queue_items"])
        self.readers, self.received, self.sequence = [], {}, {}
        self.raw_out, self.raw_err, self.emergency = bytearray(), bytearray(), []
        self.lock = threading.RLock()
        ROLE_BUS = self

    def capture_raw(self, name, raw):
        with self.lock:
            target = self.raw_err if name.endswith(".err") else self.raw_out
            cap_name = "stderr.raw" if name.endswith(".err") else "stdout.raw"
            if len(target) + len(raw) > self.policy["resources"][6]["approved_limit"]["artifact_caps"][cap_name]:
                self.emergency.append({"channel": name, "status": "RAW_CAPACITY_UNPROVEN",
                                       "full_refused_chunk_hex": raw.hex()})
                raise Refusal("RAW_CAPACITY_UNPROVEN")
            target.extend(raw)

    def send(self, handle, event, body):
        self.native.meter.take("messages")
        self.native.meter.take("control")
        with self.lock:
            self.sequence[handle] = self.sequence.get(handle, 0) + 1
            value = {"run_id": self.policy["run_id"], "nonce": self.nonce,
                     "source_digest": self.policy["source"]["sha256"], "policy_digest": self.policy["_sha"],
                     "role": self.native.meter.role, "identity": self.identity,
                     "windows_build": self.policy["platform"]["windows_build"],
                     "Python_version": sys.version, "process_arch": "AMD64",
                     "sequence": self.sequence[handle], "event": event, "body": body}
            raw = canonical(value)
            need(len(raw) <= self.policy["resources"][6]["approved_limit"]["frame_bytes"], "FRAME_CAPACITY_UNPROVEN")
            self.native.bytes_write(handle, len(raw).to_bytes(4, "little") + raw)

    def reader(self, name, handle, framed=True):
        def work():
            def exact(n):
                parts, total = [], 0
                while total < n:
                    item = self.native.bytes_read(handle, n - total)
                    if not item:
                        need(total == 0, "INCOMPLETE_PIPE_FRAME")
                        return b""
                    self.capture_raw(name, item)
                    parts.append(item)
                    total += len(item)
                return b"".join(parts)
            try:
                while True:
                    if framed:
                        prefix = exact(4)
                        if not prefix:
                            break
                        size = int.from_bytes(prefix, "little")
                        need(0 < size <= self.policy["resources"][6]["approved_limit"]["frame_bytes"], "FRAME_LENGTH")
                        raw = exact(size)
                        need(len(raw) == size, "INCOMPLETE_PIPE_FRAME")
                        value, wire = json.loads(raw), prefix + raw
                    else:
                        raw = self.native.bytes_read(handle, 4096)
                        if not raw:
                            break
                        self.capture_raw(name, raw)
                        value, wire = {"raw_stderr_hex": raw.hex()}, raw
                    self.native.meter.take("messages")
                    self.queue.put_nowait((name, value, wire))
                self.queue.put_nowait((name, {"EOF": True}, b""))
            except BaseException as error:
                # Keep the original error and available frame; no silent dropping.
                self.emergency.append({"channel": name, "error": diagnostic(error),
                                       "last_raw_hex": locals().get("raw", b"").hex()})
        thread = threading.Thread(target=work, name="R58-" + name, daemon=True)
        self.readers.append((thread, handle))
        self.native.reader_threads.append((thread, handle))
        thread.start()

    def receive(self):
        for _ in range(self.native.meter.limits["polls"]):
            need(not self.emergency, "PIPE_READER_FAILED")
            self.native.meter.admit()
            self.native.meter.take("polls")
            try:
                name, value, raw = self.queue.get(timeout=0.01)
            except queue.Empty:
                continue
            if "EOF" in value or "raw_stderr_hex" in value:
                return name, value, raw
            need(value["run_id"] == self.policy["run_id"] and value["nonce"] == self.nonce and
                 value["source_digest"] == self.policy["source"]["sha256"] and
                 value["policy_digest"] == self.policy["_sha"], "MESSAGE_BINDING")
            need(value["sequence"] == self.received.get(name, 0) + 1, "MESSAGE_SEQUENCE")
            self.received[name] = value["sequence"]
            return name, value, raw
        raise Refusal("POLL_BUDGET_EXHAUSTED")

    def join_after_stop(self):
        for thread, _ in self.readers:
            left = max(0, self.native.meter.start + 30 - self.native.meter.now())
            thread.join(min(left, 1))
        return [{"name": t.name, "alive": t.is_alive(), "handle": h} for t, h in self.readers]


def spawn(native, policy, role, job, birth_job):
    # One child per parent. Exact stdio inheritance, no Job handle inheritance.
    rin, win = native.pipe(role + ".stdin", True)
    rout, wout = native.pipe(role + ".stdout")
    rerr, werr = native.pipe(role + ".stderr")
    inherited = (ctypes.c_void_p * 3)(rin, wout, werr)
    jobs = (ctypes.c_void_p * 1)(job)
    size = ctypes.c_size_t()
    count = 2 if birth_job else 1
    ok, err = native.call("InitializeProcThreadAttributeList", None, count, 0, ctypes.byref(size))
    need(not ok and err == 122 and 0 < size.value <= 65536, "ATTRIBUTE_SIZE")
    storage = ctypes.create_string_buffer(size.value)
    initialized = False
    try:
        native.good("InitializeProcThreadAttributeList", storage, count, 0, ctypes.byref(size))
        initialized = True
        native.good("UpdateProcThreadAttribute", storage, 0, 0x20002, inherited, ctypes.sizeof(inherited), None, None)
        if birth_job:
            native.good("UpdateProcThreadAttribute", storage, 0, 0x2000D, jobs, ctypes.sizeof(jobs), None, None)
        startup, process = native.SIX(), native.PI()
        startup.base.cb, startup.base.flags = ctypes.sizeof(startup), 0x100
        startup.base.stdin, startup.base.stdout, startup.base.stderr = rin, wout, werr
        startup.attributes = ctypes.cast(storage, ctypes.c_void_p)
        argv = [PYTHON, "-I", "-S", "-B", "-X", "utf8", "-X", "pycache_prefix=" + DIRECT_CACHE_PREFIX, SELF, "--role", role,
                "--policy", policy["_policy_path"], "--approval", policy["_approval_path"],
                "--approval-sha256", policy["_approval_sha"], "--stdin-handle", str(rin),
                "--stdout-handle", str(wout), "--stderr-handle", str(werr)]
        cmd = ctypes.create_unicode_buffer(_list2cmdline(argv))
        env = ctypes.create_unicode_buffer("SystemRoot=C:\\Windows\0WINDIR=C:\\Windows\0\0")
        def capture(_):
            native.adopt(process.process, role, "process")
            native.adopt(process.thread, role, "thread")
        native.good("CreateProcessW", PYTHON, cmd, None, None, True,
                    0x4 | 0x80000 | 0x400 | 0x8, env, PROJECT,
                    ctypes.byref(startup), ctypes.byref(process), capture=capture)
        child = {"role": role, "process": int(process.process), "thread": int(process.thread),
                 "input": win, "output": rout, "error": rerr, "identity": native.identity(process.process),
                 "resumed": False}
        if not birth_job:
            native.good("AssignProcessToJobObject", job, child["process"])
        native.membership(child["process"], job)
        for handle in (rin, wout, werr):
            native.close(handle)
        return child
    finally:
        if initialized:
            native.call("DeleteProcThreadAttributeList", storage, cleanup=True)


def resume(native, bus, child, owned_job, bootstrap):
    native.membership(child["process"], owned_job)
    need(not child["resumed"], "RESUME_ONCE")
    count, _ = native.call("ResumeThread", child["thread"])
    need(count == 1, "SUSPEND_COUNT_UNKNOWN")
    child["resumed"] = True
    native.close(child["thread"])
    # Child only reads authenticated bootstrap until this packet arrives.
    # Sending after resume avoids relying on a pipe-size hint as capacity proof.
    bus.send(child["input"], "BOOTSTRAP", bootstrap)


def current_stdio(args):
    import msvcrt
    actual = tuple(msvcrt.get_osfhandle(s.fileno()) for s in (sys.stdin, sys.stdout, sys.stderr))
    need(actual == (args.stdin_handle, args.stdout_handle, args.stderr_handle), "INHERITED_STDIO_BINDING")
    return actual  # CRT owns these inherited entries; Native never closes them.


def unwrap(value, policy):
    chain = []
    while value.get("event") == "RELAY":
        chain.append(value["role"])
        raw = bytes.fromhex(value["body"]["wire_hex"])
        need(len(raw) >= 4 and int.from_bytes(raw[:4], "little") == len(raw) - 4, "RELAY_FRAME")
        child = json.loads(raw[4:])
        need(child["run_id"] == policy["run_id"] and child["policy_digest"] == policy["_sha"] and
             child["source_digest"] == policy["source"]["sha256"] and child["nonce"] == value["nonce"], "RELAY_BINDING")
        value = child
    return value, chain


def child_role(args, policy, meter):
    native = Native(policy, meter)
    handles = current_stdio(args)
    verify_module_origins(policy)
    me = native.identity(native.good("GetCurrentProcess"))
    claim = json.loads(read_input(Path(OUTPUT) / "SOURCE_AND_PLATFORM_LOCK.json"))
    need(claim["policy_digest"] == policy["_sha"] and claim["run_id"] == policy["run_id"], "CLAIM_BINDING")
    # Initial channel binding uses the committed nonce hash and inherited stdin.
    bus = Bus(native, policy, me, claim["nonce"])
    bus.reader("up", handles[0])
    _, packet, _ = bus.receive()
    need(packet.get("event") == "BOOTSTRAP" and packet["body"]["child"] == me and
         packet["body"]["role"] == args.role and packet["identity"]["pid"] == os.getppid() and
         packet["body"]["P"] == claim["controller"] and
         packet["role"] == {"H_s": "P", "L_s": "H_s", "W_s": "L_s"}[args.role],
         "CHILD_BOOTSTRAP_AUTHORITY")
    upstream_identity, upstream_role = packet["identity"], packet["role"]
    if args.role == "H_s":
        need(upstream_identity == claim["controller"], "CONTROLLER_IDENTITY_BINDING")
    if args.role == "W_s":
        native.membership(native.good("GetCurrentProcess"), None)
        bus.send(handles[1], "WORKER_READY", {"phase": "READY_WAITING", "native_prefix": native.log})
        while True:
            bus.receive()  # Frozen scenario issues no release command.
    label, active, next_role = ("O", 2, "L_s") if args.role == "H_s" else ("I", 1, "W_s")
    job, descendant = None, None
    try:
        job = native.job(label, active)
        descendant = spawn(native, policy, next_role, job, birth_job=args.role == "H_s")
        bus.reader("down", descendant["output"])
        bus.reader("down.err", descendant["error"], False)
        bus.send(handles[1], "CHILD_SUSPENDED", {"child": descendant["identity"], "role": next_role,
                 "job": label, "job_handle_in_parent": job, "parent": me, "native_prefix": native.log[:]})
        waiting_barrier, ready_worker = False, None
        while True:
            channel, value, wire = bus.receive()
            if channel == "up":
                need("event" in value and value["identity"] == upstream_identity and
                     value["role"] == upstream_role, "UPSTREAM_CLOSED_OR_IDENTITY_CHANGED")
                if value["event"] == "RESUME" and value["body"]["role"] == next_role:
                    need(value["body"]["identity"] == descendant["identity"], "RESUME_IDENTITY")
                    resume(native, bus, descendant, job,
                           {"child": descendant["identity"], "role": next_role, "P": claim["controller"]})
                elif args.role == "H_s" and value["event"] == "ARM_BARRIER":
                    need(waiting_barrier and value["body"]["worker"] == ready_worker,
                         "BARRIER_BEFORE_WORKER_READY")
                    # Latch begins before emission; afterward this role only awaits
                    # upstream input. P sends no progress command after this ack.
                    bus.send(handles[1], "HOST_BARRIER_LATCHED", {"phase": "NO_PROGRESS_REGION",
                             "child": descendant["identity"], "native_prefix": native.log[:]})
                    while True:
                        # No progress/release command belongs to the one frozen
                        # scenario. Any new message/EOF takes the failure path.
                        bus.receive()
                        raise Refusal("UNEXPECTED_BARRIER_ACTIVITY")
                else:
                    bus.send(descendant["input"], value["event"], value["body"])
            elif channel == "down":
                need("event" in value, "DESCENDANT_CHANNEL_CLOSED")
                event, _ = unwrap(value, policy)
                if event["event"] == "WORKER_READY":
                    waiting_barrier = True
                    ready_worker = event["identity"]
                bus.send(handles[1], "RELAY", {"wire_hex": wire.hex(),
                         "relay_identity": me, "descendant_resume_returned": descendant["resumed"],
                         "resume_native_records": [r for r in native.log if r["api"] == "ResumeThread"],
                         "provenance": "PINNED_CHILD_NATIVE_PREFIX"})
            else:
                bus.send(handles[1], "DESCENDANT_CHANNEL_FAILURE",
                         {"original_wire_hex": wire.hex(), "observation": value})
                raise Refusal("DESCENDANT_STDERR_OR_EXIT")
    finally:
        # If this role can still run, terminate its owned Job before closing.
        # Controller's retained ancestor R covers creator-death interruptions.
        cleanup(native, bus, job, [descendant] if descendant else [])


def import_process(native, identity, role):
    handle = native.good("OpenProcess", 0x100000 | 0x1000 | 0x40, False, identity["pid"],
                         capture=lambda h: native.adopt(h, role, "observer_process"))
    need(native.identity(handle) == identity, "OBSERVER_PROCESS_IDENTITY_CHANGED")
    return handle


def duplicate_query(native, process, handle_value, label):
    out = ctypes.c_void_p()
    current = native.good("GetCurrentProcess")
    native.good("DuplicateHandle", process, handle_value, current, ctypes.byref(out), 0x4, False, 0,
                capture=lambda _: native.adopt(out.value, label, "Job_query"))
    return int(out.value)


def observe_exit(native, child):
    result, _ = native.call("WaitForSingleObject", child["process"], 0, cleanup=True)
    need(result in (0, 258), "WAIT_FAILED")
    if result == 258:
        return False
    code = ctypes.c_uint32()
    native.good("GetExitCodeProcess", child["process"], ctypes.byref(code), cleanup=True)
    need(code.value != 259, "EXIT_UNKNOWN")
    child.update(exit_observed=True, exit_code=int(code.value))
    child["lifetime_memory"] = native.process_memory_metadata(child["process"], cleanup=True)
    role = child["role"]
    need(role in ROLES, "PARTIAL_ROLE_MEMORY_UNBOUND")
    bound = native.policy["resources"][4]["approved_limit"]["per_role"][role]
    need(child["lifetime_memory"]["peak_working"] <= bound["working_set_bytes"] and
         child["lifetime_memory"]["peak_commit"] <= bound["commit_bytes"], "ACTUAL_ROLE_LIFETIME_MEMORY")
    return True


def cleanup(native, bus, job, children, watchdog=None):
    record = {"TERMINATION_REQUESTED": False, "TERMINATION_API_RETURNED": False,
              "PROCESS_EXIT_OBSERVED": False, "JOB_EMPTY_CONFIRMED": False,
              "CLEANUP_CONFIRMED": False, "errors": []}
    try:
        record["abi_return_slot_recovery"] = native.recover_returned_slots()
    except BaseException as error:
        native.ownership_unknown = True
        record["errors"].append(diagnostic(error))
    # Include process handles captured before spawn/import returned to its caller.
    # A partial identity stays UNKNOWN; retained handle exits remain observable.
    known = {c["process"] for c in children}
    for handle, owner in tuple(native.owned.items()):
        if owner["kind"] in ("process", "observer_process") and handle not in known:
            children.append({"role": owner["label"], "process": handle,
                             "identity": "UNKNOWN_PARTIAL_CREATION", "partial_creation": True})
            known.add(handle)
    if job is not None:
        try:
            stop = native.request_stop(job)
            record["TERMINATION_REQUESTED"] = stop["TERMINATION_REQUESTED"]
            record["TERMINATION_API_RETURNED"] = stop["TERMINATION_API_RETURNED"]
            if stop["error"] is not None:
                record["errors"].append(stop["error"])
            need(stop["TERMINATION_API_RETURNED"], "TERMINATION_ACK_UNKNOWN_NO_RETRY")
        except BaseException as error:
            record["errors"].append(diagnostic(error))
    for child in children:
        try:
            for _ in range(native.meter.limits["polls"]):
                native.meter.admit(cleanup=True)
                native.meter.take("polls")
                if observe_exit(native, child):
                    break
                waited, _ = native.call("WaitForSingleObject", child["process"], 10, cleanup=True)
                need(waited in (0, 258), "WAIT_FAILED")
            need(child.get("exit_observed") is True, "EXIT_UNKNOWN")
        except BaseException as error:
            record["errors"].append(diagnostic(error))
    record["PROCESS_EXIT_OBSERVED"] = bool(children) and all(c.get("exit_observed") for c in children)
    try:
        readers = bus.join_after_stop()
        record["readers"] = readers
        need(not any(x["alive"] for x in readers), "PIPE_READ_REAP_UNKNOWN")
    except BaseException as error:
        record["errors"].append(diagnostic(error))
    if watchdog is not None:
        finished, thread = watchdog
        finished.set()
        try:
            left = max(0, native.meter.start + 30 - native.meter.now())
            thread.join(min(left, 1))
            need(not thread.is_alive(), "CONTROLLER_WATCHDOG_REAP_UNKNOWN")
        except BaseException as error:
            record["errors"].append(diagnostic(error))
    # Retained process handles are closed after exit observations. Job/query
    # handles remain for a final accounting observation where available.
    for handle, owner in tuple(native.owned.items()):
        if owner["kind"] in ("Job", "Job_query"):
            continue
        try:
            native.close(handle)
        except BaseException as error:
            record["errors"].append(diagnostic(error))
    if job is not None:
        try:
            snapshot = native.snapshot(job, cleanup=True)
            record["job_final"] = snapshot
            need(snapshot["active"] == 0 and not snapshot["pids"], "JOB_NOT_EMPTY")
            record["JOB_EMPTY_CONFIRMED"] = True
        except BaseException as error:
            record["errors"].append(diagnostic(error))
    for handle in tuple(native.owned):
        if handle in native.close_attempted:
            continue
        try:
            native.close(handle)
        except BaseException as error:
            record["errors"].append(diagnostic(error))
    try:
        for recovered in native.recover_returned_slots(final=True):
            entries = record.setdefault("abi_return_slot_recovery", [])
            if recovered not in entries:
                entries.append(recovered)
    except BaseException as error:
        native.ownership_unknown = True
        record["errors"].append(diagnostic(error))
    record["CLEANUP_CONFIRMED"] = (not record["errors"] and not native.owned and
        not native.pending and not native.ownership_unknown and not bus.emergency and
        not native.native_return_slots and not native.active_native_calls)
    return record


def start_watchdog(native, job):
    finished = threading.Event()
    def watch():
        try:
            for _ in range(native.meter.limits["polls"]):
                if finished.wait(0.01):
                    return
                native.meter.take("polls")
                if native.meter.now() >= native.meter.start + 20:
                    native.deadline_stop = True
                    native.request_stop(job)
                    return
            raise Refusal("WATCHDOG_POLL_LIMIT")
        except BaseException as error:
            native.fatal.append(diagnostic(error))
            native.request_stop(job)
    thread = threading.Thread(target=watch, name="R58-controller-deadline", daemon=True)
    native.watchdogs.append((thread, job))
    thread.start()
    return finished, thread


def p_control_wire_reservation(policy, meter):
    # Standard upper count of the original fixed P messages. No wire fields change.
    need(meter.role == "P" and meter.limits["control"] == 4,
         "P_CONTROL_ALLOCATION_BOUND")
    identity = {"pid": 0xffffffff, "creation_ticks": 0xffffffffffffffff, "image": PYTHON}
    header = {"run_id": "f" * 64, "nonce": "f" * 64,
              "source_digest": "f" * 64, "policy_digest": "f" * 64,
              "role": "P", "identity": identity,
              "windows_build": policy["platform"]["windows_build"],
              "Python_version": sys.version, "process_arch": "AMD64", "sequence": 4}
    shapes = (("BOOTSTRAP", {"child": identity, "role": "H_s", "P": identity}),
              ("RESUME", {"role": "L_s", "identity": identity}),
              ("RESUME", {"role": "W_s", "identity": identity}),
              ("ARM_BARRIER", {"worker": identity}))
    return 4 * max(4 + len(canonical(dict(header, event=event, body=body)))
                   for event, body in shapes)


def controller(policy, meter):
    writer = Evidence(policy, meter)
    native = Native(policy, meter, writer)
    current = native.good("GetCurrentProcess")
    me = native.identity(current)
    writer.context["controller"] = me
    nonce = os.urandom(32).hex()
    bus = Bus(native, policy, me, nonce)
    children, memberships, reports, jobs = [], [], [], {}
    root, failure, observed, watchdog, outside_confirmed = None, None, False, None, False
    lock_name = "SOURCE_AND_PLATFORM_LOCK.json"
    lock_record = {"run_id": policy["run_id"],
        "nonce": nonce, "source_digest": policy["source"]["sha256"], "policy_digest": policy["_sha"],
        "controller": me, "windows_build": policy["platform"]["windows_build"],
        "Python_version": sys.version, "process_arch": "AMD64", "scenario": SCENARIO,
        "original_policy_hex": "", "original_approval_hex": "", "ROOT_RUNTIME_QUALIFIED": False}
    profile = policy["_cc01_profile"]
    raw_pair_bytes = len(policy["_raw"]) + len(policy["_approval_raw"])
    need(raw_pair_bytes <= profile["raw_pair_max_bytes"], "CC01_INPUT_DOMAIN_EXCEEDED")
    try:
        context_bytes = len(canonical(dict(writer.context, **lock_record)))
    except (TypeError, ValueError, OverflowError) as error:
        raise Refusal("CC01_CONTEXT_UNVERIFIED") from error
    INPUT["cc01_input_state"]["context_observed_bytes"] = context_bytes
    need(context_bytes <= profile["empty_hex_context_max_bytes"], "CC01_CONTEXT_DOMAIN_EXCEEDED")
    # This build produces no CC02 archive, reference, commit or handoff objects.
    archive_metadata_bytes = 0
    metadata_limit = profile["full_archive_manifest_refs_max_bytes"]
    need(archive_metadata_bytes <= metadata_limit, "CC01_METADATA_DOMAIN_EXCEEDED")
    inline_bytes = context_bytes + 2 * raw_pair_bytes
    package_bound = 5 * raw_pair_bytes + context_bytes + 2 * metadata_limit
    other_artifact_caps = sum(cap for name, cap in writer.caps.items() if name != lock_name)
    witness_cap = writer.caps["NATIVE_CALL_WITNESS.jsonl"]
    artifact_limits = policy["resources"][6]["approved_limit"]
    failure_reserve = artifact_limits["failure_reserve_bytes"]
    witness_paid = writer.prefix["confirmed"]
    need(writer.prefix["unknown"] == 0 and
         0 <= witness_paid <= witness_cap - failure_reserve, "CAPACITY_REJECTED")
    # The witness cap already includes the failure reserve. The pinned trajectory
    # also has four P control writes: bootstrap, two resume permits and barrier arm.
    remaining_other_payload = (other_artifact_caps - witness_paid +
                               p_control_wire_reservation(policy, meter))
    payload_limits = policy["resources"][5]["approved_limit"]
    peer_payload = sum(cap for role, cap in payload_limits["per_role"].items() if role != "P")
    payload_spent = meter.used["payload"]
    remaining_payload = min(meter.limits["payload"],
                            payload_limits["joint_payload_bytes"] - peer_payload) - payload_spent
    need(inline_bytes <= min(writer.caps[lock_name], profile["inline_A_slice_proposal"]) and
         package_bound <= profile["A_package_envelope_proposal"] and
         profile["A_package_envelope_proposal"] + other_artifact_caps <=
         profile["global_evidence_bytes_unchanged"] and
         inline_bytes + remaining_other_payload <= remaining_payload, "CAPACITY_REJECTED")
    lock_record["original_policy_hex"] = policy["_raw"].hex()
    lock_record["original_approval_hex"] = policy["_approval_raw"].hex()
    lock_payload = canonical(lock_record)
    INPUT["cc01_input_state"]["writer_received"] = True
    writer.write(lock_name, lock_payload)
    try:
        root = native.job("R", 3)
        jobs["R"] = root
        native.verify_job(root, 3)
        memberships.append(native.membership(current, root, expected=False))
        outside_confirmed = True
        watchdog = start_watchdog(native, root)
        hs = spawn(native, policy, "H_s", root, True)
        children.append(hs)
        memberships.append(native.membership(hs["process"], root))
        bus.reader("H_s", hs["output"])
        bus.reader("H_s.err", hs["error"], False)
        resume(native, bus, hs, root, {"child": hs["identity"], "role": "H_s", "P": me})
        outer, inner, ls, ws = None, None, None, None
        relayed_sequences = {}
        while not observed:
            channel, original, wire = bus.receive()
            need(channel == "H_s" and "event" in original, "SYNTHETIC_CHANNEL_FAILED")
            event, chain = unwrap(original, policy)
            source_role = event["role"]
            if chain:
                need(event["sequence"] == relayed_sequences.get(source_role, 0) + 1, "RELAY_SEQUENCE")
                relayed_sequences[source_role] = event["sequence"]
            reports.append({"provenance": "CHILD_PROTOCOL_STATEMENT", "relay_chain": chain, "record": event})
            writer.event({"origin": "P_RECEIVED_CHILD_FRAME", "wire_hex": wire.hex(), "record": event})
            body = event["body"]
            if event["event"] == "CHILD_SUSPENDED" and body["role"] == "L_s":
                need(ls is None and source_role == "H_s" and event["identity"] == hs["identity"]
                     and not chain, "LAUNCHER_PARENT_BINDING")
                process = import_process(native, body["child"], "L_s")
                ls = {"role": "L_s", "process": process, "identity": body["child"]}
                children.append(ls)
                outer = duplicate_query(native, hs["process"], body["job_handle_in_parent"], "O_query")
                jobs["O_query"] = outer
                native.verify_job(outer, 2)
                memberships += [native.membership(process, root), native.membership(process, outer),
                                native.membership(hs["process"], outer, False)]
                bus.send(hs["input"], "RESUME", {"role": "L_s", "identity": ls["identity"]})
                ls["P_resume_permit_issued"] = True
            elif event["event"] == "CHILD_SUSPENDED" and body["role"] == "W_s":
                need(ls is not None and ws is None and source_role == "L_s" and chain == ["H_s"]
                     and event["identity"] == ls["identity"], "WORKER_PARENT_BINDING")
                process = import_process(native, body["child"], "W_s")
                ws = {"role": "W_s", "process": process, "identity": body["child"]}
                children.append(ws)
                inner = duplicate_query(native, ls["process"], body["job_handle_in_parent"], "I_query")
                jobs["I_query"] = inner
                native.verify_job(inner, 1)
                memberships += [native.membership(process, root), native.membership(process, outer),
                                native.membership(process, inner), native.membership(ls["process"], inner, False)]
                # Deliberately close query copies before the termination scenario.
                # Their presence would alter last-handle-close experiments.
                native.close(inner)
                native.close(outer)
                bus.send(hs["input"], "RESUME", {"role": "W_s", "identity": ws["identity"]})
                ws["P_resume_permit_issued"] = True
            elif event["event"] == "WORKER_READY":
                need(ws is not None and source_role == "W_s" and chain == ["H_s", "L_s"]
                     and event["identity"] == ws["identity"], "WORKER_READY_IDENTITY")
                bus.send(hs["input"], "ARM_BARRIER", {"worker": ws["identity"]})
            elif event["event"] == "HOST_BARRIER_LATCHED":
                need(ws is not None and source_role == "H_s" and not chain and
                     event["identity"] == hs["identity"] and body["phase"] == "NO_PROGRESS_REGION",
                     "HOST_BARRIER_UNPROVEN")
                memberships.append(native.membership(current, root, False))
                for child in children:
                    need(native.identity(child["process"]) == child["identity"], "BARRIER_PROCESS_IDENTITY")
                    memberships.append(native.membership(child["process"], root))
                    state, _ = native.call("WaitForSingleObject", child["process"], 0)
                    need(state == 258, "CHILD_EXITED_BEFORE_ROOT_TERMINATION")
                observed = True
            else:
                raise Refusal("UNEXPECTED_SYNTHETIC_EVENT")
    except BaseException as error:
        failure = diagnostic(error)  # Actual failed outcome fixed before final reports.
    finally:
        if not outside_confirmed:
            # Before this proof no child has been issued. Avoid an explicit
            # terminate/last-close operation on R whose exclusion of P is unknown.
            for handle, owner in native.owned.items():
                if owner["kind"] == "Job" and owner["label"] == "R":
                    native.quarantined.add(handle)
            native.ownership_unknown = True
        exit_record = cleanup(native, bus, root if outside_confirmed else None, children, watchdog)
        exit_record["P_OUTSIDE_R_CONFIRMED_BEFORE_CHILD"] = outside_confirmed
    local_ok = (observed and failure is None and len(children) == 3 and
                exit_record["CLEANUP_CONFIRMED"] and exit_record["JOB_EMPTY_CONFIRMED"] and
                not native.fatal and not native.deadline_stop and
                all(c.get("exit_observed") and c.get("exit_code") == 1 for c in children))
    writer.event({"origin": "P_STOP_AND_EXIT", "barrier_observed": observed,
                  "exit": exit_record, "error": failure}, final=True)
    writer.close_stream("NATIVE_CALL_WITNESS.jsonl")
    writer.write("stdout.raw", bytes(bus.raw_out))
    writer.write("stderr.raw", bytes(bus.raw_err))
    writer.write("PROCESS_AND_JOB_IDENTITIES.json", canonical({"controller": me, "jobs": jobs,
        "children": children, "memberships": memberships, "child_reports": reports,
        "O_I_final": "NO_LIVE_MEMBERS_FOLLOWS_FROM_R_EMPTY_IF_VERIFIED_CONTAINMENT",
        "Job_object_destruction": "UNKNOWN"}))
    writer.write("OWNERSHIP_LEDGER.json", canonical({"used_P": meter.used, "Native_P": native.log,
        "explicit_IO_P": native.io_results,
        "watchdog_errors": native.fatal, "deadline_stop": native.deadline_stop,
        "termination_requests": native.stop_requests,
        "remaining_owned": native.owned, "pending": native.pending, "emergency": bus.emergency,
        "quarantined_handles": sorted(native.quarantined),
        "child_costs": "PREFIX_REPORTS_AND_APPROVED_STATIC_ENVELOPES_ONLY",
        "whole_physical_IO": "UNPROVEN", "whole_RSS": "NOT_MEASURED"}))
    writer.write("EXIT_AND_CLEANUP.json", canonical({"exit": exit_record, "children": children,
                                                  "failure": failure, "local_observations_ok": local_ok}))
    writer.write("PROBE_RECEIPT.json", canonical({"scenario": SCENARIO, "run_id": policy["run_id"],
        "local_OS_observations_ok": local_ok, "complete_success": False,
        "own_receipt_write_close": "UNKNOWN_WITHIN_RECEIPT", "P_native_exit": "UNKNOWN_UNTIL_EXTERNAL_OBSERVER",
        "protocols_before_receipt": writer.records, "witness_prefix": writer.prefix,
        "ROOT_RUNTIME_QUALIFIED": False, "FULL_OS_MEMBERSHIP_VERIFIED": False,
        "GLOBAL_UNSUPERVISED_WINDOW_EXCLUDED": False, "strict120_proved": False,
        "original14_20_28_54": "NOT_RUN"}))
    return 0 if local_ok else 1


def parser():
    result = argparse.ArgumentParser(add_help=False, formatter_class=lambda prog: argparse.HelpFormatter(prog, width=80))
    result.add_argument("--role", choices=ROLES, default="P")
    result.add_argument("--policy")
    result.add_argument("--approval")
    result.add_argument("--approval-sha256")
    result.add_argument("--stdin-handle", type=int)
    result.add_argument("--stdout-handle", type=int)
    result.add_argument("--stderr-handle", type=int)
    return result


def entered_main(argv):
    args = parser().parse_args(argv)
    policy = admit(args)
    need(type(policy.get("run_id")) is str and len(policy["run_id"]) == 64 and
         all(c in "0123456789abcdef" for c in policy["run_id"]), "RUN_ID_SCOPE")
    meter = Meter(policy, args.role)
    INPUT["meter"] = meter
    meter.admit()
    if args.role == "P":
        need(args.stdin_handle is None and args.stdout_handle is None and args.stderr_handle is None,
             "CONTROLLER_ENTRY_SCOPE")
        return controller(policy, meter)
    need(all(type(h) is int and h > 0 for h in
             (args.stdin_handle, args.stdout_handle, args.stderr_handle)), "CHILD_ENTRY_REQUIRES_INHERITED_CHANNEL")
    return child_role(args, policy, meter)


def main(argv=None):
    runtime()
    evidence_state = {
        "stage": "PRE_WRITER_REJECTED",
        "policy_raw": "UNREAD",
        "approval_raw": "UNREAD",
        "writer_received": False,
        "archive_reference_status": "UNAVAILABLE",
        "recovery": "EVIDENCE_INCOMPLETE",
        "policy_observed_bytes": None,
        "approval_observed_bytes": None,
        "context_observed_bytes": None,
        "expected_profile_id": "R60-A-S128000-C4096-M4096-v1",
        "expected_profile_digest": "8a9b24926932669336e5a12f6c2e6886784842904646aaf4f7a72bc4ef5f4895",
    }
    INPUT["cc01_input_state"] = evidence_state
    errors, result = [], 1
    try:
        result = entered_main(argv)
    except BaseException as error:
        errors.append(error)  # Retain the original object before formatting.
        if ((WRITE is None and ROLE_BUS is None) or
                (WRITE is not None and WRITE.records.get(
                    "SOURCE_AND_PLATFORM_LOCK.json", {}).get("protocol") != "CONFIRMED")):
            if WRITE is not None:
                evidence_state["stage"] = "WRITER_PHASE_ERROR"
            if (evidence_state["writer_received"] or
                    "EVIDENCE_UNKNOWN" in (evidence_state["policy_raw"], evidence_state["approval_raw"])):
                evidence_state["recovery"] = "EVIDENCE_UNKNOWN"
            errors.append(Refusal("CC01_INPUT_EVIDENCE", evidence_state))
        if ROLE_BUS is not None:
            errors.append(Refusal("AVAILABLE_ROLE_CHANNEL_PREFIX", {
                "raw_stdout_hex": bytes(ROLE_BUS.raw_out).hex(),
                "raw_stderr_hex": bytes(ROLE_BUS.raw_err).hex(),
                "reader_emergency": ROLE_BUS.emergency,
                "native_pending": ROLE_BUS.native.pending,
                "explicit_IO_prefix": ROLE_BUS.native.io_results}))
    finally:
        if WRITE is not None:
            for name, record in tuple(WRITE.streams.items()):
                if not record["close_attempted"]:
                    try:
                        WRITE.close_stream(name)
                    except BaseException as error:
                        errors.append(error)
    if errors:
        raise BaseExceptionGroup("R58_KNOWN_ERROR_AND_AVAILABLE_CLEANUP_EVIDENCE", errors)
    return result



def _source_view_file_open(*args, **kwargs):
    own = INPUT["_source_raw"].get(SELF)
    if (type(own) is bytes and len(args) == 2 and not kwargs
            and type(args[0]) is str and args[0] == SELF and args[1] == "rb"):
        source_file = SOURCE_FILE_OPEN(*args, **kwargs)
        try:
            return SOURCE_FILE_VIEW(own, source_file)
        except BaseException:
            source_file.close()
            raise
    return SOURCE_FILE_OPEN(*args, **kwargs)


def _source_view_lines(filename, module_globals=None):
    # Standard frozen-source memoization: no stat, file open or cache refill.
    if INPUT["_source_view_state"] != "READY":
        return ()
    return INPUT["_source_lines"].get(filename, ())


def _source_view_prepare(origin):
    need(INPUT["_source_view_state"] == "NOT_PREPARED", "SOURCE_VIEW_ONCE")
    INPUT["_source_view_state"] = "PREPARING"
    previous = SOURCE_IO.open_code
    try:
        need(threading.active_count() == 1, "SOURCE_VIEW_SINGLE_PREPARE_THREAD")
        archive = str(Path(PYTHON).parent / "stdlib.zip")
        refs = origin["code_archive"]
        members = tuple(refs["members"])
        need(refs["path"] == archive and len(members) == 64 and len(set(members)) == 64,
             "SOURCE_VIEW_FIXED_MEMBER_SET")
        own = INPUT["_source_raw"][SELF]
        packed = INPUT["_source_raw"][archive]
        need(type(own) is bytes and type(packed) is bytes and
             len(packed) == refs["bytes"] and hashlib.sha256(packed).hexdigest() == refs["sha256"] and
             refs["sha256"] == "002cb3205697f247004dd442834b7686a78a989e2c561c8e764af4b914ef2e26",
             "SOURCE_VIEW_PINNED_BYTES")
        def memory_open_code(path):
            need(os.fspath(path) == archive, "SOURCE_VIEW_ONLY_PINNED_ARCHIVE")
            return SOURCE_IO.BytesIO(packed)
        SOURCE_IO.open_code = memory_open_code
        # Use the frozen CPython3.12 ZIP reader on the paid byte stream.
        # __new__ plus its normal table avoids constructor filesystem stats.
        directory = SOURCE_ZIP._read_directory(archive)
        need({key.replace("\\", "/") for key in directory} == set(members), "SOURCE_VIEW_EXACT_ARCHIVE_ENTRIES")
        view = {}
        size, count = 0, 0
        for member in members:
            need(type(member) is str and member.endswith(".py") and "\\" not in member and
                 not member.startswith("/") and ".." not in member.split("/"),
                 "SOURCE_VIEW_MEMBER_SCOPE")
            logical = member[:-3].replace("/", ".")
            if logical.endswith(".__init__"):
                logical = logical[:-9]
            loader = SOURCE_ZIP.zipimporter.__new__(SOURCE_ZIP.zipimporter)
            loader.archive = archive
            parent = logical.rpartition(".")[0].replace(".", "\\")
            loader.prefix = parent + "\\" if parent else ""
            loader._files = directory
            text = loader.get_source(logical)
            need(type(text) is str, "SOURCE_VIEW_SOURCE_REQUIRED")
            lines = text.replace("\r\n", "\n").replace("\r", "\n").splitlines(True)
            if lines and not lines[-1].endswith("\n"):
                lines[-1] += "\n"
            size += len(text.encode("utf-8"))
            count += len(lines)
            need(size <= 2097152 and count <= 65536, "SOURCE_VIEW_MEMORY_DOMAIN")
            view[archive + "\\" + member.replace("/", "\\")] = tuple(lines)
        text = (own[3:] if own.startswith(b"\xef\xbb\xbf") else own).decode("utf-8")
        lines = text.replace("\r\n", "\n").replace("\r", "\n").splitlines(True)
        if lines and not lines[-1].endswith("\n"):
            lines[-1] += "\n"
        size += len(own)
        count += len(lines)
        need(size <= 2097152 and count <= 65536, "SOURCE_VIEW_MEMORY_DOMAIN")
        view[SELF] = tuple(lines)
        need(len(view) == 65, "SOURCE_VIEW_ENTRY_COUNT")
        INPUT["_source_lines"] = view
        INPUT["_source_view_bytes"] = size
        INPUT["_source_view_line_count"] = count
        INPUT["_source_view_state"] = "READY"
    except BaseException:
        INPUT["_source_view_state"] = "INCOMPLETE"
        raise
    finally:
        SOURCE_IO.open_code = previous

if __name__ == "__main__":
    raise SystemExit(main())
