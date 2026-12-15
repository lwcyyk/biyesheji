"""Stage one nonformal identity-observation fixture, without launching it."""
import ast
import ctypes
import hashlib
import json
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent
OLD = ROOT / "R56_NATIVE_GUARD_V19_LEAN_WORKLOAD_STAGING_V1"
NEW = ROOT / "R56_NATIVE_GUARD_V19_POST_WORKLOAD_IMAGES_V1"
OUTPUT = ROOT / "R56_W_V19_POST_WORKLOAD_T02_T12_LOCAL_V1"
assert not NEW.exists() and not OUTPUT.exists()


def once(text, old, new):
    assert text.count(old) == 1, (old[:100], text.count(old))
    return text.replace(old, new, 1)


guard = (OLD / "guard_fixture.c").read_text(encoding="utf-8")
guard = once(guard, "static HANDLE sections[17];", "static HANDLE sections[19];")
assert guard.count("i < 17") == 3
guard = guard.replace("i < 17", "i < 19")
guard = once(guard, "sections_opened == 17 && sections_closed == 17",
             "sections_opened == 19 && sections_closed == 19")

spawn = (OLD / "role_spawn.h").read_text(encoding="utf-8")
spawn = once(spawn, "HANDLE duplicates[17] = {0}", "HANDLE duplicates[19] = {0}")
spawn = once(spawn, "HANDLE inherited[20];", "HANDLE inherited[22];\n    unsigned section_count = index == 3 ? 19 : 17;")
assert spawn.count("i < 17") == 4
spawn = spawn.replace("i < 17", "i < section_count")
spawn = once(spawn, "inherited[17] = out_w; inherited[18] = err_w; inherited[19] = null_in;",
             "inherited[section_count] = out_w; inherited[section_count + 1] = err_w; inherited[section_count + 2] = null_in;")
spawn = once(spawn, "inherited, sizeof(inherited), NULL, NULL)",
             "inherited, (section_count + 3) * sizeof(inherited[0]), NULL, NULL)")

common = (OLD / "child_payload.py.txt").read_text(encoding="utf-8")
worker = (OLD / "w_batch_payload.py.txt").read_text(encoding="utf-8")
worker = once(worker, 'assert len(sys.argv) == 19 and sys.argv[1] in ("ROOT", "H", "L", "W")',
              'assert len(sys.argv) == 21 and sys.argv[1] == "W"')
tree = ast.parse(worker)
assign = next(node for node in tree.body if isinstance(node, ast.Assign)
              and any(isinstance(target, ast.Name) and target.id == "manifest" for target in node.targets))
manifest = json.loads(ast.literal_eval(assign.value.args[0]))
held = json.loads((OLD / "held_rows.json").read_bytes())
assert len(manifest["sections"]) == 17 and len(held) == 108
for row in held[17:19]:
    assert pathlib.PureWindowsPath(row["path"]).name.lower() in ("_bz2.pyd", "_lzma.pyd")
    manifest["sections"].append({"path": row["path"], "identity": row["identity"], "handle": 0})
lines = worker.splitlines(keepends=True)
assert assign.lineno == assign.end_lineno
lines[assign.lineno - 1] = "manifest = json.loads(" + repr(json.dumps(manifest, ensure_ascii=True, separators=(",", ":"))) + ")\n"
worker = "".join(lines)
worker = once(worker, 'assert len(sections) == 17 and len({row["path"].casefold() for row in sections}) == 17',
              'assert len(sections) == 19 and len({row["path"].casefold() for row in sections}) == 19')
worker = once(worker, 'assert {row["path"].casefold() for row in sections} == set(bases)',
              'assert {row["path"].casefold() for row in sections[:17]} == set(bases)')
worker = once(worker, 'for index, row in enumerate(sections):', 'for index, row in enumerate(sections[:17]):')
worker = once(worker, 'assert negative == 0xC00000D4\n\nworkload = None', '''assert negative == 0xC00000D4
for row in sections[17:]:
    flags, basic = bytearray(4), bytearray(56)
    assert call(38, row["handle"], flags)["raw_return"] == 1 and int.from_bytes(flags, "little") & 1
    query = call(45, row["handle"], basic)
    assert query["raw_return"] == 0 and query["raw_transferred"] == 56 and int.from_bytes(basic[4:8], "little") == 4
    assert call(4, row["handle"], 1, 0)["raw_return"] == 1

workload = None''')
worker = once(worker, str(ROOT / "R56_W_V19_LEAN_T02_T12_LOCAL_V1").replace("\\", "\\\\"),
              str(OUTPUT).replace("\\", "\\\\"))
