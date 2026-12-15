"""Build the closed V903 R56 source set from the verified V776 originals."""

import ast
from hashlib import sha256
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
CODE = Path(r"D:\G2-CC02-FormalHostCode-V1")
OLD = "G2_R56_DIRECT_SOURCE_V776"
NEW = "G2_R56_DIRECT_SOURCE_V903"
READBACK = BASE / "G2_V777_R56_V776_PROTECTED_PUBLICATION_HANDOFF_V1/independent_readback.actual.json"
READBACK_DIGEST = "074595e09562fdb0b7cb56920de2d01c06caa701474152c7e9d231e8670e6c63"


def digest(raw):
    return sha256(raw).hexdigest()


def replace_once(text, before, after):
    if text.count(before) != 1:
        raise ValueError("V903_SOURCE_REPLACEMENT_SCOPE")
    return text.replace(before, after, 1)


def insert_root_reuse(raw):
    text = raw.decode("utf-8")
    text = replace_once(text, '''        handle, observed = self.sdk.hash_and_pin(self.api, Path(reference["path"]), reference["sha256"])
        self.pins.append(handle)
        self.protected(handle, reference["path"])
        need(observed["bytes"] == reference["bytes"], "SOURCE_LENGTH")
        return observed

    def pin_read_source''', '''        _, observed = self.pin_single_link_source(reference)
        return observed

    def pin_single_link_source(self, reference):
        handle, observed = self.sdk.hash_and_pin(self.api, Path(reference["path"]), reference["sha256"])
        self.pins.append(handle)
        self.protected(handle, reference["path"])
        need(observed["bytes"] == reference["bytes"], "SOURCE_LENGTH")
        return handle, observed

    def recheck_root_source(self, reference, source_pin):
        handle, observed = source_pin
        need(not handle.closed and handle in self.pins, "ROOT_SOURCE_ORIGINAL_UNAVAILABLE")
        need(reference["path"] == observed["path"] == SELF
             and all(reference[key] == observed[key] for key in ("bytes", "sha256"))
             and reference.get("identity", observed["identity"]) == observed["identity"],
             "ROOT_RUNTIME_SOURCE_REFERENCE")
        facts = self.protected(handle, SELF)
        need(all(facts[key] == observed[key] for key in ("bytes", "identity")), "ROOT_RUNTIME_SOURCE_ORIGINAL")
        self.api.source_end_identity(handle, facts)
        return observed.copy()

    def pin_read_source''')
    text = replace_once(text, '''        hraw = None
        for reference in sources.values():
            if reference["path"] == HOST:
                hraw = protection.pin_read_source(reference)
            else:''', '''        hraw = None
        root_source_pin = None
        for reference in sources.values():
            if reference["path"] == HOST:
                hraw = protection.pin_read_source(reference)
            elif reference["path"] == SELF:
                root_source_pin = protection.pin_single_link_source(reference)
                first_source = root_source_pin[1]
                need(reference.get("identity", first_source["identity"]) == first_source["identity"],
                     "ROOT_MANIFEST_SOURCE_ORIGINAL")
            else:''')
    text = replace_once(text, '''        def pin_runtime_source(reference):
            observed = protection.pin_source(reference)
            expected_t01''', '''        def pin_runtime_source(reference):
            if reference["path"] == SELF:
                observed = protection.recheck_root_source(reference, root_source_pin)
                state["root_runtime_source_reused"] = observed
            else:
                observed = protection.pin_source(reference)
            expected_t01''')
    return text.encode("utf-8")


def literal(source, name):
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign) and any(isinstance(x, ast.Name) and x.id == name for x in node.targets):
            return ast.literal_eval(node.value)
    raise ValueError("V903_UNBOUND_CONSTANT:" + name)


def build():
    report = READBACK.read_bytes()
    if digest(report) != READBACK_DIGEST:
        raise ValueError("V903_PREDECESSOR_DIGEST")
    retired = json.loads(report)
    assert retired["state"] == "PASS_SCOPED_ORDINARY_PHYSICAL_READBACK"
    rows = retired["objects"]["files"]
    assert len(rows) == len({row["identity"] for row in rows}) == 22
    originals = {}
    for row in rows:
        source = Path(row["path"])
        assert source.parent == CODE / OLD and row["protected"] and row["EOF"] and row["ordinary_maximum"] == 1179817
        with source.open("rb", buffering=0) as stream:
            raw = stream.read(row["bytes"] + 1)
        assert len(raw) == row["bytes"] and digest(raw) == row["sha256"]
        originals[source.name] = raw
    files = {leaf: raw.replace(OLD.encode(), NEW.encode()) if leaf.endswith(".py") else raw
             for leaf, raw in originals.items()}
    files["root_provider.py"] = insert_root_reuse(files["root_provider.py"])
    files["trusted_h.py"] = replace_once(files["trusted_h.py"].decode(), digest(originals["targeted_validator.py"]),
                                          digest(files["targeted_validator.py"])).encode()
    loader = files["direct_loader.py"]
    table = {name: (leaf, len(files[leaf]), digest(files[leaf])) for name, (leaf, _, _) in literal(loader, "_SPECS").items()}
    updated_loader, count = re.subn(r"^_SPECS = .+$", "_SPECS = " + repr(table), loader.decode(), flags=re.M)
    assert count == 1 and literal(updated_loader, "_QUALIFIED_LOADER_READY") is False
    assert literal(updated_loader, "_SPECS") == table
    files["direct_loader.py"] = updated_loader.encode()
    changed = {name for name, raw in files.items() if originals[name] != raw}
    assert changed == {"direct_loader.py", "root_provider.py", "trusted_h.py", "targeted_validator.py"}
    for leaf, raw in files.items():
        if leaf.endswith(".py"):
            compile(raw, str(CODE / NEW / leaf), "exec", dont_inherit=True)
            assert OLD.encode() not in raw and all(digest(originals[name]).encode() not in raw for name in changed)
    assert not (CODE / NEW).exists()
    destination = HERE / "STAGED"
    destination.mkdir()
    refs = []
    for leaf, raw in sorted(files.items()):
        target = destination / leaf
        with target.open("xb") as output:
            assert output.write(raw) == len(raw)
        refs.append({"path": str(target), "future_path": str(CODE / NEW / leaf), "bytes": len(raw),
                     "sha256": digest(raw), "ancestor_sha256": digest(originals[leaf])})
    result = {"schema": "g2-v903-r56-staged-root-pin/1", "state": "V903_STAGED_CLOSED_SOURCE_SET",
              "readback_sha256": READBACK_DIGEST, "files": refs, "changed_files": sorted(changed),
              "formal_loader_enabled": False, "protected_writes": 0, "formal_R56_starts": 0}
    with (HERE / "candidate_source_set.json").open("x", encoding="utf-8", newline="\n") as output:
        json.dump(result, output, indent=2, ensure_ascii=False)
        output.write("\n")
    print(json.dumps({"state": result["state"], "objects": len(refs), "changed_files": sorted(changed)}))


if __name__ == "__main__":
    build()
