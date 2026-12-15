"""Stage only the original-handle observation and two-stream tail changes."""

import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PREVIOUS = ROOT / "R56_DIRECT_SOURCE_V21_EXACT_IMAGE_STAGING_V1"
OUTPUT = ROOT / "R56_DIRECT_SOURCE_V22_TERMINAL_STAGING_V1"
DESTINATION = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V22")
PREVIOUS_RECORD = "fb65b38dd5fda08337a760a4f968523d62e0fb96784ed1ea8774e3d279a08bcb"

TERMINAL_AND_TAIL = '''def original_terminal(native, state, expected, cleanup=False, account_read=None):
    """Record the original creation handle's terminal facts after its signal."""
    if state.get("terminal_observation_attempted"):
        need(state.get("terminal", {}).get("birth_match") is True, "PRIOR_TERMINAL_UNKNOWN")
        return state["terminal"]["exit"]
    need(state.get("terminal_signaled") is True, "TERMINAL_SIGNAL_REQUIRED")
    process = state["process"]
    need(process in native.handles and process not in native.close_attempted,
         "ORIGINAL_TERMINAL_HANDLE_REQUIRED")
    state["terminal_observation_attempted"] = True
    if account_read is None:
        native.budget.take("read_bytes", 40)
    else:
        account_read(40)
    terminal = state["terminal"] = {"birth_match": False}
    terminal["pid"] = native.good("GetProcessId", process, cleanup=cleanup)
    times = [native.FT() for _ in range(4)]
    native.good("GetProcessTimes", process, *(ctypes.byref(value) for value in times), cleanup=cleanup)
    terminal["creation_ticks"], terminal["exit_ticks"] = (
        value.low + (value.high << 32) for value in times[:2])
    exit_code = ctypes.c_uint32()
    native.good("GetExitCodeProcess", process, ctypes.byref(exit_code), cleanup=cleanup)
    terminal["exit"] = exit_code.value
    terminal["birth_match"] = bool(
        expected and terminal["pid"] == expected["pid"]
        and terminal["creation_ticks"] == expected["creation_ticks"]
        and 0 < terminal["creation_ticks"] < terminal["exit_ticks"] and exit_code.value != 259)
    need(terminal["birth_match"], "ORIGINAL_TERMINAL_UNKNOWN")
    return exit_code.value


def final_tail(native, state, streams, pairs):
    """Attempt each existing stream once, with independent completeness facts."""
    if state.get("tail_attempted"):
        need(state.get("streams_complete") is True, "PRIOR_TAIL_UNKNOWN")
        return
    state["tail_attempted"] = True
    statuses = state["tail_streams"] = {}
    for name, key in pairs:
        handle = state.get(key)
        if handle is None:
            statuses[name] = "MISSING" if state.get("process") else "NO_READER_CREATED"
            continue
        statuses[name] = "UNKNOWN"
        try:
            for _ in range(17):
                if native.stream_eof.get(handle) is True:
                    break
                need(time.monotonic() < native.budget.read_deadline, "TAIL_READ_CUTOFF")
                if not native.drain(handle, streams[name], cleanup=True):
                    break
        except Exception:
            # Existing raw prefixes remain in the original per-stream buffers.
            statuses[name] = "READ_FAILED"
            continue
        if native.stream_eof.get(handle) is True:
            statuses[name] = "EOF"
    state["streams_complete"] = all(value in ("EOF", "NO_READER_CREATED")
                                    for value in statuses.values())
    need(state["streams_complete"], "TAIL_EOF_UNKNOWN")'''

HOST_EXIT = '''def observe_exit(native, state, cleanup=False, signaled=False, terminal_reader=None):
    if state.get("EXIT_CONFIRMED"):
        return
    if not (signaled or state.get("terminal_signaled")):
        waited, _ = native.call("WaitForSingleObject", state["process"], 0, cleanup=cleanup)
        require(waited in (0, 258), "WAIT_RESULT_UNKNOWN")
        if waited == 258:
            return
    state["terminal_signaled"] = True
    if terminal_reader is None:
        terminal_reader = native.policy["_successor_helper"].original_terminal
    code = terminal_reader(native, state, state.get("launcher_identity"), cleanup=cleanup)
    state.update(EXIT_CONFIRMED=True, launcher_exit=code)'''

