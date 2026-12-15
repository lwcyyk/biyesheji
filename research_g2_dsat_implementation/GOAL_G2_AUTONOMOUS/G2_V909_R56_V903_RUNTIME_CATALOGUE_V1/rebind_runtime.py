"""Bind the existing R56 source catalogue to the published V903 originals."""

import ast
from contextlib import ExitStack
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
CODE = Path(r"D:\G2-CC02-FormalHostCode-V1")
OLD, NEW = CODE / "G2_R56_DIRECT_SOURCE_V776", CODE / "G2_R56_DIRECT_SOURCE_V903"
SOURCES = ("identity", "bytes", "sha256")
ANCHORS = {
    "V885": ("G2_V885_R56_REBASED_BOOTSTRAP_SOURCE_WINDOW_V1/rebased_r56_custody.actual.json",
             "2fcbba428f20f59ff2683c71fa43f07746aff7c4dfa797000c4a3dacdfb9caee"),
    "V886": ("G2_V886_R56_V776_SHARED_IMAGE_WINDOW_V1/fixture.actual.json",
             "f970c14e5a06e70a9469499cdb14da4c878cbf2f2a0e2b6b6678684c2fc44592"),
    "V887": ("G2_V887_R56_CURRENT_PREFIX_R2_PARTITION_V1/r56_current_prefix_r2.actual.json",
             "6defd82c6fd1b8f9891b673a7bb8ed68e54423dabe96adf624f2535e05421a8d"),
    "V825": ("G2_V825_R56_CHAIN_ISSUER_ABI_REBIND_V1/nested_chain.actual.json",
             "e6e8afc44c7ea76e98ddebd4b961924bf7a167a382f1906abe50b71dfee0be11"),
    "V908": ("G2_V908_PARTIAL_ACCEPTANCE_V1.json",
             "b0b87d576eb295b6703991adcc5d467617e53629d01b8a58e5890836a1d84fd9"),
}


def need(ok, issue):
    if not ok:
        raise ValueError(issue)


def pin(path, expected):
    with path.open("rb", buffering=0) as stream:
        raw = stream.read(262145)
    need(len(raw) <= 262144 and sha256(raw).hexdigest() == expected, "V909_INPUT_SHA:" + path.name)
    return raw, {"path": str(path), "bytes": len(raw), "sha256": expected}


def key(row):
    return row["path"].casefold()


def partition(data):
    old = {key(row): row for row in data["V885"]["rows"]}
    published = data["V908"]["r56"]
    need(len(old) == 106 and published["published_file_count"] == 22
         and not published["formal_loader_enabled"], "V909_SOURCE_SCOPE")
    local = {Path(row["path"]).name: row for row in old.values() if Path(row["path"]).parent == OLD}
    rebound = {Path(row["path"]).name: row for row in published["readback_original_files"]}
    need(len(local) == len(rebound) == 22 and local.keys() == rebound.keys(), "V909_CODE_CATALOGUE_SHAPE")
    changes = {}
    translation = {}
    for leaf, earlier in local.items():
        current = rebound[leaf]
        need(Path(current["path"]).parent == NEW and current["protected"] and current["EOF"]
             and earlier["identity"] != current["identity"], "V909_PHYSICAL_CODE_REBIND")
        changes[leaf] = {"old": {field: earlier[field] for field in ("path", *SOURCES)},
                         "current": {field: current[field] for field in ("path", *SOURCES)}}
        translation[key(earlier)] = current
    roster = {key(translation.get(name, row)): translation.get(name, row) for name, row in old.items()}
    need(len(roster) == len({row["identity"] for row in roster.values()}) == 106, "V909_CATALOGUE_ALIAS")

    previous_shared = {key(row): row for row in data["V886"]["holders"]}
    need(previous_shared.keys() & translation.keys() == {str(OLD / "g2_platform_abi.cp312-win_amd64.pyd").casefold()},
         "V909_SHARED_REBIND_SCOPE")
    for name, row in previous_shared.items():
        need(all(old[name][field] == row[field] for field in SOURCES), "V909_EARLIER_SHARED_IDENTITY")
        if name in translation:
            need(all(translation[name][field] == row[field] for field in ("bytes", "sha256")),
                 "V909_REBOUND_ABI_BYTE_DRIFT")
    shared = {key(translation.get(name, row)): translation.get(name, row) for name, row in previous_shared.items()}
    t01 = {key(row): row for row in data["V825"]["W_component"]["T01_holder"]}
    nt_links = {key(row): row for row in data["V885"]["outside_link_policy"]}
    need(len(shared) == 17 and len(t01) == 6 and not (shared.keys() & t01.keys())
         and len(nt_links) == 12 and nt_links.keys() <= shared.keys(), "V909_SPECIAL_HOLDER_SCOPES")
    for originals in (shared, t01):
        need(all(all(roster[name][field] == row[field] for field in SOURCES)
                 for name, row in originals.items()), "V909_SPECIAL_HOLDER_IDENTITY")
    roles = {}
    for name, row in data["V887"]["role_breakdown"].items():
        proposed = [key(translation[path]) if path in translation else path for path in row["actual_files"]]
        need(len(set(proposed)) == len(proposed) == row["source_rows"]
             and set(proposed) <= roster.keys(), "V909_ROLE_LAYOUT")
        roles[name] = [roster[path]["path"] for path in proposed]
    return roster, changes, roles, shared, t01


