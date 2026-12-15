"""Read the current codec source objects and prepare source-only V577 deltas."""
import ast
from contextlib import ExitStack
import ctypes
from ctypes import wintypes
from hashlib import sha256
import json
from pathlib import Path
import sys
import types

from command_admission import codec_paths, normalized


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V577 = BASE / "G2_V577_PRIVATE_OBSERVER_ENTRY_HOST_V1"
SDK_PATH = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
SDK_SHA = "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d"
TRUSTED_OWNERS = {"S-1-5-18", "S-1-5-32-544",
                  "S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464"}


def source_ref(path, raw):
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def pinned(path, width, digest):
    with path.open("rb", buffering=0) as handle:
        raw = handle.read(width + 1)
    if len(raw) != width or sha256(raw).hexdigest() != digest:
        raise ValueError(f"Frozen input changed: {path.name}")
    return raw


def write_record(name, record):
    path = HERE / name
    with path.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(record, out, ensure_ascii=False, indent=2)
        out.write("\n")
    return source_ref(path, path.read_bytes())


def record_sources(sdk):
    api = sdk.Win32(sdk.new_budget())
    process = types.SimpleNamespace(value=api.GetCurrentProcess())
    token = api.token(process)
    if token["elevated"] or token["type"] != 1 or token["appcontainer"]:
        raise ValueError("An ordinary primary token is required for the source sample")
    readings = []
    with ExitStack() as held:
        primary = wintypes.HANDLE()
        api.budget.charge("ordinary_source_primary")
        api.win(api.OpenProcessToken(process.value, 10, ctypes.byref(primary)), "ordinary source primary")
        source = held.enter_context(sdk.OwnedHandle(api, primary.value, "ordinary_source_primary"))
        duplicate = wintypes.HANDLE()
        api.budget.charge("ordinary_source_identification")
        api.win(api.DuplicateTokenEx(source.value, 8, None, 1, 2, ctypes.byref(duplicate)), "source access check")
        ordinary = held.enter_context(sdk.OwnedHandle(api, duplicate.value, "ordinary_source_identification"))

        for path in codec_paths():
            handle = held.enter_context(api.open(path, 0x80020080, share=1))
            identity = api.identity(handle, path)
            descriptor = api.descriptor(handle)
            maximum = api.allowed_mask(descriptor["raw"], ordinary)
            if descriptor["owner"] not in TRUSTED_OWNERS or maximum & 0xD0156:
                raise ValueError(f"Unexpected codec source authority: {path.name}")
            width = identity["bytes"]
            if not 0 < width <= 16_384:
                raise ValueError("Unexpected codec source size")
            raw = api.read(handle, width)
            if len(raw) != width or api.read(handle, 1):
                raise ValueError("Codec source length or EOF mismatch")
            api.source_end_identity(handle, identity)
            readings.append({**source_ref(path, raw), **identity, "ordinary_maximum": maximum,
                             "ordinary_write_bits": maximum & 0xD0156, "owner": descriptor["owner"],
                             "descriptor_sha256": descriptor["sha256"]})

    meter = api.budget.snapshot()
    if meter["live_handles"] or api.budget.retained or meter["process_starts"]:
        raise ValueError("The source sample did not close its original query handles")
    return readings, meter


def main():
    sdk_raw = pinned(SDK_PATH, 187148, SDK_SHA)
    sdk = types.ModuleType("_v583_source_sample")
    sdk.__file__ = str(SDK_PATH)
    sys.modules[sdk.__name__] = sdk
    exec(compile(sdk_raw, str(SDK_PATH), "exec"), sdk.__dict__)
    native_sdk_tree = ast.parse(sdk_raw)
    win32 = next(node for node in native_sdk_tree.body if isinstance(node, ast.ClassDef) and node.name == "Win32")
    create = next(node for node in win32.body if isinstance(node, ast.FunctionDef) and node.name == "create_process")
    calls = {node.func.attr: node.lineno for node in ast.walk(create)
             if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
             and node.func.attr in {"start", "CreateProcessW", "CreateProcessAsUserW"}}
    if set(calls) != {"start", "CreateProcessW", "CreateProcessAsUserW"} or not all(
            calls["start"] < calls[name] for name in ("CreateProcessW", "CreateProcessAsUserW")):
        raise ValueError("Native SDK creation boundary changed")

    inputs = pinned(V577 / "inputs.frozen.v4.json", 51067,
                    "be63bb6bcadcc8253a7228c49d3cc990bdde31055c452c1a9b54086f0b8a11d0")
    previous = json.loads(inputs)
    rows, meter = record_sources(sdk)
    runtime = previous["runtime_sources"]
    existing = {normalized(row["path"]) for row in runtime}
    if any(normalized(row["path"]) in existing for row in rows):
        raise ValueError("Codec source unexpectedly already in the old manifest")
    additions = [{name: row[name] for name in ("path", "identity", "bytes", "sha256")} for row in rows]
    sources = runtime + additions
    delta = sum(row["bytes"] for row in additions)
    existing_ancestors = {normalized(parent) for row in runtime for parent in Path(row["path"]).parents}
    additional_ancestors = sorted({str(parent) for row in additions for parent in Path(row["path"]).parents
                                   if normalized(parent) not in existing_ancestors})
    result = {"schema": "g2-v583-command-codec-candidate-sources/1", "state": "READ_ONLY_SOURCE_SAMPLE_PASS",
              "rows": rows, "meter_snapshot": meter, "input": source_ref(V577 / "inputs.frozen.v4.json", inputs),
              "source_count": len(sources), "source_body_bytes": sum(row["bytes"] for row in sources),
              "source_body_bytes_delta": delta, "source_read_request_delta_including_eof": delta + len(additions),
              "source_guard_handles_delta": len(additions), "additional_namespace_ancestors": additional_ancestors,
              "sdk_source": source_ref(SDK_PATH, sdk_raw), "sdk_native_creation_boundary_lines": calls,
              "formal_native_starts": 0, "historical_V577_attempt_remaining": 0}
    write_record("source.observation.actual.json", result)
    write_record("source_manifest.fragment.json", {"schema": "g2-v583-runtime-source-fragment/1",
                 "runtime_sources": sources, "codec_additions": additions,
                 "qualified_launch_package": False, "formal_native_starts": 0})
    print(json.dumps({"state": result["state"], "delta_read_requests": result["source_read_request_delta_including_eof"],
                      "source_count": len(sources), "sdk_boundary_lines": calls}))


if __name__ == "__main__":
    main()