LAUNCHER_EXIT = '''def observe_worker_exit(native, state, cleanup=False):
    def charge_read(amount):
        require(PRE_IO["read_bytes"] + amount <= 33554432, "TERMINAL_READ_BUDGET")
        PRE_IO["read_bytes"] += amount

    code = native.policy["_successor_helper"].original_terminal(
        native, state, state.get("child"), cleanup=cleanup, account_read=charge_read)
    state.update(exit_confirmed=True, exit_code=code)


'''


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def find_node(text, name, kind):
    return next(node for node in ast.parse(text).body
                if isinstance(node, kind) and (
                    node.name if kind is ast.FunctionDef else getattr(node.targets[0], "id", None)) == name)


def replace_node(text, node, replacement):
    rows = text.splitlines(keepends=True)
    rows[node.lineno - 1:node.end_lineno] = [replacement + "\n"]
    return "".join(rows)


def replace_assignment(text, name, value):
    return replace_node(text, find_node(text, name, ast.Assign), f"{name} = {value!r}")


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new, 1)


def stage():
    assert not OUTPUT.exists() and not DESTINATION.exists()
    metadata = (PREVIOUS / "stage_actual.json").read_bytes()
    assert sha(metadata) == PREVIOUS_RECORD
    baseline = json.loads(metadata)["files"]
    original = {}
    for entry in baseline:
        name = entry["name"]
        data = (PREVIOUS / "fixture" / name).read_bytes()
        assert (len(data), sha(data)) == (entry["bytes"], entry["sha256"])
        original[name] = data
    assert len(original) == 16
    sources = {
        name: data.decode().replace("G2_R56_DIRECT_SOURCE_V21", "G2_R56_DIRECT_SOURCE_V22")
        if name.endswith(".py") else data for name, data in original.items()
    }

    root = sources["root_provider.py"]
    root = replace_node(root, find_node(root, "final_tail", ast.FunctionDef), TERMINAL_AND_TAIL)
    root = once(root, 'child = native.identity(state["process"])',
                'child = native.identity(state["process"])\n            state["launcher_identity"] = child')
    root = once(root, "h.observe_exit(native, state)",
                "h.observe_exit(native, state, signaled=True, terminal_reader=original_terminal)")
    root = once(root, "h.observe_exit(native, state, cleanup=True)",
                "h.observe_exit(native, state, cleanup=True, signaled=True, terminal_reader=original_terminal)")
    # No second stop request after a signal or a prior termination invocation.
    root = once(root, '                native.good("TerminateJobObject", state["job"], 1, cleanup=True)\n'
                '                remaining = max(0, int((budget.hard_deadline - time.monotonic()) * 1000))',
                '                if not state.get("terminal_signaled"):\n'
                '                    state["termination_invoked"] = True\n'
                '                    native.good("TerminateJobObject", state["job"], 1, cleanup=True)\n'
                '                remaining = max(0, int((budget.hard_deadline - time.monotonic()) * 1000))')
    root = once(root, '                if state["root_job"]["active"]:\n'
                '                    native.good("TerminateJobObject", state["job"], 1, cleanup=True)',
                '                if state["root_job"]["active"] and not state.get("termination_invoked"):\n'
                '                    state["termination_invoked"] = True\n'
                '                    native.good("TerminateJobObject", state["job"], 1, cleanup=True)')
    sources["root_provider.py"] = root

    host = sources["trusted_h.py"]
    host = replace_node(host, find_node(host, "observe_exit", ast.FunctionDef), HOST_EXIT)
    host = once(host, "observe_exit(native, state, cleanup=True)",
                "observe_exit(native, state, cleanup=True, signaled=True)")
    sources["trusted_h.py"] = host

    inner = sources["targeted_validator.py"]
    inner = once(inner, "def launcher_cleanup(", LAUNCHER_EXIT + "def launcher_cleanup(")
    inner = once(inner, '''            if state.get("assigned"):
                native.good("TerminateJobObject", state["job"], 1, cleanup=True)
            else:
                native.good("TerminateProcess", process, 1, cleanup=True)
            remaining = max(0, int((native.policy["_host"]["deadline_monotonic"] - time.monotonic()) * 1000))
            code, _ = native.call("WaitForSingleObject", process, min(remaining, 5000), cleanup=True)
            require(code == 0, "WORKER_TERMINATION_UNCONFIRMED")
            exit_code = ctypes.c_uint32()
            native.good("GetExitCodeProcess", process, ctypes.byref(exit_code), cleanup=True)
            require(exit_code.value != 259, "WORKER_STILL_ACTIVE")
            state.update(exit_confirmed=True, exit_code=exit_code.value)''',
        '''            if not state.get("terminal_signaled"):
                if state.get("assigned"):
                    native.good("TerminateJobObject", state["job"], 1, cleanup=True)
                else:
                    native.good("TerminateProcess", process, 1, cleanup=True)
                remaining = max(0, int((native.policy["_host"]["deadline_monotonic"] - time.monotonic()) * 1000))
                code, _ = native.call("WaitForSingleObject", process, min(remaining, 5000), cleanup=True)
                require(code == 0, "WORKER_TERMINATION_UNCONFIRMED")
                state["terminal_signaled"] = True
            observe_worker_exit(native, state, cleanup=True)''')
    inner = once(inner, '''                code = ctypes.c_uint32()
                native.good("GetExitCodeProcess", state["process"], ctypes.byref(code))
                require(code.value != 259, "EXIT_STILL_ACTIVE")
                state.update(exit_code=code.value, exit_confirmed=True)''',
        '''                state["terminal_signaled"] = True
                observe_worker_exit(native, state)''')
    inner = once(inner, '    store.emit("PROCESS_EXIT.json", {"child": state.get("child"),',
                 '    store.emit("PROCESS_EXIT.json", {"child": state.get("child"), "terminal": state.get("terminal"),')
    inner = once(inner, '        "tail_attempted": state.get("tail_attempted", False), "streams_complete": state.get("streams_complete", False),',
                 '        "tail_attempted": state.get("tail_attempted", False), "streams_complete": state.get("streams_complete", False),\n'
                 '        "tail_streams": state.get("tail_streams"),')
    sources["targeted_validator.py"] = inner

    sources["trusted_h.py"] = replace_assignment(host, "VALIDATOR_SHA", sha(inner.encode()))
    loader = sources["direct_loader.py"]
    spec = ast.literal_eval(find_node(loader, "_SPECS", ast.Assign).value)
    raw = {name: value.encode() if isinstance(value, str) else value for name, value in sources.items()}
    raw["direct_loader.py"] = replace_assignment(loader, "_SPECS", {
        k: (name, len(raw[name]), sha(raw[name])) for k, (name, _, _) in spec.items()
    }).encode()
    loader = raw["direct_loader.py"].decode()
    assert ast.literal_eval(find_node(loader, "_QUALIFIED_LOADER_READY", ast.Assign).value) is False
    assert raw["g2_platform_abi.cp312-win_amd64.pyd"] == original["g2_platform_abi.cp312-win_amd64.pyd"]
    for name, data in raw.items():
        if name.endswith(".py"):
            ast.parse(data, filename=name)
    return metadata, original, raw


