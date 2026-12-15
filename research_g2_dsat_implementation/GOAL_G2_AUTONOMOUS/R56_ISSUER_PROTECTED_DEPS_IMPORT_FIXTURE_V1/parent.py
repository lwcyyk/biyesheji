"""Hold observed image files and read-only sections through three probes."""

_CUSTODY_ENTRY_QUALIFIED = True
if not _CUSTODY_ENTRY_QUALIFIED:
    raise RuntimeError("CUSTODY_ENTRY_NOT_QUALIFIED")
import _sha2
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import threading
import types

HERE = Path(__file__).resolve().parent
GOAL = HERE.parent
FIXTURE = GOAL / "R56_DIRECT_V9_EXPANDED_CUSTODY_V1"
ABI = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V9\g2_platform_abi.cp312-win_amd64.pyd")
PARSER = ABI.parent / "r56_descriptor.py"
FILE = ABI.parent / "file_facade.py"
PROCESS = ABI.parent / "process_facade.py"
SDK = ABI.parent / "direct_sdk.py"
ROOT = ABI.parent / "root_provider.py"
LOADER = GOAL / "R56_DIRECT_LOADER_PROBE_V2" / "actual.json"
SYSTEM = GOAL / "R56_SYSTEM_IMAGE_GUARDED_HASH_COMPONENT_V1" / "actual.json"
RUNTIME = GOAL / "R56_ELEVATED_RUNTIME_PIN_COMPONENT_V1" / "actual.json"
PYTHON = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V1\python.exe")
PUBLICATION = GOAL / "R56_DIRECT_V9_PROTECTED_PUBLICATION_V1" / "publication.actual.json"
READBACK = GOAL / "R56_DIRECT_V9_INDEPENDENT_READBACK_V1" / "actual.json"
SOURCE_PLAN = FIXTURE / "source_plan.json"
CHILD = FIXTURE / "child_loader.py"
expected = {
    ABI: "515adde06b61c0d7001c911a96c14f5b736480b4e4ffe9172cc58f56b68909eb",
    PARSER: "95290cdefe2b8e1c0afb63248829ff27e69fc0767b119f9e7e8d77ce9a375aa9",
    FILE: "fcd8dda5b930d0112ccda586e148003020c8e859a11197372d1bd00f91e3c6f1",
    PROCESS: "56a1993721e5798059665d956266b1686e19e6e3572050a13c9728224519a479",
    SDK: "89c95210adbf9e613bfd37622f1f9325e17b3e46d2fdc01ba81bec5c4a75f6bb",
    ROOT: "68d504e6bba8d481e494975527f0a2eba673b6e86178e8300165d8276fc94867",
    LOADER: "af626063a30935650f0eea991908c5b97aeea50ffae6bd041101570f71430932",
    SYSTEM: "87446a14591083ea02e32b272b2e4a09b7f2fd4173ed7e7ee850adc9d44841f8",
    RUNTIME: "3a7610fe08ba528ceb89ccf6b0e7583cb8808baf06c497bda20f03f8f5460012",
    PYTHON: "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869",
}
expected[PUBLICATION] = "80ded054e436200c6bfc13e2d33f8a0b6d6e20c09b85fee0f97bbaf8f803322e"
expected[READBACK] = "be9ea19eb8609dd353a7a59bff36724776824b2b1359a52d28698880d3672125"
expected[SOURCE_PLAN] = "0cfe56c0d33a1e2d8769c4c3100bebad9a465a815b685a1c9afe4c37537d13ef"
expected[CHILD] = "d63990c7af1295cf956845d364a871efc86015e351de6bc156bc0d0d2a33499b"
for path, digest in expected.items():
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
loader = json.loads(LOADER.read_text(encoding="utf-8"))
system = json.loads(SYSTEM.read_text(encoding="utf-8"))
runtime = json.loads(RUNTIME.read_text(encoding="utf-8"))
published = json.loads(PUBLICATION.read_text(encoding="utf-8"))
readback = json.loads(READBACK.read_text(encoding="utf-8"))
source_plan = json.loads(SOURCE_PLAN.read_text(encoding="utf-8"))
assert source_plan["state"] == "OBSERVED_SUBSET_ONLY" and source_plan["source_count"] == 74
assert published["state"] == "PREPARED_READONLY_RUNTIME_TREE" and readback["state"] == "PASS"
abi_row = next(row for row in published["files"] if Path(row["path"]) == ABI)
abi_observation = next(row for row in readback["objects"] if Path(row["path"]) == ABI)
assert abi_row["sha256"] == expected[ABI] == abi_observation["sha256"]
assert abi_row["identity"] == abi_observation["facts"]["identity"]
ABI_ID = abi_row["identity"]
source_images = list(loader["rows"]["ROOT"]["worker"]["image_observation"]["images"])
assert len(source_images) == 17 and len(source_plan["additional_images"]) == 2
source_images.extend({"path": row["path"]} for row in source_plan["additional_images"])
assert len(source_images) == 19
system_by_path = {row["path"].casefold(): row for row in system["objects"]}
runtime_by_path = {row["reference"]["path"].casefold(): row for row in runtime["runtime_sources"]}
sys.path[:0] = [str(ABI.parent), str(PARSER.parent), str(FILE.parent), str(PROCESS.parent), str(SDK.parent)]
import g2_platform_abi as abi
from direct_sdk import Win32, OwnedHandle, hash_and_pin

