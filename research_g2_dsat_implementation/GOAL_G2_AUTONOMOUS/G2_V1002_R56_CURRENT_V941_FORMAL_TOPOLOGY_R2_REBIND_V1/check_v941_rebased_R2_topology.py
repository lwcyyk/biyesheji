"""Rebase only the named terms of the frozen R56 V930 planning scenario."""

import ast
from hashlib import sha256
import json
import os
from pathlib import Path, PureWindowsPath
import re


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def load(relative, digest):
    path = ROOT / relative
    raw = path.read_bytes()
    assert sha256(raw).hexdigest() == digest, path
    return json.loads(raw), {"path": str(path), "bytes": len(raw), "sha256": digest}


def key(value):
    result, count = re.subn(r"\\g2_r56_direct_source_v[0-9]+\\", r"\\g2_r56_current_source\\", value.casefold())
    assert count <= 1
    return result


def keyed(rows):
    table = {key(row["path"]): row for row in rows}
    assert len(table) == len(rows)
    return table


old, old_ref = load("G2_V909_R56_V903_RUNTIME_CATALOGUE_V1/runtime_catalogue.unapproved.json",
                    "ea266d21bac5040f05a798d923844a8d9da4b8bc4fceb22d88310404dccc641b")
current, current_ref = load("G2_V942_R56_V941_CURRENT_RUNTIME_SOURCE_WINDOW_V1/runtime_catalogue.actual.json",
                    "45be4d407f1f352160b261eda6bb7d27a21628631e7b7ef6ab7ed02d05047f87")
prior, prior_ref = load("G2_V930_R56_V912_RELEASE_R2_RECONCILIATION_V1/r2_release_scenario.unapproved.json",
                    "dc21a21f72127f388d4a46bdde54989e53a6fccf403fec7b797de713e70cf193")
prior_published, prior_published_ref = load("G2_V935_R56_V912_CONSOLE_REBIND_V1/independent_readback.actual.json",
                    "3de8867da29f0b006288ecf9fb43cd97226b2fe087694431cef9f22c50387715")
new_published, new_published_ref = load("G2_V941_R56_CURRENT_APPHELP_PUBLICATION_V1/independent_readback.actual.json",
                    "530a9784806b03dc5a34594c85f7ade0cef6453cd629c9039271969c1deddf03")
archive_old, archive_old_ref = load("G2_V889_R56_SINGLE_READ_OUTPUT_INVENTORY_V1/single_read_archive.actual.json",
                    "6d596a647592f09fd301c15097d77f9a21ad22c9cf737875c9d7f8c320c1ace9")
archive_new, archive_new_ref = load("G2_V949_R56_V947_READ_ATTRIBUTION_UNAPPROVED_V1/read_attribution.unapproved.json",
                    "a79155c4d4ab315474e9d506dc3e1411aa0bf92336f2d02295d48858abdb671f")
readback, readback_ref = load("G2_V975_R56_V947_GRANT_AND_BIDIRECTIONAL_R2_RECONCILIATION_V1/grant_and_control_R2.actual.json",
                    "4d151a9d82ad9feb99bb5f1993c0fdc6e4d4912ba39b316e1d731524489aeb3b")
first_failure, failure_ref = load("G2_V1000_R56_V941_LIVE_PARTIAL_RELEASE_CUSTODY_V1/fixture.actual.json",
                    "277f814852ec39f608c3f195b76c6d4c2875ef686a14d3efdca0a05db3a6533f")

base = keyed(old["source_rows"])
now = keyed(current["source_rows"])
protected_v912 = keyed(prior_published["objects"]["files"])
protected_v941 = keyed(new_published["objects"]["files"])
assert len(base) == len(now) == 106 and set(base) == set(now)
assert len(protected_v912) == len(protected_v941) == 22 and set(protected_v912) == set(protected_v941)
assert set(protected_v912) <= set(base)
for name, row in protected_v941.items():
    assert all(row[k] == now[name][k] for k in ("path", "bytes", "sha256", "identity"))
v912 = {**base, **protected_v912}
assert len(v912) == 106
roles = ("ROOT", "H", "L", "W")
profiles = {role: [key(path) for path in current["proposed_role_source_lists"][role]] for role in roles}
for role, listing in profiles.items():
    old_names = [key(path) for path in old["proposed_role_source_lists"][role]]
    assert listing == old_names and len(listing) == len(set(listing))
shared = {key(path) for path in current["proposed_shared_image_rows"]}
assert shared == {key(path) for path in old["proposed_shared_image_rows"]} and len(shared) == 17


def compact_certificate(table, role):
    rows = [{field: table[name][field] for field in ("path", "bytes", "sha256")} for name in profiles[role]]
    return len(json.dumps({"runtime_files" if role == "ROOT" else "files": rows},
                          ensure_ascii=False, separators=(",", ":")).encode("utf-8"))


def local_bodies(table, role):
    return sum(table[name]["bytes"] + 1 for name in profiles[role] if name not in shared)