if __name__ == "__main__":
    metadata, old, raw = stage()
    fixture = OUTPUT / "fixture"
    fixture.mkdir(parents=True)
    files = []
    for name, data in sorted(raw.items()):
        path = fixture / name
        with path.open("xb") as stream:
            stream.write(data)
        files.append({"name": name, "path": str(path), "bytes": len(data), "sha256": sha(data),
                      "V21_sha256": sha(old[name]), "proposed_path": str(DESTINATION / name),
                      "protected_identity": None})
    record = {
        "state": "STAGED_DEFAULT_CLOSED", "files": files,
        "predecessor_record_sha256": sha(metadata), "new_protected_files": 0,
        "candidate_imports": 0, "formal_native_starts": 0, "formal_r56_starts": 0,
        "business_scope_changes": 0, "new_terminal_calls_per_observer": {"work_or_tail": 2},
        "terminal_read_reservation_per_observer": 40,
        "max_stream_calls": {"per_stream": 34, "per_pair": 68},
        "status": "COMPONENT_CONTROLS_AND_UNIFIED_BUDGET_REQUIRED",
    }
    with (OUTPUT / "stage_actual.json").open("x", encoding="utf-8") as stream:
        json.dump(record, stream, indent=2)
        stream.write("\n")
    print(json.dumps({"state": record["state"], "files": len(files),
                      "bytes": sum(row["bytes"] for row in files)}))
