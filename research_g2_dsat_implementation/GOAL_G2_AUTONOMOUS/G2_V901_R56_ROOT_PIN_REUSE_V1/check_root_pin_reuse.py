"""Compare two physical reads with rechecking one continuously held R56 source."""

from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
ROOT_FILE = "root_provider.py"
KEYS = ("path", "identity", "bytes", "sha256")


def require(ok, issue):
    if not ok:
        raise ValueError(issue)


def pin(relative, expected_sha):
    path = BASE / relative
    raw = path.read_bytes()
    require(sha256(raw).hexdigest() == expected_sha, "V901_INPUT_SHA")
    return path, raw


def require_original(api, ordinary, original, read_receipt, expected):
    # The receipt comes from the caller's hash of this still-held original.
    require(not original.closed, "V901_RELEASED_ORIGINAL")
    require(all(read_receipt[k] == expected[k] for k in KEYS), "V901_PINNED_RECEIPT")
    path = Path(expected["path"])
    facts = api.identity(original, path, require_unique_link=True)
    require(all(facts[k] == expected[k] for k in ("identity", "bytes")), "V901_PHYSICAL_ORIGINAL")
    descriptor = api.descriptor(original)
    mask = api.allowed_mask(descriptor["raw"], ordinary)
    require(descriptor["owner"] == "S-1-5-32-544" and descriptor["protected"]
            and descriptor["sha256"] == expected["descriptor_sha256"] and mask == expected["ordinary_maximum"]
            and not mask & 0xD0156, "V901_PHYSICAL_ACCESS")
    api.source_end_identity(original, facts)
    return {**{k: read_receipt[k] for k in KEYS}, "descriptor_sha256": descriptor["sha256"],
            "ordinary_maximum": mask, "unique_link_checked": True}


def meter(api, start, event_start):
    stop = api.budget.snapshot()
    result = {key: stop[key] - start[key] for key in ("calls", "read_requests", "write_requests")}
    reads = [row for row in api.budget.events[event_start:] if row["operation"] == "ReadFile"]
    result.update(file_read_calls=len(reads), body_and_eof_requested=sum(row["read"] for row in reads))
    return result


def main():
    helper, raw = pin("G2_V885_R56_REBASED_BOOTSTRAP_SOURCE_WINDOW_V1/check_rebased_bootstrap_sources.py",
                      "21f566cfcf36b08ccb55b6cf969342690a4704166ec7b6e2f781412af90c82e7")
    definitions = {"__name__": "_v901_readonly_support", "__file__": str(helper)}
    exec(compile(raw, str(helper), "exec", dont_inherit=True), definitions)
    _, custody = pin("G2_V871_R56_SELECTED_STARTUP_AND_T01_SOURCE_WINDOW_V1/selected_source_window.actual.json",
                     "b6d6a83eec8d40cf9bbda21e59e94650a065a9cd556091f21efe7038e1f66761")
    expected = next(row for row in json.loads(custody)["files"] if Path(row["path"]).name == ROOT_FILE)
    _, prefix = pin("G2_V887_R56_CURRENT_PREFIX_R2_PARTITION_V1/r56_current_prefix_r2.actual.json",
                    "6defd82c6fd1b8f9891b673a7bb8ed68e54423dabe96adf624f2535e05421a8d")
    require(expected["path"].casefold() in json.loads(prefix)["role_breakdown"]["ROOT"]["actual_files"],
            "V901_RUNTIME_LIST_MEMBERSHIP")
    path = Path(expected["path"])
    support, sdk, api = definitions["api_for_reading"]()
    controls = {}

    def refused(name, original, receipt, frozen, expected_error):
        try:
            require_original(api, ordinary, original, receipt, frozen)
        except ValueError as error:
            require(str(error) == expected_error, "V901_CONTROL_WRONG_REASON")
            controls[name] = str(error)
        else:
            raise ValueError("V901_CONTROL_ACCEPTED:" + name)

    with support.ordinary_actor(sdk, api) as (_, ordinary), ExitStack() as held:
        parent = held.enter_context(api.open(path.parent, 0x120081, directory=True, share=3))
        directory = api.identity(parent, path.parent, directory=True)
        access = api.descriptor(parent)
        require(access["owner"] == "S-1-5-32-544" and access["protected"]
                and not api.allowed_mask(access["raw"], ordinary) & 0xD0156, "V901_DIRECTORY_ACCESS")
        original, receipt = sdk.hash_and_pin(api, path, expected["sha256"])
        held.enter_context(original)
        first = require_original(api, ordinary, original, receipt, expected)

        start, mark = api.budget.snapshot(), len(api.budget.events)
        later, fresh = sdk.hash_and_pin(api, path, expected["sha256"])
        with later:
            require(later.value != original.value, "V901_EXPECT_DISTINCT_REOPEN")
            repeated = require_original(api, ordinary, later, fresh, expected)
        repeat_meter = meter(api, start, mark)

        start, mark = api.budget.snapshot(), len(api.budget.events)
        reused = require_original(api, ordinary, original, receipt, expected)
        reuse_meter = meter(api, start, mark)
        require(first == repeated == reused, "V901_REUSE_OUTPUT_MISMATCH")
        wrong_id = "0" * len(expected["identity"])
        refused("wrong_physical_id", original, {**receipt, "identity": wrong_id},
                {**expected, "identity": wrong_id}, "V901_PHYSICAL_ORIGINAL")
        refused("wrong_digest", original, {**receipt, "sha256": "0" * 64}, expected, "V901_PINNED_RECEIPT")
        refused("released_original", later, fresh, expected, "V901_RELEASED_ORIGINAL")
        require(api.identity(parent, path.parent, directory=True) == directory, "V901_DIRECTORY_CHANGED")
    require(api.budget.live_handles == 0 and not api.budget.retained, "V901_FINAL_CLOSURE")
    require(repeat_meter["body_and_eof_requested"] == expected["bytes"] + 1
            and reuse_meter["body_and_eof_requested"] == 0, "V901_BODY_REQUEST_ATTRIBUTION")
    delta = {key: repeat_meter[key] - reuse_meter[key] for key in repeat_meter}
    report = {"schema": "g2-v901-r56-root-source-pin-reuse/1", "state": "PASS_SAME_OPEN_ROOT_SOURCE_REUSE",
              "source": first, "second_read": repeat_meter, "same_open_original": reuse_meter, "difference": delta,
              "controls": controls, "final_live_handles": api.budget.live_handles,
              "formal_R56_starts": 0, "formal_native_starts": 0, "protected_writes": 0,
              "scope": "One current source object and ordinary read-only fixture. No formal loader or resource approval."}
    with (HERE / "root_same_pin.controls.actual.json").open("x", encoding="utf-8", newline="\n") as out:
        json.dump(report, out, indent=2, ensure_ascii=False)
        out.write("\n")
    print(json.dumps({k: report[k] for k in ("state", "difference", "controls")}))


if __name__ == "__main__":
    main()
