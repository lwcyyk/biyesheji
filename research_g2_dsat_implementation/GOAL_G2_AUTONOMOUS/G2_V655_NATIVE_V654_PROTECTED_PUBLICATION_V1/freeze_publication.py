"""Freeze exact V654 copies using the V617 publication protocol."""

import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent
V617 = BASE / "G2_V617_NATIVE_V610_PROTECTED_PUBLICATION_V1"
V654 = BASE / "G2_V654_NATIVE_POSITIVE_CLOCK_SAME_BUILD_V1"
ROOT = Path(r"D:\G2-CC02-FormalHostCode-V1")
EXIT_RECORD = ROOT / "g2_native_publication_v655.exit.json"
ROLES = ("S", "ROOT", "Entry", "issuer")


def main():
    import hashlib

    previous_freezer = V617 / "freeze_publication.py"
    raw = previous_freezer.read_bytes()
    if hashlib.sha256(raw).hexdigest() != "2af35516c1187a97f12b872c1062382ae73ef516e9290ae2dddfca957e0b7c1f":
        raise ValueError("V617 freezer digest changed")
    ctx = {"__file__": str(previous_freezer), "__name__": "_v655_publication_helpers"}
    exec(compile(raw, str(previous_freezer), "exec"), ctx)
    need, ref, read = (ctx[k] for k in ("require", "reference", "read"))
    create, exact, wire, replace = (ctx[k] for k in ("create", "exact", "wire", "set_text"))
    old_path = V617 / "package.frozen.json"
    old_raw = read(old_path, "adacf293fea47c43c3ec03559cc57ef4de82036c85254f18865e66f4a1fae116")
    old = json.loads(old_raw)
    exact(old["permissions_and_caps_inherited_from"])

    build_path = V654 / "build_chain.actual.json"
    proof_path = V654 / "compiled_clock_reference.actual.json"
    proof_raw = read(proof_path, "ac1a1c81e699ca4aaa4dad945192d6f4fcd47d383fb2c08a504057891ae54348")
    proof = json.loads(proof_raw)
    need(Path(proof["build"]["path"]) == build_path, "V655_BUILD_REFERENCE_PATH")
    build_raw = exact(proof["build"])
    build = json.loads(build_raw)
    need(proof["build"] == ref(build_path, build_raw) and proof["state"] == "FOUR_COMPILED_ROLES_AND_POSITIVE_CLOCK_DIGESTS_JOINED"
         and build["protected_publications"] == build["formal_native_starts"] == 0
         and not build["qualified_for_dispatch"], "V655_BUILD_BINDING")

    candidate_p = next(row["candidate"] for row in build["isolated_sources"]
                       if Path(row["candidate"]["path"]).name == "g2_native_job_zip_control_v14.py")
    exact(candidate_p)
    p = old["reuse_existing_P14"]
    need(all(p["actual_object"][key] == candidate_p[key] for key in ("bytes", "sha256"))
         and p["actual_object"]["eof"], "V655_REUSED_P14")

    values = {role: build["builds"][role]["binary"] for role in ROLES}
    values["Observer"] = build["observer"]
    need(proof["observer_driver"] == build["positive_driver"] and proof["manager"] == build["positive_manager"],
         "V655_POSITIVE_PAIR_BINDING")
    values["PositiveDriver"] = build["positive_driver"]
    values["PositiveManager"] = build["positive_manager"]
    names = {role: Path(row["path"]).name for role, row in values.items()}
    for role, leaf in names.items():
        exact(values[role])
        need("v654" in leaf and not (ROOT / leaf).exists(), "V655_TARGET_ALREADY_EXISTS:" + leaf)
        if role == "Observer":
            expected = build["observer_future_protected_path"]
        elif role in ROLES:
            expected = build["builds"][role]["future_protected_path"]
        else:
            expected = ROOT / leaf
        need(Path(expected) == ROOT / leaf, "V655_PROTECTED_PATH:" + leaf)
    need(not EXIT_RECORD.exists() and not (HERE / "publisher.outer.intent.json").exists(),
         "V655_PUBLICATION_SLOT_ALREADY_EXISTS")
    total = sum(row["bytes"] for row in values.values())
    # BEGIN, three rows per file, completion and a conservative failure row.
    # Add bounded final result and stdout payload on the inner publisher account.
    journal_rows_upper = 3 * len(values) + 3
    publisher_write_upper = total + journal_rows_upper * 4096 + 2 * 16384
    need(len(values) == 7 and total == 1216530 and publisher_write_upper <= 2 * 1024 * 1024,
         "V655_PREPARATION_BODY_LIMIT")
    inputs_path = HERE / "inputs.json"
    inputs_raw = wire({
        "schema": "g2-v655-current-seven-publication/1",
        "entries": [{"role": role, "frozen_source": row, "protected_target": str(ROOT / names[role]),
                     "desired_disposition": "CREATE_NEW_ONLY"} for role, row in values.items()],
        "body_bytes": total, "formal_native_starts": 0, "automatic_retries": 0, "create_new_per_leaf": 1,
    })
    inputs = ref(inputs_path, inputs_raw)

    publisher_path = HERE / "publish_frozen.py"
    publisher = exact(old["publisher"]).decode("utf-8")
    baseline_line = next(line for line in publisher.splitlines() if line.startswith("LEAVES="))
    publisher = replace(publisher, baseline_line, f"LEAVES={names!r}")
    publisher = replace(publisher, old["inputs"]["sha256"], inputs["sha256"])
    publisher = replace(publisher, f'INPUT_SIZE={old["inputs"]["bytes"]}', f'INPUT_SIZE={inputs["bytes"]}')
    exit_leaf = Path(old["protected_exit_witness"]).name
    publisher = replace(publisher, exit_leaf, EXIT_RECORD.name)
    publisher = publisher.replace("V617_", "V655_").replace("g2-v617-", "g2-v655-")
    publisher = replace(publisher, "_v617_exact_publisher_for_V542", "_v655_exact_publisher_for_V542")
    publisher = publisher.replace("current-five","current-seven").replace("CURRENT_FIVE_ONLY","CURRENT_SEVEN_ONLY")
    publisher = replace(publisher,"publication of the five","publication of the seven")
    publisher_raw = publisher.encode("utf-8")
    compile(publisher_raw, str(publisher_path), "exec")
    pub = ref(publisher_path, publisher_raw)

    wrapper_path = HERE / "publish_from_existing_console.ps1"
    wrapper = exact(old["wrapper"]).decode("utf-8")
    wrapper = replace(wrapper, str(V617), str(HERE))
    wrapper = replace(wrapper, exit_leaf, EXIT_RECORD.name)
    wrapper = replace(wrapper, old["publisher"]["sha256"], pub["sha256"], 3)
    wrapper = replace(wrapper, old["inputs"]["sha256"], inputs["sha256"], 2)
    wrapper = replace(wrapper, f'f.read({old["publisher"]["bytes"]+1})', f'f.read({pub["bytes"]+1})')
    wrapper = replace(wrapper, f'len(b)=={old["publisher"]["bytes"]}', f'len(b)=={pub["bytes"]}')
    wrapper = wrapper.replace("V617_", "V655_").replace("g2-v617-", "g2-v655-").replace("G2V617Publication", "G2V655Publication")
    wrapper = replace(wrapper,"PASS_PUBLICATION_CURRENT_FIVE_ONLY","PASS_PUBLICATION_CURRENT_SEVEN_ONLY")
    wrapper_raw = wrapper.encode("utf-8")
    wrapper_ref = ref(wrapper_path, wrapper_raw)

    site_path = HERE / "SITE_COMMAND.md"
    command = exact(old["site_command"]).decode("utf-8").split("```powershell\n", 1)[1].split("\n```", 1)[0]
    command = replace(command, old["wrapper"]["path"], str(wrapper_path))
    command = replace(command, old["wrapper"]["sha256"], wrapper_ref["sha256"], 2)
    command = replace(command, f'new({old["wrapper"]["bytes"]})', f'new({wrapper_ref["bytes"]})')
    command = command.replace("V617_", "V655_")
    site_raw = ("# V654 七件保护发布\n\n在 PID 30756 的原管理员 Windows PowerShell 窗口执行整行一次。"
                "回传最后一行，报错时回传原样输出。成功标识为 V655_PUBLICATION_TERMINAL_EVIDENCE_READY。"
                "\n\n```powershell\n" + command + "\n```\n").encode("utf-8")

    interop = HERE / "PublicationInterop.dll"
    interop_raw = exact(old["interop"])
    outputs = {inputs_path: inputs_raw, publisher_path: publisher_raw, wrapper_path: wrapper_raw,
               site_path: site_raw, interop: interop_raw}
    package = HERE / "package.frozen.json"
    need(not any(path.exists() for path in (*outputs, package)), "V655_FROZEN_OUTPUT_ALREADY_PRESENT")
    for path, body in outputs.items():
        create(path, body)
    bundle = {
        "schema": "g2-v655-protected-publication-package/1", "state": "FROZEN_PREPARATION_ONLY",
        "V617_protocol": ref(old_path, old_raw), "current_build": ref(build_path, build_raw),
        "compiled_reference_proof": ref(proof_path, proof_raw),
        "reuse_existing_P14": {**p, "unchanged_candidate": candidate_p},
        "publisher": pub, "inputs": inputs, "wrapper": wrapper_ref,
        "interop": ref(interop, interop_raw), "site_command": ref(site_path, site_raw),
        "protected_exit_witness": str(EXIT_RECORD), "protected_code_files": 7, "protected_creates_max": 8,
        "publisher_file_creates_max": 9, "publisher_body_write_bytes": total,
        "inner_write_upper_bytes": publisher_write_upper, "journal_rows_upper": journal_rows_upper,
        "permissions_and_caps_inherited_from": old["permissions_and_caps_inherited_from"],
        "readback_cli": ["--independent-readback", wrapper_ref["sha256"]],
        "automatic_retries": 0, "publisher_starts_actual": 0, "verification_role_starts": 0,
        "formal_native_starts": 0, "formal_native_remaining": 1, "formal_dispatch_allowed": False,
    }
    print(json.dumps(create(package, wire(bundle)), ensure_ascii=False))


if __name__ == "__main__":
    main()
