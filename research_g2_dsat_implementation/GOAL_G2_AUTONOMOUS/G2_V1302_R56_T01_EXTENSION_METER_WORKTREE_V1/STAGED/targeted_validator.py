"""R53: source-gated local tests of the unmodified R51 Driver.main.

Static implementation. Nothing imports, allocates test data, opens a file,
creates a process/Job, or executes a test until the explicit main entry.
The R52 resource approvals are null; no execution is authorized by this file.
Synthetic rows bearing original IDs never certify the original 28/54 tests.
"""

PROJECT = r"D:\毕业设计\auth-lifecycle"
R56_ROOT = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V1302"
ROOT_PROVIDER_PATH = R56_ROOT + r"\root_provider.py"
DIRECT_LOADER = R56_ROOT + r"\direct_loader.py"
DIRECT_COMPONENT_PATHS = frozenset(R56_ROOT + '\\' + leaf for leaf in ('direct_loader.py', 'g2_platform_abi.cp312-win_amd64.pyd', 'r56_direct_memory.py', 'r56_descriptor.py', 'file_facade.py', 'process_facade.py', 'r56_native_direct.py', 'h_bootstrap_direct.py', 'root_bootstrap_direct.py', 'directory_recovery.py', 'file_bridge_v2.py', 'direct_sdk.py', 'driver_import_guard.py')) | frozenset(R56_ROOT + '\\' + leaf for leaf in ('serial_image_consumer.py', 'shared_runtime_catalogue.py', 'shared_runtime_startup.py')) | {R56_ROOT + '\\descendant_startup.py'} | frozenset(R56_ROOT + '\\' + leaf for leaf in ('dual_origin_grant.py', 'authenticated_serial_resolver.py'))
PROTECTION_SDK = r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py"

RESEARCH = r"D:\毕业设计\research_g2_dsat_implementation"
R52 = RESEARCH + r"\2026-11-17_r52"
SELF = R56_ROOT + r"\targeted_validator.py"
DRIVER = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PROJECT_INPUTS_V1\tests\test_dsat_runner_poison_classification.py"
RUNNER = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PROJECT_INPUTS_V1\scripts\run_dsat_current_build_regressions.py"
SUPERVISOR = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PROJECT_INPUTS_V1\scripts\run_dsat_poison28_supervisor.py"
PYTHON = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_PY312_V2\python.exe"
OUTPUT = R52 + r"\verification_runs\main_fault_001"
DRIVER_SHA = "d578403369d3e65e8b0dec0748975f14cac9815cb4a80c856097fba269fbb238"
RUNNER_SHA = "245a35d4786fdf4e43b532d11a70a9db1b9be1d5d81d1f6a3f78e1ecfd96646f"
SUPERVISOR_SHA = "2bb2c5daeca2b668f756978aa93f1d1cccad909a40c79e3836677a266bbc2777"
R52_LOCK_SHA = "8c228d4c0d83b55a2e99241323b49c35818d3cc173508e32eb6f8b7852e47601"
OLD_DRIVER_SHA = "28e9ccf96f20a634b274f5350e8044da87b33f0c73905448664a68a3c41c67fd"
SELECTOR = "R52-14x20"
CASE_VARIANTS = (
    ("R52-MF-T01", ("BASE",)),
    ("R52-MF-T02", ("BASE",)),
    ("R52-MF-T03", ("PRE_STORE", "POST_STORE")),
    ("R52-MF-T04", ("BASE",)),
    ("R52-MF-T05", ("PRE_STORE", "POST_STORE")),
    ("R52-MF-T06", ("BASE",)),
    ("R52-MF-T07", ("BASE",)),
    ("R52-MF-T08", ("BASE",)),
    ("R52-MF-T09", ("BASE",)),
    ("R52-MF-T10", ("SYSTEM_EXIT_0", "SYSTEM_EXIT_17", "KEYBOARD_INTERRUPT")),
    ("R52-MF-T11", ("SYSTEM_EXIT_0", "SYSTEM_EXIT_17", "KEYBOARD_INTERRUPT")),
    ("R52-MF-T12", ("BASE",)),
    ("R52-MF-T13", ("BASE",)),
    ("R52-MF-T14", ("BASE",)),
)
FORMAT_MARKER = "FORMAT_FAILED_FULL_MESSAGE_NOT_PRESERVED"
ATTACH_MARKER = "DIAGNOSTIC_RECORD_UNCONFIRMED"
SUBJECT_CAPS = {
    "RESULTS.json": 8192, "EARLY_FAILURE.json": 12288,
    "STATE_WITNESS.json": 4096, "TEST_MANIFEST.json": 2048,
    "SOURCE_LOCK.json": 4096, "RESOURCE_LEDGER.json": 4096,
    "stdout.log": 1024, "stderr.log": 1024,
}
SUITE_CAPS = {
    "LOCAL_RESULTS.json": 32768, "CONTROL_FLOW_WITNESS.json": 262144,
    "LOCAL_RESOURCE_LEDGER.json": 32768, "CLEANUP_STATUS.json": 16384,
    "LOCAL_SCOPE.json": 8192, "FAILURE_RECEIPT.json": 65536,
    "PROCESS_EXIT.json": 8192, "stdout.raw": 65536, "stderr.raw": 65536,
}


# The isolated candidate requires a separately qualified component loader.
_DIRECT_COMPONENTS = None

class AdmissionError(RuntimeError):
    pass


class OracleError(RuntimeError):
    pass


class CaseFault(RuntimeError):
    pass


class FormatFault(RuntimeError):
    pass


class RegistrationFault(RuntimeError):
    pass


class MarkerFault(RuntimeError):
    pass


class AttachFault(RuntimeError):
    pass


class OutputFault(RuntimeError):
    pass


class FsyncFault(RuntimeError):
    pass


class OuterFormatFault(RuntimeError):
    pass


def require(value, code):
    if not value:
        raise AdmissionError(code)


def check(value, code):
    if not value:
        raise OracleError(code)


def runtime():
    global argparse, ast, ctypes, datetime, gc, hashlib, json, os, Path
    global stat, subprocess, sys, time, traceback, types, weakref
    import argparse, ast, datetime, gc, hashlib, json, os
    from pathlib import Path
    import stat, subprocess, sys, time, traceback, types, weakref
    global PRE_IO, ACTIVE_BUDGET
    PRE_IO, ACTIVE_BUDGET = {"calls": _DIRECT_COMPONENTS["loader_charge"]["io"], "read_bytes": _DIRECT_COMPONENTS["loader_charge"]["read_bytes"], "loader_native_calls": _DIRECT_COMPONENTS["loader_charge"]["win32"]}, None
    ctypes = _DIRECT_COMPONENTS["native"].install(sys.modules[__name__], _DIRECT_COMPONENTS["backend"], "L")


def io_call(operation, action, *args, **kwargs):
    PRE_IO["calls"] += 1
    require(PRE_IO["calls"] <= 10000, "EXPLICIT_IO_CEILING")
    if ACTIVE_BUDGET is not None:
        ACTIVE_BUDGET.io_admit(operation)
        ACTIVE_BUDGET.take("io", 1)
    return action(*args, **kwargs)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode("utf-8") + b"\n"


def variant_ids():
    return [test + "/" + suffix for test, suffixes in CASE_VARIANTS for suffix in suffixes]


def checked_path(value, exists=True, *, access="metadata"):
    spelling = os.fspath(value)
    if not isinstance(spelling, str):
        raise TypeError("path must be str or os.PathLike[str]")
    spelling = spelling.replace("/", "\\")
    require(spelling and "\x00" not in spelling and not spelling.startswith("\\\\"),
            "ABSOLUTE_LOCAL_PATH")
    drive, tail = os.path.splitdrive(spelling)
    require(len(drive) == 2 and drive[1] == ":" and drive[0].lower() in "abcdefghijklmnopqrstuvwxyz"
            and tail.startswith("\\"), "ABSOLUTE_LOCAL_PATH")
    parts = tail.split("\\")
    # Inspect raw components before normpath can remove a traversal component.
    require(all(part != ".." for part in parts), "PATH_TRAVERSAL_REJECTED")
    require(all(":" not in part for part in parts), "PATH_STREAM_REJECTED")
    for part in parts:
        if not part or part == ".":
            continue
        require(not part.endswith((".", " "))
                and all(ord(char) >= 32 and char not in '<>"|?*' for char in part),
                "AMBIGUOUS_WIN32_COMPONENT")
        stem = part.split(".", 1)[0].rstrip(" ").upper()
        require(stem not in ("CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$", "CLOCK$")
                and not (stem[:3] in ("COM", "LPT") and stem[3:] in "0123456789¹²³"
                         and len(stem[3:]) == 1), "DEVICE_PATH_REJECTED")
    # Preserve case spelling used by the existing catalogue/audit callers.
    path = Path(os.path.normpath(spelling))
    require(path.is_absolute(), "ABSOLUTE_LOCAL_PATH")
    require(access in ("metadata", "input", "policy"), "PATH_ACCESS_CLASS")
    anchor = None
    if access == "policy":
        anchor = Path(os.path.normpath(RESEARCH))
        require(path.parent.is_relative_to(anchor) and path.suffix == ".json", "POLICY_SCOPE")
    elif access == "input":
        for candidate in (Path(os.path.normpath(RESEARCH)), Path(PYTHON).parent):
            if path.is_relative_to(candidate):
                anchor = candidate
                break
        fixed = str(path) in (SELF, DRIVER, RUNNER, SUPERVISOR, PYTHON, PROTECTION_SDK, ROOT_PROVIDER_PATH) or str(path) in DIRECT_COMPONENT_PATHS
        system = Path(r"C:\Windows\System32")
        if anchor is None and path.is_relative_to(system) and path.suffix.lower() == ".dll":
            anchor = system
        require(anchor is not None or fixed, "PUBLIC_INPUT_PATH_SCOPE")
    # Scope rejection precedes all filesystem probes as well as content opens.
    for item in reversed((path, *path.parents)):
        if not io_call("exists", item.exists):
            require(not exists and item in (path, path.parent), "PATH_PARENT_MISSING")
            continue
        info = io_call("lstat", item.lstat)
        require(not stat.S_ISLNK(info.st_mode) and not (getattr(info, "st_file_attributes", 0) & 0x400),
                "REPARSE_PATH_REJECTED")
        if anchor is not None and item == anchor and str(item) != str(anchor):
            expected = io_call("lstat", anchor.lstat)
            require(stat.S_ISDIR(expected.st_mode) and not stat.S_ISLNK(expected.st_mode)
                    and not (getattr(expected, "st_file_attributes", 0) & 0x400)
                    and info.st_ino != 0 and expected.st_ino != 0
                    and (info.st_dev, info.st_ino) == (expected.st_dev, expected.st_ino),
                    "PATH_ROOT_ALIAS_UNCONFIRMED")
    return path


def read_bytes(path, maximum=2097152):
    require(type(maximum) is int and 0 <= maximum <= 33554432, "INPUT_FILE_SCOPE")
    path = checked_path(path, access="input")
    before = io_call("stat", path.stat)
    require(stat.S_ISREG(before.st_mode) and 0 <= before.st_size <= maximum, "INPUT_FILE_SCOPE")
    remaining = 33554432 - PRE_IO["read_bytes"]
    require(remaining >= 0 and before.st_size <= remaining, "INPUT_READ_GUARD")
    # Keep the existing counter ceilings; retain room for open/read/close/stat.
    require(PRE_IO["calls"] + 4 <= 10000, "EXPLICIT_IO_CEILING")
    if ACTIVE_BUDGET is not None:
        ACTIVE_BUDGET.io_admit("read.open")
        require(ACTIVE_BUDGET.used["io"] + 4 <= ACTIVE_BUDGET.limits["io"],
                "RESOURCE_BUDGET_EXCEEDED")
    stream = io_call("read.open", path.open, "rb", buffering=0)
    try:
        requested = min(before.st_size + 1, remaining)
        PRE_IO["read_bytes"] += requested
        data = io_call("read", stream.read, requested)
    finally:
        io_call("read.close", stream.close)
    require(PRE_IO["read_bytes"] <= 33554432, "INPUT_READ_GUARD")
    after = io_call("stat", path.stat)
    require(len(data) == before.st_size and (before.st_dev, before.st_ino, before.st_size,
            before.st_mtime_ns) == (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns),
            "INPUT_CHANGED_OR_OVERSIZE")
    return data


