"""Rebuild the existing closed Root and Entry candidates against the S36 image."""

import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "G2_S36_ROOT_ENTRY_REBIND_BUILD_V2"
OLD_ROOT = ROOT / "G2_ROOT_PROVIDER_MOVE_GUARD_CANDIDATE_V1"
OLD_ENTRY = ROOT / "G2_ENTRY_PENDING_EARLY_CLOSE_FIX_V1"
S = ROOT / "G2_S36_P_TERMINAL_R5_BUILD_V1" / "supervisor.exe"
CL = Path(r"C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe")
PROTECTED = Path(r"D:\G2-CC02-FormalHostCode-V1")
S_LEAF, ROOT_LEAF, ENTRY_LEAF = (
    "g2_native_supervisor_v36.exe", "g2_native_outer_entry_v31.exe", "g2_native_entry_authority_v4.exe"
)
S_OLD = "76a25a6b3152aed0a960e5db3ed7cadaaa3203647f730c214576635de9f45749"
S_SHA = "d4a4dccf565700f8463bbd5bd778b0cc9da01c82382e8fca1f8600311636043f"
OLD_ROOT_SHA = "f004e5c75bfc15095658720902ed7077981ed95aebffb39a78c89a8194566b7d"

PROBE = r'''#include <windows.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <wchar.h>
#include "g2_s36_reference_v1.h"

int wmain(void)
{
    const char *old = "OLD_SHA";
    const wchar_t *old_path = L"D:\\G2-CC02-FormalHostCode-V1\\g2_native_supervisor_v35.exe";
    if (!root_matches_supervisor(G2_FIXED_S_IMAGE, G2_FIXED_S_BYTES, G2_FIXED_S_SHA) ||
        root_matches_supervisor(old_path, G2_FIXED_S_BYTES, G2_FIXED_S_SHA) ||
        root_matches_supervisor(G2_FIXED_S_IMAGE, 263168ULL, G2_FIXED_S_SHA) ||
        root_matches_supervisor(G2_FIXED_S_IMAGE, G2_FIXED_S_BYTES, old) ||
        root_matches_supervisor(old_path, 263168ULL, old))
        return 2;
    puts("{\"accepted_new\":1,\"rejected_mixed_or_old\":4,\"formal_starts\":0}");
    return 0;
}
'''


def sha(data):
    return hashlib.sha256(data).hexdigest()


def verified(path, expected):
    data = path.read_bytes()
    assert sha(data) == expected, path
    return data


def new(path, raw):
    if isinstance(raw, str):
        raw = raw.encode()
    with path.open("xb", buffering=0) as output:
        assert output.write(raw) == len(raw)
        os.fsync(output.fileno())


def emit(path, value):
    new(path, json.dumps(value, indent=2) + "\n")


