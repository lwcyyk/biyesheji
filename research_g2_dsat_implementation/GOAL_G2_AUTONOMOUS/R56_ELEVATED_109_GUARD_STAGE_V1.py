"""Stage a new 109-source, sixteen-reference nonformal guard candidate."""
import ast
import base64
import ctypes
import hashlib
import json
from pathlib import Path
import re
import subprocess
import zlib

ROOT = Path(__file__).resolve().parent
OLD = ROOT / "R56_NATIVE_GUARD_V19_ELEVATED_CANDIDATE_V2"
PLAN = ROOT / "R56_ELEVATED_109_SOURCE_SIXTEEN_REFERENCE_PLAN_V1.json"
NEW = ROOT / "R56_NATIVE_GUARD_V19_ELEVATED_109_CANDIDATE_V1"
OUTPUT = ROOT / "R56_W_V19_ELEVATED_109_T02_T12_V1"
assert not NEW.exists() and not OUTPUT.exists()
locked = json.loads((ROOT / "R56_ELEVATED_109_SOURCE_SIXTEEN_REFERENCE_LEDGER_V1.json").read_bytes())
expected_plan = next(row for row in locked["items"] if row["path"].casefold() == str(PLAN).casefold())
plan_raw = PLAN.read_bytes()
assert len(plan_raw) == expected_plan["bytes"] and hashlib.sha256(plan_raw).hexdigest() == expected_plan["sha256"]
plan = json.loads(plan_raw)
rows, owner_kinds, records = plan["guard_rows"], plan["owner_kinds"], plan["selected_records"]
assert len(rows) == len(owner_kinds) == 109 and len(records) == 16 and plan["max_frame_bytes_fixed_sixteen"] <= 4096
old_stage = json.loads((OLD / "stage_actual.json").read_bytes())
assert all(hashlib.sha256((OLD / name).read_bytes()).hexdigest() == digest
           for name, digest in old_stage["source_sha256"].items())
assert Path(rows[17]["path"]).name.lower() == "apphelp.dll"
assert [Path(rows[i]["path"]).name.lower() for i in (18, 19)] == ["_bz2.pyd", "_lzma.pyd"]


def once(text, before, after):
    assert text.count(before) == 1, (before[:100], text.count(before))
    return text.replace(before, after, 1)


def byte_array(value):
    return "{" + ",".join("0x" + value[i:i + 2] for i in range(0, len(value), 2)) + "}"


source_plan = '/* Fixed nominal paths for one nonformal 109-source candidate. */\nstatic const source_row SOURCES[] = {\n'
for row in rows:
    source_plan += " {L%s, %dULL, 0x%sULL, %s, %s},\n" % (
        json.dumps(row["path"], ensure_ascii=True), row["bytes"], row["identity"][:16],
        byte_array(row["identity"][16:]), byte_array(row["sha256"]))
