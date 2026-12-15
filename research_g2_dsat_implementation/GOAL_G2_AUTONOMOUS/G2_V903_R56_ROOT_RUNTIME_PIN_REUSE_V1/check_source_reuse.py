"""Exercise the staged ROOT methods with the current read-only Win32 facade."""

from contextlib import ExitStack
from hashlib import sha256
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import threading
import time
from types import ModuleType, SimpleNamespace


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
OLD = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V776")
ABI_NAME = "g2_platform_abi.cp312-win_amd64.pyd"


def exact(path, expected):
    data = path.read_bytes()
    assert sha256(data).hexdigest() == expected, path
    return data


def definitions(name, path, expected):
    module = ModuleType(name)
    module.__file__ = str(path)
    sys.modules[name] = module
    exec(compile(exact(path, expected), str(path), "exec", dont_inherit=True), module.__dict__)
    return module


def check():
    stage = json.loads(exact(HERE / "candidate_source_set.json",
                             "8f1aec905029b2cabef18e258c491e509cbef39b21f352a22a0490bf1443810c"))
    rows = {Path(row["path"]).name: row for row in stage["files"]}
    assert stage["formal_loader_enabled"] is False and len(rows) == 22
    for row in rows.values():
        assert len(exact(Path(row["path"]), row["sha256"])) == row["bytes"]

    current = BASE / "G2_V885_R56_REBASED_BOOTSTRAP_SOURCE_WINDOW_V1/check_rebased_bootstrap_sources.py"
    helper = definitions("_v903_readonly_support", current,
                         "21f566cfcf36b08ccb55b6cf969342690a4704166ec7b6e2f781412af90c82e7")
    selected_doc = BASE / "G2_V871_R56_SELECTED_STARTUP_AND_T01_SOURCE_WINDOW_V1/selected_source_window.actual.json"
    selected = json.loads(exact(selected_doc, "b6d6a83eec8d40cf9bbda21e59e94650a065a9cd556091f21efe7038e1f66761"))
    expected = next(row for row in selected["files"] if Path(row["path"]).name == "root_provider.py")
    support, base_sdk, base_api = helper.api_for_reading()

    with support.ordinary_actor(base_sdk, base_api) as (_, token), ExitStack() as originals:
        abi_sha = rows[ABI_NAME]["ancestor_sha256"]
        abi_path = OLD / ABI_NAME
        abi_original, abi_facts = base_sdk.hash_and_pin(base_api, abi_path, abi_sha)
        originals.enter_context(abi_original)
        spec = importlib.util.spec_from_file_location("g2_platform_abi", abi_path)
        backend = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(backend)
        base_api.source_end_identity(abi_original, {**abi_facts, "directory": False})

        for leaf in ("r56_descriptor", "file_facade", "process_facade", "direct_sdk"):
            row = rows[leaf + ".py"]
            assert row["sha256"] == row["ancestor_sha256"]
            definitions(leaf, OLD / (leaf + ".py"), row["sha256"])
        direct = sys.modules["direct_sdk"]
        root_row = rows["root_provider.py"]
        root = definitions("_v903_staged_root", Path(root_row["path"]), root_row["sha256"])
        # The candidate's future publication path has no physical object yet.
        # Exercise its methods on the earlier protected original of the same role.
        root.SELF, root.Path, root.hashlib = expected["path"], Path, hashlib
        root.threading, root.time = threading, time
        limits = {"io": 1024, "win32": 1024, "read_bytes": 1048576, "clocks": 2048, "control": 1,
                  "payload": 1, "directories": 1, "pipe_hint": 1}
        root_budget = root.RootBudget(limits, time.monotonic())
        counter = {"calls": 0, "read_bytes": 0}
        bridge = root.Bridge(root_budget, counter, SimpleNamespace(handles=set()), {"handles": 4})
        api = direct.Win32(bridge, backend)
        protection = object.__new__(root.Protection)
        protection.sdk, protection.api, protection.ordinary = direct, api, token
        protection.pins, protection.records = [], []

        controls = {}
        try:
            original, receipt = protection.pin_single_link_source(expected)
            pin = (original, receipt)
            manifest_reads = [event for event in api.budget.events if event["operation"] == "ReadFile"]
            assert sum(event["read"] for event in manifest_reads) == expected["bytes"] + 1
            events_at_recheck = len(api.budget.events)
            reused = protection.recheck_root_source(expected, pin)
            recheck_events = api.budget.events[events_at_recheck:]
            recheck = {key: sum(event[field] for event in recheck_events) for key, field in
                       (("calls", "calls"), ("read_requests", "read"), ("write_requests", "write"))}
            assert all(event["operation"] != "ReadFile" for event in recheck_events)
            assert reused == receipt and len(protection.pins) == 1 and not original.closed

            def must_refuse(name, expected_reason, reference, candidate_pin):
                at = len(api.budget.events)
                try:
                    protection.recheck_root_source(reference, candidate_pin)
                except RuntimeError as error:
                    assert str(error) == expected_reason
                    assert len(api.budget.events) == at
                    controls[name] = str(error)
                else:
                    raise AssertionError(name)

            must_refuse("wrong_digest", "ROOT_RUNTIME_SOURCE_REFERENCE", {**expected, "sha256": "0" * 64}, pin)
            must_refuse("wrong_file_id", "ROOT_RUNTIME_SOURCE_REFERENCE", {**expected, "identity": "0" * 48}, pin)
            with api.open(Path(expected["path"]), 0x120080, share=1) as not_registered:
                assert api.identity(not_registered, Path(expected["path"]))["identity"] == receipt["identity"]
                must_refuse("unregistered_open", "ROOT_SOURCE_ORIGINAL_UNAVAILABLE", expected, (not_registered, receipt))
            original.close()
            must_refuse("closed_pin", "ROOT_SOURCE_ORIGINAL_UNAVAILABLE", expected, pin)
        finally:
            for handle in reversed(protection.pins):
                if not handle.closed and not handle.close_attempted:
                    handle.close(tail=True)
        assert not api.owned and api.budget.live_handles == 0 and not api.budget.retained
    assert not base_api.budget.live_handles and not base_api.budget.retained

    result = {"schema": "g2-v903-r56-staged-root-source-reuse-control/1",
              "state": "PASS_STAGED_ROOT_METHODS_REAL_METADATA_AND_REFUSAL_CONTROLS",
              "physical_source": receipt, "staged_root_sha256": root_row["sha256"],
              "manifest_body_and_eof_requested": sum(event["read"] for event in manifest_reads),
              "runtime_recheck": {**recheck, "file_read_calls": 0, "body_and_eof_requested": 0},
              "refusals": controls, "root_source_close_returned": original.closed, "final_live_handles": api.budget.live_handles,
              "formal_R56_starts": 0, "formal_native_starts": 0, "protected_writes": 0,
              "scope": "Ordinary V776 physical source, staged V903 methods and real cp312 facade. No ROOT entry or formal accounting."}
    with (HERE / "source_reuse.actual.json").open("x", encoding="utf-8", newline="\n") as output:
        json.dump(result, output, ensure_ascii=False, indent=2)
        output.write("\n")
    print(json.dumps({key: result[key] for key in ("state", "runtime_recheck", "refusals")}))


if __name__ == "__main__":
    check()
