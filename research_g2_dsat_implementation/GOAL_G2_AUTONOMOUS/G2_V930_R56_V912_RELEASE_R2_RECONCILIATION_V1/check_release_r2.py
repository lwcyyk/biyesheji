"""Reprice the V912 source overlay and index named final-release charges."""

import ast
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
ROLES = ("ROOT", "H", "L", "W")
PREFIX = "G2_R56_DIRECT_SOURCE_V903"
OLD = "G2_V903_R56_ROOT_RUNTIME_PIN_REUSE_V1/candidate_source_set.json"
NEW = "G2_V912_R56_FINAL_RELEASE_SOURCE_JOIN_V1/candidate_source_set.json"
SOURCES = {
    OLD:"8f1aec905029b2cabef18e258c491e509cbef39b21f352a22a0490bf1443810c",
    NEW:"ebe0f671f8eda71c976753bd700ca08beb880384a7e16a654397d14625bde38b",
    "G2_V909_R56_V903_RUNTIME_CATALOGUE_V1/runtime_catalogue.unapproved.json":
        "ea266d21bac5040f05a798d923844a8d9da4b8bc4fceb22d88310404dccc641b",
    "G2_V910_R56_V903_R2_SCENARIO_V1/r2_scenario.unapproved.json":
        "c05cbd6c74b64937d4485364c6dc358680576451a01fc8b2562ca869a516d775",
    "G2_V911_R56_V903_FOUR_PREFIX_CUSTODY_V1/fixture.actual.json":
        "a9d5f390ae92cf90f08d08909721f7cea8045c18f2f037ac02bc874f87693ab4",
    "G2_V912_R56_FINAL_RELEASE_SOURCE_JOIN_V1/final_release_controls.actual.json":
        "31fa4ecbac190a8918263b65246cc46cb658bbcf4813cf0caaeae86fb5d8bed3",
}


def pin(path, expected, size=None):
    raw = Path(path).read_bytes()
    assert size is None or len(raw) == size
    assert sha256(raw).hexdigest() == expected, path
    return raw, {"path":str(path),"bytes":len(raw),"sha256":expected}


def files(doc):
    result = {Path(row["path"]).name:row for row in doc["files"]}
    assert len(result) == len(doc["files"]) == 22
    assert doc["formal_loader_enabled"] is False and doc["formal_R56_starts"] == 0
    return result


def compact(doc):
    return json.dumps(doc,ensure_ascii=False,separators=(",",":")).encode()


def pinned_row(row):
    path = Path(row["path"])
    assert path.resolve(strict=True).is_relative_to(BASE)
    return pin(path,row["sha256"],row["bytes"])[0]


def loader_costs(body, manifest):
    fields = {key.id:node.value for node in ast.parse(body).body if isinstance(node,ast.Assign)
              for key in node.targets if isinstance(key,ast.Name)}
    specs = ast.literal_eval(fields["_SPECS"])
    roles = ast.literal_eval(fields["_ROLE_SOURCE"])
    assert roles == {"ROOT":"ROOT","H":"H","L":"L","W":"L"}
    for name, width, checksum in specs.values():
        assert (manifest[name]["bytes"],manifest[name]["sha256"]) == (width,checksum)
    common = set(specs) - set(roles.values())
    assert len(common) == 18
    return {role:len(body)+1+sum(specs[key][1]+1 for key in common|{tag}) for role,tag in roles.items()}


