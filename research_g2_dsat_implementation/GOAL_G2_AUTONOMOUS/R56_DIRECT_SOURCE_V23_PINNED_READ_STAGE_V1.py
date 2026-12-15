"""Derive a default-closed R56 package with a single ROOT read for five references."""

import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PREVIOUS = ROOT / "R56_DIRECT_SOURCE_V22_TERMINAL_STAGING_V1"
OUTPUT = ROOT / "R56_DIRECT_SOURCE_V23_PINNED_READ_STAGING_V1"
PROTECTED = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V23")
PREVIOUS_SHA = "30c0e013e89e68bad6abfe139e866221b5e497a472d658391ec682757f7e7b27"

METHOD = '''    def pin_read_source(self, reference):
        """Materialize the verified immutable byte stream on the original pin."""
        path = Path(reference["path"])
        length = reference["bytes"]
        need(type(length) is int and 0 <= length < 33554432, "PINNED_BODY_RANGE")
        # Use the ordinary unique-link contract. The separate apphelp pin
        # keeps its specialized metadata rules and never enters this path.
        handle = self.api.open(path, 0x80020080, share=1)
        self.pins.append(handle)
        before = self.protected(handle, path)
        need(before["bytes"] == length, "PINNED_BODY_LENGTH")
        if "identity" in reference:
            need(before["identity"] == reference["identity"], "PINNED_BODY_IDENTITY")
        digest = hashlib.sha256()
        parts, remaining = [], length
        while remaining:
            request = min(65536, remaining)
            part = self.api.read(handle, request)
            need(len(part) == request, "PINNED_BODY_SHORT_READ")
            digest.update(part)
            parts.append(part)
            remaining -= request
        need(self.api.read(handle, 1) == b"", "PINNED_BODY_EOF")
        need(self.api.identity(handle, path) == before, "PINNED_BODY_CHANGED")
        need(digest.hexdigest() == reference["sha256"], "PINNED_BODY_SHA")
        return b"".join(parts)

'''


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def once(text, before, after):
    assert text.count(before) == 1, before
    return text.replace(before, after, 1)


