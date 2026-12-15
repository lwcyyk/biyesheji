"""Observe R56's post-birth manifest digest through an inherited read-only file."""
from contextlib import ExitStack
import ctypes
from ctypes import wintypes
import hashlib
import json
import os
from pathlib import Path
import sys
import types

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
SDK = Path(r"D:\G2-CC02-FormalHostCode-V1\cc02_windows_host_1a8397bec67994ad.py")
SCOPE = BASE / "G2_V472_R56_V26_PROTECTED_BOOTSTRAP_OBSERVATION_V1/scope.json"
RUNTIME = BASE / "R56_RUNTIME_FROZEN_ORIGIN_PUBLICATION_V1/publication.actual.json"
V26 = BASE / "G2_V457_REGRESSION_PROTECTED_PREPARATION_V1/r56_publication_candidate/publication.actual.json"
PROBE = HERE / "root_probe.py"
LOCKS = {
    SDK: (187148, "1a8397bec67994ad92746c8de3f56b64e7fd80e1538203f107ba3c1e041a973d"),
    SCOPE: (39527, "0382070dacaec6455a757cd11d7d4fbd64820e0ef97826c8c8c54e0f5e2b7a0a"),
    RUNTIME: (44652, "a1d13f5b260d339383f93c49d6e850770661733f512ff109519b232060dd664e"),
    V26: (10395, "26b8b8dfd0561da6e96f735c65fca9a62a020efd7cf3780619b8c9c4ce5cc05a"),
}


def need(value, reason):
    if not value:
        raise ValueError(reason)


def locked(path):
    size, digest = LOCKS[path]
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(size + 1)
    need(len(raw) == size and hashlib.sha256(raw).hexdigest() == digest, "INPUT_SOURCE_CHANGED")
    return raw


def load_sdk():
    module = types.ModuleType("_v490_existing_sdk")
    module.__file__ = str(SDK)
    sys.modules[module.__name__] = module
    exec(compile(locked(SDK), str(SDK), "exec"), module.__dict__)
    return module


def access(api, handle, ordinary, row, directory):
    facts = api.identity(handle, Path(row["path"]), directory=directory,
                         require_unique_link=row.get("kind") != "system")
    sd = api.descriptor(handle)
    mask = api.allowed_mask(sd["raw"], ordinary)
    need(facts["identity"] == row["identity"] and
         (directory or facts["bytes"] == row["bytes"]) and not mask & 0xD0156 and mask & 0x21 == 0x21,
         "SOURCE_IDENTITY_OR_ORDINARY_ACCESS")
    if row.get("kind") != "system":
        need(sd["owner"] == "S-1-5-32-544" and sd["protected"] and
             sd["sha256"] == row["descriptor_sha256"] and mask == row["ordinary_maximum"],
             "PROTECTED_SOURCE_DESCRIPTOR")
    return facts, sd["sha256"]


def source_guards(sdk, api, ordinary, stack, scope, directories, system_pins):
    items = scope["sources"]
    system_rows = [row for row in items if row["kind"] == "system"]
    expected_keys = {str(Path(row["path"])).casefold() for row in system_rows}
    need(len(items) == 127 and len(directories) == 11 and len(system_rows) == 22 and
         len(expected_keys) == 22 and expected_keys == set(system_pins), "SOURCE_CATALOGUE_SIZE")
    guards = []
    for row in directories:
        path = Path(row["path"])
        handle = stack.enter_context(api.open(path, 0x120081, directory=True, share=3))
        fact, sd = access(api, handle, ordinary, row, True)
        guards.append((handle, fact, row, sd, True))
    for row in items:
        path = Path(row["path"])
        if row["kind"] == "system":
            pin = system_pins[str(path).casefold()]
            need(not pin["handle"].closed and
                 (pin["identity"], pin["bytes"], pin["sha256"]) ==
                 (row["identity"], row["bytes"], row["sha256"]), "SYSTEM_REUSED_ORIGINAL")
            continue
        handle, pinned = sdk.hash_and_pin(api, path, row["sha256"])
        stack.enter_context(handle)
        need(pinned["identity"] == row["identity"] and pinned["bytes"] == row["bytes"], "SOURCE_PIN_CHANGED")
        original = row["_published"]
        merged = {**original, **row}
        fact, sd = access(api, handle, ordinary, merged, False)
        guards.append((handle, fact, merged, sd, False))
    return guards