worker = once(worker, '\norigins, frozen, relative, missing, existing_caches = [], [], [], [], []', '''
post_modules, post_needed = bytearray(4096), bytearray(4)
assert call(30, current, post_modules, len(post_modules), post_needed, 3)["raw_return"] == 1
post_count = int.from_bytes(post_needed, "little")
assert post_count % 8 == 0 and post_count <= len(post_modules)
post_bases = {}
for offset in range(0, post_count, 8):
    base = int.from_bytes(post_modules[offset:offset + 8], "little")
    raw_path = bytearray(2048)
    width = call(31, current, base, raw_path, 1024)["raw_return"]
    assert 0 < width < 1024
    path = bytes(raw_path[:width * 2]).decode("utf-16-le")
    assert path.casefold() not in post_bases
    post_bases[path.casefold()] = base
for row in sections[17:]:
    assert row["path"].casefold() in post_bases
    mapped = call(49, row["handle"])
    assert mapped["effect"] == 4 and mapped["raw_return"]
    view = mapped["raw_return"]
    try:
        same = call(51, post_bases[row["path"].casefold()], view)
        assert same["raw_return"] == 0
    finally:
        assert call(50, view)["raw_return"] == 1
    assert call(19, row["handle"])["raw_return"] == 1
    observation = {"path": row["path"], "identity": row["identity"], "same_ntstatus": same["raw_return"],
                   "section_access": 4, "inheritance_cleared": True, "view_unmapped": True,
                   "section_closed": True, "timing": "POST_WORKLOAD"}
    mapped_rows.append(observation)
    print(json.dumps({"phase": "MAPPING_ROW", "row": observation}, ensure_ascii=True), flush=True)
post_extra_images = sorted(set(post_bases) - {row["path"].casefold() for row in sections})
print(json.dumps({"phase": "POST_WORKLOAD_IMAGE_CENSUS", "count": len(post_bases),
                  "extra_images": post_extra_images}, ensure_ascii=True), flush=True)

origins, frozen, relative, missing, existing_caches = [], [], [], [], []''')
worker = once(worker, '"mapping": {"rows": mapped_rows, "negative_ntstatus": negative, "stdin_bytes": len(wire),',
              '"post_workload_image_observation": {"count": len(post_bases), "extra_images": post_extra_images, "native_calls": 1 + len(post_bases), "explicit_buffer_requests": 4100 + len(post_bases) * 2048},\n          "mapping": {"rows": mapped_rows, "negative_ntstatus": negative, "stdin_bytes": len(wire),')
worker = once(worker, '"scope_limit": "17 local synthetic variants with optional imports observed; no formal admission"',
              '"scope_limit": "17 local synthetic variants; two extension images compared after workload; no formal admission"')
ast.parse(worker)

commands_source = (OLD / "commands.h").read_text(encoding="utf-8")
literals = re.findall(r'^\s*L("(?:[^"\\]|\\.)*")\s*,?\s*$', commands_source, re.M)
assert len(literals) == 4
shell = ctypes.WinDLL("shell32", use_last_error=True)
kernel = ctypes.WinDLL("kernel32", use_last_error=True)
shell.CommandLineToArgvW.argtypes = [ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_int)]
shell.CommandLineToArgvW.restype = ctypes.POINTER(ctypes.c_wchar_p)
kernel.LocalFree.argtypes = [ctypes.c_void_p]
commands = []
for literal, role in zip(literals, ("ROOT", "H", "L", "W")):
    argc = ctypes.c_int()
    argv_ptr = shell.CommandLineToArgvW(ast.literal_eval(literal), ctypes.byref(argc))
    assert argv_ptr
    args = [argv_ptr[i] for i in range(argc.value)]
    kernel.LocalFree(argv_ptr)
    assert args[-1] == role and args[args.index("-c") + 1] == ((OLD / ("w_batch_payload.py.txt" if role == "W" else "child_payload.py.txt")).read_text(encoding="utf-8"))
    args[args.index("-c") + 1] = worker if role == "W" else common
    command = subprocess.list2cmdline(args)
    assert len(command) + (19 if role == "W" else 17) * 21 < 32000
    commands.append(command)
header = '/* V19 post-workload image control; one new nonformal attempt. */\nstatic const WCHAR *ROLE_NAMES[4] = {L"ROOT",L"H",L"L",L"W"};\nstatic const WCHAR *ROLE_COMMANDS[4] = {\n'
header += ",\n".join("    L" + json.dumps(command, ensure_ascii=False) for command in commands) + "\n};\n"

NEW.mkdir()
OUTPUT.mkdir()
for name, data in (("guard_fixture.c", guard.encode()), ("role_spawn.h", spawn.encode()),
                   ("child_payload.py.txt", common.encode()), ("w_batch_payload.py.txt", worker.encode()),
                   ("commands.h", header.encode()), ("source_plan.h", (OLD / "source_plan.h").read_bytes()),
                   ("held_rows.json", (OLD / "held_rows.json").read_bytes())):
    with (NEW / name).open("xb") as stream:
        stream.write(data)
summary = {"schema": "r56-post-workload-images-staging/1", "state": "SOURCE_STAGED_NOT_BUILT",
           "source_count": 108, "guard_section_count": 19, "pre_workload_sections_per_role": 17,
           "post_workload_W_sections": [row["path"] for row in held[17:19]],
           "variants": 17, "excluded": ["R52-MF-T01/BASE", "R52-MF-T13/BASE", "R52-MF-T14/BASE"],
           "formal_admission": False, "formal_native_starts": 0, "historical_unknown_retried": False,
           "source_sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in NEW.iterdir()}}
with (NEW / "stage_actual.json").open("x", encoding="utf-8") as stream:
    json.dump(summary, stream, indent=2, ensure_ascii=True)
    stream.write("\n")
print(json.dumps({"state": summary["state"], "post_workload_W_sections": summary["post_workload_W_sections"]}))