def read_pin(row):
    require(type(row) is dict and {"path", "sha256", "bytes"} <= row.keys(), "PIN_REQUIRED")
    require(type(row["bytes"]) is int and 0 <= row["bytes"] <= 33554432, "SOURCE_FILE_READ_GUARD")
    data = read_bytes(row["path"], max(1, row["bytes"]))
    require(len(data) == row["bytes"] and hashlib.sha256(data).hexdigest() == row["sha256"],
            "SOURCE_LOCK_MISMATCH")
    return data


def document(reference):
    return json.loads(read_pin(reference))


def read_r52():
    raw = read_bytes(Path(R52) / "SOURCE_LOCK.json")
    require(hashlib.sha256(raw).hexdigest() == R52_LOCK_SHA, "R52_LOCK_CHANGED")
    lock = json.loads(raw)
    wanted = {"R52_SUPPLEMENTAL_TEST_PLAN.json", "R52_LOCAL_FIXTURE_SPEC.json",
              "R52_MINIMAL_RESOURCE_BUDGET.json", "R52_OUTPUT_AND_CLEANUP_CONTRACT.json"}
    values = {}
    for row in lock["delivery_files"]:
        if Path(row["path"]).name in wanted:
            values[Path(row["path"]).name] = json.loads(read_pin(row))
    require(set(values) == wanted, "R52_INPUT_CATALOGUE")
    actual = [(c["test_id"], tuple(v["variant_id"].split("/")[1] for v in c["variants"]))
              for c in values["R52_SUPPLEMENTAL_TEST_PLAN.json"]["cases"]]
    require(actual == list(CASE_VARIANTS), "TEST_IDENTITY_CHANGED")
    values["original_manifest"] = json.loads(read_pin(lock["original28_manifest"]))
    values["_guard_read_paths"] = tuple(row["path"] for row in lock["delivery_files"]) + (lock["original28_manifest"]["path"],)
    return values


T01_FIXED_SOURCES = {'_compression': {'path': 'D:\\G2-CC02-FormalHostCode-V1\\G2_R56_PY312_V2\\Lib\\_compression.py', 'bytes': 5681, 'sha256': '3ad5d60627477a60939ee44fc1bb3a05dbe8fb52f0f75039b8f5d8f1a278b981', 'identity': 'ea66413a664109315ff51b00000001000000000000000000'}, '_bz2': {'path': 'D:\\G2-CC02-FormalHostCode-V1\\G2_R56_PY312_V2\\DLLs\\_bz2.pyd', 'bytes': 88880, 'sha256': '8d91917ebf2eea3161d3f6b7834935caca29fa368a597392451f356ba9bf74c9', 'identity': 'ea66413a6641093158f51b00000001000000000000000000'}, 'bz2': {'path': 'D:\\G2-CC02-FormalHostCode-V1\\G2_R56_PY312_V2\\Lib\\bz2.py', 'bytes': 11847, 'sha256': '76ab3252924e71e859d7d90e8d3db13b6554975cfcac0fdadced4de7f8779330', 'identity': 'ea66413a6641093165f51b00000001000000000000000000'}, '_lzma': {'path': 'D:\\G2-CC02-FormalHostCode-V1\\G2_R56_PY312_V2\\DLLs\\_lzma.pyd', 'bytes': 168240, 'sha256': 'e4f4af06100b8483167b895c93527b011f3951eca566153e31a809e2583accce', 'identity': 'ea66413a664109315af51b00000001000000000000000000'}, 'lzma': {'path': 'D:\\G2-CC02-FormalHostCode-V1\\G2_R56_PY312_V2\\Lib\\lzma.py', 'bytes': 13277, 'sha256': '58fb9d2fdc8a8af7b25e218f17ea3b51bdfa53bdf40f440ab33c605974ca5c2e', 'identity': 'ea66413a664109318cf51b00000001000000000000000000'}, 'shutil': {'path': 'D:\\G2-CC02-FormalHostCode-V1\\G2_R56_PY312_V2\\Lib\\shutil.py', 'bytes': 56198, 'sha256': '53496e06742fe008fee2bccc8caeac77473e69923bec05358bd43eea467db1f8', 'identity': 'ea66413a664109319af51b00000001000000000000000000'}}

def verify_t01_runtime_catalogue(runtime_files):
    expected = {row["path"]: row for row in T01_FIXED_SOURCES.values()}
    seen = set()
    for row in runtime_files:
        path = row["path"]
        if path in expected:
            need_row = expected[path]
            require(path not in seen and all(row.get(key) == need_row[key]
                    for key in ("bytes", "sha256", "identity")), "T01_WORKER_CATALOGUE_REFERENCE")
            seen.add(path)
    require(seen == set(expected), "T01_WORKER_CATALOGUE_INCOMPLETE")


T01_PYTHON_MODULES = ('shutil','bz2','lzma','_compression')


def make_t01_source_finder(native):
    external=sys.modules['_frozen_importlib_external']
    sources={name:T01_FIXED_SOURCES[name] for name in T01_PYTHON_MODULES}
    require(not set(sources).intersection(sys.modules),'T01_SOURCE_ALREADY_LOADED')

    def request(width):
        require(PRE_IO['read_bytes']+width<=33554432,'T01_SOURCE_READ_GUARD')
        PRE_IO['read_bytes']+=width

    def identity(handle):
        file_id,standard=bytearray(24),bytearray(24)
        request(len(file_id))
        native.good('GetFileInformationByHandleEx',handle,18,file_id,len(file_id))
        request(len(standard))
        native.good('GetFileInformationByHandleEx',handle,1,standard,len(standard))
        result=f'{int.from_bytes(file_id[:8],"little"):016x}'+file_id[8:].hex()
        size=int.from_bytes(standard[8:16],'little',signed=True)
        require(int.from_bytes(standard[16:20],'little')==1 and not any(standard[20:22]),
                'T01_SOURCE_REGULAR_SINGLE_LINK')
        return result,size

    completed={}
    class SourceLoader(external.SourceFileLoader):
        def get_code(self,_fullname):
            raise ImportError('T01_SOURCE_EXEC_ORIGINAL_HANDLE_REQUIRED')

        def exec_module(self,module):
            source=sources[self.name]
            size=source['bytes']
            require(type(size) is int and 0<size<=65535,'T01_SOURCE_WIDTH')
            require(len(native.handles)<native.budget.limits.get('handles',16),'T01_SOURCE_HANDLE_RESERVE')
            handle=native.own(native.good('CreateFileW',self.path,0x80020080,1,None,3,0x00200000,None))
            try:
                before=identity(handle)
                require(before==(source['identity'],size),'T01_SOURCE_WRONG_ORIGINAL')
                width=size+1
                request(width)
                buffer,count=ctypes.create_string_buffer(width),ctypes.c_uint32()
                native.good('ReadFile',handle,buffer,width,ctypes.byref(count),None)
                require(count.value==size,'T01_SOURCE_SHORT_OR_TRAILING_BYTES')
                data=buffer.raw[:size]
                checksum=hashlib.sha256(data).hexdigest()
                require(checksum==source['sha256'],'T01_SOURCE_WRONG_BYTES')
                code=self.source_to_code(data,self.path)
                del data,buffer
                exec(code,module.__dict__)
                require(identity(handle)==before,'T01_SOURCE_CHANGED_AFTER_EXEC')
            finally:
                if not native.ownership_unknown:
                    native.close(handle)
            require(handle not in native.handles and not native.ownership_unknown,'T01_SOURCE_CLOSE_UNKNOWN')
            completed[self.name]={'path':self.path,'identity':before[0],'bytes':size,'sha256':checksum,
                                  'source_read_request':width,'native_metadata_request':96,'source_closed':True}

    class Finder:
        def find_spec(self,fullname,path=None,target=None):
            if fullname not in sources:
                return None
            origin=external.PathFinder.find_spec(fullname,path,target)
            require(origin is not None and type(origin.loader) is external.SourceFileLoader and
                    Path(origin.origin)==Path(sources[fullname]['path']) and fullname not in completed,
                    'T01_SOURCE_RESOLUTION')
            origin.loader=SourceLoader(fullname,origin.origin)
            origin.cached=None
            return origin

    return Finder(),completed


def observe_t01_loaded_paths():
    paths = {}
    for module_name, source in T01_FIXED_SOURCES.items():
        module = sys.modules.get(module_name)
        origin = getattr(module, "__file__", None)
        require(type(origin) is str and Path(origin) == Path(source["path"]), "T01_LOADED_MODULE_PATH")
        paths[module_name] = str(Path(origin))
    return paths


