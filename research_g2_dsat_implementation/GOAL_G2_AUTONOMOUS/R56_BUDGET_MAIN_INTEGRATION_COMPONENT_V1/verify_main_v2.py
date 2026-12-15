"""Run the actual main prefix with a synthetic Protection and ordinary files."""
import argparse
import ast
import copy
import hashlib
import json
import os
import tempfile
import time
import types
from pathlib import Path

here = Path(__file__).resolve().parent
base = here.parent
paths = [base / "R56_BOUNDED_INITIAL_READ_CANDIDATE_V1" / "root_provider.py",
         base / "R56_BOUNDED_INITIAL_READ_CANDIDATE_V2" / "root_provider.py"]
expected = ["f65f53027045dad5bc13dd7e60766315dee10b14413573f8c77debe254fbf368",
            "9844feabb5b36698d974e91101f1ae6f24a0694903575627ecc53b90490f7ea5"]
trees = []
for path, sha in zip(paths, expected):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == sha
    trees.append(ast.parse(raw))


def need(value, code):
    if not value:
        raise RuntimeError(code)


class FixtureStop(Exception):
    pass


class RecordingFile:
    def __init__(self, path, mode, buffering, events):
        events.append(["open", Path(path).name])
        self.path, self.stream, self.events = Path(path), open(path, mode, buffering=buffering), events

    def __enter__(self):
        return self

    def __exit__(self, kind, value, traceback):
        self.events.append(["close", self.path.name])
        self.stream.close()

    def fileno(self):
        return self.stream.fileno()

    def read(self, size):
        self.events.append(["read", self.path.name, size])
        return self.stream.read(size)


def source_nodes(tree):
    main = copy.deepcopy(next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "main"))
    cls = copy.deepcopy(next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "RootBudget"))
    # Preserve the original main through both post-constructor delta imports.
    index = next(i for i, n in enumerate(main.body)
                 if isinstance(n, ast.Assign) and any(isinstance(t, ast.Tuple) for t in n.targets)
                 and any(isinstance(t, ast.Name) and t.id == "state" for target in n.targets
                         if isinstance(target, ast.Tuple) for t in target.elts))
    stop = ast.parse("capture_after(budget, counter, bootstrap_events)\nraise FixtureStop()\n").body
    main.body = main.body[:index] + stop
    return ast.fix_missing_locations(ast.Module(body=[cls, main], type_ignores=[]))


def exercise(tree, label, io_limit, tight_read, bootstrap=False):
    fd_manifest, manifest_name = tempfile.mkstemp(prefix="manifest-", suffix=".json", dir=here)
    fd_sdk, sdk_name = tempfile.mkstemp(prefix="sdk-", suffix=".bin", dir=here)
    manifest_path, sdk_path = Path(manifest_name), Path(sdk_name)
    assert manifest_path.resolve().parent == sdk_path.resolve().parent == here
    sites, observation = [], {}
    try:
        with os.fdopen(fd_sdk, "wb") as stream:
            assert stream.write(b"s" * 64) == 64
        self_path, host_path, leaf_path, python_path = [str(here / x) for x in
            ("root.py", "host.py", "leaf.py", "python.exe")]
        sdk_path_text = str(sdk_path)
        sdk_sha = hashlib.sha256(b"s" * 64).hexdigest()
        sources = [{"path": x} for x in (self_path, host_path, leaf_path, python_path)]
        sources[-1]["sha256"] = "fixture-python-sha"
        sources.append({"path": sdk_path_text, "sha256": sdk_sha, "bytes": 64})
        limits = {k: 5000 for k in ("io", "read_bytes", "win32", "clocks", "control", "payload", "directories", "pipe_hint")}
        limits["io"] = io_limit
        obj = {"schema": "r56-qualified-root-manifest/1", "max_launches": 1, "automatic_reruns": 0,
               "sources": sources, "host_sources": [], "root_limits": limits, "authority": {}}
        if tight_read:
            for _ in range(10):
                body = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
                target = len(body) + 1 + 64 + (121 if bootstrap else 0)
                if limits["read_bytes"] == target:
                    break
                limits["read_bytes"] = target
            else:
                raise AssertionError("MANIFEST_SIZE_DID_NOT_CONVERGE")
        body = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
        with os.fdopen(fd_manifest, "wb") as stream:
            assert stream.write(body) == len(body)
        flags = types.SimpleNamespace(isolated=1, no_site=1, utf8_mode=1)
        fake_sys = types.SimpleNamespace(executable=python_path, flags=flags, dont_write_bytecode=True)

        class Protection:
            def __init__(self, reader, budget, counter, native, admission):
                observation["constructor_entered"] = True
                try:
                    result = reader(sdk_path_text, 64)
                    assert result == b"s" * 64
                finally:
                    observation["constructor_budget"] = dict(budget.used)
                    observation["constructor_counter"] = dict(counter)
                self.ledger = types.SimpleNamespace(pending_remote=0)

        def capture_after(budget, counter, events):
            observation["after_constructor"] = {"budget": dict(budget.used), "counter": dict(counter),
                                                "bootstrap_events": copy.deepcopy(events)}

        def fixture_bootstrap(counter, events):
            counter["calls"] += 7
            counter["read_bytes"] += 121
            events.append({"operation": "synthetic_bootstrap_aggregate", "calls": 7, "read": 121})
            return hashlib.sha256(body).hexdigest(), {"state": "SYNTHETIC_BOOTSTRAP"}

        env = {"need": need, "runtime": lambda: None, "argparse": argparse, "os": os,
               "sys": fake_sys, "PYTHON": python_path, "Path": Path, "__file__": self_path,
               "SELF": self_path, "HOST": host_path, "LEAF": leaf_path, "SDK": sdk_path_text,
               "SDK_SHA": sdk_sha, "SDK_BYTES": 64, "PYTHON_SHA": "fixture-python-sha", "ROOT": str(here),
               "time": time, "hashlib": hashlib, "json": json, "types": types,
               "Protection": Protection, "FixtureStop": FixtureStop, "capture_after": capture_after,
               "read_manifest_bootstrap": fixture_bootstrap,
               "open": lambda path, mode, buffering: RecordingFile(path, mode, buffering, sites)}
        exec(compile(source_nodes(tree), "<actual main prefix>", "exec"), env)
        try:
            args = ["--manifest", str(manifest_path)]
            args += ["--manifest-digest-stdin"] if bootstrap else ["--manifest-sha256", hashlib.sha256(body).hexdigest()]
            env["main"](args)
        except FixtureStop:
            outcome = "FIXTURE_STOP_AFTER_DELTA_IMPORT"
        except Exception as exc:
            outcome = str(exc)
        else:
            raise AssertionError("PREFIX_UNEXPECTEDLY_CONTINUED")
        sdk_sites = [x[0] for x in sites if x[1] == sdk_path.name]
        return {"label": label, "outcome": outcome, "manifest_bytes": len(body),
                "sdk_sites": sdk_sites, "observation": observation}
    finally:
        manifest_path.unlink()
        sdk_path.unlink()


