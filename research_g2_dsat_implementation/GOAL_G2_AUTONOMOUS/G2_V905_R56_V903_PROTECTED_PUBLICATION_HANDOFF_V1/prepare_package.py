"""Bind the existing single-shot publisher and reader to the V903 source set."""

from hashlib import sha256
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
PRIOR = BASE / "G2_V777_R56_V776_PROTECTED_PUBLICATION_HANDOFF_V1"
SOURCE = BASE / "G2_V903_R56_ROOT_RUNTIME_PIN_REUSE_V1"
TARGET = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V903")
OLD_PLAN = "f46e04daaccc1d2925d88950859d52b88030d0e28e26716801ca650f4635c83e"
OLD_PUBLISH = "7c99956fdac1c33a3690c8d039940c5d01968ddd9fb80e727c74b6605cd80c86"
CANDIDATE = "8f1aec905029b2cabef18e258c491e509cbef39b21f352a22a0490bf1443810c"


def digest(raw):
    return sha256(raw).hexdigest()


def fixed(path, expected, maximum):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(maximum + 1)
    assert len(raw) <= maximum and digest(raw) == expected, path
    return raw


def reference(path, raw):
    return {"path": str(path), "bytes": len(raw), "sha256": digest(raw)}


def save(path, raw):
    with path.open("xb") as output:
        assert output.write(raw) == len(raw)
    return reference(path, raw)


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=True, indent=2, sort_keys=True) + "\n").encode("ascii")


def substitute(source, old, new, count=1):
    assert source.count(old) == count, old
    return source.replace(old, new)


