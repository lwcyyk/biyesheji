"""Build the read-only Keeper release preflight for the physical V415 chain."""

import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess

ROOT = Path(__file__).resolve().parent
BASE = ROOT / "G2_KEEPER_RELEASE_COMPILATION_AUDIT_V1"
OUT = ROOT / "G2_V417_KEEPER_PREFLIGHT_V1"
PROTECTED = Path(r"D:\G2-CC02-FormalHostCode-V1") / "g2_native_source_keeper_v1.exe"
CL = Path(r"C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def pin(path):
    raw = path.read_bytes()
    return {"path": str(path), "bytes": len(raw), "sha256": sha(raw)}


def verify(path,digest):
    raw = path.read_bytes()
    assert sha(raw) == digest, path
    return raw


def write(path, raw):
    with path.open("xb", buffering=0) as out:
        assert out.write(raw) == len(raw)
        os.fsync(out.fileno())


def once(text, old, new):
    assert text.count(old) == 1, old
    return text.replace(old, new, 1)


def main():
    assert not OUT.exists() and not PROTECTED.exists()
    config = json.loads(verify(BASE / "builds.json",
        "0d337f23cf6254fc463d988c5267d4af59473176fc9245948bade140b5669e6f"))
    release = next(row for row in config["rows"] if row["mode"] == "release")
    assert release["exit"] == 0 and "/DG2_KEEPER_RELEASE=1" in release["args"]
    assert config["rows"][0]["exe_sha256"] == "36246e6adb88b9bcd568d94d7b42ac956580f048a9d307d0f9c8147f63847719"
    historical = BASE / "keeper_release_candidate.c"
    source = verify(historical,
        "e44db77bc571c2398bc498349b924014040c4437be24abd92eba14687e4219a5").decode()
    v415_path = ROOT / "G2_V415_PROTECTED_CODE_AND_DRAFT_ACCEPTANCE_V1.json"
    v415 = json.loads(verify(v415_path, "cf4bf87bb887fb83589348cc6f3e12183c6b57f25d1c6c9db50bdbd2e9c430de"))
    keys = v415["actual_code_files"]
    assert set(keys) == {"S", "Root", "Entry"}
    rows = []
    for role in ("Entry", "Root", "S"):
        row = keys[role]
        assert len(verify(Path(row["path"]), row["sha256"])) == row["bytes"]
        assert len(row["identity"]) == 48 and all(c in "0123456789abcdef" for c in row["identity"])
        code_path = row["path"].replace("\\", "\\\\")
        rows.append(f'    {{ L"{code_path}", "{row["identity"]}", {row["bytes"]}ULL, "{row["sha256"]}" }}')
    extra = """
typedef struct { const wchar_t *path; const char *id; uint64_t bytes; const char *sha; } G2ProtectedChainRead;
static const G2ProtectedChainRead preflight_chain_refs[] = {
""" + ",\n".join(rows) + """
};
static Pin preflight_chain_pins[_countof(preflight_chain_refs)];
static size_t preflight_chain_count;
static BOOL preflight_chain_final;

static BOOL g2_keeper_protected_chain(void)
{
    size_t i;
    for (i = 0; i < _countof(preflight_chain_refs); ++i) {
        const G2ProtectedChainRead *ref = &preflight_chain_refs[i];
        Pin *p = &preflight_chain_pins[i];
        if (!g2_source_lease_acquire(p,ref->path,ref->id,ref->bytes,ref->sha) ||
            !acl_read_only(p->handle,TRUE,NULL)) return FALSE;
        ++preflight_chain_count;
    }
    return TRUE;
}

"""
    source = once(source, "#define G2_KEEPER_DLLDIR_SET", extra + "#define G2_KEEPER_DLLDIR_SET")
    source = once(source, "if (!g2_chain_open_meter(SOURCE_CAP, 80)) return 2;",
                  "if (!g2_chain_open_meter(16777216ULL, 80)) return 2;")
    source = once(source, "BOOL ready = FALSE, finals = TRUE, released, no_job = FALSE;",
                 "BOOL ready = FALSE, finals = TRUE, released, no_job = FALSE, preflight_pass;")
    source = once(source,
        "if (g2_keeper_self_source(!component, expected) && g2_keeper_sources()) {",
        "if (g2_keeper_self_source(!component, expected) && g2_keeper_sources() &&\n"
        "        (component || g2_keeper_protected_chain())) {")
    source = once(source, "    keeper.source_final_verified = ready && finals;",
        """    preflight_chain_final = preflight_chain_count == _countof(preflight_chain_pins);
    for (i = 0; i < preflight_chain_count; ++i)
        if (!same_file_end(preflight_chain_pins[i].handle, &preflight_chain_pins[i].identity))
            preflight_chain_final = FALSE;
    keeper.source_final_verified = ready && finals && (component || preflight_chain_final);""")
    source = once(source, "    released = release_all();\n    printf(",
        """    released = release_all();
    preflight_pass = !component && no_job && keeper.source_final_verified &&
        released && !C.live && !C.uncertain && !C.issue[0] && !keeper.entry_create_issued;
    printf(""")
    source = once(source, r'\"formal_issuer_qualified\":false,',
        r'\"formal_issuer_qualified\":false,\"protected_chain_count\":%zu,\"protected_chain_rechecked\":%s,')
    source = once(source, 'component && ready && finals && released ? "PASS_COMPONENT" : "INCOMPLETE", C.issue,',
        'preflight_pass ? "PASS_SOURCE_PREFLIGHT_ONLY" : '
        '(component && ready && finals && released ? "PASS_COMPONENT" : "INCOMPLETE"), C.issue,')
    source = once(source, "(unsigned long long)C.work_calls, (unsigned long long)C.tail_calls, C.peak, C.live,",
        "(unsigned long long)C.work_calls, (unsigned long long)C.tail_calls, C.peak, C.live,\n"
        '           preflight_chain_count, preflight_chain_final?"true":"false",')
    source = once(source, "return component && ready && finals && released ? 0 : 2;",
        "return preflight_pass || (component && ready && finals && released) ? 0 : 2;")
    OUT.mkdir()
    trained = OUT / "keeper_preflight_release.c"
    image = OUT / "keeper_preflight_release.exe"
    write(trained, source.encode())
    command = [str(CL)]
    for flag in release["args"]:
        if flag == str(historical):
            flag = str(trained)
        elif flag.startswith("/Fo"):
            flag = "/Fo" + str(OUT / "keeper_preflight_release.obj")
        elif flag.startswith("/OUT:"):
            flag = "/OUT:" + str(image)
        command.append(flag)
    result = subprocess.run(command, cwd=OUT, stdin=subprocess.DEVNULL, capture_output=True, timeout=30)
    write(OUT / "compile.stdout.raw", result.stdout)
    write(OUT / "compile.stderr.raw", result.stderr)
    row = {"compile_exit": result.returncode, "command": command, "source": pin(trained),
           "protected_target": str(PROTECTED), "three_already_published_code_references": keys,
           "source_from_v415": pin(v415_path), "component_native_scope": "self and fixed sources only",
           "formal_source_issuer_qualified": False, "formal_entry_starts": 0}
    if result.returncode == 0:
        raw = image.read_bytes()
        pe = struct.unpack_from("<I", raw, 60)[0]
        assert raw[:2] == b"MZ" and raw[pe:pe+4] == b"PE\0\0"
        row.update(binary=pin(image), mapped_extent=struct.unpack_from("<I",raw,pe+80)[0])
    write(OUT / "build.json", (json.dumps(row, indent=2) + "\n").encode())
    print(json.dumps({"compile_exit": result.returncode, "binary": row.get("binary"),
                      "publisher_path": row["protected_target"]}))
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