# Independent fixture observations, outside the SDK request account.
keeper_module_origins = []
for module_name, source_path in (("r56_descriptor", PARSER), ("file_facade", FILE),
                                 ("process_facade", PROCESS), ("direct_sdk", SDK)):
    module = sys.modules[module_name]
    observed_path = Path(module.__file__)
    assert str(observed_path).casefold() == str(source_path).casefold()
    observed_raw = observed_path.read_bytes()
    observed_sha = hashlib.sha256(observed_raw).hexdigest()
    assert observed_sha == expected[source_path]
    keeper_module_origins.append({"module": module_name, "path": str(observed_path),
                                  "bytes": len(observed_raw), "sha256": observed_sha})

root = types.ModuleType("_r56_mapping_parent_bridge")
root.__file__ = str(ROOT)
sys.modules[root.__name__] = root
exec(compile(ROOT.read_bytes(), str(ROOT), "exec"), root.__dict__)
root.threading = threading


class Budget:
    def __init__(self):
        self.used = {"io": 0, "win32": 0, "read_bytes": 0, "payload": 0}

    def io_admit(self, _):
        pass

    def take(self, name, amount=1):
        self.used[name] = self.used.get(name, 0) + amount
        maximum = 33554432 if name == "read_bytes" else 10000 if name in ("io", "win32") else 2097152
        if self.used[name] > maximum:
            raise RuntimeError("MAPPING_FIXTURE_BUDGET_" + name)


class Native:
    handles = ()


budget, counter = Budget(), {"calls": 0, "read_bytes": 0}
ledger = root.Bridge(budget, counter, Native(), {"handles": 140})
api = Win32(ledger, abi)
base_open = api.open


def guarded_open(*args, **kwargs):
    with ledger._lock:
        ledger.admit_native(1)
        return base_open(*args, **kwargs)


api.open = guarded_open
source_handles, sections, rows, children = [], [], [], {}
extra_handles, extra_rows = [], []
primary = subject = None
result = {"state": "UNKNOWN", "formal_native_starts": 0, "target_main_called": False,
          "protected_writes": 0, "credential_reads": 0, "failures": []}


def owned_call(op, args, name, operation):
    with ledger._lock:
        ledger.admit_native(1)
        ledger.charge(operation)
        return api._owned_native(op, args, name)


def simple(op, args, operation, *, read=0):
    ledger.charge(operation, read=read)
    saved, record = api.files._call(op, args)
    api.files._finish(record)
    return saved


