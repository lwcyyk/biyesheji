"""Check current physical objects for the observed R56 startup catalogue."""

import ast
from contextlib import ExitStack
import ctypes
from hashlib import sha256
import json
from pathlib import Path
from types import ModuleType


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
CATALOGUE = ROOT / "G2_V739_R56_CURRENT_ROLE_BOOTSTRAP_SOURCE_CENSUS_V1/census_read_floor.actual.json"
OWNERS = {"S-1-5-32-544", "S-1-5-18", "S-1-5-80-956008885-3418522649-1831038044-1853292631-2271478464"}
FIELDS = ("identity", "bytes", "sha256")


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def ref(path, data=None):
    data = path.read_bytes() if data is None else data
    return {"path": str(path), "bytes": len(data), "sha256": sha256(data).hexdigest()}


def pinned(row):
    data = Path(row["path"]).read_bytes()
    need(ref(Path(row["path"]), data) == row, "V885_PREDECESSOR_DIGEST")
    return data


def inputs():
    ledger = json.loads((ROOT / "G2_V871_PARTIAL_LEDGER_V1.json").read_bytes())
    need(ledger["state"] == "COMMITTED", "V885_V871_LEDGER")
    source_window = json.loads(pinned(ledger["acceptance"]))["R56"]["ordinary_source_window"]
    actual = json.loads(pinned(source_window))
    need(actual["state"] == "PASS_SELECTED_R56_30_SOURCE_SAME_WINDOW_READONLY", "V885_V871_WINDOW")
    census_ref = {"path": str(CATALOGUE), "bytes": 63307,
                  "sha256": "c3a90f3fbafc33efda6f01000ae02f43d0033aedacfedb12eeda31e21ee785bf"}
    census = json.loads(pinned(census_ref))
    bases = census["sources"]
    predecessor_rows = [row for key, row in bases.items() if "g2_r56_direct_source_v619" not in key]
    roster = {row["path"].casefold(): row for row in predecessor_rows}
    replaced = len(bases) - len(roster)
    for row in actual["files"]:
        key = row["path"].casefold()
        need(key not in roster or all(row[field] == roster[key][field] for field in FIELDS), "V885_V871_OBJECT_CONFLICT")
        roster[key] = row
    root_source = next(row for row in actual["files"] if Path(row["path"]).name == "root_provider.py")
    source = Path(root_source["path"]).read_bytes()
    need(sha256(source).hexdigest() == root_source["sha256"], "V885_ROOT_SOURCE")
    module = ast.parse(source)
    selected = next(ast.literal_eval(node.value) for node in module.body if isinstance(node, ast.Assign)
                    and any(isinstance(key, ast.Name) and key.id == "_EXACT_TWO_LINK_IMAGE" for key in node.targets))
    key = selected["path"].casefold()
    need(key not in roster or all(selected[field] == roster[key][field] for field in FIELDS), "V885_EXACT_IMAGE_CONFLICT")
    roster[key] = roster.get(key, {}) | selected
    return roster, selected, {"V739": census_ref, "V871": source_window, "V776_ROOT": root_source,
                               "old_code_paths_replaced": replaced}


def api_for_reading():
    path = ROOT / "G2_V542_NATIVE_FOUR_OBJECT_PUBLICATION_V1/prepare_protected.py"
    raw = path.read_bytes()
    need(len(raw) == 15435 and sha256(raw).hexdigest() == "bb1d944a4eef297f3c5b3410d5457cd712da7ebc5cbc04a7ba4154d8d75166df",
         "V885_PINNED_SDK_ENTRY")
    support = ModuleType("_g2_v885_r56_source_readonly")
    support.__file__ = str(path)
    exec(compile(raw, str(path), "exec", dont_inherit=True), support.__dict__)
    sdk, _ = support.sdk_api()
    limits = sdk.default_limits()
    limits["R2"].update(work_calls=6000, work_read_bytes=64 * 1024 * 1024)
    limits["R3"]["handles"] = 192
    return support, sdk, sdk.Win32(sdk.new_budget(limits))


def links(sdk, api, original):
    info = sdk.FileStandardInfo()
    api.budget.charge("v885_actual_file_links", read=ctypes.sizeof(info))
    api.win(api.GetFileInformationByHandleEx(original.value, 1, ctypes.byref(info), ctypes.sizeof(info)), "file link count")
    return info.links


