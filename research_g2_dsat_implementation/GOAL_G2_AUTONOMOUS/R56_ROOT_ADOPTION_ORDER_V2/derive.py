"""Derive V8 pin-before-read and conservative interrupted-adoption tracking."""
import ast
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
goal = here.parent
prior = goal / "R56_LW_READ_EVIDENCE_V3"
build = json.loads((prior / "build_actual.json").read_text(encoding="utf-8"))
counter = json.loads((goal / "R56_ROOT_ADOPTION_ORDER_V1" / "counterexample_actual.json").read_text())
assert counter["state"] == "SYNTHETIC_CONTROL_FLOW_COUNTEREXAMPLES"
old_root = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V7"
new_root = r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V8"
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

results = {}
for name in ("targeted_validator.py", "trusted_h.py", "root_provider.py"):
    raw = (prior / name).read_bytes()
    ref = build["sources"][name]
    assert len(raw) == ref["bytes"] and hashlib.sha256(raw).hexdigest() == ref["sha256"]
    text = once(raw.decode("utf-8"), old_root, new_root)
    if name == "trusted_h.py":
        text = once(text, build["sources"]["targeted_validator.py"]["sha256"], results["targeted_validator.py"]["sha256"])
    if name == "root_provider.py":
        text = once(text, '        self.pending_creations = []\n',
                    '        self.pending_creations = []\n        self.pending_export_adoptions = []\n')
        text = once(text, '''            self.ledger.pending_remote -= 1
            handle = self.sdk.OwnedHandle(self.api, row["handle"], "ROOT_received_directory")
            self.pins.append(handle)
            facts = self.protected(handle, row["path"], True)
            need(facts["identity"] == row["identity"], "ROOT_EXPORTED_PIN_OBJECT")
''', '''            adoption = {"state": "ADOPTION_DISPATCHING", "handle": row["handle"]}
            self.pending_export_adoptions.append(adoption)
            self.ledger.pending_remote -= 1
            handle = self.sdk.OwnedHandle(self.api, row["handle"], "ROOT_received_directory")
            self.pins.append(handle)
            facts = self.protected(handle, row["path"], True)
            need(facts["identity"] == row["identity"], "ROOT_EXPORTED_PIN_OBJECT")
            adoption["state"] = "ADOPTED"
''')
        text = once(text, '''        need(not issues and self.ledger.live_handles == 0 and not self.ledger.retained
             and self.ledger.pending_remote == 0,
             "R56_PROTECTION_CLOSE_UNKNOWN")
''', '''        need(not issues and self.ledger.live_handles == 0 and not self.ledger.retained
             and self.ledger.pending_remote == 0
             and all(r["state"] == "ADOPTED" for r in self.pending_export_adoptions),
             "R56_PROTECTION_CLOSE_UNKNOWN")
''')
        old_final = '''    _, raw = protection.api.file_bytes(Path(h.HOST_OUTPUT) / "H_STDOUT.raw", 65536)
    final = json.loads(raw)
    need(final["schema"] == "r56-successor-final-counters/1" and final["role"] == "L"
         and final["protection_close_confirmed"] is True, "ROOT_L_FINAL_ACCOUNT")
    validate_direct_final(final)
'''
        old_adopt = '''    protection.adopt_exports(final["exported_directory_pins"], root_identity,
                             (str(base.parent), str(base)))
'''
        assert text.count(old_final) == text.count(old_adopt) == 1
        text = text.replace(old_final, "", 1).replace(old_adopt, "", 1)
        text = once(text, '    base = Path(h.INNER_OUTPUT)\n',
                    '    base = Path(h.INNER_OUTPUT)\n' + old_final + old_adopt)
        text = once(text, '        "unregistered_remote_directory_slots": protection.ledger.pending_remote,\n',
                    '        "unregistered_remote_directory_slots": protection.ledger.pending_remote,\n        "remote_adoption_states": list(protection.pending_export_adoptions),\n')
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
source_refs = dict(build["loader_source_refs"])
for name in ("root_provider.py", "trusted_h.py", "targeted_validator.py"):
    source_refs[name] = {"path": str(here / name), "bytes": results[name]["bytes"], "sha256": results[name]["sha256"]}
record = {"schema": "r56-root-adoption-order-candidate/1", "state": "CANDIDATE_DEFAULT_CLOSED",
          "future_namespace": new_root, "namespace_absent_at_build": True, "sources": results,
          "loader_source_refs": source_refs, "formal_native_starts": 0,
          "scope_limit": "source order and conservative interrupted adoption; actual external authority and full resource proof remain pending"}
with (here / "build_actual.json").open("x", encoding="utf-8", newline="\n") as fp:
    json.dump(record, fp, ensure_ascii=False, indent=2)
    fp.write("\n")
print(json.dumps({"state": record["state"], "sources": results}, ensure_ascii=True))
