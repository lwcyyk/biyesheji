"""Compare console creation flags within an ordinary fixture's existing Job."""

from hashlib import sha256
import json
from pathlib import Path
from types import FunctionType, SimpleNamespace as N


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V657 = BASE / "G2_V657_NATIVE_R5_LIVE_JOB_CONTROLS_V1"
V659 = BASE / "G2_V659_NATIVE_JOB_ROSTER_LIFETIME_CONTROL_V1"
V660 = BASE / "G2_V660_NATIVE_JOB_SUBSYSTEM_PAIR_V1"


def require(value, issue):
    if not value:
        raise ValueError(issue)


def ref(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def frozen(path, digest):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == digest, "FIXTURE_REFERENCE_CHANGED")
    return raw


def load(reference, name):
    path = Path(reference["path"])
    raw = frozen(path, reference["sha256"])
    require(len(raw) == reference["bytes"], "FIXTURE_REFERENCE_LENGTH")
    env = {"__file__": str(path), "__name__": name}
    exec(compile(raw, str(path), "exec"), env)
    return env


def main():
    output = HERE / "creation_flags.actual.json"
    require(not output.exists(), "FIXTURE_RECEIPT_ALREADY_PRESENT")
    previous_path = V660 / "subsystem_pair.actual.json"
    previous = json.loads(frozen(previous_path, "54f250b4c90ae5074c4b151ca7df6eff2fa6186182f2321f009a9a4bcbbab968"))
    original_control = load(previous["harness"], "_v661_existing_control")
    original_control["HERE"] = HERE
    target = V660 / "console_fixture.exe"
    require(ref(target) == previous["build"]["console"], "FIXTURE_CONSOLE_IMAGE_CHANGED")
    fixture_path = V657 / "live_r5_job.actual.json"
    former_result = json.loads(frozen(fixture_path, "91a5142d649c5b356d87fa102e302446cda73b87176a6227c8315eeb33422e2c"))
    former = load(former_result["harness"], "_v661_existing_launcher")
    roster_path = V659 / "job_roster.actual.json"
    roster = json.loads(frozen(roster_path, "60fd7f67deb9c022a20753669899633dc1655ac16fdc63459c3f22e08a6b6b71"))
    query, layouts = original_control["roster_functions"](roster)
    helper_path = BASE / "G2_V637_NATIVE_CONTROL_PIPE_READ_ACCESS_V1" / "probe.py"
    helper = {"__file__": str(helper_path), "__name__": "_v661_sdk_source"}
    exec(compile(frozen(helper_path, "3ce1c9dc000a74fb8ea2f5940623e4c13deff6b70eb9ecd91cb71d64269bbf60"),
                 str(helper_path), "exec"), helper)
    sdk, sdk_ref = helper["actual_sdk"]()
    require(sdk_ref == previous["SDK"], "FIXTURE_SDK_REFERENCE_CHANGED")
    limits = sdk.default_limits()
    limits["R1"]["process_starts"] = 2
    api = sdk.Win32(sdk.new_budget(limits))
    identity = N(value=api.GetCurrentProcess())
    token = api.token(identity)
    parent = api.fingerprint(identity)
    require(token["type"] == 1 and token["elevated"] == 0 and parent["in_job"], "FIXTURE_ORIGINAL_TOOL_JOB")
    kernel = former["kernel_calls"]()
    target_scope = (sdk, api, former, kernel, query, layouts, target)
    regular = original_control["profile"](*target_scope, "create_no_window")
    original = sdk.Win32.create_process
    require(original.__globals__["CREATE_NO_WINDOW"] == 0x08000000, "FIXTURE_CONSOLE_FLAG_SOURCE")
    selected_globals = dict(original.__globals__, CREATE_NO_WINDOW=0x00000008)
    console_only = FunctionType(original.__code__, selected_globals, original.__name__)
    console_only.__kwdefaults__ = original.__kwdefaults__

    def create_detached_console(image, arguments, inherited, stdin, stdout, stderr, *, appcontainer):
        require(image == target and arguments == () and not appcontainer, "FIXTURE_IMAGE_ONLY")
        return console_only(api, image, arguments, inherited, stdin, stdout, stderr, appcontainer=appcontainer)

    api.create_process = create_detached_console
    try:
        detached = original_control["profile"](*target_scope, "detached_process")
    finally:
        del api.create_process
    for result in (regular, detached):
        terminal = result["original_terminal"]
        require(terminal["in_job"] and terminal["same_original_handle"] and terminal["exit_code"] == 0
                and terminal["stdout"]["eof"] and terminal["stderr"]["eof"], "FIXTURE_ORIGINAL_JOB_AND_TERMINAL")
    proof = {
        "schema": "g2-v661-ordinary-console-flag-pair/1", "state": "CONSOLE_CREATION_FLAGS_MEASURED_IN_EXISTING_JOB",
        "scope": ref(HERE / "SCOPE.md"), "harness": ref(Path(__file__)), "V660": ref(previous_path), "SDK": sdk_ref,
        "image": ref(target), "parent": parent, "create_no_window": regular, "detached_process": detached,
        "console_flag_values": [0x08000000, 0x00000008], "job_breakaway_flag_used": False,
        "actual_roster_scope": "An ordinary fixture only. Both exact original created processes remain in Job.",
        "foreign_process_queries": 0, "meter_before_report": api.budget.snapshot(),
        "formal_R5_approved": None, "formal_native_starts": 0, "formal_native_remaining": 1,
        "protected_writes": 0, "qualified_for_dispatch": False,
    }
    require(api.budget.live_handles == 0 and not api.budget.retained, "FIXTURE_HANDLE_CLOSURE")
    with output.open("xb") as stream:
        body = (json.dumps(proof, ensure_ascii=False, indent=2) + "\n").encode()
        require(stream.write(body) == len(body), "FIXTURE_SHORT_RECEIPT")
    print(json.dumps(ref(output), ensure_ascii=False))


if __name__ == "__main__":
    main()