def main():
    assert not OUTPUT.exists() and not PROTECTED.exists()
    record = (PREVIOUS / "stage_actual.json").read_bytes()
    assert sha(record) == PREVIOUS_SHA
    old = {}
    for item in json.loads(record)["files"]:
        name = item["name"]
        raw = (PREVIOUS / "fixture" / name).read_bytes()
        assert (len(raw), sha(raw)) == (item["bytes"], item["sha256"])
        old[name] = raw
    assert len(old) == 16
    new = {
        name: raw.decode().replace("G2_R56_DIRECT_SOURCE_V22", "G2_R56_DIRECT_SOURCE_V23").encode()
        if name.endswith(".py") else raw for name, raw in old.items()
    }
    root = new["root_provider.py"].decode()
    root = once(root, "    def pin_manifest_bootstrap(", METHOD + "    def pin_manifest_bootstrap(")
    root = once(root, '''        for reference in sources.values():
            protection.pin_source(reference)
        manifest_pin''',
        '''        hraw = None
        for reference in sources.values():
            if reference["path"] == HOST:
                hraw = protection.pin_read_source(reference)
            else:
                protection.pin_source(reference)
        manifest_pin''')
    for ref_name, raw_name, value in (
        ("entry_ref", "entry_raw", "entry"),
        ("proofs_ref", "proof_raw", "proof"),
        ("master_ref", "master_raw", "master"),
        ("approval_ref", "approval_raw", "approval"),
    ):
        root = once(root,
            f'        protection.pin_source({ref_name})\n'
            f'        _, {raw_name} = protection.api.file_bytes(Path({ref_name}["path"]), {ref_name}["bytes"])\n'
            f'        {value} = json.loads({raw_name})',
            f'        {value} = json.loads(protection.pin_read_source({ref_name}))')
    root = once(root, '''        _, hraw = protection.api.file_bytes(Path(HOST), sources[HOST]["bytes"])
        need(hashlib.sha256(hraw).hexdigest() == sources[HOST]["sha256"], "ROOT_H_SOURCE")
        h = loaded(hraw, HOST, "_r56_trusted_h_root")''',
        '''        need(type(hraw) is bytes, "ROOT_H_SOURCE")
        h = loaded(hraw, HOST, "_r56_trusted_h_root")
        del hraw''')
    new["root_provider.py"] = root.encode()

    # Paths and all in-package byte pins follow the new version.
    host = new["trusted_h.py"].decode()
    host_hash_pin = next(line for line in host.splitlines() if line.startswith("VALIDATOR_SHA = "))
    new["trusted_h.py"] = once(host, host_hash_pin,
        f"VALIDATOR_SHA = {sha(new['targeted_validator.py'])!r}").encode()
    loader = new["direct_loader.py"].decode()
    tree = ast.parse(loader)
    assignments = {a.targets[0].id: a for a in tree.body
                   if isinstance(a, ast.Assign) and isinstance(a.targets[0], ast.Name)}
    assert ast.literal_eval(assignments["_QUALIFIED_LOADER_READY"].value) is False
    spec = ast.literal_eval(assignments["_SPECS"].value)
    assert len(spec) == 15
    bindings = {k: (leaf, len(new[leaf]), sha(new[leaf])) for k, (leaf, _, _) in spec.items()}
    lines = loader.splitlines(keepends=True)
    node = assignments["_SPECS"]
    lines[node.lineno-1:node.end_lineno] = [f"_SPECS = {bindings!r}\n"]
    new["direct_loader.py"] = "".join(lines).encode()
    assert new["g2_platform_abi.cp312-win_amd64.pyd"] == old["g2_platform_abi.cp312-win_amd64.pyd"]
    assert ast.literal_eval(next(node.value for node in ast.parse(new["trusted_h.py"]).body
                if isinstance(node, ast.Assign)
                and getattr(node.targets[0], "id", None) == "VALIDATOR_SHA")) == sha(new["targeted_validator.py"])
    for name, raw in new.items():
        if name.endswith(".py"):
            ast.parse(raw, filename=name)
    assert len(new["trusted_h.py"]) == len(old["trusted_h.py"])

    fixture = OUTPUT / "fixture"
    fixture.mkdir(parents=True)
    files = []
    for name, data in sorted(new.items()):
        trial = fixture / name
        with trial.open("xb") as stream:
            stream.write(data)
        files.append({"name": name, "path": str(trial), "bytes": len(data), "sha256": sha(data),
                      "V22_sha256": sha(old[name]), "future_path": str(PROTECTED / name), "identity": None})
    audit = {
        "state": "STAGED_DEFAULT_CLOSED", "predecessor_sha256": PREVIOUS_SHA, "files": files,
        "body_read_comparison_per_reached_reference": {
            "V22": "2*n+2", "V23": "n+1", "reduction": "n+1",
            "basis": "successful explicit complete body requests plus two vs one EOF probes",
        },
        "fixed_H_source_bytes": len(new["trusted_h.py"]),
        "fixed_H_body_request_reduction": len(new["trusted_h.py"]) + 1,
        "other_references": ["independent_entry_receipt", "runtime_and_resource_proof", "master", "approval_record"],
        "other_reference_lengths": "PENDING_FORMAL_INPUTS",
        "ROOT_H_raw_lifetime_increase_max_bytes": len(new["trusted_h.py"]),
        "formal_scope": "unpublished candidate, no formally credited bytes",
        "new_protected_files": 0, "formal_native_starts": 0, "formal_R56_starts": 0,
    }
    with (OUTPUT / "stage_actual.json").open("x", encoding="utf-8") as stream:
        json.dump(audit, stream, indent=2)
        stream.write("\n")
    print(json.dumps({"state": audit["state"], "files": len(files),
                      "H_explicit_body_request_reduction": audit["fixed_H_body_request_reduction"]}))


if __name__ == "__main__":
    main()
