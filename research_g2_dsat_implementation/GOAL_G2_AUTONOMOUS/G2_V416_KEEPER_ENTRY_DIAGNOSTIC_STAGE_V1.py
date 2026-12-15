"""Bind the fixed Keeper transport component to the current diagnostic Entry."""

import hashlib
import json
import os
from pathlib import Path
import struct
import subprocess

ROOT = Path(__file__).resolve().parent
BASE = ROOT / "G2_KEEPER_EARLY_CLOSE_REBIND_COMPONENT_V2"
NEW = ROOT / "G2_V416_KEEPER_ENTRY_DIAGNOSTIC_V1"
ENTRY_BUILD = ROOT / "G2_S36_ROOT_ENTRY_REBIND_BUILD_V2"
CL = Path(r"C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\MSVC\14.44.35207\bin\Hostx64\x64\cl.exe")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def write(path, body):
    with path.open("xb", buffering=0) as out:
        assert out.write(body) == len(body)
        os.fsync(out.fileno())


def stable(path, sha):
    raw = path.read_bytes()
    assert digest(raw) == sha, path
    return raw


def pin(path):
    data = path.read_bytes()
    return {"path": str(path), "bytes": len(data), "sha256": digest(data)}


def once(source, before, after):
    assert source.count(before) == 1, before
    return source.replace(before, after, 1)


def main():
    assert not NEW.exists()
    base = json.loads(stable(BASE / "build.json",
        "0c026c37490c52b98b62d9e00968159b6aac19e1a1e310c2d3a58c0dfa03f181"))
    entry_build = json.loads(stable(ENTRY_BUILD / "builds.json",
        "86b1247f9fa80df569479b85c98ba0cf1a6dbc03b558b40d0a95139cf30a0ed3"))
    diag = next(row for row in entry_build["entry_builds"] if row["unit"] == "diagnostic")
    assert "/DG2_NATIVE_ENTRY_RELEASE=0" in diag["args"]
    target = ENTRY_BUILD / "entry" / "diagnostic.exe"
    assert pin(target) == diag["binary"]
    assert diag["image_extent"] == 1466368
    check_frame_path = ROOT / "G2_KEEPER_PLAN_HANDOFF_BUILD_V1" / "fixture-plan.json"
    assert not check_frame_path.exists()
    entry_text = Path(diag["source"]["path"]).read_text(encoding="utf-8")
    assert r'RESEARCH_PATH L"\\G2_KEEPER_PLAN_HANDOFF_BUILD_V1\\fixture-plan.json"' in entry_text
    old = BASE / "keeper_component.c"
    text = stable(old, base["source_sha256"]).decode()
    text = once(text, "G2_ENTRY_PENDING_EARLY_CLOSE_FIX_V1", "G2_S36_ROOT_ENTRY_REBIND_BUILD_V2\\\\entry")
    assert text.count("G2_KEEPER_EARLY_CLOSE_REBIND_COMPONENT_V2") == 4
    text = text.replace("G2_KEEPER_EARLY_CLOSE_REBIND_COMPONENT_V2", NEW.name)
    text = once(text, "if (!g2_chain_open_meter(SOURCE_CAP, 80)) return 2;",
                "if (!g2_chain_open_meter(16777216ULL, 80)) return 2;")
    assert r'RESEARCH_PATH L"\\G2_KEEPER_PLAN_HANDOFF_BUILD_V1\\fixture-plan.json"' in text

    NEW.mkdir()
    source = NEW / old.name
    exe = NEW / "keeper_component.exe"
    write(source, text.encode())
    cmd = [str(CL)]
    for param in base["args"]:
        if param == str(old):
            param = str(source)
        elif param.startswith("/Fo"):
            param = "/Fo" + str(NEW / "keeper_component.obj")
        elif param.startswith("/OUT:"):
            param = "/OUT:" + str(exe)
        cmd.append(param)
    assert "/DG2_KEEPER_RELEASE=0" in cmd and "/WX" in cmd and cmd.count(str(source)) == 1
    build = subprocess.run(cmd, cwd=NEW, stdin=subprocess.DEVNULL, capture_output=True, timeout=30)
    write(NEW / "compiler.stdout.raw", build.stdout)
    write(NEW / "compiler.stderr.raw", build.stderr)
    row = {"command": cmd, "exit": build.returncode, "source": pin(source),
           "entry_diagnostic": diag["binary"], "entry_pe_extent": diag["image_extent"],
           "synthetic_frame_only_path": str(check_frame_path), "entry_release_runs": 0,
           "attempts_max": {"good": 1, "bad": 1}, "formal_native_runs": 0}
    if build.returncode == 0:
        data = exe.read_bytes()
        pe = struct.unpack_from("<I", data, 60)[0]
        assert data[:2] == b"MZ" and data[pe:pe+4] == b"PE\0\0"
        row.update(binary=pin(exe), fixture_image_extent=struct.unpack_from("<I", data, pe+80)[0])
    write(NEW / "build.json", (json.dumps(row, indent=2) + "\n").encode())
    print(json.dumps({"compile_exit": row["exit"], "binary": row.get("binary"),
                      "entry_diagnostic": row["entry_diagnostic"]}))
    return build.returncode


if __name__ == "__main__":
    raise SystemExit(main())
