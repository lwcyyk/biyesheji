"""R47 component that observes an existing runtime while its source guards are live."""
from contextlib import ExitStack
import hashlib
import json
from pathlib import Path
import types

BASE = Path(__file__).resolve().parent.parent
ROOT = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R47_PY312_SOURCE_ONLY_V1")
PRIOR = BASE / "G2_V485_R47_SUCCESSOR_INDEPENDENT_READBACK_V1" / "stdout.raw"
SCOPE = BASE / "G2_V470_R47_PROTECTED_MAPPED_IMAGE_OBSERVATION_V2" / "scope.json"
PROBE = BASE / "G2_V470_R47_PROTECTED_MAPPED_IMAGE_OBSERVATION_V2" / "observe_known_mapped_images.py"
IMPORTS = BASE / "G2_V456_R47_SOURCE_ONLY_RUNTIME_STAGE_V1" / "observe_assembled_imports.py"
COMPONENT = Path('D:\\毕业设计\\research_g2_dsat_implementation\\GOAL_G2_AUTONOMOUS\\G2_V486_R47_PUBLISHED_CANDIDATE_GUARD_COMPONENT_V1\\candidate_probe.py')
CANDIDATE = Path('D:\\G2-CC02-FormalHostCode-V1\\G2_R47_PY312_SOURCE_ONLY_V1\\r47_code\\run_dsat_poison28_supervisor_r478.py')
EXPECTED = {
    COMPONENT: (2373, "6e006390ad441a02d511846e46dd78989439ec87fa455e5ca50cb807d017249d"),
    CANDIDATE: (85687, "713ec86a7e3257436f86db772d04731d59a927a1fb9b6d296dbedeb96edfdd29"),
    PRIOR: (58167, "98381786c16afbfe253dc236d4e60515a4efab568707179311bafa1cccfd47c7"),
    SCOPE: (50733, "f46ef64ee96bb895d081bad3a56fc9ca5f72956fa1627506ab2880171cfc0210"),
    PROBE: (3774, "59621e0c35f9991ceda7250eec4abef57a9af0364172c4786faa895bbe586f59"),
    IMPORTS: (3141, "328955865f310c6cb7047639ac56518a9e5beab00fc3dc8a5c0a8401b23f7326"),
}


def require(value, reason):
    if not value:
        raise ValueError(reason)


def source(api, stack, path, expected, *, directory=False):
    handle = stack.enter_context(api.open(path, 0x20080 if directory else 0x80020080,
                                          directory=directory, share=3 if directory else 1))
    fact = api.identity(handle, path, directory=directory)
    descriptor = api.descriptor(handle)
    require(fact["identity"] == expected["identity"] and
            (directory or fact["bytes"] == expected["bytes"]) and
            descriptor["sha256"] == expected["descriptor_sha256"] and descriptor["protected"] and
            descriptor["owner"] == "S-1-5-32-544", "PROTECTED_RUNTIME_ID_OR_DACL")
    return handle, fact, descriptor


