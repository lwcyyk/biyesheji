"""Measure the Native interpreter images with an inert standard-stream command."""

import ast
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
from types import FunctionType, SimpleNamespace as N


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V657 = BASE / "G2_V657_NATIVE_R5_LIVE_JOB_CONTROLS_V1"
V659 = BASE / "G2_V659_NATIVE_JOB_ROSTER_LIFETIME_CONTROL_V1"
V660 = BASE / "G2_V660_NATIVE_JOB_SUBSYSTEM_PAIR_V1"
V661 = BASE / "G2_V661_NATIVE_CONSOLE_CREATION_FLAG_PAIR_V1"
INTERPRETERS = (
    ("py312", Path(r"D:\G2-CC02-FormalHostCode-V1\G2_PY312_MINZIP_V1\python.exe"), 107312,
     "50f885251e42eb8cd1fbf5d4fbcc01efdbe8b9f4d4379e16664d4d0f3d4a9869"),
    ("py314", Path(r"C:\Program Files\Python314\python.exe"), 106328,
     "467014615a5255aca450ae88100dd2caf887da87657f00e3c2171ec44a685aec"),
)
TOY = "import sys; print('{\"event\":\"SUBSYSTEM_READY\"}', flush=True); sys.exit(0 if not sys.stdin.buffer.read(1) else 21)"
ARGUMENTS = ("-I", "-S", "-B", "-u", "-X", "utf8", "-c", TOY)


def require(value, issue):
    if not value:
        raise ValueError(issue)


def ref(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": sha256(raw).hexdigest()}


def frozen(path, digest):
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == digest, "FIXTURE_SOURCE_CHANGED")
    return raw


def load(reference, name):
    path = Path(reference["path"])
    raw = frozen(path, reference["sha256"])
    require(len(raw) == reference["bytes"], "FIXTURE_SOURCE_LENGTH")
    env = {"__file__": str(path), "__name__": name}
    exec(compile(raw, str(path), "exec"), env)
    return env


def runtime_driver(reference):
    scope = load(reference, "_v662_frozen_roster_driver")
    source = frozen(Path(reference["path"]), reference["sha256"]).decode()
    node = next(n for n in ast.parse(source).body if isinstance(n, ast.FunctionDef) and n.name == "profile")
    function = ast.get_source_segment(source, node)
    before = "worker = spawn(held, api, capture, (), True, attach)"
    require(function.count(before) == 1, "FIXTURE_ARGUMENT_INSERTION")
    function = function.replace(before, "worker = spawn(held, api, capture, ARGUMENTS, True, attach)", 1)
    closure = "api.budget.live_handles == 0 and not api.budget.retained"
    require(function.count(closure) == 1, "FIXTURE_SOURCE_HANDLE_ACCOUNTING_SITE")
    function = function.replace(closure, "api.budget.live_handles == 1 and not api.budget.retained", 1)
    scope.update(HERE=HERE, ARGUMENTS=ARGUMENTS)
    exec(compile(function, str(reference["path"]), "exec"), scope)
    return scope


def body_on_handle(api, source, length):
    digest = sha256()
    remaining = length
    while remaining:
        width = min(65536, remaining)
        block = api.read(source, width)
        require(len(block) == width, "FIXTURE_INTERPRETER_SHORT")
        digest.update(block)
        remaining -= width
    require(not api.read(source, 1), "FIXTURE_INTERPRETER_EOF")
    return digest.hexdigest()