def loader(table, published):
    file, = (row for row in published.values() if PureWindowsPath(row["path"]).name == "direct_loader.py")
    raw = Path(file["path"]).read_bytes()
    assert len(raw) == file["bytes"] and sha256(raw).hexdigest() == file["sha256"]
    named = {name.id: stmt.value for stmt in ast.parse(raw).body
             if isinstance(stmt, ast.Assign) for name in stmt.targets if isinstance(name, ast.Name)}
    specs = ast.literal_eval(named["_SPECS"])
    chosen = ast.literal_eval(named["_ROLE_SOURCE"])
    anchor = PureWindowsPath(file["path"]).parent
    for leaf, size, digest in specs.values():
        item = table[key(str(anchor / leaf))]
        assert (item["bytes"], item["sha256"]) == (size, digest)
    common = len(raw) + 1 + sum(specs[name][1] + 1 for name in specs.keys() - set(chosen.values()))
    assert chosen == {"ROOT": "ROOT", "H": "H", "L": "L", "W": "L"}
    return {role: common + specs[value][1] + 1 for role, value in chosen.items()}


prior_holder = sum(item["bytes"]+1 for item in v912.values())
current_holder = sum(item["bytes"]+1 for item in now.values())
assert prior_holder == old["body_and_EOF_read_requests"] + prior["holder_body_delta"]
assert current_holder == current["body_and_EOF_read_requests"]
local_changes = {role: local_bodies(now, role) - local_bodies(v912, role) for role in roles}
prior_certificate = {role: compact_certificate(v912, role) for role in roles}
current_certificate = {role: compact_certificate(now, role) for role in roles}
assert prior_certificate == prior["unchanged_compact_certificate_bytes"]
prior_loader, current_loader = loader(v912, protected_v912), loader(now, protected_v941)
root_key, = (name for name in now if name.endswith("\\g2_r56_current_source\\root_provider.py"))
assert v912[root_key]["bytes"] == now[root_key]["bytes"]
archive_read = archive_new["archive"]["selected_one_body_plus_EOF_per_object_prospective_tariff_bytes"]
assert archive_new["archive"]["artifacts"] == len(archive_old["actual_files"]) == 77
assert archive_new["archive"]["using_V947_witness_ref"]["bytes"] + 1 == archive_old["earlier_active_W_read_remains"]
basic_changes = {
    "holder_bodies_and_EOF": current_holder - prior_holder,
    "four_loader_bodies_and_EOF": sum(current_loader.values()) - sum(prior_loader.values()),
    "role_local_nonshared_bodies_and_EOF": sum(local_changes.values()),
    "compact_certificate_bodies": sum(current_certificate.values()) - sum(prior_certificate.values()),
    "final_single_read_archive": archive_read - archive_old["measured_archive_requested"],
}
lower = prior["selected_scenario_with_source_delta_and_minimum_release"] + sum(basic_changes.values())
w_span = readback["W_final_release"]["derived_final_release_read_requests_range"]
assert w_span == [320,324] and prior["release_reader_models"]["ready"]["read_requests"] == w_span[0]
upper = lower + w_span[1] - w_span[0]
reference = prior["historical_reference_bytes"]
assert first_failure["receiver_report"]["state"] == "UNKNOWN_NO_RETRY"
actual_partial = sum(width for _, width in first_failure["receiver_report"]["final_reader_calls"])
assert actual_partial == 179
result = {
    "schema": "g2-v1002-r56-formal-topology-v941-named-R2-rebase/1",
    "state": "CURRENT_V941_NAMED_FORMAL_TOPOLOGY_CONDITIONAL_R2_REBASED",
    "sources": [old_ref,current_ref,prior_ref,prior_published_ref,new_published_ref,archive_old_ref,archive_new_ref,readback_ref,failure_ref],
    "ordinary_holder_read_requests": {"previous_V912_selected_body_EOF": prior_holder,
                                      "current_V941_body_EOF": current_holder},
    "role_nonshared_read_body_deltas": local_changes,
    "role_compact_certificate_previous": prior_certificate, "role_compact_certificate_current": current_certificate,
    "role_loader_previous": prior_loader, "role_loader_current": current_loader,
    "changes_to_V930_minimum_release_scenario": basic_changes,
    "only_same_W_read_already_counted": archive_old["earlier_active_W_read_remains"],
    "historical_32MiB_reference": reference, "conditional_selected_range_requests": [lower,upper],
    "conditional_selected_difference_to_reference": [lower-reference,upper-reference],
    "requires_scope": ["original V930 shared-read/holder topology", "ROOT original reuse established in the actual formal attempt",
        "H and L each modeled as one poll successful release", "W release range taken separately from V947, not additional same-W reads"],
    "still_unpriced": ["formal outer/issuer and ROOT endpoint", "implicit loader and Windows requests",
        "complete formal positive and first-failure tail"],
    "current_positive_ordinary_selected_requests": readback["new_selected_subtotal"],
    "separate_ordinary_failure_selected_release_read_requests": actual_partial,
    "actual_formal_overrun": "UNKNOWN", "formal_R56_read_cap": None,
    "formal_native_starts": 0, "formal_R56_starts": 0, "formal_native_remaining": 1,
    "protected_writes": 0, "new_role_starts": 0,
}
with (HERE/"R56_current_conditional_topology.actual.json").open("xb") as stream:
    stream.write((json.dumps(result,ensure_ascii=False,indent=2)+"\n").encode("utf-8"))
    stream.flush()
    os.fsync(stream.fileno())
print(json.dumps({"state":result["state"],"delta":basic_changes,"selected":[lower,upper],"gap":[lower-reference,upper-reference]}))