def verify_t01_extension_images(native):
    """Compare only the fixed T01 extension images to read-only file views."""
    wanted = {Path(T01_FIXED_SOURCES[name]["path"]): T01_FIXED_SOURCES[name]
              for name in ("_bz2", "_lzma")}
    # Reuse the T01 source budget. Failed or late calls retain the charge.
    def charge(width):
        require(PRE_IO["read_bytes"] + width <= 33554432, "T01_EXTENSION_READ_GUARD")
        PRE_IO["read_bytes"] += width

    current = native.good("GetCurrentProcess")
    modules, needed = bytearray(4096), bytearray(4)
    charge(len(modules) + len(needed))
    native.good("K32EnumProcessModulesEx", current, modules, len(modules), needed, 3)
    count = int.from_bytes(needed, "little")
    require(0 < count <= len(modules) and count % 8 == 0, "T01_MODULE_CENSUS_LIMIT")
    observed = {}
    for offset in range(0, count, 8):
        base = int.from_bytes(modules[offset:offset + 8], "little")
        raw_path = bytearray(2048)
        charge(len(raw_path))
        width = native.good("K32GetModuleFileNameExW", current, base, raw_path, 1024)
        require(0 < width < 1024, "T01_MODULE_PATH_LIMIT")
        path = Path(bytes(raw_path[:width * 2]).decode("utf-16-le"))
        if path in wanted:
            require(path not in observed, "T01_DUPLICATE_MODULE_MAPPING")
            observed[path] = base
    require(set(observed) == set(wanted), "T01_EXTENSION_MAPPING_ABSENT")

    def identity(handle):
        raw_id, standard = bytearray(24), bytearray(24)
        charge(len(raw_id))
        native.good("GetFileInformationByHandleEx", handle, 18, raw_id, len(raw_id))
        charge(len(standard))
        native.good("GetFileInformationByHandleEx", handle, 1, standard, len(standard))
        key = f"{int.from_bytes(raw_id[:8], 'little'):016x}" + raw_id[8:].hex()
        size = int.from_bytes(standard[8:16], "little", signed=True)
        require(int.from_bytes(standard[16:20], "little") == 1 and not any(standard[20:22]),
                "T01_EXTENSION_FILE_SHAPE")
        return key, size

    rows = []
    for path, source in wanted.items():
        require(len(native.handles) + 2 <= native.budget.limits.get("handles", 16),
                "T01_MAPPING_HANDLE_RESERVE")
        file = native.own(native.good("CreateFileW", str(path), 0x80020080, 1, None, 3, 0x00200000, None))
        section = None
        try:
            first = identity(file)
            require(first == (source["identity"], source["bytes"]), "T01_EXTENSION_FILE_IDENTITY")
            section = native.own(native.good("CreateFileMappingRead", file))
            view = native.good("MapViewOfFileRead", section)
            try:
                result, _ = native.call("NtAreMappedFilesTheSame", observed[path], view)
                require(result == 0, "T01_MAPPED_EXTENSION_BACKING")
            finally:
                native.unmap_direct_view(view)
            require(identity(file) == first, "T01_EXTENSION_FILE_CHANGED")
        finally:
            # An unresolved map result may own a view before registration.
            if not native.direct_views and not native.ownership_unknown:
                if section is not None:
                    native.close(section)
                native.close(file)
        rows.append({"path": str(path), "identity": first[0], "bytes": first[1],
                     "same_ntstatus": result, "unmap_returned": True, "source_closed": True})
    return {"enumerated_modules": count // 8, "rows": rows,
            "metadata_request_bytes": 4100 + count // 8 * 2048 + len(rows) * 96}


def verify_loaded_origins(runtime_lock):
    catalogue = {row["path"] for row in runtime_lock["files"]}
    for module in tuple(sys.modules.values()):
        origin = getattr(module, "__file__", None)
        if origin and Path(origin).is_absolute():
            require(str(Path(origin)) in catalogue or str(Path(origin)) == SELF,
                    "IMPORTED_ORIGIN_NOT_PINNED")
        cached = getattr(module, "__cached__", None)
        if cached and io_call("cache.exists", Path(cached).exists):
            require(str(Path(cached)) in catalogue, "CACHE_ORIGIN_NOT_PINNED")


def validate_policy(policy_path, mode):
    require(mode in ("launcher", "worker"), "MODE")
    path = checked_path(policy_path, access="policy")
    # This is the existing bounded public-control bootstrap read. Schema and
    # execution approval remain later gates, not substitutes for path admission.
    raw = read_bytes(path)
    policy = json.loads(raw)
    require(policy.get("schema") == "r53-local-main-execution/1", "POLICY_SCHEMA")
    rows = policy.get("resources", [])
    require(len(rows) == 8, "RESOURCE_LIMIT_NOT_APPROVED")
    for index, row in enumerate(rows, 1):
        approved = row.get("approved_maximum")
        require(row.get("resource_id") == "R" + str(index)
                and row.get("approval_status") == "APPROVED"
                and type(approved) is dict and bool(approved), "RESOURCE_LIMIT_NOT_APPROVED")
        require(all(type(v) is int and (v > 0 or (index == 8 and key == "automatic_reruns" and v == 0))
                    for key, v in approved.items()), "RESOURCE_UNIT_INVALID")
    require(policy.get("approved") is True and policy.get("execution_authorized") is True,
            "INDEPENDENT_EXECUTION_APPROVAL_REQUIRED")
    body = {key: value for key, value in policy.items() if key != "approval_record"}
    body_hash = hashlib.sha256(canonical(body)).hexdigest()
    approval = document(policy["approval_record"])
    require(approval.get("approved") is True
            and approval.get("policy_body_sha256") == body_hash
            and approval.get("action") == "RUN_ONE_R51_LOCAL_MAIN_14_20"
            and approval.get("max_launches") == 1, "APPROVAL_BINDING")
    require(policy.get("selector") == SELECTOR and policy.get("variant_ids") == variant_ids()
            and policy.get("max_launches") == 1 and policy.get("automatic_reruns") == 0,
            "FROZEN_SELECTION_REQUIRED")
    require(policy.get("output_root") == OUTPUT and policy.get("cwd") == PROJECT,
            "OUTPUT_OR_CWD_CHANGED")
    require(os.getcwd() == PROJECT, "ACTUAL_CWD_CHANGED")
    require(os.name == "nt" and sys.executable == PYTHON and sys.flags.isolated
            and sys.flags.no_site and sys.dont_write_bytecode and sys.flags.utf8_mode,
            "ISOLATED_WINDOWS_PYTHON_REQUIRED")
    inputs = read_r52()
    proposed = inputs["R52_MINIMAL_RESOURCE_BUDGET.json"]
    for row, original in zip(rows, proposed["resources"]):
        require(set(row["approved_maximum"]) == set(original["proposed_maximum"]), "RESOURCE_FIELDS")
        for key, value in row["approved_maximum"].items():
            require(value <= original["proposed_maximum"][key], "FROZEN_RESOURCE_SCOPE_EXCEEDED")
    minimums = {0: {"deterministic_fault_raises": 37, "execution_variants": 20,
                    "synthetic_callback_invocations": 66},
                2: {"owned_worker_job_count": 1, "root_worker_count": 1,
                    "subject_module_instances_total": 20, "original_identifier_rows_total": 560,
                    "instrumented_result_rows_total": 6},
                3: {"new_directories": 22},
                6: {"aggregate_artifact_caps_bytes": 1294336, "global_budget_bytes": 2097152}}
    for index, fields in minimums.items():
        require(all(rows[index]["approved_maximum"][key] >= value for key, value in fields.items()),
                "FROZEN_WORKLOAD_EXCEEDS_APPROVAL")
    require(rows[7]["approved_maximum"] == {
        "work_seconds": 20, "read_seconds": 25, "hard_seconds": 30,
        "automatic_reruns": 0, "future_suite_runs": 1}, "LOCAL_TIME_CONTRACT")
    expected = {SELF: None, DRIVER: DRIVER_SHA, RUNNER: RUNNER_SHA,
                SUPERVISOR: SUPERVISOR_SHA, PYTHON: None}
    sources = {row["path"]: row for row in policy.get("sources", [])}
    require(set(sources) == set(expected), "SOURCE_CATALOGUE")
    for name, frozen_hash in expected.items():
        data = read_pin(sources[name])
        require(frozen_hash is None or hashlib.sha256(data).hexdigest() == frozen_hash,
                "FROZEN_SOURCE_CHANGED")
    require(Path(__file__).absolute() == Path(SELF), "HARNESS_PATH_CHANGED")
    runtime_lock = document(policy["runtime_certificate"])
    capacity = document(policy["capacity_certificate"])
    host = document(policy["host_guard"])
    for certificate in (runtime_lock, capacity, host):
        require(certificate.get("approved") is True
                and certificate.get("scope") == "R53_LOCAL_ONLY"
                and certificate.get("harness_sha256") == sources[SELF]["sha256"],
                "CERTIFICATE_SCOPE_OR_SOURCE")
    require(runtime_lock.get("closure_verified") is True
            and runtime_lock.get("bootstrap_imports_and_DLLs_included") is True,
            "RUNTIME_CLOSURE_PENDING")
    verify_t01_runtime_catalogue(runtime_lock["files"])
    catalogue = {row["path"]: row for row in runtime_lock["files"]}
    require(len(catalogue) <= 4096 and sum(r["bytes"] for r in catalogue.values()) <= 33554432,
            "RUNTIME_CATALOGUE_GUARD")
    shared = _DIRECT_COMPONENTS.get("shared_runtime_catalogue")
    if shared is None:
        for row in catalogue.values():
            read_pin(row)
    else:
        shared.read_catalogue("W" if mode == "worker" else "L", policy["runtime_certificate"],
                              runtime_lock["files"], read_pin)
    verify_loaded_origins(runtime_lock)
    required_proofs = ("complete_normal_and_failure_payload", "implicit_IO_and_import_costs",
                       "parent_and_worker_RSS", "bootstrap_costs", "timeout_and_cleanup_costs")
    require(all(capacity.get(key) is True for key in required_proofs), "COMPLETE_COST_CERTIFICATE_PENDING")
    required_upper = capacity["resource_upper_bounds"]
    require(set(required_upper) == {"R" + str(i) for i in range(1, 9)}, "RESOURCE_BOUND_CATALOGUE")
    for row in rows:
        upper = required_upper[row["resource_id"]]
        require(set(upper) == set(row["approved_maximum"])
                and all(type(upper[key]) is int and 0 <= upper[key] <= limit
                        for key, limit in row["approved_maximum"].items()), "RESOURCE_BOUND_EXCEEDS_APPROVAL")
    require(host.get("external_parent_supervision") is True
            and host.get("parent_bootstrap_included") is True
            and host.get("whole_tree_memory_guard") is True
            and host.get("termination_and_exit_confirmation") is True,
            "EXTERNAL_HOST_SUPERVISION_PENDING")
    require(host.get("memory_limits") == rows[4]["approved_maximum"]
            and host.get("RSS_enforcement_verified") is True, "EXTERNAL_MEMORY_BOUND_PENDING")
    require(host.get("windows_build") == sys.getwindowsversion().build, "HOST_BUILD_CHANGED")
    require(host.get("hard_seconds") == 30 and host["start_monotonic"] <= time.monotonic()
            and host["deadline_monotonic"] == host["start_monotonic"] + 30,
            "HOST_BOOTSTRAP_DEADLINE_BINDING")
    require(host["deadline_monotonic"] > time.monotonic(), "HOST_DEADLINE_EXPIRED")
    require(capacity.get("variant_caps") == SUBJECT_CAPS
            and capacity.get("suite_caps") == SUITE_CAPS, "CAPACITY_CATALOGUE_CHANGED")
    allocations = capacity["allocations"]
    for owner in ("launcher", "worker"):
        require(set(allocations[owner]) == {"io", "payload", "win32"}, "ALLOCATION_FIELDS")
    for key, ceiling in (("io", rows[1]["approved_maximum"]["explicit_python_io_operations"]),
                         ("win32", rows[1]["approved_maximum"]["parent_win32_calls"]),
                         ("payload", rows[5]["approved_maximum"]["joint_payload_bytes"])):
        require(all(type(allocations[owner][key]) is int and allocations[owner][key] > 0
                    for owner in ("launcher", "worker"))
                and sum(allocations[o][key] for o in ("launcher", "worker")) <= ceiling,
                "JOINT_ALLOCATION_UNPROVED")
    policy.update(_path=str(path), _hash=hashlib.sha256(raw).hexdigest(), _body_hash=body_hash,
                  _inputs=inputs, _host=host, _runtime=runtime_lock, _capacity=capacity)
    return policy


class Budget:
    def __init__(self, policy, owner):
        rows = policy["resources"]
        self.limits = dict(policy["_capacity"]["allocations"][owner])
        self.limits.update(faults=rows[0]["approved_maximum"]["deterministic_fault_raises"],
                           callbacks=rows[0]["approved_maximum"]["synthetic_callback_invocations"],
                           trace=rows[0]["approved_maximum"]["trace_callbacks"],
                           milestones=rows[0]["approved_maximum"]["persisted_milestones"],
                           directories=rows[3]["approved_maximum"]["new_directories"])
        self.used = {key: 0 for key in self.limits}
        self.take("io", PRE_IO["calls"])
        self.take("win32", PRE_IO["loader_native_calls"])
        self.deadline = policy["_host"]["start_monotonic"] + 20
        self.read_deadline = policy["_host"]["start_monotonic"] + 25
        self.hard_deadline = policy["_host"]["deadline_monotonic"]

    def take(self, name, amount=1):
        require(type(amount) is int and amount >= 0 and name in self.limits, "RESOURCE_COUNTER_SCOPE")
        self.used[name] += amount
        require(self.used[name] <= self.limits[name], "RESOURCE_BUDGET_EXCEEDED")

    def admit(self):
        require(time.monotonic() < self.deadline, "LOCAL_WORK_DEADLINE")

    def io_admit(self, operation):
        if "mkdir" in operation:
            ceiling = self.deadline
        elif operation.startswith(("suite.", "artifact.", "worker.stdout")) or operation.endswith("close"):
            ceiling = self.hard_deadline
        else:
            ceiling = self.read_deadline
        require(time.monotonic() < ceiling, "LOCAL_IO_CUTOFF")




def full_failure(error, stage):
    # Register the known infrastructure outcome before fallible diagnostics.
    result = {"status": "ERROR", "stage": stage, "diagnostic_complete": False}
    try:
        result["full_traceback"] = "".join(traceback.format_exception(type(error), error, error.__traceback__))
        result["diagnostic_complete"] = True
    except BaseException:
        result["diagnostic_status"] = FORMAT_MARKER
    return result


class Native:
    """Owned Win32 operations; constructed only after independent policy admission."""
    def __init__(self, budget, policy):
        require(os.name == "nt" and ctypes.sizeof(ctypes.c_void_p) == 8, "WINDOWS_AMD64_REQUIRED")
        self.budget, self.policy, self.handles = budget, policy, set()
        self.close_attempted = set()
        self.stream_eof, self.stream_requests = {}, {}
        self.cleanup_reserve = policy["_capacity"]["successor_native_cleanup_reserve"]
        require(type(self.cleanup_reserve) is int and self.cleanup_reserve >= 88, "SUCCESSOR_TAIL_RESERVE")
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
        self.pending_api, self.pending_args = {}, {}
        self.ownership_unknown = False

    def call(self, name, *args, cleanup=False):
        require(time.monotonic() < self.budget.hard_deadline, "NATIVE_HARD_CUTOFF_UNCONFIRMED")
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
            raise OSError(error, "R53_WIN32_" + name)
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
        info.basic.flags, info.basic.active = 0x2000 | 0x8 | 0x100 | 0x200, 1
        limit = self.policy["resources"][4]["approved_maximum"]["worker_process_commit_bytes"]
        require(limit > 0, "WORKER_COMMIT_LIMIT")
        info.process_memory = info.job_memory = limit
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
            require(len(target) + amount <= 65536, "RAW_PIPE_CAP_EXCEEDED")
            self.stream_requests[handle] = self.stream_requests.get(handle, 0) + amount
            PRE_IO["read_bytes"] += amount
            require(PRE_IO["read_bytes"] <= 33554432, "RAW_READ_GUARD")
            data, count = ctypes.create_string_buffer(amount), ctypes.c_uint32()
            self.good("ReadFile", handle, data, amount, ctypes.byref(count), None, cleanup=cleanup)
            require(count.value <= amount, "RAW_PIPE_COUNT")
            target.extend(data.raw[:count.value])
        return True


class RefusingRow(dict):
    def __init__(self, original, context):
        dict.__init__(self, original)
        self.context = context

    def __setitem__(self, key, value):
        c = self.context
        status = key == "status" and value == "ERROR" and c.number == 3
        attach = key == "failure" and c.number in (5, 13)
        marker = key == "diagnostic_status" and c.number in (4, 13)
        if status or attach:
            error = c.faults["RegistrationFault" if status else "AttachFault"]
            if c.suffix == "POST_STORE":
                dict.__setitem__(self, key, value)
                c.event("STORE_POST_FAILURE", key=key, observed=c.row_status())
            else:
                c.event("STORE_PRE_FAILURE", key=key, observed=c.row_status())
            c.fire(error)
        if marker:
            c.event("MARKER_STORE_REFUSED", key=key, observed=c.row_status())
            c.fire(c.faults["MarkerFault"])
        return dict.__setitem__(self, key, value)


class LocalAudit:
    def __init__(self, context):
        self.context = context
        self.phase, self.test_id, self.variant = "UNIT_BOOTSTRAP", None, None
        self.limits = {"cumulative_native_payload_bytes": 36864}
        self.counts, self.arms, self.fired = {}, [], []
        self.fixtures, self.locks, self.rss_peak = 0, 0, None

    def check(self):
        self.context.budget.admit()

    def event(self, family, operation, realm, amount=0):
        self.check()
        c = self.context
        key = family + "/" + realm + "/" + operation
        self.counts[key] = self.counts.get(key, 0) + 1
        if operation == "write" and ((c.number == 6 and c.active == "RESULTS.json")
                                      or (c.number == 9 and c.active == "STATE_WITNESS.json")):
            c.event("WRITE_ADMISSION_REFUSED", artifact=c.active)
            c.fire(c.faults["OutputFault"])
        return {"operation": operation, "requested": amount, "outcome": "ATTEMPTED"}


def positions(raw):
    tree = ast.parse(raw.decode("utf-8"))
    functions = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    main = functions["main"]
    index = next(i for i, n in enumerate(main.body) if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == "results" for t in n.targets))
    audit = next(n for n in main.body if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == "audit" for t in n.targets))
    handler = next(n for n in ast.walk(main) if isinstance(n, ast.ExceptHandler) and n.body
                   and isinstance(n.body[0], ast.Assign)
                   and ast.unparse(n.body[0].targets[0]) == "result['status']")
    call_line = next(n.lineno for n in ast.walk(main) if isinstance(n, ast.Call)
                     and isinstance(n.func, ast.Name) and n.func.id == "call")
    ops = {}
    for name in ("emit_owned_evidence", "close_owned_resources"):
        ops[name] = {n.lineno: n.func.attr for n in ast.walk(functions[name])
                     if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                     and n.func.attr in ("open", "write", "flush", "fsync", "close")}
    return {"main_first": main.lineno, "capture": main.body[index + 1].lineno,
            "imports_done": audit.lineno, "store": handler.body[0].lineno,
            "store_return": handler.body[1].body[0].lineno, "attach_return": handler.body[3].lineno,
            "call": call_line, "operations": ops}