def pin(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": sha(raw)}


def once(text, old, updated):
    assert text.count(old) == 1, (old, text.count(old))
    return text.replace(old, updated, 1)


def project_includes(raw):
    for encoding in ("utf-8", "gb18030", "mbcs"):
        try:
            text = raw.decode(encoding)
        except UnicodeError:
            continue
        paths = set()
        for line in text.splitlines():
            location = line.lower().find("d:\\")
            if location >= 0:
                path = Path(line[location:].strip())
                if path.is_file() and ROOT.parent.parent in path.parents:
                    paths.add(path)
        if paths:
            return paths
    raise RuntimeError("PROJECT_INCLUDES_UNDECODED")


def verify_includes(before, after, allowed_extra=()):
    baseline = project_includes(before.read_bytes())
    actual = project_includes(after.read_bytes())
    assert actual == baseline | set(allowed_extra), {
        "missing": [str(p) for p in sorted(baseline - actual)],
        "unexpected": [str(p) for p in sorted(actual - baseline - set(allowed_extra))],
    }
    return [pin(path) for path in sorted(actual)]


def rebuild(prior, old_source, candidate, label):
    home = candidate.parent
    binary = home / (label + ".exe")
    obj = home / (label + ".obj")
    args = ["/I" + str(old_source.parent)]
    for item in prior:
        if item == str(old_source):
            item = str(candidate)
        elif item.startswith("/Fo"):
            item = "/Fo" + str(obj)
        elif item.startswith("/OUT:"):
            item = "/OUT:" + str(binary)
        args.append(item)
    assert args.count(str(candidate)) == 1 and "/W4" in args and "/WX" in args
    call = subprocess.run([str(CL), *args], cwd=home, stdin=subprocess.DEVNULL,
                          capture_output=True, timeout=30)
    new(home / (label + ".compiler.stdout.raw"), call.stdout)
    new(home / (label + ".compiler.stderr.raw"), call.stderr)
    row = {"unit": label, "compile_exit": call.returncode, "args": args, "source": pin(candidate)}
    if call.returncode == 0:
        raw = binary.read_bytes()
        offset = struct.unpack_from("<I", raw, 0x3C)[0]
        assert raw[:2] == b"MZ" and raw[offset:offset+4] == b"PE\0\0"
        row.update(binary=pin(binary), image_extent=struct.unpack_from("<I", raw, offset+80)[0])
    emit(home / (label + ".build.json"), row)
    assert call.returncode == 0, label
    return row


def main():
    assert not OUT.exists()
    for target in (S_LEAF, ROOT_LEAF, ENTRY_LEAF):
        assert not (PROTECTED / target).exists(), target
    old_root_source = OLD_ROOT / "root_cap_candidate.c"
    old_entry_source = OLD_ENTRY / "entry_candidate.c"
    root_cfg = json.loads(verified(OLD_ROOT / "root.build.json",
        "f063813fb42f432c949b9018c7f8c5d2fdc46ec90e8160fa590f841f2e756897"))
    entry_cfg = json.loads(verified(OLD_ENTRY / "builds.json",
        "a30649a7761753ee24715c7636a97385729a77c40134ab6902c4de014bcfffa0"))
    s_bytes = len(verified(S, S_SHA))
    assert s_bytes == 263680
    root_text = verified(old_root_source, root_cfg["source_sha256"]).decode()
    entry_text = verified(old_entry_source,
        "9854eff2dddbcbe97302384885c2ecd7d837c16df24943ebe5511698e5cc5d23").decode()
    assert root_cfg["exe_sha256"] == OLD_ROOT_SHA
    assert len(verified(OLD_ROOT / "root.exe", OLD_ROOT_SHA)) == root_cfg["exe_bytes"]
    old_predicate = next(line for line in root_text.splitlines()
                         if line.endswith('return fail("ROOT_FIXED_S22_REFERENCE",0);'))
    assert S_OLD in old_predicate and "bytes!=263168" in old_predicate
    root_text = once(root_text, "static BOOL root_sources_and_proofs(void){",
                     '#include "g2_s36_reference_v1.h"\n\nstatic BOOL root_sources_and_proofs(void){')
    root_text = once(root_text, old_predicate,
        ''' if(!wide_string(&C.mj,member(&C.mj,ref_index,"path"),root_S_path,PATH_CAP)||
    !number_member(&C.mj,ref_index,"bytes",&bytes)||
    !ascii(&C.mj,member(&C.mj,ref_index,"sha256"),root_S_expected_sha,65)||
    !root_matches_supervisor(root_S_path,bytes,root_S_expected_sha))return fail("ROOT_FIXED_S22_REFERENCE",0);''')
    root_dir = OUT / "root"
    entry_dir = OUT / "entry"
    root_dir.mkdir(parents=True)
    entry_dir.mkdir()
    c_path = str(PROTECTED / S_LEAF).replace("\\", "\\\\")
    header = f'''#define G2_FIXED_S_IMAGE L"{c_path}"
#define G2_FIXED_S_BYTES {s_bytes}ULL
#define G2_FIXED_S_SHA "{S_SHA}"

static BOOL root_matches_supervisor(const wchar_t *path, uint64_t bytes, const char *digest)
{{
    return !_wcsicmp(path,G2_FIXED_S_IMAGE) && bytes==G2_FIXED_S_BYTES && !strcmp(digest,G2_FIXED_S_SHA);
}}
'''
    generated_header = root_dir / "g2_s36_reference_v1.h"
    new(generated_header, header)
    root_source = root_dir / "root_candidate.c"
    new(root_source, root_text)
    assert "_PARENT_SOURCE_QUALIFICATION_PENDING" in root_text
    root_binary = rebuild(root_cfg["args"], old_root_source, root_source, "root")
    root_sha, root_size = (root_binary["binary"][key] for key in ("sha256", "bytes"))
    probe_file = root_dir / "root_reference_probe.c"
    new(probe_file, PROBE.replace("OLD_SHA", S_OLD))
    root_probe = rebuild(root_cfg["args"], old_root_source, probe_file, "root_reference_probe")

    entry_text = once(entry_text, f'#define G2_ROOT_SHA "{OLD_ROOT_SHA}"', f'#define G2_ROOT_SHA "{root_sha}"')
    entry_text = once(entry_text, f'#define G2_ROOT_BYTES {root_cfg["exe_bytes"]}ULL', f'#define G2_ROOT_BYTES {root_size}ULL')
    entry_text = once(entry_text,
        '''fault==5?"ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff":G2_ROOT_SHA,
                G2_ROOT_BYTES);''',
        f'''fault==8?"{OLD_ROOT_SHA}":
                fault==5?"ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff":G2_ROOT_SHA,
                fault==9?G2_ROOT_BYTES+1ULL:G2_ROOT_BYTES);''')
    entry_text = once(entry_text, "for(index=1;index<=7;++index)if(fixture_plan(index))return 2;",
                     "for(index=1;index<=9;++index)if(fixture_plan(index))return 2;")
    entry_text = once(entry_text, r'\"rejected_fixture_shapes\":7', r'\"rejected_fixture_shapes\":9')
    assert "ENTRY_PROVIDER_ISSUER_PENDING" in entry_text and "ENTRY_PARENT_ROOT_SUCCESSOR_BINDING_PENDING" in entry_text
    entry_source = entry_dir / "entry_candidate.c"
    new(entry_source, entry_text)
    entries = [rebuild(item["args"], old_entry_source, entry_source, item["mode"])
               for item in entry_cfg["entry"]]
    assert [row["unit"] for row in entries] == ["diagnostic", "release"]

    included = {"Root": verify_includes(
        OLD_ROOT / "root.compiler.stdout.raw", root_dir / "root.compiler.stdout.raw", [generated_header])}
    for label in ("diagnostic", "release"):
        included[label] = verify_includes(OLD_ENTRY / f"{label}.compiler.stdout.raw",
            entry_dir / f"{label}.compiler.stdout.raw")
        for leaf in ("g2_native_entry_dispatch_v3.h", "g2_native_entry_consume_v3.h", "g2_native_root_birth_v3.h"):
            assert any(row["path"] == str(OLD_ENTRY / leaf) for row in included[label])

    summary = {
        "state": "BUILT_UNPUBLISHED_QUALIFICATION_GATES_CLOSED",
        "root_predecessor": pin(old_root_source), "entry_predecessor": pin(old_entry_source),
        "fixed_supervisor": {**pin(S), "proposed_path": str(PROTECTED / S_LEAF)},
        "root": root_binary, "root_reference_probe": root_probe,
        "reference_header": pin(generated_header), "entry_builds": entries,
        "future_protected_root": str(PROTECTED / ROOT_LEAF),
        "future_protected_entry": str(PROTECTED / ENTRY_LEAF),
        "qualified_predecessor_project_include_pins": included,
        "first_build_header_regression_retained": "G2_S36_ROOT_ENTRY_REBIND_BUILD_V1",
        "same_old_Root_and_Entry_planned_names": True,
        "published_files": 0, "formal_native_starts": 0,
        "bytes_delta_from_actual_predecessor_chain": {
            "S": s_bytes - 263168, "Root": root_size - root_cfg["exe_bytes"],
            "Entry": entries[1]["binary"]["bytes"] - entry_cfg["entry"][1]["exe_bytes"],
        },
    }
    emit(OUT / "builds.json", summary)
    print(json.dumps({"state": summary["state"], "new_root": root_binary["binary"],
                      "entry_release": entries[1]["binary"],
                      "length_deltas": summary["bytes_delta_from_actual_predecessor_chain"]}))


if __name__ == "__main__":
    main()
