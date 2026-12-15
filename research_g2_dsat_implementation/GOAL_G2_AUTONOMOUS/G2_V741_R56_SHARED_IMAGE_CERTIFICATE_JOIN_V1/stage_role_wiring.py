"""Stage surgical R56 successor patches without editing the protected build."""

from difflib import unified_diff
from hashlib import sha256
from pathlib import Path


HERE = Path(__file__).resolve().parent
PROTECTED = Path(r"D:\G2-CC02-FormalHostCode-V1\G2_R56_DIRECT_SOURCE_V619")
DIGESTS = {
    "root_provider.py": "65f1c3ce37e874771a095e4cdce57d308fd5a44e6c910b57b10787f6dcb18836",
    "trusted_h.py": "30e4249aa1c0402a2930946699c393af756dd17c978ef77cc911ec63cccb8d33",
    "targeted_validator.py": "54d56c0785c24f31ff8c7dd760e78300f60fcffa71a9e5cb12bc6493cea38f22",
}


def swap(text, before, after):
    if text.count(before) != 1:
        raise ValueError("R56_CANDIDATE_ANCHOR_CHANGED")
    return text.replace(before, after, 1)


def role_changes(name, text):
    shared = '_DIRECT_COMPONENTS.get("shared_runtime_catalogue")'
    if name == "root_provider.py":
        before = '        for reference in proof["runtime_files"]:\n            observed = protection.pin_source(reference)\n'
        text = swap(text, before, '        def pin_runtime_source(reference):\n            observed = protection.pin_source(reference)\n')
        text = swap(text, '        state["T01_fixed_objects_held"] = list(t01_pins.values())\n', f'''        shared = {shared}
        if shared is None:
            for reference in proof["runtime_files"]:
                pin_runtime_source(reference)
        else:
            need(entry["runtime_and_resource_proof"] == proofs_ref, "ROOT_ENTRY_PROOF_BINDING")
            need(not set(shared.shareable).intersection(path.casefold() for path in t01_pins),
                 "ROOT_T01_PIN_REQUIRES_LOCAL_ORIGINAL")
            shared.read_catalogue("ROOT", proofs_ref, proof["runtime_files"], pin_runtime_source)
        state["T01_fixed_objects_held"] = list(t01_pins.values())
''')
        anchor = '        state["independent_artifacts"] = independent_artifacts(h, protection, self_identity, state["named_child_reads"])\n'
        return swap(text, anchor, anchor + '        if shared is not None:\n            shared.before_success_receipt()\n')

    if name == "trusted_h.py":
        text = swap(text, '    for reference in runtime_certificate["files"]:\n        pinned(reference)\n    module_origins(runtime_certificate)\n',
                    f'''    shared = {shared}
    if shared is None:
        for reference in runtime_certificate["files"]:
            pinned(reference)
        module_origins(runtime_certificate)
''')
        anchor = '    validate_inner_and_costs(master, inner, rows, capacity, expected, sources)\n'
        text = swap(text, anchor, anchor + '''    if shared is not None:
        shared.read_catalogue("H", master["runtime_certificate"], runtime_certificate["files"], pinned)
        module_origins(runtime_certificate)
''')
        anchor = '        collect_actual(master, native, state, writer, streams)\n'
        return swap(text, anchor, anchor + f'        shared = {shared}\n        if shared is not None:\n            shared.before_success_receipt()\n')

    if name != "targeted_validator.py":
        raise ValueError("R56_CANDIDATE_ROLE_FILE")
    text = swap(text, '    for row in catalogue.values():\n        read_pin(row)\n    verify_loaded_origins(runtime_lock)\n',
                f'''    shared = {shared}
    if shared is None:
        for row in catalogue.values():
            read_pin(row)
    else:
        shared.read_catalogue("W" if mode == "worker" else "L", policy["runtime_certificate"],
                              runtime_lock["files"], read_pin)
    verify_loaded_origins(runtime_lock)
''')
    for anchor in ('              "COMPLETE_VARIANT_OR_FAULT_COUNT")\n',
                   '                and all(r["status"] == "PASS" for r in result["variants"]), "INDEPENDENT_WORKER_RESULT_REJECTED")\n'):
        text = swap(text, anchor, anchor + f'        shared = {shared}\n        if shared is not None:\n            shared.before_success_receipt()\n')
    return text


def source_pair(name):
    p = PROTECTED / name
    raw = p.read_bytes()
    if sha256(raw).hexdigest() != DIGESTS[name]:
        raise ValueError("R56_CANDIDATE_FROZEN_SOURCE_CHANGED")
    before = raw.decode("utf-8")
    after = role_changes(name, before)
    compile(after, name, "exec")
    return before, after


if __name__ == "__main__":
    patch = []
    for leaf in DIGESTS:
        old, new = source_pair(leaf)
        patch.extend(unified_diff(old.splitlines(keepends=True), new.splitlines(keepends=True),
                                  fromfile="a/" + leaf, tofile="b/" + leaf))
    with (HERE / "v619_shared_runtime_admission.patch").open("x", encoding="utf-8", newline="\n") as out:
        out.writelines(patch)