def child_once(sdk, api, report):
    image = ROOT / "python.exe"
    args = ("-I", "-S", "-B", "-X", "utf8", str(COMPONENT), str(SCOPE), EXPECTED[SCOPE][1])
    handles = []
    process = thread = None
    captures = []
    terminal = False
    identity = None
    try:
        stdin_read, stdin_write = api.pipe(child_reads=True)
        stdout_read, stdout_write = api.pipe(child_reads=False)
        stderr_read, stderr_write = api.pipe(child_reads=False)
        handles.extend((stdin_read, stdin_write, stdout_read, stdout_write, stderr_read, stderr_write))
        report["create_issued"] = True
        process, thread, pid = api.create_process(image, args, [stdin_read, stdout_write, stderr_write],
                                                   stdin_read, stdout_write, stderr_write, appcontainer=False)
        identity = api.fingerprint(process, expected_pid=pid)
        token = api.token(process)
        require(Path(identity["image"]) == image and not identity["exited"] and
                token == {"user_sid": sdk.OWNER_SID, "type": 1, "elevated": 0, "appcontainer": False,
                          "package_sid": None, "capability_count": 0}, "COMPONENT_SUSPENDED_CHILD")
        report["child_birth"], report["child_token"] = identity, token
        for handle in (stdin_read, stdin_write, stdout_write, stderr_write):
            handle.close()
        for handle in (stdout_read, stderr_read):
            capture = sdk.PipeCapture(api, handle, 32768)
            capture.start()
            captures.append(capture)
        api.budget.charge("component_resume_once")
        api.win(api.ResumeThread(thread.value) == 1, "component resume")
        report["resume_issued"] = True
        thread.close()
        thread = None
        if not api.wait(process, 30000, tail=True):
            report["timeout"] = True
            api.budget.charge("terminate_owned_component_once", tail=True)
            api.win(api.TerminateProcess(process.value, 87), "owned component timeout")
            if not api.wait(process, 5000, tail=True):
                report["state"] = "ORIGINAL_RETAINED_UNKNOWN"
                # Hold source and process originals while terminal status remains unknown.
                while not api.wait(process, 1000, tail=True):
                    pass
            terminal = True
            raise ValueError("COMPONENT_TIMEOUT")
        terminal = True
        report["child_terminal"] = api.terminal_fingerprint(process, identity)
        report["exit"] = api.exit_code(process)
        streams = [capture.confirmed(5) for capture in captures]
        report["streams"] = [{"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
                              "EOF": capture.eof, "issue": capture.issue}
                             for raw, capture in zip(streams, captures)]
        report["stdout_raw_hex"], report["stderr_raw_hex"] = (raw.hex() for raw in streams)
        lines = streams[0].splitlines()
        require(report["exit"] == 0 and not streams[1] and len(lines) == 5, "COMPONENT_STREAM_OR_EXIT")
        imports_before, mapped_before, verified, imports_after, mapped_after = (json.loads(line) for line in lines)
        require(imports_before["child_pid"] == imports_after["child_pid"] == verified["pid"] == pid
                and mapped_before["pid"] == mapped_after["pid"] == pid
                and verified["verified"] == 22 and not verified["formal_main_called"]
                and verified["source_sha256"] == EXPECTED[CANDIDATE][1], "GUARDED_CANDIDATE_BINDING")
        for snapshot in (mapped_before, mapped_after):
            require(len(snapshot["images"]) == 32 and
                    all(row["state"] == "SAME_MAPPED_OBJECT" for row in snapshot["images"]),
                    "MAPPED_RUNTIME_OBJECTS")
        require(mapped_before["images"] == mapped_after["images"], "MAPPED_RUNTIME_SET_CHANGED")
        report["mapped_images_before"] = mapped_before["images"]
        report["mapped_images_after"] = mapped_after["images"]
        report["imported_origins_before"] = imports_before["file_origins"]
        report["imported_origins_after"] = imports_after["file_origins"]
        report["candidate_gate"] = verified

    finally:
        if process is not None and not terminal:
            if not api.wait(process, 0, tail=True):
                api.budget.charge("component_failure_terminate_once", tail=True)
                api.win(api.TerminateProcess(process.value, 88), "owned component failure")
                while not api.wait(process, 1000, tail=True):
                    pass
            terminal = True
            if identity is not None and "child_terminal" not in report:
                report["child_terminal"] = api.terminal_fingerprint(process, identity)
                report["exit"] = api.exit_code(process)
        for capture in captures:
            capture.done.wait(5)
        for handle in reversed(handles):
            handle.close(tail=True)
        if thread is not None:
            thread.close(tail=True)
        if process is not None:
            process.close(tail=True)
        report["original_process_closed"] = process is None or process.closed


def protected_runtime_control(sdk, api, ordinary, report):
    extra = {}
    control_handles = []
    with ExitStack() as stack:
        for path, (size, wanted) in EXPECTED.items():
            handle = stack.enter_context(api.open(path, 0x80000080, share=1))
            fact = api.identity(handle, path)
            require(fact["bytes"] == size, "CONTROL_INPUT_SIZE")
            if path == CANDIDATE:
                require(fact["identity"] == "ea66413a664109312d111c00000001000000000000000000",
                        "CANDIDATE_PUBLICATION_OBJECT")
                report["candidate_original_identity"] = fact["identity"]
            raw = bytearray()
            while len(raw) < size:
                part = api.read(handle, min(65536, size - len(raw)))
                require(part, "CONTROL_INPUT_SHORT")
                raw.extend(part)
                require(len(raw) <= size, "CONTROL_INPUT_GROWTH")
            require(not api.read(handle, 1) and hashlib.sha256(raw).hexdigest() == wanted,
                    "CONTROL_INPUT_DIGEST")
            api.source_end_identity(handle, fact)
            control_handles.append((handle, fact))
            extra[path] = bytes(raw)
        prior = json.loads(extra[PRIOR])
        rows = prior["objects"]
        require(len(rows) == 144 and sum(bool(row["directory"]) for row in rows) == 14,
                "PROTECTED_RUNTIME_CATALOGUE")
        pins = []
        for row in rows:
            path = Path(row["path"])
            require(path == ROOT or path.is_relative_to(ROOT), "PROTECTED_RUNTIME_ROOT")
            directory = row["directory"]
            handle, before, descriptor = source(api, stack, path, row, directory=directory)
            mask = api.allowed_mask(descriptor["raw"], ordinary)
            require(mask == row["ordinary_maximum"] and not mask & 0xD0156 and mask & 0x21 == 0x21,
                    "PROTECTED_RUNTIME_EFFECTIVE_ACCESS")
            if not directory:
                checksum = hashlib.sha256()
                left = before["bytes"]
                while left:
                    ask = min(65536, left)
                    raw = api.read(handle, ask)
                    require(len(raw) == ask, "PROTECTED_RUNTIME_SHORT")
                    checksum.update(raw)
                    left -= ask
                require(not api.read(handle, 1) and checksum.hexdigest() == row["sha256"],
                        "PROTECTED_RUNTIME_DIGEST")
            pins.append((path, handle, before, descriptor["sha256"], directory))
        report["protected_objects_before"] = len(pins)
        report["protected_sources_held_during_child"] = True
        child_once(sdk, api, report)
        for path, handle, before, sd, directory in pins:
            require(api.identity(handle, path, directory=directory) == before and
                    api.descriptor(handle)["sha256"] == sd, "PROTECTED_RUNTIME_END_CHANGED")
        for handle, fact in control_handles:
            api.source_end_identity(handle, fact)
        report["protected_objects_after"] = len(pins)
