"""Run one synthetic 20-variant W batch using the protected R56 V26 source."""
import _sha2
import _winapi
import gc
import json
import msvcrt
import os
from pathlib import Path
import sys
import time
import types

BASE = Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS")
HERE = Path(__file__).resolve().parent
SCOPE = BASE / "G2_V472_R56_V26_PROTECTED_BOOTSTRAP_OBSERVATION_V1/scope.json"
FIXTURE = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_W_FIXTURE_INPUTS_V1\R52_LOCAL_FIXTURE_SPEC.json")
MANIFEST = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_W_FIXTURE_INPUTS_V1\R42_28_TEST_MANIFEST.json")
DRIVER = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PROJECT_INPUTS_V1\tests\test_dsat_runner_poison_classification.py")


def need(value, reason):
    if not value:
        raise ValueError(reason)


def locked(path, length, digest):
    with path.open("rb", buffering=0) as stream:
        before = os.fstat(stream.fileno())
        data = stream.read(length + 1)
        after = os.fstat(stream.fileno())
    need((before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) ==
         (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns) and
         len(data) == length and _sha2.sha256(data).hexdigest() == digest, "LOCKED_INPUT_CHANGED")
    return data


class FixtureBudget:
    def __init__(self):
        self.used = {name: 0 for name in ("io", "faults", "callbacks", "trace", "milestones", "directories", "payload")}
        self.limits = {"io": 10000, "faults": 64, "callbacks": 128, "trace": 10000000,
                       "milestones": 1000000, "directories": 32, "payload": 2097152}
        self.current_row = None
        self.attempt_witnesses = []
        self.deadline = time.monotonic() + 120

    def admit(self):
        need(time.monotonic() < self.deadline, "FIXTURE_DEADLINE")

    def io_admit(self, _operation):
        self.admit()

    def take(self, name, amount=1):
        self.used[name] += amount
        need(self.used[name] <= self.limits[name], "FIXTURE_LIMIT_" + name)


def mapped_images(backend, expected):
    indices = {name: i for i, name in enumerate(backend.API_NAMES)}
    calls = opens = closes = 0

    def invoke(name, *args):
        nonlocal calls
        calls += 1
        need(calls <= 1024, "MAPPING_CALL_LIMIT")
        frame = backend.Frame()
        backend.invoke(frame, indices[name], args)
        saved = frame.snapshot()
        need(saved["stage"] == 2, "MAPPING_RETURN_UNKNOWN")
        frame.ack()
        return saved["raw_return"]

    current = invoke("GetCurrentProcess")
    modules, needed = bytearray(4096), bytearray(4)
    need(invoke("K32EnumProcessModulesEx", current, modules, len(modules), needed, 3) == 1, "MODULE_ENUM")
    width = int.from_bytes(needed, "little")
    need(0 < width <= len(modules) and width % 8 == 0, "MODULE_COUNT")
    rows = []
    for offset in range(0, width, 8):
        address = int.from_bytes(modules[offset:offset + 8], "little")
        path_raw = bytearray(2048)
        count = invoke("K32GetModuleFileNameExW", current, address, path_raw, 1024)
        need(0 < count < 1024, "MODULE_PATH")
        path = Path(bytes(path_raw[:count * 2]).decode("utf-16-le"))
        source = expected.get(str(path).casefold())
        need(source is not None, "MODULE_SOURCE_UNHELD")
        opens += 1
        handle = _winapi.CreateFile(str(path), 0x80000000, 1, 0, 3, 0x00200000, 0)
        section = view = None
        try:
            identity = bytearray(24)
            need(invoke("GetFileInformationByHandleEx", handle, 18, identity, len(identity)) == 1, "MODULE_ID")
            value = f"{int.from_bytes(identity[:8], 'little'):016x}" + identity[8:].hex()
            need(value == source["identity"], "MODULE_OBJECT")
            section = invoke("CreateFileMappingRead", handle)
            need(section, "MODULE_SECTION")
            view = invoke("MapViewOfFileRead", section)
            need(view, "MODULE_VIEW")
            status = invoke("NtAreMappedFilesTheSame", address, view)
            need(status == 0, "MODULE_MAPPING")
            rows.append({"path": str(path), "identity": value, "kind": source["kind"], "status": status})
        finally:
            # Any failed unmap leaves the case unconfirmed; the outer owner keeps
            # the process original until termination.
            if view and invoke("UnmapViewOfFile", view) != 1:
                raise ValueError("MODULE_UNMAP_UNKNOWN")
            if section:
                _winapi.CloseHandle(section)
                closes += 1
            _winapi.CloseHandle(handle)
            closes += 1
    return {"rows": rows, "abi_calls": calls, "file_opens": opens, "handle_closes": closes,
            "read_requests": 4100 + len(rows) * (2048 + 24)}