class DriverSourceWindow:
    """Keep only verified immutable source bytes, never a module, frame or callable."""
    def __init__(self, native):
        self.native = native
        self.handle = self.original = self.stamp = self.body = None
        self.started = self.finished = False
        self.body_requests = self.identity_requests = self.uses = self.peak_driver_handles = 0

    def _bill(self, width, body=False):
        require(PRE_IO["read_bytes"] + width <= 33554432, "DRIVER_SOURCE_READ_CEILING")
        PRE_IO["read_bytes"] += width
        if body:
            self.body_requests += width
        else:
            self.identity_requests += width

    def _open(self, path):
        n = self.native
        require(not n.ownership_unknown and len(n.handles) < n.budget.limits.get("handles", 16),
                "DRIVER_SOURCE_HANDLE_RESERVE")
        return n.own(n.good("CreateFileW", str(path), 0x80020080, 1, None, 3, 0x00200000, None))

    def _identity(self, h):
        n = self.native
        require(h in n.handles and h not in n.close_attempted and not n.ownership_unknown,
                "DRIVER_SOURCE_HANDLE_REQUIRED")
        ident, info = bytearray(24), bytearray(24)
        for which, data in ((18, ident), (1, info)):
            self._bill(len(data))
            n.good("GetFileInformationByHandleEx", h, which, data, len(data))
        require(int.from_bytes(info[8:16], "little", signed=True) == 59734
                and int.from_bytes(info[16:20], "little") == 1 and not any(info[20:22]),
                "DRIVER_SOURCE_FILE_SHAPE")
        return bytes(ident)

    def _stat(self, path):
        fact = io_call("stat", path.stat)
        require(stat.S_ISREG(fact.st_mode) and fact.st_nlink == 1 and fact.st_size == 59734
                and not (getattr(fact, "st_file_attributes", 0) & 0x400), "DRIVER_SOURCE_STAT")
        return (fact.st_dev, fact.st_ino, fact.st_size, fact.st_mtime_ns)

    def begin(self):
        require(not self.started and not self.finished, "DRIVER_SOURCE_START_ONCE")
        self.started = True
        path = checked_path(DRIVER, access="input")
        self.handle = self._open(path)
        self.peak_driver_handles = 1
        self.stamp = self._stat(path)
        self.original = self._identity(self.handle)
        size = self.stamp[2]
        buf, count = ctypes.create_string_buffer(size + 1), ctypes.c_uint32()
        self._bill(size + 1, body=True)
        self.native.good("ReadFile", self.handle, buf, size + 1, ctypes.byref(count), None)
        require(count.value == size, "DRIVER_SOURCE_REQUEST_WIDTH")
        data = buf.raw[:size]
        require(hashlib.sha256(data).hexdigest() == DRIVER_SHA and
                self._identity(self.handle) == self.original and self._stat(path) == self.stamp,
                "DRIVER_SOURCE_INITIAL_BINDING")
        self.body = data

    def for_module(self):
        require(self.started and not self.finished and type(self.body) is bytes
                and self.uses < 20, "DRIVER_SOURCE_WINDOW_REQUIRED")
        path = checked_path(DRIVER, access="input")
        require(self._stat(path) == self.stamp, "DRIVER_SOURCE_NAME_CHANGED")
        require(self._identity(self.handle) == self.original, "DRIVER_SOURCE_ORIGINAL_CHANGED")
        h = self._open(path)
        try:
            self.peak_driver_handles = 2
            require(self._identity(h) == self.original and self._stat(path) == self.stamp,
                    "DRIVER_SOURCE_OBJECT_CHANGED")
        finally:
            if not self.native.ownership_unknown:
                self.native.close(h)
        require(h not in self.native.handles and not self.native.ownership_unknown, "DRIVER_SOURCE_PROBE_CLOSE")
        self.uses += 1
        return self.body

    def finish(self):
        require(not self.finished, "DRIVER_SOURCE_FINISH_ONCE")
        self.finished = True
        self.body = None
        h = self.handle
        if h is not None:
            try:
                require(self.original is not None and self._identity(h) == self.original,
                        "DRIVER_SOURCE_TERMINAL_IDENTITY")
            finally:
                if not self.native.ownership_unknown and h in self.native.handles and h not in self.native.close_attempted:
                    self.native.close(h)
            require(not self.native.ownership_unknown and h not in self.native.handles,
                    "DRIVER_SOURCE_TERMINAL_CLOSE")

    def receipt(self):
        return dict(body_requests=self.body_requests, identity_requests=self.identity_requests,
                    original=(self.original.hex() if self.original is not None else None),
                    uses=self.uses, peak_driver_handles=self.peak_driver_handles, finished=self.finished,
                    body_released=self.body is None, original_closed=self.handle is not None
                    and self.handle not in self.native.handles and not self.native.ownership_unknown)