def build():
    assert not TARGET.exists()
    config = BASE / "G2_V898_NATIVE_FIXTURE_NESTED_CUSTODY_V1/package_v900.frozen.json"
    console_package = json.loads(fixed(config, "03487bc2d9ac71030d6e0a470d63cc8794eebc073ef4af99b67268fe84df3fcc", 65536))
    console = console_package["console"]
    assert console["pid"] == 32396 and console["created"] == "134412566115140051"

    manifest = SOURCE / "candidate_source_set.json"
    manifest_body = fixed(manifest, CANDIDATE, 65536)
    assembly = json.loads(manifest_body)
    assert assembly["state"] == "V903_STAGED_CLOSED_SOURCE_SET" and assembly["formal_loader_enabled"] is False
    assert len(assembly["files"]) == 22
    files = []
    for row in assembly["files"]:
        src, dst = Path(row["path"]), Path(row["future_path"])
        assert src.parent == SOURCE / "STAGED" and dst == TARGET / src.name
        assert len(fixed(src, row["sha256"], row["bytes"])) == row["bytes"]
        files.append({"relative": src.name, "source": str(src), "target": str(dst),
                      "bytes": row["bytes"], "sha256": row["sha256"]})
    assert len({row["relative"].casefold() for row in files}) == 22
    payload = sum(row["bytes"] for row in files)

    prior_plan = json.loads(fixed(PRIOR / "plan.json", OLD_PLAN, 16384))
    values = {**prior_plan, "created_at": "2026-12-09", "directories": [str(TARGET)],
              "payload_bytes": payload, "source_files": files, "previous_plan_sha256": OLD_PLAN,
              "source_root": str(SOURCE / "STAGED"), "target_root": str(TARGET),
              "source_candidate_manifest": reference(manifest, manifest_body)}
    assert values["formal_source_read_cap"] is None and values["formal_native_starts"] == values["credential_reads"] == 0
    plan = json_bytes(values)
    assert len(plan) <= 16384 and payload <= 524288
    plan_sha = digest(plan)

    publisher = fixed(PRIOR / "publish.py", OLD_PUBLISH, 16384).decode("utf-8")
    publisher = substitute(publisher, "G2_R56_DIRECT_SOURCE_V776", TARGET.name)
    publisher = substitute(publisher, "11232", str(len(plan)))
    publisher = substitute(publisher, OLD_PLAN, plan_sha)
    publisher = substitute(publisher, "367268", str(payload), 2)
    publisher = substitute(publisher, "PUBLISHER_BYTES = 12061", "PUBLISHER_BYTES = 00000")
    publisher_width = len(publisher.encode("utf-8"))
    assert 10000 <= publisher_width <= 16384
    publisher = substitute(publisher, "PUBLISHER_BYTES = 00000", f"PUBLISHER_BYTES = {publisher_width}").encode("utf-8")
    assert len(publisher) == publisher_width

    launcher = fixed(PRIOR / "launch_from_existing_console.py",
                     "3966865688a29e7fd015d08baa29ba9d80b08ec9fa1a1bba669499ad5bb9fc70", 16384).decode("utf-8")
    launcher = substitute(launcher, "G2_R56_DIRECT_SOURCE_V776", TARGET.name)
    launcher = substitute(launcher, "R56 V776 preparation", "R56 V903 preparation")
    launcher = substitute(launcher, "PARENT = 11848", f'PARENT = {console["pid"]}')
    launcher = substitute(launcher, "134411094075636605", console["created"])
    launcher = substitute(launcher, "11232", str(len(plan)))
    launcher = substitute(launcher, "367268", str(payload))
    launcher = substitute(launcher, OLD_PLAN, plan_sha)
    launcher = substitute(launcher, OLD_PUBLISH, digest(publisher))
    launcher = substitute(launcher, "12062", str(publisher_width + 1))
    launcher = substitute(launcher, "12061", str(publisher_width), 2)
    launcher = launcher.replace("V777_", "V905_").encode("utf-8")

    readback = fixed(PRIOR / "independent_readback.py",
                      "012fd63a61cac07e01b954537ac847d9ea7e7ae40ce8878a1ca95bd62ce1500f", 16384).decode("utf-8")
    readback = substitute(readback, '"V776"', '"V903"')
    readback = substitute(readback, "G2_R56_DIRECT_SOURCE_V776", TARGET.name)
    readback = substitute(readback, OLD_PLAN, plan_sha)
    readback = substitute(readback, "367268", str(payload))
    readback = readback.replace("V777_", "V905_").encode("utf-8")
    assert len(launcher) <= 16384
    scripts = {"publish.py": publisher, "launch_from_existing_console.py": launcher, "independent_readback.py": readback}
    for leaf, raw in scripts.items():
        compile(raw, str(HERE / leaf), "exec", dont_inherit=True)
        assert TARGET.name.encode() in raw
    pinned_launcher = HERE / "launch_from_existing_console.py"
    loader = ("import sys;from pathlib import Path;from _sha2 import sha256;"
              f"p=Path(sys.argv[1]);f=p.open('rb',buffering=0);b=f.read({len(launcher)+1});f.close();"
              f"assert len(b)=={len(launcher)} and sha256(b).hexdigest()=='{digest(launcher)}';"
              "exec(compile(b,str(p),'exec'),{'__name__':'__main__','__file__':str(p)})")
    command = ("# V905 R56 V903 单次保护发布\n\n"
               "在 PID 32396 的原管理员 Windows PowerShell 执行整行一次，回传最后一行或原始报错。\n\n"
               "```powershell\n"
               "if ($PID -ne 32396) { throw 'V905_EXISTING_ADMIN_CONSOLE_REQUIRED' }; "
               f"& 'C:\\Program Files\\Python314\\python.exe' -I -S -B -X utf8 -c \"{loader}\" '{pinned_launcher}'; "
               '"R56 V903 publication exit=$LASTEXITCODE"\n```\n').encode("utf-8")
    artifacts = {name: save(HERE / name, raw) for name, raw in {"plan.json": plan, **scripts, "SITE_COMMAND.md": command}.items()}
    launcher_reads = (len(launcher) + 1 + 106329 + len(publisher) + 1 + len(plan) + 1 + 2 * 32769 + 262145)
    assert launcher_reads < 524288
    prebudget = len(plan) + 1 + 187149 + len(publisher) + 1 + 512
    bound = {"scope": "Launcher plus publisher; named maxima and inherited SDK caps, no formal claim.",
             "package_state": "AWAITING_ORDINARY_PREFLIGHT", "console": console, "payload_bytes": payload,
             "launcher_named_file_and_pipe_read_bound_bytes": launcher_reads,
             "launcher_read_reserve_bytes": 524288, "launcher_calls_reserved": 256, "launcher_write_reserve_bytes": 262144,
             "publisher_prebudget_calls": 11, "publisher_prebudget_read_bound_bytes": prebudget,
             "publisher_effective_work_read_bytes": values["preparation_limits"]["R2_work_read_bytes"] - 524288 - prebudget,
             "publisher_effective_work_calls": values["preparation_limits"]["R2_work_calls"] - 256 - 11,
             "publisher_effective_write_bytes": values["preparation_limits"]["R6_write_bytes"] - 262144,
             "directory_creates": 1, "file_creates": 22, "new_launcher_processes": 1, "new_publisher_processes": 1,
             "formal_role_starts": 0, "artifacts": artifacts}
    save(HERE / "package_binding.json", json_bytes(bound))
    print(json.dumps({"files": len(files), "payload_bytes": payload, "launcher_named_reads": launcher_reads,
                      "publisher_prebudget_read": prebudget, "publication_starts": 0}))


if __name__ == "__main__":
    build()