T01_PYTHON_MODULES = ('shutil', 'bz2', 'lzma', '_compression')
_external = sys.modules['_frozen_importlib_external']


def require_t01(condition, issue):
    if not condition:
        raise ImportError(issue)


class T01SourceFinder:
    def __init__(self, rows, backend, io_call):
        require_t01(set(rows) == set(T01_PYTHON_MODULES), 'T01_SOURCE_SET')
        require_t01(not set(rows).intersection(sys.modules), 'T01_SOURCE_ALREADY_LOADED')
        self.rows = rows
        self.io_call = io_call
        self.backend = backend
        self.file_info_opcode = backend.API_NAMES.index('GetFileInformationByHandleEx')
        self.completed = {}
        self.requested = 0
        self.calls = 0

    def find_spec(self, fullname, path=None, target=None):
        if fullname not in self.rows:
            return None
        expected = self.rows[fullname]
        original = _external.PathFinder.find_spec(fullname, path, target)
        require_t01(original is not None and type(original.loader) is _external.SourceFileLoader and
                    Path(original.origin) == Path(expected['path']) and fullname not in self.completed,
                    'T01_SOURCE_RESOLUTION')
        original.loader = T01SourceLoader(fullname, original.origin, self, expected)
        original.cached = None
        return original

    def call(self, name, function, *args, **kwargs):
        self.calls += 1
        return self.io_call(name, function, *args, **kwargs)

    def identity(self, file):
        result = bytearray(24)
        frame = self.backend.Frame()
        handle = msvcrt.get_osfhandle(file.fileno())
        self.call('t01.source.identity', self.backend.invoke, frame, self.file_info_opcode,
                  (handle, 18, result, len(result)))
        saved = frame.snapshot()
        require_t01(saved['stage'] == 2 and saved['raw_return'] == 1, 'T01_SOURCE_IDENTITY_QUERY')
        frame.ack()
        return f'{int.from_bytes(result[:8], "little"):016x}' + result[8:].hex()


class T01SourceLoader(_external.SourceFileLoader):
    def __init__(self, fullname, path, finder, reference):
        super().__init__(fullname, path)
        self.finder, self.reference = finder, reference

    def get_code(self, _fullname):
        raise ImportError('T01_SOURCE_EXEC_ORIGINAL_HANDLE_REQUIRED')

    def exec_module(self, module):
        finder = self.finder
        reference = self.reference
        size = reference['bytes']
        require_t01(type(size) is int and size > 0, 'T01_SOURCE_LENGTH')
        source = finder.call('t01.source.open', Path(self.path).open, 'rb', buffering=0)
        try:
            before = finder.identity(source)
            require_t01(before == reference['identity'], 'T01_SOURCE_WRONG_ORIGINAL')
            finder.requested += size + 1
            raw = finder.call('t01.source.read', source.read, size + 1)
            digest = _sha2.sha256(raw).hexdigest()
            require_t01(len(raw) == size and digest == reference['sha256'], 'T01_SOURCE_WRONG_BYTES')
            code = self.source_to_code(raw, self.path)
            exec(code, module.__dict__)
            after = finder.identity(source)
            require_t01(after == before, 'T01_SOURCE_CHANGED_AFTER_EXEC')
        finally:
            finder.call('t01.source.close', source.close)
        finder.completed[self.name] = {'module':self.name,'path':self.path,'identity':after,
                                       'bytes':len(raw),'sha256':digest,'executed':True}


