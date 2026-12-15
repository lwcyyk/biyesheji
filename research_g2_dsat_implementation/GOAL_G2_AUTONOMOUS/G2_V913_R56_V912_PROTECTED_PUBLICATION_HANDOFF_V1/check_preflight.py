"""Verify the V913 publication package without entering its privileged phase."""

from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V777 = BASE / "G2_V777_R56_V776_PROTECTED_PUBLICATION_HANDOFF_V1"
HELPER = BASE / "G2_V885_R56_REBASED_BOOTSTRAP_SOURCE_WINDOW_V1/check_rebased_bootstrap_sources.py"
EMPTY_OUTPUTS = ("launch.slot.json", "launch.actual.json", "launch.pending.json", "stdout.raw", "stderr.raw",
                 "publication.journal.jsonl", "publication.actual.json", "independent_readback.actual.json")


def digest(data):
    return sha256(data).hexdigest()


def bound_read(path, cap, checksum):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(cap + 1)
    assert len(raw) <= cap and digest(raw) == checksum, path
    return raw


def refused(path, phrase, extra=()):
    result = subprocess.run([sys.executable, "-I", "-S", "-B", "-X", "utf8", str(path), *extra],
                            capture_output=True, timeout=10, check=False)
    assert result.returncode == 1 and result.stdout == b"" and phrase.encode("ascii") in result.stderr
    return {"exit": result.returncode, "refusal": phrase}


def main():
    binding = json.loads((HERE / "package_binding.json").read_bytes())
    artifacts = binding["artifacts"]
    for name, row in artifacts.items():
        path = HERE / name
        assert str(path) == row["path"] and len(bound_read(path, row["bytes"], row["sha256"])) == row["bytes"]
    plan = json.loads((HERE / "plan.json").read_bytes())
    target = Path(plan["target_root"])
    assert not target.exists() and not any((HERE / name).exists() for name in EMPTY_OUTPUTS)
    assert target.name == "G2_R56_DIRECT_SOURCE_V912" and plan["directories"] == [str(target)]
    assert plan["payload_bytes"] == binding["payload_bytes"] == 370391
    assert len(plan["source_files"]) == plan["files"] == 22

    helper = bound_read(HELPER, 8600, "21f566cfcf36b08ccb55b6cf969342690a4704166ec7b6e2f781412af90c82e7")
    support_scope = {"__file__": str(HELPER), "__name__": "_v905_publication_preflight"}
    exec(compile(helper, str(HELPER), "exec", dont_inherit=True), support_scope)
    support, sdk, api = support_scope["api_for_reading"]()
    previous = V777 / "ordinary_preflight.actual.json"
    expected_parents = json.loads(bound_read(previous, 4759,
                                   "f6c02231a226ef1c82e2499b1d531b918746ec8cf3e17916f0cf80b00f1ceafa"))["parents"]
    with support.ordinary_actor(sdk, api) as (actor, ordinary), ExitStack() as originals:
        parents, held = [], []
        for row in expected_parents:
            path = Path(row["path"])
            handle = originals.enter_context(api.open(path, 0x120081, directory=True, share=3))
            facts, descriptor = api.identity(handle, path, directory=True), api.descriptor(handle)
            mask = api.allowed_mask(descriptor["raw"], ordinary)
            assert facts["identity"] == row["identity"]
            assert descriptor["owner"] == row["owner"] and descriptor["sha256"] == row["descriptor_sha256"]
            assert mask == row["ordinary_maximum"]
            parents.append((handle, path, facts))
        assert parents[-1][1] == target.parent and parents[-1][2]["identity"] == plan["expected_parent_identity"]
        assert not api.exists(target)
        for row in plan["source_files"]:
            path = Path(row["source"])
            assert path.parent == Path(plan["source_root"]) and Path(row["target"]) == target / path.name
            handle, facts = sdk.hash_and_pin(api, path, row["sha256"])
            originals.enter_context(handle)
            assert facts["bytes"] == row["bytes"]
            held.append((handle, facts))
        assert len({row["identity"] for _, row in held}) == 22
        for handle, facts in held:
            api.source_end_identity(handle, facts)
        for handle, path, facts in parents:
            assert api.identity(handle, path, directory=True) == facts
        assert not api.exists(target)
        source_identities = [facts for _, facts in held]
    meter = api.budget.snapshot()
    assert meter["live_handles"] == meter["write_requests"] == meter["created_files"] == meter["created_directories"] == 0
    assert not api.budget.retained

    launcher = refused(HERE / "launch_from_existing_console.py", "V913_BOUND_ADMIN_CONSOLE_REQUIRED")
    readback = refused(HERE / "independent_readback.py", "V913_ORIGINAL_PUBLICATION_TERMINAL_PENDING", ("V912",))
    assert not target.exists() and not any((HERE / name).exists() for name in EMPTY_OUTPUTS)
    report = {"schema": "g2-v905-r56-publication-preflight/1", "state": "PASS_ORDINARY_PREFLIGHT_AND_REFUSALS",
              "actor": actor, "source_identities": source_identities, "parents": expected_parents,
              "target_absent": str(target), "meter": meter, "wrong_console": launcher, "before_terminal": readback,
              "publication_starts": 0, "protected_writes": 0, "formal_native_starts": 0, "formal_R56_starts": 0}
    with (HERE / "ordinary_preflight.actual.json").open("x", encoding="utf-8", newline="\n") as out:
        json.dump(report, out, ensure_ascii=False, indent=2)
        out.write("\n")
    print(json.dumps({key: report[key] for key in ("state", "meter", "wrong_console", "before_terminal")}))


if __name__ == "__main__":
    main()