def window(api, sdk, helper, support, roster, directory_ref):
    files, parents, linked = [], {}, []
    selected_code = {}
    requests = 0
    with support.ordinary_actor(sdk, api) as (actor, ordinary), ExitStack() as held:
        for row in roster.values():
            path = Path(row["path"])
            if path.parent not in parents:
                parent = held.enter_context(api.open(path.parent, 0x120081, directory=True, share=3))
                facts = api.identity(parent, path.parent, directory=True)
                descriptor = api.descriptor(parent)
                mask = api.allowed_mask(descriptor["raw"], ordinary)
                need(descriptor["owner"] in helper["OWNERS"] and not mask & 0xD0156, "V909_PARENT_ACCESS")
                if path.parent == NEW:
                    need(facts["identity"] == directory_ref["identity"] and descriptor["protected"]
                         and descriptor["sha256"] == directory_ref["descriptor_sha256"]
                         and mask == directory_ref["ordinary_maximum"], "V909_NEW_PARENT_IDENTITY")
                parents[path.parent] = parent, facts
            is_new = path.parent == NEW
            expected_links = 1 if is_new else row["links"]
            handle = held.enter_context(api.open(path, 0x80020080, share=1))
            facts = api.identity(handle, path, require_unique_link=expected_links == 1)
            need(facts["identity"] == row["identity"] and facts["bytes"] == row["bytes"], "V909_SOURCE_ID_SIZE")
            count = helper["links"](sdk, api, handle)
            need(count == expected_links, "V909_LINK_COUNT")
            if count != 1:
                linked.append(str(path))
            descriptor = api.descriptor(handle)
            mask = api.allowed_mask(descriptor["raw"], ordinary)
            need(descriptor["owner"] in helper["OWNERS"] and not mask & 0xD0156, "V909_SOURCE_ACCESS")
            if is_new:
                need(descriptor["owner"] == row["owner"] and descriptor["protected"]
                     and descriptor["sha256"] == row["descriptor_sha256"]
                     and mask == row["ordinary_maximum"], "V909_NEW_SOURCE_ACCESS")
            checksum, remaining = sha256(), facts["bytes"]
            parts = []
            while remaining:
                width = min(remaining, 65536)
                part = api.read(handle, width)
                need(len(part) == width, "V909_SOURCE_SHORT_READ")
                checksum.update(part)
                if path.parent == NEW and path.name in ("direct_loader.py", "root_provider.py"):
                    parts.append(part)
                remaining -= width
                requests += width
            need(api.read(handle, 1) == b"" and checksum.hexdigest() == row["sha256"], "V909_SOURCE_EOF_SHA")
            requests += 1
            api.source_end_identity(handle, facts)
            if parts:
                selected_code[path.name] = b"".join(parts)
            files.append((handle, {"path": str(path), **facts, "sha256": row["sha256"], "links": count,
                                   "descriptor_sha256": descriptor["sha256"], "owner": descriptor["owner"],
                                   "ordinary_maximum": mask, "EOF": True}))
        need(len(files) == 106 and all(not handle.closed for handle, _ in files), "V909_SAME_WINDOW")
        current = {key(row): row for _, row in files}
        need(len(selected_code) == 2 and len(linked) == 13, "V909_WINDOW_SHAPE")
        tree = ast.parse(selected_code["direct_loader.py"])
        assignments = {target.id: node.value for node in tree.body if isinstance(node, ast.Assign)
                       for target in node.targets if isinstance(target, ast.Name)}
        need(Path(ast.literal_eval(assignments["_ROOT"])) == NEW
             and ast.literal_eval(assignments["_QUALIFIED_LOADER_READY"]) is False, "V909_CLOSED_LOADER")
        specs = ast.literal_eval(assignments["_SPECS"])
        need(len(specs) == 21, "V909_LOADER_SOURCE_COUNT")
        for leaf, width, digest in specs.values():
            original = current[str(NEW / leaf).casefold()]
            need((original["bytes"], original["sha256"]) == (width, digest), "V909_LOADER_SPEC_DRIFT")
        root_tree = ast.parse(selected_code["root_provider.py"])
        exception = next(ast.literal_eval(node.value) for node in root_tree.body if isinstance(node, ast.Assign)
                         and any(isinstance(target, ast.Name) and target.id == "_EXACT_TWO_LINK_IMAGE"
                                 for target in node.targets))
        need(Path(exception["path"]).name.casefold() == "apphelp.dll" and exception["links"] == 2
             and all(current[key(exception)][field] == exception[field] for field in (*SOURCES, "links")),
             "V909_EXACT_TWO_LINK_IMAGE")
        for handle, row in files:
            api.source_end_identity(handle, row)
            need(helper["links"](sdk, api, handle) == row["links"], "V909_END_LINK_COUNT")
        for path, (handle, facts) in parents.items():
            need(api.identity(handle, path, directory=True) == facts, "V909_PARENT_DRIFT")
    meter = api.budget.snapshot()
    need(meter["live_handles"] == meter["write_requests"] == meter["process_starts"] == 0
         and not api.budget.retained, "V909_CLOSE_OR_WRITES")
    return actor, [row for _, row in files], linked, exception, requests, meter


