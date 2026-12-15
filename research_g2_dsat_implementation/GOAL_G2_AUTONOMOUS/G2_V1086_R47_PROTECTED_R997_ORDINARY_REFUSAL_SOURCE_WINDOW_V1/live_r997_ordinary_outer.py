"""Observe a single protected R997 ordinary refusal through original archive close."""

import sys
from hashlib import sha256
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
V962 = ROOT / "G2_V962_R47_R957_ORDINARY_LOADED_SOURCE_REFUSAL_V1"
POLICY = ROOT.parent / "2026-12-10_r997" / "supervisor.policy.r997.unapproved.json"
POLICY_SHA = "2e8cb960eb3204ae247dd50efa27d90f7709b416f8a7d3efc9bc9dcfe3678bde"
CATALOGUE = {'path': 'D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V1078_V973_V998_ACTUAL_SITE_RECEIPTS_JOIN_V1\\r47_runtime_origin.protected_original_joined.unapproved.json', 'bytes': 46888, 'sha256': '129c8910b2d4970bc537c32fbc9d856bf3c01d80b81d47a98feb60b3490cc65e'}
PUBLISHED_ORIGINAL = {'path': 'D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V998_R47_R997_ONE_SOURCE_PROTECTED_PUBLICATION_V1\\independent_readback.actual.json', 'bytes': 3411, 'sha256': 'a100dbd953369972c073c7d8895fc5b1dccaff9eefd2bd0ea70d9a679e5420b5'}
REPORT = "archive.readback.actual.json"
MARKER = "archive.tail.actual.json"
SUMMARY = "archive.summary.actual.json"
TERMINAL = "fixture.terminal.actual.json"


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def pinned(path, digest):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(65537)
    need(len(raw) <= 65536 and sha256(raw).hexdigest() == digest, "V1086_FROZEN_INPUT")
    return raw


def load(path, digest, edit=None):
    raw = pinned(path, digest)
    scope = {"__name__": "_v1086_" + path.stem, "__file__": str(path)}
    exec(compile(edit(raw) if edit else raw, str(path), "exec"), scope)
    return scope


def use_outer_epoch(raw):
    old = (b"        wall_deadline = monotonic_ns() + WINDOW_SECONDS * 1_000_000_000\n"
           b'        start = qpc(dll, "QueryPerformanceCounter")')
    new = (b"        start = OUTER_QPC_START\n"
           b"        monotonic_before = monotonic_ns()\n"
           b'        remaining = start + WINDOW_SECONDS * frequency - qpc(dll, "QueryPerformanceCounter")\n'
           b'        need(remaining > 0, "V1086_OUTER_WORK_CUTOFF_BEFORE_CREATE")\n'
           b"        wall_deadline = monotonic_before + remaining * 1_000_000_000 // frequency")
    need(raw.count(old) == 1, "V1086_OUTER_CLOCK_SOURCE_SHAPE")
    return raw.replace(old, new, 1)


def configured():
    import json

    published = json.loads(pinned(Path(PUBLISHED_ORIGINAL["path"]), PUBLISHED_ORIGINAL["sha256"]))
    catalogue = json.loads(pinned(Path(CATALOGUE["path"]), CATALOGUE["sha256"]))
    row, = published["objects"]
    terminal = published["independent_exit"]
    need(published["state"] == "PASS_INDEPENDENT_READBACK_R47_R997_SUPERVISOR_ONLY"
         and published.get("formal_R47_starts", 0) == 0
         and terminal["native_exit"] == 0 and terminal["original_terminal"] is True
         and terminal["original_close_returned"] is True and terminal["stdout_eof"] is True
         and terminal["stderr_eof"] is True and row == catalogue["receipt_selected_supervisor"]
         and catalogue["approved"] is False and catalogue["closure_verified"] is False
         and catalogue["execution_authorized"] is False,
         "V1086_CURRENT_PROTECTED_ORIGINAL_REQUIRED")
    outer = load(V962 / "check_loaded_origins.py", "60cdaa49cefa4ff5b89477d913a68c67f2960532a7c937fb576f45005ee2b2cb")
    guard = load(V962 / "guard_without_shell.py", "81c26af4565727ba45f8fca4d2deeeeb4145870de1861f06b6d1c95fd8b4426c")
    base = load(V962 / "observe_protected_preflight.py", "444b9efaaaf1163e72b7f7f6fc548f59f6f3ea674ba8ff04c837a2fc6153ce93",
                use_outer_epoch)
    old_policy = base["POLICY"]
    del base["PINS"][old_policy]
    base["POLICY"] = POLICY
    base["PINS"][POLICY] = (4707, POLICY_SHA)
    old_writer = base["WRITER"]
    del base["PINS"][old_writer]
    del base["OBJECTS"][old_writer]
    writer = Path(row["path"])
    need(writer.parent == base["CODE"] and writer.name == "run_dsat_poison28_supervisor_r997.py",
         "V1086_PROTECTED_R997_PATH")
    base["WRITER"] = writer
    base["PINS"][writer] = (row["bytes"], row["sha256"])
    base["OBJECTS"][writer] = row["identity"]
    guard["CATALOGUE"] = Path(CATALOGUE["path"])
    guard["CATALOGUE_PIN"] = (CATALOGUE["bytes"], CATALOGUE["sha256"])
    base["HERE"] = guard["HERE"] = outer["HERE"] = HERE
    guard["__file__"] = str(Path(__file__).resolve())
    guard["base_definitions"] = lambda: base
    return outer, guard, base