class Subject:
    def __init__(self, policy, budget, test_id, suffix):
        self.policy, self.budget, self.test_id, self.suffix = policy, budget, test_id, suffix
        self.number, self.variant_id = int(test_id[-2:]), test_id + "/" + suffix
        self.root = Path(OUTPUT) / self.variant_id.replace("/", "__")
        self.rows, self.module, self.main_code = None, None, None
        self.events, self.emissions, self.formats = [], {}, []
        self.active, self.input_state, self.last_lines = None, None, {}
        self.known, self.status_returned, self.attach_returned = False, False, False
        self.callback_count, self.capture_count, self.format_count = 0, 0, 0
        self.observer_failure, self.main_return, self.main_error = None, None, None
        fixture = policy["_inputs"]["R52_LOCAL_FIXTURE_SPEC.json"]
        classes = {k.__name__: k for k in (CaseFault, FormatFault, RegistrationFault, MarkerFault,
                                         AttachFault, OutputFault, FsyncFault, OuterFormatFault)}
        self.faults = {name: classes[name](message) for name, message in fixture["seeded_faults"].items()}
        self.base = (SystemExit(0) if suffix == "SYSTEM_EXIT_0" else SystemExit(17)
                     if suffix == "SYSTEM_EXIT_17" else KeyboardInterrupt())
        self.case_error = self.base if self.number == 11 else self.faults["CaseFault"]
        self.audit = LocalAudit(self)

    def event(self, name, **fields):
        self.budget.take("milestones")
        self.events.append({"seq": len(self.events) + 1, "event": name, **fields})

    def fire(self, error):
        self.budget.take("faults")
        self.audit.fired.append(type(error).__name__)
        self.event("INJECTED_FAILURE", kind=type(error).__name__)
        raise error

    def row(self):
        return self.rows[1] if self.rows is not None else None

    def row_status(self):
        return dict.get(self.row(), "status") if self.rows is not None else None

    def synthetic(self, slot):
        self.budget.take("callbacks")
        self.callback_count += 1
        self.event("SYNTHETIC_CALLBACK", slot=slot + 1)
        if self.number != 14 and slot == 1:
            self.fire(self.case_error)

    def local_gate(self, execution_path, audit):
        require(Path(execution_path) == Path(R52) / "R52_LOCAL_FIXTURE_SPEC.json", "UNIT_FIXTURE_PATH")
        require(audit is self.audit, "AUDIT_INSTANCE")
        inputs = {"output_root": self.root, "output_claims": set(), "output_charged": {},
                  "native_handles": [], "approved_packet_path": str(execution_path),
                  "input_pins": {DRIVER: DRIVER_SHA, SELF: self.policy["_self_sha"]}}
        self.input_state = inputs
        return {"unit_scope_only": True}, inputs

    def reserve(self, inputs, audit):
        require(inputs is self.input_state and audit is self.audit, "UNIT_RESERVE_SCOPE")
        checked_path(self.root, exists=False)
        self.budget.take("directories")
        io_call("variant.mkdir", self.root.mkdir, exist_ok=False)

    def ordered(self, target, audit, inputs):
        require(target is self.sentinel and audit is self.audit and inputs is self.input_state,
                "SYNTHETIC_BOUNDARY_SCOPE")
        suite = types.SimpleNamespace(witnesses=[])
        ordered = [(tid, (lambda index=i: self.synthetic(index))) for i, tid in enumerate(self.module.TEST_IDS)]
        return suite, ordered

    def formatter(self, error):
        self.format_count += 1
        phase = "PRIMARY" if error is self.faults["CaseFault"] else "OUTER"
        self.event("FORMATTER_ENTER", phase=phase, status=self.row_status(), known=self.known,
                   status_returned=self.status_returned)
        if phase == "PRIMARY":
            check(self.known and self.status_returned and self.row_status() == "ERROR",
                  "FORMATTER_BEFORE_ERROR_REGISTRATION")
        if self.format_count == 1 and self.number in (2, 4, 12):
            self.fire(self.faults["FormatFault"])
        if phase == "PRIMARY" and self.number == 10:
            self.fire(self.base)
        if self.format_count == 2 and self.number == 12:
            self.fire(self.faults["OuterFormatFault"])
        descriptor = self.originals["record_bounded_failure"](error)
        self.formats.append({"descriptor": descriptor, "source_error": error, "phase": phase})
        self.event("FORMATTER_RETURN", phase=phase, kind=descriptor["type"])
        return descriptor

    def emit(self, inputs, audit, name, value):
        check(name in SUBJECT_CAPS and name not in self.emissions, "EMITTER_IDENTITY_OR_RETRY")
        wire = canonical(value)
        require(len(wire) <= SUBJECT_CAPS[name], "LOCAL_COMPLETE_ARTIFACT_DOES_NOT_FIT")
        self.budget.take("payload", len(wire))
        record = self.emissions[name] = {"wire": wire, "write_returned_bytes": None,
            "open": False, "flush": False, "fsync": False, "close": False, "emit_returned": False}
        self.active = name
        self.event("EMITTER_ENTER", artifact=name)
        try:
            result = self.originals["emit_owned_evidence"](inputs, audit, name, value)
            check(result == hashlib.sha256(wire).hexdigest(), "EMITTER_DIGEST_MISMATCH")
            record["emit_returned"] = True
            self.event("EMITTER_RETURN", artifact=name)
            return result
        finally:
            self.active = None

    def fsync(self, fd):
        if (self.number == 7 and self.active == "RESULTS.json") or (
                self.number == 8 and self.active == "EARLY_FAILURE.json"):
            self.event("FSYNC_REFUSED_BEFORE_NATIVE", artifact=self.active)
            self.fire(self.faults["FsyncFault"])
        return self.real_os.fsync(fd)

    def finish_operation(self, frame, previous):
        if not previous or previous["failed"]:
            return
        name, op = previous["artifact"], previous["operation"]
        if name is None:
            return
        item = self.emissions[name]
        if op == "open":
            stream = frame.f_locals.get("stream")
            check(stream is not None and not stream.closed, "OPEN_RETURN_NOT_OBSERVED")
            item["open"] = True
        elif op == "write":
            count = frame.f_locals.get("count")
            check(type(count) is int, "WRITE_RETURN_NOT_OBSERVED")
            item["write_returned_bytes"] = count
        elif op == "close":
            stream = frame.f_locals["item"]["stream"]
            check(stream.closed, "CLOSE_RETURN_NOT_OBSERVED")
            item["close"] = True
        else:
            item[op] = True
        self.event("IO_RETURN", artifact=name, operation=op)

    def trace(self, frame, event, arg):
        try:
            code = frame.f_code
            if code is not self.main_code and code not in self.operation_codes:
                return None
            if code is self.main_code:
                if event == "call":
                    self.budget.current_row["driver_main_entry_observed"] = True
                if event == "line":
                    line = frame.f_lineno
                    if line == self.lines["imports_done"]:
                        self.real_os = self.module.os
                        self.module.os = types.SimpleNamespace(**vars(self.real_os))
                        self.module.os.fsync = self.fsync
                    if line == self.lines["capture"]:
                        self.capture_count += 1
                        check(self.capture_count == 1, "RESULT_CAPTURE_REPEATED")
                        self.rows = frame.f_locals["results"]
                        check(type(self.rows) is list and len(self.rows) == 28, "RESULT_CONTAINER_CHANGED")
                        if self.number in (3, 4, 5, 13):
                            self.rows[1] = RefusingRow(self.rows[1], self)
                        self.event("RESULT_CONTAINER_CAPTURED")
                    if line == self.lines["store"]:
                        self.event("ERROR_RECORD_ATTEMPT", known=self.known)
                    if line == self.lines["store_return"]:
                        check(self.row_status() == "ERROR", "STORE_RETURN_WITHOUT_ERROR")
                        self.status_returned = True
                        self.event("ERROR_STORE_RETURNED")
                    if line == self.lines["attach_return"]:
                        self.attach_returned = True
                        self.event("DIAGNOSTIC_STORE_RETURNED")
                if event == "exception" and frame.f_lineno == self.lines["call"] and arg[1] is self.case_error:
                    self.known = isinstance(arg[1], Exception)
                    self.event("CALL_EXCEPTION_OBSERVED", kind=type(arg[1]).__name__, ERROR_KNOWN=self.known)
            else:
                key = id(frame)
                previous = self.last_lines.get(key)
                if event == "exception":
                    if previous:
                        previous["failed"] = True
                elif event in ("line", "return"):
                    self.finish_operation(frame, previous)
                    self.last_lines.pop(key, None)
                    op = self.operation_codes[code].get(frame.f_lineno) if event == "line" else None
                    if op:
                        self.budget.take("io")
                        self.last_lines[key] = {"artifact": self.active, "operation": op, "failed": False}
                        self.event("IO_ATTEMPT", artifact=self.active, operation=op)
            return self.trace
        except BaseException:
            self.observer_failure = "TRACE_OR_ORACLE_FAILURE"
            raise

    def assemble(self):
        raw = self.budget.driver_source.for_module()
        require(len(raw) == 59734 and hashlib.sha256(raw).hexdigest() == DRIVER_SHA, "DRIVER_BYTES_CHANGED")
        self.lines = positions(raw)
        self.module = types.ModuleType("r53_real_driver_subject")
        self.module.__file__, self.module.__package__ = DRIVER, ""
        self.driver_import_guard = _DIRECT_COMPONENTS["driver_guard"].DriverImportGuard(raw)
        self.module.__dict__["__builtins__"] = self.driver_import_guard.make_builtins()
        exec(compile(raw, DRIVER, "exec", dont_inherit=True), self.module.__dict__)
        check(self.module.main.__code__.co_filename == DRIVER
              and self.module.main.__code__.co_firstlineno == self.lines["main_first"]
              and self.module.main.__globals__ is self.module.__dict__, "REAL_MAIN_IDENTITY")
        self.main_code = self.module.main.__code__
        names = ("FaultSchedule", "verify_source_and_approval_inputs", "reserve_owned_output",
                 "load_frozen_target", "build_ordered_suite", "record_bounded_failure", "emit_owned_evidence")
        self.originals = {name: getattr(self.module, name) for name in names}
        self.operation_codes = {self.originals["emit_owned_evidence"].__code__:
                self.lines["operations"]["emit_owned_evidence"],
            self.module.close_owned_resources.__code__: self.lines["operations"]["close_owned_resources"]}
        self.sentinel = object()
        self.module.FaultSchedule = lambda: self.audit
        self.module.verify_source_and_approval_inputs = self.local_gate
        self.module.reserve_owned_output = self.reserve
        self.module.load_frozen_target = lambda inputs: self.sentinel
        self.module.build_ordered_suite = self.ordered
        self.module.record_bounded_failure = self.formatter
        self.module.emit_owned_evidence = self.emit

    def _monitor_invocation(self):
        require(self.budget.used["trace"] < self.budget.limits["trace"],
                "TRACE_BUDGET_NOT_AVAILABLE")
        mon = sys.monitoring
        slot = mon.PROFILER_ID
        check(mon.get_tool(slot) is None, "TRACE_TOOL_OCCUPIED")
        targets = (self.main_code, *self.operation_codes)
        check(len(targets) == 3 and len({id(c) for c in targets}) == 3, "TRACE_TARGET_SET")
        ev = mon.events
        local = ev.PY_START | ev.LINE | ev.PY_RETURN
        global_mask = ev.RAISE | ev.PY_UNWIND
        events = ((ev.PY_START, "call"), (ev.LINE, "line"), (ev.PY_RETURN, "return"),
                  (ev.RAISE, "exception"), (ev.PY_UNWIND, "unwind"))
        registered = []
        enabled = []
        self.monitor_counts = {kind: 0 for mask, kind in events}
        self.monitor_restored = False
        self.main_exception_sites = []

        def receiver(kind):
            def deliver(code, location, *details):
                try:
                    # Charge every runtime delivery before any code-object selection.
                    self.budget.take("trace")
                    self.monitor_counts[kind] += 1
                    if self.budget.used["trace"] == self.budget.limits["trace"]:
                        # The final delivery is already charged. Finish only if this is the
                        # actual outer return. Preserve failure before raising any exception.
                        previous_failure = self.observer_failure
                        self.observer_failure = "TRACE_FINAL_DELIVERY"
                        mon.set_events(slot, 0)
                        for target in enabled:
                            mon.set_local_events(slot, target, 0)
                        require(code is self.main_code and kind in ("return", "unwind"),
                                "TRACE_BUDGET_TERMINAL_RESERVE")
                        self.observer_failure = previous_failure
                    if code is not targets[0] and code is not targets[1] and code is not targets[2]:
                        return
                    frame = sys._getframe(1)
                    check(frame.f_code is code, "TRACE_EXACT_FRAME")
                    if kind == "line":
                        check(frame.f_lineno == location, "TRACE_LINE_MISMATCH")
                    if kind == "exception":
                        check(len(details) == 1 and isinstance(details[0], BaseException),
                              "TRACE_EXCEPTION_SHAPE")
                        error = details[0]
                        if code is self.main_code and frame.f_lineno == self.lines["call"] and error is self.case_error:
                            check(not self.main_exception_sites, "TRACE_REPEATED_MAIN_EXCEPTION")
                            self.main_exception_sites.append(frame.f_lineno)
                        self.trace(frame, kind, (type(error), error, error.__traceback__))
                    elif kind == "unwind":
                        # An exceptional unwind cannot attest that a pending write returned.
                        prior = self.last_lines.get(id(frame))
                        check(not prior or prior["failed"], "TRACE_OPERATION_EXCEPTION_MISSING")
                        self.trace(frame, "return", None)
                    else:
                        self.trace(frame, kind, details[0] if details else None)
                except BaseException:
                    self.observer_failure = "TRACE_OR_ORACLE_FAILURE"
                    raise
            return deliver

        mon.use_tool_id(slot, "G2-R56-Worker")
        masks_owned = False
        try:
            check(mon.get_events(slot) == 0 and all(mon.get_local_events(slot, c) == 0 for c in targets),
                  "TRACE_STALE_EVENT_MASK")
            masks_owned = True
            for mask, kind in events:
                fn = receiver(kind)
                previous = mon.register_callback(slot, mask, fn)
                registered.append((mask, previous, fn))
                check(previous is None, "TRACE_STALE_CALLBACK")
            for code in targets:
                mon.set_local_events(slot, code, local)
                enabled.append(code)
            mon.set_events(slot, global_mask)
            try:
                self.main_return = self.module.main()
            except BaseException as error:
                self.main_error = error
        finally:
            try:
                if masks_owned:
                    mon.set_events(slot, 0)
                for code in enabled:
                    mon.set_local_events(slot, code, 0)
                restored = True
                for mask, prior, fn in reversed(registered):
                    restored = (mon.register_callback(slot, mask, prior) is fn) and restored
                check(restored and mon.get_events(slot) == 0 and
                      all(mon.get_local_events(slot, c) == 0 for c in enabled), "TRACE_RESTORE_FAILED")
            finally:
                mon.free_tool_id(slot)
            self.monitor_restored = mon.get_tool(slot) is None
        check(self.monitor_restored, "TRACE_TOOL_NOT_RELEASED")

    def invoke(self):
        self.assemble()
        old_trace, old_argv = sys.gettrace(), sys.argv
        check(old_trace is None, "PREEXISTING_TRACE_REJECTED")
        try:
            sys.argv = [DRIVER, "--execution-lock", str(Path(R52) / "R52_LOCAL_FIXTURE_SPEC.json")]
            self._monitor_invocation()
        finally:
            sys.argv = old_argv
            check(sys.gettrace() is old_trace and sys.argv is old_argv, "RESTORE_UNCONFIRMED")
        check(self.observer_failure is None and self.capture_count == 1, "INDEPENDENT_OBSERVER_INCOMPLETE")
        check(len(self.main_exception_sites) == int(self.number != 14), "TRACE_CALLBACK_IDENTITY_COUNT")

    def restore(self):
        if self.module is not None and hasattr(self, "originals"):
            for name, value in self.originals.items():
                setattr(self.module, name, value)
            if hasattr(self, "real_os"):
                self.module.os = self.real_os
        if self.input_state is not None:
            check(all(item["stream"].closed for item in self.input_state["native_handles"]),
                  "SUBJECT_STREAM_NOT_RECLAIMED")


def protocol_confirmed(record):
    return bool(record and record["open"] and record["write_returned_bytes"] == len(record["wire"])
                and record["flush"] and record["fsync"] and record["close"] and record["emit_returned"])


