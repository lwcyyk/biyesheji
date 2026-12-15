"""Bind the proven V905 publisher to the exact closed V912 source set."""

from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
PRIOR = BASE / "G2_V905_R56_V903_PROTECTED_PUBLICATION_HANDOFF_V1"
SOURCE = BASE / "G2_V912_R56_FINAL_RELEASE_SOURCE_JOIN_V1"
TARGET = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V912")
ASSEMBLY = "ebe0f671f8eda71c976753bd700ca08beb880384a7e16a654397d14625bde38b"
OLD_PLAN = "9dbfdd45d12a0767c946a5340759eec6061037c7342fdff105507b5da5b3bd55"
OLD_PUBLISH = "35d8d7f256fbf2df8869bd443bd13de36d4419419e9987229ba5b687e8a62fab"
OLD_LAUNCH = "6f8558185469aaaea41c4accc3da9ad41de9ec7f9f88ab13f8b99e5a68eab761"


def digest(raw):
    return sha256(raw).hexdigest()


def exact(path, checksum, limit):
    with path.open("rb", buffering=0) as f:
        raw = f.read(limit + 1)
    assert len(raw) <= limit and digest(raw) == checksum, path
    return raw


def ref(path, raw):
    return {"path": str(path), "bytes": len(raw), "sha256": digest(raw)}


def save(path, raw):
    with path.open("xb") as f:
        assert f.write(raw) == len(raw)
    return ref(path, raw)


def body(value):
    return (json.dumps(value, ensure_ascii=True, indent=2, sort_keys=True) + "\n").encode("ascii")


def replace(text, earlier, current, count=1):
    assert text.count(earlier) == count, earlier
    return text.replace(earlier, current)


def prepare():
    assert not TARGET.exists()
    source = SOURCE / "candidate_source_set.json"
    assembled = exact(source, ASSEMBLY, 16384)
    candidate = json.loads(assembled)
    assert candidate["state"] == "STAGED_CLOSED_SOURCE_SET_WITH_FINAL_RELEASE"
    assert candidate["formal_loader_enabled"] is False and candidate["formal_R56_starts"] == 0
    files = []
    for row in candidate["files"]:
        src, dst = Path(row["path"]), Path(row["future_path"])
        assert src.parent == SOURCE / "STAGED" and dst == TARGET / src.name
        assert len(exact(src, row["sha256"], row["bytes"])) == row["bytes"]
        files.append({"relative": src.name, "source": str(src), "target": str(dst),
                      "bytes": row["bytes"], "sha256": row["sha256"]})
    payload = sum(row["bytes"] for row in files)
    assert len(files) == len({row["relative"].casefold() for row in files}) == 22 and payload == 370391

    package_raw = exact(PRIOR / "package.frozen.json", "9bd3157b2bcb46968098a5a7af3b4304382499c46357b70a489b1bdb1933171f", 8192)
    old = json.loads(package_raw)
    assert old["console"] == {"pid":32396,"created":"134412566115140051",
                              "image":r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe"}
    values = json.loads(exact(PRIOR / "plan.json", OLD_PLAN, 16384))
    values.update(directories=[str(TARGET)], target_root=str(TARGET), payload_bytes=payload,
                  source_files=files, source_root=str(SOURCE / "STAGED"), previous_plan_sha256=OLD_PLAN,
                  source_candidate_manifest=ref(source,assembled))
    assert values["formal_source_read_cap"] is None and values["formal_native_starts"] == values["credential_reads"] == 0
    plan = body(values)
    assert len(plan) <= 16384

    publisher = exact(PRIOR / "publish.py", OLD_PUBLISH, 16384).decode()
    publisher = replace(publisher, "G2_R56_DIRECT_SOURCE_V903", TARGET.name)
    publisher = replace(publisher, "11064", str(len(plan)))
    publisher = replace(publisher, OLD_PLAN, digest(plan))
    publisher = replace(publisher, "368693", str(payload), 2).encode()
    assert len(publisher) == 12061
    launch = exact(PRIOR / "launch_from_existing_console.py", OLD_LAUNCH, 16384).decode()
    launch = replace(launch, "G2_R56_DIRECT_SOURCE_V903", TARGET.name)
    launch = replace(launch, "R56 V903 preparation", "R56 V912 preparation")
    launch = replace(launch, "11064", str(len(plan)))
    launch = replace(launch, "368693", str(payload))
    launch = replace(launch, OLD_PLAN, digest(plan))
    launch = replace(launch, OLD_PUBLISH, digest(publisher)).replace("V905_", "V913_").encode()
    assert len(launch) == 13559
    readback = exact(PRIOR / "independent_readback.py", "cb9ef910d9bb6763294e3dce30c1a8a01bed2fc9f96a11092d92217459150000", 16384).decode()
    readback = replace(readback, "G2_R56_DIRECT_SOURCE_V903", TARGET.name)
    readback = replace(readback, '"V903"', '"V912"')
    readback = replace(readback, "368693", str(payload))
    readback = replace(readback, OLD_PLAN, digest(plan)).replace("V905_", "V913_").encode()
    preflight = exact(PRIOR / "check_preflight.py", "e43318310cab4187003f2f19698485bfa7a80887addf78ca3260415169dd38d4", 8192).decode()
    preflight = preflight.replace("V905", "V913").replace("V903", "V912").replace("368693", str(payload)).encode()

    scripts = {"publish.py":publisher,"launch_from_existing_console.py":launch,"independent_readback.py":readback,
               "check_preflight.py":preflight}
    for name, raw in scripts.items():
        compile(raw,str(HERE / name),"exec",dont_inherit=True)
    command = exact(PRIOR / "SITE_COMMAND.md", "380e9e58917e92b2b1e1ae500bc14f8a98197c525e9166b146e60d24db5e7d35", 2048).decode()
    command = replace(command, PRIOR.name, HERE.name)
    command = replace(command, OLD_LAUNCH, digest(launch))
    command = command.replace("V905", "V913").replace("V903", "V912").encode()
    assert str(HERE / "launch_from_existing_console.py") in command.decode() and b"32396" in command

    launcher_reads = len(launch) + 1 + 106329 + len(publisher) + 1 + len(plan) + 1 + 2 * 32769 + 262145
    assert launcher_reads < 524288
    publisher_prebudget_reads = len(plan) + 1 + 187149 + len(publisher) + 1 + 512
    artifacts = {name: save(HERE / name, raw) for name,raw in {"plan.json":plan, **scripts, "SITE_COMMAND.md":command}.items()}
    joint = {"package_state":"AWAITING_ORDINARY_PREFLIGHT","console":old["console"],"payload_bytes":payload,
             "artifacts":artifacts,"directory_creates":1,"file_creates":22,"formal_role_starts":0,
             "launcher_named_file_and_pipe_read_bound_bytes":launcher_reads,"launcher_read_reserve_bytes":524288,
             "launcher_calls_reserved":256,"launcher_write_reserve_bytes":262144,
             "publisher_effective_work_calls":values["preparation_limits"]["R2_work_calls"] - 267,
             "publisher_effective_work_read_bytes":values["preparation_limits"]["R2_work_read_bytes"] - 524288 - publisher_prebudget_reads,
             "publisher_effective_write_bytes":values["preparation_limits"]["R6_write_bytes"] - 262144}
    save(HERE / "package_binding.json", body(joint))
    print(json.dumps({"files": len(files), "payload_bytes": payload, "launcher_named_reads": launcher_reads,
                      "publication_starts": 0}))


if __name__ == "__main__":
    prepare()