rows = [exercise(trees[0], "v1_io_exhausted", 4, False),
        exercise(trees[1], "v2_io_exhausted", 4, False),
        exercise(trees[0], "v1_read_exhausted", 8, True),
        exercise(trees[1], "v2_read_exhausted", 8, True),
        exercise(trees[1], "v2_exact", 8, False),
        exercise(trees[0], "v1_bootstrap_io_exhausted", 11, False, True),
        exercise(trees[1], "v2_bootstrap_io_exhausted", 11, False, True),
        exercise(trees[0], "v1_bootstrap_read_exhausted", 15, True, True),
        exercise(trees[1], "v2_bootstrap_read_exhausted", 15, True, True),
        exercise(trees[1], "v2_bootstrap_exact", 15, False, True)]
by = {row["label"]: row for row in rows}
assert by["v1_io_exhausted"]["sdk_sites"] == ["open", "read", "close"]
assert by["v2_io_exhausted"]["sdk_sites"] == [] and by["v2_io_exhausted"]["outcome"] == "ROOT_BUDGET"
assert by["v1_read_exhausted"]["sdk_sites"] == ["open", "read", "close"]
assert by["v2_read_exhausted"]["sdk_sites"] == ["open", "close"] and by["v2_read_exhausted"]["outcome"] == "ROOT_BUDGET"
ok = by["v2_exact"]
assert ok["outcome"] == "FIXTURE_STOP_AFTER_DELTA_IMPORT" and ok["sdk_sites"] == ["open", "read", "close"]
assert ok["observation"]["after_constructor"]["counter"]["calls"] == ok["observation"]["after_constructor"]["budget"]["io"] == 8
assert ok["observation"]["after_constructor"]["counter"]["read_bytes"] == ok["observation"]["after_constructor"]["budget"]["read_bytes"] == ok["manifest_bytes"] + 66
assert by["v1_bootstrap_io_exhausted"]["sdk_sites"] == ["open", "read", "close"]
assert by["v2_bootstrap_io_exhausted"]["sdk_sites"] == [] and by["v2_bootstrap_io_exhausted"]["outcome"] == "ROOT_BUDGET"
assert by["v1_bootstrap_read_exhausted"]["sdk_sites"] == ["open", "read", "close"]
assert by["v2_bootstrap_read_exhausted"]["sdk_sites"] == ["open", "close"] and by["v2_bootstrap_read_exhausted"]["outcome"] == "ROOT_BUDGET"
boot = by["v2_bootstrap_exact"]
assert boot["outcome"] == "FIXTURE_STOP_AFTER_DELTA_IMPORT" and boot["sdk_sites"] == ["open", "read", "close"]
assert boot["observation"]["after_constructor"]["counter"]["calls"] == boot["observation"]["after_constructor"]["budget"]["io"] == 15
assert boot["observation"]["after_constructor"]["counter"]["read_bytes"] == boot["observation"]["after_constructor"]["budget"]["read_bytes"] == boot["manifest_bytes"] + 187
print(json.dumps({"state": "PASS_ACTUAL_MAIN_PREFIX_WITH_SYNTHETIC_PROTECTION", "rows": rows,
                  "bootstrap_delivery": "SUBSTITUTED_AGGREGATE_COUNTER_ONLY",
                  "formal_native_starts": 0}, separators=(",", ":")))
