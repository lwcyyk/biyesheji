"""Observe current V903 mappings inside one ordinary source-custody window."""

import base64
from contextlib import ExitStack
from hashlib import sha256
import json
import os
from pathlib import Path
from threading import Event


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
INTENT = HERE / "fixture.intent.json"
REPORT = HERE / "fixture.actual.json"
ROLES = ("ROOT", "H", "L", "W")
PROTECTED = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V903")


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def pinned(relative, expected):
    path = BASE / relative
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(262145)
    need(len(raw) <= 262144 and sha256(raw).hexdigest() == expected, "V911_INPUT_DIGEST:" + path.name)
    return path, raw


def definitions(path, data, bindings=None):
    ns = {"__name__": "_v911_observation", "__file__": str(path), **(bindings or {})}
    exec(compile(data, str(path), "exec", dont_inherit=True), ns)
    return ns


def seal(path, data):
    with path.open("xb") as file:
        need(file.write(data) == len(data), "V911_RECORD_SHORT_WRITE")
        file.flush()
        os.fsync(file.fileno())
    return {"path": str(path), "bytes": len(data), "sha256": sha256(data).hexdigest()}


def record(path, document):
    return seal(path, (json.dumps(document, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))


def setup(processes):
    prefix, raw = pinned("G2_V739_R56_CURRENT_ROLE_BOOTSTRAP_SOURCE_CENSUS_V1/observe_role_prefix.py",
                         "c06ab14fb2bc6c7e2cf3b006b07aa343f4cb510d4e4f24376156d9f0f7cdfdba")
    observer = definitions(prefix, raw)
    engine, raw = pinned("G2_V740_R56_SHARED_LIVE_IMAGE_CUSTODY_V1/check_shared_image_custody.py",
                         "a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c")
    _, consumer = pinned("G2_V740_R56_SHARED_LIVE_IMAGE_CUSTODY_V1/held_image_consumer.py",
                         "6f100e13acede1446f735fad510270344037ac9283126affeda4dd51e0cf4c3a")
    text = raw.decode("utf-8")
    replacements = [
        ('(HERE / "held_image_consumer.py").read_text(encoding="utf-8")', "PINNED_CONSUMER"),
        ("                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)\n",
         "                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)\n"
         "        OBSERVED_PROCESSES[role] = p\n"),
        ("    p._handle.Close()\n", "    p._handle.Close()\n    del OBSERVED_PROCESSES[role]\n"),
    ]
    for before, after in replacements:
        need(text.count(before) == 1, "V911_SAVED_HELPER_EDIT")
        text = text.replace(before, after, 1)
    probe = definitions(engine, text.encode("utf-8"),
                        {"PINNED_CONSUMER": consumer.decode("utf-8"), "OBSERVED_PROCESSES": processes})
    child = probe["child_prefix"](observer["PREFIX"])
    compile(child, "<v911-current-prefix-only>", "exec", dont_inherit=True)
    return observer, probe, child


def retain(api, sdk, helper, ordinary, stack, rows):
    parents, sources, raw_handles = {}, {}, {}
    for row in rows:
        path = Path(row["path"])
        if path.parent not in parents:
            parent = stack.enter_context(api.open(path.parent, 0x120081, directory=True, share=3))
            facts = api.identity(parent, path.parent, directory=True)
            parents[path.parent] = parent, facts
        original, facts = sdk.hash_and_pin(api, path, row["sha256"], require_unique_link=row["links"] == 1)
        stack.enter_context(original)
        need(all(facts[field] == row[field] for field in ("identity", "bytes", "sha256")), "V911_SOURCE_CHANGED")
        need(helper["links"](sdk, api, original) == row["links"], "V911_LINK_CHANGED")
        descriptor = api.descriptor(original)
        ordinary_mask = api.allowed_mask(descriptor["raw"], ordinary)
        need(descriptor["sha256"] == row["descriptor_sha256"] and descriptor["owner"] == row["owner"]
             and ordinary_mask == row["ordinary_maximum"] and not ordinary_mask & 0xD0156, "V911_SOURCE_ACCESS")
        sources[row["path"].casefold()] = original, row
        raw_handles[row["identity"]] = original.value
    need(len(rows) == len(sources) == len(raw_handles) == 106, "V911_MATERIALIZED_SCOPE")
    return sources, parents, raw_handles


def observed_role(name, result, expected, roster):
    raw = {}
    for lane in ("stdout", "stderr"):
        raw[lane] = base64.b64decode(result.pop(lane + "_base64"), validate=True)
        result[lane] = seal(HERE / (name + "." + lane + ".raw"), raw[lane])
    if result["state"] != "PASS_SHARED_PREFIX_IMAGES_ONLY":
        return result
    report = json.loads(raw["stdout"].splitlines()[0])
    mapped = {(row["path"].casefold(), row["identity"]) for row in result["mapping_receipt"]["matched"]}
    need(mapped == {(row["path"].casefold(), row["identity"]) for row in expected}, "V911_IMAGE_BACKING_MISMATCH")
    target = {"ROOT": "root_provider.py", "H": "trusted_h.py", "L": "targeted_validator.py", "W": "targeted_validator.py"}[name]
    need(Path(report["role_path"]) == PROTECTED / target, "V911_STALE_ROLE_PATH")
    origins = {row["path"].casefold() for row in report["origins"]}
    caches = {row["existing_cache"].casefold() for row in report["origins"] if row["existing_cache"] is not None}
    result["newly_observed_origins_outside_pinned_set"] = sorted((origins | caches) - roster.keys())
    need(not result["newly_observed_origins_outside_pinned_set"], "V911_ACTUAL_SOURCE_OUTSIDE_WINDOW")
    need(result["stdout_EOF"] and result["stderr_EOF"] and result["original_close_returned"]
         and result["exit_code"] == 0 and result["child_source_copies_closed"]["count"] == 17,
         "V911_TERMINAL_CUSTODY")
    result["named_loader_charge"] = report["named_loader_charge"]
    return result


def main():
    need(not INTENT.exists() and not REPORT.exists(), "V911_ONE_ATTEMPT")
    catalogue_path, raw = pinned("G2_V909_R56_V903_RUNTIME_CATALOGUE_V1/runtime_catalogue.unapproved.json",
                                 "ea266d21bac5040f05a798d923844a8d9da4b8bc4fceb22d88310404dccc641b")
    catalogue = json.loads(raw)
    need(catalogue["state"] == "VERIFIED_READONLY_V903_RUNTIME_WINDOW_UNAPPROVED"
         and catalogue["formal_loader_enabled"] is False, "V911_EXPECT_CLOSED_LOADER")
    rows = catalogue["source_rows"]
    image_fields = ("path", "identity", "bytes", "sha256")
    table = {row["path"].casefold(): row for row in rows}
    shared = [{k: table[path.casefold()][k] for k in image_fields} for path in catalogue["proposed_shared_image_rows"]]
    loader = table[str(PROTECTED / "direct_loader.py").casefold()]
    python = next(row for row in rows if Path(row["path"]).name.casefold() == "python.exe")
    need(len(shared) == 17 and len(rows) == 106, "V911_INPUT_SCOPE")
    helper_path, raw = pinned("G2_V885_R56_REBASED_BOOTSTRAP_SOURCE_WINDOW_V1/check_rebased_bootstrap_sources.py",
                             "21f566cfcf36b08ccb55b6cf969342690a4704166ec7b6e2f781412af90c82e7")
    helper = definitions(helper_path, raw)
    support, sdk, api = helper["api_for_reading"]()
    active = {}
    observer, probe, child = setup(active)
    observer.update(PYTHON=Path(python["path"]), LOADER=Path(loader["path"]), LOADER_BYTES=loader["bytes"],
                    LOADER_SHA=loader["sha256"])

    results, attempts, precreate = {}, [], None
    issue = None
    with support.ordinary_actor(sdk, api) as (_, ordinary), ExitStack() as held:
        try:
            sources, parents, handles = retain(api, sdk, helper, ordinary, held, rows)
            precreate = api.budget.snapshot()
            intent = {"scope": "One ordinary V903 prefix group and full source custody",
                      "catalogue": str(catalogue_path), "ordinary_prefix_starts_max": 4,
                      "formal_starts": 0, "automatic_retries": 0}
            record(INTENT, intent)
            for role in ROLES:
                attempts.append(role)
                result = probe["run_role"](observer, role, child, shared, handles, None)
                results[role] = observed_role(role, result, shared, sources)
                record(HERE / (role + ".actual.json"), results[role])
                if result["state"] != "PASS_SHARED_PREFIX_IMAGES_ONLY":
                    issue = result.get("issue", "V911_PREFIX_NOT_QUALIFIED")
                    break
            for original, row in sources.values():
                api.source_end_identity(original, row)
                need(helper["links"](sdk, api, original) == row["links"], "V911_END_LINK_CHANGED")
            for path, (parent, facts) in parents.items():
                need(api.identity(parent, path, directory=True) == facts, "V911_PARENT_ORIGINAL_CHANGED")
        except Exception as error:
            issue = type(error).__name__ + ":" + str(error)[:240]
        if active:
            record(HERE / "fixture.custody.actual.json", {"state": "UNKNOWN_ORIGINALS_RETAINED_NO_RETRY",
                   "processes": {role: process.pid for role, process in active.items()}, "issue": issue})
            Event().wait()
    meter = api.budget.snapshot()
    need(meter["live_handles"] == meter["write_requests"] == meter["process_starts"] == 0
         and not api.budget.retained, "V911_SOURCE_HOLDER_CLOSURE")
    verified = issue is None and len(results) == 4
    document = {"schema": "g2-v911-v903-r56-ordinary-four-prefix-window/1",
                "state": "PASS_CURRENT_V903_FOUR_PREFIXES_AND_SOURCE_WINDOW" if verified else "UNKNOWN_NO_RETRY",
                "issue": issue, "roles": results, "attempts": attempts, "precreate_meter": precreate,
                "end_meter": meter, "source_holders": 106 if precreate is not None else None,
                "current_shared_images": 17, "protected_writes": 0,
                "formal_native_starts": 0, "formal_R56_starts": 0, "automatic_retries": 0}
    record(REPORT, document)
    print(json.dumps({k: document[k] for k in ("state", "issue", "attempts", "source_holders", "precreate_meter", "end_meter")}))
    return 0 if verified else 2


if __name__ == "__main__":
    raise SystemExit(main())
