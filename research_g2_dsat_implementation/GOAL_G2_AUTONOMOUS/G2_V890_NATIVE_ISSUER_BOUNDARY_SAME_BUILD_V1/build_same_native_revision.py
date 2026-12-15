"""Build the V866 Native issuer change with coherently bound downstream roles."""

from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
V688 = ROOT / "G2_V688_NATIVE_WITNESS_SAME_BUILD_V1"
FORMER = V688 / "CANDIDATE"
OUTPUT = HERE / "CANDIDATE"
PROTECTED = Path(r"D:\G2-CC02-FormalHostCode-V1")
ORDER = ("S", "ROOT", "Entry", "issuer")


def need(condition, issue):
    if not condition:
        raise ValueError(issue)


def digest(raw):
    return sha256(raw).hexdigest()


def ref(path, raw):
    return {"path": str(path), "bytes": len(raw), "sha256": digest(raw)}


def pinned(row):
    path = Path(row["path"])
    raw = path.read_bytes()
    need(ref(path, raw) == row, "V890_PIN_CHANGED:" + path.name)
    return raw


def record(path, row):
    with path.open("x", encoding="utf-8", newline="\n") as out:
        json.dump(row, out, ensure_ascii=False, indent=2)
        out.write("\n")


def main():
    prior_path = V688 / "build_chain.actual.json"
    prior_raw = prior_path.read_bytes()
    need(digest(prior_raw) == "c4e7c26189e72a5194b293efb9d6d67b88a05d1b6f1133a3bd964cc2faa3b036",
         "V890_EXACT_V688_BUILD")
    previous = json.loads(prior_raw)
    prior = previous["builds"]
    for role in ORDER:
        item = prior[role]
        record_path = Path(item["source"]["path"]).parent / "build.actual.json"
        need(json.loads(record_path.read_bytes()) == item and item["exit"] == 0, "V890_PRIOR_RECIPE:" + role)
        pinned(item["binary"])

    bounds_path = ROOT / "G2_V866_PARTIAL_ACCEPTANCE_V1.json"
    bounds = json.loads(bounds_path.read_bytes())
    need(bounds["state"] == "V866_ISSUER_DOCUMENT_TERMINATOR_LOCAL_COMPILE_PASS", "V890_V866_SCOPE")
    issuer_source = pinned(bounds["candidate"])
    former_issuer = pinned(prior["issuer"]["source"])
    caps = (b"LIVE_COMMIT_CAP", b"LIVE_APPROVAL_CAP")
    verified_delta = former_issuer
    for cap in caps:
        text = b"char body[" + cap + b"],"
        need(verified_delta.count(text) == 1, "V890_V866_SOURCE_LOCATOR")
        verified_delta = verified_delta.replace(text, b"char body[" + cap + b" + 1],")
    need(issuer_source == verified_delta, "V890_V866_SOURCE_DELTA")

    helper_path = ROOT / "G2_V590_NATIVE_P14_REBIND_BUILD_V1/build_chain.py"
    helper_raw = helper_path.read_bytes()
    need(digest(helper_raw) == "14700854539b863aa7b890cc101cafe1df826c3b3ca060c7761c9edc61848f0d",
         "V890_BUILD_HELPER_PIN")
    helper = {"__name__": "_v890_pinned_build_support", "__file__": str(helper_path)}
    exec(compile(helper_raw, str(helper_path), "exec", dont_inherit=True), helper)
    former_names = {role: Path(prior[role]["binary"]["path"]).name for role in ORDER}
    new_names = {role: name.replace("v688", "v890") for role, name in former_names.items()}
    aliases = {former_names[role].encode(): new_names[role].encode() for role in ORDER}
    need(len(set(new_names.values())) == 4 and all(old != aliases[old] for old in aliases), "V890_TARGET_NAMES")
    helper.update(NEW_NAMES=new_names, SOURCE_DIRS={role: Path(prior[role]["source"]["path"]).parent for role in ORDER},
                  BUILD_FILES=dict.fromkeys(ORDER, "build.actual.json"))
    files = {Path(row["candidate"]["path"]).relative_to(FORMER): row["candidate"]
             for row in previous["isolated_sources"]}
    need(len(files) == 49, "V890_INPUT_SOURCE_COUNT")
    OUTPUT.mkdir()
    built = {}
    staged = []

    def replace_once(raw, before, after, issue):
        need(raw.count(before) == 1, issue)
        return raw.replace(before, after)

    def staged_source(relative, baseline):
        original = pinned(baseline)
        content = issuer_source if relative == Path("issuer/live_issuer.c") else original
        for leaf, successor in aliases.items():
            content = content.replace(leaf, successor)
        dependencies = {Path("ROOT/g2_s36_reference_v1.h"): ("S", "G2_FIXED_S_BYTES"),
                        Path("Entry/entry_candidate.c"): ("ROOT", "G2_ROOT_BYTES")}
        if relative in dependencies:
            child, symbol = dependencies[relative]
            before, after = prior[child]["binary"], built[child]["binary"]
            content = replace_once(content, before["sha256"].encode(), after["sha256"].encode(), "V890_CHILD_HASH:"+child)
            content = helper["swap_define_number"](content.decode(), symbol, before["bytes"], after["bytes"]).encode()
        if relative == Path("issuer/issuer_role_images_v1.inc"):
            for role in ORDER[:-1]:
                before, after = prior[role]["binary"], built[role]["binary"]
                def pair(row):
                    return f'{row["bytes"]}ULL, "{row["sha256"]}"'.encode()
                content = replace_once(content, pair(before), pair(after), "V890_ISSUER_ROLE_HASH:"+role)
        if relative.name == "g2_native_job_zip_control_v14.py":
            need(content == original, "V890_FROZEN_P14_BYTES")
        destination = OUTPUT / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as out:
            need(out.write(content) == len(content), "V890_STAGE_WRITE")
        staged.append({"prior": baseline, "candidate": ref(destination, content)})

    for path, baseline in sorted(files.items()):
        if len(path.parts) == 1:
            staged_source(path, baseline)
    for role in ORDER:
        for path, baseline in sorted(files.items()):
            if path.parts[0] == role:
                staged_source(path, baseline)
        source_name = Path(prior[role]["source"]["path"]).name
        built[role] = helper["build"](role, OUTPUT / role / source_name)
    need(len(staged) == len(files), "V890_UNSTAGED_SOURCE")

    checks = {}
    for owner, rows in previous["compiled_paths_and_digest_pins"].items():
        binary = pinned(built[owner]["binary"])
        need(not any(str(PROTECTED / old).encode("utf-16le") in binary for old in former_names.values()),
             "V890_STALE_COMPILED_ROLE:" + owner)
        checks[owner] = []
        for expected in rows:
            role = expected["target"]
            real_path = str(PROTECTED / new_names[role])
            target = built[role]["binary"]
            need(real_path.encode("utf-16le") in binary, "V890_IMAGE_PATH_ABSENT:" + owner + "/" + role)
            if expected["digest_embedded"]:
                need(target["sha256"].encode() in binary, "V890_IMAGE_DIGEST_ABSENT:" + owner + "/" + role)
            checks[owner].append({"target": role, "protected_path": real_path, "bytes": target["bytes"],
                                  "sha256": target["sha256"], "digest_embedded": expected["digest_embedded"]})
    differences = {role: {metric: built[role]["PE"][metric] - prior[role]["PE"][metric]
                            for metric in prior[role]["PE"]} for role in ORDER}
    result = {"schema": "g2-v890-native-issuer-boundary-coherent-build/1", "state": "PASS_FOUR_BOUND_NATIVE_BUILDS",
              "previous_build": ref(prior_path, prior_raw), "V866_local_candidate": bounds["candidate"],
              "coherent_source_count": len(staged), "staged_sources": staged, "builds": built,
              "compiled_role_path_and_digest_pins": checks, "native_PE_envelope_deltas": differences,
              "issuer_terminal_bytes_preserved": True, "protected_publications": 0,
              "native_role_starts": 0, "formal_native_starts": 0, "formal_native_remaining": 1,
              "formal_dispatch_allowed": False}
    record(HERE / "native_same_build.actual.json", result)
    print(json.dumps({"state": result["state"], "source_count": len(staged), "PE_envelope_deltas": differences}, ensure_ascii=False))


if __name__ == "__main__":
    main()