def seal_synthetic(api, path, body):
    with api.open(path, 0xc0020080, create=True, share=3) as writer:
        initial = api.identity(writer, path)
        need(initial["bytes"] == 0, "NEW_SYNTHETIC_NOT_EMPTY")
        api.write(writer, body)
        api.flush(writer)
    guard = api.open(path, 0x80020080, share=1)
    try:
        facts = api.identity(guard, path)
        need(facts["identity"] == initial["identity"] and facts["bytes"] == len(body), "SYNTHETIC_IDENTITY")
        data = api.read(guard, len(body))
        need(data == body and not api.read(guard, 1), "SYNTHETIC_READBACK")
        api.source_end_identity(guard, facts)
        return guard, facts
    except BaseException:
        guard.close(tail=True)
        raise


def exercise(sdk, api, scope, label):
    bootstrap = HERE / (label + ".bootstrap.raw")
    manifest = HERE / (label + ".manifest.json")
    entry_file = HERE / (label + ".entry.json")
    writer = reader = guard = manifest_guard = entry_guard = process = thread = None
    handles, captures = [], []
    terminal = False
    birth = None
    result = {"case": label, "state": "UNKNOWN", "child_create_issued": False}
    try:
        writer = api.open(bootstrap, 0xc0020080, create=True, share=3)
        initial = api.identity(writer, bootstrap)
        need(initial["bytes"] == 0, "BOOTSTRAP_INITIAL_SIZE")
        reader = api.open(bootstrap, 0x80020080, share=3)
        need(api.identity(reader, bootstrap)["identity"] == initial["identity"], "BOOTSTRAP_PREBIRTH_ID")
        api.inherited(reader)
        out_r, out_w = api.pipe(child_reads=False)
        handles.extend((out_r, out_w))
        err_r, err_w = api.pipe(child_reads=False)
        handles.extend((err_r, err_w))
        result["child_create_issued"] = True
        image = Path(scope["interpreter"]["path"])
        process, thread, pid = api.create_process(image, ("-I", "-S", "-B", "-u", "-X", "utf8",
                                                           str(PROBE), str(manifest)),
            [reader, out_w, err_w], reader, out_w, err_w, appcontainer=False)
        birth = api.fingerprint(process, expected_pid=pid)
        token = api.token(process)
        need(not birth["exited"] and Path(birth["image"]) == image and
             token == {"user_sid": sdk.OWNER_SID, "type": 1, "elevated": 0,
                       "appcontainer": False, "package_sid": None, "capability_count": 0},
             "SUSPENDED_ROOT_IDENTITY")
        result.update(birth=birth, token=token)
        # Child owns an inherited read-only handle before its PID and birth are known.
        reader.close()
        reader = None
        out_w.close()
        err_w.close()
        for handle in (out_r, err_r):
            capture = sdk.PipeCapture(api, handle, 8192)
            capture.start()
            captures.append(capture)
        root_sources = [row for row in scope["sources"] if Path(row["path"]).name == "root_provider.py"]
        need(len(root_sources) == 1, "ROOT_SOURCE_SCOPE")
        root_ref = {key: root_sources[0][key] for key in ("path", "identity", "bytes", "sha256")}
        entry_raw = (json.dumps({"schema": "r56-component-independent-entry/1",
                    "ROOT_identity": {"pid": pid, "creation_ticks": birth["created"], "image": str(image)},
                    "ROOT_source": root_ref, "pre_initialization_source_continuity": True,
                    "original_process_handle_retained": True,
                    "ROOT_manifest_bootstrap": {"path": str(bootstrap), "identity": initial["identity"],
                        "format": "SHA256_LOWERHEX_64", "preinit_inherited_readonly_identity_verified": True}},
                    ensure_ascii=True, sort_keys=True, separators=(",", ":")) + "\n").encode()
        entry_guard, entry_fact = seal_synthetic(api, entry_file, entry_raw)
        entry_ref = {"path": str(entry_file), "identity": entry_fact["identity"],
                     "bytes": len(entry_raw), "sha256": hashlib.sha256(entry_raw).hexdigest()}
        manifest_raw = (json.dumps({"schema": "r56-component-manifest/1", "case": label,
                                    "pid": pid, "created": str(birth["created"]),
                                    "independent_entry_receipt": entry_ref},
                                   ensure_ascii=True, sort_keys=True, separators=(",", ":")) + "\n").encode()
        manifest_guard, manifest_fact = seal_synthetic(api, manifest, manifest_raw)
        digest = hashlib.sha256(manifest_raw).hexdigest()
        supplied = digest if label == "good" else ("0" if digest[0] != "0" else "1") + digest[1:]
        api.write(writer, supplied.encode("ascii"))
        api.flush(writer)
        writer.close()
        writer = None
        guard = api.open(bootstrap, 0x80020080, share=1)
        guard_fact = api.identity(guard, bootstrap)
        need(guard_fact["identity"] == initial["identity"] and guard_fact["bytes"] == 64, "BOOTSTRAP_GUARD_ID")
        need(api.read(guard, 64) == supplied.encode("ascii") and not api.read(guard, 1), "BOOTSTRAP_GUARD_BODY")
        api.source_end_identity(guard, guard_fact)
        result["entry"] = {**entry_ref, "raw_hex": entry_raw.hex()}
        result.update(manifest={"path": str(manifest), "identity": manifest_fact["identity"],
                                "bytes": len(manifest_raw), "sha256": digest, "raw_hex": manifest_raw.hex()},
                      bootstrap={"path": str(bootstrap), "identity": guard_fact["identity"],
                                 "before_birth_bytes": initial["bytes"], "published_bytes": 64,
                                 "supplied": supplied, "no_write_share_guard": True})
        api.budget.charge("ResumeThread_component_once")
        api.win(api.ResumeThread(thread.value) == 1, "component ROOT resume")
        thread.close()
        thread = None
        result["resume_issued"] = True
        if not api.wait(process, 12000, tail=True):
            raise ValueError("COMPONENT_TIMEOUT")
        terminal = True
        result["terminal"] = api.terminal_fingerprint(process, birth)
        result["exit"] = api.exit_code(process)
        stdout, stderr = [capture.confirmed(5) for capture in captures]
        result["streams"] = [{"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
                              "EOF": capture.eof, "issue": capture.issue}
                             for raw, capture in zip((stdout, stderr), captures)]
        result["stdout_hex"], result["stderr_hex"] = stdout.hex(), stderr.hex()
        need(not stderr and len(stdout.splitlines()) == 1, "COMPONENT_STREAMS")
        observed = json.loads(stdout)
        expected_state, expected_exit = ("PASS_COMPONENT", 0) if label == "good" else ("DIGEST_MISMATCH", 7)
        need(result["exit"] == expected_exit and observed["state"] == expected_state and
             observed["pid"] == pid and observed["created"] == str(birth["created"]) and
             observed["digest"] == supplied and observed["calculated"] == digest and
             observed["bootstrap"]["eof"] and observed["bootstrap"]["stdin_close_returned"] and
             not observed["formal_main_called"], "BOOTSTRAP_RESULT")
        if label == "good":
            need(observed["entry_check"] is not None and observed["entry_check"]["verified"] and
                 observed["entry_check"]["identity"] == entry_fact["identity"] and
                 observed["entry_check"]["sha256"] == entry_ref["sha256"] and
                 observed["entry_check"]["bootstrap_identity"] == initial["identity"], "ENTRY_RECEIPT_BINDING")
        else:
            need(observed["entry_check"] is None, "ENTRY_READ_AFTER_REJECTED_MANIFEST")
        source_rows = {str(Path(row["path"])).casefold(): row for row in scope["sources"]}
        need(len(observed["mappings"]) == 17 and all(
            row["status"] == 0 and str(Path(row["path"])).casefold() in source_rows and
            row["identity"] == source_rows[str(Path(row["path"])).casefold()]["identity"]
            for row in observed["mappings"]), "SAME_WINDOW_LOADED_IMAGES")
        raw_id = bytes.fromhex(guard_fact["identity"])
        need(observed["bootstrap"]["volume"] == int.from_bytes(raw_id[:8], "big") and
             observed["bootstrap"]["file_id"] == int.from_bytes(raw_id[8:], "little"),
             "INHERITED_AND_GUARD_SAME_FILE")
        api.source_end_identity(guard, guard_fact)
        api.source_end_identity(manifest_guard, manifest_fact)
        api.source_end_identity(entry_guard, entry_fact)
        result["observed"] = observed
        result["state"] = "PASS_COMPONENT"
    except Exception as error:
        result["issue"] = {"type": type(error).__name__, "text": str(error)[:512]}
    finally:
        if process is not None and not terminal:
            if not api.wait(process, 0, tail=True):
                api.budget.charge("terminate_owned_component_once", tail=True)
                api.win(api.TerminateProcess(process.value, 91), "stop owned component")
                while not api.wait(process, 1000, tail=True):
                    pass
            terminal = True
            if birth is not None and "terminal" not in result:
                result["terminal"] = api.terminal_fingerprint(process, birth)
                result["exit"] = api.exit_code(process)
        for capture in captures:
            capture.done.wait(5)
        if captures and "streams" not in result:
            result["partial_streams"] = [
                {"bytes_hex": bytes(capture.raw).hex(), "EOF": capture.eof, "issue": capture.issue}
                for capture in captures
            ]
        for handle in reversed(handles):
            handle.close(tail=True)
        for handle in (reader, writer, guard, manifest_guard, entry_guard, thread, process):
            if handle is not None and not handle.closed:
                handle.close(tail=True)
        result["original_process_closed"] = process is None or process.closed
    return result