def independent_oracle(c):
    n = c.number
    check(c.rows is not None and c.capture_count == 1, "NO_REAL_RESULTS_REFERENCE")
    ids = tuple(c.module.TEST_IDS)
    check(ids == tuple(r["test_id"] for r in c.policy["_inputs"]["original_manifest"]["rows"]),
          "FROZEN_ORIGINAL_ID_DIFFERENCE")
    check(len(ids) == 28 and tuple(dict.__getitem__(row, "test_id") for row in c.rows) == ids,
          "CASE_ORDER_OR_IDENTITY_CHANGED")
    status = "PASS" if n == 14 else "RUNNING" if n == 11 or (n == 3 and c.suffix == "PRE_STORE") else "ERROR"
    expected = ["PASS"] * 28 if n == 14 else ["PASS", status] + ["NOT_RUN"] * 26
    check([dict.__getitem__(row, "status") for row in c.rows] == expected, "RESULT_STATUS_OR_UNEXECUTED_CHANGED")
    check(c.callback_count == (28 if n == 14 else 2), "CALLBACK_COUNT_OR_REPEAT")
    check(c.known == (n not in (11, 14)), "KNOWN_ERROR_NOT_ACTUALLY_OBSERVED")
    check(c.status_returned == (n not in (3, 11, 14)), "STORE_ACKNOWLEDGEMENT_WRONG")
    check(c.attach_returned == (n in (1, 6, 7, 8, 9)), "DIAGNOSTIC_ACKNOWLEDGEMENT_WRONG")
    marker = FORMAT_MARKER if n in (2, 10, 12) else ATTACH_MARKER if n == 5 else None
    check(dict.get(c.row(), "diagnostic_status") == marker, "DIAGNOSTIC_MARKER_WRONG")
    check(marker is not None or "diagnostic_status" not in c.row(), "FALSE_DIAGNOSTIC_MARKER")
    primary = [r for r in c.formats if r["phase"] == "PRIMARY"]
    has_d1 = n in (1, 6, 7, 8, 9) or (n == 5 and c.suffix == "POST_STORE")
    if has_d1:
        check(len(primary) == 1 and dict.get(c.row(), "failure") is primary[0]["descriptor"], "D1_IDENTITY_LOST")
    else:
        check("failure" not in c.row(), "FALSE_DIAGNOSTIC_ATTACHMENT")
    for index, row in enumerate(c.rows):
        allowed_keys = {"test_id", "status"}
        if index == 1:
            if marker is not None:
                allowed_keys.add("diagnostic_status")
            if has_d1:
                allowed_keys.add("failure")
        check(set(dict.keys(row)) == allowed_keys, "RESULT_SCHEMA_CHANGED")
    expected_formats = {1: 1, 2: 2, 3: 1, 4: 2, 5: 2, 6: 1, 7: 1,
                        8: 1, 9: 2, 10: 1, 11: 0, 12: 2, 13: 2, 14: 0}
    check(c.format_count == expected_formats[n], "FORMATTER_COUNT_OR_RETRY")
    outer_name = {2: "FormatFault", 3: "RegistrationFault", 4: "MarkerFault", 5: "AttachFault",
                  9: "OutputFault", 13: "MarkerFault"}.get(n)
    outers = [r for r in c.formats if r["phase"] == "OUTER"]
    check(len(outers) == (1 if outer_name else 0), "OUTER_DESCRIPTOR_COUNT")
    if outer_name:
        check(outers[0]["source_error"] is c.faults[outer_name], "OUTER_ERROR_IDENTITY_CHANGED")
    for formatted in c.formats:
        error, descriptor = formatted["source_error"], formatted["descriptor"]
        check(descriptor["type"] == type(error).__name__ and descriptor["status"] == "ERROR"
              and descriptor["retry"] is False and type(descriptor["full_traceback"]) is str
              and error.args[0] in descriptor["full_traceback"], "REAL_DIAGNOSTIC_CONTENT_CHANGED")
    expected_error = (c.faults["OutputFault"] if n == 6 else c.faults["FsyncFault"] if n in (7, 8)
                      else c.base if n in (10, 11) else c.faults["OuterFormatFault"] if n == 12 else None)
    if expected_error is None:
        check(c.main_error is None and c.main_return == (0 if n == 14 else 1), "MAIN_RETURN_CLASS")
    else:
        check(c.main_error is expected_error and c.main_return is None, "EXCEPTION_IDENTITY_OR_CLASS")
        if n in (10, 11):
            check(type(c.main_error) is type(c.base) and c.main_error.args == c.base.args,
                  "BASE_EXCEPTION_PROPAGATION_CHANGED")
    attempts = [e for e in c.events if e["event"] == "ERROR_RECORD_ATTEMPT"]
    check(len(attempts) == (1 if c.known else 0), "ERROR_REGISTRATION_REPEATED_OR_MISSING")
    if c.known:
        observed = next(e for e in c.events if e["event"] == "CALL_EXCEPTION_OBSERVED")
        check(observed["seq"] < attempts[0]["seq"], "KNOWN_ERROR_ORDER")
    for entry in (e for e in c.events if e["event"] == "FORMATTER_ENTER" and e["phase"] == "PRIMARY"):
        recorded = next(e for e in c.events if e["event"] == "ERROR_STORE_RETURNED")
        check(attempts[0]["seq"] < recorded["seq"] < entry["seq"]
              and entry["status"] == "ERROR" and entry["status_returned"], "FORMATTER_PRECEDES_RECORD")
    all_names = ["STATE_WITNESS.json", "TEST_MANIFEST.json", "SOURCE_LOCK.json", "EARLY_FAILURE.json",
                 "RESOURCE_LEDGER.json", "stdout.log", "stderr.log", "RESULTS.json"]
    names = ([] if n in (10, 11, 12) else all_names[:4] if n == 8 else
             [all_names[0]] + all_names[3:] if n == 9 else all_names[:3] + all_names[4:]
             if n == 14 else all_names[3:] if n in (2, 3, 4, 5, 13) else all_names)
    check(list(c.emissions) == names, "REAL_OUTPUT_ORDER_CHANGED")
    actual_names = {p.name for p in io_call("variant.listdir", lambda: list(c.root.iterdir()))}
    check(actual_names == set(names), "UNEXPECTED_OR_MISSING_ARTIFACT")
    decoded, protocols = {}, {}
    failed = "RESULTS.json" if n in (6, 7) else "EARLY_FAILURE.json" if n == 8 else "STATE_WITNESS.json" if n == 9 else None
    for name, record in c.emissions.items():
        path = checked_path(c.root / name)
        info = io_call("artifact.stat", path.stat)
        check(info.st_nlink == 1, "ARTIFACT_ALIAS_REJECTED")
        data = read_bytes(path, SUBJECT_CAPS[name])
        check(c.input_state["output_charged"][name] == len(record["wire"]), "FAILURE_CHARGE_REFUNDED")
        if (n == 6 and name == "RESULTS.json") or (n == 9 and name == "STATE_WITNESS.json"):
            check(data == b"" and record["write_returned_bytes"] is None
                  and not record["flush"] and not record["fsync"] and record["close"], "WRITE_REFUSAL_BOUNDARY")
        else:
            check(data == record["wire"], "INDEPENDENT_FILE_BYTES_DIFFER")
            decoded[name] = json.loads(data)
        protocols[name] = protocol_confirmed(record)
        check(protocols[name] == (name != failed), "FALSE_PROTOCOL_ACK")
        if name == failed and n in (7, 8):
            check(record["write_returned_bytes"] == len(record["wire"]) and record["flush"]
                  and not record["fsync"] and record["close"] and not record["emit_returned"], "FSYNC_REFUSAL_BOUNDARY")
    if "RESULTS.json" in decoded:
        result = decoded["RESULTS.json"]
        check(result["cases"] == c.rows and result["passed"] == (n == 14)
              and result["native_durability_proved"] is False
              and result["actual_exit_observed"] == "NOT_MEASURED", "FALSE_RESULTS_OR_DURABILITY")
    if "EARLY_FAILURE.json" in decoded:
        check(c.formats and decoded["EARLY_FAILURE.json"] == c.formats[-1]["descriptor"], "EARLY_WRONG_DESCRIPTOR")
    if n == 1:
        check(decoded["EARLY_FAILURE.json"] == decoded["RESULTS.json"]["cases"][1]["failure"], "DUPLICATE_D1_CHANGED")
    if n == 9:
        check(decoded["EARLY_FAILURE.json"]["type"] == "OutputFault"
              and decoded["RESULTS.json"]["cases"][1]["failure"]["type"] == "CaseFault", "D1_D2_OVERWRITE")
    recorded = c.row_status() == "ERROR"
    return {"test_id": c.test_id, "variant_id": c.variant_id, "status": "PASS",
            "scope": "REAL_DRIVER_MAIN_WITH_SYNTHETIC_BOUNDARIES", "original28_and54": "NOT_RUN",
            "ERROR_KNOWN": c.known, "ERROR_RECORDED": recorded,
            "status_store_returned": c.status_returned, "diagnostic_store_returned": c.attach_returned,
            "ERROR_COMMITTED": recorded and protocols.get("RESULTS.json", False),
            "ERROR_PERSISTENCE_UNKNOWN": not protocols.get("RESULTS.json", False),
            "physical_durability_proved": False, "subject_return": c.main_return,
            "subject_exception": None if c.main_error is None else {
                "type": type(c.main_error).__name__, "args": list(c.main_error.args)},
            "worker_native_exit": "SEPARATELY_OBSERVED_BY_LAUNCHER", "protocols": protocols}




def exercise(policy, budget, test_id, suffix):
    budget.current_row["status"] = "RUNNING"
    budget.current_row["executed"] = True
    witness = {"variant_id": test_id + "/" + suffix, "events": [], "descriptors": [],
               "output_charges": {}, "result_statuses": [], "observation_complete": False}
    budget.attempt_witnesses.append(witness)
    c = None
    try:
        c = Subject(policy, budget, test_id, suffix)
        witness["events"] = c.events
        c.invoke()
        result = independent_oracle(c)
        witness["observation_complete"] = True
        references = [weakref.ref(c.module), weakref.ref(c)]
        return result, witness, references
    finally:
        if c is not None:
            try:
                witness["descriptors"] = [r["descriptor"] for r in c.formats]
                if c.input_state is not None:
                    witness["output_charges"] = dict(c.input_state["output_charged"])
                if c.rows is not None:
                    witness["result_statuses"] = [dict.__getitem__(r, "status") for r in c.rows]
            finally:
                c.restore()


def case_T01(policy, budget, suffix):
    return exercise(policy, budget, "R52-MF-T01", suffix)


def case_T02(policy, budget, suffix):
    return exercise(policy, budget, "R52-MF-T02", suffix)


def case_T03(policy, budget, suffix):
    return exercise(policy, budget, "R52-MF-T03", suffix)


def case_T04(policy, budget, suffix):
    return exercise(policy, budget, "R52-MF-T04", suffix)


def case_T05(policy, budget, suffix):
    return exercise(policy, budget, "R52-MF-T05", suffix)


def case_T06(policy, budget, suffix):
    return exercise(policy, budget, "R52-MF-T06", suffix)


def case_T07(policy, budget, suffix):
    return exercise(policy, budget, "R52-MF-T07", suffix)


def case_T08(policy, budget, suffix):
    return exercise(policy, budget, "R52-MF-T08", suffix)


def case_T09(policy, budget, suffix):
    return exercise(policy, budget, "R52-MF-T09", suffix)


def case_T10(policy, budget, suffix):
    return exercise(policy, budget, "R52-MF-T10", suffix)


def case_T11(policy, budget, suffix):
    return exercise(policy, budget, "R52-MF-T11", suffix)


def case_T12(policy, budget, suffix):
    return exercise(policy, budget, "R52-MF-T12", suffix)


def case_T13(policy, budget, suffix):
    return exercise(policy, budget, "R52-MF-T13", suffix)


def case_T14(policy, budget, suffix):
    return exercise(policy, budget, "R52-MF-T14", suffix)


def worker_io_guard(policy):
    allowed_reads = {str(Path(row["path"])) for row in policy["_runtime"]["files"]}
    allowed_reads.update((SELF, DRIVER, RUNNER, SUPERVISOR, PYTHON, policy["_path"]))
    # All fixed R52 input pins are read-only; no production directory is admitted.
    allowed_reads.add(str(Path(R52) / "SOURCE_LOCK.json"))
    allowed_reads.update(policy["_inputs"]["_guard_read_paths"])
    root = Path(OUTPUT)
    def guard(event, args):
        if event.startswith(("socket.", "sqlite3.", "subprocess.")) or event in (
                "os.system", "os.exec", "os.posix_spawn", "os.fork", "os.spawn"):
            raise AdmissionError("WORKER_EXTERNAL_ACTION_REJECTED")
        if event in ("os.remove", "os.rmdir", "os.rename", "os.link", "os.symlink"):
            raise AdmissionError("WORKER_DELETION_OR_REBIND_REJECTED")
        if event == "open":
            value = args[0]
            if type(value) is int:
                require(value in (0, 1, 2), "WORKER_FD_SCOPE")
                return
            path = Path(os.path.abspath(value))
            flags = args[2]
            write = bool(flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND))
            require(path.is_relative_to(root) if write else
                    (path.is_relative_to(root) or str(path) in allowed_reads), "WORKER_FILE_SCOPE")
        if event == "os.mkdir":
            require(Path(os.path.abspath(args[0])).is_relative_to(root), "WORKER_DIRECTORY_SCOPE")
        if event == "ctypes.dlopen":
            require(str(args[0]).lower() == "kernel32.dll", "WORKER_DLL_SCOPE")
    sys.addaudithook(guard)