try:
    primary = owned_call(28, ((1 << 64) - 1, 0x0A, bytearray(8)), "fixture_primary", "fixture_primary_token")
    subject = owned_call(42, (primary.value,), "fixture_identification", "fixture_identification_token")
    primary.close()
    for item in source_images:
        original_path = Path(item["path"])
        if original_path.name.casefold() == "g2_platform_abi.cp312-win_amd64.pyd":
            path, wanted, expected_identity, category = ABI, expected[ABI], ABI_ID, "PROTECTED_V9_ABI"
        elif item["path"].casefold() in system_by_path:
            path = original_path
            reference = system_by_path[item["path"].casefold()]
            wanted, expected_identity, category = reference["sha256"], reference["facts"]["identity"], "SYSTEM"
        else:
            path = original_path
            reference = runtime_by_path[item["path"].casefold()]
            wanted, expected_identity, category = reference["reference"]["sha256"], reference["observed"]["identity"], "PROTECTED_RUNTIME"
        with ledger._lock:
            handle, facts = hash_and_pin(api, path, wanted, require_unique_link=False)
            source_handles.append(handle)
        descriptor = api.descriptor(handle)
        mask = api.allowed_mask(handle, descriptor["raw"], subject)
        if expected_identity is not None:
            assert facts["identity"] == expected_identity
            assert descriptor["protected"] and descriptor["owner"] in (
                "S-1-5-18", "S-1-5-32-544", "S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464")
            assert not (mask & 0xD0156)
        section = owned_call(52, (handle.value,), "section:" + path.name, "CreateFileMappingW_readonly")
        sections.append(section)
        rows.append({"path": str(path), "identity": facts["identity"], "bytes": facts["bytes"],
                     "sha256": facts["sha256"], "owner": descriptor["owner"],
                     "protected": descriptor["protected"], "ordinary_mask": mask, "category": category})
    assert len(rows) == len(sections) == len(source_handles) == 19
    image_paths = {row["path"].casefold() for row in rows}
    for reference in source_plan["sources"]:
        path = Path(reference["path"])
        assert str(path).casefold() not in image_paths
        with ledger._lock:
            handle, facts = hash_and_pin(api, path, reference["sha256"], require_unique_link=False)
            extra_handles.append(handle)
        assert facts["bytes"] == reference["bytes"]
        descriptor = api.descriptor(handle)
        mask = api.allowed_mask(handle, descriptor["raw"], subject)
        if reference["category"] != "UNPROTECTED_FIXTURE":
            assert facts["identity"] == reference["expected_identity"]
            assert descriptor["protected"] and descriptor["owner"] in (
                "S-1-5-18", "S-1-5-32-544", "S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464")
            assert not (mask & 0xD0156)
        extra_rows.append({"path": str(path), "identity": facts["identity"], "bytes": facts["bytes"],
                           "sha256": facts["sha256"], "owner": descriptor["owner"],
                           "protected": descriptor["protected"], "ordinary_mask": mask,
                           "category": reference["category"]})
    assert len(extra_rows) == len(extra_handles) == 74
    for role in ("ROOT", "H", "L", "W"):
        duplicates = []
        process = None
        original_handle_closed = False
        try:
            for section in sections:
                output = bytearray(8)
                dup = owned_call(21, ((1 << 64) - 1, section.value, (1 << 64) - 1, output, 4, True, 0),
                                 "section_inherit", "DuplicateHandle_section_readonly")
                assert int.from_bytes(output, "little") == dup.value
                duplicates.append(dup)
            startup = subprocess.STARTUPINFO()
            startup.lpAttributeList = {"handle_list": [item.value for item in duplicates]}
            process = subprocess.Popen([str(PYTHON), "-I", "-S", "-B", "-X", "utf8", str(CHILD), role],
                                       stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                       close_fds=True, startupinfo=startup)
            children[role] = {"pid": process.pid, "state": "CREATED", "exit": None,
                              "communicate_completed": False, "original_handle_closed": False}
            original = types.SimpleNamespace(value=int(process._handle))
            original_facts = api.fingerprint(original, expected_pid=process.pid)
            children[role]["original_fingerprint"] = original_facts
            assert original_facts["pid"] == process.pid and original_facts["exited"] == 0
            for duplicate in duplicates:
                duplicate.close()
            wire = json.dumps({"sections": [{"path": row["path"], "identity": row["identity"], "handle": dup.value}
                                            for row, dup in zip(rows, duplicates)],
                               "source_paths": [row["path"] for row in rows + extra_rows]},
                              separators=(",", ":")).encode("utf-8") + b"\n"
            assert len(wire) <= 32768
            timed_out = False
            try:
                stdout, stderr = process.communicate(input=wire, timeout=30)
            except subprocess.TimeoutExpired:
                timed_out = True
                result["failures"].append({"stage": role, "reason": "CHILD_TIMEOUT_TERMINATION_ISSUED"})
                process.terminate()
                # Keep the original process handle and drain both streams until
                # the same process is confirmed terminal; never relaunch it.
                stdout, stderr = process.communicate()
            children[role].update(exit=process.returncode, timeout=timed_out,
                                  communicate_completed=True, stdout_bytes=len(stdout), stderr_bytes=len(stderr),
                                  state="TERMINAL_CAPTURED" if type(process.returncode) is int else "UNKNOWN_RETURN_CODE")
            for suffix, raw in (("stdout.raw", stdout), ("stderr.raw", stderr)):
                with (HERE / (role + "." + suffix)).open("xb") as fp:
                    fp.write(raw)
            messages = [json.loads(line) for line in stdout.splitlines()]
            mapped = [message["row"] for message in messages if message.get("phase") == "MAPPING_ROW"]
            finals = [message["result"] for message in messages if message.get("phase") == "FINAL"]
            children[role].update(mapped_rows=mapped, final=finals[0] if len(finals) == 1 else None)
            assert not timed_out and process.returncode == 0 and not stderr and len(mapped) == 19 and len(finals) == 1
            assert all(row["same_ntstatus"] == 0 and row["section_access"] == 4 and row["section_closed"] for row in mapped)
            assert finals[0]["mapping"]["negative_ntstatus"] == 0xC00000D4 and not finals[0]["ctypes_loaded"]
            process._handle.Close()
            original_handle_closed = True
            children[role]["original_handle_closed"] = True
        finally:
            for duplicate in duplicates:
                if not duplicate.closed and not duplicate.close_attempted:
                    duplicate.close(tail=True)
            if process is not None and process.poll() is None:
                result["failures"].append({"stage": role, "reason": "CHILD_TERMINAL_UNKNOWN_TERMINATION_ISSUED"})
                if process.stdin is not None and not process.stdin.closed:
                    process.stdin.close()
                    process.stdin = None
                process.terminate()
                # Preserve the original handle and drain until real terminal.
                emergency_out, emergency_err = process.communicate()
                for suffix, raw in (("emergency.stdout.raw", emergency_out), ("emergency.stderr.raw", emergency_err)):
                    with (HERE / (role + "." + suffix)).open("xb") as fp:
                        fp.write(raw)
            if process is not None and not original_handle_closed:
                process._handle.Close()
                original_handle_closed = True
                if role in children:
                    children[role]["original_handle_closed"] = True
    assert len(children) == 4
    for handle, row in zip(source_handles, rows):
        api.source_end_identity(handle, {"identity": row["identity"], "bytes": row["bytes"]})
    for handle, row in zip(extra_handles, extra_rows):
        api.source_end_identity(handle, {"identity": row["identity"], "bytes": row["bytes"]})
    result.update(state="PASS_SCOPED_COMPONENT", sources=rows, additional_sources=extra_rows, children=children,
                  source_handles_held_through_all_children=True, section_handles_held_through_all_children=True,
                  additional_sources_held_through_all_children=True)
except BaseException as error:
    result["failures"].append({"type": type(error).__name__, "message": str(error),
                               "source_count": len(rows), "extra_source_count": len(extra_rows), "child_roles": list(children)})
finally:
    result.update(sources=rows, additional_sources=extra_rows, children=children)
    for handle in reversed(list(api.owned.values())):
        if not handle.closed and not handle.close_attempted:
            try:
                handle.close(tail=True)
            except BaseException as error:
                result["failures"].append({"stage": "close", "type": type(error).__name__, "message": str(error)})
    result.update(counter=counter, budget=budget.used, peak_handles=ledger.peak_handles,
                  live_after=ledger.live_handles, retained=len(ledger.retained),
                  file_pending=len(api.files.pending), ctypes_loaded="ctypes" in sys.modules)
    if result["failures"] or ledger.live_handles or ledger.retained or api.files.pending:
        result["state"] = "UNKNOWN_OR_FAIL"
result["keeper_module_origins"] = keeper_module_origins
result["scope_limit"] = "ordinary keeper and four import-only children; one fixture source is unprotected; no failed W retry or formal entry"
print(json.dumps(result, ensure_ascii=True), flush=True)
