"""Rebind the V740 original-handle image probe to the selected V776 prefixes."""

from contextlib import ExitStack
from hashlib import sha256
import json
import os
from pathlib import Path
from threading import Event


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
V739 = ROOT / "G2_V739_R56_CURRENT_ROLE_BOOTSTRAP_SOURCE_CENSUS_V1"
V740 = ROOT / "G2_V740_R56_SHARED_LIVE_IMAGE_CUSTODY_V1"


def digest(data):
    return sha256(data).hexdigest()


def read(path, pin):
    body = path.read_bytes()
    assert digest(body) == pin, path
    return body


def reference(path, body=None):
    body = path.read_bytes() if body is None else body
    return {"path": str(path), "bytes": len(body), "sha256": digest(body)}


def exact(row):
    path = Path(row["path"])
    data = read(path, row["sha256"])
    assert len(data) == row["bytes"]
    return data


def save(path, data):
    with path.open("x", encoding="utf-8", newline="\n") as record:
        json.dump(data, record, ensure_ascii=False, indent=2)
        record.write("\n")
        record.flush()
        os.fsync(record.fileno())


def load(path, raw, fixed=None):
    env = {"__file__": str(path), "__name__": "_g2_v886_selected_fixture"}
    env.update(fixed or {})
    exec(compile(raw, str(path), "exec", dont_inherit=True), env)
    return env


def prepare():
    prev = ROOT / "G2_V885_PARTIAL_LEDGER_V1.json"
    raw = read(prev, "77e70108b4ce998cfd89c4a801eac3dd020013eb3520574039efad4d382e91bf")
    authority = json.loads(raw)
    actual = json.loads(exact(authority["acceptance"]))["R56"]
    v885 = json.loads(exact(actual["actual"]))
    assert v885["state"] == "PASS_CURRENT_PHYSICAL_CATALOGUE_WITH_LINK_GAP"
    historical = json.loads(read(V740 / "shared_image_custody.actual.json",
                    "2b424c47b4b533ac543c0f9a635bd4ee0f08209207ef150d3c5f5f33d5a7f659"))
    current = {row["path"].casefold(): row for row in v885["rows"]}
    current_by_files = {Path(row["path"]).name: row for row in v885["rows"]}
    fields = ("path", "bytes", "sha256", "identity")
    sources = []
    for row in historical["holders"]:
        path = Path(row["path"])
        if path.name == "g2_platform_abi.cp312-win_amd64.pyd":
            chosen = current_by_files[path.name]
            assert Path(chosen["path"]).parent.name == "G2_R56_DIRECT_SOURCE_V776"
        else:
            chosen = current[row["path"].casefold()]
            assert all(chosen[key] == row[key] for key in fields[1:])
        sources.append({k: chosen[k] for k in fields})
    assert len(sources) == 17 and {r["identity"] for r in v885["outside_link_policy"]} <= {r["identity"] for r in sources}
    loader = current_by_files["direct_loader.py"]
    interpreter = current_by_files["python.exe"]
    assert Path(loader["path"]).parent.name == "G2_R56_DIRECT_SOURCE_V776"
    exact(interpreter)
    raw_loader = exact(loader)
    assert b"_QUALIFIED_LOADER_READY = False" in raw_loader
    return authority["acceptance"], sources, loader, interpreter


def main():
    basis, expected, loader, interpreter = prepare()
    prefix = V739 / "observe_role_prefix.py"
    snapshot = load(prefix, read(prefix, "c06ab14fb2bc6c7e2cf3b006b07aa343f4cb510d4e4f24376156d9f0f7cdfdba"))
    snapshot.update(PYTHON=Path(interpreter["path"]), LOADER=Path(loader["path"]), LOADER_BYTES=loader["bytes"],
                    LOADER_SHA=loader["sha256"])
    engine = V740 / "check_shared_image_custody.py"
    helper = read(engine, "a7ad16614a70e755f96764a739521210d8cdb6fb7ed5695ca34acabe3316f92c").decode()
    consumer = V740 / "held_image_consumer.py"
    verified_consumer = read(consumer, "6f100e13acede1446f735fad510270344037ac9283126affeda4dd51e0cf4c3a").decode()
    previous = '(HERE / "held_image_consumer.py").read_text(encoding="utf-8")'
    assert helper.count(previous) == 1
    helper = helper.replace(previous, "VERIFIED_CONSUMER")
    start = '                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)\n'
    close = '    p._handle.Close()\n'
    assert helper.count(start) == helper.count(close) == 1
    helper = helper.replace(start, start + "        ORIGINALS[role] = p\n")
    helper = helper.replace(close, close + "    del ORIGINALS[role]\n")
    processes = {}
    shim = load(engine, helper.encode(), {"VERIFIED_CONSUMER": verified_consumer, "ORIGINALS": processes})
    script = shim["child_prefix"](snapshot["PREFIX"])
    compile(script, "<v886-prefix-ordinary>", "exec", dont_inherit=True)
    save(HERE / "fixture.intent.json", {"scope":"One group of at most four ordinary current V776 prefixes",
         "basis":basis,"loader":loader,"interpreter":interpreter,"offered_source_inputs":expected,
         "formal_R56_starts":0,"automatic_retries":0})

    observations, holders = [], []
    first_issue = None
    with ExitStack() as handles:
        originals, raw_handles, offered = [], {}, []
        try:
            for row in expected:
                fd, raw = shim["original_source"](handles, row["path"])
                found, meter = shim["check_body"](fd, raw, row)
                holders.append({"path":row["path"], **found, "initial_EOF": True, "meter":meter})
                raw_handles[row["identity"]] = raw
                offered.append(row)
                originals.append((fd, raw, row))
            assert len(raw_handles) == 17
            for role in ("ROOT","H","L","W"):
                result = shim["run_role"](snapshot,role,script,offered,raw_handles,None)
                observations.append(result)
                save(HERE / f"{role}.actual.json", result)
                if result["state"] != "PASS_SHARED_PREFIX_IMAGES_ONLY":
                    first_issue = result.get("issue", "PREFIX_NOT_QUALIFIED")
                    break
            for fd, raw, row in originals:
                assert os.fstat(fd).st_size == row["bytes"] and shim["file_id"](raw) == row["identity"]
        except Exception as error:
            first_issue = type(error).__name__ + ":" + str(error)[:230]
        if processes:
            save(HERE / "fixture.custody.actual.json", {"state":"UNKNOWN_ORIGINALS_RETAINED_NO_RETRY",
                 "issue":first_issue,"processes":{role:p.pid for role,p in processes.items()}})
            Event().wait()
    result = {"schema":"g2-v886-v776-shared-image-window/1",
              "state":"PASS_CURRENT_17_SHARED_IMAGE_FOUR_PREFIXES" if first_issue is None and len(observations)==4 else "UNKNOWN_NO_RETRY",
              "issue":first_issue,"source_originals_closed":True,"holders":holders,"roles":observations,
              "holder_body_and_EOF_requested":sum(row["meter"]["body_and_EOF_requested"] for row in holders),
              "protected_writes":0,"formal_R56_starts":0,"formal_native_starts":0,"ordinary_fixture_remaining":0,
              "automatic_retries":0}
    save(HERE / "fixture.actual.json", result)
    print(json.dumps({"state":result["state"],"issue":first_issue,"completed_role_receipts":len(observations),
                       "holder_body_and_EOF_requested":result["holder_body_and_EOF_requested"]}))
    return 0 if result["state"].startswith("PASS_") else 2


if __name__ == "__main__":
    raise SystemExit(main())