def run_parent(guard, base, script_sha):
    import ctypes
    from contextlib import ExitStack, contextmanager
    import json
    import os

    policy = json.loads(pinned(POLICY, POLICY_SHA))
    need(policy["approved"] is False and policy["execution_authorized"] is False and policy["approval_record"] is None
         and len(policy["resources"]) == 8 and all(row["approved_maximum"] is None for row in policy["resources"])
         and policy["max_launches"] == 1 and policy["automatic_reruns"] == 0
         and not Path(policy["output_root"]).exists(), "V1086_UNSIGNED_REFUSAL_ONLY")

    inherited = load(ROOT / "G2_V953_R47_SIX_SLOT_SHARED_WAIT_INTEGRATION_V1" / "check_six_slot_wait.py",
                     "f3a0939454a53ca8e3f8a2c9bf9ef9cd6e4e54434f0317ed1581a0059e4ea5b5")
    helper_load = inherited["load"]
    raw_reader, _ = helper_load(ROOT / "G2_V932_R47_OVERLAPPED_ARCHIVE_FILE_READBACK_V1" / "check_overlapped_readback.py",
                    "fa4e5e6ba1ecb86f84391704696f164b29c24424fc9956358c7d74f1347a564b", "_v1086_read")
    physical, _ = helper_load(ROOT / "G2_V924_R47_PHYSICAL_ARCHIVE_ABI_FIX_V1" / "archive_files.py",
                    "7972f97ea1fdf63f84e2803fe66b602104a043899afe723db21eff2a414aba1f", "_v1086_physical")
    pending, _ = helper_load(ROOT / "G2_V952_R47_SHARED_WAIT_CALL_BUDGET_CONTROL_V1" / "bounded_wait_candidate.py",
                    "5bcacba27ba975ceb581f391ec2ec59795543ef301a4d530c4eccb63c698b03d", "_v1086_wait")
    retention = load(ROOT / "G2_V920_R47_OUTER_ARCHIVE_RETENTION_GATE_V1" / "retention.py",
                     "0cc0bb9604271f4e44487dcd8312cdb8301b123e07af02664acdae1d768a6d75")
    assess = load(ROOT / "G2_V922_R47_SAME_ATTEMPT_ARCHIVE_CLOSURE_V1" / "same_attempt.py",
                  "a0282c4b7ff6851027fc5f4e9d483acf4103787bdb92baa8338c0f229526b5fa")["assess"]
    bound = load(ROOT / "G2_V965_R47_ARCHIVE_ABSOLUTE_WINDOW_BRIDGE_V1" / "bound_archive_readback.py",
                 "9404f144d25c208369f962866054283632fb6b5a2d189d4bc9bcd5dde1c89690")["BoundArchiveReadback"]

    rate = physical.query_counter("QueryPerformanceFrequency")
    api = raw_reader.native(physical)
    work_budget = inherited["Reservation"](48, pending.observe_event)
    tail_budget = inherited["Reservation"](16, pending.observe_event)
    archive = HERE / "archive"
    need(not archive.exists() and not (HERE / "source_guard.intent.json").exists(), "V1086_ALREADY_ATTEMPTED")
    archive.mkdir()

    class Writer(retention["Retention"]):
        def __init__(self):
            super().__init__(archive, 194560)
            self.identities = {}
            self.bodies = {}

        @contextmanager
        def _open(self, path):
            with super()._open(path) as stream:
                yield stream
                self.identities[path.name] = physical.file_id(stream)

        def store(self, path, data):
            need(path.parent == archive, "V1086_ARCHIVE_PATH")
            self.write(path.name, data)
            self.bodies[path.name] = data
            return {"path": str(path), "bytes": len(data), "sha256": sha256(data).hexdigest()}

        def expected(self, leaf):
            row = self.entries[leaf]
            need(row["state"] == "CLOSED_WRITTEN", "V1086_ARCHIVE_WRITE_CLOSE")
            return {"identity": self.identities[leaf], "bytes": row["requested_bytes"], "sha256": row["sha256"]}

    writer = Writer()
    chosen_attempt = sha256((script_sha + POLICY_SHA + str(archive)).encode("utf-8")).hexdigest()
    outcome = {}
    bridges = []
    source_hold_results = []
    opened_at = {}
    original_outer = base["run_parent"]

    def encode(value):
        return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")

    def write_json(path, value):
        if path.name == SUMMARY:
            outcome["route"] = value["routing"]
            data = {"attempt": chosen_attempt, "terminal_sha256": value["terminal"]["sha256"], "route": outcome["route"]}
        elif path.name == MARKER:
            need(value["state"] == "PASS_R47_ORDINARY_PROTECTED_PRECHECK_ARCHIVE", "V1086_OUTER_CLOCK")
            data = {"attempt": chosen_attempt, "summary_sha256": value["archive_summary"]["sha256"],
                    "start_qpc": int(value["start_qpc"]), "frequency_hz": int(value["frequency_hz"]),
                    "after_raw_archive_qpc": int(value["raw_archive_qpc"]),
                    "after_summary_close_qpc": int(value["after_archive_close_qpc"])}
        else:
            data = value
        return writer.store(path, encode(data))

    def reader_factory(name, expected):
        reader = raw_reader.ArchiveReader(archive / name, expected, physical, api, work_budget.wait, rate)
        opened_at[name] = physical.counter()
        return reader

    def read_slots(names, start):
        adapter = bound(physical.counter, reader_factory, raw_reader.exact_read,
                        start, start + 12 * rate, start + 15 * rate,
                        lambda first: write_json(archive / "fixture.unknown.actual.json", first))
        bridges.append(adapter)
        return adapter.run({leaf: writer.expected(leaf) for leaf in names}, tail_budget.wait)

    def combine(collector, earlier, helpers, kit, expected_sha):
        collector["HERE"] = base["HERE"] = archive
        changed_helpers = {**helpers, "record": writer.store, "document": write_json}
        kernel = ctypes.WinDLL("kernel32.dll", use_last_error=True, winmode=0x00000800)
        with ExitStack() as pins:
            selected = (base["WRITER"], base["ARCHIVE"], POLICY)
            originals = {path: pins.enter_context(kit["hold_read"](path)) for path in selected}
            ids = {path: base["identity"](kernel, stream) for path, stream in originals.items()}
            need(original_outer(collector, earlier, changed_helpers, kit, expected_sha) == 0, "V1086_ARCHIVE_PRECHECK")
            start = base["OUTER_QPC_START"]
            check = read_slots(physical.SLOTS, start)
            need(check["state"] == "PASS_BOUND_ARCHIVE_READBACK", "V1086_ARCHIVE_FIRST_FIVE")
            terminal = json.loads(writer.bodies[TERMINAL])
            binding = {"attempt": chosen_attempt, "start_qpc": start, "frequency_hz": rate,
                       "supervisor_pid": terminal["birth"]["pid"], "supervisor_created": terminal["birth"]["created"]}
            marker = check["files"][MARKER]
            observed = {**marker, "start_qpc": start, "frequency_hz": rate, "close_returned": True,
                        "independent_open_qpc": opened_at[MARKER], "independent_close_qpc": marker["closed_qpc"]}
            streams = {lane: writer.bodies[f"fixture.{lane}.raw"] for lane in ("stdout", "stderr")}
            verdict = assess(binding, outcome["route"], writer.bodies[TERMINAL], streams,
                             writer.bodies[SUMMARY], writer.bodies[MARKER], writer.expected(MARKER), observed)
            need(verdict["disposition"] == "OBSERVED_PREFLIGHT_REFUSAL_AND_MARKER_CLOSE_BEFORE_DUE", "V1086_SAME_ATTEMPT")
            write_json(archive / REPORT, {"binding": binding, "route": outcome["route"], "check": check,
                                           "verdict": verdict, "own_write_and_read_close": "IN_OUTER_RESULT"})
            report = read_slots((REPORT,), start)
            need(report["state"] == "PASS_BOUND_ARCHIVE_READBACK", "V1086_ARCHIVE_REPORT")
            for path, original in originals.items():
                need(base["identity"](kernel, original) == ids[path], "V1086_FIXED_SOURCE_CHANGED")
                source_hold_results.append({"path": str(path), "identity": ids[path], "after_readback": True})
            outcome.update(binding=binding, terminal=terminal, report=report, check=check, verdict=verdict, observed_marker=observed)
        need(all(stream.closed for stream in originals.values()), "V1086_FIXED_SOURCE_CLOSE")
        return 0

    base["run_parent"] = combine
    base["OUTER_QPC_START"] = physical.counter()
    guard_result = guard["main"](script_sha)
    if any(adapter.original is not None for adapter in bridges):
        raw_reader.save(HERE / "disk_custody_retained.actual.json", {"state": "UNKNOWN_NO_RETRY",
                        "outer_pid": os.getpid(), "hard_due_qpc": base["OUTER_QPC_START"] + 15 * rate})
        from threading import Event
        Event().wait()
    need(guard_result == 0, "V1086_RUNTIME_GUARD")
    final_guard = json.loads((HERE / "source_guard.actual.json").read_bytes())
    origin = json.loads((HERE / "loaded_origin.child.actual.json").read_bytes())
    binding = outcome["binding"]
    need(origin["state"] == "MAPPED_OBSERVATION_RETURNED"
         and origin["pid"] == binding["supervisor_pid"] and origin["created"] == binding["supervisor_created"]
         and len(origin["mapped_backings"]["objects"]) == origin["mapped_count"]
         and not origin["mapped_outside_roster"], "V1086_CURRENT_MAPPED_ORIGINALS")
    need(final_guard["guard_measure"]["close_confirmed"] == 152
         and int(final_guard["after_inner_archive_original_recheck_qpc"]) >= outcome["report"]["files"][REPORT]["closed_qpc"]
         and int(final_guard["after_outer_guard_close_qpc"]) < binding["start_qpc"] + 15 * rate,
         "V1086_RUNTIME_THROUGH_ARCHIVE")

    alias = HERE / "equal_marker.control.raw"
    with alias.open("xb", buffering=0) as stream:
        control_bytes = writer.bodies[MARKER]
        need(stream.write(control_bytes) == len(control_bytes), "V1086_CONTROL_WRITE")
        alias_id = physical.file_id(stream)
    need(alias.read_bytes() == control_bytes and alias_id != writer.identities[MARKER], "V1086_CONTROL_DISTINCT")
    observed = {**outcome["observed_marker"], "identity": alias_id}
    try:
        assess(binding, outcome["route"], writer.bodies[TERMINAL],
               {name: writer.bodies[f"fixture.{name}.raw"] for name in ("stdout", "stderr")},
               writer.bodies[SUMMARY], writer.bodies[MARKER], writer.expected(MARKER), observed)
    except ValueError as issue:
        need(str(issue) == "R47_ARCHIVE_MARKER_ORIGINAL", "V1086_DISTINCT_MARKER_REFUSAL")
    else:
        raise ValueError("V1086_ALIAS_MARKER_ACCEPTED")

    receipt = {"schema": "g2-v967-r47-current-refusal-outer-archive/1",
               "state": "PASS_R997_ORDINARY_REFUSAL_ORIGINALS_AND_SIX_SLOT_ARCHIVE",
               "runtime_catalogue_source": CATALOGUE, "protected_original_readback": PUBLISHED_ORIGINAL,
               "ordinary_diagnostic_only": True, "formal_runtime_origin_lock_issued": False,
               "outer": outcome, "current_mapped_count": origin["mapped_count"], "runtime_sources_held": 152,
               "source_guard": final_guard["guard_measure"], "fixed_sources_closed": source_hold_results,
               "write_reservations": writer.entries, "archive_identifiers": writer.identities,
               "work_waits": work_budget.report(), "tail_waits": tail_budget.report(),
               "equal_marker_control": {"distinct_identity": alias_id, "issue": "R47_ARCHIVE_MARKER_ORIGINAL"},
               "formal_R47_starts": 0, "formal_native_starts": 0, "formal_native_remaining": 1,
               "ordinary_attempts_remaining": 0, "automatic_retries": 0}
    raw_reader.save(HERE / "same_attempt_outer.actual.json", receipt)
    print(receipt["state"])
    return 0


if __name__ == "__main__":
    outer, guard, base = configured()
    if len(sys.argv) == 4 and sys.argv[1] == "--child":
        raise SystemExit(outer["child"](guard))
    need(len(sys.argv) == 3 and sys.argv[1] == "--one-ordinary-fixture", "V1086_MODE")
    raise SystemExit(run_parent(guard, base, sys.argv[2]))
