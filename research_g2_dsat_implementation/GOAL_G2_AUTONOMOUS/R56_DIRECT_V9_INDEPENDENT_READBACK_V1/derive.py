"""Derive the read-only V9 readback from the recorded V3 probe."""
import ast
import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
goal = here.parent
previous = goal / "R56_ROOT_SOURCE_INDEPENDENT_READBACK_V3" / "probe.py"
publication = goal / "R56_DIRECT_V9_PROTECTED_PUBLICATION_V1"
raw = previous.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "aa5ff5175f9d6811ed5b5ef92c2e2afd823cf6eaf7944bed46482ea50e5acb20"
launch = json.loads((publication / "launch.actual.json").read_text(encoding="utf-8"))
prep = json.loads((publication / "preparation_actual.json").read_text(encoding="utf-8"))
published = (publication / "publication.actual.json").read_bytes()
assert launch["state"] == "PREPARATION_REPORTED_PASS" and hashlib.sha256(published).hexdigest() == launch["publication_record_sha256"]

def once(text, old, new):
    assert text.count(old) == 1, old[:100]
    return text.replace(old, new, 1)

text = raw.decode("utf-8").replace("\r\n", "\n")
text = once(text, '"R56_ROOT_SOURCE_PUBLICATION_V3"', '"R56_DIRECT_V9_PROTECTED_PUBLICATION_V1"')
text = once(text, "cf15e1445432aa1be4ccfbaf1bc8eb95166554bc7f3652ba71f25acf46dd8a8d", prep["plan_sha256"])
text = once(text, "5b0ea14d8003bf7e0524ab15004f7710968106ed3c079b7eddcb4feda66a4fa9", launch["publication_record_sha256"])
text = once(text, 'len(plan["source_files"]) == 3', 'len(plan["source_files"]) == 16')
text = once(text, 'len(file_rows) != 3', 'len(file_rows) != 16')
text = once(text, 'len(result["objects"]) == 4', 'len(result["objects"]) == 17')
ast.parse(text)
with (here / "probe.py").open("x", encoding="utf-8", newline="\n") as fp:
    fp.write(text)
print(json.dumps({"state": "DERIVED_AST_PASS", "probe_sha256": hashlib.sha256(text.encode()).hexdigest()}))