def release_models(new):
    row = new["dual_origin_grant.py"]
    ns = {"__file__":row["path"],"__name__":"_v930_metered_read_model"}
    exec(compile(pinned_row(row),row["path"],"exec",dont_inherit=True),ns)
    grant = ns["GrantReader"]

    def exercise(available, *, short=False, mismatched_peer=False):
        identity = 1701
        created = 12001
        widths = iter(available)
        reader = object.__new__(grant)
        reader.state = "AUTHENTICATED_OFFER_BYTES_READY"
        reader.final_release_state = "CREATED"
        reader.offer_reader,reader.grant_reader,reader.parent_original,reader.issuer_original = 2,3,4,5
        reader.issuer_birth = {"pid":identity,"created":str(created)}
        reader.deadline = ns["time"].monotonic() + 2.0
        reader.polls_left = 12
        reader.data_requested = 0
        events = []

        def reserve(operation, width):
            events.append((operation,width))
            return True

        def call(operation, *args, read=0):
            reader.charge(operation,read)
            if operation == "GetFileType":
                return 3
            if operation == "NtQueryObjectBasic56":
                access = ns["PIPE_READ_ACCESS"] if args[0] == 6 else ns["PROCESS_QUERY_WAIT"]
                args[1][4:8] = access.to_bytes(4,"little")
                return 0
            if operation == "GetNamedPipeServerProcessId":
                args[1][:] = (identity + int(mismatched_peer)).to_bytes(4,"little")
                return 1
            if operation == "GetProcessId":
                return identity
            if operation == "GetProcessTimes":
                args[1][:] = created.to_bytes(8,"little")
                return 1
            if operation == "WaitForSingleObject":
                return 258
            if operation == "PeekNamedPipe":
                args[4][:] = next(widths).to_bytes(4,"little")
                return 1
            raise AssertionError(operation)

        reader.call = call
        reader.reserve = reserve
        reader.read_pipe = lambda _handle,width:(b"x"*(width-int(short)),0)
        issue = None
        try:
            result = reader.receive_final_release(6,12)
            assert result == b"x"*12 and not short and not mismatched_peer
        except Exception as error:
            issue = str(error)
            assert short or mismatched_peer, issue
        return {"calls":len(events),"read_requests":sum(width for _,width in events),
                "body_read_requests":reader.data_requested,"issue":issue,
                "peeks":sum(name=="PeekNamedPipe" for name,_ in events),"state":reader.final_release_state}

    cases = {"ready":exercise([12]),"split_after_empty":exercise([0,5,7]),
             "first_short_read":exercise([12],short=True),"wrong_sender":exercise([],mismatched_peer=True)}
    assert (cases["ready"]["calls"],cases["ready"]["read_requests"]) == (16,320)
    assert (cases["split_after_empty"]["calls"],cases["split_after_empty"]["read_requests"]) == (19,328)
    assert cases["first_short_read"]["issue"] == "R56_GRANT_FRAME_SHORT" and cases["first_short_read"]["read_requests"] == 168
    assert cases["wrong_sender"]["issue"] == "R56_GRANT_WRONG_PIPE_SERVER" and not cases["wrong_sender"]["body_read_requests"]
    assert "0 < maximum_polls <= 512" in ast.unparse(ast.parse(pinned_row(row)))
    return cases