def main():
    refs, data = {}, {}
    for label, (path, digest) in ANCHORS.items():
        raw, refs[label] = pin(BASE / path, digest)
        data[label] = json.loads(raw)
    source = BASE / "G2_V885_R56_REBASED_BOOTSTRAP_SOURCE_WINDOW_V1/check_rebased_bootstrap_sources.py"
    raw, refs["readonly_helper"] = pin(source, "21f566cfcf36b08ccb55b6cf969342690a4704166ec7b6e2f781412af90c82e7")
    helper = {"__file__": str(source), "__name__": "_v909_readonly_support"}
    exec(compile(raw, str(source), "exec", dont_inherit=True), helper)
    support, sdk, api = helper["api_for_reading"]()
    roster, changes, roles, shared, t01 = partition(data)
    actor, files, linked, exact_image, requests, meter = window(api, sdk, helper, support, roster,
                                                                data["V908"]["r56"]["directory"])
    shared_linked = [path for path in linked if path.casefold() != key(exact_image)]
    need({path.casefold() for path in shared_linked} == {key(row) for row in data["V885"]["outside_link_policy"]},
         "V909_SHARED_TWO_LINK_SCOPE")
    old_requests = data["V885"]["actual_selected_body_and_EOF_requests"]
    increment = sum(row["current"]["bytes"] - row["old"]["bytes"] for row in changes.values())
    need(requests == old_requests + increment == 24263516 and increment == 1425, "V909_BODY_ACCOUNT")
    report = {"schema": "g2-v909-r56-v903-runtime-catalogue/1", "state": "VERIFIED_READONLY_V903_RUNTIME_WINDOW_UNAPPROVED",
              "basis": refs, "source_rows": files, "source_changes": changes, "actor": actor,
              "proposed_shared_image_rows": [row["path"] for row in shared.values()],
              "shared_image_object_rebound": changes["g2_platform_abi.cp312-win_amd64.pyd"],
              "existing_T01_rows": [row["path"] for row in t01.values()],
              "two_links_pending_shared_proof": shared_linked, "exact_two_link_native_source": exact_image,
              "proposed_role_source_lists": roles,
              "body_and_EOF_read_requests": requests, "body_delta_from_V885": increment, "meter": meter,
              "formal_loader_enabled": False, "formal_R56_starts": 0, "formal_R2_credit": 0,
              "scope": "Same read-only current originals. Per-role lists are rebound projections, not observed live V903 role origins."}
    with (HERE / "runtime_catalogue.unapproved.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps({"state": report["state"], "sources": len(files), "rebound": len(changes),
                      "body_and_EOF": requests, "meter": meter}))


if __name__ == "__main__":
    main()