def main():
    sources, special, basis = inputs()
    support, sdk, api = api_for_reading()
    result = {"schema": "g2-v885-current-r56-source-window/1", "state": "UNKNOWN_NO_RETRY", "basis": basis,
              "formal_native_starts": 0, "formal_R56_starts": 0, "protected_writes": 0}
    verified, originals, outside_link_policy = [], [], []
    body_requests = 0
    pending = None
    try:
        with support.ordinary_actor(sdk, api) as (actor, ordinary), ExitStack() as held:
            result["actor"] = actor
            parents = {}
            for row in sources.values():
                path = Path(row["path"])
                pending = str(path)
                if path.parent not in parents:
                    h = held.enter_context(api.open(path.parent, 0x120081, directory=True, share=3))
                    facts = api.identity(h, path.parent, directory=True)
                    descriptor = api.descriptor(h)
                    mask = api.allowed_mask(descriptor["raw"], ordinary)
                    need(descriptor["owner"] in OWNERS and not mask & 0xD0156, "V885_PARENT_ACCESS")
                    parents[path.parent] = (h, facts)
                h = held.enter_context(api.open(path, 0x80020080, share=1))
                facts = api.identity(h, path, require_unique_link=False)
                need(facts["identity"] == row["identity"] and facts["bytes"] == row["bytes"], "V885_FILE_ID_LENGTH")
                count = links(sdk, api, h)
                descriptor = api.descriptor(h)
                mask = api.allowed_mask(descriptor["raw"], ordinary)
                need(descriptor["owner"] in OWNERS and not mask & 0xD0156, "V885_OBJECT_ACCESS")
                if "descriptor_sha256" in row:
                    need(descriptor["sha256"] == row["descriptor_sha256"] and mask == row["ordinary_maximum"],
                         "V885_PREBOUND_ACCESS")
                if str(path).casefold() == special["path"].casefold():
                    need(count == special["links"], "V885_APPHELP_TWO_LINK_SHAPE")
                elif count != 1:
                    outside_link_policy.append({"path": str(path), "identity": facts["identity"], "links": count})
                digest, remaining = sha256(), facts["bytes"]
                while remaining:
                    width = min(remaining, 65536)
                    part = api.read(h, width)
                    body_requests += width
                    need(len(part) == width, "V885_SHORT_SOURCE_READ")
                    digest.update(part)
                    remaining -= width
                need(api.read(h, 1) == b"" and digest.hexdigest() == row["sha256"], "V885_SOURCE_EOF_SHA")
                body_requests += 1
                api.source_end_identity(h, facts)
                originals.append((h, facts, count))
                verified.append({"path": str(path), **facts, "sha256": row["sha256"], "links": count, "EOF": True})
            pending = None
            need(len(originals) == len(sources) and all(not h.closed for h, _, _ in originals), "V885_SAME_WINDOW")
            for h, facts, count in originals:
                api.source_end_identity(h, facts)
                need(links(sdk, api, h) == count, "V885_LINK_SHAPE_CHANGED")
            for path, (h, facts) in parents.items():
                need(api.identity(h, path, directory=True) == facts, "V885_PARENT_CHANGED")
            result["window_live_handles"] = api.budget.live_handles
        need(api.budget.live_handles == 0 and not api.budget.retained, "V885_CLOSURE")
        result["state"] = "PASS_CURRENT_PHYSICAL_CATALOGUE_WITH_LINK_GAP" if outside_link_policy else "PASS_CURRENT_PHYSICAL_CATALOGUE"
    except (ValueError, OSError) as error:
        result.update(issue=str(error)[:240], pending=pending)
    result.update(rows=verified, simultaneous_sources=len(verified), actual_selected_body_and_EOF_requests=body_requests,
                  outside_link_policy=outside_link_policy, meter=api.budget.snapshot(), expected_sources=len(sources),
                  limit="File-window evidence only. V739 runtime census includes earlier prefixes; this does not prove any newly launched formal ROOT image catalogue.")
    with (HERE / "rebased_r56_custody.actual.json").open("x", encoding="utf-8", newline="\n") as out:
        json.dump(result, out, ensure_ascii=False, indent=2)
        out.write("\n")
    print(json.dumps({k: v for k, v in result.items() if k in ("state", "issue", "pending", "simultaneous_sources",
                   "actual_selected_body_and_EOF_requests", "outside_link_policy", "meter", "expected_sources")}, ensure_ascii=False))
    return 0 if result["state"].startswith("PASS_") else 2


if __name__ == "__main__":
    raise SystemExit(main())