source_plan += '};\nstatic const unsigned SOURCE_COUNT = sizeof(SOURCES)/sizeof(SOURCES[0]);\n'
source_plan += 'static const unsigned char EXPECTED_OWNER_KIND[] = {' + ','.join(map(str, owner_kinds)) + '};\n'
plan_sha = hashlib.sha256(source_plan.encode()).hexdigest()
records_json = json.dumps(records, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
records_sha = hashlib.sha256(records_json.encode()).hexdigest()

receipt_plan = '''/* Nonformal diagnostic receipt; not a formal issuer or authorization. */
typedef struct { unsigned index; ULONGLONG size, volume; BYTE id[16], sha[32]; const WCHAR *path; } receipt_expected;
static const receipt_expected RECEIPT_EXPECTED[16] = {
'''
for row in records:
    receipt_plan += " {%d,%dULL,0x%sULL,%s,%s,L%s},\n" % (
        row["index"], row["bytes"], row["identity"][:16], byte_array(row["identity"][16:]),
        byte_array(row["sha256"]), json.dumps(row["path"], ensure_ascii=True))
receipt_plan += '};\nstatic const char RECEIPT_RECORDS[] = ' + json.dumps(records_json) + ';\n'
receipt_plan += 'static const char RECEIPT_PLAN_SHA[] = "' + plan_sha + '";\n'
receipt_plan += '''static int receipt_plan_matches(void) {
    unsigned i;
    for (i = 0; i < 16; ++i) {
        const receipt_expected *e = &RECEIPT_EXPECTED[i];
        const source_row *s;
        if (e->index >= SOURCE_COUNT) return 0;
        s = &SOURCES[e->index];
        if (s->size != e->size || s->volume != e->volume || wcscmp(s->path, e->path) ||
            memcmp(s->file_id, e->id, 16) || memcmp(s->sha256, e->sha, 32)) return 0;
    }
    return 1;
}
'''
old_receipt_stage = json.loads((ROOT / "R56_NATIVE_GUARD_V19_GUARDED_BOUNDED_WRITE_V1" / "stage_actual.json").read_bytes())
old_records_sha, old_plan_sha = old_receipt_stage["records_sha256"], old_receipt_stage["source_plan_sha256"]
assert hashlib.sha256((OLD / "source_plan.h").read_bytes()).hexdigest() == old_plan_sha

guard = (OLD / "guard_fixture.c").read_text(encoding="utf-8")
guard = once(guard, "static HANDLE sections[19];", "static HANDLE sections[20];")
assert guard.count("i < 19") == 3
guard = guard.replace("i < 19", "i < 20")
guard = once(guard, "SOURCE_COUNT != 108", "SOURCE_COUNT != 109")
guard = once(guard, "sections_opened == 19 && sections_closed == 19", "sections_opened == 20 && sections_closed == 20")
spawn = (OLD / "role_spawn.h").read_text(encoding="utf-8")
spawn = once(spawn, "HANDLE duplicates[19] = {0}", "HANDLE duplicates[20] = {0}")
spawn = once(spawn, "HANDLE inherited[22];", "HANDLE inherited[23];")
spawn = once(spawn, "unsigned section_count = index == 3 ? 19 : 17;", "unsigned section_count = index == 3 ? 20 : 18;")

payloads = []
for name in ("child_payload.py.txt", "w_batch_payload.py.txt"):
    worker = name.startswith("w_")
    source = (OLD / name).read_text(encoding="utf-8")
    assert source.count(old_records_sha) >= 2 and source.count(old_plan_sha) >= 1
    source = source.replace(old_records_sha, records_sha).replace(old_plan_sha, plan_sha)
    source = once(source, 'len(item["records"]) != 8', 'len(item["records"]) != 16')
    if worker:
        source = once(source, 'assert len(sys.argv) == 21 and sys.argv[1] == "W"', 'assert len(sys.argv) == 22 and sys.argv[1] == "W"')
        source = once(source, 'assert len(sections) == 19 and len({row["path"].casefold() for row in sections}) == 19',
                      'assert len(sections) == 20 and len({row["path"].casefold() for row in sections}) == 20')
        assert source.count('sections[:17]') == 2 and source.count('sections[17:]') == 2
        source = source.replace('sections[:17]', 'sections[:18]').replace('sections[17:]', 'sections[18:]')
        source = once(source, str(ROOT / "R56_W_V19_ELEVATED_CANDIDATE_T02_T12_V2").replace("\\", "\\\\"),
                      str(OUTPUT).replace("\\", "\\\\"))
    else:
        source = once(source, 'assert len(sys.argv) == 19 and sys.argv[1] in ("ROOT", "H", "L", "W")',
                      'assert len(sys.argv) == 20 and sys.argv[1] in ("ROOT", "H", "L", "W")')
        source = once(source, 'assert len(sections) == 17 and len({row["path"].casefold() for row in sections}) == 17',
                      'assert len(sections) == 18 and len({row["path"].casefold() for row in sections}) == 18')
    tree = ast.parse(source)
    node = next(n for n in tree.body if isinstance(n, ast.Assign)
                and any(isinstance(target, ast.Name) and target.id == "manifest" for target in n.targets))
    manifest = json.loads(ast.literal_eval(node.value.args[0]))
    manifest["sections"] = [{"path": r["path"], "identity": r["identity"], "handle": 0}
                            for r in rows[:20 if worker else 18]]
    manifest["source_paths"] = [r["path"] for r in rows]
    lines = source.splitlines(keepends=True)
    assert node.lineno == node.end_lineno
    lines[node.lineno - 1] = "manifest = json.loads(" + repr(json.dumps(manifest, ensure_ascii=True, separators=(",", ":"))) + ")\n"
    source = "".join(lines)
    ast.parse(source)
    payloads.append(source)

old_commands = (OLD / "commands.h").read_text(encoding="utf-8")
literals = re.findall(r'^\s*L("(?:[^"\\]|\\.)*")\s*,?\s*$', old_commands, re.M)
assert len(literals) == 4
shell, kernel = ctypes.WinDLL("shell32"), ctypes.WinDLL("kernel32")
shell.CommandLineToArgvW.argtypes = [ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_int)]
shell.CommandLineToArgvW.restype = ctypes.POINTER(ctypes.c_wchar_p)
kernel.LocalFree.argtypes = [ctypes.c_void_p]
commands = []
for literal, role in zip(literals, ("ROOT", "H", "L", "W")):
    n = ctypes.c_int()
    pointer = shell.CommandLineToArgvW(ast.literal_eval(literal), ctypes.byref(n))
    assert pointer
    args = [pointer[i] for i in range(n.value)]
    kernel.LocalFree(pointer)
    assert args[-1] == role
    if role == "W":
        packed = base64.b85encode(zlib.compress(payloads[1].encode("utf-8"), 9)).decode("ascii")
        assert zlib.decompress(base64.b85decode(packed)).decode("utf-8") == payloads[1]
        payload = "exec(__import__('zlib').decompress(__import__('base64').b85decode(" + repr(packed) + ")).decode('utf-8'))"
    else:
        payload = payloads[0]
    args[args.index("-c") + 1] = payload
    command = subprocess.list2cmdline(args)
    assert len(command) + (20 if role == "W" else 18) * 21 < 32000
    commands.append(command)