def main():
    output = HERE / "python_console_pair.actual.json"
    require(not output.exists(), "FIXTURE_RECEIPT_ALREADY_PRESENT")
    p660 = V660 / "subsystem_pair.actual.json"
    p661 = V661 / "creation_flags.actual.json"
    prior660 = json.loads(frozen(p660, "54f250b4c90ae5074c4b151ca7df6eff2fa6186182f2321f009a9a4bcbbab968"))
    prior661 = json.loads(frozen(p661, "b22978eef7225d32925d4cc994cbdf81752cab05669dcabefe50221a58137dd6"))
    require(prior661["V660"] == ref(p660), "FIXTURE_PRIOR_CONTROL_LINK")
    fixture = runtime_driver(prior660["harness"])
    prior657 = json.loads(frozen(V657 / "live_r5_job.actual.json",
                                 "91a5142d649c5b356d87fa102e302446cda73b87176a6227c8315eeb33422e2c"))
    former = load(prior657["harness"], "_v662_existing_launcher")
    roster = json.loads(frozen(V659 / "job_roster.actual.json",
                               "60fd7f67deb9c022a20753669899633dc1655ac16fdc63459c3f22e08a6b6b71"))
    query, layouts = fixture["roster_functions"](roster)
    s = BASE / "G2_V637_NATIVE_CONTROL_PIPE_READ_ACCESS_V1" / "probe.py"
    helper = {"__file__": str(s), "__name__": "_v662_sdk"}
    exec(compile(frozen(s, "3ce1c9dc000a74fb8ea2f5940623e4c13deff6b70eb9ecd91cb71d64269bbf60"), str(s), "exec"), helper)
    sdk, sdk_ref = helper["actual_sdk"]()
    require(sdk_ref == prior661["SDK"], "FIXTURE_SDK_CHANGED")
    limits = sdk.default_limits()
    limits["R1"]["process_starts"] = 4
    api = sdk.Win32(sdk.new_budget(limits))
    parent = N(value=api.GetCurrentProcess())
    token = api.token(parent)
    require(token["type"] == 1 and token["elevated"] == 0 and api.fingerprint(parent)["in_job"],
            "FIXTURE_ORDINARY_EXISTING_JOB")
    kernel = former["kernel_calls"]()
    baseline = sdk.Win32.create_process
    require(baseline.__globals__["CREATE_NO_WINDOW"] == 0x08000000, "FIXTURE_CONSOLE_FLAG_CHANGED")
    selected = FunctionType(baseline.__code__, {**baseline.__globals__, "CREATE_NO_WINDOW": 0x08}, baseline.__name__)
    selected.__kwdefaults__ = baseline.__kwdefaults__
    rows = {}

    for name, target, size, digest in INTERPRETERS:
        with api.open(target, 0x80020080, share=1) as original:
            facts = api.identity(original, target)
            require(facts["bytes"] == size and body_on_handle(api, original, size) == digest,
                    "FIXTURE_INTERPRETER_ORIGINAL")
            args = (sdk, api, former, kernel, query, layouts, target)
            normal = fixture["profile"](*args, f"{name}_create_no_window")

            def create_detached(image, arguments, inherited, stdin, stdout, stderr, *, appcontainer):
                require(image == target and arguments == ARGUMENTS and not appcontainer, "FIXTURE_INTERPRETER_ONLY")
                return selected(api, image, arguments, inherited, stdin, stdout, stderr, appcontainer=appcontainer)

            api.create_process = create_detached
            try:
                detached = fixture["profile"](*args, f"{name}_detached_process")
            finally:
                del api.create_process
            api.source_end_identity(original, facts)
            for record in (normal, detached):
                t = record["original_terminal"]
                require(t["same_original_handle"] and t["in_job"] and t["exit_code"] == 0
                        and t["stdout"]["eof"] and t["stderr"]["eof"], "FIXTURE_INTERPRETER_ORIGINAL_TERMINAL")
        rows[name] = {"source": {"path": str(target), **facts, "sha256": digest}, "same_handle_recheck": True,
                      "create_no_window": normal, "detached_process": detached}

    require(api.budget.live_handles == 0 and not api.budget.retained, "FIXTURE_HANDLE_CLOSURE")
    result = {
        "schema": "g2-v662-native-interpreter-console-flag-controls/1", "state": "ORDINARY_INTERPRETER_FLAG_PAIRS_MEASURED",
        "scope": ref(HERE / "SCOPE.md"), "harness": ref(Path(__file__)), "V661": ref(p661), "SDK": sdk_ref,
        "fixture_command_args": list(ARGUMENTS), "interpreter_pairs": rows,
        "flags": [0x08000000, 0x08], "breakaway_used": False, "meter_before_report": api.budget.snapshot(),
        "actual_formal_R5_approved": None, "protected_writes": 0, "formal_native_starts": 0,
        "formal_native_remaining": 1, "qualified_for_dispatch": False,
    }
    with output.open("xb") as stream:
        payload = (json.dumps(result, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        require(stream.write(payload) == len(payload), "FIXTURE_SHORT_RECEIPT_WRITE")
    print(json.dumps(ref(output), ensure_ascii=False))


if __name__ == "__main__":
    main()