def main():
    sdk = load_sdk()
    scope = json.loads(locked(SCOPE))
    runtime = json.loads(locked(RUNTIME))
    v26 = json.loads(locked(V26))
    published = {row["path"]: row for row in runtime["files"] + v26["files"]}
    rows = scope["sources"]
    need(len(published) == 105 and len(rows) == 127, "PUBLISHED_SOURCE_COUNT")
    for row in rows:
        if row["kind"] != "system":
            need(row["path"] in published, "PUBLISHED_SOURCE_MISSING")
            row["_published"] = published[row["path"]]
    directories = runtime["directories"] + v26["directories"]
    limits = sdk.default_limits()
    limits["R1"]["process_starts"] = 2
    limits["R2"].update(work_calls=8000, tail_calls=2000, work_read_bytes=67108864, tail_read_bytes=1048576)
    limits["R3"]["handles"] = 256
    limits["R4"].update(files=6, directories=0)
    limits["R6"]["write_bytes"] = 65536
    limits["R7"]["retained_bytes"] = 65536
    api = sdk.Win32(sdk.new_budget(limits))
    actor = types.SimpleNamespace(value=api.GetCurrentProcess())
    token = api.token(actor)
    need(token == {"user_sid": sdk.OWNER_SID, "type": 1, "elevated": 0, "appcontainer": False,
                   "package_sid": None, "capability_count": 0}, "ORDINARY_ACTOR_REQUIRED")
    result = {"schema": "r56-postbirth-bootstrap-observer/1", "state": "UNKNOWN", "cases": {},
              "formal_starts": 0, "protected_writes": 0, "automatic_retries": 0, "issue": None,
              "directories": [], "images": [], "terminal_recheck": False}
    try:
        with ExitStack() as stack:
            primary_value = wintypes.HANDLE()
            api.budget.charge("open_primary_duplicate")
            api.win(api.OpenProcessToken(actor.value, 0x0A, ctypes.byref(primary_value)), "primary")
            primary = stack.enter_context(sdk.OwnedHandle(api, primary_value.value, "primary"))
            other = wintypes.HANDLE()
            api.budget.charge("duplicate_identification")
            api.win(api.DuplicateTokenEx(primary.value, 8, None, 1, 2, ctypes.byref(other)), "ordinary identification")
            ordinary = stack.enter_context(sdk.OwnedHandle(api, other.value, "ordinary_identification"))
            probe, probe_fact = sdk.hash_and_pin(api, PROBE,
                "751f0caf1246aab76bfb9ee34b4ffe3d41bb4bdf304dab9ac57c14eebe9d1171")
            stack.enter_context(probe)
            need(probe_fact["bytes"] == 9668, "PROBE_SOURCE_LENGTH")
            result["probe_source"] = probe_fact
            system_guard_path = HERE / "system_guard.py"
            system_source, system_fact = sdk.hash_and_pin(api, system_guard_path,
                "d1cedc88ae316472d9009462c85c5131a62cac1c461bf01fe578ae1d630cc767")
            stack.enter_context(system_source)
            need(system_fact["bytes"] == 7423, "SYSTEM_GUARD_SOURCE_LENGTH")
            with system_guard_path.open("rb", buffering=0) as stream:
                system_raw = stream.read(7424)
            need(len(system_raw) == 7423 and
                 hashlib.sha256(system_raw).hexdigest() == system_fact["sha256"], "SYSTEM_GUARD_SOURCE")
            system_guard = types.ModuleType("_v493_existing_system_guard")
            system_guard.__file__ = str(system_guard_path)
            sys.modules[system_guard.__name__] = system_guard
            exec(compile(system_raw, str(system_guard_path), "exec"), system_guard.__dict__)
            system_meter = {"calls": 0, "read_requests": 0}
            system_exact = system_guard.catalogue(
                json.loads(system_guard.read_locked(system_guard.SNAPSHOT, system_meter)),
                json.loads(system_guard.read_locked(system_guard.OBSERVATION / "scope.json", system_meter)),
                json.loads(system_guard.read_locked(system_guard.OBSERVATION / "observation.actual.json", system_meter)))
            result["system_input_meter"] = system_meter
            result["system_guard_source"] = system_fact

            def run_cases(system_pins):
                guards = source_guards(sdk, api, ordinary, stack, scope, directories, system_pins)
                result["reused_system_originals"] = len(system_pins)
                result["source_files_held_before"] = len(scope["sources"])
                result["source_directories_held_before"] = len(directories)
                for label in ("good", "wrong_digest"):
                    result["cases"][label] = exercise(sdk, api, scope, label)
                    need(result["cases"][label]["state"] == "PASS_COMPONENT", "CASE_UNCONFIRMED")
                for handle, facts, row, sd, directory in guards:
                    if directory:
                        after, actual_sd = access(api, handle, ordinary, row, True)
                        need(after["identity"] == facts["identity"] and actual_sd == sd, "SOURCE_DIRECTORY_END")
                    else:
                        api.source_end_identity(handle, facts)
                api.source_end_identity(probe, probe_fact)
                result["protected_guards_rechecked"] = len(guards)
            system_guard.inspect(sdk, api, system_exact, ordinary, result, run_cases)
            result["source_guards_rechecked"] = result["protected_guards_rechecked"] + result["reused_system_originals"]
            api.source_end_identity(system_source, system_fact)
        result["state"] = "PASS_TWO_ENTRY_BOOTSTRAP_WITH_REUSED_SYSTEM_GUARDS"
    except Exception as error:
        result["issue"] = {"type": type(error).__name__, "text": str(error)[:512]}
    finally:
        result["named_budget"] = api.budget.snapshot()
        if api.budget.live_handles or api.budget.retained:
            result["state"] = "UNKNOWN_CLEANUP"
    print(json.dumps(result, ensure_ascii=True, separators=(",", ":")))
    return 0 if result["state"].startswith("PASS_") else 2


if __name__ == "__main__":
    raise SystemExit(main())
