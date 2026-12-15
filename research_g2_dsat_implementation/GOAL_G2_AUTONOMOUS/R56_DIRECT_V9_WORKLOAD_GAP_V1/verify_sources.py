"""Read-only current checks for six modules observed outside the held set."""
import _sha2
import json
from pathlib import Path
import sys
import threading
import types

here = Path(__file__).resolve().parent
goal = here.parent
attempt = goal / "R56_DIRECT_V9_HELD_WORKLOAD_V1"
stdout = (attempt / "W.stdout.raw").read_bytes()
messages = [json.loads(line) for line in stdout.splitlines()]
snapshots = [row["snapshot"] for row in messages if row.get("phase") == "VARIANT"]
assert len(snapshots) == 1 and snapshots[0]["variant_id"] == "R52-MF-T01/BASE"
unheld = snapshots[0]["unheld"]
assert {row["module"] for row in unheld} == {"_compression", "_bz2", "bz2", "_lzma", "lzma", "shutil"}
runtime_path = goal / "R56_ELEVATED_RUNTIME_PIN_COMPONENT_V1" / "actual.json"
runtime_raw = runtime_path.read_bytes()
assert _sha2.sha256(runtime_raw).hexdigest() == "3a7610fe08ba528ceb89ccf6b0e7583cb8808baf06c497bda20f03f8f5460012"
runtime = json.loads(runtime_raw)
refs = {row["reference"]["path"].casefold(): row for row in runtime["runtime_sources"]}
v9 = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V9")
expected = {"g2_platform_abi.cp312-win_amd64.pyd": "515adde06b61c0d7001c911a96c14f5b736480b4e4ffe9172cc58f56b68909eb",
            "r56_descriptor.py": "95290cdefe2b8e1c0afb63248829ff27e69fc0767b119f9e7e8d77ce9a375aa9",
            "file_facade.py": "fcd8dda5b930d0112ccda586e148003020c8e859a11197372d1bd00f91e3c6f1",
            "process_facade.py": "56a1993721e5798059665d956266b1686e19e6e3572050a13c9728224519a479",
            "direct_sdk.py": "89c95210adbf9e613bfd37622f1f9325e17b3e46d2fdc01ba81bec5c4a75f6bb",
            "root_provider.py": "68d504e6bba8d481e494975527f0a2eba673b6e86178e8300165d8276fc94867"}
for name, digest in expected.items():
    assert _sha2.sha256((v9 / name).read_bytes()).hexdigest() == digest
sys.path.insert(0, str(v9))
import g2_platform_abi as abi
import direct_sdk as sdk
root = types.ModuleType("_r56_gap_source_keeper")
root.__file__ = str(v9 / "root_provider.py")
sys.modules[root.__name__] = root
exec(compile((v9 / "root_provider.py").read_bytes(), root.__file__, "exec"), root.__dict__)
root.threading = threading

class Budget:
    def __init__(self):
        self.used = {"io": 0, "win32": 0, "read_bytes": 0, "payload": 0}
    def io_admit(self, operation):
        pass
    def take(self, name, amount=1):
        self.used[name] += amount
        assert self.used[name] <= (33554432 if name == "read_bytes" else 10000)

budget, counter = Budget(), {"calls": 0, "read_bytes": 0}
ledger = root.Bridge(budget, counter, types.SimpleNamespace(handles=()), {"handles": 32})
api = sdk.Win32(ledger, abi)
base_open = api.open
def guarded_open(*args, **kwargs):
    with ledger._lock:
        ledger.admit_native(1)
        return base_open(*args, **kwargs)
api.open = guarded_open

def owned(op, args, name):
    with ledger._lock:
        ledger.admit_native(1)
        ledger.charge(name)
        return api._owned_native(op, args, name)

rows, held = [], []
primary = subject = None
result = {"schema": "r56-six-observed-source-readback/1", "state": "UNKNOWN",
          "attempt_sha256": _sha2.sha256((attempt / "actual.json").read_bytes()).hexdigest(),
          "source_rows": rows, "formal_native_starts": 0, "rerun_of_workload": False}
try:
    primary = owned(28, ((1 << 64) - 1, 0x0A, bytearray(8)), "ordinary_primary")
    subject = owned(42, (primary.value,), "ordinary_identification")
    primary.close()
    for item in unheld:
        ref = refs[item["path"].casefold()]
        source = ref["reference"]
        with ledger._lock:
            handle, facts = sdk.hash_and_pin(api, Path(source["path"]), source["sha256"], require_unique_link=False)
            held.append((handle, facts))
        desc = api.descriptor(handle)
        mask = api.allowed_mask(handle, desc["raw"], subject)
        assert facts["identity"] == ref["observed"]["identity"] and facts["bytes"] == source["bytes"]
        assert desc["protected"] and desc["owner"] in ("S-1-5-18", "S-1-5-32-544", "S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464")
        assert not (mask & 0xD0156)
        rows.append({"module": item["module"], **facts, "owner": desc["owner"],
                     "protected": desc["protected"], "ordinary_mask": mask,
                     "descriptor_sha256": desc["sha256"]})
    for handle, facts in held:
        api.source_end_identity(handle, facts)
    assert len(rows) == len(held) == 6
    result["state"] = "PASS_SCOPED_READBACK"
    result["held_together_before_close"] = True
except BaseException as error:
    result["issue"] = {"type": type(error).__name__, "message": str(error)}
finally:
    result["close_issues"] = []
    for handle in reversed(list(api.owned.values())):
        if not handle.closed and not handle.close_attempted:
            try:
                handle.close(tail=True)
            except BaseException as error:
                result["close_issues"].append(type(error).__name__)
    result.update(counter=counter, budget=budget.used, peak_handles=ledger.peak_handles,
                  live_after=ledger.live_handles, retained=len(ledger.retained), file_pending=len(api.files.pending),
                  ctypes_loaded="ctypes" in sys.modules)
    if result["close_issues"] or ledger.live_handles or ledger.retained or api.files.pending:
        result["state"] = "UNKNOWN_CLOSE"
with (here / "six_source_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(result, fp, ensure_ascii=True, indent=2)
    fp.write("\n")
print(json.dumps({"state": result["state"], "sources": len(rows), "counter": counter,
                  "peak": ledger.peak_handles, "issue": result.get("issue")}))
