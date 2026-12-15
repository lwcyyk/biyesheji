"""Derive a default-closed V12 with an explicitly partial four-role read account."""
import ast
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
goal = here.parent
prior = goal / "R56_W_BOOTSTRAP_EOF_V2"
build = json.loads((prior / "build_actual.json").read_text(encoding="utf-8"))
counter = json.loads((goal / "R56_JOINT_READ_ACCOUNT_V1" / "counterexample_actual.json").read_text())
assert counter["state"] == "SYNTHETIC_PROJECTION_COLLISION"
old_root = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V11"
new_root = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V12"
assert not Path(new_root).exists()

def once(text, old, new):
    assert text.count(old) == 1, old[:100]
    return text.replace(old, new, 1)

def save(name, text):
    ast.parse(text)
    raw = text.encode("utf-8")
    with (here / name).open("xb") as fp:
        fp.write(raw)
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

helper = '''def joint_named_read_snapshot(root_read, child_reads):
    unknown = {"state": "UNKNOWN", "external_and_implicit": "UNKNOWN"}
    if (type(root_read) is not int or not 0 <= root_read <= 33554432 or
            type(child_reads) is not dict or set(child_reads) != {"H", "L", "W"}):
        return unknown
    if any(type(child_reads[key]) is not int or not 0 <= child_reads[key] <= 33554432
           for key in ("H", "L", "W")):
        return unknown
    total = root_read + child_reads["H"] + child_reads["L"] + child_reads["W"]
    return {"state": "KNOWN_CHARGE_EXCEEDS_LIMIT" if total > 33554432 else "PARTIAL_WITH_EXTERNAL_UNKNOWN",
            "ROOT": root_read, "H": child_reads["H"], "L": child_reads["L"], "W": child_reads["W"],
            "named_charge_total": total, "external_and_implicit": "UNKNOWN"}


'''
results = {}
for name in ("targeted_validator.py", "trusted_h.py", "root_provider.py"):
    raw = (prior / name).read_bytes()
    ref = build["sources"][name]
    assert len(raw) == ref["bytes"] and hashlib.sha256(raw).hexdigest() == ref["sha256"]
    text = once(raw.decode("utf-8"), old_root, new_root)
    if name == "trusted_h.py":
        text = once(text, build["sources"]["targeted_validator.py"]["sha256"], results["targeted_validator.py"]["sha256"])
    elif name == "root_provider.py":
        text = once(text, 'def final_account(role, budget, protection, io, source_read_requests=None):\n',
                    helper + 'def final_account(role, budget, protection, io, source_read_requests=None, child_read_snapshots=None):\n')
        text = once(text, '''    else:
        need(source_read_requests is None, "SOURCE_READ_RECEIPT_ROLE")
    raw = canonical(account)
''', '''    else:
        need(source_read_requests is None, "SOURCE_READ_RECEIPT_ROLE")
    if role == "ROOT":
        joint = joint_named_read_snapshot(budget.used.get("read_bytes"), child_read_snapshots)
        account["joint_named_read_snapshot"] = joint
    else:
        need(child_read_snapshots is None, "JOINT_READ_RECEIPT_ROLE")
        joint = None
    raw = canonical(account)
''')
        text = once(text, '    io("suite.final_flush.close", sys.stdout.buffer.flush)\n',
                    '    io("suite.final_flush.close", sys.stdout.buffer.flush)\n    return joint\n')
        text = once(text, 'def independent_artifacts(h, protection, root_identity):\n',
                    'def independent_artifacts(h, protection, root_identity, read_snapshots=None):\n')
        text = once(text, '''    need(sum(e["event"] == "INJECTED_FAILURE" for v in witness["variants"] for e in v["events"]) == 37,
         "ROOT_37_INJECTIONS")
    return files
''', '''    need(sum(e["event"] == "INJECTED_FAILURE" for v in witness["variants"] for e in v["events"]) == 37,
         "ROOT_37_INJECTIONS")
    if read_snapshots is not None:
        need(type(read_snapshots) is dict, "ROOT_CHILD_READ_SNAPSHOT_TYPE")
        read_snapshots.update({"L": launcher_reads, "W": worker_reads})
    return files
''')
        text = once(text, '''        state["H_final_account"] = final
        protection.adopt_exports(final["exported_directory_pins"], self_identity,
                                 (str(Path(h.HOST_OUTPUT).parent), h.HOST_OUTPUT))
        state["independent_artifacts"] = independent_artifacts(h, protection, self_identity)
''', '''        state["H_final_account"] = final
        host_usage = final.get("usage_before_report")
        need(type(host_usage) is dict and type(host_usage.get("read_bytes")) is int
             and 0 <= host_usage["read_bytes"] <= 33554432, "ROOT_H_READ_RECEIPT_UNCONFIRMED")
        state["named_child_reads"] = {"H": host_usage["read_bytes"]}
        protection.adopt_exports(final["exported_directory_pins"], self_identity,
                                 (str(Path(h.HOST_OUTPUT).parent), h.HOST_OUTPUT))
        state["independent_artifacts"] = independent_artifacts(h, protection, self_identity, state["named_child_reads"])
''')
        text = once(text, '''    final_account("ROOT", budget, protection, final_io)
    return 0 if not issues and not native.handles and state.get("streams_complete") else 1
''', '''    named_children = state.get("named_child_reads") if not issues else None
    joint = final_account("ROOT", budget, protection, final_io, child_read_snapshots=named_children)
    return 0 if (not issues and not native.handles and state.get("streams_complete")
                 and joint["state"] == "PARTIAL_WITH_EXTERNAL_UNKNOWN") else 1
''')
    results[name] = save(name, text)
    results[name]["input_sha256"] = ref["sha256"]

raw = (prior / "direct_loader.py").read_bytes()
assert hashlib.sha256(raw).hexdigest() == build["sources"]["direct_loader.py"]["sha256"]
text = once(raw.decode("utf-8"), old_root, new_root)
for name in ("root_provider.py", "trusted_h.py", "targeted_validator.py"):
    before = (name, build["sources"][name]["bytes"], build["sources"][name]["sha256"])
    after = (name, results[name]["bytes"], results[name]["sha256"])
    text = once(text, repr(before), repr(after))
results["direct_loader.py"] = save("direct_loader.py", text)
refs = dict(build["loader_source_refs"])
for name in ("root_provider.py", "trusted_h.py", "targeted_validator.py"):
    refs[name] = {"path": str(here / name), "bytes": results[name]["bytes"], "sha256": results[name]["sha256"]}
record = {"schema": "r56-joint-named-read-candidate/1", "state": "CANDIDATE_DEFAULT_CLOSED",
          "future_namespace": new_root, "namespace_absent_at_build": True, "sources": results,
          "loader_source_refs": refs, "formal_native_starts": 0,
          "scope_limit": "four-role named charges only; keeper, external and implicit costs remain UNKNOWN"}
with (here / "build_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "sources": results}, ensure_ascii=True))