def bootstrap_read_exact(native, handle, length):
    require(type(length) is int and 0 <= length <= 4092, "BOOTSTRAP_READ_SIZE")
    data = bytearray()
    while len(data) < length:
        remaining = length - len(data)
        require(PRE_IO["read_bytes"] + remaining <= 33554432, "BOOTSTRAP_READ_GUARD")
        PRE_IO["read_bytes"] += remaining
        buffer, returned = ctypes.create_string_buffer(remaining), ctypes.c_uint32()
        ok, error = io_call("bootstrap.read", native.call, "ReadFile", handle, buffer, remaining,
                            ctypes.byref(returned), None)
        if not ok:
            if error == 109:
                break
            raise OSError(error, "R53_WIN32_ReadFile")
        require(returned.value <= remaining, "BOOTSTRAP_READ_COUNT")
        if returned.value == 0:
            break
        data.extend(buffer.raw[:returned.value])
    return bytes(data)


def bootstrap_require_eof(native, handle):
    require(PRE_IO["read_bytes"] + 1 <= 33554432, "BOOTSTRAP_EOF_READ_GUARD")
    PRE_IO["read_bytes"] += 1
    buffer, returned = ctypes.create_string_buffer(1), ctypes.c_uint32()
    ok, error = io_call("bootstrap.eof", native.call, "ReadFile", handle, buffer, 1,
                        ctypes.byref(returned), None)
    require(not ok and error == 109 and returned.value == 0, "BOOTSTRAP_EOF_UNCONFIRMED")


def read_bootstrap(policy, native, handle):
    import msvcrt
    require(handle > 0 and msvcrt.get_osfhandle(sys.stdin.fileno()) == handle,
            "INHERITED_BOOTSTRAP_HANDLE")
    require(native.good("GetFileType", handle) == 3, "BOOTSTRAP_NOT_PIPE")
    prefix = bootstrap_read_exact(native, handle, 4)
    require(len(prefix) == 4, "BOOTSTRAP_PREFIX_INCOMPLETE")
    length = int.from_bytes(prefix, "little")
    require(0 < length <= 4092, "BOOTSTRAP_LENGTH")
    raw = bootstrap_read_exact(native, handle, length)
    require(len(raw) == length, "BOOTSTRAP_BODY_INCOMPLETE")
    bootstrap_require_eof(native, handle)
    packet = json.loads(raw)
    require(packet["policy_sha256"] == policy["_hash"] and packet["child_pid"] == os.getpid()
            and packet["parent"]["pid"] == os.getppid(), "WORKER_BOOTSTRAP_BINDING")
    scope = json.loads(read_bytes(Path(OUTPUT) / "LOCAL_SCOPE.json"))
    require(scope["policy_sha256"] == policy["_hash"] and scope["child"]["pid"] == os.getpid()
            and scope["parent"] == packet["parent"]
            and hashlib.sha256(bytes.fromhex(packet["nonce"])).hexdigest() == scope["nonce_sha256"],
            "WORKER_SCOPE_RECEIPT_BINDING")
    current = native.good("GetCurrentProcess")
    require(native.identity(current) == scope["child"], "WORKER_CREATION_IDENTITY")
    native.in_job(current, None)
    limits, returned = native.EXT(), ctypes.c_uint32()
    # NULL queries the calling process's job; no Job handle is inherited by the
    # worker, so parent-handle closure retains kill-on-close semantics.
    native.good("QueryInformationJobObject", None, 9, ctypes.byref(limits), ctypes.sizeof(limits),
                ctypes.byref(returned))
    require(limits.basic.active == 1 and limits.basic.flags & 0x2000
            and limits.process_memory == policy["resources"][4]["approved_maximum"]["worker_process_commit_bytes"],
            "WORKER_CONTAINMENT_UNCONFIRMED")
    require(scope.get("owned_job_membership_confirmed_before_resume") is True, "LAUNCHER_JOB_RECEIPT")
    io_call("bootstrap.close", sys.stdin.close)
    return scope


def worker_native_custody(native):
    pending = {
        "views": len(native.direct_views),
        "handles": len(native.handles),
        "return_slots": len(native.native_return_slots),
        "calls": len(native.pending_api),
        "ownership_unknown": native.ownership_unknown,
    }
    state = "RETAINED_UNKNOWN" if any(pending.values()) else "RELEASE_CONFIRMED"
    return {"state": state, **pending}


def run_worker(policy, bootstrap_handle):
    global ACTIVE_BUDGET
    budget = Budget(policy, "worker")
    ACTIVE_BUDGET = budget
    native = Native(budget, policy)
    scope = read_bootstrap(policy, native, bootstrap_handle)
    verify_loaded_origins(policy["_runtime"])
    require(scope["original28_and54"] == "NOT_RUN", "SYNTHETIC_SCOPE_REQUIRED")
    worker_io_guard(policy)
    store = OwnedStore(Path(OUTPUT), budget)
    results = [{"variant_id": value, "status": "NOT_RUN", "executed": False,
                "driver_main_entry_observed": False, "original28_and54": "NOT_RUN"} for value in variant_ids()]
    budget.attempt_witnesses = []
    current, infrastructure = None, None
    budget.driver_source = DriverSourceWindow(native)
    try:
        budget.driver_source.begin()
        for test_id, suffixes in CASE_VARIANTS:
            function = globals()["case_T" + test_id[-2:]]
            for suffix in suffixes:
                current = next(row for row in results if row["variant_id"] == test_id + "/" + suffix)
                budget.admit()
                budget.current_row = current
                source_finder = None
                if test_id=="R52-MF-T01" and suffix=="BASE":
                    source_finder,source_receipts=make_t01_source_finder(native)
                    sys.meta_path.insert(0,source_finder)
                try:
                    result, witness, references = function(policy, budget, suffix)
                finally:
                    if source_finder is not None:sys.meta_path.remove(source_finder)
                verify_loaded_origins(policy["_runtime"])
                if source_finder is not None:
                    require(set(source_receipts)==set(T01_PYTHON_MODULES),"T01_SOURCE_EXECUTION_INCOMPLETE")
                    witness["T01_python_consumed"]=source_receipts
                    witness["T01_loaded_paths"] = observe_t01_loaded_paths()
                    witness["T01_extension_backing"] = verify_t01_extension_images(native)
                gc.collect()
                check(all(reference() is None for reference in references), "LIVE_SUBJECT_REFERENCES_RETAINED")
                current.update(result)
        check(len(results) == 20 and budget.used["faults"] == 37 and budget.used["callbacks"] == 66,
              "COMPLETE_VARIANT_OR_FAULT_COUNT")
        check(budget.driver_source.uses == 20, "DRIVER_SOURCE_USE_COUNT")
        budget.driver_source.finish()
        shared = _DIRECT_COMPONENTS.get("shared_runtime_catalogue")
        if shared is not None:
            native.terminal_image_proof = shared.before_success_receipt(native, counter=PRE_IO)
    except BaseException as error:
        if current is not None and current["executed"]:
            current["status"] = "ERROR"
        infrastructure = full_failure(error, "WORKER_EXECUTION_OR_ORACLE")
    finally:
        if not budget.driver_source.finished:
            try:
                budget.driver_source.finish()
            except BaseException as error:
                cleanup = full_failure(error, "DRIVER_SOURCE_CLOSE")
                if infrastructure is None:
                    infrastructure = cleanup
                else:
                    infrastructure["source_cleanup_issue"] = cleanup
    witnesses = budget.attempt_witnesses
    native_custody = worker_native_custody(native)
    passed = (infrastructure is None and len(results) == 20
              and all(r["status"] == "PASS" for r in results)
              and native_custody["state"] == "RELEASE_CONFIRMED")
    store.emit("CONTROL_FLOW_WITNESS.json", {"variants": witnesses, "infrastructure_failure": infrastructure})
    store.emit("LOCAL_RESOURCE_LEDGER.json", {"owner": "worker", "used_before_ledger": dict(budget.used),
        "driver_source_window": budget.driver_source.receipt(),
        "terminal_image_proof": getattr(native, "terminal_image_proof", None),
        "source_read_requests_before_ledger": PRE_IO["read_bytes"],
        "source_counter_scope": "explicit calls/source operations; implicit I/O requires independent certificate",
        "native_calls": native.calls, "native_custody": native_custody,
        "original28_and54": "NOT_RUN", "physical_durability_proved": False})
    store.emit("LOCAL_RESULTS.json", {"scope": SELECTOR, "variant_ids": variant_ids(), "variants": results,
        "passed": passed, "Driver_SHA256": DRIVER_SHA, "original28_and54": "NOT_RUN",
        "infrastructure_error": infrastructure is not None})
    summary = canonical({"scope": SELECTOR, "completed": len(witnesses), "passed": passed,
                         "native_custody": native_custody,
                         "source_read_requests_before_summary": PRE_IO["read_bytes"]})
    require(len(summary) <= 4096, "WORKER_SUMMARY_CAP")
    budget.take("payload", len(summary))
    count = io_call("worker.stdout", sys.stdout.buffer.write, summary)
    require(count == len(summary), "WORKER_STDOUT_SHORT_WRITE")
    io_call("worker.stdout.flush", sys.stdout.buffer.flush)
    return 0 if passed else 1


class OwnedStore:
    def __init__(self, root, budget):
        self.root, self.budget, self.claims, self.records = root, budget, set(), {}

    def emit(self, name, value, raw=False):
        require(name in SUITE_CAPS and name not in self.claims, "SUITE_OUTPUT_ONCE")
        self.claims.add(name)
        data = value if raw else canonical(value)
        require(type(data) is bytes and len(data) <= SUITE_CAPS[name], "COMPLETE_SUITE_OUTPUT_DOES_NOT_FIT")
        self.budget.take("payload", len(data))
        stream = io_call("suite.open", (self.root / name).open, "xb", buffering=0)
        row = self.records[name] = {"requested": len(data), "returned": None,
                                   "flush": False, "fsync": False, "close": False}
        try:
            row["returned"] = io_call("suite.write", stream.write, data)
            require(row["returned"] == len(data), "SUITE_SHORT_WRITE")
            io_call("suite.flush", stream.flush); row["flush"] = True
            io_call("suite.fsync", os.fsync, stream.fileno()); row["fsync"] = True
        finally:
            io_call("suite.close", stream.close); row["close"] = stream.closed
        require(row["close"], "SUITE_CLOSE_UNCONFIRMED")
        return hashlib.sha256(data).hexdigest()


def create_suspended_worker(native, policy, job, state, protection):
    stdin_r, stdin_w = native.pipe(4096, child_read=True)
    stdout_r, stdout_w = native.pipe(32768)
    stderr_r, stderr_w = native.pipe(32768)
    state.update(stdin_w=stdin_w, stdout_r=stdout_r, stderr_r=stderr_r,
                 unused_child_ends=(stdin_r, stdin_w, stdout_w, stderr_w))
    control = _DIRECT_COMPONENTS.get("descendant_control")
    require(control is not None or "shared_runtime_catalogue" not in _DIRECT_COMPONENTS,
            "R56_DESCENDANT_CONTROL_REQUIRED")
    original_stdio = (stdin_r, stdout_w, stderr_w)
    edge = None
    if control is not None:
        edge = _DIRECT_COMPONENTS["descendant_startup"].PreparedDescendant(control, native, "L", "W", original_stdio)
        state["unused_child_ends"] = (*state.get("unused_child_ends", ()), *edge.readers)
    handle_vector = original_stdio if edge is None else edge.inherited
    inherited = (ctypes.c_void_p * len(handle_vector))(*handle_vector)
    size = ctypes.c_size_t()
    ok, error = native.call("InitializeProcThreadAttributeList", None, 1, 0, ctypes.byref(size))
    require(not ok and error == 122 and 0 < size.value <= 65536, "ATTRIBUTE_SIZE_QUERY")
    storage = ctypes.create_string_buffer(size.value)
    initialized = False
    try:
        native.good("InitializeProcThreadAttributeList", storage, 1, 0, ctypes.byref(size))
        initialized = True
        native.good("UpdateProcThreadAttribute", storage, 0, 0x20002, inherited,
                    ctypes.sizeof(inherited), None, None)
        startup, process = native.SIX(), native.PI()
        startup.base.cb = ctypes.sizeof(startup)
        startup.base.flags = 0x100
        startup.base.stdin, startup.base.stdout, startup.base.stderr = stdin_r, stdout_w, stderr_w
        startup.attributes = ctypes.cast(storage, ctypes.c_void_p)
        argv = [PYTHON, "-I", "-S", "-B", "-X", "utf8", DIRECT_LOADER, "--r56-role", "W", "--mode", "worker",
                "--policy", policy["_path"], "--selector", SELECTOR,
                "--bootstrap-handle", str(stdin_r)]
        if edge is not None:
            argv = edge.add_role_arguments(argv)
        command = ctypes.create_unicode_buffer(subprocess.list2cmdline(argv))
        # No ambient credentials or arbitrary environment are copied to the worker.
        windows = policy["_host"]["windows_directory"]
        require(Path(windows) == Path(r"C:\Windows"), "WINDOWS_DIRECTORY_REQUIRED")
        environment = ctypes.create_unicode_buffer("SystemRoot=" + windows + "\0WINDIR=" + windows + "\0\0")
        policy["_successor_helper"].create_guarded_child(native, protection, state, process,
            (PYTHON, command, None, None, True, 0x4 | 0x80000 | 0x400 | 0x8,
             environment, PROJECT, ctypes.byref(startup), ctypes.byref(process)), "W")
        require(len(native.handles) <= 16, "OWNED_HANDLE_LIMIT")
        state["child"] = native.identity(state["process"])
        native.good("AssignProcessToJobObject", job, state["process"])
        state["assigned"] = True
        native.in_job(state["process"], job)
        if edge is not None:
            state["descendant_grant"] = edge.bind_suspended_original(state["process"], state["child"])
        if edge is not None:
            for reader in edge.readers:
                native.close(reader)
        for handle in (stdin_r, stdout_w, stderr_w):
            native.close(handle)
        return argv
    finally:
        if initialized:
            native.call("DeleteProcThreadAttributeList", storage, cleanup=True)