commands_header = '/* Nonformal elevated 109-source guard; no formal admission. */\nstatic const WCHAR *ROLE_NAMES[4] = {L"ROOT",L"H",L"L",L"W"};\nstatic const WCHAR *ROLE_COMMANDS[4] = {\n'
commands_header += ",\n".join("    L" + json.dumps(c, ensure_ascii=False).replace("?", r"\077") for c in commands) + "\n};\n"

NEW.mkdir()
OUTPUT.mkdir()
for name, data in (("guard_fixture.c", guard.encode()), ("role_spawn.h", spawn.encode()),
                   ("receipt_plan.h", receipt_plan.encode()), ("source_plan.h", source_plan.encode()),
                   ("held_rows.json", (json.dumps(rows, indent=2, ensure_ascii=True) + "\n").encode()),
                   ("child_payload.py.txt", payloads[0].encode()), ("w_batch_payload.py.txt", payloads[1].encode()),
                   ("commands.h", commands_header.encode())):
    with (NEW / name).open("xb") as stream:
        stream.write(data)
stage = {"schema": "r56-elevated-109-guard-stage/1", "state": "STAGED_NOT_BUILT",
         "source_count": 109, "guard_sections": 20, "pre_workload_images": 18,
         "post_workload_extra_images": 2, "receipt_records": 16,
         "fixed_receipt_frame_max": plan["max_frame_bytes_fixed_sixteen"],
         "source_plan_sha256": plan_sha, "records_sha256": records_sha,
         "formal_authority": False, "formal_native_starts": 0, "prior_unknown_retried": False,
         "source_sha256": {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in NEW.iterdir()}}
with (NEW / "stage_actual.json").open("x", encoding="utf-8") as stream:
    json.dump(stage, stream, indent=2, ensure_ascii=True)
    stream.write("\n")
print(json.dumps({"state": stage["state"], "sources": 109, "sections": 20, "receipt_records": 16}))