def main():
    docs, refs = {}, {}
    for name, expected in SOURCES.items():
        raw, refs[name] = pin(BASE/name,expected)
        docs[name] = json.loads(raw)
    old,new = files(docs[OLD]),files(docs[NEW])
    assert old.keys() == new.keys()
    sizes = {name:new[name]["bytes"]-old[name]["bytes"] for name in old}
    changed = {name:delta for name,delta in sizes.items() if delta}
    assert changed == {"authenticated_serial_resolver.py":353,"dual_origin_grant.py":989,"shared_runtime_startup.py":356}
    assert all(new[name]["ancestor_sha256"] == old[name]["sha256"] for name in new)
    catalogue = next(value for name,value in docs.items() if "RUNTIME_CATALOGUE" in name)
    scenario = next(value for name,value in docs.items() if "R2_SCENARIO" in name)
    live_prefix = next(value for name,value in docs.items() if "FOUR_PREFIX_CUSTODY" in name)
    prior_gate = next(value for name,value in docs.items() if "final_release_controls" in name)
    assert set(prior_gate["staged_normal"]) == set(ROLES)
    table = {row["path"].casefold():row for row in catalogue["source_rows"]}
    old_paths = {row["future_path"].casefold():name for name,row in old.items()}
    replacements = {path:new[name] for path,name in old_paths.items()}
    shared = {path.casefold() for path in catalogue["proposed_shared_image_rows"]}
    assert len(table) == 106 and live_prefix["source_holders"] == 106 and len(shared) == 17
    assert all(table[path]["bytes"] == old[name]["bytes"] and table[path]["sha256"] == old[name]["sha256"]
               for path,name in old_paths.items())
    assert not ({old[name]["future_path"].casefold() for name in changed} & shared)
    holder_delta = sum(sizes[name] for path,name in old_paths.items() if path in table)

    def role_data(paths, *, updated):
        rows = []
        for raw in paths:
            path = raw.casefold()
            if updated and path in replacements:
                value = replacements[path]
                rows.append({"path":value["future_path"],"bytes":value["bytes"],"sha256":value["sha256"]})
            else:
                rows.append({key:table[path][key] for key in ("path","bytes","sha256")})
        return rows

    role_deltas, certificate_widths = {}, {}
    for role, paths in catalogue["proposed_role_source_lists"].items():
        local = [path for path in paths if path.casefold() not in shared]
        role_deltas[role] = sum(row["bytes"]+1 for row in role_data(local,updated=True)) - sum(
            row["bytes"]+1 for row in role_data(local,updated=False))
        field = "runtime_files" if role == "ROOT" else "files"
        previous = len(compact({field:role_data(paths,updated=False)}))
        revised = len(compact({field:role_data(paths,updated=True)}))
        assert previous == revised
        certificate_widths[role] = revised
    assert certificate_widths == {"ROOT":15162,"H":15478,"L":16467,"W":16467}

    previous_loader = loader_costs(pinned_row(old["direct_loader.py"]),old)
    current_loader = loader_costs(pinned_row(new["direct_loader.py"]),new)
    for role in ROLES:
        assert previous_loader[role] == live_prefix["roles"][role]["named_loader_charge"]["read_bytes"] + old["direct_loader.py"]["bytes"] + 1
    loader_delta = {role:current_loader[role]-previous_loader[role] for role in ROLES}
    assert holder_delta == 1698 and role_deltas == loader_delta == dict.fromkeys(ROLES,1698)
    src_delta = holder_delta + sum(role_deltas.values()) + sum(loader_delta.values())
    assert src_delta == 15282 and sizes["root_provider.py"] == 0
    cases = release_models(new)
    minimum_release = sum(cases["ready"]["read_requests"] for _ in ("H","L","W"))
    with_release = scenario["scenario_selected_with_reuse_and_live_W"] + src_delta + minimum_release
    ref = scenario["historical_32_MiB_reference"]
    assert (minimum_release,with_release,with_release-ref) == (960,33675330,120898)

    result = {"schema":"g2-v930-r56-v912-r2-conditional-reconciliation/1","state":"V912_SOURCE_AND_THREE_RELEASE_READER_CHARGES_RECONCILED",
              "sources":refs,"changed_file_bytes":changed,"holder_body_delta":holder_delta,"loader_delta_by_role":loader_delta,
              "nonshared_role_body_delta_by_role":role_deltas,"whole_body_delta":src_delta,
              "unchanged_compact_certificate_bytes":certificate_widths,"V903_prefix_read_requests_observed":sum(previous_loader.values()),
              "V912_prefix_read_requests_projected":sum(current_loader.values()),"ROOT_existing_body_reuse_bytes_unchanged":69082,
              "release_reader_models":cases,"role_release_scope":["H","L","W"],"ROOT_reply_endpoint_requests":None,
              "three_descendant_one_poll_minimum_read_requests":minimum_release,
              "successful_release_per_descendant_formula":"316 + 4 * polls; 14 + polls + read_calls",
              "first_failure_release_per_descendant_conservative_upper":{"read_requests":2364,"calls":538,
                  "conditions":"At most 512 remaining polls and at most 12 direct body requests; charges exclude the outer issuer and prior offer/grant reads."},
              "selected_scenario_with_source_delta_and_minimum_release":with_release,
              "historical_reference_bytes":ref,"conditional_difference_bytes":with_release-ref,
              "formal_R56_read_cap":None,"actual_formal_overrun":"UNKNOWN","formal_R56_starts":0,
              "new_role_starts":0,"protected_writes":0,
              "scope":"Staged V912 and disjoint slices of the V910 conditional scenario. V825 active W witness counted once. Actual ROOT callback cost, issuer side, later polls, all remaining first failures and formal execution remain pending."}
    out = HERE/"r2_release_scenario.unapproved.json"
    with out.open("x",encoding="utf-8",newline="\n") as stream:
        json.dump(result,stream,indent=2,ensure_ascii=False)
        stream.write("\n")
    print(json.dumps({name:result[name] for name in ("state","whole_body_delta","three_descendant_one_poll_minimum_read_requests",
                                                     "selected_scenario_with_source_delta_and_minimum_release","conditional_difference_bytes")}))


if __name__ == "__main__":
    main()