def observe_worker_exit(native, state, cleanup=False):
    def charge_read(amount):
        require(PRE_IO["read_bytes"] + amount <= 33554432, "TERMINAL_READ_BUDGET")
        PRE_IO["read_bytes"] += amount

    code = native.policy["_successor_helper"].original_terminal(
        native, state, state.get("child"), cleanup=cleanup, account_read=charge_read)
    state.update(exit_confirmed=True, exit_code=code)


def launcher_cleanup(native, state, streams):
    failures = []
    process = state.get("process")
    if process and not state.get("exit_confirmed"):
        try:
            if not state.get("terminal_signaled"):
                if state.get("assigned"):
                    native.good("TerminateJobObject", state["job"], 1, cleanup=True)
                else:
                    native.good("TerminateProcess", process, 1, cleanup=True)
                remaining = max(0, int((native.policy["_host"]["deadline_monotonic"] - time.monotonic()) * 1000))
                code, _ = native.call("WaitForSingleObject", process, min(remaining, 5000), cleanup=True)
                require(code == 0, "WORKER_TERMINATION_UNCONFIRMED")
                state["terminal_signaled"] = True
            observe_worker_exit(native, state, cleanup=True)
        except BaseException as error:
            failures.append(full_failure(error, "OWNED_WORKER_TERMINATION"))
    for handle in state.get("unused_child_ends", ()):
        if handle in native.handles and handle not in native.close_attempted:
            try:
                native.close(handle)
            except BaseException as error:
                failures.append(full_failure(error, "UNUSED_PIPE_END_CLOSE"))
    try:
        native.policy["_successor_helper"].final_tail(native, state, streams,
            (("stdout.raw", "stdout_r"), ("stderr.raw", "stderr_r")))
    except BaseException as error:
        failures.append(full_failure(error, "WORKER_STREAM_TAIL"))
    # One close attempt per owned handle. Failed closes remain explicitly owned/unknown.
    for handle in tuple(native.handles):
        if handle in native.close_attempted:
            failures.append({"status": "ERROR", "stage": "OWNED_HANDLE_CLOSE",
                             "reason": "PRIOR_CLOSE_UNCONFIRMED_NO_RETRY"})
            continue
        try:
            native.close(handle)
        except BaseException as error:
            failures.append(full_failure(error, "OWNED_HANDLE_CLOSE"))
    state["cleanup_confirmed"] = not failures and not native.handles and not native.pending_api and not native.native_return_slots and not native.ownership_unknown and (not process or state.get("exit_confirmed"))
    return failures


def successor_provider(policy):
    reference = policy["_host"]["ROOT_provider"]
    require(reference["path"] == ROOT_PROVIDER_PATH, "ROOT_PROVIDER_SCOPE")
    raw = read_pin(reference)
    module = types.ModuleType("_r56_leaf_protection")
    module.__file__ = reference["path"]
    sys.modules[module.__name__] = module
    exec(compile(raw, reference["path"], "exec"), module.__dict__)
    module._DIRECT_COMPONENTS = _DIRECT_COMPONENTS
    module.runtime()
    return module


def run_launcher(policy):
    global ACTIVE_BUDGET
    budget = Budget(policy, "launcher")
    ACTIVE_BUDGET = budget
    native = Native(budget, policy)
    current = native.good("GetCurrentProcess")
    parent = native.identity(current)
    require(parent == policy["_host"]["launcher_identity"], "EXTERNAL_HOST_IDENTITY_BINDING")
    native.in_job(current, None)
    root = checked_path(OUTPUT, exists=False)
    require(not io_call("run.parent.exists", root.parent.exists)
            and not io_call("run.root.exists", root.exists), "RUN_NAMESPACE_ALREADY_CLAIMED")
    helper = successor_provider(policy)
    protection = helper.Protection(read_bytes, budget, PRE_IO, native, policy["_host"]["authority"],
                                   recipient=policy["_host"]["ROOT_identity"],
                                   direct_components=_DIRECT_COMPONENTS["root"])
    policy["_successor_helper"] = helper
    protection.ancestors(root.parent)
    protection.mkdir(root.parent)
    protection.mkdir(root)
    verify_loaded_origins(policy["_runtime"])
    store, state, failure = OwnedStore(root, budget), {}, None
    streams = {"stdout.raw": bytearray(), "stderr.raw": bytearray()}
    try:
        state["job"] = native.make_job()
        argv = create_suspended_worker(native, policy, state["job"], state, protection)
        nonce = os.urandom(32)
        scope = {"scope": SELECTOR, "REAL_DRIVER_MAIN": True, "SYNTHETIC_INPUT": True,
                 "INJECTED_FAILURE": True, "INDEPENDENT_ORACLE": True,
                 "original28_and54": "NOT_RUN", "parent": parent, "child": state["child"],
                 "nonce_sha256": hashlib.sha256(nonce).hexdigest(), "policy_sha256": policy["_hash"],
                 "worker_argv": argv, "Driver_SHA256": DRIVER_SHA, "Supervisor_pin_mismatch": True}
        scope["owned_job_membership_confirmed_before_resume"] = True
        store.emit("LOCAL_SCOPE.json", scope)
        packet = canonical({"nonce": nonce.hex(), "policy_sha256": policy["_hash"], "parent": parent,
                            "child_pid": state["pid"]})
        wire = len(packet).to_bytes(4, "little") + packet
        require(len(wire) <= 4096, "BOOTSTRAP_WIRE_CAP")
        budget.take("payload", len(wire))
        count = ctypes.c_uint32()
        bootstrap_buffer = ctypes.create_string_buffer(wire, len(wire))
        native.good("WriteFile", state["stdin_w"], bootstrap_buffer, len(wire), ctypes.byref(count), None)
        require(count.value == len(wire), "BOOTSTRAP_SHORT_WRITE")
        native.close(state["stdin_w"])
        resumed, _ = native.call("ResumeThread", state["thread"])
        require(resumed == 1, "SUSPEND_COUNT_CHANGED")
        state["resumed"] = True
        native.close(state["thread"])
        for poll in range(policy["resources"][1]["approved_maximum"]["parent_polls"]):
            budget.admit()
            native.drain(state["stdout_r"], streams["stdout.raw"])
            native.drain(state["stderr_r"], streams["stderr.raw"])
            waited, _ = native.call("WaitForSingleObject", state["process"], 50)
            require(waited in (0, 258), "WAIT_FAILED")
            if waited == 0:
                state["terminal_signaled"] = True
                observe_worker_exit(native, state)
                break
        require(state.get("exit_confirmed") is True, "POLL_OR_WORK_DEADLINE_EXCEEDED")
        helper.final_tail(native, state, streams, (("stdout.raw", "stdout_r"), ("stderr.raw", "stderr_r")))
        require(state["exit_code"] == 0, "WORKER_NATIVE_EXIT_FAILURE")
        worker_summary = json.loads(bytes(streams["stdout.raw"]))
        worker_reads = worker_summary.get("source_read_requests_before_summary")
        require(worker_summary.get("native_custody") == {
            "state": "RELEASE_CONFIRMED", "views": 0, "handles": 0,
            "return_slots": 0, "calls": 0, "ownership_unknown": False
        }, "WORKER_NATIVE_CUSTODY_UNCONFIRMED")
        require(worker_summary.get("scope") == SELECTOR and type(worker_summary.get("completed")) is int
                and worker_summary.get("completed") == 20
                and worker_summary.get("passed") is True and type(worker_reads) is int
                and 0 <= worker_reads <= 33554432, "WORKER_READ_RECEIPT_UNCONFIRMED")
        state["worker_source_read_requests_before_summary"] = worker_reads
        result = json.loads(read_bytes(root / "LOCAL_RESULTS.json", SUITE_CAPS["LOCAL_RESULTS.json"]))
        require(result["variant_ids"] == variant_ids() and result["passed"] is True
                and result["original28_and54"] == "NOT_RUN" and result["Driver_SHA256"] == DRIVER_SHA
                and [r["variant_id"] for r in result["variants"]] == variant_ids()
                and all(r["status"] == "PASS" for r in result["variants"]), "INDEPENDENT_WORKER_RESULT_REJECTED")
        shared = _DIRECT_COMPONENTS.get("shared_runtime_catalogue")
        if shared is not None:
            state["terminal_image_proof"] = shared.before_success_receipt(native, ledger=protection.ledger)
    except BaseException as error:
        failure = full_failure(error, "LAUNCHER_OR_WORKER_ACCEPTANCE")
    finally:
        cleanup_errors = launcher_cleanup(native, state, streams)
    store.emit("stdout.raw", bytes(streams["stdout.raw"]), raw=True)
    store.emit("stderr.raw", bytes(streams["stderr.raw"]), raw=True)
    store.emit("PROCESS_EXIT.json", {"child": state.get("child"), "terminal": state.get("terminal"), "exit_confirmed": state.get("exit_confirmed", False),
                                    "actual_exit": state.get("exit_code"), "resumed": state.get("resumed", False)})
    store.emit("CLEANUP_STATUS.json", {"confirmed": state.get("cleanup_confirmed", False),
        "errors": cleanup_errors, "native_calls": native.calls,
        "worker_source_read_requests_before_summary": state.get("worker_source_read_requests_before_summary"),
        "pending_native_acknowledgements": native.pending_api, "ownership_unknown": native.ownership_unknown,
        "native_return_slots_pending": len(native.native_return_slots),
        "native_creation_slot": helper.creation_slot_receipt(native), "launcher_usage": budget.used,
        "strict_30s_proved": False, "whole_process_IO_proved": False,
        "stream_eof": native.stream_eof, "stream_read_requests": native.stream_requests,
        "tail_attempted": state.get("tail_attempted", False), "streams_complete": state.get("streams_complete", False),
        "tail_streams": state.get("tail_streams"),
        "terminal_image_proof": state.get("terminal_image_proof"),
        "protection_requests_before_final_close": protection.ledger.events})
    if failure is not None or cleanup_errors:
        store.emit("FAILURE_RECEIPT.json", {"status": "ERROR", "failure": failure,
                                         "cleanup_errors": cleanup_errors, "automatic_reruns": 0})
    protection.close()
    helper.final_account("L", budget, protection, io_call, source_read_requests=PRE_IO["read_bytes"])
    return 0 if failure is None and state.get("cleanup_confirmed") and state.get("streams_complete") else 1


def parser():
    result = argparse.ArgumentParser(add_help=False)
    result.add_argument("--mode", choices=("launcher", "worker"), required=True)
    result.add_argument("--policy", required=True)
    result.add_argument("--selector", choices=(SELECTOR,), required=True)
    result.add_argument("--bootstrap-handle", type=int)
    return result


def main(argv=None):
    if _DIRECT_COMPONENTS is None:
        raise RuntimeError("DIRECT_COMPONENTS_UNQUALIFIED")
    runtime()
    args = parser().parse_args(argv)
    require((args.mode == "worker") == (args.bootstrap_handle is not None), "MODE_BOOTSTRAP_PAIR")
    policy = validate_policy(args.policy, args.mode)
    policy["_self_sha"] = next(r["sha256"] for r in policy["sources"] if r["path"] == SELF)
    return run_launcher(policy) if args.mode == "launcher" else run_worker(policy, args.bootstrap_handle)


if __name__ == "__main__":
    raise SystemExit(main())