def select_t01_rows(sources):
    rows = {}
    for row in sources:
        path = Path(row['path'])
        if path.suffix == '.py' and path.stem in T01_PYTHON_MODULES:
            require_t01(path.stem not in rows, 'T01_SOURCE_AMBIGUOUS')
            rows[path.stem] = row
    require_t01(set(rows) == set(T01_PYTHON_MODULES), 'T01_SOURCE_SET_INCOMPLETE')
    return rows


def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode,
         "ISOLATED_RUNTIME")
    scope = json.loads(locked(SCOPE, 39527, "0382070dacaec6455a757cd11d7d4fbd64820e0ef97826c8c8c54e0f5e2b7a0a"))
    runtime = Path(scope["interpreter"]["path"]).parent
    need(Path(sys.executable) == Path(scope["interpreter"]["path"]) and
         tuple(map(Path, sys.path)) == (runtime / "DLLs", runtime / "Lib", runtime), "RUNTIME_PATH")
    loader_ref = scope["loader"]
    loader_raw = locked(Path(loader_ref["path"]), loader_ref["bytes"], loader_ref["sha256"])
    loader = types.ModuleType("_v499_published_loader")
    loader.__file__ = loader_ref["path"]
    sys.modules[loader.__name__] = loader
    exec(compile(loader_raw, loader.__file__, "exec"), loader.__dict__)
    need(loader._QUALIFIED_LOADER_READY is False, "FORMAL_LOADER_GATE_CHANGED")
    target, charge = loader.prepare("W")
    target.runtime()
    backend = target._DIRECT_COMPONENTS["backend"]
    fixture = json.loads(locked(FIXTURE, 1516, "5b797999f4bfcc2b18c9dfe10bbb84e2c4bf3a9c4a9aea47f9136ae00c425ef0"))
    manifest = json.loads(locked(MANIFEST, 200249, "aaf20e86f733b2eaa7b09254bfaca86b4d23ca69ef4ebf6fc001e11b9db0219d"))
    original_guard = target._DIRECT_COMPONENTS["driver_guard"].DriverImportGuard

    class TrackingGuard(original_guard):
        instances = []

        def __init__(self, data):
            super().__init__(data)
            self.instances.append(self)

    target._DIRECT_COMPONENTS["driver_guard"] = types.SimpleNamespace(DriverImportGuard=TrackingGuard)
    budget = FixtureBudget()
    target.ACTIVE_BUDGET = budget
    output = HERE / "outputs"
    budget.take("directories")
    target.io_call("component.output.mkdir", output.mkdir, exist_ok=False)
    target.OUTPUT = str(output)
    policy = {"_inputs": {"R52_LOCAL_FIXTURE_SPEC.json": fixture, "original_manifest": manifest},
              "_self_sha": "08d2b291e00a6db61c517553396b0cc359c9a4a572fba32ed4a89b9603715fe5"}
    expected = {str(Path(row["path"])).casefold(): row for row in scope["sources"]}
    allowed_origins = set(expected) | {str(DRIVER).casefold(), str(Path(__file__)).casefold()}
    variants = [(test_id, suffix) for test_id, suffixes in target.CASE_VARIANTS for suffix in suffixes]
    need(len(variants) == 20 and variants[0] == ("R52-MF-T01", "BASE"), "VARIANT_SET")
    journal_path = output / "LOCAL_CONTROL_FLOW_WITNESS.jsonl"
    journal = target.io_call("suite.witness.open", journal_path.open, "xb", buffering=0)
    journal_hash, journal_bytes, completed = _sha2.sha256(), 0, []
    mapping = None
    try:
        for test_id, suffix in variants:
            variant = test_id + "/" + suffix
            budget.current_row = {"variant_id": variant, "status": "NOT_RUN", "executed": False}
            source_finder = None
            if test_id=="R52-MF-T01" and suffix=="BASE":
                source_finder=T01SourceFinder(select_t01_rows(scope["sources"]),backend,target.io_call)
                sys.meta_path.insert(0,source_finder)
            try:
                item, witness, references = target.exercise(policy, budget, test_id, suffix)
            finally:
                if source_finder is not None:sys.meta_path.remove(source_finder)
            if source_finder is not None:
                require_t01(set(source_finder.completed)==set(T01_PYTHON_MODULES),"T01_BYTE_EXECUTION_INCOMPLETE")
            origins = []
            for name, module in tuple(sys.modules.items()):
                origin = getattr(module, "__file__", None)
                kind = getattr(getattr(module, "__spec__", None), "origin", None)
                if not isinstance(origin, str) or not origin or kind in ("built-in", "frozen"):
                    continue
                path = Path(origin)
                need(path.is_absolute() and str(path).casefold() in allowed_origins, "MODULE_ORIGIN_UNHELD")
                origins.append({"module": name, "path": str(path)})
                cache = getattr(module, "__cached__", None)
                if (isinstance(cache, str) and Path(cache).is_absolute() and
                        target.io_call("component.cache.exists", os.path.exists, cache)):
                    need(str(Path(cache)).casefold() in allowed_origins, "MODULE_CACHE_UNHELD")
            record = {"variant_id": variant, "result": item, "witness": witness, "origins": origins}
            if source_finder is not None:
                record["t01_python_consumed"]={"rows":source_finder.completed,
                    "read_requested":source_finder.requested,"selected_calls":source_finder.calls}
            line = target.canonical(record)
            need(journal_bytes + len(line) <= 524288, "WITNESS_LIMIT")
            budget.take("payload", len(line))
            need(target.io_call("suite.witness.write", journal.write, line) == len(line), "WITNESS_SHORT")
            target.io_call("suite.witness.flush", journal.flush)
            target.io_call("suite.witness.fsync", os.fsync, journal.fileno())
            journal_hash.update(line)
            journal_bytes += len(line)
            need(item["status"] == "PASS" and witness["observation_complete"], "VARIANT_FAILED")
            need(len(TrackingGuard.instances) == 1 and TrackingGuard.instances[0].hits == 1, "DRIVER_IMPORT_GUARD")
            TrackingGuard.instances.clear()
            gc.collect()
            need(all(reference() is None for reference in references), "SUBJECT_REFERENCE_RETAINED")
            if variant == "R52-MF-T01/BASE":
                mapping = mapped_images(backend, expected)
                extensions = {Path(row["path"]).name.casefold(): row for row in mapping["rows"]}
                need(all(name in extensions and extensions[name]["status"] == 0 for name in ("_bz2.pyd", "_lzma.pyd")),
                     "T01_EXTENSION_IMAGES")
            completed.append(variant)
    finally:
        target.io_call("suite.witness.close", journal.close)
    need(len(completed) == 20 and budget.used["faults"] == 37 and budget.used["callbacks"] == 66,
         "BATCH_COUNTS")
    raw = target.read_bytes(journal_path, 524288)
    need(len(raw) == journal_bytes and _sha2.sha256(raw).hexdigest() == journal_hash.hexdigest(), "WITNESS_READBACK")
    result = {"schema": "r56-v26-single-w-component/1", "state": "PASS_SYNTHETIC_V26_W_BATCH",
              "pid": os.getpid(), "variants": completed, "budget": dict(budget.used),
              "journal": {"path": str(journal_path), "bytes": journal_bytes, "sha256": journal_hash.hexdigest()},
              "post_T01_mappings": mapping, "loader_charge": charge, "explicit_source": target.PRE_IO,
              "formal_loader_ready": loader._QUALIFIED_LOADER_READY, "formal_main_called": False,
              "original28_and54": "NOT_RUN"}
    wire = (json.dumps(result, ensure_ascii=True, separators=(",", ":")) + "\n").encode("ascii")
    need(len(wire) <= 16384, "REPORT_CAP")
    sys.stdout.buffer.write(wire)
    sys.stdout.buffer.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
