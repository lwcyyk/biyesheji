"""Exercise the published R56 digest bootstrap without invoking role main."""
import _sha2
import _winapi
import json
import os
from pathlib import Path
import sys
import types

BASE = Path(r"D:\毕业设计\research_g2_dsat_implementation\GOAL_G2_AUTONOMOUS")
SCOPE = BASE / "G2_V472_R56_V26_PROTECTED_BOOTSTRAP_OBSERVATION_V1/scope.json"


def locked(path, length, digest):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(length + 1)
    if len(raw) != length or _sha2.sha256(raw).hexdigest() != digest:
        raise ValueError("COMPONENT_LOCKED_INPUT")
    return raw


def main():
    if len(sys.argv) != 2 or not (sys.flags.isolated and sys.flags.no_site and
                                  sys.dont_write_bytecode and sys.flags.utf8_mode):
        raise ValueError("COMPONENT_FLAGS_OR_ARGUMENTS")
    raw = locked(SCOPE, 39527, "0382070dacaec6455a757cd11d7d4fbd64820e0ef97826c8c8c54e0f5e2b7a0a")
    scope = json.loads(raw)
    runtime = Path(scope["interpreter"]["path"]).parent
    loader = scope["loader"]
    if Path(sys.executable) != Path(scope["interpreter"]["path"]) or tuple(map(Path, sys.path)) != (
            runtime / "DLLs", runtime / "Lib", runtime):
        raise ValueError("COMPONENT_INTERPRETER_SOURCE")
    body = locked(Path(loader["path"]), loader["bytes"], loader["sha256"])
    module = types.ModuleType("_r56_v490_protected_loader")
    module.__file__ = loader["path"]
    sys.modules[module.__name__] = module
    exec(compile(body, module.__file__, "exec"), module.__dict__)
    if module._QUALIFIED_LOADER_READY is not False:
        raise ValueError("COMPONENT_FORMAL_GATE_CHANGED")
    target, charge = module.prepare("ROOT")
    target.runtime()
    backend = target._DIRECT_COMPONENTS["backend"]
    indices = {name: i for i, name in enumerate(backend.API_NAMES)}

    def call(name, *args):
        frame = backend.Frame()
        backend.invoke(frame, indices[name], args)
        saved = frame.snapshot()
        if saved["stage"] != 2 or not saved["raw_return"]:
            raise ValueError("COMPONENT_PROCESS_QUERY")
        frame.ack()
        return saved["raw_return"]

    current = call("GetCurrentProcess")
    time_parts = [bytearray(8) for _ in range(4)]
    call("GetProcessTimes", current, *time_parts)
    created = str(int.from_bytes(time_parts[0], "little"))
    counter = {"calls": charge["io"], "read_bytes": charge["read_bytes"]}
    events = []
    digest, bootstrap = target.read_manifest_bootstrap(counter, events)
    manifest_path = Path(sys.argv[1])
    with manifest_path.open("rb", buffering=0) as stream:
        manifest_raw = stream.read(4097)
    if len(manifest_raw) > 4096:
        raise ValueError("COMPONENT_MANIFEST_WIDTH")
    manifest = json.loads(manifest_raw)
    calculated = _sha2.sha256(manifest_raw).hexdigest()
    identity = (manifest["pid"] == os.getpid() and manifest["created"] == created)
    matches = digest == calculated
    entry_check = None
    if identity and matches:
        reference = manifest["independent_entry_receipt"]
        entry_path = Path(reference["path"])
        if entry_path.parent != manifest_path.parent or reference["bytes"] > 4096:
            raise ValueError("COMPONENT_ENTRY_SCOPE")
        with entry_path.open("rb", buffering=0) as stream:
            before = os.fstat(stream.fileno())
            entry_raw = stream.read(reference["bytes"] + 1)
            after = os.fstat(stream.fileno())
        if (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) != (
                after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns):
            raise ValueError("COMPONENT_ENTRY_CHANGED")
        raw_identity = bytes.fromhex(reference["identity"])
        if (len(raw_identity) != 24 or before.st_dev != int.from_bytes(raw_identity[:8], "big") or
                before.st_ino != int.from_bytes(raw_identity[8:], "little") or
                len(entry_raw) != reference["bytes"] or _sha2.sha256(entry_raw).hexdigest() != reference["sha256"]):
            raise ValueError("COMPONENT_ENTRY_OBJECT")
        entry = json.loads(entry_raw)
        source_rows = [row for row in scope["sources"] if Path(row["path"]).name == "root_provider.py"]
        if len(source_rows) != 1:
            raise ValueError("COMPONENT_ROOT_SOURCE_SCOPE")
        source_ref = {key: source_rows[0][key] for key in ("path", "identity", "bytes", "sha256")}
        original = {"pid": os.getpid(), "creation_ticks": int(created), "image": sys.executable}
        binding = entry["ROOT_manifest_bootstrap"]
        bootstrap_identity = bytes.fromhex(binding["identity"])
        if (entry["ROOT_identity"] != original or entry["ROOT_source"] != source_ref or
                entry["pre_initialization_source_continuity"] is not True or
                entry["original_process_handle_retained"] is not True or
                binding["format"] != "SHA256_LOWERHEX_64" or
                binding["preinit_inherited_readonly_identity_verified"] is not True or
                len(bootstrap_identity) != 24 or
                bootstrap["volume"] != int.from_bytes(bootstrap_identity[:8], "big") or
                bootstrap["file_id"] != int.from_bytes(bootstrap_identity[8:], "little")):
            raise ValueError("COMPONENT_ENTRY_BINDING")
        entry_check = {"verified": True, "identity": reference["identity"],
                       "sha256": reference["sha256"], "bytes": reference["bytes"],
                       "root_source": source_ref, "bootstrap_identity": binding["identity"]}
    expected = {str(Path(row["path"])).casefold(): row for row in scope["sources"]}
    native_calls = 0
    handle_opens = 0
    handle_closes = 0

    def mapped_call(name, *args):
        nonlocal native_calls
        native_calls += 1
        if native_calls > 1024:
            raise ValueError("COMPONENT_MAPPING_CALL_LIMIT")
        frame = backend.Frame()
        backend.invoke(frame, indices[name], args)
        saved = frame.snapshot()
        if saved["stage"] != 2:
            raise ValueError("COMPONENT_MAPPING_RETURN_UNKNOWN")
        frame.ack()
        return saved["raw_return"]

    modules, needed = bytearray(4096), bytearray(4)
    if mapped_call("K32EnumProcessModulesEx", current, modules, len(modules), needed, 3) != 1:
        raise ValueError("COMPONENT_MODULE_ENUM")
    width = int.from_bytes(needed, "little")
    if not 0 < width <= len(modules) or width % 8:
        raise ValueError("COMPONENT_MODULE_WIDTH")
    mappings = []
    for offset in range(0, width, 8):
        section_base = int.from_bytes(modules[offset:offset + 8], "little")
        path_raw = bytearray(2048)
        chars = mapped_call("K32GetModuleFileNameExW", current, section_base, path_raw, 1024)
        if not 0 < chars < 1024:
            raise ValueError("COMPONENT_MODULE_PATH")
        path = Path(bytes(path_raw[:chars * 2]).decode("utf-16-le"))
        row = expected.get(str(path).casefold())
        if row is None:
            raise ValueError("COMPONENT_UNPINNED_MODULE")
        handle_opens += 1
        file = _winapi.CreateFile(str(path), 0x80000000, 1, 0, 3, 0x00200000, 0)
        section = viewed = None
        try:
            file_id = bytearray(24)
            if mapped_call("GetFileInformationByHandleEx", file, 18, file_id, len(file_id)) != 1:
                raise ValueError("COMPONENT_MODULE_FILE_ID")
            identity_value = f"{int.from_bytes(file_id[:8], 'little'):016x}" + file_id[8:].hex()
            if identity_value != row["identity"]:
                raise ValueError("COMPONENT_MODULE_OBJECT")
            section = mapped_call("CreateFileMappingRead", file)
            if not section:
                raise ValueError("COMPONENT_MODULE_SECTION")
            viewed = mapped_call("MapViewOfFileRead", section)
            if not viewed:
                raise ValueError("COMPONENT_MODULE_VIEW")
            status = mapped_call("NtAreMappedFilesTheSame", section_base, viewed)
            if status != 0:
                raise ValueError("COMPONENT_MODULE_MAPPING")
            mappings.append({"path": str(path), "identity": identity_value, "kind": row["kind"], "status": status})
        finally:
            if viewed and mapped_call("UnmapViewOfFile", viewed) != 1:
                raise ValueError("COMPONENT_UNMAP_UNKNOWN")
            if section:
                _winapi.CloseHandle(section)
                handle_closes += 1
            _winapi.CloseHandle(file)
            handle_closes += 1
    if len(mappings) != 17:
        raise ValueError("COMPONENT_MODULE_CENSUS")

    result = {"schema": "r56-postbirth-bootstrap-component/1",
              "state": "PASS_COMPONENT" if identity and matches else
                       "DIGEST_MISMATCH" if identity and not matches else "IDENTITY_MISMATCH",
              "pid": os.getpid(), "created": created, "digest": digest, "calculated": calculated,
              "bootstrap": bootstrap, "bootstrap_events": events, "counter": counter,
              "loader_charge": charge, "formal_main_called": False, "entry_check": entry_check,
              "mappings": mappings, "mapping_abi_calls": native_calls,
              "mapping_file_opens": handle_opens, "mapping_handle_closes": handle_closes,
              "mapping_read_requests": 4100 + len(mappings) * (2048 + 24)}
    wire = (json.dumps(result, ensure_ascii=True, separators=(",", ":")) + "\n").encode("ascii")
    if len(wire) > 8192:
        raise ValueError("COMPONENT_REPORT_WIDTH")
    sys.stdout.buffer.write(wire)
    sys.stdout.buffer.flush()
    return 0 if identity and matches else 7


if __name__ == "__main__":
    raise SystemExit(main())
